"""Algorithm analysis and linear traversal demonstrations (Day 11).

Demonstrates O(n) list traversal by visiting ServiceRequest elements
sequentially, counting by status and priority manually, and reporting
the exact number of elements examined.
"""

from models.service_request import ServiceRequest
from utils.validators import ALLOWED_PRIORITIES, ALLOWED_STATUSES


def traverse_requests(
    requests: list[ServiceRequest],
) -> tuple[list[str], int]:
    """Traverse the request list once from index 0 to n - 1.

    Returns (visited_ids, elements_examined).
    Time complexity: O(n), because every element is inspected once.
    """
    visited_ids: list[str] = []
    elements_examined = 0

    for index in range(len(requests)):
        current_request = requests[index]
        visited_ids.append(current_request.request_id)
        elements_examined += 1

    return visited_ids, elements_examined


def count_requests_by_status(
    requests: list[ServiceRequest],
) -> tuple[dict[str, int], int]:
    """Count requests per controlled status using manual O(n) traversal.

    Returns (status_counts, elements_examined).
    """
    counts = {status: 0 for status in ALLOWED_STATUSES}
    elements_examined = 0

    for request in requests:
        elements_examined += 1
        if request.status in counts:
            counts[request.status] += 1

    return counts, elements_examined


def count_requests_by_priority(
    requests: list[ServiceRequest],
) -> tuple[dict[str, int], int]:
    """Count requests per priority level using manual O(n) traversal.

    Returns (priority_counts, elements_examined).
    """
    counts = {priority: 0 for priority in ALLOWED_PRIORITIES}
    elements_examined = 0

    for request in requests:
        elements_examined += 1
        if request.priority in counts:
            counts[request.priority] += 1

    return counts, elements_examined


def demonstrate_traversal(
    requests: list[ServiceRequest],
) -> dict[str, object]:
    """Run a single-pass O(n) traversal and return analysis metrics."""
    visited_ids: list[str] = []
    status_counts = {status: 0 for status in ALLOWED_STATUSES}
    priority_counts = {priority: 0 for priority in ALLOWED_PRIORITIES}
    elements_examined = 0

    # Visit every element once in sequence to gather all metrics in O(n) time.
    for request in requests:
        elements_examined += 1
        visited_ids.append(request.request_id)

        if request.status in status_counts:
            status_counts[request.status] += 1
        if request.priority in priority_counts:
            priority_counts[request.priority] += 1

    return {
        "total_elements": len(requests),
        "elements_examined": elements_examined,
        "visited_ids": visited_ids,
        "status_counts": status_counts,
        "priority_counts": priority_counts,
    }
