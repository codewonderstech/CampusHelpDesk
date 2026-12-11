"""Request ID index built on the HashTable (Day 18).

DESIGN RULE: the ``requests`` list is the canonical (authoritative) data
store. The index is only a DERIVED lookup structure:

    key   = request ID (e.g. "REQ-0003")
    value = the SAME ServiceRequest object that is stored in the list

Because the index stores references to the existing objects (not copies), a
status change is visible through the index immediately; no rebuild is needed.
The index only needs updating when requests are ADDED or REMOVED.
"""

from models.service_request import ServiceRequest
from structures.hash_table import HashTable


def _normalize_id(request_id: str) -> str:
    """Clean and uppercase a request ID (same rule as the linear search)."""
    if not isinstance(request_id, str):
        return ""
    return request_id.strip().upper()


def build_request_index(requests: list[ServiceRequest]) -> HashTable:
    """Build a new index from the request list. Time O(n).

    If duplicate IDs ever exist, the FIRST request wins so the index agrees
    with linear search, which also returns the first match.
    """
    index = HashTable()
    for request in requests:
        if not index.contains(request.request_id):
            index.insert(request.request_id, request)
    return index


def add_request_to_index(index: HashTable, request: ServiceRequest) -> None:
    """Add one newly created request to the index. Time O(1) average."""
    if not index.contains(request.request_id):
        index.insert(request.request_id, request)


def rebuild_request_index(
    index: HashTable, requests: list[ServiceRequest]
) -> None:
    """Rebuild an existing index in place from the canonical list. O(n)."""
    index.clear()
    for request in requests:
        add_request_to_index(index, request)


def is_request_index_current(
    index: HashTable, requests: list[ServiceRequest]
) -> bool:
    """Return True if the index matches the list exactly. Time O(n).

    Every request must be reachable through the index as the same object,
    and the index must not hold extra (stale) keys.
    """
    expected = build_request_index(requests)
    if expected.size() != index.size():
        return False
    for key in expected.keys():
        if index.get(key) is not expected.get(key):
            return False
    return True


def sync_request_index(
    index: HashTable, requests: list[ServiceRequest]
) -> bool:
    """Rebuild the index only if it is out of date. Return True if rebuilt."""
    if is_request_index_current(index, requests):
        return False
    rebuild_request_index(index, requests)
    return True


def find_request_indexed(
    index: HashTable, request_id: str
) -> ServiceRequest | None:
    """Look up a request by ID using the index. Average time O(1)."""
    clean_id = _normalize_id(request_id)
    if not clean_id:
        return None
    return index.get(clean_id)
