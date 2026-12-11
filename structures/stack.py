"""Manual Stack (LIFO) data structure implementation (Day 13).

Implemented using a Python list internally without capacity limits.
Follows Last In, First Out (LIFO): the most recently pushed item is
the first item popped.
"""

from typing import Any


class Stack:
    """A reusable Last-In, First-Out (LIFO) stack backed by a Python list."""

    def __init__(self) -> None:
        """Initialize an empty stack."""
        # The end of the list (index -1) represents the top of the stack.
        self._items: list[Any] = []

    def push(self, item: Any) -> None:
        """Push an item onto the top of the stack.

        Time complexity: O(1) amortized (Python list append).
        """
        self._items.append(item)

    def pop(self) -> Any | None:
        """Remove and return the top item from the stack, or None if empty.

        Time complexity: O(1) (removes from the end of the Python list).
        """
        if self.is_empty():
            return None
        return self._items.pop()

    def peek(self) -> Any | None:
        """Return the top item without removing it, or None if empty.

        Time complexity: O(1).
        """
        if self.is_empty():
            return None
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack contains no items, False otherwise.

        Time complexity: O(1).
        """
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items currently on the stack.

        Time complexity: O(1).
        """
        return len(self._items)

    def display(self) -> list[Any]:
        """Return a list of items in LIFO order (top to bottom).

        Does not modify the stack. Time complexity: O(n).
        """
        # Iterate backwards from the top of the stack to the bottom.
        lifo_items: list[Any] = []
        for index in range(len(self._items) - 1, -1, -1):
            lifo_items.append(self._items[index])
        return lifo_items

    def __str__(self) -> str:
        """Return a readable LIFO representation of the stack."""
        if self.is_empty():
            return "Stack(empty)"
        formatted = ", ".join(str(item) for item in self.display())
        return f"Stack(top -> bottom: [{formatted}])"
