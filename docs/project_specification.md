# Project Specification: Campus Service Request & Helpdesk Management System

**Organization:** CODEWONDERS TECH LLP  
**Program:** 120-Hour Python + Data Structures & Algorithms (DSA) Training Program  
**Project Name:** Campus Service Request & Helpdesk Management System  
**Document Version:** 1.3 (Updated for Milestone 7: Days 17–19)  
**Target Environment:** Python 3.12 (Standard Library Only), Console Interface, JSON File Persistence  

---

## 1. Project Overview

The **Campus Service Request & Helpdesk Management System** is a console-based application built for a 20-day (120-hour) Python and Data Structures & Algorithms training program. The system enables students, faculty, and campus staff to log, track, search, filter, sort, update, and analyze campus service requests—such as IT support, campus maintenance, hostel repairs, library services, and administrative helpdesk inquiries—using clean modular Python code and local JSON persistence.

Because this project is designed for learners, the codebase is organized to match the 20-day teaching sequence: starting from basic console I/O and control flow, progressing through modular functions, dictionaries, OOP models, and JSON persistence, and advancing into practical DSA implementations (traversal, Big-O analysis, searching, sorting, stacks, queues, and other core data structures) verified with `unittest`.

---

## 2. Project Objectives

1. **Build Practical Python Fluency:** Apply core Python 3.12 constructs (data types, control flow, functions, modules, dictionaries, OOP, file handling, and exception handling) in a realistic domain.
2. **Apply Data Structures & Algorithms:** Implement and analyze lists, dictionaries, linear traversal, searching algorithms, sorting algorithms, stacks, and FIFO queues to solve real helpdesk problems.
3. **Practice Clean Software Engineering:** Follow PEP 8 style guidelines, separation of concerns (`models/`, `services/`, `utils/`, `algorithms/`, `data/`, `tests/`), input validation, and automated unit testing with `unittest`.
4. **Maintain Zero External Dependencies:** Restrict the entire solution to the Python 3.12 standard library and local JSON files so learners focus on fundamentals without framework overhead.

---

## 3. Functional Requirements

| ID | Requirement | Description |
| :--- | :--- | :--- |
| **FR-01** | Console Menu Navigation | The system shall provide a clear, numbered console menu allowing users to navigate features and exit cleanly. |
| **FR-02** | Service Request Creation | Users shall be able to create a new service request with requester name, department, category, location, description, and priority level (`Low`, `Medium`, `High`, `Critical`). |
| **FR-03** | Unique Request ID Generation | The system shall automatically assign a unique sequential identifier (e.g., `REQ-0001`, `REQ-0002`) to every service request and preserve ID uniqueness across restarts. |
| **FR-04** | View & List Requests | Users shall be able to view all service requests in a formatted console table and inspect full details of an individual request by ID. |
| **FR-05** | Status Lifecycle Management | Each request shall start with initial status `Pending` and support controlled status updates across `Pending`, `In Progress`, `Resolved`, and `Closed`. |
| **FR-06** | Search Requests | Users shall be able to search requests by request ID or requester name, and demonstrate manual linear search and binary search by ID. |
| **FR-07** | Filter Requests | Users shall be able to filter requests by category, priority, and status. |
| **FR-08** | Pending Request Queue Processing | The system shall maintain a FIFO queue of `Pending` requests in creation order, prevent stale/duplicate processing, and advance processed requests to `In Progress` with JSON persistence. |
| **FR-09** | Sort Requests | The system shall support non-destructive manual sorting (Bubble, Selection, Insertion Sort) by request ID and by priority (`Critical`, `High`, `Medium`, `Low`). |
| **FR-10** | Recently Viewed History Stack | The system shall maintain an in-memory LIFO stack (up to 10 entries) of recently viewed request IDs with LIFO display and top-entry removal. |
| **FR-11** | Summary Reports & Traversal Analysis | The system shall generate console summary counts (total requests, counts by status, counts by priority) and demonstrate linear traversal element inspection, plus a session-scoped linked-list status audit trail. |
| **FR-12** | JSON Data Persistence | The system shall save and load service requests using `data/requests.json` (UTF-8), handle missing files cleanly, validate loaded records, and never silently overwrite corrupted JSON data. |
| **FR-13** | Tree, Hashing & Graph Demonstrations | The system shall provide separate menu demonstrations of a binary tree (preorder, inorder, postorder), a hash table with a request ID index (derived from the canonical request list, compared with linear search), and a campus graph with BFS and DFS traversal. |

---

## 4. Non-Functional Requirements

| ID | Requirement | Description |
| :--- | :--- | :--- |
| **NFR-01** | Standard Library Only | The application must use only Python 3.12 standard library modules (`json`, `pathlib`, `unittest`, etc.; manual list-backed stack and queue without `collections.deque` or `queue.Queue`). |
| **NFR-02** | Beginner Readability | Code must be clear, modular, PEP 8 compliant, and documented with concise docstrings and educational comments. |
| **NFR-03** | Input Validation & Resilience | Invalid menu choices, empty required fields, unsupported priorities/categories/statuses, corrupted JSON, and I/O errors must be handled gracefully without crashes. |
| **NFR-04** | Data Integrity | JSON loading must validate record structures before use, and corrupted files must never be silently overwritten. |
| **NFR-05** | Modular Architecture | Domain models (`models/`), business logic (`services/`), shared helpers (`utils/`), DSA algorithms (`algorithms/`), data structures (`structures/`), storage (`data/`), and tests (`tests/`) must remain cleanly separated. |
| **NFR-06** | Testability | Core business logic, models, file handlers, and algorithms must be decoupled from `input()`/`print()` so they can be verified deterministically with `unittest`. |
| **NFR-07** | Cross-Platform Console UX | File paths and terminal output must work cleanly on Windows and POSIX consoles using `pathlib` and UTF-8 encoding. |

---

## 5. Technical Restrictions & Out-of-Scope Features

### Approved Technology Constraints
- **Language:** Python 3.12
- **Dependencies:** Python Standard Library only (no `pip` packages)
- **Interface:** Console-based CLI menu application
- **Storage:** Local JSON file (`data/requests.json`)
- **Testing:** `unittest` (built-in)

### Explicitly Out of Scope
- Graphical User Interfaces (Tkinter, PyQt, etc.) or Web Frameworks (Flask, Django, FastAPI)
- Relational or NoSQL databases (SQLite, PostgreSQL, MongoDB, etc.) or ORMs
- REST APIs, GraphQL, or network/socket servers
- User authentication, password hashing, or role-based access control (RBAC)
- Technician assignment or workforce scheduling workflows
- `heapq` or priority triage queue implementations
- Cloud services, external email/SMS gateways, or third-party SDKs

---

## 6. Complete Approved Specification Requirements Checklist

1. **TR-01 — Python 3.12 & Standard Library Compliance:** Zero third-party dependencies throughout all 20 training days.
2. **TR-02 — Console Application Entry Point:** Single clear entry point (`main.py`) with `main()` and `if __name__ == "__main__":`.
3. **TR-03 — Structured Project Layout:** Organized folders (`docs/`, `models/`, `services/`, `utils/`, `algorithms/`, `structures/`, `data/`, `tests/`).
4. **TR-04 — Core Helpdesk Operations:** Raise requests (`Pending` initial status), view all, view by ID, search by ID/requester name, filter by category/priority/status, and update status (`Pending`, `In Progress`, `Resolved`, `Closed`).
5. **TR-05 — DSA Integration (Days 11–19):** Explicit, teachable manual implementations of traversal, linear & binary search, bubble/selection/insertion sorting, stacks, queues, singly linked lists, recursion, binary trees, an educational dictionary-backed hash table with a derived request ID index, and an adjacency-list graph with BFS and DFS. The request list remains the canonical data store; the index is derived and not persisted.
6. **TR-06 — Persistent Local Storage (Day 9):** Automatic load/save via `data/requests.json` with missing-file, corrupted-JSON, schema validation, and permission-error handling.
7. **TR-07 — Validation & Error Handling:** Defensive input validation utilities and structured exception handling (`NFR-03`).
8. **TR-08 — Reporting & Summary Counts:** Dictionary-based aggregation for total requests, counts by status, and counts by priority (`FR-11`).
9. **TR-09 — Automated Verification:** Comprehensive `unittest` suite under `tests/` using temporary files/directories for persistence tests (`NFR-06`).
10. **TR-10 — Documentation & Maintainability:** Up-to-date `README.md`, specification and DSA guide documents, `.gitignore`, and PEP 8 compliance (`NFR-02`).

---

## 7. 20-Day Training & Project Milestone Mapping (120 Hours)

Each training day represents **6 hours** of guided instruction, coding, and lab practice (**20 days × 6 hours = 120 hours**).

| Day | Hours | Training Focus (Python & DSA) | Project Milestone & Deliverables |
| :--- | :--- | :--- | :--- |
| **Day 1** | 6 hrs | Python 3.12 setup, project layout, console I/O, PEP 8 | **Milestone 1 (Foundation):** Folder structure, `docs/project_specification.md`, `main.py` welcome & menu shell, `README.md`, `.gitignore`. |
| **Day 2** | 6 hrs | Variables, data types, string formatting, conditionals | Collect service request inputs (name, department, category, location, description, priority) and sequential IDs (`REQ-0001`). |
| **Day 3** | 6 hrs | Functions, parameters, return values, validation | Validate non-empty fields, allowed priorities, and documented categories with helpful retry prompts. |
| **Day 4** | 6 hrs | Menu-driven loops, control flow | Interactive menu loop for raising, displaying all, and viewing requests by ID without crashing on invalid input. |
| **Day 5** | 6 hrs | Lists, dictionaries, filtering | Store requests in an in-memory list of dictionaries; filter by category; handle empty records and missing IDs. |
| **Day 6** | 6 hrs | Functions and modularization | Refactor repeated validation, display, and request-management logic into clean modular functions. |
| **Day 7** | 6 hrs | Dictionaries and data modeling | Standardize the 8-field request dictionary schema (`request_id` through `status`) and lookup patterns. |
| **Day 8** | 6 hrs | Object-oriented programming (OOP) | Create `ServiceRequest` in `models/service_request.py` with `to_dict()`, `from_dict()`, and readable display methods; migrate services. |
| **Day 9** | 6 hrs | JSON persistence and exception handling | Implement `utils/file_handler.py` using `json` & `pathlib` (UTF-8) to load/save `data/requests.json`, validate records, and handle corrupted/missing/unreadable files safely. |
| **Day 10** | 6 hrs | Complete core application integration | Integrate create, view, search (ID/name), filters (category/priority/status), status updates (`Pending`/`In Progress`/`Resolved`/`Closed`), summary counts, and persistent reload. |
| **Day 11** | 6 hrs | Algorithm analysis, Big-O & linear traversal | Create `algorithms/analysis.py` with linear traversal, status/priority counting, element-inspection demo, and Big-O documentation (`O(1)`, `O(n)`, `O(n²)`). |
| **Day 12** | 6 hrs | Searching & sorting algorithms | Create `algorithms/searching.py` (linear search, binary search with sorted precondition) and `algorithms/sorting.py` (bubble, selection, insertion sort by ID and priority). |
| **Day 13** | 6 hrs | Stacks (LIFO) | Create `structures/stack.py` (list-backed `Stack`); integrate Recently Viewed Requests history (max 10, LIFO display, pop top). |
| **Day 14** | 6 hrs | Queues (FIFO) | Create `structures/queue.py` (list-backed `Queue` without `deque`/`queue.Queue`); integrate Pending Request FIFO processing & JSON sync. |
| **Day 15** | 6 hrs | Singly Linked Lists | Create `structures/linked_list.py` (`Node`, `SinglyLinkedList`); integrate session-scoped status audit trail across manual and FIFO updates (`services/audit_service.py`). |
| **Day 16** | 6 hrs | Recursion | Create `algorithms/recursion.py` (recursive count, sum, linked-list count, linked-list traversal) with iterative comparisons and console demo. |
| **Day 17** | 6 hrs | Binary trees | Create `structures/binary_tree.py` (`Node`, `BinaryTree`, preorder/inorder/postorder); integrate the menu demonstration of a campus support hierarchy (Option 22). |
| **Day 18** | 6 hrs | Hashing | Create `structures/hash_table.py` and `services/request_index.py`; build a request ID index (derived from the canonical list), and compare linear search with dictionary lookup (Option 23). |
| **Day 19** | 6 hrs | Graphs | Create `structures/graph.py` (adjacency list, BFS, DFS) and a campus location graph demonstration (Option 24). |
| **Day 20** | 6 hrs | Final integration and evaluation | DSA revision, structure selection, complexity discussion, final testing, project presentation, and individual viva. |
