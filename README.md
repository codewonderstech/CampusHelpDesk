# Campus Service Request & Helpdesk Management System

A beginner-friendly, console-based helpdesk management application developed for **CODEWONDERS TECH LLP** as part of the **120-Hour Python + Data Structures & Algorithms (DSA) Training Program**.

---

## Project Introduction

The **Campus Service Request & Helpdesk Management System** simulates a campus support portal where students, faculty, and staff can log, view, search, filter, update, summarize, and run DSA workflows on campus service requests using clean modular Python code, OOP models, manual data structures, recursion, and local JSON persistence.

---

## Current Features (Days 1–19 Completed)

- **Core Helpdesk Operations & Persistence (Days 1–10):**
  1. Raise a service request (`Pending` initial status, sequential `REQ-XXXX` IDs, auto-enqueued)
  2. Display all requests in a formatted console table
  3. View full details of a request by ID (pushes valid ID onto Recently Viewed Stack)
  4. Search requests by ID or requester name
  5. Filter requests by category
  6. Filter requests by priority
  7. Filter requests by status
  8. Update request status (`Pending`, `In Progress`, `Resolved`, `Closed`), sync queue, and record audit entry if changed
  9. View summary counts (total requests, by status, by priority)
  10. View project foundation status
- **DSA Analysis, Searching & Sorting (Days 11–12):**
  11. **Traversal & algorithm analysis demo** (`algorithms/analysis.py`) — Single-pass `O(n)` traversal and inspection counts.
  12. **Compare linear search vs. binary search** (`algorithms/searching.py`) — Side-by-side comparison counts and prerequisites.
  13. **Sort requests demo (Bubble / Selection / Insertion)** (`algorithms/sorting.py`) — Non-destructive sorting by ID or Priority (`Critical` → `High` → `Medium` → `Low`).
- **Stack & FIFO Queue Workflows (Days 13–14):**
  14. **View recently viewed requests (Stack - LIFO)** — Shows top (`peek`) and up to 10 most recent views in LIFO order.
  15. **Remove most recently viewed entry (Stack Pop)** — Removes the top entry safely with `pop()`.
  16. **View pending processing queue (Queue - FIFO)** — Shows synchronized `Pending` requests in creation order (`front` → rear).
  17. **Process next pending request (Queue Dequeue)** — Dequeues the oldest valid `Pending` request, sets status to `In Progress`, records an audit entry, and persists to JSON.
- **Singly Linked List & Recursion (Days 15–16):**
  18. **View status audit trail (Linked List)** — Chronological log of actual status changes across manual and queue-based updates during the active session.
  19. **Search audit trail by request ID** — Searches session audit entries sequentially via linked-list nodes.
  20. **Singly linked list operations demo** — Demonstrates `insert_at_beginning`, `insert_at_end`, `search`, `delete_by_value`, `traverse`, and `display`.
  21. **Recursion & iterative comparison demo** — Compares recursive and iterative count, sum, linked-list node count, and linked-list traversal on a small educational dataset.
- **Binary Tree, Hashing & Graphs (Days 17–19):**
  22. **Binary tree demo (Preorder / Inorder / Postorder)** (`structures/binary_tree.py`) — Fixed 7-node campus support hierarchy showing root, parent, children, leaves, depth, and the three traversals.
  23. **Hash table & request ID index demo** (`structures/hash_table.py`, `services/request_index.py`) — `HashTable` operations, a toy collision illustration, and a linear-search vs. dictionary-index lookup comparison on your real requests.
  24. **Campus graph demo (BFS / DFS)** (`structures/graph.py`) — Six campus locations, vertices/edges, adjacency list, and BFS vs. DFS visiting order.
  0. Exit

---

## Data Structures & Algorithms Summary

Full beginner explanations, manual trace walkthroughs, and complexity tables are in [`docs/dsa_algorithms.md`](docs/dsa_algorithms.md).

- **Binary Tree (`structures/binary_tree.py`):** `Node(data, left, right)` and `BinaryTree` with recursive `preorder`, `inorder`, `postorder` (each `O(n)` time, `O(h)` call-stack space) and level-order construction. A node has at most two children; inorder is specific to binary trees.
- **Hash Table & Request Index (`structures/hash_table.py`, `services/request_index.py`):** A teaching wrapper around Python's built-in `dict` (hash-table based). `insert`, `get`, `delete`, `contains` are `O(1)` on average and `O(n)` worst case; `size` is `O(1)`; `display` is `O(n)`. The request index maps request ID → the same `ServiceRequest` object. The request list stays the canonical store; the index is derived and is never written to JSON.
- **Graph (`structures/graph.py`):** Adjacency-list `Graph` (dictionary of neighbour lists), undirected by default, duplicate edges prevented. Manual `bfs` (list queue with index pointer) and recursive `dfs` run in `O(V + E)` time and `O(V)` extra space.
- **Singly Linked List (`structures/linked_list.py`):** Explicit `Node(data, next)` chain with `head` reference (no Python `list` storage). `insert_at_beginning`, `is_empty`, and `size` are `O(1)`; `insert_at_end`, `delete_by_value`, `search`, `traverse`, and `display` are `O(n)`.
- **Recursion (`algorithms/recursion.py`):** `recursive_count`, `recursive_sum`, `recursive_linked_list_count`, and `recursive_linked_list_traversal` run in `O(n)` time and `O(n)` call-stack space (compared against `O(1)`-space iterative loops where applicable).
- **Stack (`structures/stack.py`) & Queue (`structures/queue.py`):** Manual Python list implementations (`Queue.dequeue()` is `O(n)` due to front element shifting).
- **Searching & Sorting (`algorithms/`):** Manual linear search `O(n)`, binary search `O(log n)` with sorted precondition validation, and manual Bubble/Selection/Insertion Sort (`O(n²)` worst case).

---

## Supported Values

- **Categories:** `IT Support`, `Maintenance`, `Hostel`, `Library`, `Administration`
- **Priorities (Sorting Order):** `Critical`, `High`, `Medium`, `Low`
- **Statuses:** `Pending` (initial status), `In Progress`, `Resolved`, `Closed`

---

## Prerequisites & Technology Stack

- **Python Version:** Python 3.12+
- **Dependencies:** Python Standard Library only (`json`, `pathlib`, `datetime`, `unittest`; manual list/node structures with no external packages)
- **Interface:** Console / Terminal (CLI)
- **JSON Storage Location:** `data/requests.json` (UTF-8 encoded)
- **Testing:** Python built-in `unittest`

---

## How to Run the Application & Demonstrations

1. Start the application from the project root:

   ```bash
   cd D:\CampusHelpDesk
   python main.py
   ```

2. **Audit Trail & Linked List Demos (Day 15):**
   - Change request statuses manually (**Option `8`**) or via queue processing (**Option `17`**).
   - Use **Option `18`** to inspect chronological status changes and **Option `19`** to search audit entries by ID.
   - Use **Option `20`** for an interactive `SinglyLinkedList` operations walkthrough.
3. **Recursion Demo (Day 16):**
   - Use **Option `21`** to compare recursive vs. iterative count, sum, linked-list count, and traversal.
4. **Stack, Queue & Algorithm Demos:** Use **Options `11`–`17`** as described in [`docs/dsa_algorithms.md`](docs/dsa_algorithms.md).
5. **Binary Tree Demo (Day 17):** Use **Option `22`** to see node relationships and the three traversals (no input needed).
6. **Hash Table & Request Index Demo (Day 18):** Use **Option `23`**, then enter a request ID (for example `REQ-0001`) to compare linear search with the dictionary index. Newly raised requests are added to the index automatically; status changes need no rebuild.
7. **Campus Graph Demo (Day 19):** Use **Option `24`** to see the adjacency list and compare BFS with DFS from the Main Building.

---

## How to Run Automated Tests

Run the complete `unittest` suite (uses temporary directories so `data/requests.json` is never modified):

```bash
python -m unittest discover -s tests -v
```

---

## Project Structure

```text
CampusHelpDesk/
├── main.py                       # Console entry point, menus, and workflow wiring
├── README.md                     # Project documentation and usage guide
├── .gitignore                    # Git ignore rules for Python and IDE artifacts
├── docs/
│   ├── project_specification.md  # Requirements and 20-day training roadmap
│   └── dsa_algorithms.md         # Guide to Big-O, search, sort, Stack, Queue, LL, Recursion, Tree, Hashing, Graph
├── algorithms/
│   ├── analysis.py               # Day 11 linear traversal and element counts
│   ├── searching.py              # Day 12 manual linear_search and binary_search
│   ├── sorting.py                # Day 12 manual bubble, selection, and insertion sort
│   └── recursion.py              # Day 16 recursive & iterative comparison functions
├── structures/
│   ├── stack.py                  # Day 13 manual list-backed LIFO Stack
│   ├── queue.py                  # Day 14 manual list-backed FIFO Queue
│   ├── linked_list.py            # Day 15 manual Node & SinglyLinkedList
│   ├── binary_tree.py            # Day 17 Node & BinaryTree with three traversals
│   ├── hash_table.py             # Day 18 educational dict-backed HashTable
│   └── graph.py                  # Day 19 adjacency-list Graph, BFS, DFS, campus graph
├── models/
│   └── service_request.py        # ServiceRequest OOP model and serialization
├── services/
│   ├── request_manager.py        # Request creation, lookup, search, filter, status update
│   ├── report_service.py         # Summary count aggregation by status and priority
│   ├── workflow_service.py       # Stack history (max 10) and FIFO queue sync/processing
│   ├── audit_service.py          # Shared status-change helper & linked-list audit trail
│   └── request_index.py          # Day 18 request ID -> ServiceRequest hash index helpers
├── utils/
│   ├── validators.py             # Controlled constants and input validation helpers
│   └── file_handler.py           # UTF-8 JSON load/save and StorageError handling
├── data/
│   └── requests.json             # Local JSON storage for persisted requests
└── tests/
    ├── test_requests.py          # Core model, service, and console workflow tests
    ├── test_file_handler.py      # Persistence, corruption, and restart tests
    ├── test_searching.py         # Traversal analysis, linear search, and binary search tests
    ├── test_sorting.py           # Bubble, selection, and insertion sort tests
    ├── test_stack.py             # Stack and recently viewed history tests
    ├── test_queue.py             # FIFO queue, processing, stale-guard, and restart tests
    ├── test_linked_list.py       # SinglyLinkedList and status audit trail tests
    ├── test_recursion.py         # Recursion and iterative comparison tests
    ├── test_binary_tree.py       # Binary tree structure, traversals, and menu option 22
    ├── test_hash_table.py        # HashTable, request index synchronization, menu option 23
    └── test_graph.py             # Graph, BFS, DFS, edge cases, and menu option 24
```

---

## Current Limitations

- **Remaining Work (Day 20):** Final integration, quality assurance, and evaluation materials are still to come.
- **Educational Scope of Days 17–19:** The binary tree is a fixed 7-node demo (not a search tree); the hash table wraps Python's `dict` rather than re-implementing hashing; the graph supports traversal only (no shortest paths or other advanced graph algorithms). The request index and these demos are session-only and are not saved to `data/requests.json`.
- **Session-Scoped In-Memory Audit Trail & Viewing History:** Both the status audit trail (`SinglyLinkedList`) and recently viewed history (`Stack`) are session-scoped in memory and **reset when the application restarts** (`data/requests.json` stores only `ServiceRequest` records).
- **Single-User Local Console:** Runs locally for a single console session without authentication, databases, or network APIs (outside project scope).
