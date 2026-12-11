"""Manual sorting algorithms for ServiceRequest collections (Day 12).

Implements Bubble Sort, Selection Sort, and Insertion Sort without using
built-in list.sort() or sorted(). Every function returns a new sorted list
copy and leaves the original request collection untouched.

Supported sort keys:
- 'id'       : Request ID in ascending order (REQ-0001, REQ-0002, ...)
- 'priority' : Explicit urgency order -> Critical, High, Medium, Low
"""

from models.service_request import ServiceRequest

# Explicit priority ranking: lower rank number sorts earlier.
PRIORITY_ORDER: dict[str, int] = {
    "Critical": 0,
    "High": 1,
    "Medium": 2,
    "Low": 3,
}

SORT_COMPARISON_NOTES: dict[str, str] = {
    "bubble": (
        "Bubble Sort: Best O(n) with early-exit check, Average/Worst O(n^2). "
        "Performs many adjacent swaps on unsorted data, making it the slowest "
        "of the three in practice despite early exit on already-sorted input."
    ),
    "selection": (
        "Selection Sort: Best/Average/Worst O(n^2) comparisons. Always scans "
        "the unsorted suffix regardless of initial order, but performs at "
        "most n - 1 swaps."
    ),
    "insertion": (
        "Insertion Sort: Best O(n) on nearly sorted data, Average/Worst "
        "O(n^2). Adaptive and generally fastest of the three in practice on "
        "small or partially sorted lists; preserves order of equal keys."
    ),
}


def _copy_requests(requests: list[ServiceRequest]) -> list[ServiceRequest]:
    """Create a manual shallow copy so the original list is never mutated."""
    copied: list[ServiceRequest] = []
    for request in requests:
        copied.append(request)
    return copied


def _normalize_sort_by(sort_by: str) -> str:
    """Validate and normalize the sort key ('id' or 'priority')."""
    if not isinstance(sort_by, str):
        raise ValueError("sort_by must be 'id' or 'priority'.")
    cleaned = sort_by.strip().lower()
    if cleaned in ("id", "request_id"):
        return "id"
    if cleaned == "priority":
        return "priority"
    raise ValueError(
        f"Unsupported sort key '{sort_by}'. Use 'id' or 'priority'."
    )


def _get_sort_value(request: ServiceRequest, sort_key: str) -> str | int:
    """Extract the comparable value for a ServiceRequest given sort_key."""
    if sort_key == "id":
        return request.request_id.upper()
    return PRIORITY_ORDER[request.priority]


def bubble_sort_with_metrics(
    requests: list[ServiceRequest], sort_by: str = "id"
) -> tuple[list[ServiceRequest], int, int]:
    """Sort a copy of requests using Bubble Sort and return (sorted, cmp, swp).

    Repeatedly compares adjacent items and swaps them if out of order.
    Stops early if a complete pass makes zero swaps.
    """
    sort_key = _normalize_sort_by(sort_by)
    result = _copy_requests(requests)
    n = len(result)
    comparisons = 0
    swaps = 0

    for pass_num in range(n):
        swapped = False
        # After each pass, the largest remaining element sits at index n-1-pass_num.
        for index in range(0, n - pass_num - 1):
            comparisons += 1
            left_val = _get_sort_value(result[index], sort_key)
            right_val = _get_sort_value(result[index + 1], sort_key)
            if left_val > right_val:
                result[index], result[index + 1] = (
                    result[index + 1],
                    result[index],
                )
                swaps += 1
                swapped = True
        # Early exit: if no adjacent swaps occurred, the list is already sorted.
        if not swapped:
            break

    return result, comparisons, swaps


def bubble_sort(
    requests: list[ServiceRequest], sort_by: str = "id"
) -> list[ServiceRequest]:
    """Return a sorted copy of requests using manual Bubble Sort."""
    sorted_list, _, _ = bubble_sort_with_metrics(requests, sort_by)
    return sorted_list


def selection_sort_with_metrics(
    requests: list[ServiceRequest], sort_by: str = "id"
) -> tuple[list[ServiceRequest], int, int]:
    """Sort a copy of requests using Selection Sort and return metrics.

    Selects the smallest element from the unsorted portion on each pass and
    places it at the front of the unsorted boundary with at most one swap.
    """
    sort_key = _normalize_sort_by(sort_by)
    result = _copy_requests(requests)
    n = len(result)
    comparisons = 0
    swaps = 0

    for start_index in range(n):
        min_index = start_index
        # Scan remaining unsorted items to locate the minimum element.
        for candidate_index in range(start_index + 1, n):
            comparisons += 1
            candidate_val = _get_sort_value(result[candidate_index], sort_key)
            min_val = _get_sort_value(result[min_index], sort_key)
            if candidate_val < min_val:
                min_index = candidate_index

        if min_index != start_index:
            result[start_index], result[min_index] = (
                result[min_index],
                result[start_index],
            )
            swaps += 1

    return result, comparisons, swaps


def selection_sort(
    requests: list[ServiceRequest], sort_by: str = "id"
) -> list[ServiceRequest]:
    """Return a sorted copy of requests using manual Selection Sort."""
    sorted_list, _, _ = selection_sort_with_metrics(requests, sort_by)
    return sorted_list


def insertion_sort_with_metrics(
    requests: list[ServiceRequest], sort_by: str = "id"
) -> tuple[list[ServiceRequest], int, int]:
    """Sort a copy of requests using Insertion Sort and return metrics.

    Builds a sorted prefix one item at a time by shifting larger elements
    one position to the right to make room for the current item.
    """
    sort_key = _normalize_sort_by(sort_by)
    result = _copy_requests(requests)
    n = len(result)
    comparisons = 0
    shifts = 0

    for current_index in range(1, n):
        current_item = result[current_index]
        current_val = _get_sort_value(current_item, sort_key)
        position = current_index - 1

        # Shift elements in the sorted prefix right while they exceed current_val.
        while position >= 0:
            comparisons += 1
            if _get_sort_value(result[position], sort_key) > current_val:
                result[position + 1] = result[position]
                shifts += 1
                position -= 1
            else:
                break

        result[position + 1] = current_item

    return result, comparisons, shifts


def insertion_sort(
    requests: list[ServiceRequest], sort_by: str = "id"
) -> list[ServiceRequest]:
    """Return a sorted copy of requests using manual Insertion Sort."""
    sorted_list, _, _ = insertion_sort_with_metrics(requests, sort_by)
    return sorted_list
