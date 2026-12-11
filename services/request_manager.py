"""Core service request management functions (Days 6-10).

Operates on ServiceRequest model objects stored in a Python list, providing
ID generation, creation, lookup, search, filtering, and status updates.
"""

from typing import Callable

from models.service_request import ServiceRequest
from services.audit_service import apply_status_change
from structures.linked_list import SinglyLinkedList
from utils.validators import (
    DEFAULT_STATUS,
    validate_category,
    validate_non_empty_text,
    validate_priority,
    validate_status,
)


def generate_request_id(requests: list[ServiceRequest]) -> str:
    """Generate the next unique sequential ID (e.g., REQ-0001, REQ-0002).

    Inspects existing IDs so uniqueness is preserved across application
    restarts even if earlier IDs are non-contiguous.
    """
    max_number = 0
    for request in requests:
        req_id = request.request_id.upper()
        if req_id.startswith("REQ-"):
            suffix = req_id[4:]
            if suffix.isdigit():
                max_number = max(max_number, int(suffix))

    next_number = max(max_number, len(requests)) + 1
    return f"REQ-{next_number:04d}"


def create_request(
    requests: list[ServiceRequest],
    requester_name: str,
    department: str,
    category: str,
    location: str,
    description: str,
    priority: str,
) -> ServiceRequest:
    """Validate inputs, create a ServiceRequest object, and append to list.

    Raises ValueError if any required field, category, or priority is invalid.
    """
    is_valid_category, clean_category = validate_category(category)
    if not is_valid_category:
        raise ValueError(clean_category)

    new_request = ServiceRequest(
        request_id=generate_request_id(requests),
        requester_name=requester_name,
        department=department,
        category=clean_category,
        location=location,
        description=description,
        priority=priority,
        status=DEFAULT_STATUS,
    )
    requests.append(new_request)
    return new_request


def get_all_requests(
    requests: list[ServiceRequest],
) -> list[ServiceRequest]:
    """Return all stored ServiceRequest objects as a list copy."""
    return list(requests)


def find_request_by_id(
    requests: list[ServiceRequest], request_id: str
) -> ServiceRequest | None:
    """Find a service request by exact ID (case-insensitive).

    Returns the matching ServiceRequest object, or None if not found.
    """
    is_valid, clean_id = validate_non_empty_text(request_id, "Request ID")
    if not is_valid:
        return None

    target_id = clean_id.upper()
    for request in requests:
        if request.request_id.upper() == target_id:
            return request
    return None


def search_requests(
    requests: list[ServiceRequest], query: str
) -> list[ServiceRequest]:
    """Search requests by request ID or requester name (case-insensitive)."""
    is_valid, clean_query = validate_non_empty_text(query, "Search query")
    if not is_valid:
        return []

    term = clean_query.lower()
    return [
        request
        for request in requests
        if term in request.request_id.lower()
        or term in request.requester_name.lower()
    ]


def _filter_requests_by_field(
    requests: list[ServiceRequest],
    validator: Callable[[str], tuple[bool, str]],
    attribute_name: str,
    raw_value: str,
) -> list[ServiceRequest]:
    """Validate a filter value and return matching ServiceRequest objects."""
    is_valid, clean_value = validator(raw_value)
    if not is_valid:
        raise ValueError(clean_value)

    target = clean_value.lower()
    return [
        request
        for request in requests
        if getattr(request, attribute_name).lower() == target
    ]


def filter_requests_by_category(
    requests: list[ServiceRequest], category: str
) -> list[ServiceRequest]:
    """Return all requests matching the validated category."""
    return _filter_requests_by_field(
        requests, validate_category, "category", category
    )


def filter_requests_by_priority(
    requests: list[ServiceRequest], priority: str
) -> list[ServiceRequest]:
    """Return all requests matching the validated priority."""
    return _filter_requests_by_field(
        requests, validate_priority, "priority", priority
    )


def filter_requests_by_status(
    requests: list[ServiceRequest], status: str
) -> list[ServiceRequest]:
    """Return all requests matching the validated status."""
    return _filter_requests_by_field(
        requests, validate_status, "status", status
    )


def update_request_status(
    requests: list[ServiceRequest],
    request_id: str,
    new_status: str,
    audit_trail: SinglyLinkedList | None = None,
) -> ServiceRequest:
    """Update the status of an existing request and record audit if changed.

    Raises ValueError if the request ID is not found or the status is invalid.
    """
    match = find_request_by_id(requests, request_id)
    if match is None:
        clean_id = request_id.strip() if isinstance(request_id, str) else ""
        raise ValueError(f"No service request found with ID '{clean_id}'.")

    apply_status_change(
        match,
        new_status,
        audit_trail=audit_trail,
        source="Manual update",
    )
    return match
