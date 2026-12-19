"""Review-specific Git counts and same-file interface hints. Never execute the supplied sources."""
from __future__ import annotations

import ast
import re
from pathlib import Path

from daodan.core.symbols_at import _diff_path, git_path

HUNK_COUNTS = re.compile(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@")


def read_numstat(text: str) -> list[dict]:
    # -z preserves even literal tabs, braces, arrows and newlines in filenames.
    nul = "\0" in text
    records = iter(text.split("\0") if nul else text.splitlines())
    rows = []
    for line in records:
        if not line:
            continue
        added, removed, path = line.split("\t", 2)
        row = {"added": None if added == "-" else int(added),
               "removed": None if removed == "-" else int(removed)}
        if nul and not path:
            row["old_path"], path = next(records, ""), next(records, "")
            if not row["old_path"] or not path:
                raise ValueError("truncated -z rename record")
        row["path"] = path if nul else git_path(path)
        rows.append(row)
    return rows


def reconcile_counts(parsed, counts):
    """Use actual diff names. Git's human-readable rename abbreviations are lossy."""
    if not counts:
        return parsed
    rows = {r["path"]: r for r in parsed}
    renamed = any(r.get("old_path") for r in parsed)
    for row in counts:
        path = row["path"]
        if renamed and path not in rows and " => " in path and "old_path" not in row:
            # The patch already gave us the complete old and new names.
            continue
        rows[path] = {**rows.get(path, {}), **row}
    return list(rows.values())


def numstat_from_diff(diff: str, *, interfaces: set | None = None) -> list[dict]:
    # The symbols-at reader caps its input and does not retain source lines.
    # Rigor must still count binary or very large changes beyond that limit.
    fragments = {}

    rows: dict[str, dict] = {}
    header = ""
    current = None
    old_path = None
    in_hunk = False
    old_left = new_left = None
    for line in diff.split("\n"):
        if line.startswith("diff "):
            header = line.removeprefix("diff --git ")
            current = None
            old_path = None
            in_hunk = False
        elif line.startswith(("rename from ", "copy from ")):
            old_path = git_path(line.partition(" from ")[2])
        elif line.startswith(("rename to ", "copy to ")):
            current = git_path(line.partition(" to ")[2])
            rows[current] = {"path": current, "old_path": old_path, "added": 0, "removed": 0}
        elif not in_hunk and (line.startswith("Binary files ") or line == "GIT binary patch"):
            if line == "GIT binary patch":
                before, sep, after = header.partition(" b/")
                if sep:
                    after = "b/" + after
                else:
                    before, _, after = header.partition('" "')
                    before, after = before + '"', '"' + after
            else:
                before, _, after = line[13:].removesuffix(" differ").partition(" and ")
            old = _diff_path(before)
            path = current or _diff_path(after) or old
            if path:
                rows.setdefault(path, {"path": path}).update(added=None, removed=None)
        elif line.startswith("--- ") and not in_hunk:
            current = old_path = _diff_path(line[4:])
        elif line.startswith("+++ ") and not in_hunk:
            current = _diff_path(line[4:]) or old_path
            if current:
                rows.setdefault(current, {"path": current, "added": 0, "removed": 0})
                if old_path and old_path != current:
                    rows[current]["old_path"] = old_path
        elif line.startswith("@@"):
            in_hunk = True
            counts = HUNK_COUNTS.match(line)
            old_left = int(counts.group(1) or 1) if counts else None
            new_left = int(counts.group(2) or 1) if counts else None
        elif current and in_hunk and line.startswith(("+", "-")):
            field = "added" if line.startswith("+") else "removed"
            rows[current][field] += 1
            if interfaces is not None and current.endswith((".py", ".pyi", ".ts", ".tsx", ".mts", ".cts",
                                                             ".js", ".jsx", ".mjs", ".cjs")):
                fragments.setdefault(current, {"added": [], "removed": []})[field].append(line[1:])
        # Unified diffs need no Git separator between files. Consume the hunk
        # before interpreting header-like source lines as the next file's paths.
        if in_hunk and old_left is not None and new_left is not None:
            if line.startswith((" ", "-")):
                old_left -= 1
            if line.startswith((" ", "+")):
                new_left -= 1
            if old_left == new_left == 0:
                in_hunk = False
    for path, pair in fragments.items():
        if pair["removed"] and pair["added"]:
            suffix = Path(path).suffix.lower()
            left, right = _declarations(pair["removed"], suffix), _declarations(pair["added"], suffix)
            interfaces.update(name for name in left.keys() & right.keys()
                              if not name.startswith("_") and left[name] != right[name])
    return list(rows.values())


def _declarations(lines, suffix):
    """Best-effort fallback for a patch with no bound symbol records.

    Parse fragments in their own file. The snapshot digests cover signatures
    that are split across hunks. A declaration moved intact has the same key.
    """
    from daodan.core.languages._treesitter import get_parser, nodes_of_types

    declarations = {}
    if suffix in (".py", ".pyi"):
        for line in lines:
            try:
                tree = ast.parse(line.strip() + (" pass" if line.rstrip().endswith(":") else ""))
            except (SyntaxError, ValueError, RecursionError):
                continue
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    node.body = []
                    declarations.setdefault(node.name, set()).add(ast.dump(node))
    elif suffix in (".ts", ".tsx", ".mts", ".cts", ".js", ".jsx", ".mjs", ".cjs"):
        lang = "tsx" if suffix == ".tsx" else "typescript" if suffix in (".ts", ".mts", ".cts") else "javascript"
        pair = get_parser(lang)
        if pair:
            tree = pair[0].parse("\n".join(lines).encode())
            for export in nodes_of_types(lang, tree.root_node, ("export_statement",)):
                decl = export.child_by_field_name("declaration")
                if decl is None:
                    continue
                nodes = decl.named_children if decl.type in ("lexical_declaration", "variable_declaration") else [decl]
                for node in nodes:
                    name = node.child_by_field_name("name")
                    if name:
                        value = node.child_by_field_name("value")
                        function = value if value and value.type in ("arrow_function", "function_expression") else node
                        body = function.child_by_field_name("body")
                        signature = node.text[:body.start_byte - node.start_byte] if body else node.text
                        declarations.setdefault(name.text.decode(), set()).add(signature.strip())
    return declarations


def interface_changes(diff: str) -> list[str]:
    changed = set()
    numstat_from_diff(diff, interfaces=changed)
    return sorted(changed)
