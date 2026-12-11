"""Unit tests for Day 15 Singly Linked List and Status Audit Trail."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main
from models.service_request import ServiceRequest
from services.audit_service import get_audit_entries, search_audit_trail_by_id
from services.request_manager import update_request_status
from services.workflow_service import (
    build_pending_queue,
    process_next_pending_request,
)
from structures.linked_list import SinglyLinkedList
from utils.file_handler import save_requests


def _make_request(req_id: str, status: str = "Pending") -> ServiceRequest:
    """Create a ServiceRequest fixture with explicit status."""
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


class TestSinglyLinkedList(unittest.TestCase):
    """Tests for the manual Node-based SinglyLinkedList class."""

    def test_empty_list_behavior(self) -> None:
        """New linked list is empty with size 0 and safe operations."""
        ll = SinglyLinkedList()
        self.assertTrue(ll.is_empty())
        self.assertEqual(ll.size(), 0)
        self.assertEqual(ll.traverse(), [])
        self.assertFalse(ll.delete_by_value("REQ-0001"))
        self.assertIsNone(ll.search("REQ-0001"))
        self.assertIn("Empty linked list", ll.display())

    def test_insert_at_beginning_end_and_multiple(self) -> None:
        """Insertions at beginning and end maintain order, links, and size."""
        ll = SinglyLinkedList()
        ll.insert_at_beginning("B")
        self.assertEqual(ll.size(), 1)
        self.assertEqual(ll.traverse(), ["B"])

        ll.insert_at_end("C")
        ll.insert_at_beginning("A")
        ll.insert_at_end("D")

        self.assertFalse(ll.is_empty())
        self.assertEqual(ll.size(), 4)
        self.assertEqual(ll.traverse(), ["A", "B", "C", "D"])
        self.assertEqual(ll.display(), "A -> B -> C -> D -> None")

    def test_delete_head_middle_last_and_nonexistent(self) -> None:
        """Deletion handles head, middle, last, and missing values cleanly."""
        ll = SinglyLinkedList()
        for item in ("A", "B", "C", "D"):
            ll.insert_at_end(item)

        self.assertFalse(ll.delete_by_value("Z"))
        self.assertEqual(ll.size(), 4)

        # Delete head node
        self.assertTrue(ll.delete_by_value("A"))
        self.assertEqual(ll.traverse(), ["B", "C", "D"])
        self.assertEqual(ll.size(), 3)

        # Delete middle node
        self.assertTrue(ll.delete_by_value("C"))
        self.assertEqual(ll.traverse(), ["B", "D"])
        self.assertEqual(ll.size(), 2)

        # Delete last node
        self.assertTrue(ll.delete_by_value("D"))
        self.assertEqual(ll.traverse(), ["B"])
        self.assertEqual(ll.size(), 1)

        # Delete final remaining node
        self.assertTrue(ll.delete_by_value("B"))
        self.assertTrue(ll.is_empty())
        self.assertEqual(ll.size(), 0)
        self.assertEqual(ll.traverse(), [])

    def test_search_existing_and_nonexistent(self) -> None:
        """Search finds existing values and returns None for missing values."""
        ll = SinglyLinkedList()
        ll.insert_at_end("REQ-0001")
        ll.insert_at_end("REQ-0002")

        self.assertEqual(ll.search("REQ-0002"), "REQ-0002")
        self.assertIsNone(ll.search("REQ-9999"))


class TestStatusAuditTrail(unittest.TestCase):
    """Tests for session-scoped linked-list status audit trail integration."""

    def test_manual_and_queue_changes_audited_in_chronological_order(
        self,
    ) -> None:
        """Both manual updates and FIFO processing append audit entries."""
        requests = [
            _make_request("REQ-0001", "Pending"),
            _make_request("REQ-0002", "Pending"),
        ]
        queue = build_pending_queue(requests)
        audit_trail = SinglyLinkedList()

        # Queue processing: REQ-0001 Pending -> In Progress
        processed = process_next_pending_request(
            requests, queue, audit_trail=audit_trail
        )
        self.assertIsNotNone(processed)

        # Manual update: REQ-0001 In Progress -> Resolved
        update_request_status(
            requests, "REQ-0001", "Resolved", audit_trail=audit_trail
        )

        # Manual update: REQ-0002 Pending -> Closed
        update_request_status(
            requests, "REQ-0002", "Closed", audit_trail=audit_trail
        )

        entries = get_audit_entries(audit_trail)
        self.assertEqual(audit_trail.size(), 3)
        self.assertEqual(
            [(e["request_id"], e["previous_status"], e["new_status"]) for e in entries],
            [
                ("REQ-0001", "Pending", "In Progress"),
                ("REQ-0001", "In Progress", "Resolved"),
                ("REQ-0002", "Pending", "Closed"),
            ],
        )
        for entry in entries:
            self.assertTrue(entry["timestamp"])
            self.assertTrue(entry["description"])

        req1_entries = search_audit_trail_by_id(audit_trail, "req-0001")
        self.assertEqual(len(req1_entries), 2)
        self.assertEqual(search_audit_trail_by_id(audit_trail, "REQ-9999"), [])

    def test_no_audit_entry_when_status_unchanged(self) -> None:
        """Updating a request to its current status records no audit entry."""
        requests = [_make_request("REQ-0001", "Pending")]
        audit_trail = SinglyLinkedList()

        update_request_status(
            requests, "REQ-0001", "Pending", audit_trail=audit_trail
        )
        self.assertTrue(audit_trail.is_empty())
        self.assertEqual(audit_trail.size(), 0)

    def test_menu_audit_trail_search_demo_and_json_unchanged(self) -> None:
        """Menu options 18, 19, 20 work and requests.json omits audit trail."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_file = Path(tmp_dir) / "requests.json"
            requests = [
                _make_request("REQ-0001", "Pending"),
                _make_request("REQ-0002", "Pending"),
            ]
            save_requests(requests, data_file)

            inputs = [
                "17",            # Queue process REQ-0001 -> In Progress
                "8", "REQ-0001", "In Progress",  # Unchanged -> no new audit
                "8", "REQ-0001", "Resolved",     # Manual change -> audited
                "18",            # View audit trail
                "19", "REQ-0001",  # Search audit trail
                "20",            # Linked list operations demo
                "0",
            ]
            output = io.StringIO()
            audit_trail = SinglyLinkedList()
            with patch("builtins.input", side_effect=inputs):
                with redirect_stdout(output):
                    main.run_menu_loop(
                        requests,
                        data_file=data_file,
                        audit_trail=audit_trail,
                    )

            text = output.getvalue()
            self.assertIn("Total Recorded Changes: 2", text)
            self.assertIn("resets when the application restarts", text)
            self.assertIn("Audit Entries for 'REQ-0001' (chronological):", text)
            self.assertIn("Singly Linked List Operations Demo", text)

            # Verify requests.json schema remains unchanged (no audit fields).
            saved_json = json.loads(data_file.read_text(encoding="utf-8"))
            self.assertEqual(len(saved_json), 2)
            self.assertNotIn("audit_trail", saved_json[0])


if __name__ == "__main__":
    unittest.main()
