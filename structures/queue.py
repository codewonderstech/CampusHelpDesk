"""Manual FIFO Queue data structure implementation (Day 14).

Implemented using a plain Python list internally (without collections.deque
or queue.Queue) so learners can directly observe how list-based FIFO works
and why removing from index 0 takes O(n) time.
"""

from typing import Any


class Queue:
    """A reusable First-In, First-Out (FIFO) queue backed by a Python list."""

    def __init__(self) -> None:
        """Initialize an empty queue."""
        # Index 0 represents the front of the queue; index -1 is the rear.
        self._items: list[Any] = []

    def enqueue(self, item: Any) -> None:
        """Add an item to the rear (end) of the queue.

        Time complexity: O(1) amortized (Python list append).
        """
        self._items.append(item)

    def dequeue(self) -> Any | None:
        """Remove and return the front item, or None if the queue is empty.

        Time complexity: O(n). Removing index 0 from a Python list requires
        shifting all remaining (n - 1) elements one position to the left.
        """
        if self.is_empty():
            return None
        return self._items.pop(0)

    def front(self) -> Any | None:
        """Return the front item without removing it, or None if empty.

        Time complexity: O(1) (direct index lookup at position 0).
        """
        if self.is_empty():
            return None
        return self._items[0]

    def is_empty(self) -> bool:
        """Return True if the queue contains no items, False otherwise.

        Time complexity: O(1).
        """
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items currently in the queue.

        Time complexity: O(1).
        """
        return len(self._items)

    def display(self) -> list[Any]:
        """Return a list copy of items in FIFO order (front to rear).

        Does not modify the queue. Time complexity: O(n).
        """
        return list(self._items)

    def __str__(self) -> str:
        """Return a readable FIFO representation of the queue."""
        if self.is_empty():
            return "Queue(empty)"
        formatted = ", ".join(str(item) for item in self._items)
        return f"Queue(front -> rear: [{formatted}])"
