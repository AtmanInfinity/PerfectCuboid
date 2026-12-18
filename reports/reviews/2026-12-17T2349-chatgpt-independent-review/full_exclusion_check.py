#!/usr/bin/env python3
"""Recheck every recorded pair/E2b exclusion and all incremental isogeny exclusions."""
import os,json,csv
from pathlib import Path
import cypari2
R=Path(os.environ['REPO']);O=Path(os.environ['OUTPUT'])
p=cypari2.Pari();p.allocatemem(256000000,1500000000)
def rows(f):
 with (R/f).open() as f:return list(csv.DictReader(f))
def curve(m,n,c):
 u,v,w=m*m-n*n,2*m*n,m*m+n*n
 if c=='e2b':
  a,b,d=v*v*w*w,u*u*w*w,u*u*v*v
  return p.ellinit([0,a+b+d,0,a*b+a*d+b*d,a*b*d])
 a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c]
 return p.ellinit([0,-2*(a*a+b*b),0,(a*a-b*b)**2,0])
def rank(E):
 p.setrand(1);z=p.ellrank(E);return [int(z[0]),int(z[1])]
pair=rows('data/census/pair_census_m101_150.csv')
e2=rows('data/census/e2_census_undecided_m101_150.csv')
iso=rows('data/census/isogeny_rank_m101_150.csv')
with (O/'full-exclusions.jsonl').open('w') as f:
 for r in pair:
  for c in ('uv','uw'):
   if r[c+'_rank_upper']=='0' and r[c+'_torsion']=='4':
    m,n=int(r['m']),int(r['n']);E=curve(m,n,c);rr=rank(E);tt=int(p.elltors(E)[0])
    f.write(json.dumps(dict(stage='pair',m=m,n=n,curve=c,rank=rr,torsion=tt,ok=rr[1]==0 and tt==4))+'\n')
 for r in e2:
  if r['e2b_rank_upper']=='0' and not r['e2b_square_torsion_x']:
   m,n=int(r['m']),int(r['n']);E=curve(m,n,'e2b');rr=rank(E)
   f.write(json.dumps(dict(stage='e2b',m=m,n=n,curve='e2b',rank=rr,ok=rr[1]==0))+'\n')
 f.flush()
 for r in iso:
  if r['rank0']=='True':
   m,n=int(r['m']),int(r['n']);c=r['curve'];E=curve(m,n,c)
   mats=p.ellisomat(E,0,1)[0]; bounds=[rank(p.ellinit(a))[1] for a in mats]
   tt=int(p.elltors(E)[0])
   f.write(json.dumps(dict(stage='iso',m=m,n=n,curve=c,class_size=len(mats),bounds=bounds,
                           torsion=tt,ok=0 in bounds and (c=='e2b' or tt==4)))+'\n')
 f.flush()
print('done',flush=True)
