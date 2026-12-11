"""Unit tests for Day 18 HashTable and the request ID index."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main
from models.service_request import ServiceRequest
from services.request_index import (
    add_request_to_index,
    build_request_index,
    find_request_indexed,
    is_request_index_current,
    rebuild_request_index,
    sync_request_index,
)
from services.request_manager import create_request, update_request_status
from structures.hash_table import HashTable, simple_bucket_index
from utils.file_handler import save_requests


def _make_request(req_id: str, status: str = "Pending") -> ServiceRequest:
    return ServiceRequest(
        request_id=req_id,
        requester_name="Student",
        department="CSE",
        category="IT Support",
        location="Lab 1",
        description="Sample issue",
        priority="Medium",
        status=status,
    )


class TestHashTable(unittest.TestCase):
    """Tests for the dictionary-backed HashTable wrapper."""

    def test_empty_table(self) -> None:
        table = HashTable()
        self.assertEqual(table.size(), 0)
        self.assertTrue(table.is_empty())
        self.assertEqual(table.display(), [])
        self.assertIsNone(table.get("missing"))
        self.assertFalse(table.contains("missing"))
        self.assertIn("empty", str(table))

    def test_insert_and_get_existing_key(self) -> None:
        table = HashTable()
        self.assertTrue(table.insert("REQ-0001", "Network"))
        self.assertEqual(table.get("REQ-0001"), "Network")
        self.assertEqual(table.size(), 1)
        self.assertFalse(table.is_empty())

    def test_get_missing_key_returns_none(self) -> None:
        table = HashTable()
        table.insert("a", 1)
        self.assertIsNone(table.get("b"))

    def test_update_existing_key(self) -> None:
        table = HashTable()
        table.insert("a", 1)
        self.assertFalse(table.insert("a", 2))  # False = updated, not new
        self.assertEqual(table.get("a"), 2)
        self.assertEqual(table.size(), 1)

    def test_delete_existing_key(self) -> None:
        table = HashTable()
        table.insert("a", 1)
        self.assertTrue(table.delete("a"))
        self.assertFalse(table.contains("a"))
        self.assertEqual(table.size(), 0)

    def test_delete_nonexistent_key(self) -> None:
        table = HashTable()
        table.insert("a", 1)
        self.assertFalse(table.delete("zzz"))
        self.assertEqual(table.size(), 1)

    def test_contains(self) -> None:
        table = HashTable()
        table.insert("a", None)  # A None value is still a stored key.
        self.assertTrue(table.contains("a"))
        self.assertFalse(table.contains("b"))

    def test_size_tracks_inserts_and_deletes(self) -> None:
        table = HashTable()
        for number in range(5):
            table.insert(number, number * 10)
        self.assertEqual(table.size(), 5)
        table.delete(2)
        self.assertEqual(table.size(), 4)

    def test_display_keys_and_clear(self) -> None:
        table = HashTable()
        table.insert("a", 1)
        table.insert("b", 2)
        self.assertEqual(table.display(), ["a -> 1", "b -> 2"])
        self.assertEqual(table.keys(), ["a", "b"])
        table.clear()
        self.assertEqual(table.size(), 0)

    def test_unhashable_key_raises_type_error(self) -> None:
        table = HashTable()
        with self.assertRaises(TypeError):
            table.insert(["list", "key"], 1)

    def test_toy_bucket_index_is_deterministic_and_shows_collision(
        self,
    ) -> None:
        self.assertEqual(
            simple_bucket_index("REQ-0001", 3),
            simple_bucket_index("REQ-0001", 3),
        )
        self.assertEqual(
            simple_bucket_index("REQ-0001", 3),
            simple_bucket_index("REQ-0004", 3),
        )
        self.assertNotEqual(
            simple_bucket_index("REQ-0001", 3),
            simple_bucket_index("REQ-0002", 3),
        )
        with self.assertRaises(ValueError):
            simple_bucket_index("REQ-0001", 0)


class TestRequestIndex(unittest.TestCase):
    """Tests for the derived request ID index."""

    def test_empty_collection_index(self) -> None:
        index = build_request_index([])
        self.assertEqual(index.size(), 0)
        self.assertIsNone(find_request_indexed(index, "REQ-0001"))
        self.assertTrue(is_request_index_current(index, []))

    def test_index_creation_and_lookup_same_object(self) -> None:
        requests = [_make_request("REQ-0001"), _make_request("REQ-0002")]
        index = build_request_index(requests)
        self.assertEqual(index.size(), 2)
        self.assertIs(find_request_indexed(index, "REQ-0002"), requests[1])

    def test_lookup_is_case_and_space_insensitive(self) -> None:
        requests = [_make_request("REQ-0001")]
        index = build_request_index(requests)
        self.assertIs(find_request_indexed(index, "  req-0001 "), requests[0])

    def test_missing_blank_and_non_string_lookup(self) -> None:
        index = build_request_index([_make_request("REQ-0001")])
        self.assertIsNone(find_request_indexed(index, "REQ-9999"))
        self.assertIsNone(find_request_indexed(index, "   "))
        self.assertIsNone(find_request_indexed(index, None))  # type: ignore[arg-type]

    def test_index_matches_linear_search(self) -> None:
        from algorithms.searching import linear_search

        requests = [_make_request(f"REQ-{n:04d}") for n in range(1, 8)]
        index = build_request_index(requests)
        for request in requests:
            self.assertIs(
                find_request_indexed(index, request.request_id),
                linear_search(requests, request.request_id),
            )

    def test_duplicate_ids_first_request_wins(self) -> None:
        first, second = _make_request("REQ-0001"), _make_request("REQ-0001")
        index = build_request_index([first, second])
        self.assertEqual(index.size(), 1)
        self.assertIs(find_request_indexed(index, "REQ-0001"), first)
        self.assertTrue(is_request_index_current(index, [first, second]))

    def test_sync_after_request_creation(self) -> None:
        requests = [_make_request("REQ-0001")]
        index = build_request_index(requests)
        new_request = create_request(
            requests, "Asha", "ECE", "Library", "Block B", "No Wi-Fi", "High"
        )
        # Stale until the new request is added to the index.
        self.assertFalse(is_request_index_current(index, requests))
        add_request_to_index(index, new_request)
        self.assertTrue(is_request_index_current(index, requests))
        self.assertIs(
            find_request_indexed(index, new_request.request_id), new_request
        )

    def test_status_update_needs_no_rebuild(self) -> None:
        requests = [_make_request("REQ-0001")]
        index = build_request_index(requests)
        update_request_status(requests, "REQ-0001", "Resolved")
        self.assertEqual(
            find_request_indexed(index, "REQ-0001").status, "Resolved"
        )
        self.assertTrue(is_request_index_current(index, requests))
        self.assertFalse(sync_request_index(index, requests))  # no rebuild

    def test_sync_rebuilds_after_removal_and_addition(self) -> None:
        requests = [_make_request("REQ-0001"), _make_request("REQ-0002")]
        index = build_request_index(requests)
        removed = requests.pop(0)
        requests.append(_make_request("REQ-0003"))
        self.assertFalse(is_request_index_current(index, requests))
        self.assertTrue(sync_request_index(index, requests))
        self.assertIsNone(find_request_indexed(index, removed.request_id))
        self.assertIsNotNone(find_request_indexed(index, "REQ-0003"))
        self.assertTrue(is_request_index_current(index, requests))

    def test_rebuild_replaces_stale_entries_in_place(self) -> None:
        index = build_request_index([_make_request("REQ-0001")])
        rebuild_request_index(index, [_make_request("REQ-0005")])
        self.assertEqual(index.keys(), ["REQ-0005"])

    def test_menu_create_request_updates_index(self) -> None:
        requests: list[ServiceRequest] = []
        index = build_request_index(requests)
        inputs = [
            "1", "Asha", "ECE", "1", "Block B", "Projector broken", "High",
            "0",
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_file = Path(tmp_dir) / "requests.json"
            with patch("builtins.input", side_effect=inputs):
                with redirect_stdout(io.StringIO()):
                    main.run_menu_loop(
                        requests, data_file=data_file, request_index=index
                    )
        self.assertEqual(index.size(), 1)
        self.assertIs(find_request_indexed(index, "REQ-0001"), requests[0])

    def test_menu_option_23_with_requests(self) -> None:
        requests = [_make_request("REQ-0001"), _make_request("REQ-0002")]
        output = io.StringIO()
        with patch("builtins.input", side_effect=["23", "req-0002", "0"]):
            with redirect_stdout(output):
                main.run_menu_loop(requests)
        text = output.getvalue()
        self.assertIn("23. Hash table & request ID index demo", text)
        self.assertIn("Day 18: Hash Table", text)
        self.assertIn("<- collision", text)
        self.assertIn("Found after 2 comparison(s)", text)
        self.assertIn("Found using 1 hash lookup", text)
        self.assertIn("canonical store", text)

    def test_menu_option_23_missing_id_and_empty_collection(self) -> None:
        output = io.StringIO()
        with patch("builtins.input", side_effect=["23", "REQ-9999", "0"]):
            with redirect_stdout(output):
                main.run_menu_loop([_make_request("REQ-0001")])
        self.assertIn("Not found", output.getvalue())
        self.assertIn("No service request found with ID 'REQ-9999'", output.getvalue())

        empty_output = io.StringIO()
        with patch("builtins.input", side_effect=["23", "0"]):
            with redirect_stdout(empty_output):
                main.run_menu_loop([])
        self.assertIn(
            "No service requests are available for the lookup comparison",
            empty_output.getvalue(),
        )

    def test_menu_demo_rebuilds_stale_index_and_json_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_file = Path(tmp_dir) / "requests.json"
            requests = [_make_request("REQ-0001")]
            save_requests(requests, data_file)
            before = data_file.read_text(encoding="utf-8")
            stale_index = HashTable()  # Deliberately out of date.
            output = io.StringIO()
            with patch("builtins.input", side_effect=["23", "REQ-0001", "0"]):
                with redirect_stdout(output):
                    main.run_menu_loop(
                        requests,
                        data_file=data_file,
                        request_index=stale_index,
                    )
            self.assertIn("was out of date and was rebuilt", output.getvalue())
            self.assertEqual(stale_index.size(), 1)
            # The index is never written to JSON.
            after = data_file.read_text(encoding="utf-8")
            self.assertEqual(json.loads(before), json.loads(after))


if __name__ == "__main__":
    unittest.main()
