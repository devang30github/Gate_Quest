"""Rebuild browser-ready content. Python 3 standard library only."""
import json, re, math, itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SUBJECTS={'probability':'Probability & Statistics','linear':'Linear Algebra','calculus':'Calculus & Optimization','dsa':'Programming, DSA','dbms':'DBMS & Warehousing','ml':'Machine Learning','ai':'Artificial Intelligence','aptitude':'General Aptitude'}
cards=[]; questions=[]
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
def add(c, suffix, level, typ, prompt, answer, solution, hints, choices=None, tol=None):
    if typ=='NAT':
        answer=float(answer)
        if tol is None:
            m=re.search(r'(?:round(?:ed)? to |to )(\d+) decimals',prompt,re.I)
            tol=0.5*10**(-int(m[1]))+1e-10 if m else 1e-7
    else:
        assert isinstance(answer,list) and all(a in choices for a in answer)
        assert len(set(choices))==len(choices)
    questions.append(dict(id=c['id']+'-'+suffix,card=c['id'],subject=c['subject'],topic=c['topic'],level=level,type=typ,prompt=prompt,answer=answer,choices=choices or [],tol=tol,solution=solution,hints=hints,marks=2 if level>=3 else 1))
for sub in SUBJECTS:
    topic=None
    for line in (ROOT/'data'/f'{sub}.txt').read_text().splitlines():
        if not line.strip(): continue
        if line.startswith('# '): topic=line[2:];continue
        title,concept,formula,condition,cue,trap,prompt,answer,solution=line.split('|')
        c=dict(id=sub+'-'+slug(title),subject=sub,topic=topic,title=title,concept=concept,formula=formula,condition=condition,cue=cue,trap=trap)
        assert topic
        cards.append(c)
        opts=answer.split('~')
        add(c,'base',1 if len(opts)>1 else 2,'MCQ' if len(opts)>1 else 'NAT',prompt,[opts[0]] if len(opts)>1 else answer,solution,[cue,formula],opts if len(opts)>1 else None)
lookup={(c['subject'],c['title']):c for c in cards}
assert len(lookup)==len(cards)
for i,line in enumerate((ROOT/'data'/'advanced.txt').read_text().splitlines()):
    if not line or line.startswith('#'):continue
    sub,title,level,typ,prompt,answer,solution,h1,h2=line.split('|');c=lookup[sub,title]
    opts=None
    if typ=='MSQ':
        a,b=answer.split('::');answer=a.split('~');opts=answer+b.split('~')
    elif typ=='MCQ': opts=answer.split('~');answer=opts[:1]
    add(c,'advanced'+str(i),int(level),typ,prompt,answer,solution,[h1,h2],opts)
# Programmatically calculated variants, stable identifiers and explicit solutions.
def gen(sub,title,key,prompt,ans,sol,h1,h2,level=2):
    add(lookup[sub,title],'variant-'+key,level,'NAT',prompt,ans,sol,[h1,h2])
for n,r in itertools.product(range(6,12),range(2,5)):
    gen('probability','Combinations',f'{n}-{r}',f'How many unordered selections of {r} distinct objects from {n} distinct objects?',math.comb(n,r),f'C({n},{r})={math.comb(n,r)}.','Does order matter?','Use n!/[r!(n−r)!].')
    gen('probability','Permutations',f'{n}-{r}',f'How many ordered selections of {r} distinct objects from {n}, without replacement?',math.perm(n,r),f'P({n},{r})={math.perm(n,r)}.','Assign distinct positions.','Use n!/(n−r)!.')
for n,k in itertools.product(range(3,9),[1,2]):
    for p in [0.25,0.5,0.75]:
        ans=math.comb(n,k)*p**k*(1-p)**(n-k)
        gen('probability','Binomial distribution',f'{n}-{k}-{p}',f'In {n} independent trials, each has success probability {p}. Find probability of exactly {k} successes. Round to 5 decimals.',round(ans,5),f'C({n},{k})×{p}^{k}×{1-p}^{n-k}={ans:.5f}.','Count arrangements of successes.','Multiply the success and failure factors.')
for a,b in itertools.product([2,3,4,5],[1,2,3,4]):
    gen('probability','Exponential distribution',f'{a}-{b}',f'Waiting time X is exponential with rate {a}. Given X>{b}, find expected additional waiting time. Round to 4 decimals.',round(1/a,4),f'Memorylessness: E[X−{b} given X>{b}]=1/{a}≈{1/a:.4f}.','Think whether elapsed time changes residual distribution.','Residual waiting time has the original rate.',3)
for a,b in itertools.product([2,4,6],[3,5,7]):
    for cov in [-1,0,1]:
        ans=4*a+b-4*cov
        gen('probability','Covariance',f'{a}-{b}-{cov}',f'Var(X)={a}, Var(Y)={b}, Cov(X,Y)={cov}. Find Var(2X−Y).',ans,f'4×{a}+{b}−4×({cov})={ans}.','Use variance of linear combination.','Remember cross term 2ab Cov(X,Y).',3)
for sd,n in itertools.product([4,6,8,12],[4,9,16,36,64]):
    ans=sd/math.sqrt(n)
    gen('probability','Sample mean and standard error',f'{sd}-{n}',f'Independent identically distributed observations have population SD {sd}. For n={n}, find standard error of sample mean. Round to 4 decimals.',round(ans,4),f'{sd}/√{n}={ans:.4f}.','Average of independent observations has lower variance.','Divide population SD by √n.')
for a,b in itertools.product([1,2,3,4],[2,3,5]):
    # Bayes: group A prior a/10, likelihood b/10; B likelihood 0.2
    prior=a/10; like=b/10; ans=prior*like/(prior*like+(1-prior)*.2)
    gen('probability','Bayes theorem',f'{a}-{b}',f'Factory A supplies {a*10}% of items and has {b*10}% defect rate. B supplies the rest and has 20% defect rate. Given a defective item, probability it came from A? Round to 4 decimals.',round(ans,4),f'Numerator={prior}×{like}; denominator adds {1-prior:.1f}×0.2. Ratio={ans:.4f}.','Reverse conditioning.','Divide prior×likelihood by total evidence.',3)
for m,n in itertools.product(range(3,7),range(5,9)):
    r=min(m,n)-1
    gen('linear','Rank and nullity',f'{m}-{n}',f'A real {m}×{n} matrix has rank {r}. Find nullity.',n-r,f'Number of columns minus rank: {n}−{r}={n-r}.','How many independent unknowns?','Use rank-nullity.')
for a,b in itertools.product(range(2,7),range(1,5)):
    gen('calculus','Stationary and critical points',f'{a}-{b}',f'Find the real minimizer of f(x)={a}x²−{2*a*b}x+7.',b,f'f′={2*a}x−{2*a*b}=0 ⇒ x={b}; f″={2*a}>0.','Differentiate.','Set derivative equal to zero; check curvature.')
for n in range(4,21):
    gen('dsa','Selection sort',str(n),f'How many key comparisons does standard selection sort perform for an array of length {n}?',n*(n-1)//2,f'{n}×{n-1}/2={n*(n-1)//2}.','Each pass scans the remaining suffix.','Sum 1 through n−1.')
for n,m in itertools.product([2,3,4,5],[2,3,4]):
    gen('ml','Feed-forward network and MLP',f'{n}-{m}',f'A dense layer has {n} inputs and {m} outputs, each with a bias. Number of trainable parameters?',(n+1)*m,f'{n}×{m}+{m}={(n+1)*m}.','Count weights and biases separately.','Each output has n weights and one bias.')
for a,b in itertools.product([2,3,4],[3,5,6]):
    gen('ai','Heuristic design',f'{a}-{b}',f'Unit-cost four-neighbor grid; start (0,0), goal ({a},{b}). Find Manhattan heuristic at start.',a+b,f'abs({a})+abs({b})={a+b}.','Count horizontal and vertical steps.','Add absolute coordinate differences.')
for a,b in itertools.product([3,5,8],[2,4,6]):
    gen('dbms','Relational algebra',f'{a}-{b}',f'Relations R and S have {a} and {b} tuples. Number of tuples in Cartesian product?',a*b,f'{a}×{b}={a*b}.','Each tuple of R pairs with every tuple of S.','Multiply cardinalities.')
for p,q in itertools.product([10,20,25],[10,20,40]):
    gen('aptitude','Percentages',f'{p}-{q}',f'A value of 100 increases by {p}% then decreases by {q}%. Final value?',round(100*(1+p/100)*(1-q/100),7),f'100×{1+p/100}×{1-q/100}={100*(1+p/100)*(1-q/100):g}.','Second percentage is based on changed value.','Multiply the two percentage factors.')
# Expanded linear algebra and ML variants. Existing IDs above remain unchanged.
from fractions import Fraction

def numeric(sub,title,key,prompt,ans,solution,h1,h2,level=3):
    # Exact arithmetic when possible; nonterminating answers explicitly rounded.
    if isinstance(ans,Fraction) and ans.denominator!=1:
        prompt+=' Round to 4 decimals.'
        ans=round(float(ans),4)
    gen(sub,title,'expanded-'+key,prompt,ans,solution,h1,h2,level)

def L(title,key,prompt,ans,sol,h1,h2,level=3): numeric('linear',title,key,prompt,ans,sol,h1,h2,level)
def M(title,key,prompt,ans,sol,h1,h2,level=3): numeric('ml',title,key,prompt,ans,sol,h1,h2,level)
for a,b in [(2,3),(3,5),(4,7),(5,8),(6,9),(7,10)]:
    n=a+b-2
    L('Subspace intersection and sum',f'{a}-{b}',f'U,W have dimensions {a},{b} in R^{n}. Minimum possible intersection dimension?',2,f'At least {a}+{b}−{n}=2, attained by choosing subspaces spanning ambient space.','Use dimension formula.','Maximize sum dimension.')
    n=a+b-1
    L('Rank of product bounds',f'{a}-{b}',f'A is {a+1}×{n} of rank {a}, B is {n}×{b+1} of rank {b}. Smallest possible rank of AB?',1,f'Sylvester lower bound {a}+{b}−{n}=1; achievable by making the kernel of A overlap image of B maximally.','Use inner dimension.','Apply Sylvester rank inequality.')
    L('Dependence via determinants',f'{a}-{b}',f'Columns ({a},{b}) and ({2*a},t) are dependent. Find t.',2*b,f'Second column must be twice first, t={2*b}.','Set determinant zero.','Match ratios.',2)
    u=(a,b); v=(b,-a)
    L('Rank-one matrices',f'{a}-{b}',f'A=uvᵀ with u=({a},{b}), v=({b},{-a}). Find trace(A³).',0,'vᵀu=0, so A²=0 and A³=0. Trace zero.','Find vᵀu.','Use A²=(vᵀu)A.')
    L('Complementary projectors',f'{a}-{b}',f'P is a ({a+b})×({a+b}) idempotent matrix of rank {a}. Find trace(I−P).',b,f'tr(I−P)={a+b}−{a}={b}.','Trace equals rank for idempotents.','Subtract from ambient dimension.',2)
    L('Schur complement',f'{a}-{b}',f'Find determinant of [[{a}I₂,I₂],[{a}I₂,{b}I₂]].',a*a*(b-1)**2,f'Schur complement=({b}−1)I₂. Determinant {a}²×({b}−1)²={a*a*(b-1)**2}.','Eliminate lower-left block.','Use block determinant formula.')
    L('Elimination multipliers',f'{a}-{b}',f'A=[[{a},{b}],[{2*a},{2*b+3}]]. In unit-lower LU, find U₂₂.',3,f'L₂₁=2; U₂₂={2*b+3}−2×{b}=3.','Compute multiplier first.','Subtract multiple of first row.',2)
    L('Triangular systems',f'{a}-{b}',f'{a}x+{b}y={a*2+b*3}; {b}y={b*3}. Find x.',2,f'Back substitution gives y=3, then {a}x={a*2}; x=2.','Solve bottom equation first.','Substitute y into first.',2)
    L('Characteristic polynomial',f'{a}-{b}',f'A 2×2 matrix has trace {a+b}, determinant {a*b}. Larger eigenvalue?',b,f'Characteristic roots {a} and {b}; larger is {b}.','Construct monic quadratic.','Factor using sum and product.',2)
    L('Eigenvalue transformations',f'{a}-{b}',f'A has eigenvalues {a},−{b}. Find determinant(A²+I).',(a*a+1)*(b*b+1),f'Eigenvalues {a*a+1},{b*b+1}; multiply them.','Apply polynomial to each eigenvalue.','Determinant is product.')
    L('Cayley-Hamilton theorem',f'{a}-{b}',f'2×2 A has trace {a+b} and determinant {a*b}. Cayley-Hamilton yields A³=αA+βI. Find α.',(a+b)**2-a*b,f'A²={a+b}A−{a*b}I; multiply by A and substitute: α=({a+b})²−{a*b}={(a+b)**2-a*b}.','Write A² as linear combination.','Multiply by A then reduce again.')
    L('Quadratic form coefficients',f'{a}-{b}',f'A symmetric matrix represents q(x,y)={a}x²+{2*b}xy+{b+1}y². Find trace(A).',a+b+1,f'Diagonal coefficients are {a} and {b+1}; trace={a+b+1}.','Read squared terms.','Add diagonal entries.',2)
    L('Sylvester criterion',f'{a}-{b}',f'A=[[{a},{a}],[{a},{a+b}]]. Find its determinant.',a*b,f'Determinant={a}×{a+b}−{a}²={a*b}; both leading minors positive.','Apply 2×2 determinant.','Check first leading minor.',2)
    L('Rayleigh quotient',f'{a}-{b}',f'A=[[{a+b},{b}],[{b},{a+b}]]. Minimum of xᵀAx for unit x?',a,f'Eigenvalues ({a+b})±{b} are {a} and {a+2*b}. Minimum {a}.','Use eigenvectors (1,1) and (1,−1).','Take smallest eigenvalue.')
    L('Pseudoinverse',f'{a}-{b}',f'A=diag({a},0,{b}). Find trace(A⁺).',Fraction(1,a)+Fraction(1,b),f'Reciprocals of positive singular values give 1/{a}+1/{b}={Fraction(1,a)+Fraction(1,b)}.','Invert nonzero diagonal values.','Leave zero unchanged.')
    L('Truncated SVD',f'{a}-{b}',f'A has singular values {a+b},{b},{a}. Best rank-one approximation: squared Frobenius error?',a*a+b*b,f'Discard {b} and {a}; squared error={b}²+{a}²={a*a+b*b}.','Retain largest singular value.','Sum squares of discarded values.')
    L('Projection residual and distance',f'{a}-{b}',f'Find squared distance of ({a},{b},2) to line span((1,1,0)).',Fraction((a-b)**2,2)+4,f'Projection first two coordinates both ({a}+{b})/2. Residual squared=({a}−{b})²/2+4={Fraction((a-b)**2,2)+4}.','Compute projection coefficient.','Square the residual components.')
    L('Basis coordinates',f'{a}-{b}',f'In basis (1,1),(1,−1), find second coordinate of vector ({a+b},{a-b}).',b,f'c₁+c₂={a+b}, c₁−c₂={a-b}; subtract to get c₂={b}.','Write simultaneous equations.','Subtract second from first.',2)
# Different scales and dimensions for ML calculations.
for a,b in [(2,3),(3,5),(4,6),(5,7),(6,8),(7,9),(8,11),(9,12)]:
    M('Regression slope via covariance',f'{a}-{b}',f'Simple OLS with intercept has feature variance {a}, feature-target covariance {b}. Find slope.',Fraction(b,a),f'b₁=Cov/Var={b}/{a}.','Use covariance form.','Divide by feature variance.',2)
    M('Regression normal equations',f'{a}-{b}',f'For one weight w with XᵀX={a}, Xᵀy={b}, find SSE gradient at w=2.',2*(2*a-b),f'2(XᵀXw−Xᵀy)=2({a}×2−{b})={2*(2*a-b)}.','Differentiate squared error.','Use Gram and cross-product terms.')
    M('Ridge shrinkage by eigenvalue',f'{a}-{b}',f'Centered single-feature regression has XᵀX={a*a}, Xᵀy={a*b}, ridge λ={b}. Find penalized coefficient.',Fraction(a*b,a*a+b),f'β={a*b}/({a*a}+{b})={Fraction(a*b,a*a+b)}.','Use penalized normal equations.','Add λ to Gram entry.')
    M('Log odds and decision threshold',f'{a}-{b}',f'A binary logistic model predicts positive odds {a}:{b}. Find positive probability.',Fraction(a,a+b),f'Probability={a}/({a}+{b})={Fraction(a,a+b)}.','Convert odds to probability.','Normalize the two odds.',2)
    M('Logistic gradient',f'{a}-{b}',f'Two observations x={a},{b}, labels 1,0. Logistic model w=0, no intercept. Find gradient of summed cross entropy.',Fraction(b-a,2),f'At w=0 both p=0.5; gradient=−{a}/2+{b}/2={Fraction(b-a,2)}.','Compute probabilities first.','Sum xᵢ(pᵢ−yᵢ).')
    M('F1 and balanced accuracy',f'{a}-{b}',f'Binary confusion matrix TP={2*a}, FP={b}, FN={a}, TN={3*b}. Find F1.',Fraction(4*a,5*a+b),f'F1=2TP/(2TP+FP+FN)={4*a}/{5*a+b}.','Use TP, FP, FN only.','Apply harmonic mean identity.')
    M('KNN voting and ties',f'{a}-{b}',f'KNN regression neighbors have distances 1 and 2, targets {a} and {b}. Predict with inverse-distance weighting.',Fraction(2*a+b,3),f'Weighted average=({a}+{b}/2)/(1+1/2)={Fraction(2*a+b,3)}.','Weight by reciprocal distance.','Normalize weights.')
    M('Laplace smoothing',f'{a}-{b}',f'One class has {a+b} samples, of which {a} show a specified category. There are {b} possible categories. Find Laplace-smoothed likelihood with α=1.',Fraction(a+1,a+2*b),f'Add 1 to category count and {b} to class count: ({a}+1)/({a+b}+{b})={Fraction(a+1,a+2*b)}.','Add pseudocounts to all categories.','Update numerator and denominator.')
    M('LDA unequal priors',f'{a}-{b}',f'Two 1D Gaussian classes have means {a} and {a+2*b}, common variance 2, equal priors. Find boundary.',a+b,f'Equal priors and variance place boundary halfway between means: {a+b}.','Compare distances to means.','Take midpoint.',2)
    M('Support vector machine',f'{a}-{b}',f'In 1D hard-margin SVM negative examples are −{a+2},−{a}; positives {b},{b+3}. Find optimal full margin width.',a+b,f'Closest opposing samples are −{a},{b}; full margin width={a}+{b}={a+b}.','Find closest opposite-class samples.','Subtract negative boundary from positive.')
    M('Gini impurity and splits',f'{a}-{b}',f'Node contains {a} positive and {b} negative examples. Compute Gini impurity.',Fraction(2*a*b,(a+b)**2),f'G=1−({a}/{a+b})²−({b}/{a+b})²={Fraction(2*a*b,(a+b)**2)}.','Get class proportions.','Subtract sum of squared proportions.',2)
    M('Bias and variance components',f'{a}-{b}',f'Two equally likely fitted values at a fixed input are {a} and {a+2*b}. True regression function is {a}. Noise variance 2. Expected squared test error?',2+2*b*b,f'Estimator mean {a+b}; squared bias={b*b}, variance={b*b}, noise=2; total {2+2*b*b}.','Compute estimator mean.','Add squared bias, variance, noise.')
    M('Dense layer shape and parameters',f'{a}-{b}',f'Fully connected network {a}→{b}→2, every noninput neuron has a bias. Parameter count?',(a+1)*b+(b+1)*2,f'First layer ({a}+1)×{b}; second ({b}+1)×2; sum={(a+1)*b+(b+1)*2}.','Count layers independently.','Include bias per output.',2)
    M('Backpropagation chain rule',f'{a}-{b}',f'Network h=ReLU(wx), y=vh, L=½(y−t)². At x={a}, w=1, v={b}, t={a*b-2}, compute dL/dw.',2*a*b,f'h={a}, y={a*b}, residual=2; gradient=2×{b}×1×{a}={2*a*b}.','Trace derivative from loss back to w.','ReLU derivative is 1 at positive input.')
    M('K-means objective and variance',f'{a}-{b}',f'One cluster contains 1D points {a},{a+b},{a+2*b}. Find minimum within-cluster SSE.',2*b*b,f'Mean={a+b}; deviations −{b},0,{b}. SSE=2×{b}²={2*b*b}.','Compute centroid.','Sum squared distances.',2)
    M('K-medoids objective',f'{a}-{b}',f'Cluster of 1D points 0,{a},{a+b}. Using absolute distance, find minimal medoid cost.',a+b,f'Median {a} is optimal, cost={a}+{b}={a+b}.','Find observed median.','Sum absolute distances.')
    M('Average linkage',f'{a}-{b}',f'Clusters {{0,{a}}} and {{{a+b},{2*a+b}}}. Compute average-link distance using absolute distance.',a+b,f'Four distances {a+b},{2*a+b},{b},{a+b}; mean={a+b}.','Calculate all cross-cluster distances.','Average over four pairs.')
    M('Ward linkage',f'{a}-{b}',f'Two clusters of sizes {a} and {b} have 1D centroids 0 and 3. Compute increase in within-cluster SSE on merging.',Fraction(9*a*b,a+b),f'Ward cost={a}×{b}/({a}+{b})×3²={Fraction(9*a*b,a+b)}.','Use squared center distance.','Multiply by size factor.')
    M('PCA explained variance and error',f'{a}-{b}',f'Covariance eigenvalues {a+b},{b},{a}. Find explained variance fraction of first two principal components.',Fraction(a+2*b,2*a+2*b),f'Retained variance={a+2*b}; total={2*a+2*b}; ratio={Fraction(a+2*b,2*a+2*b)}.','Order eigenvalues descending.','Divide retained sum by total.')
    M('PCA from SVD',f'{a}-{b}',f'Centered data with n={a+2} observations has singular value {b}. Find corresponding sample covariance eigenvalue.',Fraction(b*b,a+1),f'λ=σ²/(n−1)={b*b}/{a+1}={Fraction(b*b,a+1)}.','Square singular value.','Divide by n−1.')

# v1.2: Calculus and AI calculated practice. Preserve all earlier IDs.
def C(title,key,prompt,ans,sol,h1,h2,level=3): numeric('calculus',title,'v12-'+key,prompt,ans,sol,h1,h2,level)
def AI(title,key,prompt,ans,sol,h1,h2,level=3): numeric('ai',title,'v12-'+key,prompt,ans,sol,h1,h2,level)
for a,b in [(1,3),(2,5),(3,4),(4,7),(5,9),(6,8),(7,10),(8,11)]:
    k=f'{a}-{b}'
    C('Composition and domain restrictions',k,f'For real f(x)=ln(x−{a})/√({b}−x), domain is (u,v). Find u+v.',a+b,f'Log requires x>{a}; denominator requires x<{b}. Domain ({a},{b}); sum={a+b}.','Intersect both domain constraints.','Log argument and root denominator must be strictly positive.')
    C('Rationalization',k,f'Find lim(x→0) (√({a*a}+{b}x)−{a})/x.',Fraction(b,2*a),f'Conjugate gives {b}/(√({a*a}+{b}x)+{a}), tending to {Fraction(b,2*a)}.','Multiply by conjugate.','Cancel x before evaluating.')
    C('Limits at infinity',k,f'Find lim(x→∞) ({a}x³+{b}x)/({b}x³+{a}).',Fraction(a,b),f'Divide by x³; limit {a}/{b}.','Identify highest degree.','Divide numerator and denominator by x³.',2)
    C('Exponential and logarithmic limits',k,f'Find lim(x→0) ln(1+{a}x)/sin({b}x).',Fraction(a,b),f'ln(1+{a}x)∼{a}x and sin({b}x)∼{b}x; ratio {a}/{b}.','Use standard limits.','Compare linear coefficients.')
    # continuous differentiability matching two conditions, varied answers
    c=a*a+b; slope=2*a; intercept=b-a*a
    C('Piecewise smoothness',k,f'f(x)=x²+{b} for x≤{a}, and px+q for x>{a}. For differentiability at {a}, find p+q.',slope+intercept,f'Match slope p={slope}. Match value {c}: q={c}−{slope}×{a}={intercept}. Sum={slope+intercept}.','First match derivatives.','Then match values at the join.')
    C('Mean value theorem',k,f'Find the unique MVT point for f(x)=x² on [{a},{b}].',Fraction(a+b,2),f'Secant slope = ({b}²−{a}²)/({b}−{a})={a+b}. Set 2c={a+b}; c={Fraction(a+b,2)}.','Compute secant slope.','Equate derivative to secant slope.',2)
    C('Inverse function derivative',k,f'f(x)=x³+{b}x. Find derivative of f inverse at y={a**3+b*a}.',Fraction(1,3*a*a+b),f'f({a})={a**3+b*a}. f′({a})={3*a*a+b}, so inverse slope=1/{3*a*a+b}.','Recover original input.','Take reciprocal of original slope.')
    C('Tangent line and linearization',k,f'Use linearization of √x about x={a*a} to approximate √({a*a+b}).',Fraction(a)+Fraction(b,2*a),f'L={a}+{b}/(2×{a})={Fraction(a)+Fraction(b,2*a)}.','Use exact square as center.','Add slope times displacement.',2)
    C('Taylor coefficients at nonzero center',k,f'Find coefficient of (x−{a})³ in expansion of x^{b+1} about {a}.',math.comb(b+1,3)*a**(b-2),f'Binomial coefficient C({b+1},3)×{a}^{b-2}={math.comb(b+1,3)*a**(b-2)}.','Set t=x−center.','Expand (center+t)^n.')
    C('Series cancellation in limits',k,f'Find lim(x→0) [e^({a}x)−1−{a}x]/x².',Fraction(a*a,2),f'Second-order Taylor coefficient is {a}²/2={Fraction(a*a,2)}.','Expand through quadratic term.','Constant and linear terms cancel.')
    C('Binomial series',k,f'Find coefficient of x² in expansion of (1+{b}x)^(-{a}).',a*(a+1)*b*b//2,f'Coefficient (−{a})(−{a}−1){b}²/2={a*(a+1)*b*b//2}.','Use generalized binomial coefficient.','Multiply by square of argument scale.')
    C('Taylor remainder bound',k,f'If the absolute third derivative is bounded by {b} between a center and a point {a}/10 units away, find the Lagrange bound for degree 2 Taylor error.',Fraction(b*a**3,6000),f'Bound={b}×({a}/10)³/3!={Fraction(b*a**3,6000)}.','Use derivative of order 3.','Multiply by distance cubed and divide by 6.')
    C('Global extrema on interval',k,f'Find maximum of (x−{a})² on [0,{a+b}].',b*b,f'Endpoints give {a*a} and {b*b}; since {b}>{a}, max={b*b}. Stationary value 0 is minimum.','Compare both endpoints.','Include stationary point.')
    C('Constrained scalar optimum',k,f'Minimize (x−{a+b})²+{a} on [0,{b}]. Find minimum value.',a*a+a,f'Unconstrained minimizer {a+b} exceeds {b}. At right endpoint value {a}²+{a}={a*a+a}.','Check location of unconstrained optimizer.','Evaluate closest feasible endpoint.')
    C('Optimization modeling',k,f'For x>0 find minimum value of {a}x+{a*b*b}/x.',2*a*b,f'Derivative {a}−{a*b*b}/x²=0 at x={b}; curvature positive. Minimum {2*a*b}.','Differentiate and solve positive root.','Evaluate both terms at optimizer.')
    C('Gradient descent in one variable',k,f'For f=(x−{a})², x₀={a+8*b}, constant η=0.25, find x₃ after three gradient updates.',a+b,f'Error multiplier 1−2η=1/2; starting error {8*b} becomes {b}; x₃={a+b}.','Work with error relative to minimizer.','Apply multiplier three times.')
    C('Newton method in one variable',k,f'One Newton root step for g(x)=x²−{b}, starting x={a}. Find next x.',Fraction(a*a+b,2*a),f'x₁={a}−({a*a}−{b})/(2×{a})={Fraction(a*a+b,2*a)}.','Calculate function and derivative at start.','Use x−g/g′.')
for b,d in [(2,3),(2,5),(3,2),(3,4),(4,3),(4,4),(5,2),(5,3)]:
    k=f'{b}-{d}'
    total=sum(b**i for i in range(d+1))
    AI('Breadth-first search',k,f'Full search tree branching factor {b}; count all nodes through depth {d}, including root.',total,f'Σ from i=0 to {d} of {b}^i={total}.','Count each depth.','Sum geometric progression.',2)
    visits=sum(sum(b**i for i in range(j+1)) for j in range(d+1))
    AI('Iterative deepening',k,f'IDS on full {b}-ary tree exhausts each depth limit 0 through {d}. Total node visits including repeated visits and cutoff nodes?',visits,f'Each iteration visits Σ b^i through its limit. Sum of iteration counts {list(sum(b**i for i in range(j+1)) for j in range(d+1))} = {visits}.','Count each complete depth-limited traversal.','Sum including repeated roots.')
    AI('Minimax depth and complexity',k,f'Full game tree branching factor {b}, terminal depth {d}. How many terminal evaluations by exhaustive minimax?',b**d,f'All leaves evaluated: {b}^{d}={b**d}.','Count leaves only.','Use branching factor raised to depth.',2)
for a,b in [(1,3),(2,5),(3,4),(4,7),(5,9),(6,8),(7,10),(8,11)]:
    k=f'{a}-{b}'
    # Directed graph with three paths; independently compute exact shortest path.
    paths=[a+b+3,a+1+b,a+2+b+1]; best=min(paths)
    AI('Uniform-cost search',k,f'Edges S→G={paths[0]}, S→A={a}, A→G={b+1}, S→B={a+2}, B→G={b+1}. UCS with goal test on removal returns what cost?',best,f'Candidate path costs direct={paths[0]}, via A={paths[1]}, via B={paths[2]}. UCS returns minimum {best}.','Compare full path costs.','Stop only when goal removed.')
    AI('A-star monotone f values',k,f'At parent g={a}, h={b}. Edge to child costs {a+2}; child h={b-1}. Find increase in f along edge.',a+1,f'Δf=c+h(child)−h(parent)={a+2}+{b-1}−{b}={a+1}.','Cancel shared prefix cost.','Use edge consistency relationship.')
    AI('Consistent heuristic',k,f'Edges U→V cost {a}, U→W cost {b}. h(V)={b+2}, h(W)=1. Maximum h(U) allowed by both local consistency inequalities?',min(a+b+2,b+1),f'Upper bounds {a+b+2} and {b+1}; take min={min(a+b+2,b+1)}.','Check both outgoing edges.','Take stricter upper bound.')
    AI('IDA-star',k,f'Current IDA* contour threshold {a}. All encountered f values exceeding it are {a+b+2}, {a+2}, {a+b+1}. Next threshold?',a+2,f'Minimum exceeded value is {a+2}.','Ignore values within current threshold.','Choose smallest exceeded f.',2)
    AI('Grid heuristics',k,f'On obstacle-free eight-neighbor unit-cost grid, from (−{a},0) to (2,{b}), shortest path cost?',max(a+2,b),f'dx={a+2}, dy={b}; diagonal moves handle both coordinates together, cost=max={max(a+2,b)}.','Diagonal costs same as straight move.','Use Chebyshev distance.',2)
    # Nontrivial alpha-beta variant, compute visit counts using independent recursive implementation.
    leaves=[[a+b,a+b+2,a+b+1],[a+b-1,a+b+3,a+b+4],[a+b+3,a+b+2,a+b+4]]
    if a%2==0: leaves[2][1]=a+b-2
    visits=0; alpha=-math.inf; root=-math.inf
    for group in leaves:
        value=math.inf
        for x in group:
            visits+=1; value=min(value,x)
            if value<=alpha: break
        root=max(root,value); alpha=max(alpha,root)
    assert root==max(map(min,leaves))
    AI('Alpha-beta pruning',k,f'MAX root with MIN children, leaf groups in left-to-right order {leaves}. Standard α≥β cutoff. Number of leaf evaluations?',visits,f'First group evaluates 3 and sets α={a+b}. Second evaluates 1 then cuts. Third evaluates {visits-4} before completion or cutoff. Total {visits}.','Track best MAX value from completed children.','At MIN stop once value ≤ α.')
    # Factor and network numerical inference with exact rational arithmetic.
    r=Fraction(a,12); p=Fraction(b,12); q=Fraction(1,6)
    posterior=r*p/(r*p+(1-r)*q)
    AI('Posterior normalization',k,f'Unnormalized query weights w(0)={a}, w(1)={b}. Find normalized P(Q=1).',Fraction(b,a+b),f'Normalize weight {b} by sum {a+b}: {Fraction(b,a+b)}.','Sum query weights.','Divide desired weight by total.',2)
    AI('Variable elimination',k,f'Binary H has P(H=1)={a}/12. Evidence E has P(E=1 given H=1)={b}/12 and P(E=1 given H=0)=1/6. Compute P(H=1 given E=1).',posterior,f'Joint H=1,E=1 weight={r*p}; H=0,E=1 weight={(1-r)*q}; normalize to {posterior}.','Compute evidence weights for both hidden states.','Divide target joint weight by their sum.')
    # chain A->B->C, use fraction values <=1.
    pb=(1-r)*q+r*p; pc=(1-pb)*Fraction(1,4)+pb*Fraction(3,4)
    AI('Variable elimination',k+'-chain',f'Binary A→B→C. P(A=1)={a}/12; P(B=1 given A=0)=1/6, given A=1={b}/12; P(C=1 given B=0)=1/4, given B=1=3/4. Find P(C=1).',pc,f'Eliminate A to get P(B=1)={pb}. Eliminate B: P(C=1)=(1−{pb})/4+3×{pb}/4={pc}.','Compute B marginal.','Use it to weight C conditional probabilities.')
    # multiply two factors and eliminate shared variable, values not necessarily normalized
    AI('Factor multiplication',k,f'φ(A=1,B=0)={a}, φ(A=1,B=1)={b}; ψ(B=0,C=1)=2, ψ(B=1,C=1)=3. After product and summing B find new factor at A=1,C=1.',2*a+3*b,f'Sum matching assignments: {a}×2+{b}×3={2*a+3*b}.','Pair entries with same B.','Sum the two products.',2)
    AI('Gibbs sampling update',k,f'Binary A→B with B fixed at 1. P(A=1)={a}/12, P(B=1 given A=1)={b}/12, P(B=1 given A=0)=1/6. Gibbs probability of setting A=1?',posterior,f'Markov blanket weights: A=1 gives {r*p}; A=0 gives {(1-r)*q}; normalized probability {posterior}.','Multiply own prior by observed child likelihood.','Normalize across A values.')
    AI('Likelihood weighting',k,f'Four samples have proportional (Q,w) weights (1,{a}), (0,{b}), (1,2), (0,3). Estimate P(Q=1 given evidence).',Fraction(a+2,a+b+5),f'Query-one weight={a+2}; total={a+b+5}; ratio={Fraction(a+2,a+b+5)}.','Sum weights of query-one samples.','Divide by all sample weights.')
    AI('Rejection sampling',k,f'Of {100*(a+b)} prior samples, {10*(a+b)} match evidence. Among accepted samples, {10*a} have Q=1. Estimate P(Q=1 given evidence).',Fraction(a,a+b),f'Use accepted samples only: {10*a}/{10*(a+b)}={Fraction(a,a+b)}.','Ignore rejected samples.','Use conditional frequency.',2)
    AI('Sampling accuracy and effective size',k,f'Three importance samples have weights {a},{b},1. Find weight-based effective sample size (sum w)^2/sum(w²).',Fraction((a+b+1)**2,a*a+b*b+1),f'ESS=({a}+{b}+1)²/({a}²+{b}²+1)={Fraction((a+b+1)**2,a*a+b*b+1)}.','Sum weights, then separately sum squared weights.','Divide square of sum by sum of squares.')
for n in range(3,11):
    AI('Model counting',f'chain-{n}',f'Over {n} distinct Boolean atoms P₁,…,Pₙ, how many valuations satisfy every implication Pᵢ→Pᵢ₊₁ for i=1,…,{n-1}?',n+1,f'Valid assignments are a run of zeros followed by ones, with number of zeros from 0 to {n}: {n+1}.','Implication prevents a 1 followed by 0.','Choose transition location.')
    AI('Bayesian network joint parameter savings',f'chain-{n}',f'For {n} binary nodes in a directed chain, how many fewer free CPT parameters than an unrestricted joint?',2**n-1-(2*n-1),f'Joint 2^{n}−1={2**n-1}; chain 1+2×{n-1}={2*n-1}. Difference {2**n-2*n}.','Count local CPT free parameters.','Subtract chain count from unrestricted joint.')
    AI('Bayesian network CPT size',f'parents-{n}',f'A ternary node has {n} binary parents. Number of independent scalar CPT parameters?',2*2**n,f'{2**n} parent assignments; two free entries each, total {2*2**n}.','Count parent assignments.','Multiply by child cardinality minus one.',2)

# v1.3: reproducible Python traces and algorithm simulations. All snippets below are trusted author-written code, never learner input.
from collections import deque
from contextlib import redirect_stdout
from io import StringIO
import bisect, heapq, random

def dsa_nat(title,key,prompt,ans,sol,h1,h2,level=3):
    gen('dsa',title,'v13-'+key,prompt,ans,sol,h1,h2,level)

def dsa_mcq(title,key,prompt,ans,distractors,sol,h1,h2,level=3):
    opts=[str(ans)]+[str(x) for x in distractors if str(x)!=str(ans)]
    opts=list(dict.fromkeys(opts))
    assert len(opts)==4, (title,key,opts)
    add(lookup['dsa',title],'v13-'+key,level,'MCQ',prompt,[opts[0]],sol,[h1,h2],opts)

def trace(title,key,code,expected,explanation,h1,h2,level=3):
    output=StringIO()
    with redirect_stdout(output):
        exec(compile(code,'<author-written exercise>','exec'),{})
    actual=output.getvalue().strip()
    assert actual==str(expected),(title,key,actual,expected)
    dsa_nat(title,key,'Python 3: What integer is printed?\n\n'+code,int(actual),explanation+' Output: '+actual+'.',h1,h2,level)

def recursive_calls(n):
    return 1 if n<=1 else 1+recursive_calls(n-1)+recursive_calls(n-2)

for a in range(3,9):
    k=str(a)
    trace('Arithmetic and floor division',k,f'x = -{a*3+1}\nprint(x // 3 + x % 3)',-a+1,f'Floor division gives −{a+1}, remainder 2; sum {1-a}.','Floor toward negative infinity.','Use quotient-remainder identity.',2)
    trace('For loops and range',k,f's = 0\nfor i in range({2*a+1}, 0, -2):\n    s += i\nprint(s)',(a+1)**2,f'The {a+1} positive odd integers sum to {(a+1)**2}.','List visited indices.','Sum odd integers.',2)
    trace('Break continue and loop else',k,f's = 0\nfor i in range({2*a}):\n    if i == {a+1}:\n        break\n    if i % 2 == 0:\n        continue\n    s += i\nelse:\n    s += 100\nprint(s)',((a+1)//2)**2,'Only odd i ≤ the last value before break are added. Break suppresses loop else.','Track break before continue.','Sum odd integers from 1 through a.',3)
    trace('Aliasing and shallow copies',k,f'a = [[0], [{a}]]\nb = a[:]\nb[0].append({a})\nb[1] = [0]\nprint(sum(map(sum,a)))',2*a,'The first inner list is shared; rebinding b[1] leaves a[1] unchanged.','Identify which references are shared.','Mutation differs from rebinding.')
    trace('List repetition and nested aliasing',k,f'a = [[0, 0]] * {a}\na[-1][0] = 2\na[0][1] = 3\nprint(sum(map(sum,a)))',5*a,'Every outer element refers to the same inner list [2,3].','List multiplication repeats references.','Count identical rows.')
    trace('Dictionary lookup and update',k,f'd = {{}}\nfor i in range({a*2+1}):\n    d[i % {a}] = i\nprint(sum(d.values()))',a*(3*a+1)//2,'Each residue key retains its last assigned i; the final values are the consecutive integers from a+1 through 2a.','Later assignments overwrite equal keys.','Find the final occurrence per residue.')
    trace('Comprehensions',k,f'a = [i+j for i in range({a}) for j in range({a}) if j < i]\nprint(len(a))',a*(a-1)//2,'For each i, exactly i values of j qualify.','Count inner matches for each i.','Sum from zero to a−1.')
    trace('Default arguments',k,f'def f(v, a=[]):\n    a.append(v)\n    return sum(a)\nfor i in range(1, {a+1}):\n    f(i)\nf(100, [])\nprint(f(0))',a*(a+1)//2,'The omitted calls share one list containing 1 through a; the explicit list containing 100 is independent.','Only omitted arguments share default.','Sum stored values.')
    trace('Closures and late binding',k,f'f = [lambda: i for i in range({a})]\ng = [lambda i=i: i for i in range({a})]\nprint(sum(h() for h in f) - sum(h() for h in g))',a*(a-1)//2,'Late-bound functions all return a−1; default-bound functions return 0 through a−1. Subtract sums.','Distinguish free variable from default parameter.','Compute both sums.')
    trace('Scope and LEGB',k,f'def outer():\n    x = {a}\n    def f():\n        nonlocal x\n        x += 2\n        return x\n    return f\ng = outer()\nh = outer()\ng(); g()\nprint(g() - h())',4,'Each outer call creates its own x binding. g increments three times, h once.','Two independent enclosing scopes.','Count increments.')
    trace('Generators and iterators',k,f'g = (i*i for i in range({a+2}))\nnext(g); next(g)\nprint(sum(g))',sum(i*i for i in range(2,a+2)),'The first two squares 0 and 1 have already been consumed; sum the rest.','next advances generator.','Sum remaining squares.')
    trace('Recursion call counts',k,f'calls = 0\ndef f(n):\n    global calls\n    calls += 1\n    if n > 1:\n        f(n-1)\n        f(n-2)\nf({a})\nprint(calls)',recursive_calls(a),'Use C(0)=C(1)=1 and C(n)=1+C(n−1)+C(n−2).','Each invocation counts once.','Compute call-count recurrence bottom up.')
    trace('Triangular and harmonic loops',k,f'c = 0\nfor i in range(1, {a*2+1}):\n    j = i\n    while j <= {a*2}:\n        c += 1\n        j += i\nprint(c)',sum((a*2)//i for i in range(1,a*2+1)),'For each i, the inner loop visits multiples of i up to n; sum floor(n/i).','Inner step depends on i.','Count multiples for each i.')
    trace('Function argument binding',k,f'def f(x):\n    x.append({a})\n    x = x + [100]\n    x.append(200)\na = [1,2]\nf(a)\nprint(sum(a))',3+a,'Only first append mutates caller list. Concatenation creates a new list, and subsequent append affects that new list.','Identify which line creates a new object.','Sum only values in original list.')
    trace('String indexing and immutability',k,f's = "abcdefghij"\nprint(len(s[{a}:0:-2]))',len('abcdefghij'[a:0:-2]),'Walk backward from the specified start by steps of two, stopping before index zero.','Stop index excluded.','Count visited positive indices.',2)
    trace('Sets and membership',k,f'a = set(range({a+3}))\nb = set(range(2,{a+5},2))\nprint(len(a.symmetric_difference(b)))',len(set(range(a+3)).symmetric_difference(set(range(2,a+5,2)))),'Symmetric difference retains elements belonging to exactly one set.','Remove all common elements.','Count the remaining elements.',2)
    trace('Tuple packing and unpacking',k,f'a = {a}\nb = 2*a\na,b = b-a,a+b\nprint(a+b)',4*a,'Both right-side expressions use original a and b; new a is a, new b is 3a.','Simultaneous assignment evaluates RHS first.','Use original values.')
    trace('Lambda map filter',k,f'print(sum(map(lambda x: x+1, filter(lambda x: x%2==0, range({2*a})))))',a*a,'Even inputs 0,2,...,2a−2 become first a positive odd integers.','Filter first, map second.','Sum odd numbers.')
    trace('Exceptions and finally',k,f'def f():\n    try:\n        return {a}\n    finally:\n        return {a+2}\nprint(f())',a+2,'Return in finally overrides the pending return from try.','finally runs even on return.','Last return controls result.')
    trace('Class and instance attributes',k,f'class C:\n    x = []\na = C(); b = C()\na.x.append({a})\nb.x = [1]\na.x.append(2)\nprint(sum(a.x) + sum(b.x))',a+3,'a.x still uses class list; b.x shadows it with separate instance list.','Assignment creates instance attribute.','Track the class list and b list separately.')

# Use deterministic simulations to generate trace questions with exact keys.
for seed in range(6):
    rng=random.Random(7301+seed)
    n=7+seed; arr=list(range(1,n+1)); rng.shuffle(arr); key=str(seed)
    inv=sum(x>y for i,x in enumerate(arr) for y in arr[i+1:])
    tmp=arr.copy(); swaps=0
    for end in range(n-1,0,-1):
        for i in range(end):
            if tmp[i]>tmp[i+1]: tmp[i],tmp[i+1]=tmp[i+1],tmp[i]; swaps+=1
    assert tmp==sorted(arr) and swaps==inv
    dsa_nat('Inversion counting',key,f'Array {arr}. Count all strict inversions (i<j and a[i]>a[j]).',inv,f'Count smaller elements to the right of each element: total {inv}.','Consider each pair once.','For each position count smaller suffix values.')
    tmp=arr.copy()
    for i in range(2):
        j=min(range(i,n),key=tmp.__getitem__); tmp[i],tmp[j]=tmp[j],tmp[i]
    dsa_nat('Selection sort passes and swaps',key,f'Ascending selection sort on {arr}. After two full minimum-selection passes, what is the value at zero-based index 3?',tmp[3],f'After two passes the array is {tmp}; index 3 contains {tmp[3]}.','Find suffix minimum then swap.','Repeat starting at index 1.')
    tmp=arr.copy()
    for i in range(1,4):
        x=tmp[i]; j=i-1
        while j>=0 and tmp[j]>x:tmp[j+1]=tmp[j];j-=1
        tmp[j+1]=x
    dsa_nat('Insertion sort passes and comparisons',key,f'Ascending insertion sort on {arr}. After processing indices 1,2,3, what is the value at index 2?',tmp[2],f'First four items become sorted; intermediate array {tmp}. Index 2 is {tmp[2]}.','Only sorted prefix changes.','Sort first four elements.')
    tmp=arr.copy(); pivot=tmp[-1]; i=0
    for j in range(n-1):
        if tmp[j]<=pivot:tmp[i],tmp[j]=tmp[j],tmp[i];i+=1
    tmp[i],tmp[-1]=tmp[-1],tmp[i]
    assert i==sum(v<=pivot for v in arr[:-1])
    dsa_nat('Lomuto partition',key,f'Lomuto partition on {arr}, pivot last, ≤ comparison, starting boundary i=0 and increment after each qualifying swap. After final pivot swap, what value is at zero-based index 0?',tmp[0],f'Pivot {pivot}, final array {tmp}, pivot index {i}; index 0 is {tmp[0]}.','Scan all elements except pivot.','Swap qualifying element with boundary then advance boundary.')
    left=sorted(arr[:n//2]);right=sorted(arr[n//2:]);i=j=cmp=0
    while i<len(left) and j<len(right):
        cmp+=1
        if left[i]<=right[j]: i+=1
        else:j+=1
    dsa_nat('Merge operation bounds',key,f'Merge sorted lists {left} and {right} with standard two-pointer merge. Number of key comparisons?',cmp,f'Stop comparing as soon as a list is exhausted; simulation uses {cmp} comparisons.','Track two pointers.','Appending leftovers needs no comparisons.')
    # Binary search with duplicates and explicit count.
    vals=sorted(rng.randrange(0,9) for _ in range(n+5)); target=vals[len(vals)//2]; lo=0;hi=len(vals)
    while lo<hi:
        mid=(lo+hi)//2
        if vals[mid]<target:lo=mid+1
        else:hi=mid
    assert lo==bisect.bisect_left(vals,target)
    dsa_nat('Binary search boundaries',key,f'Sorted array {vals}. What is the first zero-based index with value at least {target}?',lo,f'Lower bound of {target} is {lo}.','Find first qualifying element.','Move hi to mid when a[mid]≥target.',2)
    # Linear probing counts with collisions.
    m=13; keys=rng.sample(range(0,65),8); table=[None]*m; probes=0
    for x in keys:
        p=x%m;probes+=1
        while table[p] is not None:p=(p+1)%m;probes+=1
        table[p]=x
    dsa_nat('Linear probing',key,f'Initially empty table size {m}, h(k)=k mod {m}; insert {keys} in order by linear probing. Count total slot probes including each final empty slot.',probes,f'Final table {table}. Counting initial and collision probes for each key gives {probes}.','Start each key at its own hash.','Wrap around and count every inspected slot.')
    # Ordinary BST: insert then search; distinct keys.
    nodes={};root=arr[0];nodes[root]=[None,None]
    for x in arr[1:]:
        u=root
        while True:
            side=int(x>u)
            if nodes[u][side] is None:nodes[u][side]=x;nodes[x]=[None,None];break
            u=nodes[u][side]
    def treeheight(u):return -1 if u is None else 1+max(map(treeheight,nodes[u]))
    h=treeheight(root)
    dsa_nat('BST insertion and search',key,f'Insert distinct keys {arr} into empty ordinary unbalanced BST. What is height in edges?',h,f'Root {root}; left/right child mapping {nodes}. Longest downward path has {h} edges.','Insert smaller left, larger right.','Count edges not nodes.')
    def post(u):return [] if u is None else post(nodes[u][0])+post(nodes[u][1])+[u]
    ps=post(root)
    dsa_nat('Tree traversals',key,f'Insert {arr} into an empty ordinary BST. What is the third key visited in postorder?',ps[2],f'Postorder visits left, right, root: {ps}. Third key is {ps[2]}.','Construct BST.','Traverse left, then right, then root.')
    # Stack permutation simulation, generate a valid pop sequence and count peak depth.
    st=[];out=[];peak=0
    for x in range(1,n+1):
        st.append(x);peak=max(peak,len(st))
        if rng.randrange(2):out.append(st.pop())
    while st:out.append(st.pop())
    st=[];nxt=1;pmax=0
    for x in out:
        while (not st or st[-1]!=x) and nxt<=n:st.append(nxt);nxt+=1;pmax=max(pmax,len(st))
        assert st.pop()==x
    assert pmax==peak
    dsa_nat('Stack permutations',key,f'Inputs 1 through {n} pushed in order. Required pop order {out}. Push only as needed to produce next output. What is peak stack occupancy?',pmax,f'Simulate until desired output reaches top. Largest occupancy is {pmax}.','Push in increasing order until requested value is on top.','Pop immediately then continue.')
    # Connected undirected graph built from chain plus random edges, sorted neighbors.
    v=7; edges={(i,i+1) for i in range(v-1)}
    edges.update(tuple(sorted(rng.sample(range(v),2))) for _ in range(5))
    ed=sorted(edges);adj=[[] for _ in range(v)]
    for u,w in ed:adj[u].append(w);adj[w].append(u)
    for row in adj:row.sort()
    order=[];dist={0:0};q=deque([0]);parents={}
    while q:
        u=q.popleft();order.append(u)
        for w in adj[u]:
            if w not in dist:dist[w]=dist[u]+1;parents[w]=u;q.append(w)
    dsa_nat('BFS layers and tree',key,f'Undirected graph vertices 0..6, edges {ed}. BFS from 0, ascending neighbor order, mark on enqueue. What is fourth vertex dequeued?',order[3],f'BFS queue order {order}. Fourth vertex is {order[3]}.','Enqueue unseen neighbors in ascending order.','FIFO order determines processing.')
    dfs=[];seen=set()
    def visit(u):
        seen.add(u);dfs.append(u)
        for w in adj[u]:
            if w not in seen:visit(w)
    visit(0)
    dsa_nat('Depth-first search',key,f'Undirected graph vertices 0..6, edges {ed}. Recursive DFS from 0 with ascending neighbor order. What is fourth vertex discovered?',dfs[3],f'DFS discovery order {dfs}; fourth is {dfs[3]}.','Recursively follow first unseen neighbor.','Backtrack only after exhausting neighbors.')
    weights=[(u,w,rng.randrange(1,10)) for u,w in ed]; wadj=[[] for _ in range(v)]
    for u,w,c in weights:wadj[u].append((w,c));wadj[w].append((u,c))
    d=[math.inf]*v;d[0]=0;heap=[(0,0)]
    while heap:
        du,u=heapq.heappop(heap)
        if du!=d[u]:continue
        for w,c in wadj[u]:
            if du+c<d[w]:d[w]=du+c;heapq.heappush(heap,(d[w],w))
    check=[math.inf]*v;check[0]=0
    for _ in range(v-1):
        for u,w,c in weights:check[w]=min(check[w],check[u]+c);check[u]=min(check[u],check[w]+c)
    assert d==check
    dsa_nat('Dijkstra settlement',key,f'Undirected weighted graph 0..6, edges (u,v,weight) {weights}. Find shortest distance from 0 to 6.',d[6],f'Initialize d[0]=0; repeatedly settle min tentative vertex and relax. Final distance array {d}; answer {d[6]}.','Keep best tentative distance to each vertex.','Select minimum tentative then relax neighbors.')
    # DAG includes negative edges. Check with Bellman-Ford and topological relaxation.
    arcs=[(i,i+1,rng.randrange(-4,8)) for i in range(v-1)]+[(i,i+2,rng.randrange(-4,8)) for i in range(v-2)]
    dd=[math.inf]*v;dd[0]=0
    for u in range(v):
        for x,y,c in arcs:
            if x==u:dd[y]=min(dd[y],dd[x]+c)
    cc=[math.inf]*v;cc[0]=0
    for _ in range(v-1):
        for x,y,c in reversed(arcs):cc[y]=min(cc[y],cc[x]+c)
    assert dd==cc
    dsa_nat('DAG shortest path',key,f'Directed DAG 0..6, weighted arcs (u,v,w) {arcs}. Find minimum path cost from 0 to 6.',dd[6],f'Topological order 0..6. Relax outgoing edges once per vertex; distances {dd}. Answer {dd[6]}.','Negative arcs are allowed because no cycle.','Process vertices in increasing order.')

for n in [4,8,16,32,64,128]:
    k=str(n)
    dsa_nat('Merge sort exact counts',k,f'For conventional mergesort of {n} distinct elements, balanced halves and standard merge, what is the maximum number of key comparisons?',n*(n.bit_length()-1)-n+1,f'W(n)=2W(n/2)+n−1, so W({n})={n} log₂({n})−{n}+1.','Count worst comparisons at each merge.','Use n log₂n−n+1.',2)
    dsa_nat('Quick sort recursion and space',k,f'Quicksort partitions {n} distinct elements using first pivot on already ascending input; each partition compares pivot to all others once and produces extreme split. Total pivot comparisons?',n*(n-1)//2,f'Add n−1,n−2,...,1 to obtain {n*(n-1)//2}.','One nonempty subproblem of size n−1.','Triangular sum.',2)
    dsa_nat('Recurrence unrolling',k,f'T(1)=1 and T(n)=2T(n/2)+n for n a power of two. Find T({n}).',n*(n.bit_length()),f'Each of log₂n internal levels costs n; leaves cost n. Total {n*n.bit_length()}.','Work per level is n.','Include base cases.',3)
    dsa_nat('Binary tree size bounds',k,f'What is minimum possible edge-height of any binary tree containing {n+3} nodes?',(n+3).bit_length()-1,f'Find smallest h with 2^(h+1)−1 ≥ {n+3}. A complete tree achieves it.','Maximum nodes at given height.','Solve capacity inequality.',2)

# v1.4: DBMS and warehousing calculations, plus executed portable SQL queries.
import sqlite3

def dbnat(title,key,prompt,ans,sol,h1,h2,level=3):
    gen('dbms',title,'v14-'+key,prompt,ans,sol,h1,h2,level)

def closure(attrs, fds):
    out=set(attrs)
    while True:
        prev=out.copy()
        for lhs,rhs in fds:
            if set(lhs)<=out:out.update(rhs)
        if out==prev:return out

def allkeys(attrs,fds):
    keys=[]
    for n in range(len(attrs)+1):
        for t in itertools.combinations(attrs,n):
            st=set(t)
            if not any(k<=st for k in keys) and closure(st,fds)==set(attrs):keys.append(st)
    return keys

# Each dataset contains duplicates, nulls, unmatched departments and varied group sizes.
# Use SQL engine to verify every query result, with independent Python calculation.
for seed in range(1,11):
    rng=random.Random(14100+seed)
    salaries=[rng.choice([None,10,20,30,40,50,60]) for _ in range(8)]
    rows=[(i+1, rng.choice([1,1,2,3,None]), salaries[i]) for i in range(8)]
    depts=[(1,),(2,),(3,),(4,)]
    con=sqlite3.connect(':memory:')
    con.executescript('CREATE TABLE E(id INTEGER PRIMARY KEY, dept INTEGER, sal INTEGER); CREATE TABLE D(dept INTEGER PRIMARY KEY);')
    con.executemany('INSERT INTO E VALUES(?,?,?)',rows);con.executemany('INSERT INTO D VALUES(?)',depts)
    known=[s for _,d,s in rows if s is not None]; groups={d:[s for _,dd,s in rows if dd==d] for d in {r[1] for r in rows}}
    matches=lambda d:[r for r in rows if r[1]==d]
    active=lambda d:[r for r in matches(d) if r[2] is not None and r[2]>=30]
    prefix=f'Tables E(id,dept,sal) rows {rows}; D(dept) rows [1,2,3,4]. None denotes SQL NULL. '
    checks=[
      ('SQL DISTINCT aggregate','SELECT COUNT(DISTINCT sal) FROM E',len(set(known)),'Count distinct nonnull salaries.','Ignore duplicates and NULL.','Use set of known salary values.'),
      ('SQL arithmetic and NULL','SELECT COUNT(*) FROM E WHERE NOT (sal >= 30)',sum(s<30 for s in known),'NOT UNKNOWN stays UNKNOWN; count known salaries below 30.','NULL does not satisfy this predicate.','Filter salaries below 30.'),
      ('SQL grouping with NULL','SELECT COUNT(*) FROM (SELECT dept FROM E GROUP BY dept) q',len(groups),'One group per distinct dept, including one NULL group if present.','GROUP BY collects null keys together.','Count distinct groups including NULL.'),
      ('SQL HAVING and grouping granularity','SELECT COUNT(*) FROM (SELECT dept FROM E GROUP BY dept HAVING COUNT(sal)>=2) q',sum(sum(s is not None for s in v)>=2 for v in groups.values()),'Group by dept; count only known salaries per group, retain counts at least two.','Separate grouping and HAVING.','COUNT(sal) ignores NULL.'),
      ('SQL inner join multiplicity','SELECT COUNT(*) FROM E a JOIN E b ON a.dept=b.dept AND a.id<>b.id',sum(len(matches(d))*(len(matches(d))-1) for d in range(1,4)),'For each nonnull department with k employees there are k(k−1) ordered distinct pairs.','Self join pairs rows in same known department.','Exclude same id and NULL join keys.'),
      ('SQL outer join ON versus WHERE','SELECT COUNT(*) FROM D LEFT JOIN E ON D.dept=E.dept AND E.sal>=30',sum(max(1,len(active(d))) for d in range(1,5)),'For each department count matching active employees, or one padded row if none.','ON limits matches before null padding.','At least one result per D row.'),
      ('SQL outer join ON versus WHERE','SELECT COUNT(*) FROM D LEFT JOIN E ON D.dept=E.dept WHERE E.sal>=30',sum(len(active(d)) for d in range(1,5)),'WHERE removes padded and nonqualifying rows, leaving active employees in known departments.','WHERE runs after left join.','Count only TRUE salary predicates.'),
      ('SQL correlated subqueries','SELECT COUNT(*) FROM E o WHERE sal > (SELECT AVG(i.sal) FROM E i WHERE i.dept=o.dept)',sum(s is not None and d is not None and any(v is not None for v in groups[d]) and s>sum(v for v in groups[d] if v is not None)/sum(v is not None for v in groups[d]) for _,d,s in rows),'Compare each known salary with its known-department nonnull average. Null departments match no rows.','Inner query depends on outer dept.','Ignore null salaries in AVG.'),
      ('SQL EXISTS and NOT EXISTS','SELECT COUNT(*) FROM D WHERE NOT EXISTS (SELECT 1 FROM E WHERE E.dept=D.dept AND E.sal>=30)',sum(not active(d) for d in range(1,5)),'Count departments with no employee whose known salary is at least 30.','Look for absence of a qualifying row.','Departments with no employees also qualify.'),
      ('SQL NOT IN and NULL','SELECT COUNT(*) FROM D WHERE dept NOT IN (SELECT dept FROM E)',sum(d not in groups and None not in groups for d in range(1,5)),'A matching key makes NOT IN false; a nonmatch with NULL in the subquery becomes UNKNOWN.','Check whether NULL appears in subquery.','Only true predicates survive.'),
      ('SQL conditional aggregation','SELECT SUM(CASE WHEN sal>=30 THEN 2 ELSE 1 END) FROM E',sum(2 if s is not None and s>=30 else 1 for _,d,s in rows),'Each known salary at least 30 contributes 2; all others, including NULL, contribute 1.','CASE WHEN requires TRUE.','Sum row contributions.'),
      ('SQL set operators','SELECT COUNT(*) FROM (SELECT dept FROM D UNION SELECT dept FROM E) q',len(set(range(1,5))|set(groups)),'UNION removes duplicates and retains one NULL if present.','Union distinct sets of department values.','NULL counts as one result row if present.'),
      ('SQL sorting and deterministic top k','SELECT id FROM E WHERE sal IS NOT NULL ORDER BY sal DESC,id ASC LIMIT 1',min(i for i,d,s in rows if s==max(known)),'Pick maximum known salary, then the smallest id among tied rows.','First order by salary descending.','Break ties by id ascending.'),
      ('SQL aggregates and empty input','SELECT COUNT(*) FROM (SELECT MAX(sal) FROM E WHERE 1=0) q',1,'A scalar aggregate without GROUP BY produces one row even on empty input; MAX is NULL. Outer COUNT(*) counts that row.','Aggregate without GROUP BY has one result row.','COUNT(*) includes a null-valued row.'),
    ]
    for j,(title,query,expected,explanation,h1,h2) in enumerate(checks):
        actual=con.execute(query).fetchall();assert len(actual)==1 and len(actual[0])==1 and actual[0][0]==expected,(query,rows,actual,expected)
        # Constant empty-aggregate exercise only once; no repetitive identical query dataset changes.
        if j==13 and seed!=1:continue
        dbnat(title,f'sql-{seed}-{j}',prefix+'What integer is returned by this SQL query?\n\n'+query+';',expected,explanation+f' Result: {expected}.',h1,h2,3)
    con.close()

# Systematic exercises across the rest of the official syllabus.
for k in range(1,11):
    a=k+2;b=k+4;c=k%4+1
    r=a+b;s=b+c;i=k%3+1
    dbnat('Set operations',f'set-{k}',f'Union-compatible set relations R and S have {r} and {s} tuples. Their intersection has {i}. How many tuples belong to exactly one of them?',r+s-2*i,f'Symmetric difference = {r}+{s}−2×{i}={r+s-2*i}.','Remove intersection from each input.','Sum the two differences.')
    fR=[a,b,c];fS=[c,a,b];total=sum(x*y for x,y in zip(fR,fS))
    dbnat('Natural join cardinality',f'join-{k}',f'R(K,A) and S(K,B) are sets, shared K values 1,2,3 occur with frequencies {fR} and {fS} respectively. How many tuples in natural join?',total,f'Products by key: {[x*y for x,y in zip(fR,fS)]}; sum={total}.','Pair every matching row.','Multiply frequencies for each key, then sum.')
    nr=40+k*7;matches_n=nr-k;extra=2*k+3
    dbnat('Outer joins',f'outer-{k}',f'Left table has {nr} rows. Exactly {matches_n} distinct left rows have at least one match, giving {matches_n+extra} matching pairs. Left outer join row count?',nr+extra,f'{matches_n+extra} pairs plus {k} unmatched rows = {nr+extra}.','Count matched pairs, not matched left rows.','Add one padded row per unmatched left row.')
    # Relational division verified against universal quantification and algebraic formulation.
    rng=random.Random(15000+k);X=range(1,7);Y=set(range(1,5));pairs={(x,y) for x in X for y in Y if rng.random()<.72};required=set(rng.sample(sorted(Y),2+k%2));xs={x for x,y in pairs};res={x for x in xs if all((x,y) in pairs for y in required)};missing={(x,y) for x in xs for y in required}-pairs
    assert res==xs-{x for x,y in missing}
    dbnat('Relational division',f'div-{k}',f'R(X,Y)={sorted(pairs)} and S(Y)={sorted(required)} under set semantics. How many X values in R÷S?',len(res),f'X values paired with every required Y: {sorted(res)}. Count={len(res)}.','For each X check all required Y.','Any missing required pair disqualifies X.')
    # Attribute closures and exhaustive minimal-key enumeration on deterministic FD sets.
    attrs='ABCDE';rng=random.Random(16000+k);fds=[]
    while len(fds)<4:
        lhs=''.join(sorted(rng.sample(list(attrs),rng.choice([1,2]))));rhs=rng.choice([x for x in attrs if x not in lhs]);p=(lhs,rhs)
        if p not in fds:fds.append(p)
    keys=allkeys(attrs,fds);prime=set().union(*keys);start=''.join(sorted(rng.sample(list(attrs),2)));cl=closure(start,fds);fdstr=', '.join(x+'→'+y for x,y in fds)
    dbnat('Attribute closure algorithm',f'closure-{k}',f'R(A,B,C,D,E), F={{{fdstr}}}. Find number of attributes in {start}⁺.',len(cl),f'Apply dependencies until fixed point: {sorted(cl)}; size {len(cl)}.','Initialize closure with given attributes.','Apply any FD with all LHS attributes present.')
    dbnat('Candidate key search',f'keys-{k}',f'R(A,B,C,D,E), F={{{fdstr}}}. How many distinct candidate keys?',len(keys),f'Exhaustive closure and minimality test yields {sorted("".join(sorted(x)) for x in keys)}.','Find attributes absent from RHS.','Test minimal superkeys by closure.')
    dbnat('Prime and nonprime attributes',f'prime-{k}',f'For R(A,B,C,D,E) and F={{{fdstr}}}, how many nonprime attributes?',len(attrs)-len(prime),f'Candidate keys {sorted("".join(sorted(x)) for x in keys)}; prime set {sorted(prime)}; nonprime count {len(attrs)-len(prime)}.','Find all candidate keys.','Take complement of union of keys.')
    B=1024+128*k;record=47+7*k;N=500+41*k;header=24;capacity=(B-header)//record;blocks=math.ceil(N/capacity)
    dbnat('Fixed and variable length records',f'file-{k}',f'File has {N} fixed records, {record} bytes each, page {B} bytes including {header}-byte header. Unspanned, no other overhead. Minimum data pages?',blocks,f'Usable {B-header} bytes, capacity {capacity}, pages ceil({N}/{capacity})={blocks}.','Subtract header bytes first.','Floor records/page then ceil total/pages.')
    key=8+2*k;ptr=8;fan=(B+key)//(ptr+key)
    dbnat('B plus tree fanout',f'fan-{k}',f'B+ internal page {B} bytes, key {key} bytes, child pointer {ptr} bytes, no header. With p children and p−1 keys, max p?',fan,f'p×{ptr}+(p−1)×{key}≤{B}; p≤floor(({B}+{key})/({ptr}+{key}))={fan}.','One more child than separator.','Solve page capacity inequality.')
    leaf=(B-header-ptr)//(key+ptr)
    dbnat('B plus tree leaf capacity',f'leaf-{k}',f'B+ leaf page {B} bytes, header {header}, next pointer {ptr}; each entry key {key} bytes plus record pointer {ptr}. Maximum entries?',leaf,f'floor(({B}−{header}−{ptr})/({key}+{ptr}))={leaf}.','Subtract fixed overhead.','Divide remaining space by entry size.')
    f=3+k%4;L=5+k;N=1000+173*k;h=0
    while L*f**h<N:h+=1
    dbnat('B plus tree height and occupancy',f'height-{k}',f'Ideal full-capacity B+ tree with maximum internal fanout {f}, leaf capacity {L}. What is smallest edge-height h such that capacity can hold {N} records?',h,f'Find smallest h with {L}×{f}^h≥{N}: h={h}, capacity {L*f**h}.','Height counts edges from root to leaf.','Multiply leaf capacity by number of leaves.')
    x=2*k+10;lo=10;hi=30+2*k;ans=(x-lo)*2/(hi-lo)-1
    dbnat('Min max transformation',f'scale-{k}',f'Training feature range [{lo},{hi}]. Scale to [−1,1]. Transform x={x}. Round to 5 decimals.',round(ans,5),f'−1+2×({x}−{lo})/({hi}−{lo})={ans:.5f}.','Compute fractional position in original range.','Map fraction to target interval.')
    N=200+20*k;n=20+k;ans=Fraction(n,N)
    dbnat('Simple random sampling',f'sample-{k}',f'Simple random sample without replacement of size {n} from {N} distinct units. Probability a specified unit is selected? Round to 5 decimals.',round(float(ans),5),f'Inclusion probability={n}/{N}={float(ans):.5f}.','All units equally likely to be included.','Use sample fraction.')
    O=100+20*k;C=10+3*k
    dbnat('Lossless and lossy compression',f'compress-{k}',f'Original data size {O} MB, compressed size {C} MB. Percentage storage saved? Round to 3 decimals.',round(100*(O-C)/O,3),f'100×({O}−{C})/{O}={100*(O-C)/O:.3f}%.','Savings relative to original.','Multiply fraction saved by 100.')
    d=[2+k%4,3+k%3,4+k%5,2+k%2];cells=math.prod(v+1 for v in d)
    dbnat('Cube cell counts and cuboids',f'cube-{k}',f'Four dimensions have detail cardinalities {d}. Each dimension also has an ALL member; assume all cells materialized. How many possible cells across all cuboids?',cells,f'Product of (detail cardinality+1) = {math.prod(v+1 for v in d)}.','Include ALL independently per dimension.','Multiply augmented cardinalities.')
    n1=3+k;n2=5+2*k;m1=20+k;m2=30+2*k;mean=(n1*m1+n2*m2)/(n1+n2)
    dbnat('Weighted means and variance rollup',f'mean-{k}',f'Two disjoint groups sizes {n1},{n2}, means {m1},{m2}. Overall mean? Round to 4 decimals.',round(mean,4),f'({n1}×{m1}+{n2}×{m2})/({n1}+{n2})={mean:.4f}.','Recover subgroup sums.','Divide total by total count.')
    v1=k+2;v2=2*k+1;var=(n1*(v1+m1*m1)+n2*(v2+m2*m2))/(n1+n2)-mean*mean
    dbnat('Weighted means and variance rollup',f'var-{k}',f'Groups sizes {n1},{n2}, means {m1},{m2}, population variances {v1},{v2}. Combined population variance? Round to 4 decimals.',round(var,4),f'Combined mean {mean:.6f}; E[X²] is weighted mean of group variance+mean². Subtract global mean²: {var:.4f}.','Use total second moment.','Subtract square of overall mean.')

# v1.5: General Aptitude. Calculated exercises; stable variant identifiers.
from fractions import Fraction
from html import escape as html_escape

def ga(title,key,prompt,ans,sol,h1,h2,level=2):
    gen('aptitude',title,'ga15-'+key,prompt,ans,sol,h1,h2,level)
def gam(title,key,prompt,opts,sol,h1,h2,level=2):
    add(lookup['aptitude',title],'ga15-'+key,level,'MCQ',prompt,[opts[0]],sol,[h1,h2],opts)
for k in range(1,9):
    a=k+2;b=k+5;u=3*k+10;v=2*k+15
    ga('Ratio chaining',f'ratio-{k}',f'A:B={a}:{b}, B:C={u}:{v}. If B={b*u}, what is A+C?',a*u+b*v,f'A={a*u}, C={b*v}; sum={a*u+b*v}.','Match the middle quantity.','Scale first ratio by u and second by b.')
    cost=100*(k+2);m=10+5*k;d=5+2*k;sp=Fraction(cost*(100+m)*(100-d),10000);profit=(sp-cost)*100/cost
    ga('Profit loss and discount',f'mark-{k}',f'A shop marks an item {m}% above cost, then discounts the marked price by {d}%. Find signed profit percentage (negative if loss).',float(profit),f'Price/cost=({100+m}/100)×({100-d}/100). Profit={float(profit):g}%.','Markup and discount use different bases.','Multiply the two factors, then subtract one.',3)
    p=1000*(k+1);r=5+k;final=Fraction(p*(100+r)**2,10000);si=Fraction(2*p*r,100)
    ga('Simple and compound growth',f'interest-{k}',f'Principal {p}, annual rate {r}%. How much more interest does annual compounding earn than simple interest over two years?',float(final-p-si),f'Extra=P(r/100)²={float(final-p-si):g}.','Compare amounts after two periods.','Subtract P(1+2r) from P(1+r)².')
    l=2*k+3;h=3*k+7;c1=10+k;c2=40+k;conc=Fraction(l*c1+h*c2,l+h)
    ga('Weighted mixtures',f'mix-{k}',f'Mix {l} L of {c1}% solution and {h} L of {c2}% solution, with additive volumes. Concentration in percent? Round to 4 decimals.',round(float(conc),4),f'Weighted mean=({l}×{c1}+{h}×{c2})/{l+h}={float(conc):.4f}%.','Track solute quantities.','Divide total solute by total volume.')
    x=12+3*k;y=20+4*k;z=30+5*k;dist=math.lcm(x,y,z);avg=Fraction(3*dist,dist//x+dist//y+dist//z)
    ga('Average speed and relative motion',f'speed-{k}',f'A traveler covers three equal-distance legs at {x}, {y}, {z} km/h. Average speed in km/h? Round to 4 decimals.',round(float(avg),4),f'3/(1/{x}+1/{y}+1/{z})={float(avg):.4f}.','Assume equal distances of one unit.','Divide total distance by sum of travel times.',3)
    x=k+4;y=k+8;z=2*x*y;t=1/(Fraction(1,x)+Fraction(1,y)-Fraction(1,z))
    ga('Combined work and pipes',f'pipe-{k}',f'Two pipes fill a tank separately in {x} and {y} hours. A drain empties it in {z} hours. All open from empty. Fill time in hours? Round to 4 decimals.',round(float(t),4),f'T=1/(1/{x}+1/{y}−1/{z})={float(t):.4f}.','Assign negative rate to drain.','Invert net rate.',3)
    base=k+2;exponent=17+3*k;mod=5+k
    ga('Divisibility and remainders',f'mod-{k}',f'Find remainder when {base}^{exponent} is divided by {mod}.',pow(base,exponent,mod),f'Modular exponentiation yields {pow(base,exponent,mod)}.','Reduce intermediate products modulo divisor.','Look for repeating powers.')
    x=6*(k+1);y=8*(k+2);g=math.gcd(x,y);lcm=math.lcm(x,y)
    ga('GCD and LCM',f'cycle-{k}',f'Two alarms ring every {x} and {y} minutes. They ring together at time zero. How many minutes until the next simultaneous ring?',lcm,f'LCM={x}×{y}/{g}={lcm}.','Common multiples represent simultaneous rings.','Find smallest positive common multiple.')
    b=2+k%3;p=k+3;q=k+1
    ga('Logarithmic equations',f'log-{k}',f'For positive x, log base {b} of x plus log base {b} of {b**q} equals {p+q}. Find x.',b**p,f'log base {b} of x={p}; x={b}^({p})={b**p}.','Simplify the known logarithm.','Exponentiate using the common base.')
    a=k+1;d=2*k+1;n=k+8;s=n*(2*a+(n-1)*d)//2
    ga('Arithmetic progression',f'ap-{k}',f'An AP starts at {a} with difference {d}. Sum of its first {n} terms?',s,f'S={n}(2×{a}+{n-1}×{d})/2={s}.','Constant difference.','Average first and last, multiply by n.')
    a=k+3;r=2+k%3;n=4+k%4;s=a*(r**n-1)//(r-1)
    ga('Geometric progression',f'gp-{k}',f'A GP starts at {a}, ratio {r}. Sum of first {n} terms?',s,f'{a}({r}^{n}−1)/({r}−1)={s}.','Constant multiplicative ratio.','Use finite geometric sum.')
    n=3+k;ans=sum(i*i+2*i for i in range(1,n+1))
    ga('Standard finite sums',f'sum-{k}',f'Compute Σ(k²+2k) for k=1 through {n}.',ans,f'Σk²+2Σk={n*(n+1)*(2*n+1)//6}+{n*(n+1)}={ans}.','Split the sum.','Use closed forms for first powers and squares.')
    n=k+6;r=2+k%3;ans=math.comb(n-2,r-1)*2
    ga('Selections and combinations',f'committee-{k}',f'Choose {r} people from {n} distinct people including A and B. Exactly one of A,B must be chosen. How many committees?',ans,f'Choose one of A,B in 2 ways and {r-1} of remaining {n-2}: 2C({n-2},{r-1})={ans}.','Split distinguished pair from other people.','Choose exactly one, then fill remaining places.',3)
    n=k+4;r=2+k%3;ans=math.perm(n,r)-math.perm(n-1,r)
    ga('Arrangements and permutations',f'roles-{k}',f'Assign {r} distinct roles to different people from {n} candidates. A specified candidate must receive one role. Number of assignments?',ans,f'All assignments P({n},{r}) minus those excluding candidate P({n-1},{r})={ans}.','Count complement with candidate excluded.','Subtract ordered assignments.')
    n=k+3;ans=math.factorial(n+3)//(math.factorial(n)*math.factorial(2))
    ga('Repeated objects and circular arrangements',f'repeat-{k}',f'How many distinct strings contain {n} identical As, two identical Bs and one C, using all letters?',ans,f'({n+3})!/({n}!×2!)={ans}.','Treat equal letters as indistinguishable.','Divide total factorial by repeat factorials.')
    n=k+3;ans=3**n-2**n
    ga('Complement counting',f'code-{k}',f'How many length-{n} strings over A,B,C contain at least one C? Repetitions allowed.',ans,f'3^{n}−2^{n}={ans}.','Count strings excluding C.','Subtract from all strings.')
    a=k+2;b=2*a;h=3*k+5
    ga('Triangles and similarity',f'sim-{k}',f'Two similar triangles have corresponding side lengths {a} and {b}. The smaller area is {h}. Larger area?',4*h,f'Area ratio=({b}/{a})²=4; area={4*h}.','Length ratio is 2.','Square the scale factor.')
    n=5+k;ans=(n-2)*180
    ga('Polygons and quadrilaterals',f'poly-{k}',f'Find sum of interior angles in degrees of a simple convex {n}-sided polygon.',ans,f'({n}−2)×180={ans}.','Triangulate from one vertex.','There are n−2 triangles.')
    r=k+2;h=k+6;ans=r*r*h//1
    ga('Surface area and volume',f'cyl-{k}',f'A cylinder has radius {r} and height {h}. Find volume divided by π.',ans,f'r²h={r}²×{h}={ans}.','Volume is base area times height.','Cancel π.')
    a=k+2;b=k+5;w=k+1;ans=a*b-w*w
    ga('Composite shapes and perimeter',f'cut-{k}',f'A rectangular plate {a} by {b} has a square hole of side {w} fully inside. Remaining area?',ans,f'{a}×{b}−{w}²={ans}.','Subtract cutout from outer area.','Use rectangle and square areas.')
    vals=[k,2*k+1,3*k,4*k+2,6*k];mean=Fraction(sum(vals),len(vals));new=mean+2;missing=new*6-sum(vals)
    ga('Mean median mode and spread',f'missing-{k}',f'Five observations {vals} have mean {float(mean):g}. A sixth observation increases the mean by 2. Find the sixth observation.',float(missing),f'New total=6×{float(new):g}; old total={sum(vals)}; missing={float(missing):g}.','Recover total sums from means.','Subtract original total from new total.')
    vals=[k,k+2,k+4,k+6];mu=Fraction(sum(vals),4);var=sum((Fraction(v)-mu)**2 for v in vals)/4;scale=k+1
    ga('Variance and linear scaling',f'var-{k}',f'Population values {vals}. Each value is multiplied by {scale}, then 7 is added. Find new population variance.',float(var*scale**2),f'Original variance={var}; new={var}×{scale}²={var*scale**2}.','A shift does not affect variance.','Scale variance by square of multiplier.')
    r=k+3;b=k+5;ans=Fraction(r*(r-1),(r+b)*(r+b-1))
    ga('Sampling without replacement',f'balls-{k}',f'Bag contains {r} red and {b} blue balls. Two drawn uniformly without replacement. Probability both red? Round to 5 decimals.',round(float(ans),5),f'{r}/{r+b}×{r-1}/{r+b-1}={float(ans):.5f}.','Second draw has fewer red balls and fewer total balls.','Multiply conditional probabilities.')
    n=k+2;ans=1-Fraction(5,6)**n
    ga('Basic probability and complements',f'dice-{k}',f'A fair die is rolled independently {n} times. Probability at least one six? Round to 5 decimals.',round(float(ans),5),f'1−(5/6)^{n}={float(ans):.5f}.','Complement is no sixes.','Multiply failure probabilities, subtract from one.')
    n=k+4;a=k%3+1;b=2*k+1;seq=[a*i*i+b*i+1 for i in range(1,6)];ans=a*36+b*6+1
    ga('Numerical differences and alternating rules',f'quad-{k}',f'Sequence {seq} has constant second differences. Find next term.',ans,f'Last first difference={seq[-1]-seq[-2]}; second difference={2*a}; next term={ans}.','List adjacent differences.','Add constant second difference to last first difference.')
    n=4+k;labels=list(range(n));count=sum(1 for p in itertools.permutations(labels[:min(n,7)]) if p.index(0)<p.index(1) and abs(p.index(2)-p.index(3))==1) if n<=7 else math.factorial(n-1)
    # Ordered A before B and unordered adjacent C,D: half of 2(n−1)!.
    ans=math.factorial(n-1)
    if n<=7: assert count==ans
    ga('Seating and arrangement constraints',f'seat-{k}',f'{n} distinct people including A,B,C,D sit in a row. A is somewhere left of B; C and D must be adjacent in either order. Number of arrangements?',ans,f'CD block gives 2×({n}−1)! orders; A-before-B halves them, yielding {ans}.','Treat C,D as one block.','Symmetry swaps A and B in exactly half of valid orders.',3)
    N=50+5*k;a=20+k;b=22+2*k;overlap=7+k
    ga('Set inclusion exclusion',f'exact-{k}',f'Among {N} people, {a} know A, {b} know B, {overlap} know both. How many know exactly one?',a+b-2*overlap,f'({a}−{overlap})+({b}−{overlap})={a+b-2*overlap}.','Exactly one excludes overlap from both sets.','Subtract twice the intersection.')
    x=3*k;y=4*k
    ga('Direction and displacement reasoning',f'dir-{k}',f'Walk {x+2} m east, then {y} m north, then 2 m west. Straight-line distance to start?',5*k,f'Net east={x}, north={y}, distance=√({x}²+{y}²)={5*k}.','Track signed movements.','Apply Pythagoras to net displacement.')
    x=k+2;y=2*k+1;a=3-k;b=4+k
    ga('Composed transformations',f'trans-{k}',f'Point ({x},{y}) is reflected in y-axis, rotated 90° clockwise about origin, then translated by ({a},{b}). Final y coordinate?',x+b,f'Reflect (−{x},{y}), rotate ({y},{x}), translate to ({y+a},{x+b}).','Apply operations in stated order.','Clockwise maps (u,v) to (v,−u).',3)
    n=k+3
    ga('Painted cubes and block counting',f'paint-{k}',f'A cube of side {n} unit lengths is painted on every outside face, then cut into unit cubes. How many have at least one painted face?',n**3-(n-2)**3,f'Total {n**3} minus interior {(n-2)**3}={n**3-(n-2)**3}.','Interior cubes have no paint.','Subtract (n−2)³ from n³.')
    a=k+2;b=k+5
    ga('Assembling unit tiles',f'tile-{k}',f'A rectangle of unit cells is {2*a} by {b}. Remove a 2-by-2 corner square. How many 1-by-2 dominoes exactly tile the remainder?',a*b-2,f'Area={2*a*b-4}; dominoes={a*b-2}. Tiling exists by pairing cells along the even dimension outside the removed corner.','Count remaining cells.','Each domino covers two; the cut removes two vertical dominoes.')

# Original diagrams; all coordinates and values are generated from the same inputs as answers.
FIGDIR=ROOT/'data'/'ga-figures';FIGDIR.mkdir(exist_ok=True)
def fig(key,body,alt,w=480,h=260):
    assert questions[-1]['subject']=='aptitude'
    path=FIGDIR/(key+'.svg')
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><title>{html_escape(alt)}</title><rect width="100%" height="100%" fill="#fff"/><g font-family="Arial,sans-serif" font-size="13" fill="#172033">{body}</g></svg>')
    questions[-1]['figure']='data/ga-figures/'+path.name
    questions[-1]['figureAlt']=alt

def txt(x,y,s,anchor='middle',size=13):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}">{html_escape(str(s))}</text>'
def line(x1,y1,x2,y2,stroke='#334155',extra=''):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="2" {extra}/>'
def rect(x,y,w,h,fill='#60a5fa',stroke='#334155'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
for k in range(1,5):
    vals=[20+5*k,40+5*k,30+10*k,15+5*k];target=Fraction(vals[2]*100,sum(vals));body=txt(240,22,'Quarterly output (units)',size=15)+line(55,215,440,215)+line(55,215,55,42)
    for t in range(0,81,20):
        y=215-2*t;body+=txt(47,y+4,t,'end')+line(55,y,440,y,'#e2e8f0')
    for j,v in enumerate(vals):
        x=83+90*j;body+=rect(x,215-2*v,48,2*v)+txt(x+24,209-2*v,v)+txt(x+24,237,'Q'+str(j+1))
    ga('Bar and line graph interpretation',f'bar-{k}',f'Use bar chart {k} of quarterly output. What percentage of annual output was produced in Q3? Round to 3 decimals.',round(float(target),3),f'Q3={vals[2]}, annual total={sum(vals)}; percentage={float(target):.3f}.','Add all four quarterly values.','Divide the third quarter by the annual total.',3)
    fig(f'bar-{k}',body,'Bar chart: '+', '.join(f'Q{i+1}={v} units' for i,v in enumerate(vals)))
    # Pie slices with integer degrees and independently derived totals.
    angles=[60+15*k,120-15*k,90,90];labels='ABCD';total=720+72*k;answer=Fraction(total*angles[0],360);theta=-math.pi/2;body=txt(240,20,'Share of annual expenditure',size=15)
    colors=['#93c5fd','#fde68a','#a7f3d0','#ddd6fe']
    for j,a in enumerate(angles):
        end=theta+math.radians(a);x1=165+95*math.cos(theta);y1=140+95*math.sin(theta);x2=165+95*math.cos(end);y2=140+95*math.sin(end);mid=(theta+end)/2
        body+=f'<path d="M165,140 L{x1:.3f},{y1:.3f} A95,95 0 {int(a>180)} 1 {x2:.3f},{y2:.3f} Z" fill="{colors[j]}" stroke="#334155"/>'+txt(165+60*math.cos(mid),144+60*math.sin(mid),labels[j])+rect(300,64+39*j,16,16,colors[j])+txt(325,77+39*j,f'{labels[j]}: {a}°','start');theta=end
    ga('Pie chart angles and shares',f'pie-{k}',f'Total annual expenditure is {total} units. Use the pie chart to find expenditure for category A.',float(answer),f'A angle={angles[0]}°; expenditure={total}×{angles[0]}/360={float(answer):g}.','Read A sector angle.','Multiply total by fraction of full circle.')
    fig(f'pie-{k}',body,'Pie chart sectors: '+', '.join(f'{l}={a} degrees' for l,a in zip(labels,angles)))
    # Line chart with labeled points and slope.
    vals=[10+5*k,20+5*k,15+5*k,35+5*k];body=txt(240,20,'Tank level over time',size=15)+line(58,220,440,220)+line(58,220,58,35)+txt(18,35,'L')+txt(440,247,'hours')
    for t in range(0,61,10):body+=txt(50,224-3*t,t,'end')+line(58,220-3*t,435,220-3*t,'#e2e8f0')
    points=[(85+100*j,220-3*v) for j,v in enumerate(vals)]
    for j,((x,y),v) in enumerate(zip(points,vals)):
        if j:body+=line(*points[j-1],x,y,'#2563eb')
        body+=f'<circle cx="{x}" cy="{y}" r="4" fill="#2563eb"/>'+txt(x,y-10,v)+txt(x,239,2*j)
    ga('Bar and line graph interpretation',f'line-{k}',f'From line graph {k}, find the signed percentage change in tank level from hour 2 to hour 4. Round to 3 decimals.',round(100*(vals[2]-vals[1])/vals[1],3),f'From {vals[1]} to {vals[2]}; 100×({vals[2]}−{vals[1]})/{vals[1]}={100*(vals[2]-vals[1])/vals[1]:.3f}%.','Read levels at the two times.','Use hour 2 as baseline.')
    fig(f'line-{k}',body,'Line graph: '+', '.join(f'hour {2*i}: {v} L' for i,v in enumerate(vals)))
    # Schematic map, distances given by edge labels, not to scale.
    coords={'A':(70,130),'B':(235,55),'C':(235,205),'D':(410,130)};edges=[('A','B',3+k),('B','D',5+k),('A','C',2+k),('C','D',8+k),('B','C',1+k)]
    body=txt(240,20,'Road network — schematic, km',size=15)
    for a,b,w in edges:
        x,y=coords[a];u,v=coords[b];body+=line(x,y,u,v,'#64748b')+f'<rect x="{(x+u)/2-15}" y="{(y+v)/2-11}" width="30" height="22" fill="white"/>'+txt((x+u)/2,(y+v)/2+4,w)
    for name,(x,y) in coords.items():body+=f'<circle cx="{x}" cy="{y}" r="15" fill="#dbeafe" stroke="#334155"/>'+txt(x,y+4,name)
    routes=[(3+k)+(5+k),(2+k)+(8+k),(2+k)+(1+k)+(5+k),(3+k)+(1+k)+(8+k)]
    ga('Map scale and routes',f'map-{k}',f'In map {k}, all roads are bidirectional. Find minimum road distance from A to D (km) using only the drawn roads.',min(routes),f'Four simple paths have lengths {routes}; minimum={min(routes)} km. Positive weights mean loops cannot help.','Enumerate possible simple routes.','Compare A-B-D, A-C-D and both cross routes.',3)
    fig(f'map-{k}',body,'Undirected road map: '+', '.join(f'{a}-{b} {w} km' for a,b,w in edges))
    # Isometric-like block height plot (3D represented by projected vertical columns).
    heights=[k+1,k+3,k+2,k+4];body=txt(240,22,'Four unit-square columns (height in unit cubes)',size=15)
    for i,z in enumerate(heights):
        x=65+i*100;y=224;w=48;depth=14;H=z*20
        body+=rect(x,y-H,w,H,'#93c5fd')+f'<polygon points="{x},{y-H} {x+depth},{y-H-depth} {x+w+depth},{y-H-depth} {x+w},{y-H}" fill="#dbeafe" stroke="#334155"/><polygon points="{x+w},{y-H} {x+w+depth},{y-H-depth} {x+w+depth},{y-depth} {x+w},{y}" fill="#60a5fa" stroke="#334155"/>'
        for t in range(1,z):body+=line(x,y-t*20,x+w,y-t*20,'#64748b')
        body+=txt(x+w/2,y-H-20,z)+txt(x+w/2,244,'ABCD'[i])
    ga('Orthographic views and stacks',f'3d-{k}',f'3D plot {k} shows four solid columns of unit cubes, each with a unit-square base. How many cubes remain after removing the top cube from every column?',sum(heights)-4,f'Initial total={sum(heights)}; remove 4, remaining={sum(heights)-4}.','Sum labeled column heights.','Subtract one per nonempty column.')
    fig(f'3d-{k}',body,'Projected 3D columns: '+', '.join(f'{l} height {z}' for l,z in zip('ABCD',heights)))
    # Rotation of a marked grid cell in a fixed square grid.
    n=5+k;x=1+k%2;y=n-2;newx=n-1-y;newy=x;body=txt(240,22,f'{n} × {n} grid; row 1 at top, column 1 at left',size=15);step=25;ox=(480-n*step)/2;oy=42
    for r in range(n):
        for c in range(n):body+=rect(ox+c*step,oy+r*step,step,step,'#60a5fa' if (c,r)==(x,y) else '#f8fafc')
    for c in range(n):body+=txt(ox+c*step+step/2,oy-7,c+1,size=10)
    for r in range(n):body+=txt(ox-7,oy+r*step+step/2+4,r+1,'end',10)
    ga('Planar rotation',f'gridrot-{k}',f'In grid {k}, rotate the entire square grid 90° clockwise about its center. What is the marked cell’s new row number (top row is 1)?',newy+1,f'Original row {y+1}, column {x+1}. Clockwise rotation maps (row,column)→(column,n+1−row), so new row={newy+1}.','Track the marked cell, not the entire grid.','Clockwise rotation maps row to original column.')
    fig(f'gridrot-{k}',body,f'{n} by {n} grid; marked cell row {y+1}, column {x+1}.',480,oy+n*step+12)
    # Paper folding from right half to left and upper half to lower, punch on bottom-left quadrant.
    n=2*(k+3);a=k;b=k+1;body=txt(240,20,'Fold right half left, then upper half down',size=15);sz=180;ox=150;oy=38;scale=sz/n;body+=rect(ox,oy,sz,sz,'#f8fafc')+rect(ox,oy+sz/2,sz/2,sz/2,'#dbeafe')+line(ox+sz/2,oy,ox+sz/2,oy+sz,'#64748b','stroke-dasharray="5 4"')+line(ox,oy+sz/2,ox+sz,oy+sz/2,'#64748b','stroke-dasharray="5 4"')
    # x measured right from left edge, y up from bottom; point lies strictly in bottom-left quadrant.
    px=ox+a*scale;py=oy+sz-b*scale;body+=f'<circle cx="{px}" cy="{py}" r="5" fill="#dc2626"/>'+txt(ox+sz/2,oy+sz+23,f'Square side {n}; hole at ({a}, {b})')+txt(ox,oy+sz+11,'(0,0)','end',10)
    points={(a,b),(n-a,b),(a,n-b),(n-a,n-b)};assert len(points)==4
    # Distances between holes on the same horizontal line.
    ga('Paper folding reflection',f'fold-{k}',f'A square sheet of side {n} is folded along its vertical and horizontal midlines as shown. Punch through all layers at marked position ({a},{b}), coordinates measured from bottom-left of original sheet. After unfolding, what is the horizontal separation between the two holes on the bottom row?',n-2*a,f'Holes at {sorted(points)}. Bottom pair x coordinates {a} and {n-a}; separation={n-2*a}.','Reflect the hole across the midlines.','Subtract the two x coordinates.',3)
    fig(f'fold-{k}',body,f'Square side {n}, folds x={n//2} and y={n//2}; hole ({a},{b}) in bottom-left quarter.')
    # Perimeter of an explicitly drawn assembly (rectangular L with removed corner).
    w=5+k;h=4+k;cutw=2;cuth=2;step=24;ox=70;oy=42;body=txt(240,22,'Unit-square tile assembly',size=15)
    cells={(c,r) for r in range(h) for c in range(w) if not (c>=w-cutw and r<cuth)}
    for c,r in sorted(cells):body+=rect(ox+c*step,oy+r*step,step,step,'#bfdbfe')
    per=sum((c+dx,r+dy) not in cells for c,r in cells for dx,dy in [(0,1),(0,-1),(1,0),(-1,0)])
    ga('Composite shapes and perimeter',f'assembly-{k}',f'Find the outer perimeter of edge-connected figure {k} in unit lengths. The square cells have side length one.',per,f'Counting exposed unit edges gives {per}. Removing a corner rectangle replaces its two outer edges by equal total inner edges, preserving rectangle perimeter 2({w}+{h}).','Count exposed edges, not internal shared edges.','A corner notch replaces equal lengths of boundary.',3)
    fig(f'assembly-{k}',body,f'{w} columns by {h} rows of cells, with the top-right 2 by 2 corner missing.',480,oy+h*step+16)
# Two-dimensional grouping and cube-net exercises (original figures).
for k in range(1,5):
    grid=[(0,0),(1,0),(1,1),(3,0),(3,1),(5,2),(5,3),(6,3)] + ([(2,1)] if k%2 else []) + ([(4,2),(4,1)] if k>=3 else [])
    cells=set(grid);left=set(cells);components=0
    while left:
        components+=1;stack=[left.pop()]
        while stack:
            x,y=stack.pop()
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nxt=(x+dx,y+dy)
                if nxt in left:left.remove(nxt);stack.append(nxt)
    body=txt(240,22,'Group cells by shared edges',size=15)
    for x,y in sorted(cells):body+=rect(98+x*40,50+y*40,40,40,'#93c5fd')
    ga('Grouping and grid patterns',f'groups-{k}',f'How many edge-connected groups of blue cells appear in figure {k}? Corner contact alone does not connect cells.',components,f'An edge-adjacency flood fill gives {components} components.','Trace only side-sharing neighbors.','Count separate connected groups.')
    fig(f'groups-{k}',body,'Marked cells (column,row, zero-based): '+str(sorted(cells)))
    # Cross net: four horizontal faces, one above and one below second face. Opposite pairs first/third, second/fourth, upper/lower.
    positions=[(0,1),(1,1),(2,1),(3,1),(1,0),(1,2)];labels=list('ABCDEF');labels=labels[k:]+labels[:k];pairs={0:2,2:0,1:3,3:1,4:5,5:4};target=(k+1)%6;correct=labels[pairs[target]];opts=[correct]+[l for i,l in enumerate(labels) if i not in (target,pairs[target])][:3]
    body=txt(240,22,'Fold this net into a cube',size=15)
    for (x,y),label in zip(positions,labels):body+=rect(112+64*x,38+64*y,64,64,'#dbeafe')+txt(144+64*x,76+64*y,label,size=19)
    gam('Cube nets and opposite faces',f'net-{k}',f'Fold the shown net into a cube. Which face is opposite face {labels[target]} in net {k}?',opts,f'Four faces in the strip wrap around as side faces. Strip positions 1 and 3 are opposite; 2 and 4 are opposite; upper and lower faces are opposite. Thus {correct}.','Visualize the four-face strip wrapping around the cube.','Top and bottom flaps fold to opposite faces.',3)
    fig(f'net-{k}',body,f'Four faces in horizontal row: {labels[:4]}; face {labels[4]} directly above second; face {labels[5]} directly below second.')

# Additional independent multi-select conceptual checks and visual plots/tables.
for title,key,prompt,correct,wrong,sol,h1,h2 in [
('Percentage base and points','pct-msq','A positive quantity rises by 20%, then falls by 20%. Select all true statements.',['Final value is 96% of initial value','Net change is a 4% decrease'],['Final value equals initial value','Net change is a 4% increase'],'1.2×0.8=0.96; net change −4%.','Use changing percentage bases.','Multiply factors.'),
('Direct and inverse proportion','prop-msq','For positive x, suppose y=12/x and z=3x. Select true statements.',['xy is constant','Doubling x halves y','Doubling x doubles z'],['y/z is constant'],'xy=12, z/x=3; y/z=4/x².','Check products and ratios.','Substitute 2x.'),
('Exponent rules','exp-msq','For positive a,b, select identities that hold for every a,b.',['(ab)³=a³b³','a⁻²=1/a²'],['(a+b)²=a²+b²','(a²)³=a⁵'],'Expand products and powers; sum square has cross term; nested power multiplies exponents.','Use product and power laws.','Test a=b=2 for questionable statements.'),
('Selections and combinations','comb-msq','For integers n≥3 and 1≤r<n, select universally true statements.',['C(n,r)=C(n,n−r)','P(n,r)=r! C(n,r)'],['C(n,r)=C(n,r+1) always','C(n,r)=n^r'],'Complement subsets and order each chosen set; adjacent binomial coefficients are not always equal.','Consider order and complements.','Test n=5,r=1.'),
('Mean median mode and spread','stat-msq','Add 10 to every value of a nonempty finite dataset. Select all guaranteed results.',['Mean increases by 10','Median increases by 10','Range remains unchanged'],['Variance increases by 10'],'Translation shifts location measures, not spread.','Sort order is unchanged.','Subtract transformed min from max.'),
('Basic probability and complements','prob-msq','Select all statements guaranteed for any events A and B.',['P(A∩B)≤P(A)','P(A∪B)≥P(B)','P(Aᶜ)=1−P(A)'],['P(A∩B)=P(A)P(B)'],'Subset monotonicity and complements always hold; product needs independence or equivalent equality.','Use containment of intersection and union.','Independence is not given.'),
('Reflection and symmetry','mirror-msq','Reflect a planar figure across the y-axis. Which quantities are always preserved?',['Area','Distances between points','Angle magnitudes'],['Sign of every nonzero x coordinate'],'Reflection is an isometry, but x changes sign.','A mirror changes orientation, not size.','Map (x,y) to (−x,y).'),
('Uniform scaling','scale-msq','A solid is uniformly scaled by factor 2 about a fixed point. Select true statements.',['Surface area multiplies by 4','Volume multiplies by 8','All pairwise distances multiply by 2'],['Angles double'],'Length, area and volume scale with powers 1,2,3; angle magnitudes remain unchanged.','Count dimensions.','Angle depends on relative geometry.'),
('Cube nets and opposite faces','cube-msq','For any ordinary cube, select true statements.',['There are 12 edges','Each face has four edge-adjacent faces','There are three pairs of opposite faces'],['Two opposite faces share an edge'],'Cube has six faces, eight vertices and 12 edges. Opposite faces are disjoint.','Visualize a standard die.','Count neighboring faces.'),
('Necessary and sufficient conditions','logic-msq','Every accepted application is complete. Some complete applications are rejected. Select guaranteed conclusions.',['Completeness is necessary for acceptance','Completeness is not sufficient for acceptance'],['Acceptance is necessary for completeness','All rejected applications are incomplete'],'Accepted⊆complete; some complete are rejected.','Identify implication direction.','Use counterexample to sufficiency.'),
]:
    add(lookup['aptitude',title],'ga15-'+key,3,'MSQ',prompt,correct,sol,[h1,h2],correct+wrong)
for k in range(1,5):
    # Scatter plot: coordinates are visible on labeled lattice; slope between specified points.
    pts=[(1,k+1),(3,k+3),(5,k+2),(7,k+5)];body=txt(240,20,'Scatter plot of four observations',size=15);ox=75;oy=230;dx=45;dy=18
    for v in range(0,10):body+=txt(ox-9,oy-v*dy+4,v,'end',11)+line(ox,oy-v*dy,ox+7*dx,oy-v*dy,'#e2e8f0')
    for v in range(0,8):body+=txt(ox+v*dx,oy+17,v,size=11)+line(ox+v*dx,oy,ox+v*dx,oy-9*dy,'#e2e8f0')
    body+=line(ox,oy,ox+7*dx,oy)+line(ox,oy,ox,oy-9*dy)+txt(420,247,'x')+txt(49,49,'y')
    for (x,y),l in zip(pts,'ABCD'):body+=f'<circle cx="{ox+x*dx}" cy="{oy-y*dy}" r="5" fill="#2563eb"/>'+txt(ox+x*dx+8,oy-y*dy-8,l,'start')
    ga('Coordinate plots and contours',f'scatter-{k}',f'In scatter plot {k}, find squared Euclidean distance between points A and D.',(pts[3][0]-pts[0][0])**2+(pts[3][1]-pts[0][1])**2,f'A={pts[0]}, D={pts[3]}; squared distance=6²+4²=52.','Read both coordinates from the axes.','Square and add coordinate differences.')
    fig(f'scatter-{k}',body,'Scatter plot: '+', '.join(f'{l}={p}' for l,p in zip('ABCD',pts)))
    # Tabular data, no interpretation of unstated missing values.
    attempts=[20+5*k,30+10*k,40+5*k];passed=[10+3*k,20+2*k,30+k];body=txt(240,22,'Examination outcomes',size=15);xs=[55,175,295];ww=120;hh=38
    for i,row in enumerate([['Centre','Appeared','Passed']]+[[l,a,p] for l,a,p in zip('ABC',attempts,passed)]):
        for j,val in enumerate(row):body+=rect(xs[j],48+hh*i,ww,hh,'#dbeafe' if i==0 else '#f8fafc')+txt(xs[j]+ww/2,72+hh*i,val)
    ans=100*sum(passed)/sum(attempts)
    ga('Tabular weighted aggregation',f'table-{k}',f'Use table {k}. What percentage of all candidates who appeared at the three centres passed? Round to 3 decimals.',round(ans,3),f'Total passed={sum(passed)}, appeared={sum(attempts)}; overall rate={ans:.3f}%.','Sum the numerators and denominators.','Divide combined totals, not the mean of centre percentages.')
    fig(f'table-{k}',body,'Table (centre, appeared, passed): '+str(list(zip('ABC',attempts,passed))),480,225)
    # Visual paper cutting: semicircle along crease; circle radius r, answer area/π.
    r=k+1;body=txt(240,22,'Folded sheet — semicircular cut at crease',size=15)+rect(120,42,240,180,'#dbeafe')+line(120,42,120,222,'#334155','stroke-dasharray="6 3"');R=12*r;cy=132
    body+=f'<path d="M120,{cy-R} A{R},{R} 0 0 1 120,{cy+R} Z" fill="white" stroke="#dc2626" stroke-width="2"/>'+line(120,cy,120+R,cy,'#dc2626')+txt(125+R,cy-8,f'r={r}','start')+txt(112,238,'crease','end')
    ga('Paper cuts and boundary cases',f'cutout-{k}',f'Fold once in half and cut the shown semicircle of radius {r}, with its diameter on the fold crease, through both layers. Unfold. What is total removed area divided by π?',r*r,f'Two mirrored semicircles form one circle of radius {r}; removed area/π={r*r}.','The crease is a mirror line.','Two semicircles form a whole circle.')
    fig(f'cutout-{k}',body,f'Folded rectangular sheet, semicircular notch radius {r} with straight diameter on the fold.')

assert len({q['id'] for q in questions})==len(questions)
assert len({c['id'] for c in cards})==len(cards)
for q in questions:
    assert q['type']!='NAT' or math.isfinite(q['answer'])
    assert len(q['hints'])==2
    assert q['type']!='MSQ' or len(q['choices'])==4 and 1<len(q['answer'])<4
    assert q['type']!='MCQ' or len(q['choices'])==4 and len(q['answer'])==1
bundle={'subjects':SUBJECTS,'cards':cards,'questions':questions}
(ROOT/'data'/'content.js').write_text('window.GATE_DATA = '+json.dumps(bundle,ensure_ascii=False,separators=(',',':'))+';\n')
for s in SUBJECTS: print(s, sum(c['subject']==s for c in cards),sum(q['subject']==s for q in questions))
print('TOTAL',len(cards),len(questions))
