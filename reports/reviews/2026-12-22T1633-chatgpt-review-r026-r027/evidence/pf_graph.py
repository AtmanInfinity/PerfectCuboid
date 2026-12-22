"""Independent positive-local-image 2-descent over rational split 2-isogenies."""
from coupled import factors,local,cl,reduce,affine,dim
from math import gcd,isqrt
from functools import lru_cache
def canon(roots):
 a,b,c=sorted(roots);b-=a;c-=a;g=gcd(b,c)
 sq=1
 for p in factors(g):
  h=g;e=0
  while h%p==0:h//=p;e+=1
  sq*=p**(e//2)
 return (0,b//(sq*sq),c//(sq*sq))
def step(roots,i):
 e=roots[i];a,b=[r-e for j,r in enumerate(roots) if j!=i];v=a*b
 if v<=0 or isqrt(v)**2!=v:return None
 s=isqrt(v)
 return canon((0,-a-b+2*s,-a-b-2*s))
@lru_cache(maxsize=100000)
def upper(roots):
 bad=sorted(set(p for i in range(3) for j in range(i) for p in factors(roots[i]-roots[j])))
 gens=[-1]+sorted(set(bad)|{2});ng=len(gens);eq=[]
 for p in [0,2]+[p for p in bad if p!=2]:
  d=dim(p);base=local(roots,p);cols=[]
  for coord in range(2):
   for j,g in enumerate(gens):
    cols.append((1<<(coord*ng+j),reduce(cl(g,p)<<(coord*d),base)))
  for k in range(2*d):
   mask=0
   for v,c in cols:
    if c>>k&1:mask^=v
   if mask:eq.append((mask,0))
 # rank of homogeneous matrix, avoiding enumeration of all solutions
 piv={}
 for m,_ in eq:
  while m:
   k=m.bit_length()-1
   if k in piv:m^=piv[k]
   else:piv[k]=m;break
 return 2*ng-len(piv)-2
@lru_cache(maxsize=50000)
def graph(roots):
 start=canon(roots);queue=[start];seen={start};best=1000
 for cur in queue:
  u=upper(cur);best=min(best,u)
  if best==0:return True
  for i in range(3):
   nxt=step(cur,i)
   if nxt is not None and nxt not in seen:seen.add(nxt);queue.append(nxt)
 return False
def curves(m,n):
 from coupled import sf
 u=m*m-n*n;v=2*m*n;w=m*m+n*n;d=sf(2*u*v)
 def pm(r):return (2*w*r,-2*w*r,w*w+r*r)
 return [pm(u+v),pm(u-v),(0,-d*(u-v)**2,d*(u+v)**2),(0,d*(u-v)**2,-d*(u+v)**2)]
