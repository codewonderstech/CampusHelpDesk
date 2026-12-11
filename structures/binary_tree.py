"""Manual Binary Tree data structure implementation (Day 17).

A binary tree is a hierarchy in which every node has AT MOST TWO children,
called the left child and the right child.

Terminology (using the campus demo tree):

                  Campus Support              <- root (no parent)
                 /               \\
        Technical Services     Facility Services   <- internal nodes
           /        \\            /          \\
     IT Support   Library   Maintenance    Hostel  <- leaves (no children)

- root     : the top node. It has no parent.
- parent   : the node directly above another node.
- child    : a node directly below another node (left or right).
- leaf     : a node with no children.
- depth    : number of edges from the root down to a node (root = 0).
- height   : number of edges on the longest root-to-leaf path.

Important: a binary tree allows only two children per node. A hierarchy in
which a node may have three or more children (for example, all five campus
categories under one parent) is a general tree, not a binary tree.
"""

from typing import Any


class Node:
    """A single binary tree node holding data and two child references."""

    def __init__(self, data: Any) -> None:
        """Create a leaf node with no children yet."""
        self.data = data
        self.left: "Node | None" = None
        self.right: "Node | None" = None


class BinaryTree:
    """A simple binary tree with recursive depth-first traversals."""

    def __init__(self) -> None:
        """Create an empty tree (root is None)."""
        self.root: Node | None = None

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    def insert_level_order(self, values: list[Any]) -> None:
        """Insert values level by level, filling each row left to right.

        Each value is placed in the first free child slot found by scanning
        the tree from the top (root) downward, left before right. For the
        values [A, B, C, D, E, F, G] this produces:

                 A
               /   \\
              B     C
             / \\   / \\
            D   E F   G

        This can be called more than once; later values continue filling the
        next free slot. Time complexity: O(n^2) for n values, because each
        insertion scans from the root (fine for small educational trees).
        """
        for value in values:
            self._insert_one_level_order(value)

    def _insert_one_level_order(self, value: Any) -> None:
        """Place one value in the first free slot, scanning level by level."""
        new_node = Node(value)
        if self.root is None:
            self.root = new_node
            return

        # List-based queue with an index pointer (no front removal needed).
        to_visit: list[Node] = [self.root]
        position = 0
        while position < len(to_visit):
            current = to_visit[position]
            position += 1
            if current.left is None:
                current.left = new_node
                return
            if current.right is None:
                current.right = new_node
                return
            to_visit.append(current.left)
            to_visit.append(current.right)

    # ------------------------------------------------------------------
    # Traversals (depth-first, recursive). Each returns a list of values.
    # Time complexity: O(n). Extra space: O(h) call stack, h = height.
    # ------------------------------------------------------------------
    def preorder(self, node: Node | None) -> list[Any]:
        """Visit node, then left subtree, then right subtree (N-L-R)."""
        if node is None:  # Base case: empty subtree.
            return []
        return (
            [node.data]
            + self.preorder(node.left)
            + self.preorder(node.right)
        )

    def inorder(self, node: Node | None) -> list[Any]:
        """Visit left subtree, then node, then right subtree (L-N-R).

        "In order" means the node is visited BETWEEN its two children. That
        only makes sense when a node has exactly a left and a right side, so
        inorder traversal is specific to binary trees.
        """
        if node is None:
            return []
        return (
            self.inorder(node.left)
            + [node.data]
            + self.inorder(node.right)
        )

    def postorder(self, node: Node | None) -> list[Any]:
        """Visit left subtree, then right subtree, then node (L-R-N)."""
        if node is None:
            return []
        return (
            self.postorder(node.left)
            + self.postorder(node.right)
            + [node.data]
        )

    def display_traversals(self) -> str:
        """Return a readable text block showing all three traversals."""
        if self.root is None:
            return "Empty tree: all traversals are []."
        lines = [
            f"Preorder  (Node, Left, Right) : {self.preorder(self.root)}",
            f"Inorder   (Left, Node, Right) : {self.inorder(self.root)}",
            f"Postorder (Left, Right, Node) : {self.postorder(self.root)}",
        ]
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Terminology helpers
    # ------------------------------------------------------------------
    def is_empty(self) -> bool:
        """Return True if the tree has no nodes."""
        return self.root is None

    def size(self) -> int:
        """Return the number of nodes. Time O(n)."""
        return self._count(self.root)

    def _count(self, node: Node | None) -> int:
        if node is None:
            return 0
        return 1 + self._count(node.left) + self._count(node.right)

    def height(self) -> int:
        """Return the height in edges (-1 for empty, 0 for a single node)."""
        return self._height(self.root)

    def _height(self, node: Node | None) -> int:
        if node is None:
            return -1
        return 1 + max(self._height(node.left), self._height(node.right))

    def leaves(self) -> list[Any]:
        """Return leaf values (nodes with no children), left to right."""
        return self._collect_leaves(self.root)

    def _collect_leaves(self, node: Node | None) -> list[Any]:
        if node is None:
            return []
        if node.left is None and node.right is None:
            return [node.data]
        return self._collect_leaves(node.left) + self._collect_leaves(
            node.right
        )

    def describe_structure(self) -> list[str]:
        """Return one line per node (preorder) describing its relationships.

        Each line shows the node's role (root / internal / leaf), depth,
        parent, and left and right children. Time O(n).
        """
        lines: list[str] = []
        self._describe(self.root, None, 0, lines)
        return lines

    def _describe(
        self,
        node: Node | None,
        parent: Node | None,
        depth: int,
        lines: list[str],
    ) -> None:
        if node is None:
            return
        if parent is None:
            role = "root"
        elif node.left is None and node.right is None:
            role = "leaf"
        else:
            role = "internal"
        parent_text = "none" if parent is None else str(parent.data)
        left_text = "none" if node.left is None else str(node.left.data)
        right_text = "none" if node.right is None else str(node.right.data)
        lines.append(
            f"{node.data} | role={role} | depth={depth} | "
            f"parent={parent_text} | left={left_text} | right={right_text}"
        )
        self._describe(node.left, node, depth + 1, lines)
        self._describe(node.right, node, depth + 1, lines)
