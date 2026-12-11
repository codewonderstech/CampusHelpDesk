"""Unit tests for Day 14 FIFO Queue and Pending Request Processing."""

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main
from models.service_request import ServiceRequest
from services.workflow_service import (
    build_pending_queue,
    process_next_pending_request,
    sync_pending_queue,
)
from structures.queue import Queue
from utils.file_handler import load_requests, save_requests


def _make_request(req_id: str, status: str = "Pending") -> ServiceRequest:
    """Create a ServiceRequest fixture with explicit status."""
    return ServiceRequest(
        request_id=req_id,
        requester_name="Student",
        department="CSE",
        category="IT Support",
        location="Lab 1",
        description="Sample request",
        priority="Medium",
        status=status,
    )


class TestQueue(unittest.TestCase):
    """Tests for the manual list-backed FIFO Queue class."""

    def test_empty_queue_state(self) -> None:
        """New queue starts empty with size 0."""
        queue = Queue()
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size(), 0)
        self.assertEqual(queue.display(), [])

    def test_dequeue_and_front_empty_queue_safe(self) -> None:
        """Dequeue and front on an empty queue return None safely."""
        queue = Queue()
        self.assertIsNone(queue.dequeue())
        self.assertIsNone(queue.front())
        self.assertTrue(queue.is_empty())

    def test_enqueue_one_and_multiple_items_fifo(self) -> None:
        """Enqueueing and dequeuing follow First In, First Out order."""
        queue = Queue()
        queue.enqueue("REQ-0001")
        self.assertFalse(queue.is_empty())
        self.assertEqual(queue.size(), 1)
        self.assertEqual(queue.front(), "REQ-0001")

        queue.enqueue("REQ-0002")
        queue.enqueue("REQ-0003")
        self.assertEqual(queue.size(), 3)
        self.assertEqual(queue.display(), ["REQ-0001", "REQ-0002", "REQ-0003"])

        self.assertEqual(queue.dequeue(), "REQ-0001")
        self.assertEqual(queue.dequeue(), "REQ-0002")
        self.assertEqual(queue.dequeue(), "REQ-0003")
        self.assertTrue(queue.is_empty())
        self.assertEqual(queue.size(), 0)

    def test_front_does_not_remove_item(self) -> None:
        """Front returns the oldest element while preserving queue size."""
        queue = Queue()
        queue.enqueue("REQ-0001")
        queue.enqueue("REQ-0002")

        self.assertEqual(queue.front(), "REQ-0001")
        self.assertEqual(queue.size(), 2)
        self.assertEqual(queue.front(), "REQ-0001")
        self.assertEqual(queue.size(), 2)


class TestPendingProcessingWorkflow(unittest.TestCase):
    """Tests for Pending Queue startup, sync, processing, and persistence."""

    def test_build_pending_queue_preserves_creation_order(self) -> None:
        """Only Pending requests are queued in their original creation order."""
        requests = [
            _make_request("REQ-0001", status="Resolved"),
            _make_request("REQ-0002", status="Pending"),
            _make_request("REQ-0003", status="In Progress"),
            _make_request("REQ-0004", status="Pending"),
        ]
        queue = build_pending_queue(requests)
        self.assertEqual(queue.display(), ["REQ-0002", "REQ-0004"])

    def test_process_next_changes_status_and_handles_empty_queue(self) -> None:
        """Processing dequeues FIFO, sets In Progress, and handles empty."""
        requests = [
            _make_request("REQ-0001", status="Pending"),
            _make_request("REQ-0002", status="Pending"),
        ]
        queue = build_pending_queue(requests)

        first = process_next_pending_request(requests, queue)
        self.assertIsNotNone(first)
        self.assertEqual(first.request_id, "REQ-0001")
        self.assertEqual(first.status, "In Progress")
        self.assertEqual(queue.display(), ["REQ-0002"])

        second = process_next_pending_request(requests, queue)
        self.assertIsNotNone(second)
        self.assertEqual(second.request_id, "REQ-0002")
        self.assertEqual(second.status, "In Progress")
        self.assertTrue(queue.is_empty())

        # Empty queue returns None cleanly.
        self.assertIsNone(process_next_pending_request(requests, queue))

    def test_prevent_duplicate_or_stale_processing(self) -> None:
        """Stale or duplicate queue entries cannot re-process non-Pending."""
        requests = [
            _make_request("REQ-0001", status="Pending"),
            _make_request("REQ-0002", status="Pending"),
        ]
        queue = Queue()
        # Simulate duplicate and stale entries directly in the queue.
        queue.enqueue("REQ-0001")
        queue.enqueue("REQ-0001")
        queue.enqueue("REQ-9999")
        queue.enqueue("REQ-0002")

        # Mark REQ-0001 as Resolved externally before processing.
        requests[0].update_status("Resolved")

        processed = process_next_pending_request(requests, queue)
        self.assertIsNotNone(processed)
        self.assertEqual(processed.request_id, "REQ-0002")
        self.assertEqual(processed.status, "In Progress")
        self.assertEqual(requests[0].status, "Resolved")
        self.assertTrue(queue.is_empty())

    def test_sync_pending_queue_after_status_change(self) -> None:
        """Changing status via menu removes stale entries from pending queue."""
        requests = [
            _make_request("REQ-0001", status="Pending"),
            _make_request("REQ-0002", status="Pending"),
        ]
        queue = build_pending_queue(requests)

        requests[0].update_status("Closed")
        sync_pending_queue(queue, requests)
        self.assertEqual(queue.display(), ["REQ-0002"])

        # Reverting REQ-0001 back to Pending re-queues it once.
        requests[0].update_status("Pending")
        sync_pending_queue(queue, requests)
        self.assertEqual(queue.display(), ["REQ-0002", "REQ-0001"])

    def test_new_request_enqueued_and_processed_persists_across_restart(
        self,
    ) -> None:
        """Menu flow enqueues new requests, processes FIFO, and saves to JSON."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_file = Path(tmp_dir) / "requests.json"
            initial = [_make_request("REQ-0001", status="Pending")]
            save_requests(initial, data_file)

            session1_inputs = [
                "1", "Meera", "MBA", "4", "Hall 2", "Printer jam", "High",
                "16",            # View pending queue (REQ-0001, REQ-0002)
                "17",            # Process next -> REQ-0001 becomes In Progress
                "8", "REQ-0002", "Closed",  # Change REQ-0002 via option 8
                "17",            # Attempt process next -> queue now empty
                "0",
            ]
            output = io.StringIO()
            loaded = load_requests(data_file)
            pending_queue = build_pending_queue(loaded)
            with patch("builtins.input", side_effect=session1_inputs):
                with redirect_stdout(output):
                    main.run_menu_loop(
                        loaded, data_file=data_file, pending_queue=pending_queue
                    )

            text = output.getvalue()
            self.assertIn("Next in Queue (Front) : REQ-0001", text)
            self.assertIn("Pending Queue Size    : 2", text)
            self.assertIn("Processed REQ-0001: status updated from 'Pending' to 'In Progress'", text)
            self.assertIn("No pending requests available to process. Queue is empty.", text)

            # Simulated restart: reload from JSON and rebuild pending queue.
            reloaded = load_requests(data_file)
            self.assertEqual(reloaded[0].status, "In Progress")
            self.assertEqual(reloaded[1].status, "Closed")
            restarted_queue = build_pending_queue(reloaded)
            self.assertTrue(restarted_queue.is_empty())


if __name__ == "__main__":
    unittest.main()
