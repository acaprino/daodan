"""
SQL adapter (ANSI / vendor-neutral DDL/DML).

Regex-based extraction, by owner's decision (27 November 2026) a derogation from the
tree-sitter rule of AGENTS.md. Evaluated and not suited (https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/sql-grammar, README
and results/): tree-sitter `sql` of the language pack (no `plsql`, no package / type
body nodes; ERROR in 320 of 346 SQL and 140 of 140 PL/SQL files), sqlglot (already a
product dependency: 1 of 22 annotated objects, 0 PL/SQL files), ANTLR grammars-v4 (not run).
Re-evaluate if a PL/SQL grammar outside the pack appears (docs/backlog.md). Treats top-level DDL as the "class/function" surface:

- CREATE TABLE / VIEW / MATERIALIZED VIEW -> kind="table"|"view"
- CREATE INDEX / SEQUENCE / TYPE          -> kind="index"|"sequence"|"type"
- CREATE FUNCTION / PROCEDURE / TRIGGER    -> functions list

Imports are captured from `IMPORT FOREIGN SCHEMA`, `\\i ...` (psql include),
`@@` (SQL*Plus include) where present. Most SQL has no import equivalent.
"""

from __future__ import annotations

import re

from .base import (
    LanguageAdapter,
    ClassInfo,
    ExternalCallInfo,
    FunctionInfo,
    ImportInfo,
    ParameterInfo,
    ParseResult,
)
from .comments import CommentToken, extract_sql_comments
from .reading import code_lines

__all__ = ["adapter", "statement_tables"]

_LANGUAGE_NAME = "sql"

_IDENTIFIER_PART = r'(?:\w[\w$#]*|"(?:[^"]|"")*"|`(?:[^`]|``)*`|\[(?:[^\]]|\]\])*\])'
_IDENTIFIER = rf"{_IDENTIFIER_PART}(?:\s*\.\s*{_IDENTIFIER_PART})*"
_DOLLAR_QUOTE_RE = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$")


_CREATE_TABLE_RE = re.compile(
    rf"\bCREATE\s+(?:GLOBAL\s+TEMPORARY\s+|TEMPORARY\s+|TEMP\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_CREATE_VIEW_RE = re.compile(
    rf"\bCREATE(?:\s+OR\s+REPLACE)?\s+(?:MATERIALIZED\s+)?VIEW\s+(?:IF\s+NOT\s+EXISTS\s+)?(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_CREATE_INDEX_RE = re.compile(
    rf"\bCREATE(?:\s+UNIQUE)?\s+INDEX\s+(?:IF\s+NOT\s+EXISTS\s+)?(?P<name>{_IDENTIFIER})\s+ON\s+(?P<table>{_IDENTIFIER})",
    re.IGNORECASE,
)
_CREATE_SEQUENCE_RE = re.compile(
    rf"\bCREATE(?:\s+OR\s+REPLACE)?\s+SEQUENCE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_CREATE_TYPE_RE = re.compile(
    rf"\bCREATE(?:\s+OR\s+REPLACE)?\s+TYPE\s+(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_CREATE_SCHEMA_RE = re.compile(
    rf"\bCREATE\s+SCHEMA\s+(?:IF\s+NOT\s+EXISTS\s+)?(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_CREATE_FUNCTION_RE = re.compile(
    rf"\bCREATE(?:\s+OR\s+REPLACE)?\s+FUNCTION\s+(?P<name>{_IDENTIFIER})(?:\s*\((?P<params>[^)]*)\))?",
    re.IGNORECASE,
)
_CREATE_PROCEDURE_RE = re.compile(
    rf"\bCREATE(?:\s+OR\s+REPLACE)?\s+PROCEDURE\s+(?P<name>{_IDENTIFIER})(?:\s*\((?P<params>[^)]*)\))?",
    re.IGNORECASE,
)
_CREATE_TRIGGER_RE = re.compile(
    rf"\bCREATE(?:\s+OR\s+REPLACE)?\s+TRIGGER\s+(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_IMPORT_RE = re.compile(
    r"^\s*(?:IMPORT\s+FOREIGN\s+SCHEMA\s+(?P<schema>\w+)|\\i\s+(?P<psql>\S+)|@@\s*(?P<sqlplus>\S+))",
    re.IGNORECASE | re.MULTILINE,
)
_CTE_RE = re.compile(
    r"(?:\bWITH(?:\s+RECURSIVE)?|,)\s+(?P<name>\w+)\s+(?:\([^)]*\)\s+)?AS\s*\(",
    re.IGNORECASE,
)
_TABLE_REF_RE = re.compile(
    rf"\b(?:FROM|JOIN|INSERT\s+INTO|UPDATE|DELETE\s+FROM|REFERENCES)\s+(?:ONLY\s+)?(?P<name>{_IDENTIFIER})",
    re.IGNORECASE,
)
_SQL_REF_KEYWORDS = frozenset({
    "select", "where", "set", "values", "lateral", "only", "dual", "unnest",
    "generate_series", "json_each", "jsonb_each", "information_schema",
})


def _byte_span(content: str, start: int, end: int) -> list[int]:
    l0 = content.count("\n", 0, start) + 1
    line0_start = content.rfind("\n", 0, start) + 1
    c0 = len(content[line0_start:start].encode("utf-8"))
    l1 = content.count("\n", 0, end) + 1
    line1_start = content.rfind("\n", 0, end) + 1
    c1 = len(content[line1_start:end].encode("utf-8"))
    return [l0, c0, l1, c1]


_HOLE_TOKEN = "__daodan_hole__"
_SKIP_LEAD_WORDS = frozenset({
    "begin", "commit", "end", "rollback", "savepoint", "release", "pragma",
    "set", "show", "deallocate", "discard", "listen", "unlisten", "notify", "checkpoint",
})


def _leading_keyword(stmt: str) -> str:
    idx = 0
    size = len(stmt)
    while idx < size:
        if stmt[idx].isspace():
            idx += 1
        elif stmt.startswith("--", idx):
            nl = stmt.find("\n", idx + 2)
            idx = size if nl < 0 else nl + 1
        elif stmt.startswith("/*", idx):
            end = stmt.find("*/", idx + 2)
            idx = size if end < 0 else end + 2
        else:
            break
    start = idx
    while idx < size and (stmt[idx].isalpha() or stmt[idx] == "_"):
        idx += 1
    return stmt[start:idx].casefold()


def _replace_unquoted_holes(content: str) -> str | None:
    """Replace `${...}` holes and PEP 249 `%s` / `%(name)s` placeholders outside SQL quotes and comments."""
    out: list[str] = []
    idx = 0
    size = len(content)
    while idx < size:
        ch = content[idx]
        if content.startswith("--", idx):
            nl = content.find("\n", idx + 2)
            end = size if nl < 0 else nl + 1
            out.append(content[idx:end])
            idx = end
            continue
        if content.startswith("/*", idx):
            close = content.find("*/", idx + 2)
            end = size if close < 0 else close + 2
            out.append(content[idx:end])
            idx = end
            continue
        if ch in ("'", '"', "`", "["):
            quote = "]" if ch == "[" else ch
            out.append(ch)
            idx += 1
            while idx < size:
                cur = content[idx]
                out.append(cur)
                idx += 1
                if cur == "\\" and quote == "'" and idx < size:
                    out.append(content[idx])
                    idx += 1
                    continue
                if cur == quote:
                    if idx < size and content[idx] == quote:
                        out.append(content[idx])
                        idx += 1
                        continue
                    break
            continue
        if content.startswith("${", idx):
            depth = 0
            end = idx + 1
            while end < size:
                if content[end] == "{":
                    depth += 1
                elif content[end] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                end += 1
            if depth != 0:
                return None
            out.append(_HOLE_TOKEN)
            idx = end + 1
            continue
        if ch == "%" and idx + 1 < size:
            nxt = content[idx + 1]
            if nxt == "%":
                out.append("%")
                idx += 2
                continue
            if nxt == "s" and (idx + 2 >= size or not (content[idx + 2].isalnum() or content[idx + 2] in ("_", "$"))):
                if idx == 0 or not (content[idx - 1].isalnum() or content[idx - 1] in ("_", "$", ")", '"', "'", "`", "]")):
                    out.append("?")
                    idx += 2
                    continue
            if nxt == "(":
                end = content.find(")s", idx + 2)
                if end > idx + 2 and "\n" not in content[idx + 2:end] and (
                    end + 2 >= size or not (content[end + 2].isalnum() or content[end + 2] in ("_", "$"))
                ):
                    out.append("?")
                    idx = end + 2
                    continue
        out.append(ch)
        idx += 1
    return "".join(out)


def _split_top_statements(content: str) -> list[tuple[int, str]]:
    """Split `content` on top-level semicolons using `_mask_sql_comments` so comments and literals stay intact."""
    masked = _mask_sql_comments(content)
    parts: list[tuple[int, str]] = []
    start = 0
    for idx, ch in enumerate(masked):
        if ch == ";":
            chunk = content[start:idx].strip()
            if chunk:
                offset = start + (len(content[start:idx]) - len(content[start:idx].lstrip()))
                parts.append((_line_no(content, offset), chunk))
            start = idx + 1
    tail = content[start:].strip()
    if tail:
        offset = start + (len(content[start:]) - len(content[start:].lstrip()))
        parts.append((_line_no(content, offset), tail))
    return parts


def statement_tables(content: str) -> tuple[list[dict[str, object]], bool, bool]:
    """Parse ANSI/vendor-neutral SQL via `sqlglot` AST into table reads/writes and DDL declarations.

    Returns `(rows, has_dynamic_table, parse_failed)` where each row is
    `{"line": int, "link": "scrive"|"legge", "schema": str, "table": str, "raw": str, "ddl": bool}`.
    """
    try:
        import sqlglot  # type: ignore
        from sqlglot import exp  # type: ignore
    except Exception:
        return [], False, True

    statements = _split_top_statements(content)
    if not statements:
        return [], False, False

    rows: list[dict[str, object]] = []
    dynamic_table = False
    parse_failed = False

    for stmt_line, stmt_text in statements:
        if _leading_keyword(stmt_text) in _SKIP_LEAD_WORDS:
            continue
        prepared = _replace_unquoted_holes(stmt_text)
        if prepared is None:
            parse_failed = True
            continue
        try:
            try:
                parsed_nodes = sqlglot.parse(prepared)
            except sqlglot.errors.ParseError:
                # SQLite's grammar also accepts identifiers quoted with backticks or square brackets.
                if "`" not in prepared and "[" not in prepared:
                    raise
                parsed_nodes = sqlglot.parse(prepared, read="sqlite")
        except Exception:
            parse_failed = True
            continue
        for ast_node in parsed_nodes:
            if ast_node is None:
                continue
            ctes = {
                str(cte.alias_or_name).casefold()
                for cte in ast_node.find_all(exp.CTE)
                if getattr(cte, "alias_or_name", None)
            }
            write_ids: set[int] = set()
            ddl_ids: set[int] = set()
            if isinstance(ast_node, exp.Create):
                create_kind = str(ast_node.args.get("kind") or "").upper()
                if create_kind in ("TABLE", "VIEW", "MATERIALIZED VIEW"):
                    target = ast_node.this.this if isinstance(ast_node.this, exp.Schema) else ast_node.this
                    if isinstance(target, exp.Table):
                        write_ids.add(id(target))
                        ddl_ids.add(id(target))
                else:
                    continue
            elif isinstance(ast_node, exp.Insert):
                target = ast_node.this.this if isinstance(ast_node.this, exp.Schema) else ast_node.this
                if isinstance(target, exp.Table):
                    write_ids.add(id(target))
            elif isinstance(ast_node, (exp.Update, exp.Delete, exp.Merge)):
                target = ast_node.this
                if isinstance(target, exp.Table):
                    write_ids.add(id(target))
            elif isinstance(ast_node, exp.TruncateTable):
                for tbl in ast_node.find_all(exp.Table):
                    write_ids.add(id(tbl))

            seen_stmt: set[tuple[str, str, str, bool]] = set()
            for tbl in ast_node.find_all(exp.Table):
                if tbl.find_ancestor(exp.Reference, exp.ForeignKey) is not None:
                    continue
                raw_name = str(getattr(tbl, "name", None) or "")
                raw_schema = str(getattr(tbl, "db", None) or "")
                raw_catalog = str(getattr(tbl, "catalog", None) or "")
                if not raw_name:
                    continue
                if any(_HOLE_TOKEN in part.casefold() for part in (raw_name, raw_schema, raw_catalog)):
                    dynamic_table = True
                    continue
                low_name = raw_name.casefold()
                low_schema = raw_schema.casefold()
                if not low_schema and low_name in ctes:
                    continue
                if low_name == "dual" or low_schema == "information_schema":
                    continue
                link = "scrive" if id(tbl) in write_ids else "legge"
                is_ddl = id(tbl) in ddl_ids
                dedup_key = (link, low_schema, low_name, is_ddl)
                if dedup_key in seen_stmt:
                    continue
                seen_stmt.add(dedup_key)
                rows.append({
                    "line": stmt_line,
                    "link": link,
                    "schema": low_schema,
                    "table": low_name,
                    "raw": raw_name,
                    "ddl": is_ddl,
                })
    return rows, dynamic_table, parse_failed


def _try_sqlglot_tables(content: str) -> tuple[set[str], set[str], bool]:
    """Use optional sqlglot AST parser when installed to extract referenced tables and CTEs."""
    try:
        import sqlglot  # type: ignore
        from sqlglot import exp  # type: ignore
    except Exception:
        return set(), set(), False
    tables: set[str] = set()
    ctes: set[str] = set()
    try:
        for ast_node in sqlglot.parse(content):
            if ast_node is None:
                continue
            for cte in ast_node.find_all(exp.CTE):
                alias = getattr(cte, "alias", None)
                if alias:
                    ctes.add(str(alias).lower())
            for tbl in ast_node.find_all(exp.Table):
                tname = getattr(tbl, "name", None)
                if tname:
                    db = getattr(tbl, "db", None)
                    full = f"{db}.{tname}" if db else str(tname)
                    tables.add(full)
    except Exception:
        return set(), set(), False
    return tables - ctes, ctes, True


def _line_no(content: str, idx: int) -> int:
    return content.count("\n", 0, idx) + 1


def _mask_sql_comments(content: str) -> str:
    """Mask comments, literals and identifier contents, keeping source offsets.

    Quoted identifier delimiters remain valid tokens. Extraction recovers their
    actual names from the original source after matching the masked structure.
    """
    chars = list(content)
    size = len(content)
    i = 0

    def mask(start: int, end: int, replacement: str = " ") -> None:
        for index in range(start, end):
            if chars[index] not in "\r\n":
                chars[index] = replacement

    while i < size:
        start = i
        if content.startswith("--", i):
            end = content.find("\n", i + 2)
            i = size if end == -1 else end
        elif content.startswith("/*", i):
            depth = 1
            i += 2
            while i < size and depth:
                if content.startswith("/*", i):
                    depth += 1
                    i += 2
                elif content.startswith("*/", i):
                    depth -= 1
                    i += 2
                else:
                    i += 1
        elif content[i] in '"[`':
            close = {"\"": "\"", "[": "]", "`": "`"}[content[i]]
            i += 1
            while i < size:
                if content[i] == close:
                    if i + 1 < size and content[i + 1] == close:
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            body_end = i - 1 if i <= size and content[i - 1] == close else i
            mask(start + 1, body_end, "x")
            continue
        else:
            boundary = i == 0 or not (content[i - 1].isalnum() or content[i - 1] in "_$")
            lower = content[i:i + 3].lower()
            q_prefix = 3 if lower == "nq'" else 2 if lower.startswith("q'") else 0
            if boundary and q_prefix and i + q_prefix < size:
                delimiter = content[i + q_prefix]
                close = {"[": "]", "(": ")", "{": "}", "<": ">"}.get(delimiter, delimiter)
                end = content.find(close + "'", i + q_prefix + 1)
                i = size if end == -1 else end + 2
            elif content[i] == "'":
                escaped = i > 0 and content[i - 1] in "eE" and (
                    i < 2 or not (content[i - 2].isalnum() or content[i - 2] == "_")
                )
                i += 1
                while i < size:
                    if escaped and content[i] == "\\":
                        i = min(size, i + 2)
                    elif content[i] == "'":
                        i += 1
                        if i < size and content[i] == "'":
                            i += 1
                        else:
                            break
                    else:
                        i += 1
            elif boundary and content[i] == "$" and (tag := _DOLLAR_QUOTE_RE.match(content, i)):
                delimiter = tag.group()
                end = content.find(delimiter, i + len(delimiter))
                i = size if end == -1 else end + len(delimiter)
            else:
                i += 1
                continue
        mask(start, i)
    return "".join(chars)


def _identifier_name(raw: str) -> str:
    parts = []
    for match in re.finditer(_IDENTIFIER_PART, raw):
        part = match.group()
        if part[0] in '"[`':
            close = {"\"": "\"", "[": "]", "`": "`"}[part[0]]
            part = part[1:-1].replace(close * 2, close)
        parts.append(part)
    return ".".join(parts)


def _parse_params(raw: str) -> list[ParameterInfo]:
    """
    Best-effort split of SQL function/procedure parameters.

    Handles "name TYPE", "name IN TYPE", "name OUT TYPE", "name IN OUT TYPE".
    Splits at top-level commas only.
    """
    params: list[ParameterInfo] = []
    if not raw or not raw.strip():
        return params
    # Split at commas not inside parens (e.g. NUMERIC(10,2)).
    depth = 0
    buf = []
    pieces: list[str] = []
    for ch in raw:
        if ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            buf.append(ch)
        elif ch == "," and depth == 0:
            pieces.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        pieces.append("".join(buf).strip())
    for piece in pieces:
        if not piece:
            continue
        tokens = piece.split()
        if not tokens:
            continue
        name = tokens[0]
        ann = " ".join(tokens[1:]) if len(tokens) > 1 else None
        params.append(ParameterInfo(name=name, annotation=ann))
    return params


def _scan_external_calls(content: str) -> list[ExternalCallInfo]:
    """
    SQL doesn't make typical 'external calls' - the whole file IS one.
    We still note INSERT/UPDATE/DELETE/CALL/EXEC as 'database' for consistency
    with the other adapters, and dblink/UTL_HTTP/UTL_FILE etc. when present.
    """
    out: list[ExternalCallInfo] = []
    DB_OPS = re.compile(
        r"\b(?:SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM|MERGE|CALL|EXEC(?:UTE)?)\b",
        re.IGNORECASE,
    )
    NET_OPS = re.compile(
        r"\b(?:dblink|UTL_HTTP|HTTPURITYPE|XMLHTTP|UTL_TCP|UTL_SMTP|UTL_INADDR)\b",
        re.IGNORECASE,
    )
    FS_OPS = re.compile(
        r"\b(?:UTL_FILE|DBMS_LOB|BFILENAME|LOAD\s+DATA|COPY\s+FROM)\b",
        re.IGNORECASE,
    )
    MSG_OPS = re.compile(
        r"\b(?:DBMS_AQ|DBMS_AQADM|UTL_MAIL|DBMS_PIPE|DBMS_ALERT)\b",
        re.IGNORECASE,
    )
    IPC_OPS = re.compile(
        r"\b(?:DBMS_SCHEDULER|DBMS_JOB|EXTPROC|DBMS_PIPE)\b",
        re.IGNORECASE,
    )
    for i, line in enumerate(content.splitlines(), start=1):
        ctx = line.strip()[:100]
        if DB_OPS.search(line):
            out.append(ExternalCallInfo("database", "sql-dml", i, ctx))
        if NET_OPS.search(line):
            out.append(ExternalCallInfo("network", "net-api", i, ctx))
        if FS_OPS.search(line):
            out.append(ExternalCallInfo("filesystem", "fs-api", i, ctx))
        if MSG_OPS.search(line):
            out.append(ExternalCallInfo("messaging", "msg-api", i, ctx))
        if IPC_OPS.search(line):
            out.append(ExternalCallInfo("ipc", "ipc-api", i, ctx))
    return out


def _parse(
    content: str,
    language: str = _LANGUAGE_NAME,
    *,
    masked_content: str | None = None,
    subprograms: dict[int, FunctionInfo] | None = None,
) -> ParseResult:
    masked = masked_content if masked_content is not None else _mask_sql_comments(content)
    classes: list[ClassInfo] = []
    functions: list[FunctionInfo] = []
    imports: list[ImportInfo] = []
    constants: list[str] = []
    exported: list[str] = []

    ddl_spans: list[tuple[int, int, str, str, ClassInfo | FunctionInfo]] = []

    def add_ddl(matches, kind: str) -> None:
        for m in matches:
            name = _identifier_name(content[m.start("name"):m.end("name")])
            info = ClassInfo(
                name=name,
                kind=kind,
                line_number=_line_no(masked, m.start()),
            )
            classes.append(info)
            exported.append(name)
            ddl_spans.append((m.start(), m.end("name"), name, "class", info))

    add_ddl(_CREATE_TABLE_RE.finditer(masked), "table")
    add_ddl(_CREATE_VIEW_RE.finditer(masked), "view")
    add_ddl(_CREATE_INDEX_RE.finditer(masked), "index")
    add_ddl(_CREATE_SEQUENCE_RE.finditer(masked), "sequence")
    add_ddl(_CREATE_TYPE_RE.finditer(masked), "type")
    add_ddl(_CREATE_SCHEMA_RE.finditer(masked), "schema")
    add_ddl(_CREATE_TRIGGER_RE.finditer(masked), "trigger")

    for m in _CREATE_FUNCTION_RE.finditer(masked):
        name = _identifier_name(content[m.start("name"):m.end("name")])
        params = _parse_params(content[m.start("params"):m.end("params")] if m.group("params") is not None else "")
        fn = FunctionInfo(
            name=name,
            parameters=params,
            line_number=_line_no(masked, m.start()),
        )
        functions.append(fn)
        if subprograms is not None:
            subprograms[m.start("name")] = fn
        exported.append(name)
        ddl_spans.append((m.start(), m.end("name"), name, "function", fn))
    for m in _CREATE_PROCEDURE_RE.finditer(masked):
        name = _identifier_name(content[m.start("name"):m.end("name")])
        params = _parse_params(content[m.start("params"):m.end("params")] if m.group("params") is not None else "")
        fn = FunctionInfo(
            name=name,
            parameters=params,
            line_number=_line_no(masked, m.start()),
        )
        # Use visibility to mark as procedure for downstream reporting.
        fn.visibility = "procedure"
        functions.append(fn)
        if subprograms is not None:
            subprograms[m.start("name")] = fn
        exported.append(name)
        ddl_spans.append((m.start(), m.end("name"), name, "function", fn))

    for m in _IMPORT_RE.finditer(masked):
        if m.group("schema"):
            imports.append(
                ImportInfo(
                    module=m.group("schema"),
                    names=[m.group("schema")],
                    is_from_import=False,
                    is_internal=True,
                )
            )
        elif m.group("psql"):
            imports.append(
                ImportInfo(
                    module=m.group("psql"),
                    names=[m.group("psql")],
                    is_from_import=False,
                    is_internal=True,
                )
            )
        elif m.group("sqlplus"):
            imports.append(
                ImportInfo(
                    module=m.group("sqlplus"),
                    names=[m.group("sqlplus")],
                    is_from_import=False,
                    is_internal=True,
                )
            )

    ddl_spans.sort(key=lambda item: item[0])
    cte_names = {m.group("name").lower() for m in _CTE_RE.finditer(masked)}
    sg_tables, sg_ctes, has_sqlglot = _try_sqlglot_tables(content)
    cte_names.update(sg_ctes)

    declarations = []
    exports_list = []
    references = []
    used_ids: set[str] = set()
    statement_owners: list[tuple[int, int, str]] = []

    for idx, (decl_start, decl_name_end, name, sem_kind, _obj) in enumerate(ddl_spans):
        next_start = ddl_spans[idx + 1][0] if idx + 1 < len(ddl_spans) else len(content)
        semi = masked.find(";", decl_name_end, next_start)
        stmt_end = (semi + 1) if semi != -1 else next_start
        span = _byte_span(content, decl_start, stmt_end)
        base_id = f"{sem_kind}@{span[0]}:{span[1]}"
        ident = base_id
        seq = 2
        while ident in used_ids:
            ident = f"{base_id}#{seq}"
            seq += 1
        used_ids.add(ident)
        declarations.append({
            "id": ident,
            "name": name,
            "kind": sem_kind,
            "scope": "module",
            "span": span,
            "qualified_name": name,
        })
        exports_list.append({"exported": name, "local": name})
        statement_owners.append((decl_name_end, stmt_end, ident))

    declared_name_ranges = {(s, e) for s, e, _, _, _ in ddl_spans}
    for m in _TABLE_REF_RE.finditer(masked):
        n_start, n_end = m.span("name")
        if any(s <= n_start < e for s, e in declared_name_ranges):
            continue
        raw_name = _identifier_name(content[n_start:n_end])
        if not raw_name or raw_name.lower() in _SQL_REF_KEYWORDS or raw_name.lower() in cte_names:
            continue
        caller_id = None
        for own_start, own_end, own_id in statement_owners:
            if own_start <= n_start <= own_end:
                caller_id = own_id
                break
        references.append({
            "scope": "module",
            "parts": [raw_name],
            "kind": "call",
            "span": _byte_span(content, n_start, n_end),
            "caller": caller_id,
        })

    notes = ["parser=regex (sql)"]
    if has_sqlglot:
        notes.append("sqlglot=enabled")

    semantic = {
        "version": 1,
        "backend": "sqlglot" if has_sqlglot else "sql-ast",
        "status": "ast",
        "notes": [],
        "scopes": [{"id": "module", "parent": None, "kind": "module"}],
        "declarations": sorted(declarations, key=lambda d: (d["span"], d["kind"])),
        "imports": [],
        "exports": exports_list,
        "references": sorted(references, key=lambda r: (r["span"], r["kind"])),
    }

    return ParseResult(
        file_path="",
        language=language,
        classes=classes,
        functions=functions,
        imports=imports,
        constants=constants,
        external_calls=_scan_external_calls(masked),
        exported_symbols=list(dict.fromkeys(exported)),
        notes=notes,
        semantic=semantic if language == _LANGUAGE_NAME else None,
    )


class _SqlAdapter(LanguageAdapter):
    language = _LANGUAGE_NAME

    def parse_source(self, content: str, file_path: str) -> ParseResult:
        result = _parse(content, self.language)
        result.file_path = file_path
        return result

    def strip_comments_and_blanks(self, content: str, file_path: str | None = None) -> int | None:
        return code_lines(content, _LANGUAGE_NAME)

    def extract_comments(self, content: str, file_path: str | None = None) -> list[CommentToken]:
        return extract_sql_comments(content)


adapter = _SqlAdapter()
