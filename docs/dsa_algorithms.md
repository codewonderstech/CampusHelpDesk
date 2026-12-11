# Data Structures & Algorithms Guide (Days 11–19)

This guide accompanies the **Campus Service Request & Helpdesk Management System** and explains the core concepts implemented in `algorithms/` and `structures/`.

---

## 1. Fundamental Concepts (Day 11)

### What Is a Data Structure?
A **data structure** is an organized way of storing and arranging data in memory so it can be accessed and updated efficiently.  
In this project, service requests are stored in a Python `list` of `ServiceRequest` objects, while summary counts use a Python `dict`.

### What Is an Algorithm?
An **algorithm** is a finite, step-by-step set of unambiguous instructions that takes an input and produces a desired output.  
For example, counting how many requests have status `"Pending"` or finding `"REQ-0004"` inside a list are algorithms.

### Why Is Traversal Needed?
**Traversal** means visiting elements in a data structure systematically (usually one by one from index `0` to `n - 1`).  
Because a plain list does not automatically maintain counts by status or priority, we must traverse every item at least once to inspect each `ServiceRequest` and compute totals.

---

## 2. Introduction to Big-O Notation

**Big-O notation** describes how the number of operations (time) or extra memory (space) of an algorithm grows as the input size `n` increases. It focuses on growth rate rather than exact CPU clock time.

| Complexity | Name | Plain-English Meaning | Simple Helpdesk Example |
| :--- | :--- | :--- | :--- |
| **`O(1)`** | Constant Time | Takes the same number of steps regardless of `n`. | Reading `requests[0]` by list index or checking `len(requests)`. |
| **`O(log n)`** | Logarithmic Time | Cuts the remaining search space in half each step. | **Binary search** for `REQ-0008` in a list **already sorted** by `request_id`. |
| **`O(n)`** | Linear Time | Work grows directly in proportion to the number of items `n`. | **Linear traversal** to count requests by status, or **linear search** through an unsorted list. |
| **`O(n²)`** | Quadratic Time | Nested loops compare pairs of items; work grows with `n * n`. | **Bubble sort**, **Selection sort**, and **Insertion sort** (worst case). |

### Why Is List Traversal `O(n)`?
If there are `n` service requests in `requests`, a full traversal visits element `0`, element `1`, ..., element `n - 1`—performing `n` element inspections. Doubling `n` from `100` to `200` requests doubles the work from `100` to `200` inspections. Therefore, list traversal runs in **`O(n)`** time.

---

## 3. Searching Algorithms (Day 12) — `algorithms/searching.py`

### Linear Search — `linear_search(requests, target_id)`
- **How it works:** Starts at index `0` and compares `request.request_id` with `target_id` one element at a time until a match is found or the list ends.
- **Precondition:** None. Works on **unsorted** or sorted lists.
- **Duplicate ID behavior:** Returns the **first** matching request encountered from left to right.
- **Time Complexity:**
  - Best case: `O(1)` (first element matches)
  - Average / Worst case: `O(n)` (match near end or absent)
- **Space Complexity:** `O(1)`

### Binary Search — `binary_search(sorted_requests, target_id)`
- **How it works:** Maintains `low` and `high` bounds, inspects the middle index `mid = (low + high) // 2`, and discards half of the remaining list on every comparison.
- **Precondition (Strict):** The input list **must be sorted in ascending order by `request_id`**. Our implementation explicitly checks that adjacent items are sorted and raises a `ValueError` if given an unsorted list rather than silently returning wrong results.
- **Duplicate ID behavior:** If duplicate IDs exist in a sorted list, binary search continues checking the left half after finding a match so it deterministically returns the **first** matching occurrence.
- **Time Complexity:**
  - Best case: `O(1)` (middle element matches immediately)
  - Average / Worst case: `O(log n)`
  - *Note:* If the list is initially unsorted, sorting it first adds sorting cost (`O(n²)` with our educational sorts), so binary search pays off most when searching repeatedly on already-sorted data.
- **Space Complexity:** `O(1)`

---

## 4. Sorting Algorithms (Day 12) — `algorithms/sorting.py`

All three sorting functions return a **new sorted list copy** and never mutate the original `requests` collection.

### Supported Sort Keys
1. **Request ID (`"id"`):** Ascending lexicographical order (`REQ-0001`, `REQ-0002`, ...).
2. **Priority (`"priority"`):** Explicit urgency order: **`Critical` → `High` → `Medium` → `Low`**.

### Comparison of the Three Algorithms

| Algorithm | How It Works | Best Case | Average / Worst Case | Practical Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Bubble Sort** | Repeatedly compares adjacent pairs and swaps out-of-order neighbors; largest items "bubble" to the end. | `O(n)` *(with early-exit swap check)* | `O(n²)` | High number of swaps on unsorted data; slowest in practice among the three despite early exit on already-sorted input. |
| **Selection Sort** | Scans the unsorted suffix to find the minimum item and swaps it into the next sorted position once per pass. | `O(n²)` | `O(n²)` | Always performs `n(n - 1) / 2` comparisons even if already sorted, but makes at most `n - 1` swaps (useful when swaps are costly). |
| **Insertion Sort** | Takes each item and shifts larger elements in the already-sorted prefix one slot right to insert it in place. | `O(n)` | `O(n²)` | Adaptive and **fastest of the three in practice** on small or nearly-sorted lists; also preserves relative order of equal keys (stable). |

> **Key Takeaway:** Although Bubble, Selection, and Insertion Sort are all classified as `O(n²)` worst-case algorithms, they do **not** have identical practical performance—Insertion Sort minimizes unnecessary work on partially sorted inputs, Selection Sort minimizes swaps, and Bubble Sort incurs the most swaps on random inputs.

---

## 5. Stack (LIFO) (Day 13) — `structures/stack.py`

### What Is LIFO?
**LIFO (Last In, First Out)** means the **most recently added** element is the **first** element removed—like a stack of plates where you add to the top and take from the top.

### Operations & Time Complexity
Backed by a Python `list` where the end of the list (`-1`) is the top of the stack:

| Operation | Description | Time Complexity |
| :--- | :--- | :--- |
| `push(item)` | Append an item to the top of the stack. | `O(1)` amortized |
| `pop()` | Remove and return the top item (or `None` if empty). | `O(1)` |
| `peek()` | Return the top item without removing it (or `None` if empty). | `O(1)` |
| `is_empty()` | Check whether the stack has zero items. | `O(1)` |
| `size()` | Return the count of stored items. | `O(1)` |
| `display()` | Return items in LIFO order (top to bottom). | `O(n)` |

### Application Use Case: Recently Viewed Requests
- Every valid lookup in **View request by ID (Option 3)** pushes that request ID onto the in-memory `Stack`.
- Nonexistent IDs are not pushed; repeated views are recorded in viewing order.
- The workflow keeps up to **10** most recent entries using stack operations.
- **Option 14** demonstrates `peek()` and `display()` in LIFO order; **Option 15** demonstrates `pop()` to remove the most recently viewed entry safely.

---

## 6. FIFO Queue (Day 14) — `structures/queue.py`

### What Is FIFO?
**FIFO (First In, First Out)** means the **oldest** element added to the collection is the **first** element removed—like students waiting in line at a campus helpdesk counter.

### Operations & Time Complexity (Plain Python List)
Implemented manually using a Python `list` (`index 0` = front, `index -1` = rear) without `collections.deque` or `queue.Queue`:

| Operation | Description | Time Complexity |
| :--- | :--- | :--- |
| `enqueue(item)` | Append an item to the rear of the queue. | `O(1)` amortized |
| `dequeue()` | Remove and return the front item at index `0` (or `None` if empty). | **`O(n)`** |
| `front()` | Return the front item without removing it (or `None` if empty). | `O(1)` |
| `is_empty()` | Check whether the queue has zero items. | `O(1)` |
| `size()` | Return the count of queued items. | `O(1)` |
| `display()` | Return items in FIFO order (front to rear). | `O(n)` |

> **Why Is `dequeue()` `O(n)` on a Python List?**  
> Because a Python `list` is stored as a contiguous dynamic array in memory, removing element `0` via `pop(0)` leaves a gap at the front. Python must shift all remaining `n - 1` elements one slot to the left, which takes `O(n)` time.

### Application Use Case: Pending-Request Processing
- On startup, **Pending** requests from `data/requests.json` are enqueued in original creation order.
- New requests created via **Option 1** are enqueued automatically.
- **Option 16** synchronizes and displays the FIFO queue (`front()` and `display()`).
- **Option 17** dequeues the oldest valid `Pending` request, updates its status to `In Progress`, and persists the change to JSON. Stale or already-updated entries are skipped safely so no request is processed twice.

---

## 7. Stack vs. Queue Comparison

| Feature | Stack (`structures/stack.py`) | Queue (`structures/queue.py`) |
| :--- | :--- | :--- |
| **Ordering Rule** | **LIFO** (Last In, First Out) | **FIFO** (First In, First Out) |
| **Insert Operation** | `push()` at the top (`O(1)` amortized) | `enqueue()` at the rear (`O(1)` amortized) |
| **Remove Operation** | `pop()` from the top (`O(1)`) | `dequeue()` from the front (`O(n)` on list) |
| **Inspect Next Item** | `peek()` views the top (`O(1)`) | `front()` views the front (`O(1)`) |
| **Helpdesk Role** | Recently Viewed Requests history | Pending Requests intake & processing |

---

## 8. Singly Linked List (Day 15) — `structures/linked_list.py`

### Node, `head`, and `next`
- A **`Node`** stores two fields: `data` (the stored value) and `next` (a reference to the next `Node` in the chain, or `None` at the end).
- **`head`** is the linked list's entry reference pointing to the very first `Node` (`None` when the list is empty).
- Unlike a Python `list`, nodes do not sit next to each other in a single contiguous array—each node simply points to the next node via `next`.

```text
head -> [ "REQ-0001" | next ] -> [ "REQ-0002" | next ] -> [ "REQ-0003" | None ]
```

### Core Operations & Manual Trace
1. **Insert at Beginning (`insert_at_beginning`):** Create `new_node`, point `new_node.next = head`, then update `head = new_node` (`O(1)`).
2. **Insert at End (`insert_at_end`):** Walk from `head` until `current.next is None`, then set `current.next = new_node` (`O(n)` without a tail pointer).
3. **Delete by Value (`delete_by_value`):**
   - If `head.data == value`, move `head = head.next` (`O(1)`).
   - Otherwise track `previous` and `current`; when `current.data == value`, set `previous.next = current.next` to bypass the removed node (`O(n)`).
4. **Search & Traverse (`search`, `traverse`):** Walk `current = head` to `current = current.next` until `current is None` (`O(n)`).

### Linked List vs. Python List

| Aspect | Python `list` (Dynamic Array) | `SinglyLinkedList` |
| :--- | :--- | :--- |
| **Memory Layout** | Contiguous elements in memory | Scattered `Node` objects linked via `next` |
| **Index Access `items[i]`** | `O(1)` direct offset | `O(n)` sequential walk from `head` |
| **Insert / Delete at Front** | `O(n)` (elements must shift) | `O(1)` (`head` re-linked directly) |
| **Insert at End** | `O(1)` amortized | `O(n)` without tail pointer (`O(1)` with tail) |
| **Extra Memory** | Compact elements | Extra `next` reference per node |

### Application Use Case: Session-Scoped Status Audit Trail
- Both **manual status updates (Option 8)** and **FIFO queue processing (Option 17)** call `apply_status_change()` in `services/audit_service.py`.
- Only actual status changes append an audit entry (`request_id`, `previous_status`, `new_status`, `timestamp`, `description`) to `SinglyLinkedList`.
- **Session-Scoped Limitation:** The audit trail lives only in memory during the running session and **resets when the application restarts** (`data/requests.json` schema stays unchanged).

---

## 9. Recursion (Day 16) — `algorithms/recursion.py`

### What Are Recursion and Base Cases?
**Recursion** is a technique where a function solves a problem by calling itself on a smaller subproblem until reaching a **base case**—the stopping condition that returns directly without making another recursive call.

### How the Call Stack Works (Manual Trace)
Trace `recursive_count(["A", "B"], index=0)`:
1. `recursive_count(["A", "B"], 0)` pauses at `1 + recursive_count(["A", "B"], 1)` (pushed onto call stack).
2. `recursive_count(["A", "B"], 1)` pauses at `1 + recursive_count(["A", "B"], 2)` (pushed onto call stack).
3. `recursive_count(["A", "B"], 2)` hits base case `index >= len(items)` and returns `0`.
4. Call stack unwinds: `1 + 0 = 1`, then `1 + 1 = 2`.

Trace `recursive_linked_list_count(head)` on `A -> B -> None`:
1. `node = A` -> `1 + recursive_linked_list_count(B)`
2. `node = B` -> `1 + recursive_linked_list_count(None)`
3. `node = None` -> base case returns `0` -> unwinds to `1 + 1 = 2`.

### Recursive vs. Iterative Approaches

| Aspect | Recursive Approach | Iterative Loop Approach |
| :--- | :--- | :--- |
| **Control Mechanism** | Self-calls moving toward base case | `for` or `while` loop |
| **Time Complexity** | `O(n)` for linear sequence/node walk | `O(n)` |
| **Extra Space Complexity** | **`O(n)`** (one stack frame per active call) | **`O(1)`** (fixed loop variables) |
| **Large Dataset Risk** | Can hit Python's recursion limit (`RecursionError`) | Safe for arbitrarily large `n` |

> **Practical Rule:** Use recursion when it clarifies naturally recursive structures on bounded sizes, and prefer iterative loops for very large lists or production batch loops.

---

## 10. Binary Tree (Day 17) — `structures/binary_tree.py`

### What Is a Binary Tree?
A **tree** is a hierarchy of nodes. A **binary tree** is a tree in which every node has **at most two children**, called the **left child** and the **right child**.

```text
                  Campus Support              <- root
                 /               \
        Technical Services     Facility Services     <- internal nodes
           /        \            /           \
     IT Support   Library   Maintenance     Hostel   <- leaves
```

| Term | Meaning (in the diagram) |
| :--- | :--- |
| **Root** | Top node with no parent (`Campus Support`). |
| **Parent / Child** | `Technical Services` is the parent of `IT Support` and `Library`; they are its **left** and **right** children. |
| **Leaf** | A node with no children (`IT Support`, `Library`, `Maintenance`, `Hostel`). |
| **Depth** | Edges from the root to a node (`Campus Support` = 0, `Library` = 2). |
| **Height** | Edges on the longest root-to-leaf path (this tree: 2). |

> **Why only four categories?** A binary node can have at most two children. The five real categories (IT Support, Maintenance, Hostel, Library, Administration) would be five children of one parent, which is a *general tree*, not a binary tree. `Technical Services` and `Facility Services` are grouping labels invented for this demo, and `Administration` is not shown.

### The Three Traversals
Each is **recursive**: handle the empty subtree as the base case (`None` returns `[]`), then combine the pieces.

| Traversal | Order | Result for the diagram above |
| :--- | :--- | :--- |
| **Preorder** | Node, Left, Right | Campus Support, Technical Services, IT Support, Library, Facility Services, Maintenance, Hostel |
| **Inorder** | Left, Node, Right | IT Support, Technical Services, Library, Campus Support, Maintenance, Facility Services, Hostel |
| **Postorder** | Left, Right, Node | IT Support, Library, Technical Services, Maintenance, Hostel, Facility Services, Campus Support |

**Inorder is specific to binary trees.** It visits a node *between* its left and right sides, which only makes sense when there are exactly two sides. Preorder and postorder also work on trees with any number of children.

### Construction
`insert_level_order(values)` fills the tree row by row, left to right, so `[A, B, C, D, E, F, G]` produces a full 3-row tree. It can be called repeatedly; later values continue into the next free slot.

### Complexity
| Operation | Time | Extra space |
| :--- | :--- | :--- |
| `preorder`, `inorder`, `postorder` | `O(n)` | `O(h)` call stack (`h` = height) |
| `size`, `height`, `leaves`, `describe_structure` | `O(n)` | `O(h)` |
| `insert_level_order` (n values) | `O(n²)` | `O(n)` for one scan |

### Application in the Project
**Menu Option 22** builds the fixed 7-node hierarchy, prints each node's role, depth, parent, left and right child, then the three traversals, and also shows the empty-tree and single-node cases.

---

## 11. Hashing & the Request Index (Day 18) — `structures/hash_table.py`, `services/request_index.py`

### Keys, Values, and Hashing
A **hash table** stores **key → value** pairs. A **hash function** converts a key (such as `"REQ-0003"`) into a number that tells the table roughly where to look, so it does not scan every item.

Python's built-in **dictionary** (`dict`) is implemented with a hash table. `HashTable` in this project is a thin teaching wrapper around a `dict`; it does **not** recreate Python's internal hashing.

### Collisions (Conceptual)
A **collision** happens when two different keys map to the same position. Real hash tables resolve collisions internally, which is why lookups stay correct. The Option 23 demo uses a deliberately simple *toy* function (sum of character codes, remainder after dividing by 3) so collisions are visible:

```text
Bucket 0: REQ-0002, REQ-0005   <- collision
Bucket 1: REQ-0003
Bucket 2: REQ-0001, REQ-0004   <- collision
```
This toy function is **not** how Python hashes keys (Python's own string hashes even change from run to run).

### Operations & Complexity (Introductory Level)
| Operation | Average case | Worst case | Notes |
| :--- | :--- | :--- | :--- |
| `insert(key, value)` | `O(1)` | `O(n)` | Returns `True` for a new key, `False` when updating. |
| `get(key)` | `O(1)` | `O(n)` | Returns `None` when missing. |
| `delete(key)` | `O(1)` | `O(n)` | Returns `False` when missing. |
| `contains(key)` | `O(1)` | `O(n)` | |
| `size()` | `O(1)` | `O(1)` | |
| `display()` | `O(n)` | `O(n)` | One `key -> value` line per entry. |

The worst case `O(n)` happens only if almost every key collides; this is rare with Python's hashing. Keys must be *hashable* (strings, numbers, tuples). A list cannot be a key.

### The Request Index
```text
requests (list)  = canonical data store (authoritative)
request_index    = derived lookup structure
                   key   -> "REQ-0003"
                   value -> the SAME ServiceRequest object in the list
```

| Situation | What the application does |
| :--- | :--- |
| Application starts | Builds the index from the loaded list (`O(n)`). |
| New request is created | Adds one entry to the index (`O(1)` average). |
| Status is updated | **Nothing.** The index points to the same object, so it already shows the new status. |
| Index looks out of date (checked in Option 23) | Rebuilt from the list (`O(n)`). |

The index is never written to `data/requests.json`; it is rebuilt every time the application starts.

### Linear Search vs. Dictionary Lookup
| Lookup | Time | Comparisons for the target |
| :--- | :--- | :--- |
| Linear search (`algorithms/searching.py`) | `O(n)` | Up to `n` |
| Dictionary index | `O(1)` average | One hash lookup |
| Binary search | `O(log n)` | Needs sorted data (sorting/validation costs extra) |

With a handful of requests the difference is tiny. It becomes important as `n` grows. Trade-off: the index uses extra memory (`O(n)` references) and must be kept in sync when requests are added or removed.

---

## 12. Graphs, BFS and DFS (Day 19) — `structures/graph.py`

### Vertices, Edges, and Types of Graphs
A **graph** is a set of **vertices** (nodes) connected by **edges**. In an **undirected** graph an edge works in both directions; in a **directed** graph an edge works one way only. `Graph(directed=True)` supports directed graphs; the campus demo is undirected.

### Adjacency List
An **adjacency list** stores, for each vertex, the list of its neighbours, here in a Python dictionary:

```text
Main Building  -> Library, Computer Lab, Administration
Library        -> Main Building, Computer Lab
Computer Lab   -> Main Building, Library, Workshop
Administration -> Main Building, Hostel
Hostel         -> Administration, Workshop
Workshop       -> Computer Lab, Hostel
```

```text
Main Building --- Library
     |      \          |
     |       +---- Computer Lab --- Workshop
Administration                         |
     +------------ Hostel -------------+
```

`add_edge` rules: both vertices must already exist, self-loops are rejected, and duplicates are prevented (in an undirected graph, `A-B` and `B-A` are the same edge). Each method returns `False` instead of crashing when it rejects the request.

### Breadth-First Search (BFS)
BFS visits the start vertex, then all its neighbours, then *their* neighbours, level by level. It uses a **queue**. This project uses a Python list plus an **index pointer** (`position`) instead of `list.pop(0)`, so nothing is shifted when moving to the next item. A `visited` set makes sure no vertex is processed twice, even though the graph has cycles.

### Depth-First Search (DFS)
DFS follows one path as deep as it can, then backs up and tries the next neighbour. This project uses **recursion** (Day 16), so the call stack acts as the stack. Very deep graphs would be safer with an explicit stack because of Python's recursion limit.

### Traversal From "Main Building"
| Step | BFS (queue) | DFS (recursion) |
| :--- | :--- | :--- |
| Result | Main Building → Library → Computer Lab → Administration → Workshop → Hostel | Main Building → Library → Computer Lab → Workshop → Hostel → Administration |
| Pattern | All neighbours first, then outward | Dive along one path, then back up |
| Good for | Fewest-steps ideas (nearest places first) | Exploring everything reachable along a path |

### Complexity (V = vertices, E = edges)
| Operation | Time | Extra space |
| :--- | :--- | :--- |
| `add_vertex` | `O(1)` average | `O(1)` |
| `add_edge` | `O(degree)` (duplicate check) | `O(1)` |
| `display` / `edges` | `O(V + E)` (`edges` has a small duplicate check) | `O(V + E)` |
| `bfs` | `O(V + E)` | `O(V)` visited set and queue |
| `dfs` | `O(V + E)` | `O(V)` visited set and recursion depth |

An invalid starting vertex returns an empty list. Only vertices reachable from the start are visited, so disconnected vertices are not reported. Shortest-path and other advanced graph algorithms are intentionally out of scope.

### Application in the Project
**Menu Option 24** prints the vertices, edges, adjacency list, BFS and DFS orders from the Main Building, the BFS-vs-DFS comparison, and an unknown-start safety check.
