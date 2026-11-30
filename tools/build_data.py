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
