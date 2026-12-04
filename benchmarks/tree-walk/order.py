"""Does a tree-sitter query give its captures in the order of the walk? Every named type picked at once.

    python benchmarks/tree-walk/order.py c=/path/redis cpp=/path/fmt ...

For the first 60 files of each corpus: whether the query's raw order is the walk's document
order, whether it is once sorted by position (start, the longer first), and how many pairs of
neighbouring picked nodes span the very same bytes, which positions cannot order.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core.languages import _treesitter  # noqa: E402
from measure import SUFFIXES  # noqa: E402

FILES = 60


def main(argv):
    from tree_sitter import QueryCursor

    for language, folder in (item.split("=", 1) for item in argv):
        parser, grammar = _treesitter.get_parser(language)
        files = sorted(path for path in Path(folder).rglob("*") if path.suffix in SUFFIXES[language] and path.is_file())[:FILES]
        roots = [parser.parse(path.read_bytes()).root_node for path in files]
        kinds = sorted({node.type for root in roots for node in _treesitter.descendants(root, named=True)
                        if node.is_named and grammar.id_for_node_kind(node.type, True) is not None and node.type != "ERROR"})
        query = _treesitter.get_query(language, "[" + " ".join(f"({kind})" for kind in kinds) + "] @node")
        wanted, raw, by_position, same_span = frozenset(kinds), 0, 0, 0
        for root in roots:
            walked = [node for node in _treesitter.descendants(root) if node.is_named and node.type in wanted]
            captured = QueryCursor(query).captures(root).get("node", [])
            raw += captured == walked
            by_position += sorted(captured, key=lambda node: (node.start_byte, -node.end_byte)) == walked
            same_span += sum(1 for a, b in zip(walked, walked[1:]) if a.byte_range == b.byte_range)
        print(f"{language:11} files {len(files):3} types {len(kinds):3} raw order equal {raw:3} "
              f"by position equal {by_position:3} same-span pairs {same_span}")


if __name__ == "__main__":
    main(sys.argv[1:])
