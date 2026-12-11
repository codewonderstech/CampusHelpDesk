"""Main entry point for the Campus Service Request & Helpdesk Management System.

Milestone 7 (Days 17-19): Binary Trees, Hashing & Graphs.
Preserves all Days 1-16 capabilities and adds a binary tree demo, a hash
table / request ID index demo, and a campus graph BFS/DFS demo.
"""

from pathlib import Path
from typing import Callable

from algorithms.analysis import demonstrate_traversal
from algorithms.recursion import (
    iterative_count,
    iterative_sum,
    recursive_count,
    recursive_linked_list_count,
    recursive_linked_list_traversal,
    recursive_sum,
)
from algorithms.searching import (
    binary_search_with_steps,
    is_sorted_by_id,
    linear_search_with_steps,
)
from algorithms.sorting import (
    SORT_COMPARISON_NOTES,
    bubble_sort_with_metrics,
    insertion_sort,
    insertion_sort_with_metrics,
    selection_sort_with_metrics,
)
from models.service_request import ServiceRequest
from services.audit_service import get_audit_entries, search_audit_trail_by_id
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
from services.workflow_service import (
    build_pending_queue,
    process_next_pending_request,
    record_recently_viewed,
    sync_pending_queue,
)
from services.request_index import (
    add_request_to_index,
    build_request_index,
    find_request_indexed,
    sync_request_index,
)
from structures.binary_tree import BinaryTree
from structures.graph import Graph, build_campus_graph
from structures.hash_table import HashTable, simple_bucket_index
from structures.linked_list import SinglyLinkedList
from structures.queue import Queue
from structures.stack import Stack
from utils.file_handler import (
    DEFAULT_DATA_FILE,
    StorageError,
    load_requests,
    save_requests,
)
from utils.validators import (
    ALLOWED_CATEGORIES,
    ALLOWED_PRIORITIES,
    ALLOWED_STATUSES,
    validate_category,
    validate_non_empty_text,
    validate_priority,
    validate_status,
)

APP_TITLE = "Campus Service Request & Helpdesk Management System"
ORGANIZATION = "CODEWONDERS TECH LLP"
PROGRAM_NAME = "120-Hour Python + DSA Training Program"
CURRENT_STAGE = (
    "Milestone 7 - Binary Trees, Hashing & Graphs (Days 17-19)"
)


def display_welcome_screen() -> None:
    """Print the application banner and welcome message."""
    border = "=" * 64
    print(border)
    print(f"  {APP_TITLE}")
    print(f"  {ORGANIZATION} | {PROGRAM_NAME}")
    print(border)
    print("Welcome! This console application helps manage campus service")
    print("requests across IT, maintenance, hostel, library, and admin.")
    print(f"Current Build Stage: {CURRENT_STAGE}\n")


def display_main_menu() -> None:
    """Display the primary console menu options."""
    print("-" * 58)
    print("Main Menu")
    print("-" * 58)
    print(" 1. Raise a service request")
    print(" 2. Display all requests")
    print(" 3. View request by ID")
    print(" 4. Search requests by ID or requester name")
    print(" 5. Filter requests by category")
    print(" 6. Filter requests by priority")
    print(" 7. Filter requests by status")
    print(" 8. Update request status")
    print(" 9. View summary report")
    print("10. View project foundation status")
    print("11. Traversal & algorithm analysis demo")
    print("12. Compare linear search vs. binary search")
    print("13. Sort requests demo (Bubble / Selection / Insertion)")
    print("14. View recently viewed requests (Stack - LIFO)")
    print("15. Remove most recently viewed entry (Stack Pop)")
    print("16. View pending processing queue (Queue - FIFO)")
    print("17. Process next pending request (Queue Dequeue)")
    print("18. View status audit trail (Linked List)")
    print("19. Search audit trail by request ID")
    print("20. Singly linked list operations demo")
    print("21. Recursion & iterative comparison demo")
    print("22. Binary tree demo (Preorder / Inorder / Postorder)")
    print("23. Hash table & request ID index demo")
    print("24. Campus graph demo (BFS / DFS)")
    print(" 0. Exit")
    print("-" * 58)


def display_foundation_status() -> None:
    """Display basic information about the application stage and stack."""
    print("\n--- Project Foundation Status ---")
    print(f"Application : {APP_TITLE}")
    print(f"Stage       : {CURRENT_STAGE}")
    print("Runtime     : Python 3.12 (Standard Library Only)")
    print(f"Storage     : Local JSON ({DEFAULT_DATA_FILE.name})")
    print("Note        : Core service request workflows are active.\n")


def get_menu_choice() -> str:
    """Read and clean the user's menu selection from standard input."""
    return input("Enter your choice (0-24): ").strip()


def prompt_non_empty(prompt_text: str, field_name: str) -> str:
    """Prompt repeatedly until the user enters a non-empty text value."""
    while True:
        raw_value = input(prompt_text)
        is_valid, result = validate_non_empty_text(raw_value, field_name)
        if is_valid:
            return result
        print(f"Error: {result}")


def prompt_validated(
    prompt_text: str,
    validator: Callable[[str], tuple[bool, str]],
) -> str:
    """Prompt repeatedly until the supplied validator accepts the input."""
    while True:
        raw_value = input(prompt_text)
        is_valid, result = validator(raw_value)
        if is_valid:
            return result
        print(f"Error: {result}")


def prompt_category() -> str:
    """Display documented categories and prompt until a valid one is chosen."""
    print("\nAvailable Categories:")
    for index, category in enumerate(ALLOWED_CATEGORIES, start=1):
        print(f"  {index}. {category}")

    return prompt_validated(
        f"Select category (1-{len(ALLOWED_CATEGORIES)} or name): ",
        validate_category,
    )


def prompt_priority() -> str:
    """Prompt repeatedly until a valid priority level is entered."""
    allowed_text = ", ".join(ALLOWED_PRIORITIES)
    return prompt_validated(
        f"Priority ({allowed_text}): ", validate_priority
    )


def prompt_status() -> str:
    """Prompt repeatedly until a controlled status value is entered."""
    allowed_text = ", ".join(ALLOWED_STATUSES)
    return prompt_validated(f"Status ({allowed_text}): ", validate_status)


def display_requests_table(requests: list[ServiceRequest]) -> None:
    """Print a formatted summary table of ServiceRequest objects."""
    if not requests:
        print("\nNo service requests found.\n")
        return

    print(
        "\n"
        f"{'ID':<10} {'Requester':<16} {'Category':<15} "
        f"{'Priority':<10} {'Status':<13} {'Location'}"
    )
    print("-" * 82)
    for req in requests:
        print(
            f"{req.request_id:<10} "
            f"{req.requester_name[:15]:<16} "
            f"{req.category[:14]:<15} "
            f"{req.priority:<10} "
            f"{req.status:<13} "
            f"{req.location}"
        )
    print("-" * 82)
    print(f"Total displayed: {len(requests)}\n")


def display_request_details(request: ServiceRequest) -> None:
    """Print all fields of a single ServiceRequest in readable form."""
    print("\n--- Service Request Details ---")
    print(f"Request ID     : {request.request_id}")
    print(f"Status         : {request.status}")
    print(f"Priority       : {request.priority}")
    print(f"Category       : {request.category}")
    print(f"Requester Name : {request.requester_name}")
    print(f"Department     : {request.department}")
    print(f"Location       : {request.location}")
    print(f"Description    : {request.description}")
    print("-" * 31 + "\n")


def _prompt_menu_option(prompt_text: str, valid_options: tuple[str, ...]) -> str:
    """Prompt repeatedly until one of the expected choice strings is entered."""
    while True:
        choice = input(prompt_text).strip()
        if choice in valid_options:
            return choice
        options_text = ", ".join(valid_options)
        print(f"Error: Invalid choice '{choice}'. Enter one of: {options_text}.")


def handle_traversal_analysis_demo(requests: list[ServiceRequest]) -> None:
    """Demonstrate O(n) linear traversal and element-inspection counts."""
    analysis = demonstrate_traversal(requests)
    visited = analysis["visited_ids"]
    print("\n--- Day 11: Linear Traversal & Big-O Analysis ---")
    print(f"Collection Size (n) : {analysis['total_elements']}")
    print(f"Elements Examined   : {analysis['elements_examined']}")
    if isinstance(visited, list) and visited:
        print(f"Traversal Order     : {' -> '.join(visited)}")
    else:
        print("Traversal Order     : (empty list)")

    print("\nStatus Counts (from traversal):")
    status_counts = analysis["status_counts"]
    if isinstance(status_counts, dict):
        for status_name, count in status_counts.items():
            print(f"  {status_name:<12}: {count}")

    print("\nPriority Counts (from traversal):")
    priority_counts = analysis["priority_counts"]
    if isinstance(priority_counts, dict):
        for priority_name, count in priority_counts.items():
            print(f"  {priority_name:<12}: {count}")

    print(
        "\nComplexity Note: Visiting each element once takes O(n) time "
        "because work scales linearly with the number of requests (n).\n"
    )


def handle_search_comparison_demo(requests: list[ServiceRequest]) -> None:
    """Compare manual linear search (O(n)) and binary search (O(log n))."""
    if not requests:
        print("\nNo service requests are available to search.\n")
        return

    print("\n--- Day 12: Linear Search vs. Binary Search ---")
    target_id = prompt_non_empty(
        "Enter Request ID to search (e.g., REQ-0001): ", "Request ID"
    )

    linear_match, linear_steps = linear_search_with_steps(requests, target_id)

    already_sorted = is_sorted_by_id(requests)
    sorted_copy = (
        list(requests)
        if already_sorted
        else insertion_sort(requests, sort_by="id")
    )
    binary_match, binary_steps = binary_search_with_steps(
        sorted_copy, target_id
    )

    print("\nComparison Results:")
    print(
        f"  1. Linear Search (O(n))     : "
        f"{'Found' if linear_match else 'Not found'} "
        f"after {linear_steps} comparison(s)."
    )
    print("     Prerequisite             : None (works on unsorted lists).")
    print(
        f"  2. Binary Search (O(log n)) : "
        f"{'Found' if binary_match else 'Not found'} "
        f"after {binary_steps} comparison(s)."
    )
    if already_sorted:
        print("     Prerequisite             : List was already sorted by ID.")
    else:
        print(
            "     Prerequisite             : Required sorting a copy by ID "
            "first."
        )

    if binary_match is not None:
        display_request_details(binary_match)
    else:
        print(f"\nNo service request found with ID '{target_id}'.\n")


def handle_sorting_demo(requests: list[ServiceRequest]) -> None:
    """Demonstrate manual Bubble, Selection, and Insertion Sort on copies."""
    if not requests:
        print("\nNo service requests are available to sort.\n")
        return

    print("\n--- Day 12: Manual Sorting Algorithms Demo ---")
    print("Sort By:")
    print("  1. Request ID (Ascending: REQ-0001, REQ-0002, ...)")
    print("  2. Priority (Critical -> High -> Medium -> Low)")
    field_choice = _prompt_menu_option("Choose field (1-2): ", ("1", "2"))
    sort_by = "id" if field_choice == "1" else "priority"

    print("\nSorting Algorithm:")
    print("  1. Bubble Sort")
    print("  2. Selection Sort")
    print("  3. Insertion Sort")
    print("  4. Compare All Three")
    algo_choice = _prompt_menu_option(
        "Choose algorithm (1-4): ", ("1", "2", "3", "4")
    )

    if algo_choice == "1":
        sorted_reqs, cmp_cnt, swp_cnt = bubble_sort_with_metrics(
            requests, sort_by
        )
        print(
            f"\nBubble Sort ({sort_by}) -> {cmp_cnt} comparison(s), "
            f"{swp_cnt} swap(s)."
        )
        print(SORT_COMPARISON_NOTES["bubble"])
        display_requests_table(sorted_reqs)
    elif algo_choice == "2":
        sorted_reqs, cmp_cnt, swp_cnt = selection_sort_with_metrics(
            requests, sort_by
        )
        print(
            f"\nSelection Sort ({sort_by}) -> {cmp_cnt} comparison(s), "
            f"{swp_cnt} swap(s)."
        )
        print(SORT_COMPARISON_NOTES["selection"])
        display_requests_table(sorted_reqs)
    elif algo_choice == "3":
        sorted_reqs, cmp_cnt, shf_cnt = insertion_sort_with_metrics(
            requests, sort_by
        )
        print(
            f"\nInsertion Sort ({sort_by}) -> {cmp_cnt} comparison(s), "
            f"{shf_cnt} shift(s)."
        )
        print(SORT_COMPARISON_NOTES["insertion"])
        display_requests_table(sorted_reqs)
    else:
        b_reqs, b_cmp, b_swp = bubble_sort_with_metrics(requests, sort_by)
        _, s_cmp, s_swp = selection_sort_with_metrics(requests, sort_by)
        _, i_cmp, i_shf = insertion_sort_with_metrics(requests, sort_by)
        print(f"\nSorting Comparison on {len(requests)} request(s) ({sort_by}):")
        print(f"  Bubble Sort    : {b_cmp} comparison(s), {b_swp} swap(s)")
        print(f"  Selection Sort : {s_cmp} comparison(s), {s_swp} swap(s)")
        print(f"  Insertion Sort : {i_cmp} comparison(s), {i_shf} shift(s)")
        print(f"\n  - {SORT_COMPARISON_NOTES['bubble']}")
        print(f"  - {SORT_COMPARISON_NOTES['selection']}")
        print(f"  - {SORT_COMPARISON_NOTES['insertion']}")
        display_requests_table(b_reqs)

    print("Note: The original stored request order was not modified.\n")


def _persist_if_enabled(
    requests: list[ServiceRequest],
    data_file: Path | None,
    can_save: bool,
) -> None:
    """Save requests to disk when persistence is configured and safe."""
    if data_file is None:
        return
    if not can_save:
        print(
            "Warning: Auto-save is disabled because the existing data file "
            "could not be loaded safely."
        )
        return

    try:
        save_requests(requests, data_file)
    except StorageError as exc:
        print(f"Storage Error: {exc}")


def handle_create_request(
    requests: list[ServiceRequest],
    data_file: Path | None = None,
    can_save: bool = True,
    pending_queue: Queue | None = None,
    request_index: HashTable | None = None,
) -> None:
    """Collect validated inputs, store a new ServiceRequest, and enqueue it."""
    print("\n--- Raise a New Service Request ---")
    requester_name = prompt_non_empty("Requester name: ", "Requester name")
    department = prompt_non_empty("Department: ", "Department")
    category = prompt_category()
    location = prompt_non_empty("Location: ", "Location")
    description = prompt_non_empty("Description: ", "Description")
    priority = prompt_priority()

    new_request = create_request(
        requests=requests,
        requester_name=requester_name,
        department=department,
        category=category,
        location=location,
        description=description,
        priority=priority,
    )
    if pending_queue is not None:
        pending_queue.enqueue(new_request.request_id)
    if request_index is not None:
        add_request_to_index(request_index, new_request)

    print(
        f"\nSuccess: Service request {new_request.request_id} created "
        f"with status '{new_request.status}'.\n"
    )
    _persist_if_enabled(requests, data_file, can_save)


def handle_display_all_requests(requests: list[ServiceRequest]) -> None:
    """Display all currently stored service requests."""
    all_requests = get_all_requests(requests)
    if not all_requests:
        print("\nNo service requests have been raised yet.\n")
        return
    display_requests_table(all_requests)


def handle_view_request_by_id(
    requests: list[ServiceRequest],
    recent_stack: Stack | None = None,
) -> None:
    """Look up a request by ID, display it, and push its ID onto the stack."""
    if not requests:
        print("\nNo service requests are available to search.\n")
        return

    request_id = prompt_non_empty(
        "Enter Request ID (e.g., REQ-0001): ", "Request ID"
    )
    match = find_request_by_id(requests, request_id)
    if match is None:
        print(f"\nNo service request found with ID '{request_id}'.\n")
        return

    if recent_stack is not None:
        record_recently_viewed(recent_stack, match.request_id)
    display_request_details(match)


def handle_search_requests(requests: list[ServiceRequest]) -> None:
    """Search requests by ID or requester name and display matches."""
    if not requests:
        print("\nNo service requests are available to search.\n")
        return

    query = prompt_non_empty(
        "Enter Request ID or requester name to search: ", "Search query"
    )
    matches = search_requests(requests, query)
    if not matches:
        print(f"\nNo service requests matched '{query}'.\n")
        return

    print(f"\nSearch results for '{query}':")
    display_requests_table(matches)


def _handle_filter(
    requests: list[ServiceRequest],
    filter_label: str,
    prompt_fn: Callable[[], str],
    filter_fn: Callable[[list[ServiceRequest], str], list[ServiceRequest]],
) -> None:
    """Shared handler to prompt for a filter criterion and show results."""
    if not requests:
        print("\nNo service requests are available to filter.\n")
        return

    selected_value = prompt_fn()
    matches = filter_fn(requests, selected_value)
    if not matches:
        print(
            f"\nNo service requests found with {filter_label} "
            f"'{selected_value}'.\n"
        )
        return

    print(f"\nRequests with {filter_label} '{selected_value}':")
    display_requests_table(matches)


def handle_update_status(
    requests: list[ServiceRequest],
    data_file: Path | None = None,
    can_save: bool = True,
    pending_queue: Queue | None = None,
    audit_trail: SinglyLinkedList | None = None,
) -> None:
    """Prompt for a request ID, update status, sync queue, audit, and save."""
    if not requests:
        print("\nNo service requests are available to update.\n")
        return

    request_id = prompt_non_empty(
        "Enter Request ID to update (e.g., REQ-0001): ", "Request ID"
    )
    match = find_request_by_id(requests, request_id)
    if match is None:
        print(f"\nNo service request found with ID '{request_id}'.\n")
        return

    print(f"Current status of {match.request_id}: {match.status}")
    new_status = prompt_status()
    updated = update_request_status(
        requests, match.request_id, new_status, audit_trail=audit_trail
    )
    if pending_queue is not None:
        sync_pending_queue(pending_queue, requests)

    print(
        f"\nSuccess: Request {updated.request_id} status updated to "
        f"'{updated.status}'.\n"
    )
    _persist_if_enabled(requests, data_file, can_save)


def handle_summary_report(requests: list[ServiceRequest]) -> None:
    """Display summary counts for total requests, status, and priority."""
    summary = build_summary_counts(requests)
    print("\n--- Helpdesk Summary Report ---")
    print(f"Total Requests: {summary['total_requests']}")

    print("\nRequests by Status:")
    status_counts = summary["by_status"]
    if isinstance(status_counts, dict):
        for status_name, count in status_counts.items():
            print(f"  {status_name:<12}: {count}")

    print("\nRequests by Priority:")
    priority_counts = summary["by_priority"]
    if isinstance(priority_counts, dict):
        for priority_name, count in priority_counts.items():
            print(f"  {priority_name:<12}: {count}")
    print("-" * 31 + "\n")


def _prompt_menu_option(prompt_text: str, valid_options: tuple[str, ...]) -> str:
    """Prompt repeatedly until one of the expected choice strings is entered."""
    while True:
        choice = input(prompt_text).strip()
        if choice in valid_options:
            return choice
        options_text = ", ".join(valid_options)
        print(f"Error: Invalid choice '{choice}'. Enter one of: {options_text}.")


def handle_traversal_analysis_demo(requests: list[ServiceRequest]) -> None:
    """Demonstrate O(n) linear traversal and element-inspection counts."""
    analysis = demonstrate_traversal(requests)
    visited = analysis["visited_ids"]
    print("\n--- Day 11: Linear Traversal & Big-O Analysis ---")
    print(f"Collection Size (n) : {analysis['total_elements']}")
    print(f"Elements Examined   : {analysis['elements_examined']}")
    if isinstance(visited, list) and visited:
        print(f"Traversal Order     : {' -> '.join(visited)}")
    else:
        print("Traversal Order     : (empty list)")

    print("\nStatus Counts (from traversal):")
    status_counts = analysis["status_counts"]
    if isinstance(status_counts, dict):
        for status_name, count in status_counts.items():
            print(f"  {status_name:<12}: {count}")

    print("\nPriority Counts (from traversal):")
    priority_counts = analysis["priority_counts"]
    if isinstance(priority_counts, dict):
        for priority_name, count in priority_counts.items():
            print(f"  {priority_name:<12}: {count}")

    print(
        "\nComplexity Note: Visiting each element once takes O(n) time "
        "because work scales linearly with the number of requests (n).\n"
    )


def handle_search_comparison_demo(requests: list[ServiceRequest]) -> None:
    """Compare manual linear search (O(n)) and binary search (O(log n))."""
    if not requests:
        print("\nNo service requests are available to search.\n")
        return

    print("\n--- Day 12: Linear Search vs. Binary Search ---")
    target_id = prompt_non_empty(
        "Enter Request ID to search (e.g., REQ-0001): ", "Request ID"
    )

    linear_match, linear_steps = linear_search_with_steps(requests, target_id)

    already_sorted = is_sorted_by_id(requests)
    sorted_copy = (
        list(requests)
        if already_sorted
        else insertion_sort(requests, sort_by="id")
    )
    binary_match, binary_steps = binary_search_with_steps(
        sorted_copy, target_id
    )

    print("\nComparison Results:")
    print(
        f"  1. Linear Search (O(n))     : "
        f"{'Found' if linear_match else 'Not found'} "
        f"after {linear_steps} comparison(s)."
    )
    print("     Prerequisite             : None (works on unsorted lists).")
    print(
        f"  2. Binary Search (O(log n)) : "
        f"{'Found' if binary_match else 'Not found'} "
        f"after {binary_steps} comparison(s)."
    )
    if already_sorted:
        print("     Prerequisite             : List was already sorted by ID.")
    else:
        print(
            "     Prerequisite             : Required sorting a copy by ID "
            "first."
        )

    if binary_match is not None:
        display_request_details(binary_match)
    else:
        print(f"\nNo service request found with ID '{target_id}'.\n")


def handle_sorting_demo(requests: list[ServiceRequest]) -> None:
    """Demonstrate manual Bubble, Selection, and Insertion Sort on copies."""
    if not requests:
        print("\nNo service requests are available to sort.\n")
        return

    print("\n--- Day 12: Manual Sorting Algorithms Demo ---")
    print("Sort By:")
    print("  1. Request ID (Ascending: REQ-0001, REQ-0002, ...)")
    print("  2. Priority (Critical -> High -> Medium -> Low)")
    field_choice = _prompt_menu_option("Choose field (1-2): ", ("1", "2"))
    sort_by = "id" if field_choice == "1" else "priority"

    print("\nSorting Algorithm:")
    print("  1. Bubble Sort")
    print("  2. Selection Sort")
    print("  3. Insertion Sort")
    print("  4. Compare All Three")
    algo_choice = _prompt_menu_option(
        "Choose algorithm (1-4): ", ("1", "2", "3", "4")
    )

    if algo_choice == "1":
        sorted_reqs, cmp_cnt, swp_cnt = bubble_sort_with_metrics(
            requests, sort_by
        )
        print(
            f"\nBubble Sort ({sort_by}) -> {cmp_cnt} comparison(s), "
            f"{swp_cnt} swap(s)."
        )
        print(SORT_COMPARISON_NOTES["bubble"])
        display_requests_table(sorted_reqs)
    elif algo_choice == "2":
        sorted_reqs, cmp_cnt, swp_cnt = selection_sort_with_metrics(
            requests, sort_by
        )
        print(
            f"\nSelection Sort ({sort_by}) -> {cmp_cnt} comparison(s), "
            f"{swp_cnt} swap(s)."
        )
        print(SORT_COMPARISON_NOTES["selection"])
        display_requests_table(sorted_reqs)
    elif algo_choice == "3":
        sorted_reqs, cmp_cnt, shf_cnt = insertion_sort_with_metrics(
            requests, sort_by
        )
        print(
            f"\nInsertion Sort ({sort_by}) -> {cmp_cnt} comparison(s), "
            f"{shf_cnt} shift(s)."
        )
        print(SORT_COMPARISON_NOTES["insertion"])
        display_requests_table(sorted_reqs)
    else:
        b_reqs, b_cmp, b_swp = bubble_sort_with_metrics(requests, sort_by)
        _, s_cmp, s_swp = selection_sort_with_metrics(requests, sort_by)
        _, i_cmp, i_shf = insertion_sort_with_metrics(requests, sort_by)
        print(f"\nSorting Comparison on {len(requests)} request(s) ({sort_by}):")
        print(f"  Bubble Sort    : {b_cmp} comparison(s), {b_swp} swap(s)")
        print(f"  Selection Sort : {s_cmp} comparison(s), {s_swp} swap(s)")
        print(f"  Insertion Sort : {i_cmp} comparison(s), {i_shf} shift(s)")
        print(f"\n  - {SORT_COMPARISON_NOTES['bubble']}")
        print(f"  - {SORT_COMPARISON_NOTES['selection']}")
        print(f"  - {SORT_COMPARISON_NOTES['insertion']}")
        display_requests_table(b_reqs)

    print("Note: The original stored request order was not modified.\n")


def handle_display_recent_history(
    requests: list[ServiceRequest], recent_stack: Stack
) -> None:
    """Display recently viewed requests in LIFO order using Stack.peek/display."""
    print("\n--- Day 13: Recently Viewed Requests (Stack - LIFO) ---")
    if recent_stack.is_empty():
        print("Recently viewed history is empty.\n")
        return

    top_id = recent_stack.peek()
    print(f"Most Recent (Peek) : {top_id}")
    print(f"History Entries    : {recent_stack.size()} (max 10)")
    print("\nViewing History (Most Recent First):")
    for position, req_id in enumerate(recent_stack.display(), start=1):
        match = find_request_by_id(requests, req_id)
        if match is not None:
            print(
                f"  {position:>2}. {req_id} | {match.category} | "
                f"{match.priority} | {match.status}"
            )
        else:
            print(f"  {position:>2}. {req_id} (no longer in collection)")
    print()


def handle_pop_recent_history(recent_stack: Stack) -> None:
    """Pop and remove the most recently viewed request ID from the stack."""
    print("\n--- Day 13: Remove Most Recently Viewed Entry (Stack Pop) ---")
    removed_id = recent_stack.pop()
    if removed_id is None:
        print("Recently viewed history is already empty. Nothing to remove.\n")
        return
    print(
        f"Removed '{removed_id}' from the top of history. "
        f"Remaining entries: {recent_stack.size()}.\n"
    )


def handle_display_pending_queue(
    requests: list[ServiceRequest], pending_queue: Queue
) -> None:
    """Synchronize and display the FIFO pending-request processing queue."""
    sync_pending_queue(pending_queue, requests)
    print("\n--- Day 14: Pending Processing Queue (FIFO) ---")
    if pending_queue.is_empty():
        print("Pending processing queue is empty.\n")
        return

    print(f"Next in Queue (Front) : {pending_queue.front()}")
    print(f"Pending Queue Size    : {pending_queue.size()}")
    print("\nQueue Order (Front -> Rear):")
    for position, req_id in enumerate(pending_queue.display(), start=1):
        match = find_request_by_id(requests, req_id)
        if match is not None:
            print(
                f"  {position:>2}. {req_id} | {match.requester_name} | "
                f"{match.category} | {match.priority}"
            )
    print()


def handle_process_next_pending(
    requests: list[ServiceRequest],
    pending_queue: Queue,
    data_file: Path | None = None,
    can_save: bool = True,
    audit_trail: SinglyLinkedList | None = None,
) -> None:
    """Dequeue next Pending request, set In Progress, audit, and persist."""
    print("\n--- Day 14: Process Next Pending Request (FIFO Dequeue) ---")
    processed = process_next_pending_request(
        requests, pending_queue, audit_trail=audit_trail
    )
    if processed is None:
        print("No pending requests available to process. Queue is empty.\n")
        return

    print(
        f"Processed {processed.request_id}: status updated from "
        "'Pending' to 'In Progress'."
    )
    display_request_details(processed)
    _persist_if_enabled(requests, data_file, can_save)


def _display_audit_entries(entries: list[dict[str, str]]) -> None:
    """Format and print status audit trail entries."""
    for index, entry in enumerate(entries, start=1):
        print(
            f"  {index:>2}. [{entry['timestamp']}] {entry['request_id']} | "
            f"{entry['previous_status']} -> {entry['new_status']} | "
            f"{entry['description']}"
        )


def handle_view_audit_trail(audit_trail: SinglyLinkedList) -> None:
    """Display all status-change audit entries in chronological order."""
    print("\n--- Day 15: Status Audit Trail (Singly Linked List) ---")
    print(
        "Note: This audit trail is session-scoped in memory and resets "
        "when the application restarts."
    )
    entries = get_audit_entries(audit_trail)
    if not entries:
        print("No status changes have been recorded in this session yet.\n")
        return

    print(f"Total Recorded Changes: {audit_trail.size()}\n")
    _display_audit_entries(entries)
    print()


def handle_search_audit_trail(audit_trail: SinglyLinkedList) -> None:
    """Search session status-change audit entries by request ID."""
    print("\n--- Day 15: Search Status Audit Trail by Request ID ---")
    if audit_trail.is_empty():
        print("No status changes have been recorded in this session yet.\n")
        return

    target_id = prompt_non_empty(
        "Enter Request ID to inspect audit history: ", "Request ID"
    )
    matches = search_audit_trail_by_id(audit_trail, target_id)
    if not matches:
        print(
            f"\nNo audit entries found for '{target_id}' in this session.\n"
        )
        return

    print(f"\nAudit Entries for '{target_id.upper()}' (chronological):")
    _display_audit_entries(matches)
    print()


def handle_linked_list_demo() -> None:
    """Demonstrate core SinglyLinkedList node insertions, search, and delete."""
    print("\n--- Day 15: Singly Linked List Operations Demo ---")
    demo_list = SinglyLinkedList()
    print(f"Initial state        : {demo_list.display()} (size={demo_list.size()})")

    demo_list.insert_at_end("REQ-0002")
    demo_list.insert_at_end("REQ-0003")
    demo_list.insert_at_beginning("REQ-0001")
    print(f"After insertions     : {demo_list.display()} (size={demo_list.size()})")

    found = demo_list.search("REQ-0002")
    missing = demo_list.search("REQ-9999")
    print(f"Search 'REQ-0002'    : {found}")
    print(f"Search 'REQ-9999'    : {missing}")

    demo_list.delete_by_value("REQ-0001")
    print(f"Delete head REQ-0001 : {demo_list.display()} (size={demo_list.size()})")
    demo_list.delete_by_value("REQ-0003")
    print(f"Delete tail REQ-0003 : {demo_list.display()} (size={demo_list.size()})")
    print(f"Traverse list output : {demo_list.traverse()}\n")


def handle_recursion_demo(requests: list[ServiceRequest]) -> None:
    """Demonstrate recursion vs. iteration on a small educational dataset."""
    print("\n--- Day 16: Recursion & Iterative Comparison Demo ---")
    # Keep the demonstration dataset small (at most 5 items) for safety.
    if requests:
        sample_ids = [req.request_id for req in requests[:5]]
        sample_numbers = [index + 1 for index in range(len(sample_ids))]
    else:
        sample_ids = ["REQ-DEMO-1", "REQ-DEMO-2", "REQ-DEMO-3"]
        sample_numbers = [10, 20, 30]

    sample_linked_list = SinglyLinkedList()
    for item_id in sample_ids:
        sample_linked_list.insert_at_end(item_id)

    iter_cnt = iterative_count(sample_ids)
    rec_cnt = recursive_count(sample_ids)
    iter_total = iterative_sum(sample_numbers)
    rec_total = recursive_sum(sample_numbers)
    ll_rec_cnt = recursive_linked_list_count(sample_linked_list.head)
    ll_rec_values = recursive_linked_list_traversal(sample_linked_list.head)

    print(f"Educational Dataset  : {sample_ids}")
    print(f"Sample Numbers       : {sample_numbers}")
    print(f"Iterative Count      : {iter_cnt}")
    print(f"Recursive Count      : {rec_cnt}")
    print(f"Iterative Sum        : {iter_total}")
    print(f"Recursive Sum        : {rec_total}")
    print(f"Linked-List Count    : {ll_rec_cnt}")
    print(f"Recursive Traversal  : {ll_rec_values}")
    print(
        "\nCall Stack Note: Each recursive call pauses and pushes a frame onto "
        "the call stack until reaching the base case (index >= len or "
        "node is None), then unwinds in reverse order.\n"
    )


def build_campus_category_tree() -> BinaryTree:
    """Build the fixed 7-node educational support-hierarchy binary tree."""
    tree = BinaryTree()
    tree.insert_level_order(
        [
            "Campus Support",
            "Technical Services",
            "Facility Services",
            "IT Support",
            "Library",
            "Maintenance",
            "Hostel",
        ]
    )
    return tree


def handle_binary_tree_demo() -> None:
    """Demonstrate binary tree terminology and the three traversals."""
    print("\n--- Day 17: Binary Tree Demo (Campus Support Hierarchy) ---")
    tree = build_campus_category_tree()
    print("Tree diagram:")
    print("                 Campus Support")
    print("                /               \\")
    print("       Technical Services     Facility Services")
    print("         /          \\           /            \\")
    print("   IT Support    Library   Maintenance      Hostel")
    print(
        "\nNote: 'Technical Services' and 'Facility Services' are grouping "
        "labels for this demo,\nnot request categories. A binary node has at "
        "most TWO children, so this 7-node tree\nshows four categories; the "
        "full 5-category list would need a general (multi-child) tree."
    )

    print("\nNode relationships (root, parent, children, leaf, depth):")
    for line in tree.describe_structure():
        print(f"  {line}")
    print(f"\nRoot    : {tree.root.data if tree.root else None}")
    print(f"Leaves  : {tree.leaves()}")
    print(f"Nodes   : {tree.size()}   Height: {tree.height()} edge(s)")

    print("\nTraversals:")
    for line in tree.display_traversals().splitlines():
        print(f"  {line}")

    print("\nEdge cases:")
    empty_tree = BinaryTree()
    print(f"  Empty tree  : {empty_tree.display_traversals()}")
    single_tree = BinaryTree()
    single_tree.insert_level_order(["Only Node"])
    print(f"  Single node : preorder={single_tree.preorder(single_tree.root)}")

    print(
        "\nNote: Inorder (Left, Node, Right) is specific to binary trees "
        "because it visits a node\nbetween its left and right children. "
        "Each traversal visits every node once: O(n) time.\n"
    )


def handle_hash_table_demo(
    requests: list[ServiceRequest],
    request_index: HashTable | None = None,
) -> None:
    """Demonstrate the HashTable, collisions, and the request ID index."""
    print("\n--- Day 18: Hash Table & Request ID Index Demo ---")
    print(
        "A hash table stores key -> value pairs. A hash function turns the "
        "key into a number\nthat guides where to look, so lookups avoid "
        "scanning every item. Python's built-in\ndictionary is implemented "
        "with a hash table; HashTable wraps a dict for teaching.\n"
    )

    print("Part 1: Basic HashTable operations (sample data)")
    table = HashTable()
    table.insert("REQ-0001", "Network down")
    table.insert("REQ-0002", "Broken fan")
    print(f"  After 2 inserts       : size={table.size()}")
    print(f"  get('REQ-0002')       : {table.get('REQ-0002')}")
    print(f"  get('REQ-9999')       : {table.get('REQ-9999')} (missing key)")
    print(f"  contains('REQ-0001')  : {table.contains('REQ-0001')}")
    table.insert("REQ-0002", "Fan replaced")
    print(f"  Update REQ-0002       : {table.get('REQ-0002')} (size={table.size()})")
    print(f"  delete('REQ-0001')    : {table.delete('REQ-0001')}")
    print(f"  delete('REQ-0001')    : {table.delete('REQ-0001')} (already gone)")
    for line in table.display():
        print(f"  Entry: {line}")

    print("\nPart 2: Collisions (toy hash: sum of character codes % 3 buckets)")
    buckets: dict[int, list[str]] = {}
    for number in range(1, 6):
        key = f"REQ-{number:04d}"
        buckets.setdefault(simple_bucket_index(key, 3), []).append(key)
    for bucket_number in sorted(buckets):
        keys_text = ", ".join(buckets[bucket_number])
        marker = "  <- collision" if len(buckets[bucket_number]) > 1 else ""
        print(f"  Bucket {bucket_number}: {keys_text}{marker}")
    print(
        "  Several keys sharing a bucket is a collision. Real hash tables "
        "resolve collisions\n  internally. (This toy function is NOT "
        "Python's real hashing algorithm.)"
    )

    print("\nPart 3: Request ID index (key = request ID, value = request)")
    if request_index is None:
        request_index = build_request_index(requests)
    rebuilt = sync_request_index(request_index, requests)
    print(f"  Index entries: {request_index.size()} | Requests: {len(requests)}")
    if rebuilt:
        print("  (The index was out of date and was rebuilt from the list.)")
    if not requests:
        print("  No service requests are available for the lookup comparison.\n")
        return

    target_id = prompt_non_empty(
        "Enter Request ID to look up (e.g., REQ-0001): ", "Request ID"
    )
    linear_match, linear_steps = linear_search_with_steps(requests, target_id)
    indexed_match = find_request_indexed(request_index, target_id)

    print("\nComparison Results:")
    print(
        f"  1. Linear search (O(n))          : "
        f"{'Found' if linear_match else 'Not found'} "
        f"after {linear_steps} comparison(s)."
    )
    print(
        f"  2. Dictionary index (avg O(1))   : "
        f"{'Found' if indexed_match else 'Not found'} "
        "using 1 hash lookup."
    )
    print(
        "  With a few requests the difference is small; as n grows, linear "
        "search\n  needs more comparisons while the dictionary lookup stays "
        "about the same.\n  Worst case for a dictionary is O(n) if many "
        "keys collide (rare in practice)."
    )
    print(
        "  The request list remains the canonical store; the index is "
        "derived from it.\n  Status changes need no rebuild because the "
        "index points to the same object."
    )
    if indexed_match is not None:
        display_request_details(indexed_match)
    else:
        print(f"\nNo service request found with ID '{target_id}'.\n")


def _print_graph_traversal(label: str, order: list[str]) -> None:
    """Print one traversal result on a single line."""
    print(f"  {label:<4}: {' -> '.join(order) if order else '(nothing visited)'}")


def handle_graph_demo() -> None:
    """Demonstrate the campus graph with BFS and DFS traversals."""
    print("\n--- Day 19: Campus Graph Demo (BFS & DFS) ---")
    graph: Graph = build_campus_graph()
    print("Map (undirected: every edge works in both directions):")
    print("  Main Building --- Library")
    print("       |      \\          |")
    print("       |       +---- Computer Lab --- Workshop")
    print("  Administration                         |")
    print("       +------------ Hostel -------------+")

    print(f"\nVertices ({graph.vertex_count()}): {', '.join(graph.vertices())}")
    print(f"Edges ({graph.edge_count()}):")
    for source, destination in graph.edges():
        print(f"  {source} <-> {destination}")

    print("\nAdjacency list (each vertex -> its neighbours):")
    for line in graph.display():
        print(f"  {line}")

    start = "Main Building"
    print(f"\nTraversals starting from '{start}':")
    _print_graph_traversal("BFS", graph.bfs(start))
    _print_graph_traversal("DFS", graph.dfs(start))
    print(
        "\nBFS vs DFS:\n"
        "  - BFS visits level by level (all neighbours first), using a "
        "queue.\n"
        "  - DFS follows one path as deep as possible, then backs up, "
        "using recursion.\n"
        "  - Both keep a visited set, so the cycles in this map never cause "
        "repeat visits.\n"
        "  - Both run in O(V + E) time, where V = vertices and E = edges."
    )
    print(
        f"\nSafety check: BFS from an unknown place -> "
        f"{graph.bfs('Cafeteria')}\n"
    )


def run_menu_loop(
    requests: list[ServiceRequest] | None = None,
    data_file: Path | None = None,
    can_save: bool = True,
    recent_stack: Stack | None = None,
    pending_queue: Queue | None = None,
    audit_trail: SinglyLinkedList | None = None,
    request_index: HashTable | None = None,
) -> None:
    """Run the interactive console menu until the user chooses to exit."""
    if requests is None:
        requests = []
    if recent_stack is None:
        recent_stack = Stack()
    if pending_queue is None:
        pending_queue = build_pending_queue(requests)
    if audit_trail is None:
        audit_trail = SinglyLinkedList()
    if request_index is None:
        request_index = build_request_index(requests)

    while True:
        display_main_menu()
        try:
            choice = get_menu_choice()
            if choice == "1":
                handle_create_request(
                    requests, data_file, can_save, pending_queue,
                    request_index,
                )
            elif choice == "2":
                handle_display_all_requests(requests)
            elif choice == "3":
                handle_view_request_by_id(requests, recent_stack)
            elif choice == "4":
                handle_search_requests(requests)
            elif choice == "5":
                _handle_filter(
                    requests, "category", prompt_category,
                    filter_requests_by_category,
                )
            elif choice == "6":
                _handle_filter(
                    requests, "priority", prompt_priority,
                    filter_requests_by_priority,
                )
            elif choice == "7":
                _handle_filter(
                    requests, "status", prompt_status,
                    filter_requests_by_status,
                )
            elif choice == "8":
                handle_update_status(
                    requests, data_file, can_save, pending_queue, audit_trail
                )
            elif choice == "9":
                handle_summary_report(requests)
            elif choice == "10":
                display_foundation_status()
            elif choice == "11":
                handle_traversal_analysis_demo(requests)
            elif choice == "12":
                handle_search_comparison_demo(requests)
            elif choice == "13":
                handle_sorting_demo(requests)
            elif choice == "14":
                handle_display_recent_history(requests, recent_stack)
            elif choice == "15":
                handle_pop_recent_history(recent_stack)
            elif choice == "16":
                handle_display_pending_queue(requests, pending_queue)
            elif choice == "17":
                handle_process_next_pending(
                    requests, pending_queue, data_file, can_save, audit_trail
                )
            elif choice == "18":
                handle_view_audit_trail(audit_trail)
            elif choice == "19":
                handle_search_audit_trail(audit_trail)
            elif choice == "20":
                handle_linked_list_demo()
            elif choice == "21":
                handle_recursion_demo(requests)
            elif choice == "22":
                handle_binary_tree_demo()
            elif choice == "23":
                handle_hash_table_demo(requests, request_index)
            elif choice == "24":
                handle_graph_demo()
            elif choice == "0":
                _persist_if_enabled(requests, data_file, can_save)
                print(
                    "\nThank you for using the Campus Helpdesk System. "
                    "Goodbye!"
                )
                break
            else:
                print(
                    "\nInvalid selection. Please enter a number from 0 to 24.\n"
                )
        except (EOFError, KeyboardInterrupt):
            print("\nInput interrupted. Exiting application.")
            break


def main() -> None:
    """Load persisted requests, initialize structures, and run menu loop."""
    display_welcome_screen()

    can_save = True
    try:
        requests = load_requests(DEFAULT_DATA_FILE)
        print(f"Loaded {len(requests)} saved service request(s).\n")
    except StorageError as exc:
        requests = []
        can_save = False
        print(f"Storage Error: {exc}")
        print(
            "Starting with an empty in-memory session. Auto-save is disabled "
            "so existing data is not overwritten.\n"
        )

    pending_queue = build_pending_queue(requests)
    recent_stack = Stack()
    audit_trail = SinglyLinkedList()
    request_index = build_request_index(requests)
    run_menu_loop(
        requests,
        data_file=DEFAULT_DATA_FILE,
        can_save=can_save,
        recent_stack=recent_stack,
        pending_queue=pending_queue,
        audit_trail=audit_trail,
        request_index=request_index,
    )


# Standard Python entry-point guard: ensures main() runs only when this file
# is executed directly, not when it is imported as a module.
if __name__ == "__main__":
    main()
