# GATE QUEST v1.2 — Calculus and AI

Extract the ZIP into the root of the existing gate-quest project (the directory containing index.html). Replace the matching files. Push to GitHub. No build step is needed; content.js is already compiled. This cumulative data update works on v1 or v1.1. It does not replace the HTML/CSS/app engine. Back up any local modifications to the replaced data or compiler files first. Browser progress remains on the same origin; export a progress backup before updating if desired.

## Content totals

| Subject | Cards before | Cards now | Questions before | Questions now |
|---|---:|---:|---:|---:|
| Calculus & Optimization | 10 | 54 | 31 | 249 |
| AI | 17 | 77 | 27 | 294 |
| Entire app | 291 | 395 | 924 | 1409 |

## Official GATE DA 2027 coverage map
Source: https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf (sections 3 and 7, checked 30 Nov 2026).

| Official topic group | Covered by |
|---|---|
| Single-variable functions | Domain/range, composition, inverse, parity |
| Limits | One-sided, algebraic, rationalization, squeeze, infinity, trig/exponential/log, L'Hopital |
| Continuity and differentiability | Piecewise joins, discontinuities, IVT/EVT, derivative definition, corners, rules, Rolle/MVT |
| Taylor series | Standard expansions, shifted centers, higher derivatives, error bounds, convergence, cancellation |
| Maxima and minima | Stationary/critical points, sign tests, higher derivative tests, inflection, global and boundary extrema |
| Single-variable optimization | Quadratics, convexity, constrained domains, scalar modeling; gradient descent and Newton as supporting topics |
| Uninformed search | BFS, DFS, depth-limited, IDS, UCS, bidirectional, repeated states, guarantees and complexity |
| Informed search | Greedy, A*, admissibility, consistency, dominance, grid heuristics, IDA*, branch and bound, weighted A* as supporting topic |
| Adversarial search | Minimax, alpha-beta, ordering, depth cutoff, terminal counts |
| Propositional logic | Semantics, truth tables, entailment, satisfiability, CNF/DNF, Horn, chaining, resolution |
| Predicate logic | Terms, scope, quantifiers, translation, instantiation, unification, Skolemization, resolution |
| Conditional independence representation | Conditional factorization, Bayesian networks, CPT count, d-separation, Markov blanket |
| Exact inference through variable elimination | Evidence restriction, multiplication, marginalization, normalization, elimination order, factor size, chain and fork posterior calculations |
| Approximate inference through sampling | Ancestral, rejection, likelihood weighting, importance, Gibbs, effective sample size |

All new questions are original practice, not actual PYQs or GO Classes questions. Counts include parameterized variants. Coverage of named topics is not a guarantee of exhaustive depth or external test performance. New numerical variants are computed in Python using exact fractions where appropriate. The data compiler validates schema, references, IDs and answer option structure, not mathematical correctness of every manually authored entry. No independent expert review or new browser end-to-end test was performed.
