"""Application workflow helpers using Stack (LIFO) and Queue (FIFO).

Integrates:
- Day 13 Stack: Recently Viewed Requests history (capped at 10 entries).
- Day 14 Queue: Pending-request FIFO processing synchronized with the
  authoritative ServiceRequest collection.
"""

from models.service_request import ServiceRequest
from services.audit_service import apply_status_change
from services.request_manager import find_request_by_id
from structures.linked_list import SinglyLinkedList
from structures.queue import Queue
from structures.stack import Stack

MAX_RECENT_HISTORY = 10


def record_recently_viewed(
    history_stack: Stack,
    request_id: str,
    max_entries: int = MAX_RECENT_HISTORY,
) -> None:
    """Push a viewed request ID onto the stack and keep at most max_entries.

    Repeated views of the same request ID are allowed and kept in LIFO order.
    Uses a temporary stack to discard only the oldest bottom item(s) when the
    history exceeds max_entries.
    """
    history_stack.push(request_id)
    if history_stack.size() <= max_entries:
        return

    temp_stack = Stack()
    while not history_stack.is_empty() and temp_stack.size() < max_entries:
        temp_stack.push(history_stack.pop())

    # Discard any older entries remaining at the bottom of the original stack.
    while not history_stack.is_empty():
        history_stack.pop()

    # Restore the kept entries in their original relative order.
    while not temp_stack.is_empty():
        history_stack.push(temp_stack.pop())


def build_pending_queue(requests: list[ServiceRequest]) -> Queue:
    """Build a FIFO queue of Pending request IDs in creation order."""
    pending_queue = Queue()
    for request in requests:
        if request.status == "Pending":
            pending_queue.enqueue(request.request_id)
    return pending_queue


def sync_pending_queue(
    pending_queue: Queue, requests: list[ServiceRequest]
) -> None:
    """Synchronize pending_queue with the authoritative requests collection.

    Removes stale IDs whose status is no longer Pending (or missing), avoids
    duplicate IDs, and enqueues any Pending request not yet in the queue.
    """
    existing_order: list[str] = []
    while not pending_queue.is_empty():
        req_id = pending_queue.dequeue()
        if isinstance(req_id, str):
            existing_order.append(req_id)

    seen_ids: set[str] = set()
    for req_id in existing_order:
        match = find_request_by_id(requests, req_id)
        if (
            match is not None
            and match.status == "Pending"
            and match.request_id not in seen_ids
        ):
            pending_queue.enqueue(match.request_id)
            seen_ids.add(match.request_id)

    # Enqueue any Pending requests not currently queued (e.g., reverted status).
    for request in requests:
        if (
            request.status == "Pending"
            and request.request_id not in seen_ids
        ):
            pending_queue.enqueue(request.request_id)
            seen_ids.add(request.request_id)


def process_next_pending_request(
    requests: list[ServiceRequest],
    pending_queue: Queue,
    audit_trail: SinglyLinkedList | None = None,
) -> ServiceRequest | None:
    """Dequeue and process the next valid Pending request to 'In Progress'.

    Skips any stale queue entries (requests whose status already changed or
    that no longer exist) so a request is never processed twice. Records a
    status-change audit entry when audit_trail is provided.
    """
    while not pending_queue.is_empty():
        next_id = pending_queue.dequeue()
        if not isinstance(next_id, str):
            continue

        match = find_request_by_id(requests, next_id)
        if match is not None and match.status == "Pending":
            apply_status_change(
                match,
                "In Progress",
                audit_trail=audit_trail,
                source="FIFO queue processing",
            )
            return match

    return None
