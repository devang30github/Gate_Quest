# GATE QUEST v1.1 — Linear Algebra + Machine Learning

Extract the update ZIP into your existing `gate-quest` repository root (the folder containing `index.html`). Overwrite the five changed data/compiler files and README when prompted. The generated `data/content.js` is included, so you do not need to run Python or modify the UI. GitHub Pages reads this compiled bundle, not the `.txt` sources directly.

```bash
git add data/linear.txt data/ml.txt data/advanced.txt data/content.js tools/build_data.py README.md UPDATE_v1.1.md
git commit -m "Expand Linear Algebra and Machine Learning study banks"
git push
```

Open the same deployed URL and refresh after GitHub Pages redeploys. Existing card and question IDs are preserved; progress stored under the same browser/origin should remain available. Back up your progress in the app before updating. The ZIP targets the original v1 project; if you edited other subject banks yourself, merge those changes before rebuilding to avoid overwriting them.

## Content counts

| Subject | Cards before → after | Questions before → after |
|---|---:|---:|
| Linear Algebra | 18 → 71 | 38 → 236 |
| Machine Learning | 19 → 83 | 32 → 313 |
| All subjects | 174 → 291 | 445 → 924 |

Each card is also used in recall, formula and misconception modes. Question counts include the base problem for each card, original advanced items and numerical parameter variants. Counts do not include derived recall/trap activities. They are not all unique solution methods.

## Syllabus coverage checklist

Source: IIT Madras, official GATE 2027 DA syllabus, Sections 2 and 6, checked 30 November 2026: https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf

### Linear Algebra

- Vector spaces/subspaces: spans, dimensions, basis, independence, direct sum, intersections, coordinate changes.
- Matrices: operations, inverse, transpose, trace, symmetry, rank-one, rank bounds, orthogonal and idempotent matrices, block operations, Schur complements.
- Systems: consistency, homogeneous and affine solutions, echelon forms, pivot columns, row operations, triangular substitution, Gaussian elimination and LU with pivoting.
- Determinants: row-operation rules, cofactors, adjugate, multiplicativity.
- Projections: dot products, norms, orthogonal complements, line and subspace projections, residuals, least squares, Gram-Schmidt, QR.
- Eigenvalues/eigenvectors: characteristic polynomial, multiplicities, diagonalization, similarity, symmetric spectral theorem, Cayley-Hamilton, orthogonal and nilpotent spectra.
- Quadratic forms: matrix representation, PSD/PD, Sylvester criterion, Rayleigh quotient.
- SVD: full decomposition, left/right singular vectors, rank and kernels, norms, pseudoinverse, truncated approximations.

### Machine Learning

- Supervised task types and losses; simple/multiple OLS, residual properties, normal equations, R², rank deficiency and ridge shrinkage.
- Logistic regression: log odds, threshold, boundary, BCE, gradient/Hessian; classification metrics.
- KNN: distances, regression/voting, weighting, scaling and bias/variance.
- Naive Bayes: priors/posterior, conditional independence, Bernoulli, Gaussian, multinomial and smoothing.
- LDA: Gaussian common covariance, unequal priors, Fisher direction, comparison to unequal covariance.
- SVM: hard/soft margin, geometric/functional margin, slack, hinge, dual/support vectors and kernel basics.
- Decision trees: Gini, entropy, gain, regression leaves, depth and pruning.
- Bias/variance decomposition, K-fold and LOO, fold aggregation and leakage prevention.
- MLP/feed-forward networks: affine layers, activations, dimensions, parameters, forward pass, softmax, loss, backpropagation, gradient descent, XOR.
- Unsupervised clustering: k-means assignment, update, SSE, convergence; k-medoids; agglomerative/divisive hierarchical clustering, single/complete/average/Ward linkage and dendrograms.
- Dimensionality reduction and PCA: centering, covariance, variance maximization, scores, reconstruction, explained variance, SVD connection and rank limits.

## Validation and limitations

The compiler validates structure, item IDs, finite numerical keys and MCQ/MSQ options. The generated JavaScript passed a syntax check; the previous 174 cards and 445 questions were compared against the v1 bundle and preserved exactly. New numerical variants use arithmetic formulas and explicit rounding where necessary. Original authored questions were checked during writing, but not independently reviewed by a subject expert. No new full browser session or live GitHub deployment was tested for this patch. All official named topic groups are represented, but coverage does not guarantee every possible derivation, formula, exam pattern or GO Classes difficulty level. No paid course material or new official PYQs were reproduced. PYQ archive links are unchanged.
