"""Manual searching algorithms for ServiceRequest collections (Day 12).

Implements Linear Search (works on unsorted or sorted lists, O(n)) and
Binary Search (requires sorted input by request_id, O(log n)) without
built-in search shortcuts.
"""

from models.service_request import ServiceRequest


def _normalize_target_id(target_id: str) -> str:
    """Clean and uppercase a target request ID for case-insensitive lookup."""
    if not isinstance(target_id, str):
        return ""
    return target_id.strip().upper()


def is_sorted_by_id(requests: list[ServiceRequest]) -> bool:
    """Return True if requests are sorted in ascending request_id order."""
    for index in range(len(requests) - 1):
        current_id = requests[index].request_id.upper()
        next_id = requests[index + 1].request_id.upper()
        if current_id > next_id:
            return False
    return True


def linear_search_with_steps(
    requests: list[ServiceRequest], target_id: str
) -> tuple[ServiceRequest | None, int]:
    """Search requests sequentially by request_id and count comparisons.

    Works on both unsorted and sorted lists.
    If duplicate IDs exist, returns the first matching request from left to right.
    Time complexity: O(n) worst/average case, O(1) best case.
    """
    clean_target = _normalize_target_id(target_id)
    if not clean_target:
        return None, 0

    comparisons = 0
    for index in range(len(requests)):
        comparisons += 1
        current_request = requests[index]
        if current_request.request_id.upper() == clean_target:
            return current_request, comparisons

    return None, comparisons


def linear_search(
    requests: list[ServiceRequest], target_id: str
) -> ServiceRequest | None:
    """Search requests sequentially by request_id and return match or None.

    Works even when the list is unsorted. Runs in O(n) time complexity.
    """
    match, _ = linear_search_with_steps(requests, target_id)
    return match


def binary_search_with_steps(
    sorted_requests: list[ServiceRequest], target_id: str
) -> tuple[ServiceRequest | None, int]:
    """Perform manual binary search on requests sorted by request_id.

    Precondition: sorted_requests must be sorted in ascending order by
    request_id. Raises ValueError if the input is not sorted rather than
    silently returning incorrect results.

    If duplicate IDs exist in the sorted input, continues searching the left
    half after a match so the first matching occurrence is returned.

    Time complexity: O(log n) once sorted.
    """
    # Verify the sorted precondition explicitly before searching.
    if not is_sorted_by_id(sorted_requests):
        raise ValueError(
            "binary_search requires requests sorted in ascending order "
            "by request_id."
        )

    clean_target = _normalize_target_id(target_id)
    if not clean_target or not sorted_requests:
        return None, 0

    low = 0
    high = len(sorted_requests) - 1
    comparisons = 0
    first_match: ServiceRequest | None = None

    while low <= high:
        mid = (low + high) // 2
        mid_request = sorted_requests[mid]
        mid_id = mid_request.request_id.upper()
        comparisons += 1

        if mid_id == clean_target:
            # Record match and continue left to return the first occurrence
            # deterministically if duplicate IDs are present.
            first_match = mid_request
            high = mid - 1
        elif mid_id < clean_target:
            low = mid + 1
        else:
            high = mid - 1

    return first_match, comparisons


def binary_search(
    sorted_requests: list[ServiceRequest], target_id: str
) -> ServiceRequest | None:
    """Perform manual binary search by request_id and return match or None.

    Requires sorted_requests to be sorted ascending by request_id (raises
    ValueError otherwise). Runs in O(log n) time complexity because each
    step halves the remaining search interval.
    """
    match, _ = binary_search_with_steps(sorted_requests, target_id)
    return match
