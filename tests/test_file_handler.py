"""Unit tests for JSON persistence and file error handling (Day 9).

Uses temporary directories so the project's actual data/requests.json file
is never modified or deleted during automated test runs.
"""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main
from models.service_request import ServiceRequest
from services.request_manager import create_request
from utils.file_handler import StorageError, load_requests, save_requests


class TestFileHandler(unittest.TestCase):
    """Tests for load_requests and save_requests."""

    def test_missing_json_file_returns_empty_list(self) -> None:
        """Missing JSON file starts cleanly with an empty list."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_path = Path(tmp_dir) / "requests.json"
            loaded = load_requests(missing_path)
            self.assertEqual(loaded, [])

    def test_save_and_reload_requests_preserves_data_and_unique_ids(
        self,
    ) -> None:
        """Saved records reload accurately and next ID stays unique."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_file = Path(tmp_dir) / "nested" / "requests.json"
            original = [
                ServiceRequest(
                    request_id="REQ-0001",
                    requester_name="Ananya",
                    department="CSE",
                    category="IT Support",
                    location="Lab 204",
                    description="Projector issue",
                    priority="High",
                    status="In Progress",
                ),
                ServiceRequest(
                    request_id="REQ-0003",
                    requester_name="Vikram",
                    department="Civil",
                    category="Hostel",
                    location="Block C",
                    description="Pipe leak",
                    priority="Critical",
                    status="Pending",
                ),
            ]

            save_requests(original, data_file)
            self.assertTrue(data_file.exists())

            reloaded = load_requests(data_file)
            self.assertEqual(len(reloaded), 2)
            self.assertEqual(
                [req.to_dict() for req in reloaded],
                [req.to_dict() for req in original],
            )

            next_req = create_request(
                reloaded,
                requester_name="Meera",
                department="MBA",
                category="Library",
                location="Floor 2",
                description="Scanner jam",
                priority="Low",
            )
            self.assertEqual(next_req.request_id, "REQ-0004")

    def test_corrupted_json_raises_storage_error(self) -> None:
        """Invalid JSON syntax raises StorageError with clear message."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_file = Path(tmp_dir) / "requests.json"
            bad_file.write_text("{not valid json", encoding="utf-8")

            with self.assertRaises(StorageError) as ctx:
                load_requests(bad_file)
            self.assertIn("Invalid or corrupted JSON", str(ctx.exception))

    def test_non_list_json_raises_storage_error(self) -> None:
        """Top-level JSON object instead of array raises StorageError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_file = Path(tmp_dir) / "requests.json"
            bad_file.write_text(
                json.dumps({"request_id": "REQ-0001"}), encoding="utf-8"
            )

            with self.assertRaises(StorageError) as ctx:
                load_requests(bad_file)
            self.assertIn("expected a JSON array", str(ctx.exception))

    def test_invalid_record_structure_raises_storage_error(self) -> None:
        """Records with missing keys or unsupported status raise StorageError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_file = Path(tmp_dir) / "requests.json"
            bad_records = [
                {
                    "request_id": "REQ-0001",
                    "requester_name": "Asha",
                    "department": "CSE",
                    "category": "IT Support",
                    "location": "Lab 1",
                    "description": "No internet",
                    "priority": "High",
                    "status": "InvalidStatus",
                }
            ]
            bad_file.write_text(json.dumps(bad_records), encoding="utf-8")

            with self.assertRaises(StorageError) as ctx:
                load_requests(bad_file)
            self.assertIn("Invalid request record", str(ctx.exception))

    def test_duplicate_request_ids_in_json_raises_storage_error(self) -> None:
        """Duplicate request IDs in JSON are rejected on load."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bad_file = Path(tmp_dir) / "requests.json"
            record = ServiceRequest(
                "REQ-0001", "Asha", "CSE", "IT Support", "Lab 1", "Wi-Fi", "Low"
            ).to_dict()
            bad_file.write_text(
                json.dumps([record, record]), encoding="utf-8"
            )

            with self.assertRaises(StorageError) as ctx:
                load_requests(bad_file)
            self.assertIn("Duplicate request ID", str(ctx.exception))

    def test_permission_error_on_load_and_save_raises_storage_error(
        self,
    ) -> None:
        """PermissionError during read or write is wrapped in StorageError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            target = Path(tmp_dir) / "requests.json"
            target.write_text("[]", encoding="utf-8")

            with patch.object(
                Path, "read_text", side_effect=PermissionError("Access denied")
            ):
                with self.assertRaises(StorageError) as read_ctx:
                    load_requests(target)
            self.assertIn("Permission denied", str(read_ctx.exception))

            with patch.object(
                Path, "open", side_effect=PermissionError("Read-only")
            ):
                with self.assertRaises(StorageError) as write_ctx:
                    save_requests([], target)
            self.assertIn("Permission denied", str(write_ctx.exception))

    def test_corrupted_file_not_overwritten_during_session(self) -> None:
        """When can_save is False due to load failure, file is left untouched."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            corrupted_file = Path(tmp_dir) / "requests.json"
            raw_corrupted = "{broken json"
            corrupted_file.write_text(raw_corrupted, encoding="utf-8")

            inputs = [
                "1", "Asha", "CSE", "1", "Lab 1", "Wi-Fi", "Low", "0"
            ]
            output = io.StringIO()
            with patch("builtins.input", side_effect=inputs):
                with redirect_stdout(output):
                    main.run_menu_loop(
                        [], data_file=corrupted_file, can_save=False
                    )

            self.assertEqual(
                corrupted_file.read_text(encoding="utf-8"), raw_corrupted
            )
            self.assertIn("Auto-save is disabled", output.getvalue())

    def test_changes_persist_across_simulated_restart(self) -> None:
        """Requests created and updated in session 1 reload in session 2."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            data_file = Path(tmp_dir) / "requests.json"

            session1_inputs = [
                "1", "Riya", "ECE", "2", "Block A", "AC broken", "High",
                "8", "REQ-0001", "In Progress",
                "0",
            ]
            with patch("builtins.input", side_effect=session1_inputs):
                with redirect_stdout(io.StringIO()):
                    main.run_menu_loop(
                        load_requests(data_file), data_file=data_file
                    )

            reloaded = load_requests(data_file)
            self.assertEqual(len(reloaded), 1)
            self.assertEqual(reloaded[0].request_id, "REQ-0001")
            self.assertEqual(reloaded[0].status, "In Progress")


if __name__ == "__main__":
    unittest.main()
