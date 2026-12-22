"""Rebuild R-025 counts, compare models and check the six refused work sizes."""
import csv,json,pathlib,subprocess,sys,tempfile,math,ast
from fractions import Fraction as F
import sympy as sp
from intervals import *
repo,P=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:3]);here=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(repo/'src'),str(repo/'tests')]
from test_r020_counts import _r020_status
from fiber_status import summary
def rows(f):
    with (repo/f).open() as z:return list(csv.DictReader(z))
def key(r):return int(r['m']),int(r['n']),r['curve']
old=rows('data/lvalues/lcert_c15_open_m101_150.csv')
jobs=rows('data/lvalues/jobs/lcert_c15_open_jobs.csv')
assert len(set(map(key,jobs)))==len(jobs)==125
assert len(set(map(key,old)))==len(old)==119
assert all(int(a['conductor'])<=int(b['conductor']) for a,b in zip(old,old[1:]))
new=old[82:];missing=sorted(set(map(key,jobs))-set(map(key,old)))
assert len(new)==37 and len(missing)==6
def model(m,n,c):
    u=m*m-n*n;v=2*m*n;w=m*m+n*n
    if c in ('uv','uw','vw'):
        a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c];roots=[0,(a-b)**2,(a+b)**2]
    elif c in ('e_plus','e_minus'):
        r=u+v if c=='e_plus' else u-v
        roots=[2*w*r,-2*w*r,w*w+r*r]
    else:
        d=math.prod(int(p) for p,e in sp.factorint(2*u*v).items() if e%2)
        roots=[0,-d*(u-v)**2,d*(u+v)**2] if c=='e_tr' else [0,d*(u-v)**2,-d*(u+v)**2]
    a,b,c=roots;return [0,-a-b-c,0,a*b+a*c+b*c,-a*b*c]
keys=[key(r) for r in new]+missing
inp=''
for m,n,c in keys:
    co=model(m,n,c)
    inp+=f'E=ellminimalmodel(ellinit({co}));print("M|{m}|{n}|{c}|",ellglobalred(E)[1],"|",ellrootno(E),"|",elltors(E)[1],"|",E[1..5]);\n'
p=subprocess.run([str(P/'bin/gp'),'-fq'],input=inp,text=True,capture_output=True,check=True,timeout=180)
gp_stderr=p.stderr
meta={}
for l in p.stdout.splitlines():
    if not l.startswith('M|'):continue
    _,m,n,c,N,sg,t,co=l.split('|');meta[(int(m),int(n),c)]=dict(N=int(N),root=int(sg),torsion=int(t),model=co)
assert len(meta)==43
for r in new:
    v=meta[key(r)]
    assert v['N']==int(r['conductor']) and v['root']==1
    if r['certified']=='True':assert v['torsion']==(8 if key(r)[2] in ('e_plus','e_minus') else 4)
pi=pi_bounds();D=1<<256
def qinterval(N):
    rlo=2*pi[0]/sqrthi(F(N));rhi=2*pi[1]/sqrtlo(F(N))
    return exp_bounds(up(rhi))[0],exp_bounds(down(rlo))[1]
caps=[]
for k in missing:
    N=meta[k]['N'];lo,hi=qinterval(N)
    # A lower bound on the prescribed geometric tail bound at B=10^9.
    tlo=4*powdown(down(lo),10**9+1)/(1-lo)
    assert tlo>1
    caps.append(dict(key=k,**meta[k],tail_at_cap_lower=str(float(tlo))))
checks=[]
for r in new:
    k=key(r);N=meta[k]['N'];B=int(r['terms']);lo,hi=qinterval(N)
    qd=(lo*2**63).__floor__();assert hi<F(qd+1,2**63)
    qh=F(qd+1,2**63);T=4*powup(qh,B+1)/(1-qh)
    S=F(r['S']);R=F(r['round_bound'])
    cert=abs(S)>T+R
    assert cert==(r['certified']=='True')
    if not cert:assert abs(S)<F(1,10000)
    checks.append(dict(key=k,N=N,B=B,certified=cert,small=abs(S)<F(1,10000),
       stored_tail_below_exact_upper=F(r['tail_bound'])<T))
certs=[key(r) for r in new if r['certified']=='True']
fibers={k[:2] for k in certs}
# R-021 consists of the first 82 rows, as verified against the previous review.
with tempfile.NamedTemporaryFile(mode='w',newline='',suffix='.csv') as f:
    w=csv.DictWriter(f,fieldnames=old[0].keys());w.writeheader();w.writerows(old[:82]);f.flush()
    before=_r020_status(extra_lcert=[f.name])
after=_r020_status(extra_lcert=[str(repo/'data/lvalues/lcert_c15_open_m101_150.csv')])
cond=_r020_status(extra_lcert=[str(repo/'data/lvalues/lcert_c15_open_m101_150.csv')],
                 magma_descent=[str(repo/'data/census/magma_descent_m101_150.csv')])
assert {k for k in before if before[k] and not after[k]}==set()
added={k for k in after if after[k] and not before[k]}
assert added==fibers
for name,st in [('open_fibers_m101_150.csv',after),('open_fibers_conditional_m101_150.csv',cond)]:
    listed={(int(r['m']),int(r['n'])) for r in rows('data/census/'+name)}
    assert listed=={k for k,v in st.items() if not v}
prior_dir=repo/'reports/reviews/2026-12-22T0145-chatgpt-review-r021-lvalues/evidence/sums-rest'
prior=[]
for m,n,c in certs:
    if (m,n,c)==(109,30,'e_plus'):continue
    p=prior_dir/f'{m}-{n}-{c}.json';r=json.loads(p.read_text())
    assert r['status']=='ok' and r['returncode']==0
    v=dict(l.split(' ',1) for l in r['stdout'].splitlines())
    row=next(x for x in new if key(x)==(m,n,c))
    assert int(r['command'][1])==int(row['conductor'])
    assert ast.literal_eval(r['command'][4])==ast.literal_eval(meta[(m,n,c)]['model'])
    A=F(dict(l.split(' ',1) for l in r['stdout'].splitlines())['ABSUM'])
    S0=F(dict(l.split(' ',1) for l in r['stdout'].splitlines())['S'])
    N=meta[(m,n,c)]['N']; B=int(row['terms']); lo,hi=qinterval(N)
    qd=(lo*2**63).__floor__(); qh=F(qd+1,2**63)
    T=4*powup(qh,B+1)/(1-qh)
    R=32*(B+2)*F(1,2**64)*A*(1+F(1,10**18))+abs(S0)/10**20
    assert abs(S0)>T+R
    delta=abs(F(v['S'])-F(row['S']))
    assert delta<F(row['round_bound'])
    prior.append(dict(key=[m,n,c],difference=float(delta),source=str(p.relative_to(repo))))
cs={}
for m,n in sorted(fibers):
    rr=next(r for r in rows('data/census/covering_m101_150.csv') if (int(r['m']),int(r['n']))==(m,n)) if (m,n)!=(140,137) else None
    cs[str((m,n))]=None if rr is None else int(rr['other_classes'])
from covering_census import verify_covering_classes
cover=verify_covering_classes(109,30)
assert cover['other_classes']==0
magma_overlap=sorted(k for k in fibers if before[k]==[] and cond[k] and not any('Lcert' in x for x in cond[k] if 'magma' not in x))
# Identify overlap directly from the pre-R025 status with Magma accepted.
oldcond=_r020_status(extra_lcert=[str(repo/'data/lvalues/lcert_c15_open_m101_150.csv')],
    magma_descent=[str(repo/'data/census/magma_descent_m101_150.csv')])
overlap=sorted(k for k in fibers if any('magma' in t for t in oldcond[k]))
out=dict(jobs=len(jobs),evaluated=len(old),new=len(new),missing=caps,certificates=certs,
 new_fibers=sorted(fibers),small=sum(r['small'] and not r['certified'] for r in checks),
 previous=summary(before),unconditional=summary(after),conditional=summary(cond),magma_overlap=overlap,
 covering_other_classes=cs,covering_replay_109_30=cover['other_classes'],
 prior_review_sums=prior,checks=checks,gp_stderr=gp_stderr)
(here/'counts.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['jobs','evaluated','new','certificates','new_fibers','small','previous','unconditional','conditional','magma_overlap','covering_other_classes','covering_replay_109_30']},indent=2))
