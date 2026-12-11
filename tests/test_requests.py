"""Unit tests for Milestone 3 (Days 6-10): OOP, Core Features & Integration.

Covers ServiceRequest modeling, validation, request management, search,
category/priority/status filters, status updates, summary counts, and
Milestone 1/2/3 console menu flows.
"""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from models.service_request import ServiceRequest
from services.report_service import build_summary_counts
from services.request_manager import (
    create_request,
    filter_requests_by_category,
    filter_requests_by_priority,
    filter_requests_by_status,
    find_request_by_id,
    get_all_requests,
    search_requests,
    update_request_status,
)
from utils.validators import (
    validate_category,
    validate_non_empty_text,
    validate_priority,
    validate_status,
)


class TestValidators(unittest.TestCase):
    """Tests for validation helper functions."""

    def test_reject_empty_requester_name(self) -> None:
        """Empty or whitespace-only requester names must be rejected."""
        for bad_value in ("", "   ", "\t\n"):
            is_valid, message = validate_non_empty_text(
                bad_value, "Requester name"
            )
            self.assertFalse(is_valid)
            self.assertIn("cannot be empty", message)

    def test_reject_invalid_priority(self) -> None:
        """Priorities outside Low, Medium, High, Critical must be rejected."""
        for bad_priority in ("", "Urgent", "1", "Extreme"):
            is_valid, message = validate_priority(bad_priority)
            self.assertFalse(is_valid)
            self.assertIn("Low, Medium, High, Critical", message)

    def test_accept_case_insensitive_priority(self) -> None:
        """Valid priorities should normalize to standard capitalization."""
        is_valid, normalized = validate_priority("  critical ")
        self.assertTrue(is_valid)
        self.assertEqual(normalized, "Critical")

    def test_reject_invalid_category(self) -> None:
        """Categories outside the documented list must be rejected."""
        for bad_category in ("", "0", "99", "Cafeteria"):
            is_valid, _ = validate_category(bad_category)
            self.assertFalse(is_valid)

    def test_accept_category_by_number_and_name(self) -> None:
        """Categories should accept 1-based numbers or case-insensitive names."""
        valid_num, cat_from_num = validate_category("1")
        valid_name, cat_from_name = validate_category("library")
        self.assertTrue(valid_num)
        self.assertEqual(cat_from_num, "IT Support")
        self.assertTrue(valid_name)
        self.assertEqual(cat_from_name, "Library")

    def test_validate_status_allowed_and_rejected(self) -> None:
        """Status validator accepts controlled values and rejects others."""
        valid, normalized = validate_status("in progress")
        self.assertTrue(valid)
        self.assertEqual(normalized, "In Progress")

        for bad_status in ("", "Open", "Done", "1"):
            invalid, _ = validate_status(bad_status)
            self.assertFalse(invalid)


class TestServiceRequestModel(unittest.TestCase):
    """Tests for ServiceRequest OOP model and dictionary serialization."""

    def test_create_service_request_object_and_display(self) -> None:
        """ServiceRequest initializes attributes and readable string forms."""
        req = ServiceRequest(
            request_id="req-0001",
            requester_name="Ananya Sharma",
            department="CSE",
            category="IT Support",
            location="Lab 204",
            description="Projector issue",
            priority="high",
        )
        self.assertEqual(req.request_id, "REQ-0001")
        self.assertEqual(req.priority, "High")
        self.assertEqual(req.status, "Pending")
        self.assertIn("REQ-0001", str(req))
        self.assertIn("ServiceRequest(", repr(req))

    def test_to_dict_and_from_dict_round_trip(self) -> None:
        """ServiceRequest converts cleanly to/from dictionary records."""
        req = ServiceRequest(
            request_id="REQ-0005",
            requester_name="Vikram",
            department="Civil",
            category="Hostel",
            location="Hostel C",
            description="Water leak",
            priority="Critical",
            status="In Progress",
        )
        as_dict = req.to_dict()
        self.assertEqual(
            as_dict,
            {
                "request_id": "REQ-0005",
                "requester_name": "Vikram",
                "department": "Civil",
                "category": "Hostel",
                "location": "Hostel C",
                "description": "Water leak",
                "priority": "Critical",
                "status": "In Progress",
            },
        )
        rebuilt = ServiceRequest.from_dict(as_dict)
        self.assertEqual(rebuilt.to_dict(), as_dict)

    def test_from_dict_rejects_invalid_records(self) -> None:
        """from_dict rejects non-dict, missing keys, non-strings, bad values."""
        with self.assertRaises(ValueError):
            ServiceRequest.from_dict(["not", "a", "dict"])

        with self.assertRaises(ValueError):
            ServiceRequest.from_dict({"request_id": "REQ-0001"})

        with self.assertRaises(ValueError):
            ServiceRequest.from_dict(
                {
                    "request_id": "REQ-0001",
                    "requester_name": "Asha",
                    "department": "CSE",
                    "category": "IT Support",
                    "location": "Lab 1",
                    "description": "Mouse broken",
                    "priority": "Low",
                    "status": "Open",  # Unsupported status
                }
            )


class TestRequestManagerAndReports(unittest.TestCase):
    """Tests for service request operations and summary reporting."""

    def test_create_valid_request(self) -> None:
        """Creating a valid request returns a Pending ServiceRequest."""
        requests: list[ServiceRequest] = []
        created = create_request(
            requests=requests,
            requester_name="Ananya Sharma",
            department="Computer Science",
            category="IT Support",
            location="Lab 204",
            description="Projector HDMI cable is faulty.",
            priority="high",
        )
        self.assertIsInstance(created, ServiceRequest)
        self.assertEqual(len(requests), 1)
        self.assertEqual(created.request_id, "REQ-0001")
        self.assertEqual(created.priority, "High")
        self.assertEqual(created.status, "Pending")

    def test_create_request_rejects_invalid_inputs(self) -> None:
        """Blank fields, invalid priority, and invalid category raise ValueError."""
        requests: list[ServiceRequest] = []
        with self.assertRaises(ValueError):
            create_request(
                requests, "   ", "ECE", "Maintenance", "Block B", "Fan", "Medium"
            )
        with self.assertRaises(ValueError):
            create_request(
                requests, "Rahul", "Mech", "Maintenance", "Lab", "Light", "Urgent"
            )
        with self.assertRaises(ValueError):
            create_request(
                requests, "Rahul", "Mech", "Sports", "Gym", "AC issue", "Low"
            )
        self.assertEqual(requests, [])

    def test_unique_ids_preserved_with_existing_non_contiguous_records(self) -> None:
        """Next ID advances past highest existing numeric ID suffix."""
        requests = [
            ServiceRequest(
                "REQ-0002", "Asha", "CSE", "IT Support", "Lab 1", "Wi-Fi", "High"
            ),
            ServiceRequest(
                "REQ-0005", "Meera", "MBA", "Library", "Hall", "Printer", "Low"
            ),
        ]
        created = create_request(
            requests, "Kiran", "Physics", "1", "Lab 2", "Boot error", "Medium"
        )
        self.assertEqual(created.request_id, "REQ-0006")

    def test_lookup_and_search_by_id_or_requester_name(self) -> None:
        """Exact lookup and partial ID/requester search behave accurately."""
        requests: list[ServiceRequest] = []
        create_request(
            requests, "Ananya Sharma", "CSE", "IT Support", "Lab 1", "OS crash", "High"
        )
        create_request(
            requests, "Rohan Das", "Civil", "Hostel", "Room 12", "Tap leak", "Low"
        )

        self.assertIsNotNone(find_request_by_id(requests, "req-0001"))
        self.assertIsNone(find_request_by_id(requests, "REQ-9999"))

        by_id = search_requests(requests, "0002")
        self.assertEqual(len(by_id), 1)
        self.assertEqual(by_id[0].requester_name, "Rohan Das")

        by_name = search_requests(requests, "ananya")
        self.assertEqual(len(by_name), 1)
        self.assertEqual(by_name[0].request_id, "REQ-0001")

        self.assertEqual(search_requests(requests, "unknown"), [])

    def test_filters_by_category_priority_and_status(self) -> None:
        """Category, priority, and status filters return matching subsets."""
        requests: list[ServiceRequest] = []
        r1 = create_request(
            requests, "Asha", "CSE", "IT Support", "Lab 1", "Wi-Fi", "High"
        )
        create_request(
            requests, "Rohan", "Hostel", "Hostel", "Room 12", "Water", "Low"
        )
        update_request_status(requests, r1.request_id, "In Progress")

        self.assertEqual(
            len(filter_requests_by_category(requests, "IT Support")), 1
        )
        self.assertEqual(filter_requests_by_category(requests, "Library"), [])

        self.assertEqual(len(filter_requests_by_priority(requests, "High")), 1)
        self.assertEqual(filter_requests_by_priority(requests, "Critical"), [])

        self.assertEqual(
            len(filter_requests_by_status(requests, "In Progress")), 1
        )
        self.assertEqual(filter_requests_by_status(requests, "Closed"), [])

    def test_update_status_valid_and_invalid(self) -> None:
        """Controlled statuses succeed; unsupported statuses or IDs fail."""
        requests: list[ServiceRequest] = []
        create_request(
            requests, "Neha", "Admin", "Administration", "Office", "ID card", "Low"
        )
        updated = update_request_status(requests, "REQ-0001", "resolved")
        self.assertEqual(updated.status, "Resolved")

        with self.assertRaises(ValueError):
            update_request_status(requests, "REQ-0001", "Open")

        with self.assertRaises(ValueError):
            update_request_status(requests, "REQ-9999", "Closed")

    def test_summary_counts(self) -> None:
        """Summary counts accurately aggregate total, status, and priority."""
        requests: list[ServiceRequest] = []
        create_request(
            requests, "Asha", "CSE", "IT Support", "Lab 1", "Wi-Fi", "High"
        )
        create_request(
            requests, "Rohan", "Hostel", "Hostel", "Room 12", "Water", "High"
        )
        update_request_status(requests, "REQ-0002", "Resolved")

        summary = build_summary_counts(requests)
        self.assertEqual(summary["total_requests"], 2)
        self.assertEqual(
            summary["by_status"],
            {"Pending": 1, "In Progress": 0, "Resolved": 1, "Closed": 0},
        )
        self.assertEqual(
            summary["by_priority"],
            {"Low": 0, "Medium": 0, "High": 2, "Critical": 0},
        )

    def test_get_all_requests_returns_copy(self) -> None:
        """get_all_requests returns all stored ServiceRequest objects."""
        requests: list[ServiceRequest] = []
        self.assertEqual(get_all_requests(requests), [])
        create_request(
            requests, "Neha", "Admin", "Administration", "Office", "ID card", "Low"
        )
        self.assertEqual(len(get_all_requests(requests)), 1)


class TestConsoleMenuFlows(unittest.TestCase):
    """End-to-end console menu tests preserving Milestones 1-3 behavior."""

    def test_display_all_when_empty(self) -> None:
        """Option 2 with no requests displays a helpful empty message."""
        inputs = ["2", "0"]
        output = io.StringIO()
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                main.run_menu_loop([])

        text = output.getvalue()
        self.assertIn("No service requests have been raised yet.", text)
        self.assertIn("Goodbye!", text)

    def test_invalid_menu_input_foundation_status_and_clean_exit(self) -> None:
        """Invalid choices warn, Milestone 1 status works, and 0 exits cleanly."""
        inputs = ["abc", "99", "10", "0"]
        output = io.StringIO()
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                main.run_menu_loop([])

        text = output.getvalue()
        self.assertIn(
            "Invalid selection. Please enter a number from 0 to 24.", text
        )
        self.assertIn("Project Foundation Status", text)
        self.assertIn("Goodbye!", text)

    def test_algorithm_demo_menu_options(self) -> None:
        """Options 11, 12, and 13 run traversal, search compare, and sorting."""
        requests = [
            ServiceRequest(
                "REQ-0002", "Vikram", "Civil", "Hostel", "Block C", "Leak", "Low"
            ),
            ServiceRequest(
                "REQ-0001", "Ananya", "CSE", "IT Support", "Lab 1", "Wi-Fi", "Critical"
            ),
        ]
        inputs = [
            "11",        # Traversal & algorithm analysis demo
            "12",        # Compare linear vs binary search
            "REQ-0001",  # Target ID
            "13",        # Sort requests demo
            "2",         # Priority
            "4",         # Compare all three
            "0",         # Exit
        ]
        output = io.StringIO()
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                main.run_menu_loop(requests)

        text = output.getvalue()
        self.assertIn("Day 11: Linear Traversal & Big-O Analysis", text)
        self.assertIn("Elements Examined   : 2", text)
        self.assertIn("Day 12: Linear Search vs. Binary Search", text)
        self.assertIn("Linear Search (O(n))", text)
        self.assertIn("Binary Search (O(log n))", text)
        self.assertIn("Day 12: Manual Sorting Algorithms Demo", text)
        self.assertIn("Sorting Comparison on 2 request(s) (priority)", text)
        self.assertIn("original stored request order was not modified", text)
        # Original order must remain untouched.
        self.assertEqual(
            [r.request_id for r in requests], ["REQ-0002", "REQ-0001"]
        )

    def test_full_interactive_workflow_with_retries_search_filter_update(
        self,
    ) -> None:
        """Exercises create retries, view, search, filters, status, summary."""
        inputs = [
            "1",             # Raise request
            "",              # Invalid empty name -> reprompt
            "Priya Nair",    # Valid name
            "IT",            # Department
            "9",             # Invalid category -> reprompt
            "1",             # IT Support
            "Lab 301",       # Location
            "Slow PC",       # Description
            "SuperUrgent",   # Invalid priority -> reprompt
            "High",          # Valid priority
            "2",             # Display all
            "3",             # View by ID
            "REQ-0001",
            "3",             # View nonexistent ID
            "REQ-9999",
            "4",             # Search by requester name
            "priya",
            "5",             # Filter by category (match)
            "1",
            "5",             # Filter by category (no match)
            "4",
            "6",             # Filter by priority (match)
            "High",
            "7",             # Filter by status (Pending)
            "Pending",
            "8",             # Update status
            "REQ-0001",
            "Open",          # Unsupported status -> reprompt
            "In Progress",   # Controlled status
            "9",             # Summary report
            "0",             # Exit
        ]
        output = io.StringIO()
        requests: list[ServiceRequest] = []
        with patch("builtins.input", side_effect=inputs):
            with redirect_stdout(output):
                main.run_menu_loop(requests)

        text = output.getvalue()
        self.assertIn("Requester name cannot be empty", text)
        self.assertIn("Invalid category number '9'", text)
        self.assertIn("Invalid priority 'SuperUrgent'", text)
        self.assertIn(
            "Service request REQ-0001 created with status 'Pending'", text
        )
        self.assertIn("No service request found with ID 'REQ-9999'", text)
        self.assertIn("Search results for 'priya':", text)
        self.assertIn("Requests with category 'IT Support':", text)
        self.assertIn(
            "No service requests found with category 'Library'.", text
        )
        self.assertIn("Requests with priority 'High':", text)
        self.assertIn("Requests with status 'Pending':", text)
        self.assertIn("Invalid status 'Open'", text)
        self.assertIn(
            "Request REQ-0001 status updated to 'In Progress'", text
        )
        self.assertIn("Total Requests: 1", text)
        self.assertIn("In Progress : 1", text)
        self.assertIn("Goodbye!", text)


if __name__ == "__main__":
    unittest.main()
