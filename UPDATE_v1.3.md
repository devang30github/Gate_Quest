# GATE QUEST v1.3 — Python Programming and DSA

Extract this cumulative update ZIP into your existing project directory (where index.html already exists). Replace matching files, then commit and push to GitHub. The browser-ready data/content.js is included; no build is needed. This update works on the original v1 or any previous cumulative release. The website engine, HTML and CSS are not replaced. Back up your customized files and browser progress before updating.

| Scope | Cards before | Cards now | Questions before | Questions now |
|---|---:|---:|---:|---:|
| Programming and DSA | 21 | 110 | 39 | 411 |
| Entire app | 395 | 484 | 1409 | 1781 |

## Official GATE DA 2027 section 4 coverage
Source: https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf (checked 30 Nov 2026).

| Syllabus area | Included concepts |
|---|---|
| Python programming | Types, arithmetic, precedence, truthiness, control flow, sequences, strings, lists, tuples, dicts, sets, aliasing, slicing, comprehensions, functions, defaults, scope, closures, recursion, iterators, exceptions, classes |
| Stacks and queues | LIFO/FIFO, postfix, stack permutations, delimiters, circular queue, deque, two-stack queue |
| Linked lists | Singly/doubly/circular lists, insertion/deletion, reversal, fast/slow pointers |
| Trees | Terminology, binary tree bounds, full/complete/perfect trees, traversals, BST operations, reconstruction, heaps as supporting topic |
| Hash tables | Load factor, chaining, linear/quadratic probing, double hashing, deletion, rehashing |
| Linear and binary search | Complexity, exact comparison counts, lower/upper bounds, duplicates |
| Basic sorting | Selection, bubble, insertion, passes, swaps, inversion counts, stability, in-place properties |
| Divide and conquer | Recurrences, merge sort, quicksort, partition trace, worst comparison counts, auxiliary space |
| Graph theory | Degree, edge counts, matrices/lists, walks, components, forests, bipartite graphs |
| Traversals | BFS/DFS order, BFS layers, DFS cycles, complexity, topological ordering |
| Shortest path | Relaxation, unweighted BFS, Dijkstra, Bellman-Ford, DAG paths, Floyd-Warshall, shortest-path vs spanning-tree distinction |

## Checks and limitations
- All 395 previous cards and 1409 previous questions preserved exactly, with stable IDs.
- 89 new cards and 372 original objective questions; 411 total DSA questions (344 NAT, 43 MCQ, 24 MSQ).
- 120 new Python code traces executed during compilation and checked against expected outputs; deterministic sorting, hashing, BST, BFS/DFS and path variants calculated in Python.
- Dijkstra distances cross-checked with Bellman-Ford-style relaxation; DAG shortest-path distances cross-checked with repeated relaxation.
- Schema, unique IDs, duplicate DSA question prompts, JS syntax and ZIP integrity checked.
- Counts include variations of the same question pattern. Manually authored cards/questions have not been independently expert-reviewed; this is topic coverage, not exhaustive coverage of all possible GATE or GO Classes question patterns. GO Classes questions are not copied. No new browser end-to-end test or live deployment was performed.
