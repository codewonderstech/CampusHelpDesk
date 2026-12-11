"""Educational recursion implementations and iterative comparisons (Day 16).

Demonstrates base cases, recursive progression, and call-stack unwinding on
small sequences and SinglyLinkedList nodes. Note: Each active recursive call
adds a frame to Python's call stack (O(n) stack space), so iterative loops
are preferred for very large datasets to avoid RecursionError.
"""

from typing import Any

from structures.linked_list import Node


def recursive_count(items: list[Any] | tuple[Any, ...], index: int = 0) -> int:
    """Recursively count the number of elements in items starting at index.

    Base case: When index reaches len(items), zero elements remain.
    Recursive case: Count 1 for the current element plus the count of the
    remaining slice starting at index + 1.

    Time complexity: O(n). Call-stack space: O(n).
    """
    # Base case: no remaining items at or past the end of the sequence.
    if index >= len(items):
        return 0
    # Recursive step: advance index by 1 toward the base case.
    return 1 + recursive_count(items, index + 1)


def iterative_count(items: list[Any] | tuple[Any, ...]) -> int:
    """Iteratively count elements in items using a loop (O(n) time, O(1) space)."""
    total = 0
    for _ in items:
        total += 1
    return total


def recursive_sum(
    numbers: list[int | float] | tuple[int | float, ...], index: int = 0
) -> int | float:
    """Recursively compute the sum of numeric elements in numbers.

    Handles an empty collection by returning 0 at the base case.
    Time complexity: O(n). Call-stack space: O(n).
    """
    # Base case: empty sequence or reached the end of numbers.
    if index >= len(numbers):
        return 0
    # Recursive step: add current number to the sum of the remaining numbers.
    return numbers[index] + recursive_sum(numbers, index + 1)


def iterative_sum(
    numbers: list[int | float] | tuple[int | float, ...],
) -> int | float:
    """Iteratively compute the sum of numeric elements (O(n) time, O(1) space)."""
    total: int | float = 0
    for value in numbers:
        total += value
    return total


def recursive_linked_list_count(node: Node | None) -> int:
    """Recursively count linked-list nodes starting from node.

    Base case: When node is None, we have passed the tail (0 nodes remain).
    Recursive case: Count 1 for node plus recursive count of node.next.

    Time complexity: O(n). Call-stack space: O(n).
    """
    # Base case: end of linked list reached.
    if node is None:
        return 0
    # Recursive step: move one link forward toward None.
    return 1 + recursive_linked_list_count(node.next)


def iterative_linked_list_count(node: Node | None) -> int:
    """Iteratively count linked-list nodes (O(n) time, O(1) space)."""
    total = 0
    current = node
    while current is not None:
        total += 1
        current = current.next
    return total


def recursive_linked_list_traversal(node: Node | None) -> list[Any]:
    """Recursively traverse linked-list nodes and return data values in order.

    Does not modify the linked list.
    Base case: When node is None, return an empty list.
    Recursive case: Combine [node.data] with the traversal of node.next.

    Time complexity: O(n). Call-stack space: O(n).
    """
    # Base case: reached the end of the node chain.
    if node is None:
        return []
    # Recursive step: current node's data followed by remaining nodes.
    return [node.data] + recursive_linked_list_traversal(node.next)


def iterative_linked_list_traversal(node: Node | None) -> list[Any]:
    """Iteratively traverse linked-list nodes (O(n) time, O(n) output)."""
    values: list[Any] = []
    current = node
    while current is not None:
        values.append(current.data)
        current = current.next
    return values
