#!/usr/bin/env python3
"""Reconstruct the R-016 candidate pool and compare it with the recorded L-value rows."""
import os,json,csv,math,collections
from pathlib import Path
import cypari2
R=Path(os.environ['REPO']);O=Path(os.environ['OUTPUT'])
p=cypari2.Pari();p.allocatemem(256000000,1500000000)
def rows(f):
 with (R/f).open() as f:return list(csv.DictReader(f))
def key(r):return int(r['m']),int(r['n'])
pair=rows('data/census/pair_census_m101_150.csv')
e2=rows('data/census/e2_census_undecided_m101_150.csv')
iso=rows('data/census/isogeny_rank_m101_150.csv')
lc=rows('data/lvalues/lcert_m101_150.csv')
el=rows('data/lvalues/e3_lvalues_ambiguous_m2_150.csv')
old=json.loads((R/'data/census/fiber_census_m101_150.json').read_text())
base={tuple(map(int,k.split(','))) for k,v in old.items() if v[0]==4 and v[2]==0}
base|={key(r) for r in el if r['L1_zero']=='False' and int(r['m'])>=101}
base|={key(r) for r in pair if any(r[c+'_torsion']=='4' and r[c+'_rank_upper']=='0' for c in ('uv','uw'))}
base|={key(r) for r in e2 if r['e2b_rank_upper']=='0' and not r['e2b_square_torsion_x']}
base|={key(r) for r in iso if r['rank0']=='True'}
attempted={(key(r),r['curve']) for r in lc}
pool=[]
for r in pair:
 m,n=key(r)
 if (m,n) in base:continue
 u,v,w=m*m-n*n,2*m*n,m*m+n*n
 for c,a,b in [('uv',u,v),('uw',u,w),('vw',v,w)]:
  if r[c+'_torsion']!='4' or r[c+'_rank_lower']!='0' or r[c+'_rank_upper']=='0':continue
  E=p.ellinit([0,-2*(a*a+b*b),0,(a*a-b*b)**2,0])
  if int(p.ellrootno(E))==1:
   pool.append(dict(m=m,n=n,curve=c,attempted=((m,n),c) in attempted))
counts=collections.Counter((r['curve'],r['attempted']) for r in pool)
out=dict(prior_settled=len(base),remaining=2542-len(base),
 counts={str(k):v for k,v in counts.items()},
 attempted_not_in_pool=[list(k[0])+[k[1]] for k in sorted(attempted-{((r['m'],r['n']),r['curve']) for r in pool})])
(O/'triage-check.json').write_text(json.dumps(out,indent=2)+'\n')
with (O/'triage-pool.jsonl').open('w') as f:
 for r in pool:f.write(json.dumps(r)+'\n')
print(out)
