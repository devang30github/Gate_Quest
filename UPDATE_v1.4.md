# GATE QUEST v1.4 — DBMS, SQL and Warehousing

Extract into the existing project directory containing index.html and replace matching files. This is a cumulative update, usable on original v1 or earlier updates. The compiled data/content.js is included; no compilation or installation is required for the website. HTML, CSS and the application engine are not replaced. Back up custom files and browser progress first.

| Scope | Cards before | Cards now | Questions before | Questions now |
|---|---:|---:|---:|---:|
| DBMS & Warehousing | 17 | 128 | 27 | 478 |
| Entire app | 484 | 595 | 1781 | 2232 |

## Official GATE DA 2027 section 5 coverage
Source: https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf (checked 30 November 2026).

| Syllabus group | Included concepts |
|---|---|
| ER model | Entity types, attributes, weak entities, cardinality, participation, 1:1/1:N/M:N mappings, relationship degree, specialization |
| Relational model and integrity constraints | Schema, instance, domains, candidate/primary/super/foreign keys, referential actions, integrity |
| Relational algebra | Selection, projection, product, rename, set operations, theta/equi/natural/outer joins, semijoin, antijoin, division, cardinality, equivalences |
| Tuple calculus | Existential and universal quantification, safety, domain independence, algebra equivalence |
| SQL | Filtering, bag semantics, NULL and three-valued logic, joins, self joins, group/aggregate/HAVING, correlated subqueries, EXISTS, NOT EXISTS, ANY/ALL, set operators, division, sorting, DDL/DML, constraints, conditional expressions, views, supporting window functions |
| Normal form | FDs, Armstrong axioms, closures, candidate keys, minimal cover, 1NF–BCNF, losslessness, dependency preservation, 3NF synthesis, BCNF decomposition, supporting MVD/4NF |
| File organization | Fixed/variable records, blocking factors, spanning, heap/sorted/hashed files, page counts |
| Indexing | Primary/clustering/secondary, dense/sparse, multilevel index, B/B+ tree capacity, height, splits/merges, range I/O, hash/composite/bitmap indexes |
| Data types | Exact/approximate numeric, character, nominal/ordinal/interval/ratio |
| Transformation: normalization | Min-max, z-score, decimal and robust scaling |
| Transformation: discretization | Equal-width/frequency, supervised binning, smoothing |
| Transformation: sampling | Random, stratified, cluster, systematic, reservoir |
| Transformation: compression | Lossless/lossy, ratios, RLE, dictionary, Huffman, entropy |
| Warehouse multidimensional modeling | Grain, fact/dimension tables, star/snowflake/constellation, ETL, SCD, OLTP/OLAP |
| Concept hierarchies | Roll-up, drill-down, slice, dice, pivot, cube and cuboid counting, grouping sets |
| Measures | Additive/semiadditive/nonadditive, distributive/algebraic/holistic, weighted means/variance, ratios and distinct counts |

## Checks and limitations
- All 484 previous cards and 1781 previous questions preserved exactly, including IDs.
- 111 new cards and 451 new questions. DBMS total: 391 NAT, 73 MCQ and 14 MSQ. Counts include parameterized variants.
- 131 new scalar SQL practice queries executed against in-memory SQLite databases and compared with independent Python expectations. SQL questions are result-prediction exercises, not an interactive SQL editor; standard SQL concepts may have dialect differences. Other SQL questions are authored.
- Generated closure/key exercises use exhaustive minimal-key enumeration; relational division is cross-checked against a set-algebra construction. Other numerical variants use explicit formulas.
- Schema/unique IDs, duplicate DBMS prompts, JS syntax and archive integrity verified. Manually authored material is not independently expert-reviewed. Coverage of named syllabus topics is not exhaustive coverage of all possible exam problems. No GO Classes content copied; questions are original, not actual PYQs. No new full browser or live GitHub test performed.
