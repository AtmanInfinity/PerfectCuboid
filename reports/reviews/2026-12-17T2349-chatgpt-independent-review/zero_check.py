#!/usr/bin/env python3
"""Recompute numeric L(E,1) for all rows labelled numerically zero."""
import os,json,csv,sys
from pathlib import Path
import cypari2
R=Path(os.environ['REPO']); O=Path(os.environ['OUTPUT'])
p=cypari2.Pari();p.allocatemem(256000000,1500000000);p.set_real_precision(38)
with (R/'data/lvalues/e3_lvalues_ambiguous_m2_150.csv').open() as f:
 rows=[r for r in csv.DictReader(f) if r['L1_zero']=='True']
name='zero-check.jsonl'
if len(sys.argv)>1:
 start,stop=map(int,sys.argv[1:3]); rows=rows[start:stop]; name=f'zero-part-{start}-{stop}.jsonl'
with (O/name).open('w') as f:
 for i,r in enumerate(rows):
  m,n=int(r['m']),int(r['n']);v,w=2*m*n,m*m+n*n
  E=p.ellinit([0,-2*(v*v+w*w),0,(v*v-w*w)**2,0])
  N=int(p.ellglobalred(E)[0]); sign=int(p.ellrootno(E)); L=p.ellL1(E)
  f.write(json.dumps(dict(m=m,n=n,N=N,sign=sign,record_N=int(r['conductor']),L=str(L),
                         numerical_zero=abs(float(L))<1e-20))+'\n');f.flush()
  if (i+1)%25==0: print(i+1,len(rows),flush=True)
