"""Manual Singly Linked List data structure implementation (Day 15).

Implemented using explicit Node objects linked via 'next' references,
without using a Python list as the underlying storage structure.
"""

from typing import Any


class Node:
    """Represents a single node in a singly linked list.

    Each node stores one piece of data and a reference ('next') pointing
    either to the following Node or to None if it is the last node.
    """

    def __init__(self, data: Any, next_node: "Node | None" = None) -> None:
        """Initialize a node with data and an optional next reference."""
        self.data = data
        self.next: Node | None = next_node


class SinglyLinkedList:
    """A manual Singly Linked List maintaining a head reference and size."""

    def __init__(self) -> None:
        """Initialize an empty singly linked list."""
        self.head: Node | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        """Return True if the list has no nodes, False otherwise.

        Time complexity: O(1).
        """
        return self.head is None

    def size(self) -> int:
        """Return the number of nodes in the list.

        Time complexity: O(1) (tracked via _size counter).
        """
        return self._size

    def insert_at_beginning(self, data: Any) -> None:
        """Insert a new node containing data at the front (head) of the list.

        Time complexity: O(1).
        """
        # New node points to the current head, then becomes the new head.
        new_node = Node(data, self.head)
        self.head = new_node
        self._size += 1

    def insert_at_end(self, data: Any) -> None:
        """Insert a new node containing data at the tail of the list.

        Time complexity: O(n) because we traverse from head to the last node.
        """
        new_node = Node(data)
        if self.head is None:
            self.head = new_node
            self._size += 1
            return

        # Walk node by node until reaching the node whose next is None.
        current = self.head
        while current.next is not None:
            current = current.next
        current.next = new_node
        self._size += 1

    def delete_by_value(self, value: Any) -> bool:
        """Delete the first node whose data equals value.

        Returns True if a node was deleted, or False if not found / empty.
        Time complexity: O(n) (O(1) when the head node matches).
        """
        if self.head is None:
            return False

        # Case 1: The node to delete is the head node.
        if self.head.data == value:
            self.head = self.head.next
            self._size -= 1
            return True

        # Case 2: Search for the node while keeping track of the previous node.
        previous = self.head
        current = self.head.next
        while current is not None:
            if current.data == value:
                # Bypass 'current' so 'previous' links directly to current.next.
                previous.next = current.next
                self._size -= 1
                return True
            previous = current
            current = current.next

        return False

    def search(self, value: Any) -> Any | None:
        """Search sequentially from head for a node whose data equals value.

        Returns the matching node data if found, or None if not found.
        Time complexity: O(n).
        """
        current = self.head
        while current is not None:
            if current.data == value:
                return current.data
            current = current.next
        return None

    def traverse(self) -> list[Any]:
        """Visit every node from head to tail and return values in order.

        Returns an empty list when the linked list is empty.
        Time complexity: O(n).
        """
        values: list[Any] = []
        current = self.head
        while current is not None:
            values.append(current.data)
            current = current.next
        return values

    def display(self) -> str:
        """Return a readable arrow representation of linked nodes.

        Time complexity: O(n).
        """
        if self.head is None:
            return "Empty linked list (head -> None)"

        parts: list[str] = []
        current = self.head
        while current is not None:
            parts.append(str(current.data))
            current = current.next
        return " -> ".join(parts) + " -> None"

    def __str__(self) -> str:
        """Return the readable node-chain display string."""
        return self.display()
