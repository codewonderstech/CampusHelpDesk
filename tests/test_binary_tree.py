"""Unit tests for Day 17 Binary Tree (structures/binary_tree.py)."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from structures.binary_tree import BinaryTree, Node

CAMPUS_VALUES = [
    "Campus Support",
    "Technical Services",
    "Facility Services",
    "IT Support",
    "Library",
    "Maintenance",
    "Hostel",
]


def _campus_tree() -> BinaryTree:
    tree = BinaryTree()
    tree.insert_level_order(CAMPUS_VALUES)
    return tree


class TestBinaryTree(unittest.TestCase):
    """Tests for tree construction, structure, and traversals."""

    def test_node_starts_without_children(self) -> None:
        node = Node("A")
        self.assertEqual(node.data, "A")
        self.assertIsNone(node.left)
        self.assertIsNone(node.right)

    def test_empty_tree(self) -> None:
        tree = BinaryTree()
        self.assertTrue(tree.is_empty())
        self.assertIsNone(tree.root)
        self.assertEqual(tree.size(), 0)
        self.assertEqual(tree.height(), -1)
        self.assertEqual(tree.leaves(), [])
        self.assertEqual(tree.describe_structure(), [])
        self.assertEqual(tree.preorder(tree.root), [])
        self.assertEqual(tree.inorder(tree.root), [])
        self.assertEqual(tree.postorder(tree.root), [])
        self.assertIn("Empty tree", tree.display_traversals())

    def test_insert_empty_list_keeps_tree_empty(self) -> None:
        tree = BinaryTree()
        tree.insert_level_order([])
        self.assertTrue(tree.is_empty())

    def test_single_node_tree(self) -> None:
        tree = BinaryTree()
        tree.insert_level_order(["Only"])
        self.assertFalse(tree.is_empty())
        self.assertEqual(tree.root.data, "Only")
        self.assertIsNone(tree.root.left)
        self.assertIsNone(tree.root.right)
        self.assertEqual(tree.size(), 1)
        self.assertEqual(tree.height(), 0)
        self.assertEqual(tree.leaves(), ["Only"])
        self.assertEqual(tree.preorder(tree.root), ["Only"])
        self.assertEqual(tree.inorder(tree.root), ["Only"])
        self.assertEqual(tree.postorder(tree.root), ["Only"])

    def test_correct_structure_left_right_parent_leaf(self) -> None:
        tree = _campus_tree()
        root = tree.root
        self.assertEqual(root.data, "Campus Support")
        self.assertEqual(root.left.data, "Technical Services")
        self.assertEqual(root.right.data, "Facility Services")
        self.assertEqual(root.left.left.data, "IT Support")
        self.assertEqual(root.left.right.data, "Library")
        self.assertEqual(root.right.left.data, "Maintenance")
        self.assertEqual(root.right.right.data, "Hostel")
        for leaf in (
            root.left.left, root.left.right, root.right.left, root.right.right
        ):
            self.assertIsNone(leaf.left)
            self.assertIsNone(leaf.right)
        self.assertEqual(tree.size(), 7)
        self.assertEqual(tree.height(), 2)
        self.assertEqual(
            tree.leaves(), ["IT Support", "Library", "Maintenance", "Hostel"]
        )

    def test_preorder(self) -> None:
        tree = _campus_tree()
        self.assertEqual(
            tree.preorder(tree.root),
            [
                "Campus Support", "Technical Services", "IT Support",
                "Library", "Facility Services", "Maintenance", "Hostel",
            ],
        )

    def test_inorder(self) -> None:
        tree = _campus_tree()
        self.assertEqual(
            tree.inorder(tree.root),
            [
                "IT Support", "Technical Services", "Library",
                "Campus Support", "Maintenance", "Facility Services",
                "Hostel",
            ],
        )

    def test_postorder(self) -> None:
        tree = _campus_tree()
        self.assertEqual(
            tree.postorder(tree.root),
            [
                "IT Support", "Library", "Technical Services",
                "Maintenance", "Hostel", "Facility Services",
                "Campus Support",
            ],
        )

    def test_traversal_of_a_subtree_node(self) -> None:
        tree = _campus_tree()
        left_subtree = tree.root.left
        self.assertEqual(
            tree.preorder(left_subtree),
            ["Technical Services", "IT Support", "Library"],
        )

    def test_incomplete_tree_fills_left_before_right(self) -> None:
        tree = BinaryTree()
        tree.insert_level_order(["A", "B", "C", "D"])
        self.assertEqual(tree.root.left.left.data, "D")
        self.assertIsNone(tree.root.left.right)
        self.assertEqual(tree.preorder(tree.root), ["A", "B", "D", "C"])
        self.assertEqual(tree.inorder(tree.root), ["D", "B", "A", "C"])
        self.assertEqual(tree.postorder(tree.root), ["D", "B", "C", "A"])

    def test_insert_can_continue_across_calls(self) -> None:
        tree = BinaryTree()
        tree.insert_level_order(["A", "B"])
        tree.insert_level_order(["C", "D"])
        self.assertEqual(tree.preorder(tree.root), ["A", "B", "D", "C"])

    def test_describe_structure_roles(self) -> None:
        lines = _campus_tree().describe_structure()
        self.assertEqual(len(lines), 7)
        self.assertIn("role=root", lines[0])
        self.assertIn("parent=none", lines[0])
        self.assertIn("role=internal", lines[1])
        self.assertIn("role=leaf", lines[2])
        self.assertIn("parent=Technical Services", lines[2])
        self.assertIn("depth=2", lines[2])

    def test_display_traversals_text(self) -> None:
        text = _campus_tree().display_traversals()
        self.assertIn("Preorder", text)
        self.assertIn("Inorder", text)
        self.assertIn("Postorder", text)
        self.assertEqual(len(text.splitlines()), 3)

    def test_menu_option_22_binary_tree_demo(self) -> None:
        output = io.StringIO()
        with patch("builtins.input", side_effect=["22", "0"]):
            with redirect_stdout(output):
                main.run_menu_loop([])
        text = output.getvalue()
        self.assertIn("22. Binary tree demo", text)
        self.assertIn("Day 17: Binary Tree Demo", text)
        self.assertIn("Preorder  (Node, Left, Right)", text)
        self.assertIn("specific to binary trees", text)
        self.assertIn("Empty tree", text)


if __name__ == "__main__":
    unittest.main()
