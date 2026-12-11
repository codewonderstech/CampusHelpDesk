"""Manual Graph data structure using an adjacency list (Day 19).

Vocabulary
----------
- vertex (node): one item in the graph, e.g. "Library".
- edge: a connection between two vertices.
- undirected graph: an edge works both ways (A-B means A->B and B->A).
- directed graph: an edge works one way only (A->B does not mean B->A).
- adjacency list: a dictionary mapping each vertex to the list of its
  neighbours. Example for an undirected graph with edges A-B and A-C:

      {"A": ["B", "C"], "B": ["A"], "C": ["A"]}

Traversals (V = number of vertices, E = number of edges)
--------------------------------------------------------
- BFS (breadth-first search) explores level by level: all neighbours of the
  start first, then their neighbours, and so on. It uses a QUEUE (a list
  plus an index pointer, so we never remove from the front of the list).
- DFS (depth-first search) goes as deep as possible along one path before
  backing up. This version uses RECURSION, so the call stack plays the role
  of the stack (for very deep graphs an explicit stack would be safer).
- Both take O(V + E) time and O(V) extra space for the visited set.
- A visited set stops the search from looping forever on cycles.
"""

from typing import Any


class Graph:
    """A simple graph stored as an adjacency list (dictionary of lists)."""

    def __init__(self, directed: bool = False) -> None:
        """Create an empty graph (undirected unless directed=True)."""
        self.directed = directed
        self._adjacency: dict[Any, list[Any]] = {}

    def add_vertex(self, vertex: Any) -> bool:
        """Add a vertex. Return True if added, False if it already exists.

        Time complexity: O(1) average.
        """
        if vertex in self._adjacency:
            return False
        self._adjacency[vertex] = []
        return True

    def add_edge(self, source: Any, destination: Any) -> bool:
        """Connect two EXISTING vertices.

        Returns True if a new edge was added. Returns False (and changes
        nothing) when either vertex is missing, when source equals
        destination (self-loops are not used here), or when the edge already
        exists. For an undirected graph, A-B and B-A are the same edge.

        Time complexity: O(degree) for the duplicate check.
        """
        if source not in self._adjacency or destination not in self._adjacency:
            return False
        if source == destination:
            return False
        if destination in self._adjacency[source]:
            return False

        self._adjacency[source].append(destination)
        if not self.directed:
            self._adjacency[destination].append(source)
        return True

    def has_vertex(self, vertex: Any) -> bool:
        """Return True if the vertex exists."""
        return vertex in self._adjacency

    def has_edge(self, source: Any, destination: Any) -> bool:
        """Return True if an edge from source to destination exists."""
        return (
            source in self._adjacency
            and destination in self._adjacency[source]
        )

    def vertices(self) -> list[Any]:
        """Return all vertices in the order they were added."""
        return list(self._adjacency.keys())

    def neighbors(self, vertex: Any) -> list[Any]:
        """Return a copy of a vertex's neighbours ([] if it does not exist)."""
        return list(self._adjacency.get(vertex, []))

    def edges(self) -> list[tuple[Any, Any]]:
        """Return each edge once as (source, destination).

        For undirected graphs the pair (A, B) is listed once, not also as
        (B, A). Time complexity: O(V + E) (with a small duplicate check).
        """
        edge_list: list[tuple[Any, Any]] = []
        for source in self._adjacency:
            for destination in self._adjacency[source]:
                if not self.directed and (destination, source) in edge_list:
                    continue
                edge_list.append((source, destination))
        return edge_list

    def vertex_count(self) -> int:
        """Return the number of vertices."""
        return len(self._adjacency)

    def edge_count(self) -> int:
        """Return the number of edges (each undirected edge counted once)."""
        return len(self.edges())

    def display(self) -> list[str]:
        """Return one adjacency-list line per vertex."""
        lines: list[str] = []
        for vertex, neighbours in self._adjacency.items():
            if neighbours:
                lines.append(f"{vertex} -> {', '.join(map(str, neighbours))}")
            else:
                lines.append(f"{vertex} -> (no connections)")
        return lines

    def bfs(self, start_vertex: Any) -> list[Any]:
        """Breadth-first traversal from start_vertex.

        Returns the vertices in visiting order, or [] if the start vertex
        does not exist. Only vertices reachable from the start are returned.

        The queue is a Python list with a ``position`` index pointer. Moving
        the pointer forward replaces ``list.pop(0)``, which would shift every
        remaining item. Time O(V + E), space O(V).
        """
        if start_vertex not in self._adjacency:
            return []

        visited: set[Any] = {start_vertex}
        queue: list[Any] = [start_vertex]
        position = 0  # Index of the "front" of the queue.
        order: list[Any] = []

        while position < len(queue):
            current = queue[position]
            position += 1
            order.append(current)
            for neighbour in self._adjacency[current]:
                if neighbour not in visited:
                    visited.add(neighbour)  # Mark when queued, not later.
                    queue.append(neighbour)
        return order

    def dfs(self, start_vertex: Any) -> list[Any]:
        """Depth-first traversal from start_vertex (recursive).

        Returns the vertices in visiting order, or [] if the start vertex
        does not exist. Neighbours are explored in the order they were added.
        Time O(V + E), space O(V) (visited set plus recursion depth).
        """
        if start_vertex not in self._adjacency:
            return []
        visited: set[Any] = set()
        order: list[Any] = []
        self._dfs_visit(start_vertex, visited, order)
        return order

    def _dfs_visit(
        self, vertex: Any, visited: set[Any], order: list[Any]
    ) -> None:
        """Visit a vertex, then recursively visit its unvisited neighbours."""
        visited.add(vertex)
        order.append(vertex)
        for neighbour in self._adjacency[vertex]:
            if neighbour not in visited:
                self._dfs_visit(neighbour, visited, order)


def build_campus_graph() -> Graph:
    """Build the fixed educational campus location graph (undirected).

        Main Building --- Library
            |   \\            |
            |    +--- Computer Lab --- Workshop
        Administration                    |
            +------------ Hostel ---------+
    """
    graph = Graph()
    for place in (
        "Main Building",
        "Library",
        "Computer Lab",
        "Administration",
        "Hostel",
        "Workshop",
    ):
        graph.add_vertex(place)

    graph.add_edge("Main Building", "Library")
    graph.add_edge("Main Building", "Computer Lab")
    graph.add_edge("Main Building", "Administration")
    graph.add_edge("Library", "Computer Lab")
    graph.add_edge("Computer Lab", "Workshop")
    graph.add_edge("Administration", "Hostel")
    graph.add_edge("Hostel", "Workshop")
    return graph
