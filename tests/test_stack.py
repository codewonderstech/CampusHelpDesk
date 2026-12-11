"""Unit tests for Day 13 Stack (LIFO) and Recently Viewed History."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from models.service_request import ServiceRequest
from services.workflow_service import MAX_RECENT_HISTORY, record_recently_viewed
from structures.stack import Stack


class TestStack(unittest.TestCase):
    """Tests for the manual list-backed Stack class."""

    def test_empty_stack_state(self) -> None:
        """New stack starts empty with size 0."""
        stack = Stack()
        self.assertTrue(stack.is_empty())
        self.assertEqual(stack.size(), 0)
        self.assertEqual(stack.display(), [])

    def test_pop_and_peek_empty_stack_safe(self) -> None:
        """Pop and peek on an empty stack return None without crashing."""
        stack = Stack()
        self.assertIsNone(stack.pop())
        self.assertIsNone(stack.peek())
        self.assertTrue(stack.is_empty())

    def test_push_one_and_multiple_items_lifo(self) -> None:
        """Pushing items and popping follows Last In, First Out order."""
        stack = Stack()
        stack.push("REQ-0001")
        self.assertFalse(stack.is_empty())
        self.assertEqual(stack.size(), 1)
        self.assertEqual(stack.peek(), "REQ-0001")

        stack.push("REQ-0002")
        stack.push("REQ-0003")
        self.assertEqual(stack.size(), 3)
        self.assertEqual(stack.display(), ["REQ-0003", "REQ-0002", "REQ-0001"])

        self.assertEqual(stack.pop(), "REQ-0003")
        self.assertEqual(stack.pop(), "REQ-0002")
        self.assertEqual(stack.pop(), "REQ-0001")
        self.assertTrue(stack.is_empty())
        self.assertEqual(stack.size(), 0)

    def test_peek_does_not_remove_item(self) -> None:
        """Peek returns the top element while preserving stack size."""
        stack = Stack()
        stack.push("REQ-0001")
        stack.push("REQ-0002")

        self.assertEqual(stack.peek(), "REQ-0002")
        self.assertEqual(stack.size(), 2)
        self.assertEqual(stack.peek(), "REQ-0002")
        self.assertEqual(stack.size(), 2)


class TestRecentlyViewedHistory(unittest.TestCase):
    """Tests for Stack integration with Recently Viewed Requests."""

    def test_maximum_history_size_of_10(self) -> None:
        """Recording more than 10 entries retains only the 10 most recent."""
        stack = Stack()
        for num in range(1, 13):
            record_recently_viewed(stack, f"REQ-{num:04d}")

        self.assertEqual(MAX_RECENT_HISTORY, 10)
        self.assertEqual(stack.size(), 10)
        self.assertEqual(stack.peek(), "REQ-0012")
        self.assertEqual(
            stack.display(),
            [f"REQ-{num:04d}" for num in range(12, 2, -1)],
        )

    def test_menu_view_history_repeated_nonexistent_and_pop(self) -> None:
        """Viewing by ID records valid/repeated views, ignores missing, pops."""
        requests = [
            ServiceRequest(
                "REQ-0001", "Asha", "CSE", "IT Support", "Lab 1", "Wi-Fi", "High"
            ),
            ServiceRequest(
                "REQ-0002", "Rohan", "Civil", "Hostel", "Block C", "Tap", "Low"
            ),
        ]
        inputs = [
            "3", "REQ-0001",   # View REQ-0001
            "3", "REQ-9999",   # Nonexistent -> not added
            "3", "REQ-0002",   # View REQ-0002
            "3", "REQ-0001",   # Repeated view allowed
            "14",              # Display recently viewed (LIFO)
            "15",              # Pop most recent (REQ-0001)
            "15",              # Pop next (REQ-0002)
            "15",              # Pop next (REQ-0001)
            "15",              # Pop empty stack safely
            "0",               # Exit
        ]
        output = io.StringIO()
        recent_stack = Stack()
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                main.run_menu_loop(requests, recent_stack=recent_stack)

        text = output.getvalue()
        self.assertIn("No service request found with ID 'REQ-9999'.", text)
        self.assertIn("Most Recent (Peek) : REQ-0001", text)
        self.assertIn("History Entries    : 3 (max 10)", text)
        self.assertIn("Removed 'REQ-0001' from the top of history.", text)
        self.assertIn("Removed 'REQ-0002' from the top of history.", text)
        self.assertIn("Recently viewed history is already empty.", text)
        self.assertTrue(recent_stack.is_empty())


if __name__ == "__main__":
    unittest.main()
