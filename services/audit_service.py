"""Session-scoped status audit trail service backed by SinglyLinkedList.

Provides a single shared helper (apply_status_change) so manual status updates
and FIFO queue processing record audit entries consistently without duplicate
audit logic. Entries live in memory for the active session and reset on restart.
"""

from datetime import datetime

from models.service_request import ServiceRequest
from structures.linked_list import SinglyLinkedList
from utils.validators import validate_non_empty_text


def apply_status_change(
    request: ServiceRequest,
    new_status: str,
    audit_trail: SinglyLinkedList | None = None,
    source: str = "Manual update",
) -> bool:
    """Update request status and record an audit entry if status actually changed.

    Validates new_status via request.update_status() (raising ValueError for
    unsupported statuses). Returns True if the status changed, False if the
    new status matched the existing status (no audit entry recorded).
    """
    previous_status = request.status
    request.update_status(new_status)

    if request.status == previous_status:
        return False

    if audit_trail is not None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = {
            "request_id": request.request_id,
            "previous_status": previous_status,
            "new_status": request.status,
            "timestamp": timestamp,
            "description": (
                f"{source}: Status changed from '{previous_status}' "
                f"to '{request.status}'."
            ),
        }
        # Append at end so traversing head -> tail yields chronological order.
        audit_trail.insert_at_end(entry)

    return True


def get_audit_entries(
    audit_trail: SinglyLinkedList,
) -> list[dict[str, str]]:
    """Return all session audit entries in chronological order."""
    return audit_trail.traverse()


def search_audit_trail_by_id(
    audit_trail: SinglyLinkedList, request_id: str
) -> list[dict[str, str]]:
    """Traverse the linked list and return audit entries matching request_id."""
    is_valid, clean_id = validate_non_empty_text(request_id, "Request ID")
    if not is_valid:
        return []

    target_id = clean_id.upper()
    matches: list[dict[str, str]] = []
    current = audit_trail.head
    while current is not None:
        entry = current.data
        if (
            isinstance(entry, dict)
            and entry.get("request_id", "").upper() == target_id
        ):
            matches.append(entry)
        current = current.next
    return matches
