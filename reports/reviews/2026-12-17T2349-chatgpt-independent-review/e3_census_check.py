#!/usr/bin/env python3
"""Recompute E3 rank-zero and ambiguous selections relevant to R-010 and R-011."""
import os,json,math
from pathlib import Path
import cypari2
R=Path(os.environ['REPO']);O=Path(os.environ['OUTPUT'])
p=cypari2.Pari();p.allocatemem(256000000,1500000000)
old={}
for f in ('fiber_census_m2_100.json','fiber_census_m101_150.json'):
 old.update({tuple(map(int,k.split(','))):v for k,v in json.loads((R/'data/census'/f).read_text()).items()})
fib={(m,n) for m in range(2,151) for n in range(1,m) if math.gcd(m,n)==1 and (m-n)%2}
assert set(old)==fib
fib={k for k in fib if old[k][0]==4 and old[k][1]==0 and (k[0]>100 or old[k][2]>0)}
with (O/'e3-census-check.jsonl').open('w') as f:
 for i,(m,n) in enumerate(sorted(fib)):
  v,w=2*m*n,m*m+n*n
  E=p.ellinit([0,-2*(v*v+w*w),0,(v*v-w*w)**2,0])
  p.setrand(1);rr=p.ellrank(E); tt=int(p.elltors(E)[0])
  orig=old[m,n]; lo,up=int(rr[0]),int(rr[1])
  r=dict(m=m,n=n,rank_lower=lo,rank_upper=up,torsion=tt,
         recorded=orig[:3],rank0_matches=(tt==4 and up==0)==(orig[0]==4 and orig[2]==0),
         ambiguous_matches=(tt==4 and lo==0 and up>0)==(orig[0]==4 and orig[1]==0 and orig[2]>0))
  f.write(json.dumps(r)+'\n')
  if (i+1)%500==0: f.flush();print(i+1,len(fib),flush=True)
