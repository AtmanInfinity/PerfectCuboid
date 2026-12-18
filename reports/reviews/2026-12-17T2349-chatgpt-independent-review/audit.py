#!/usr/bin/env python3
"""Independent audit of the supplied PerfectCuboid snapshot. Run from any directory.
Set REPO to the extracted snapshot, OUTPUT to the output directory.
"""
import os, sys, json, csv, hashlib, math, random, time, pathlib, collections, itertools
from pathlib import Path
ROOT=Path(os.environ.get("REPO",Path(__file__).resolve().parents[1]/"repo"))
OUT=Path(os.environ.get("OUTPUT",Path(__file__).resolve().parent))
REQ=Path(os.environ.get("REQUEST",ROOT.parent/"input"/"review-request.json"))
def rows(p):
    with (ROOT/p).open(newline="") as f: return list(csv.DictReader(f))
def mn(r): return int(r["m"]),int(r["n"])
def sides(m,n): return m*m-n*n,2*m*n,m*m+n*n
def fibers(lo,hi):
    return {(m,n) for m in range(lo,hi+1) for n in range(1,m) if math.gcd(m,n)==1 and (m-n)%2}
def save(name,x): (OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True,default=str)+'\n')
def digest(b): return hashlib.sha256(b).hexdigest()
req=json.loads(REQ.read_text())
hashes=[]
for f in req['files']:
    p=ROOT/f['path']
    actual=digest(p.read_bytes()) if p.is_file() else None
    hashes.append(dict(path=f['path'],expected=f['sha256'],actual=actual,match=actual==f['sha256']))
save('checksums.json',hashes)
assert all(x['match'] for x in hashes)
pair=rows('data/census/pair_census_m101_150.csv')
e2=rows('data/census/e2_census_undecided_m101_150.csv')
iso=rows('data/census/isogeny_rank_m101_150.csv')
lc=rows('data/lvalues/lcert_m101_150.csv')
el=rows('data/lvalues/e3_lvalues_ambiguous_m2_150.csv')
ec=rows('data/lvalues/e3_lcert_m2_150.csv')
e2iso=rows('data/census/e2b_isogeny_check_m101_150.csv')
census=json.loads((ROOT/'data/census/fiber_census_m101_150.json').read_text())
e3=set()
for k,(tors,lo,up,_) in census.items():
    if tors==4 and lo==0 and up==0: e3.add(tuple(map(int,k.split(','))))
# Only the supplied L-value classifications. Their analytic validity is tested separately.
for r in el:
    if r['L1_zero']=='False': e3.add(mn(r))
allf=fibers(101,150)
assert len(allf)==2542 and {mn(r) for r in pair}==allf
e3 &= allf
pairs={mn(r):r for r in pair}
p_ex={mn(r) for r in pair if any(int(r[c+'_rank_upper'])==0 and int(r[c+'_torsion'])==4 for c in ('uv','uw'))}
e2_ex={mn(r) for r in e2 if int(r['e2b_rank_upper'])==0 and not r['e2b_square_torsion_x']}
base=e3|p_ex|e2_ex
iso_ex={mn(r) for r in iso if r['rank0']=='True'}
l_ex={mn(r) for r in lc if r['certified']=='True'}
groups={'e3':len(e3),'pair_add':len(p_ex-e3),'e2_add':len(e2_ex-e3-p_ex),
        'r013':len(base),'r015_add':len(iso_ex-base),'r016_add':len(l_ex-base-iso_ex),
        'total':len(base|iso_ex|l_ex),'remaining':len(allf-base-iso_ex-l_ex),
        'r010_le100_ambiguous':sum(int(r['m'])<=100 for r in el),
        'r010_le100_nonzero':sum(int(r['m'])<=100 and r['L1_zero']=='False' for r in el),
        'r011_101_150_ambiguous':sum(101<=int(r['m'])<=150 for r in el),
        'r011_101_150_nonzero':sum(101<=int(r['m'])<=150 and r['L1_zero']=='False' for r in el),
        'lcert_rows':len(lc),'lcert_true_rows':sum(r['certified']=='True' for r in lc),
        'e3_lcert_rows':len(ec)}
save('aggregate.json',groups)
print(json.dumps(groups),flush=True)
# Actual independent computations use PARI, with formulas derived from the quartic rather than repository constructors.
import cypari2
P=cypari2.Pari(); P.allocatemem(128000000,1000000000); P.set_real_precision(38); P.setrand(1)
def pair_curve(m,n,c):
    u,v,w=sides(m,n); a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c]
    return P.ellinit([0,-2*(a*a+b*b),0,(a*a-b*b)**2,0])
def e2_curve(m,n):
    u,v,w=sides(m,n); p,q,r=v*v*w*w,u*u*w*w,u*u*v*v
    return P.ellinit([0,p+q+r,0,p*q+p*r+q*r,p*q*r])
def rank(E):
    P.setrand(1); v=P.ellrank(E); return [int(v[0]),int(v[1])]
def square(x):
    x=int(x)
    return x>0 and math.isqrt(x)**2==x
def tors(E):
    t=P.elltors(E); pts=[None]
    for g,o in zip(t[2],t[1]):
        pts=[(g if i==1 and p is None else P.ellmul(E,g,i) if p is None else P.elladd(E,p,P.ellmul(E,g,i))) if i else p for p in pts for i in range(int(o))]
    return int(t[0]),[int(p[0]) for p in pts if p is not None and len(p)==2 and p[0]>0 and bool(P.issquare(p[0]))]
def iso_list(E):
    return [P.ellinit(v) for v in P.ellisomat(E,0,1)[0]]
# Reproduce the exact candidate sets and randomly sample with a fixed disclosed seed.
rng=random.Random(20261218)
def sample(s,k): return rng.sample(sorted(s),min(k,len(s)))
def pick_from(s, r, field): return [(mn(x), x[field]) for x in r if mn(x) in s]
# R013: stratified over the three incremental exclusion mechanisms.
sets=[e3,p_ex-e3,e2_ex-e3-p_ex]
r13=[]
for idx,(group,k) in enumerate(zip(sets,[17,17,16])):
    for m,n in sample(group,k):
        if idx==0: curve='vw'; E=pair_curve(m,n,curve)
        elif idx==1:
            curve=next(c for c in ('uv','uw') if int(pairs[m,n][c+'_rank_upper'])==0 and int(pairs[m,n][c+'_torsion'])==4)
            E=pair_curve(m,n,curve)
        else: curve='e2b'; E=e2_curve(m,n)
        rr=rank(E); tt,xx=tors(E)
        # If E_vw uses an L-value in the project, ellrank may be inconclusive.
        analytic=None
        if rr[1]!=0 and idx==0:
            analytic='not evaluated here; see L-value audit'
        ok=(rr[1]==0 and (not xx if idx==2 else tt==4)) 
        r13.append(dict(m=m,n=n,curve=curve,rank=rr,torsion=tt,positive_square_x=xx,L1=analytic,consistent=ok))
save('r013-sample.json',r13); print('R013',len(r13),sum(x['consistent'] for x in r13),flush=True)
r15=[]
for m,n in sample(iso_ex-base,50):
    candidates=[r for r in iso if mn(r)==(m,n) and r['rank0']=='True']
    results=[]
    for r in candidates:
        c=r['curve']; E=e2_curve(m,n) if c=='e2b' else pair_curve(m,n,c)
        tt,xx=tors(E)
        # PARI constructs the isogeny class independently, from the original model.
        mats=iso_list(E)
        bounds=[rank(F)[1] for F in mats]
        results.append(dict(curve=c,torsion=tt,positive_square_x=xx,class_size=len(mats),upper_bounds=bounds,rank0=0 in bounds,
                            torsion_ok=(not xx if c=='e2b' else tt==4)))
    r15.append(dict(m=m,n=n,candidates=results,consistent=any(x['rank0'] and x['torsion_ok'] for x in results)))
save('r015-sample.json',r15); print('R015',len(r15),sum(x['consistent'] for x in r15),flush=True)
# R016: independently validate candidate torsion and rank where feasible, and read the asserted L-value rows.
r16=[]
for m,n in sample(l_ex-base-iso_ex,50):
    entries=[r for r in lc if mn(r)==(m,n) and r['certified']=='True']
    checks=[]
    for r in entries:
        c=r['curve']; E=pair_curve(m,n,c); tt,xx=tors(E)
        N=int(P.ellglobalred(E)[0]); sign=int(P.ellrootno(E))
        checks.append(dict(curve=c,torsion=tt,conductor=N,record_conductor=int(r['conductor']),root_number=sign,
                           reported_margin=abs(float(r['S']))-float(r['tail_bound'])-float(r['round_bound']),
                           valid_inputs=(tt==4 and N==int(r['conductor']) and sign==1 and abs(float(r['S']))>float(r['tail_bound'])+float(r['round_bound']))))
    r16.append(dict(m=m,n=n,checks=checks,consistent=any(x['valid_inputs'] for x in checks)))
save('r016-sample.json',r16); print('R016 inputs',len(r16),sum(x['consistent'] for x in r16),flush=True)
# All R012 certificates additionally checked via independent PARI descent and torsion.
d=ROOT/'reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent'
r12=[]
for file in ('screen_m151_200_certificates.json','screen_m201_250_certificates.json'):
    for row in json.loads((d/file).read_text()):
        m,n=mn(row); E=pair_curve(m,n,'vw'); rr=rank(E); tt,xx=tors(E)
        r12.append(dict(m=m,n=n,rank=rr,torsion=tt,consistent=rr[1]==0 and tt==4))
save('r012-pari.json',r12); print('R012',len(r12),sum(x['consistent'] for x in r12),flush=True)
