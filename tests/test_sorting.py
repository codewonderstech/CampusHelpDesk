"""Unit tests for Day 12 manual sorting algorithms."""

import unittest

from algorithms.sorting import (
    bubble_sort,
    insertion_sort,
    selection_sort,
)
from models.service_request import ServiceRequest


def _make_request(req_id: str, priority: str) -> ServiceRequest:
    """Create a ServiceRequest fixture with ID and priority."""
    return ServiceRequest(
        request_id=req_id,
        requester_name="Student",
        department="CSE",
        category="IT Support",
        location="Lab 1",
        description="Issue description",
        priority=priority,
    )


class TestSortingAlgorithms(unittest.TestCase):
    """Tests for Bubble, Selection, and Insertion Sort."""

    ALL_SORTS = (bubble_sort, selection_sort, insertion_sort)

    def test_empty_list_for_all_algorithms(self) -> None:
        """Sorting an empty list returns a new empty list."""
        for sort_fn in self.ALL_SORTS:
            with self.subTest(algorithm=sort_fn.__name__):
                original: list[ServiceRequest] = []
                result = sort_fn(original, sort_by="id")
                self.assertEqual(result, [])
                self.assertIsNot(result, original)

    def test_single_element_list_for_all_algorithms(self) -> None:
        """Sorting a single-element list returns a new list with that item."""
        for sort_fn in self.ALL_SORTS:
            with self.subTest(algorithm=sort_fn.__name__):
                item = _make_request("REQ-0001", "Medium")
                original = [item]
                result = sort_fn(original, sort_by="id")
                self.assertEqual(result, [item])
                self.assertIsNot(result, original)

    def test_sort_by_request_id_for_all_algorithms(self) -> None:
        """All three algorithms sort multiple requests ascending by ID."""
        r3 = _make_request("REQ-0003", "Low")
        r1 = _make_request("REQ-0001", "Critical")
        r4 = _make_request("REQ-0004", "High")
        r2 = _make_request("REQ-0002", "Medium")

        for sort_fn in self.ALL_SORTS:
            with self.subTest(algorithm=sort_fn.__name__):
                original = [r3, r1, r4, r2]
                snapshot = list(original)
                sorted_reqs = sort_fn(original, sort_by="id")
                self.assertEqual(
                    [req.request_id for req in sorted_reqs],
                    ["REQ-0001", "REQ-0002", "REQ-0003", "REQ-0004"],
                )
                # Original collection must remain completely unchanged.
                self.assertEqual(original, snapshot)
                self.assertIsNot(sorted_reqs, original)

    def test_sort_by_priority_critical_to_low_for_all_algorithms(self) -> None:
        """All three algorithms sort strictly Critical -> High -> Medium -> Low."""
        low = _make_request("REQ-0001", "Low")
        medium = _make_request("REQ-0002", "Medium")
        critical = _make_request("REQ-0003", "Critical")
        high = _make_request("REQ-0004", "High")

        for sort_fn in self.ALL_SORTS:
            with self.subTest(algorithm=sort_fn.__name__):
                original = [low, medium, critical, high]
                snapshot = list(original)
                sorted_reqs = sort_fn(original, sort_by="priority")
                self.assertEqual(
                    [req.priority for req in sorted_reqs],
                    ["Critical", "High", "Medium", "Low"],
                )
                # Original collection must remain completely unchanged.
                self.assertEqual(original, snapshot)
                self.assertIsNot(sorted_reqs, original)

    def test_invalid_sort_key_raises_value_error(self) -> None:
        """Unsupported sort_by values raise ValueError."""
        sample = [_make_request("REQ-0001", "Low")]
        for sort_fn in self.ALL_SORTS:
            with self.subTest(algorithm=sort_fn.__name__):
                with self.assertRaises(ValueError):
                    sort_fn(sample, sort_by="department")


if __name__ == "__main__":
    unittest.main()
