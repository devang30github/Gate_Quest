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
