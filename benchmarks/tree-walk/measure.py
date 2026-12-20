"""Pick nodes of given types from syntax trees: Daodan's walk against a tree-sitter query.

    python benchmarks/tree-walk/measure.py results/out.json c=/path/redis cpp=/path/fmt ...

For every file of a corpus the tree is parsed once (not timed); then the nodes of each
pick are collected twice, by `_treesitter.descendants` and by `_treesitter.query_captures`,
the best of `REPEATS` runs each, every run on trees parsed afresh. The two answers are compared node by node.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core.languages import _treesitter  # noqa: E402

REPEATS = 5
MAX_FILES = 400
SUFFIXES = {"c": (".c", ".h"), "cpp": (".cc", ".cpp", ".h"), "kotlin": (".kt",), "rust": (".rs",),
            "typescript": (".ts",), "javascript": (".js", ".jsx")}
FUNCTIONS = ("function_declaration", "function_expression", "arrow_function", "method_definition",
             "generator_function", "generator_function_declaration")
COMMENTS = ("comment", "line_comment", "block_comment", "multiline_comment")
# The picks of the walks that `docs/architecture/README.md` lists as "every node, pick by type".
PICKS = {
    "c": {"calls (dynamic/callgrind.py)": ("call_expression",),
          "macros (languages/semantic.py)": ("preproc_function_def",), "comments": COMMENTS},
    "cpp": {"lambdas (indexers/clang.py)": ("lambda_expression",), "comments": COMMENTS},
    "kotlin": {"operators (indexers/kotlin.py)": ("indexing_suffix", "for_statement", "property_delegate",
                                                  "multi_variable_declaration"), "comments": COMMENTS},
    "rust": {"modules (indexers/rust.py)": ("mod_item",), "comments": COMMENTS},
    "typescript": {"functions (entries.py)": FUNCTIONS, "comments": COMMENTS},
    "javascript": {"functions (entries.py)": FUNCTIONS, "comments": COMMENTS},
}


def best(run, trees):
    """The best time of `run` over fresh trees: tree-sitter's Python nodes keep their children once read,
    so a second walk of the same tree costs far less than the first, the only one Daodan makes."""
    times = []
    for _ in range(REPEATS):
        roots = trees()
        started = time.perf_counter()
        answer = run(roots)
        times.append(time.perf_counter() - started)
    return min(times), answer


def key(node):
    return node.start_byte, node.end_byte, node.type


def measure(language: str, folder: Path) -> dict:
    parser, grammar = _treesitter.get_parser(language)
    files = sorted(path for path in folder.rglob("*") if path.suffix in SUFFIXES[language] and path.is_file())[:MAX_FILES]
    sources = [path.read_bytes() for path in files]

    def trees():
        return [parser.parse(source).root_node for source in sources]

    nodes = sum(1 for root in trees() for _ in _treesitter.descendants(root))
    out = {"corpus": folder.name, "files": len(files), "nodes": nodes, "picks": {}}
    for name, types in PICKS[language].items():
        # A query naming a node type the grammar lacks does not compile: the types are filtered per grammar.
        known = tuple(kind for kind in types if grammar.id_for_node_kind(kind, True) is not None)
        wanted = frozenset(known)
        query = "[" + " ".join(f"({kind})" for kind in known) + "] @node"
        walk_time, walked = best(lambda roots: [[node for node in _treesitter.descendants(root) if node.type in wanted]
                                                for root in roots], trees)
        query_time, queried = best(lambda roots: [_treesitter.query_captures(language, query, root).get("node", [])
                                                  for root in roots], trees)
        same = all(sorted(map(key, a)) == sorted(map(key, b)) for a, b in zip(walked, queried))
        out["picks"][name] = {"types": list(known), "found": sum(map(len, walked)), "same_nodes": same,
                              "walk_seconds": round(walk_time, 4), "query_seconds": round(query_time, 4),
                              "query_over_walk": round(query_time / walk_time, 3) if walk_time else 0.0}
    return out


def main(argv):
    target, corpora = Path(argv[0]), [item.split("=", 1) for item in argv[1:]]
    results = {language: measure(language, Path(folder)) for language, folder in corpora}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    for language, result in results.items():
        for name, pick in result["picks"].items():
            print(f"{language:11} {result['files']:4} files {result['nodes']:8} nodes  {name:34} found {pick['found']:6} "
                  f"same {pick['same_nodes']!s:5} walk {pick['walk_seconds']:.3f}s query {pick['query_seconds']:.3f}s "
                  f"x{pick['query_over_walk']}")


if __name__ == "__main__":
    main(sys.argv[1:])
