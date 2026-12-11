"""Unit tests for Day 16 educational recursion functions."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from algorithms.recursion import (
    iterative_count,
    iterative_linked_list_count,
    iterative_linked_list_traversal,
    iterative_sum,
    recursive_count,
    recursive_linked_list_count,
    recursive_linked_list_traversal,
    recursive_sum,
)
from models.service_request import ServiceRequest
from structures.linked_list import SinglyLinkedList


class TestRecursionAlgorithms(unittest.TestCase):
    """Tests for sequence and linked-list recursion vs. iterative methods."""

    def test_empty_collections_base_cases(self) -> None:
        """Empty lists and None nodes trigger base cases cleanly."""
        empty_ll = SinglyLinkedList()
        self.assertEqual(recursive_count([]), 0)
        self.assertEqual(iterative_count([]), 0)
        self.assertEqual(recursive_sum([]), 0)
        self.assertEqual(iterative_sum([]), 0)
        self.assertEqual(recursive_linked_list_count(empty_ll.head), 0)
        self.assertEqual(iterative_linked_list_count(empty_ll.head), 0)
        self.assertEqual(recursive_linked_list_traversal(empty_ll.head), [])
        self.assertEqual(iterative_linked_list_traversal(empty_ll.head), [])

    def test_single_element_collections(self) -> None:
        """Single-element lists and 1-node linked lists match iterative."""
        ll = SinglyLinkedList()
        ll.insert_at_end("REQ-0001")

        self.assertEqual(recursive_count(["REQ-0001"]), 1)
        self.assertEqual(recursive_count(["REQ-0001"]), iterative_count(["REQ-0001"]))
        self.assertEqual(recursive_sum([42]), 42)
        self.assertEqual(recursive_sum([42]), iterative_sum([42]))
        self.assertEqual(recursive_linked_list_count(ll.head), 1)
        self.assertEqual(
            recursive_linked_list_count(ll.head),
            iterative_linked_list_count(ll.head),
        )
        self.assertEqual(recursive_linked_list_traversal(ll.head), ["REQ-0001"])

    def test_multiple_elements_and_non_mutation(self) -> None:
        """Multi-element sequences and linked lists match and stay intact."""
        items = ["REQ-0001", "REQ-0002", "REQ-0003", "REQ-0004"]
        numbers = [5, 10, 15, 20]
        ll = SinglyLinkedList()
        for item in items:
            ll.insert_at_end(item)

        self.assertEqual(recursive_count(items), iterative_count(items))
        self.assertEqual(recursive_count(items), 4)

        self.assertEqual(recursive_sum(numbers), iterative_sum(numbers))
        self.assertEqual(recursive_sum(numbers), 50)

        self.assertEqual(
            recursive_linked_list_count(ll.head),
            iterative_linked_list_count(ll.head),
        )
        self.assertEqual(recursive_linked_list_count(ll.head), 4)

        traversed = recursive_linked_list_traversal(ll.head)
        self.assertEqual(traversed, iterative_linked_list_traversal(ll.head))
        self.assertEqual(traversed, items)
        # Linked list must not be modified by recursive traversal.
        self.assertEqual(ll.size(), 4)
        self.assertEqual(ll.traverse(), items)

    def test_menu_recursion_demo_option(self) -> None:
        """Menu option 21 displays iterative vs. recursive outputs."""
        requests = [
            ServiceRequest(
                "REQ-0001", "Asha", "CSE", "IT Support", "Lab 1", "Wi-Fi", "High"
            ),
            ServiceRequest(
                "REQ-0002", "Rohan", "Civil", "Hostel", "Block C", "Leak", "Low"
            ),
        ]
        output = io.StringIO()
        with patch("builtins.input", side_effect=["21", "0"]):
            with redirect_stdout(output):
                main.run_menu_loop(requests)

        text = output.getvalue()
        self.assertIn("Day 16: Recursion & Iterative Comparison Demo", text)
        self.assertIn("Iterative Count      : 2", text)
        self.assertIn("Recursive Count      : 2", text)
        self.assertIn("Iterative Sum        : 3", text)
        self.assertIn("Recursive Sum        : 3", text)
        self.assertIn("Linked-List Count    : 2", text)
        self.assertIn("Recursive Traversal  : ['REQ-0001', 'REQ-0002']", text)


if __name__ == "__main__":
    unittest.main()
