"""The regular expressions of the core do not grow (AGENTS.md: source code and markup are read from the syntax tree).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_patterns.py

ALLOWED is what each file of `daodan/core/` had on 20 November 2026, counted with Python's own parser: every call of
`re.compile`, `re.search` and the like. A file may go down, never up; a new file starts at zero. When a file goes
down, lower its number here, so that the count cannot come back. Which of them read code or markup, and must become
a query on the tree, is the plan's Task H2: this test only keeps the number from growing meanwhile.
"""
from __future__ import annotations

import ast
from pathlib import Path

CORE = Path(__file__).resolve().parents[1] / "daodan" / "core"
FORMATS = Path(__file__).resolve().parents[1] / "daodan" / "formats"
USES = {"compile", "search", "match", "fullmatch", "finditer", "findall", "sub", "subn", "split"}
FORMATS_ALLOWED = {
    "catalog.py": 1, "detection.py": 2, "register.py": 1, "rules/header.py": 2, "rules/sql_rowtype.py": 1,
}
ALLOWED = {
    "address_sites.py": 2,  # an address and its port inside the text of a string: no grammar has them
    "build_units.py": 1,  # Maven's `${...}` inside the text of an element: the XML parser has read the rest
    "change_set.py": 4, "classifier.py": 1, "code_graph.py": 1,
    "comment_rewriter.py": 39, "container.py": 7, "doc_review.py": 18, "docker_build.py": 11,
    "dynamic/__init__.py": 2, "dynamic/callgrind.py": 4, "dynamic/clang.py": 1, "dynamic/dotnet.py": 6,
    "dynamic/callgrind_run.py": 5,  # what libtest and CTest print, and a timeout's words in it
    "dynamic/callgrind_sites.py": 3,  # Callgrind's output format and what elfutils prints: no grammar has them
    "dynamic/go.py": 1, "dynamic/javascript.py": 5, "dynamic/jvm.py": 4, "dynamic/python.py": 7, "dynamic/rust.py": 1,
    "flows.py": 4, "import_resolution.py": 1, "link_types.py": 3, "indexers/clang.py": 4,
    "indexers/clang_run.py": 6, "indexers/csharp.py": 7, "indexers/css.py": 54, "indexers/go.py": 5,
    "indexers/java.py": 6, "indexers/jvm.py": 6, "indexers/kotlin.py": 1, "indexers/python.py": 10,
    "indexers/python_unbound.py": 1, "indexers/rust.py": 8, "indexers/typescript.py": 4,
    "languages/cfamily.py": 14, "languages/plsql.py": 9,
    "languages/sql.py": 19,
    "mark_svg.py": 11, "mcp_service.py": 1,
    "mercury.py": 6,  # the names, versions and hosts of Mercury's answer: identifiers its parsers have already separated
    "module_inventory.py": 1, "modules.py": 1,
    "premap/cmake.py": 2, "premap/compose.py": 2, "premap/dockerfile.py": 1,
    "premap/gradle.py": 1, "premap/jvm_files.py": 1, "premap/make.py": 2,
    "premap/mercury_ci.py": 1,  # the line of Node's log that names the error
    "premap/mercury_ci_files.py": 1,  # the file names each CI manager takes, as the archive's dictionary writes them
    "premap/mercury_manifests.py": 5,  # a PHP extension, an image's tag, the release a Feature installs
    "premap/sbt.py": 2, "premap/uv.py": 1,
    "premap/shell.py": 1,  # GitHub's `${{ }}` in a step's text, which no shell grammar has (`EXPRESSION`)
    "premap/module_graph.py": 1,  # the digest of an image, as Docker's own pattern reads it: an identifier
    "preparation/__init__.py": 4, "registry_build.py": 6, "repository.py": 3,
    "retrieval.py": 4, "review_experience.py": 2, "review_roster.py": 28, "run_store.py": 1, "semantic_map.py": 3,
    "semantic_store.py": 1, "service_registry.py": 1, "snapshot.py": 2,
    "symbols_at.py": 1, "system_map.py": 2, "tree_scope.py": 2, "usage_finder.py": 1,
}


def uses(path: Path) -> int:
    """The calls of the `re` module in a file."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return sum(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
               and isinstance(node.func.value, ast.Name) and node.func.value.id == "re" and node.func.attr in USES
               for node in ast.walk(tree))


def test_no_file_of_the_core_has_more_regular_expressions_than_it_had():
    found = {path.relative_to(CORE).as_posix(): uses(path) for path in sorted(CORE.rglob("*.py"))}
    grown = {name: (count, ALLOWED.get(name, 0)) for name, count in found.items() if count > ALLOWED.get(name, 0)}
    assert grown == {}, f"more regular expressions than allowed (found, allowed): {grown}"
    formats_found = {path.relative_to(FORMATS).as_posix(): uses(path) for path in sorted(FORMATS.rglob("*.py"))}
    formats_grown = {name: (count, FORMATS_ALLOWED.get(name, 0)) for name, count in formats_found.items()
                     if count > FORMATS_ALLOWED.get(name, 0)}
    assert formats_grown == {}, f"more regular expressions in daodan/formats than allowed: {formats_grown}"


def test_the_count_only_goes_down():
    assert sum(ALLOWED.values()) <= 406
    assert sum(FORMATS_ALLOWED.values()) <= 7  # Linguist's path expressions moved here from file_inventory.py
    assert sum(ALLOWED.values()) + sum(FORMATS_ALLOWED.values()) <= 421
