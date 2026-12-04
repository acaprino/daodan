"""The one walk of a syntax tree (`_treesitter.descendants`), on a tree read by tree-sitter."""
import unittest

from daodan.core.languages import _treesitter

SOURCE = b"def outer():\n    def inner():\n        return 1\n    return 2\n"


class DescendantsTest(unittest.TestCase):
    def setUp(self):
        self.root = _treesitter.get_parser("python")[0].parse(SOURCE).root_node

    def test_document_order_is_the_order_of_the_cursor_of_tree_sitter(self):
        cursor, expected = self.root.walk(), []
        while True:
            expected.append(cursor.node)
            if cursor.goto_first_child():
                continue
            while not cursor.goto_next_sibling():
                if not cursor.goto_parent():
                    break
            else:
                continue
            break
        self.assertEqual(list(_treesitter.descendants(self.root)), expected)

    def test_a_parent_comes_before_its_children_in_both_orders(self):
        for mirrored in (False, True):
            seen = set()
            for node in _treesitter.descendants(self.root, mirrored=mirrored):
                self.assertTrue(node == self.root or node.parent.id in seen)
                seen.add(node.id)

    def test_mirrored_visits_the_same_nodes_right_to_left(self):
        forward = [node.id for node in _treesitter.descendants(self.root)]
        mirrored = [node.id for node in _treesitter.descendants(self.root, mirrored=True)]
        self.assertEqual(sorted(forward), sorted(mirrored))
        returns = [node.start_point[0] for node in _treesitter.descendants(self.root, mirrored=True)
                   if node.type == "return_statement"]
        self.assertEqual(returns, [3, 2])

    def test_named_leaves_out_the_tokens(self):
        named = list(_treesitter.descendants(self.root, named=True))
        self.assertTrue(all(node.is_named for node in named))
        self.assertLess(len(named), len(list(_treesitter.descendants(self.root))))

    def test_a_node_not_descended_is_yielded_and_nothing_below_it(self):
        outer = self.root.named_children[0]
        body = outer.child_by_field_name("body")
        nodes = list(_treesitter.descendants(body, named=True, descend=lambda node: node.type != "function_definition"))
        self.assertIn("function_definition", [node.type for node in nodes])
        self.assertEqual([node.start_point[0] for node in nodes if node.type == "return_statement"], [3])


class NodesOfTypesTest(unittest.TestCase):
    def setUp(self):
        self.root = _treesitter.get_parser("python")[0].parse(SOURCE).root_node

    def picked(self, types):
        return [(node.type, node.start_point[0]) for node in _treesitter.nodes_of_types("python", self.root, types)]

    def test_the_query_picks_the_nodes_the_walk_picks_a_node_before_those_inside_it(self):
        types = ("function_definition", "return_statement")
        walked = [(node.type, node.start_point[0]) for node in _treesitter.descendants(self.root) if node.type in types]
        self.assertEqual(self.picked(types), walked)
        self.assertEqual(walked, [("function_definition", 0), ("function_definition", 1), ("return_statement", 2),
                                  ("return_statement", 3)])

    def test_a_type_the_grammar_lacks_is_left_out_and_does_not_break_the_query(self):
        self.assertEqual(self.picked(("return_statement", "no_such_node")), [("return_statement", 2), ("return_statement", 3)])
        self.assertEqual(self.picked(("no_such_node",)), [])

    def test_the_root_is_picked_when_its_type_is_asked(self):
        self.assertEqual(self.picked(("module",)), [("module", 0)])

    def test_without_a_compiled_query_the_walk_gives_the_same_nodes(self):
        from unittest import mock
        expected = self.picked(("return_statement",))
        with mock.patch.object(_treesitter, "get_query", return_value=None):
            self.assertEqual(self.picked(("return_statement",)), expected)


if __name__ == "__main__":
    unittest.main()
