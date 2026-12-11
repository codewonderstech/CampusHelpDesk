"""Unit tests for Day 11 traversal analysis and Day 12 searching algorithms."""

import unittest

from algorithms.analysis import (
    count_requests_by_priority,
    count_requests_by_status,
    demonstrate_traversal,
    traverse_requests,
)
from algorithms.searching import (
    binary_search,
    binary_search_with_steps,
    is_sorted_by_id,
    linear_search,
    linear_search_with_steps,
)
from models.service_request import ServiceRequest


def _make_request(
    req_id: str,
    requester: str = "Student",
    priority: str = "Medium",
    status: str = "Pending",
) -> ServiceRequest:
    """Create a ServiceRequest fixture with minimal boilerplate."""
    return ServiceRequest(
        request_id=req_id,
        requester_name=requester,
        department="CSE",
        category="IT Support",
        location="Lab 1",
        description="Sample issue",
        priority=priority,
        status=status,
    )


class TestTraversalAnalysis(unittest.TestCase):
    """Tests for Day 11 linear traversal and counting functions."""

    def test_traversal_and_counts_on_multiple_requests(self) -> None:
        """Traversal inspects every element once and computes accurate counts."""
        requests = [
            _make_request("REQ-0001", priority="High", status="Pending"),
            _make_request("REQ-0002", priority="Critical", status="In Progress"),
            _make_request("REQ-0003", priority="High", status="Resolved"),
        ]

        visited, examined = traverse_requests(requests)
        self.assertEqual(visited, ["REQ-0001", "REQ-0002", "REQ-0003"])
        self.assertEqual(examined, 3)

        status_counts, status_examined = count_requests_by_status(requests)
        self.assertEqual(status_examined, 3)
        self.assertEqual(
            status_counts,
            {"Pending": 1, "In Progress": 1, "Resolved": 1, "Closed": 0},
        )

        priority_counts, priority_examined = count_requests_by_priority(
            requests
        )
        self.assertEqual(priority_examined, 3)
        self.assertEqual(
            priority_counts,
            {"Low": 0, "Medium": 0, "High": 2, "Critical": 1},
        )

        demo = demonstrate_traversal(requests)
        self.assertEqual(demo["total_elements"], 3)
        self.assertEqual(demo["elements_examined"], 3)

    def test_traversal_on_empty_list(self) -> None:
        """Empty list examines 0 elements cleanly."""
        demo = demonstrate_traversal([])
        self.assertEqual(demo["total_elements"], 0)
        self.assertEqual(demo["elements_examined"], 0)
        self.assertEqual(demo["visited_ids"], [])


class TestLinearSearch(unittest.TestCase):
    """Tests for manual linear_search implementation."""

    def test_successful_linear_search_unsorted(self) -> None:
        """Linear search finds matching ID even when list is unsorted."""
        requests = [
            _make_request("REQ-0005"),
            _make_request("REQ-0001"),
            _make_request("REQ-0003"),
        ]
        match, steps = linear_search_with_steps(requests, "req-0003")
        self.assertIsNotNone(match)
        self.assertEqual(match.request_id, "REQ-0003")
        self.assertEqual(steps, 3)
        self.assertEqual(linear_search(requests, "REQ-0001").request_id, "REQ-0001")

    def test_unsuccessful_linear_search(self) -> None:
        """Linear search returns None when ID is absent, blank, or list empty."""
        requests = [_make_request("REQ-0002"), _make_request("REQ-0001")]
        self.assertIsNone(linear_search(requests, "REQ-9999"))
        self.assertIsNone(linear_search(requests, "   "))
        self.assertIsNone(linear_search([], "REQ-0001"))

    def test_linear_search_duplicate_ids_returns_first(self) -> None:
        """Linear search returns the first matching record for duplicate IDs."""
        first = _make_request("REQ-0002", requester="First User")
        second = _make_request("REQ-0002", requester="Second User")
        match = linear_search([_make_request("REQ-0001"), first, second], "REQ-0002")
        self.assertIs(match, first)


class TestBinarySearch(unittest.TestCase):
    """Tests for manual binary_search implementation."""

    def test_successful_binary_search(self) -> None:
        """Binary search finds existing IDs on sorted request list."""
        requests = [
            _make_request("REQ-0001"),
            _make_request("REQ-0002"),
            _make_request("REQ-0004"),
            _make_request("REQ-0007"),
            _make_request("REQ-0010"),
        ]
        match, steps = binary_search_with_steps(requests, "req-0007")
        self.assertIsNotNone(match)
        self.assertEqual(match.request_id, "REQ-0007")
        self.assertLessEqual(steps, 3)
        self.assertEqual(binary_search(requests, "REQ-0001").request_id, "REQ-0001")

    def test_unsuccessful_binary_search(self) -> None:
        """Binary search returns None when target ID is not present."""
        requests = [
            _make_request("REQ-0001"),
            _make_request("REQ-0003"),
            _make_request("REQ-0005"),
        ]
        self.assertIsNone(binary_search(requests, "REQ-0004"))
        self.assertIsNone(binary_search(requests, "REQ-9999"))

    def test_binary_search_empty_input(self) -> None:
        """Binary search handles an empty list cleanly."""
        self.assertIsNone(binary_search([], "REQ-0001"))

    def test_binary_search_single_element(self) -> None:
        """Binary search handles single-element list for hit and miss."""
        only_item = _make_request("REQ-0001")
        self.assertIs(binary_search([only_item], "REQ-0001"), only_item)
        self.assertIsNone(binary_search([only_item], "REQ-0002"))

    def test_binary_search_rejects_unsorted_input(self) -> None:
        """Binary search raises ValueError instead of assuming input is sorted."""
        unsorted = [_make_request("REQ-0003"), _make_request("REQ-0001")]
        self.assertFalse(is_sorted_by_id(unsorted))
        with self.assertRaises(ValueError):
            binary_search(unsorted, "REQ-0001")

    def test_binary_search_duplicate_ids_returns_first_occurrence(self) -> None:
        """Binary search deterministically returns the first duplicate match."""
        first = _make_request("REQ-0002", requester="First")
        second = _make_request("REQ-0002", requester="Second")
        third = _make_request("REQ-0002", requester="Third")
        sorted_with_dups = [
            _make_request("REQ-0001"),
            first,
            second,
            third,
            _make_request("REQ-0005"),
        ]
        match = binary_search(sorted_with_dups, "REQ-0002")
        self.assertIs(match, first)


if __name__ == "__main__":
    unittest.main()
