"""Educational hash table wrapper around Python's built-in dict (Day 18).

Key ideas
---------
- A hash table stores key -> value pairs.
- A HASH FUNCTION turns a key (such as "REQ-0003") into a number. That
  number tells the table roughly where to look, so it does not have to scan
  every item.
- Python's built-in ``dict`` is implemented with a hash table. This class
  does NOT recreate Python's internal hashing; it wraps a dict so students
  can practise the hash-table operations with clear names.
- COLLISION: two different keys can map to the same position. Real hash
  tables handle this internally (for example by probing for another free
  slot), which is why dictionary lookups stay correct.

Complexity (introductory level)
-------------------------------
- insert / get / delete / contains: O(1) on average.
- Worst case: O(n), when many keys collide and must be checked one by one.
  This is rare with Python's well-designed hashing.
- display / keys: O(n).  size: O(1).
- Keys must be hashable (strings, numbers, tuples). Lists cannot be keys.
"""

from typing import Any


class HashTable:
    """A beginner-friendly key -> value table backed by a Python dict."""

    def __init__(self) -> None:
        """Create an empty table."""
        self._table: dict[Any, Any] = {}

    def insert(self, key: Any, value: Any) -> bool:
        """Store a key/value pair, replacing the value if the key exists.

        Returns True when a NEW key was added, False when an existing key's
        value was updated. Average time: O(1).
        """
        is_new_key = key not in self._table
        self._table[key] = value
        return is_new_key

    def get(self, key: Any) -> Any | None:
        """Return the value for key, or None if the key is missing.

        Average time: O(1).
        """
        return self._table.get(key)

    def delete(self, key: Any) -> bool:
        """Remove a key. Return True if removed, False if it was missing.

        Average time: O(1).
        """
        if key not in self._table:
            return False
        del self._table[key]
        return True

    def contains(self, key: Any) -> bool:
        """Return True if the key is present. Average time: O(1)."""
        return key in self._table

    def size(self) -> int:
        """Return the number of stored key/value pairs. Time: O(1)."""
        return len(self._table)

    def is_empty(self) -> bool:
        """Return True if the table has no entries."""
        return len(self._table) == 0

    def keys(self) -> list[Any]:
        """Return all keys in insertion order. Time: O(n)."""
        return list(self._table.keys())

    def clear(self) -> None:
        """Remove every entry. Time: O(n)."""
        self._table.clear()

    def display(self) -> list[str]:
        """Return one 'key -> value' text line per entry. Time: O(n)."""
        return [f"{key} -> {value}" for key, value in self._table.items()]

    def __str__(self) -> str:
        """Return a short readable summary of the table."""
        if self.is_empty():
            return "HashTable(empty)"
        return f"HashTable({self.size()} entries)"


def simple_bucket_index(key: str, bucket_count: int) -> int:
    """TOY hash function used only to illustrate collisions.

    Adds the character codes of the key and takes the remainder after
    dividing by the number of buckets. This is NOT how Python hashes keys
    (and Python's own string hashes change from run to run), but it is
    predictable, so a classroom can see two keys land in the same bucket.
    """
    if bucket_count <= 0:
        raise ValueError("bucket_count must be greater than zero.")
    return sum(ord(character) for character in key) % bucket_count
