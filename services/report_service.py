"""Summary reporting functions for the Campus Helpdesk System (Day 10).

Aggregates total counts, status counts, and priority counts using simple
dictionaries so beginners can easily trace how reporting works.
"""

from models.service_request import ServiceRequest
from utils.validators import ALLOWED_PRIORITIES, ALLOWED_STATUSES


def build_summary_counts(
    requests: list[ServiceRequest],
) -> dict[str, int | dict[str, int]]:
    """Calculate total requests and breakdowns by status and priority."""
    status_counts = {status: 0 for status in ALLOWED_STATUSES}
    priority_counts = {priority: 0 for priority in ALLOWED_PRIORITIES}

    for request in requests:
        if request.status in status_counts:
            status_counts[request.status] += 1
        if request.priority in priority_counts:
            priority_counts[request.priority] += 1

    return {
        "total_requests": len(requests),
        "by_status": status_counts,
        "by_priority": priority_counts,
    }
