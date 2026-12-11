"""Unit tests for Day 19 Graph, BFS and DFS (structures/graph.py)."""

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import main
from structures.graph import Graph, build_campus_graph


class TestGraph(unittest.TestCase):
    """Tests for adjacency-list graph construction and traversal."""

    def test_empty_graph(self) -> None:
        graph = Graph()
        self.assertEqual(graph.vertex_count(), 0)
        self.assertEqual(graph.edge_count(), 0)
        self.assertEqual(graph.vertices(), [])
        self.assertEqual(graph.edges(), [])
        self.assertEqual(graph.display(), [])
        self.assertEqual(graph.bfs("A"), [])
        self.assertEqual(graph.dfs("A"), [])

    def test_add_vertices_and_duplicate_vertex(self) -> None:
        graph = Graph()
        self.assertTrue(graph.add_vertex("A"))
        self.assertTrue(graph.add_vertex("B"))
        self.assertFalse(graph.add_vertex("A"))
        self.assertEqual(graph.vertices(), ["A", "B"])
        self.assertTrue(graph.has_vertex("A"))
        self.assertFalse(graph.has_vertex("Z"))

    def test_add_edges_and_undirected_behavior(self) -> None:
        graph = Graph()
        graph.add_vertex("A")
        graph.add_vertex("B")
        self.assertTrue(graph.add_edge("A", "B"))
        self.assertTrue(graph.has_edge("A", "B"))
        self.assertTrue(graph.has_edge("B", "A"))
        self.assertEqual(graph.neighbors("A"), ["B"])
        self.assertEqual(graph.neighbors("B"), ["A"])
        self.assertEqual(graph.edges(), [("A", "B")])
        self.assertEqual(graph.edge_count(), 1)

    def test_duplicate_edge_prevention_both_directions(self) -> None:
        graph = Graph()
        graph.add_vertex("A")
        graph.add_vertex("B")
        self.assertTrue(graph.add_edge("A", "B"))
        self.assertFalse(graph.add_edge("A", "B"))
        self.assertFalse(graph.add_edge("B", "A"))
        self.assertEqual(graph.neighbors("A"), ["B"])
        self.assertEqual(graph.neighbors("B"), ["A"])
        self.assertEqual(graph.edge_count(), 1)

    def test_invalid_edges_are_rejected(self) -> None:
        graph = Graph()
        graph.add_vertex("A")
        self.assertFalse(graph.add_edge("A", "Missing"))
        self.assertFalse(graph.add_edge("Missing", "A"))
        self.assertFalse(graph.add_edge("A", "A"))  # self-loop
        self.assertEqual(graph.vertices(), ["A"])  # no vertices auto-created
        self.assertEqual(graph.edge_count(), 0)

    def test_directed_graph_edge_is_one_way(self) -> None:
        graph = Graph(directed=True)
        graph.add_vertex("A")
        graph.add_vertex("B")
        self.assertTrue(graph.add_edge("A", "B"))
        self.assertTrue(graph.has_edge("A", "B"))
        self.assertFalse(graph.has_edge("B", "A"))
        self.assertTrue(graph.add_edge("B", "A"))  # separate edge
        self.assertEqual(graph.edge_count(), 2)
        self.assertEqual(graph.bfs("A"), ["A", "B"])

    def test_display_lines(self) -> None:
        graph = Graph()
        for vertex in ("A", "B", "C"):
            graph.add_vertex(vertex)
        graph.add_edge("A", "B")
        self.assertEqual(
            graph.display(),
            ["A -> B", "B -> A", "C -> (no connections)"],
        )

    def test_bfs_small_graph(self) -> None:
        graph = Graph()
        for vertex in "ABCDE":
            graph.add_vertex(vertex)
        for source, destination in (
            ("A", "B"), ("A", "C"), ("B", "D"), ("C", "E")
        ):
            graph.add_edge(source, destination)
        self.assertEqual(graph.bfs("A"), ["A", "B", "C", "D", "E"])

    def test_dfs_small_graph(self) -> None:
        graph = Graph()
        for vertex in "ABCDE":
            graph.add_vertex(vertex)
        for source, destination in (
            ("A", "B"), ("A", "C"), ("B", "D"), ("C", "E")
        ):
            graph.add_edge(source, destination)
        self.assertEqual(graph.dfs("A"), ["A", "B", "D", "C", "E"])

    def test_bfs_and_dfs_differ_on_campus_graph(self) -> None:
        graph = build_campus_graph()
        self.assertEqual(
            graph.bfs("Main Building"),
            [
                "Main Building", "Library", "Computer Lab",
                "Administration", "Workshop", "Hostel",
            ],
        )
        self.assertEqual(
            graph.dfs("Main Building"),
            [
                "Main Building", "Library", "Computer Lab", "Workshop",
                "Hostel", "Administration",
            ],
        )

    def test_disconnected_vertices_not_reached(self) -> None:
        graph = Graph()
        for vertex in ("A", "B", "C", "D"):
            graph.add_vertex(vertex)
        graph.add_edge("A", "B")
        graph.add_edge("C", "D")
        self.assertEqual(graph.bfs("A"), ["A", "B"])
        self.assertEqual(graph.dfs("A"), ["A", "B"])
        self.assertEqual(graph.bfs("C"), ["C", "D"])

    def test_isolated_vertex_start(self) -> None:
        graph = Graph()
        graph.add_vertex("Solo")
        self.assertEqual(graph.bfs("Solo"), ["Solo"])
        self.assertEqual(graph.dfs("Solo"), ["Solo"])

    def test_invalid_start_vertex_returns_empty_list(self) -> None:
        graph = build_campus_graph()
        self.assertEqual(graph.bfs("Cafeteria"), [])
        self.assertEqual(graph.dfs("Cafeteria"), [])
        self.assertEqual(graph.bfs(None), [])
        self.assertEqual(graph.neighbors("Cafeteria"), [])

    def test_cyclic_graph_no_repeated_visits(self) -> None:
        graph = Graph()
        for vertex in ("A", "B", "C"):
            graph.add_vertex(vertex)
        graph.add_edge("A", "B")
        graph.add_edge("B", "C")
        graph.add_edge("C", "A")  # triangle cycle
        for order in (graph.bfs("A"), graph.dfs("A")):
            self.assertEqual(len(order), 3)
            self.assertEqual(len(set(order)), 3)
        self.assertEqual(graph.bfs("A"), ["A", "B", "C"])
        self.assertEqual(graph.dfs("A"), ["A", "B", "C"])

    def test_campus_graph_structure(self) -> None:
        graph = build_campus_graph()
        self.assertEqual(
            sorted(graph.vertices()),
            sorted([
                "Main Building", "Library", "Computer Lab",
                "Administration", "Hostel", "Workshop",
            ]),
        )
        self.assertEqual(graph.edge_count(), 7)
        self.assertTrue(graph.has_edge("Hostel", "Administration"))
        self.assertEqual(len(graph.bfs("Hostel")), 6)  # connected graph
        # Every undirected edge is symmetric.
        for source, destination in graph.edges():
            self.assertTrue(graph.has_edge(destination, source))

    def test_traversal_does_not_modify_graph(self) -> None:
        graph = build_campus_graph()
        before = graph.display()
        graph.bfs("Main Building")
        graph.dfs("Main Building")
        self.assertEqual(graph.display(), before)

    def test_neighbors_returns_copy(self) -> None:
        graph = build_campus_graph()
        graph.neighbors("Library").append("Hacked")
        self.assertNotIn("Hacked", graph.neighbors("Library"))

    def test_menu_option_24_graph_demo(self) -> None:
        output = io.StringIO()
        with patch("builtins.input", side_effect=["24", "0"]):
            with redirect_stdout(output):
                main.run_menu_loop([])
        text = output.getvalue()
        self.assertIn("24. Campus graph demo (BFS / DFS)", text)
        self.assertIn("Day 19: Campus Graph Demo", text)
        self.assertIn("Vertices (6)", text)
        self.assertIn("Edges (7)", text)
        self.assertIn(
            "BFS : Main Building -> Library -> Computer Lab -> "
            "Administration -> Workshop -> Hostel",
            text,
        )
        self.assertIn(
            "DFS : Main Building -> Library -> Computer Lab -> "
            "Workshop -> Hostel -> Administration",
            text,
        )
        self.assertIn("BFS vs DFS", text)
        self.assertIn("unknown place -> []", text)


if __name__ == "__main__":
    unittest.main()
