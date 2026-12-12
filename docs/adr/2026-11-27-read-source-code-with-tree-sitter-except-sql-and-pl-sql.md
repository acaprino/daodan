# Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

`read_code` extracts symbols, imports, exports and call sites from every source file, on the host, without running
anything. The project rule is to read source code and markup from a syntax tree, never with regular expressions or
hand-written scans: a pattern written for the files it was tried on is a regression on the next project. The SQL and
PL/SQL readers were regular expressions. On 27 November 2026 the tree-sitter `sql` grammar of
`tree-sitter-language-pack` 1.13.5 was measured on SQL and PL/SQL files: the pack has no `plsql` grammar and no node
for a package, package body or type body; the grammar reported errors in 140 of 140 PL/SQL files and 320 of 346 SQL
files, and found 13 of 22 annotated objects against the 21 of the regex readers. sqlglot, already a product
dependency, found 1 of the 22 objects and read none of the PL/SQL files.

## Decision

- Source code and markup are read from syntax trees: tree-sitter grammars loaded through Daodan's sha256-pinned
  loader (`daodan/core/languages/_treesitter.py`) for JavaScript, TypeScript, Java, Kotlin, Go, Rust, C#, C, C++,
  the templates of single-file components, stylesheets and markup; Python with the standard library's `ast`, the
  language's own parser. A regular expression is allowed only on text without a grammar (a file name, a log line,
  an identifier), with the reason beside it.
- SQL and PL/SQL are the declared exception (owner's decision of 27 November 2026): `daodan/core/languages/sql.py`
  and `plsql.py` stay regex readers, each with the derogation, the evaluated tools and the measured reason in its
  docstring. sqlglot, when installed, adds the tables and CTEs a SQL statement references.
- The exception ends when a complete PL/SQL tree-sitter grammar (package body, trigger, type body) passes the same
  measurement.

## Alternatives considered

- The `sql` grammar of the language pack: rejected by the measurement above.
- sqlglot as the reader: rejected; 1 of 22 objects, 139 of 140 PL/SQL files a parse error.
- ANTLR grammars-v4: planned only as a comparator, and not run.

## Consequences

- SQL and PL/SQL symbols come from patterns; a construct the patterns miss is not read. No SCIP indexer covers SQL.
- A new language enters with its tree-sitter grammar or the language's own parser, never with patterns.

## Evidence

- [`sql.py`](../../daodan/core/languages/sql.py) and [`plsql.py`](../../daodan/core/languages/plsql.py), module
  docstrings: the measured numbers of the `benchmarks/sql-grammar` measurement (2026-11-27, no longer in the tree)
- [Step 02 · `read_code`](../architecture/steps/02-read-code.md)

## Related

- [Pick syntax nodes by type with a tree-sitter query](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md)
- [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md)
