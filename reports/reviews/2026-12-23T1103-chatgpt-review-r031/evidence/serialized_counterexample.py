"""Exact interval for the first e3_lcert row's truncated L sum and stored binary64 S."""
from fractions import Fraction as F
import csv,math
from pathlib import Path
from fiber_curves import new_pari
from lcert_census import curve_for
from lcert import q_bounds
p=new_pari(10**8,38)
f=Path(__file__).parent/'snapshot/data/lvalues/e3_lcert_m2_150.csv'
r=next(csv.DictReader(f.open())); B=int(r['terms']);N=int(r['conductor'])
E=p.ellminimalmodel(curve_for(p,int(r['m']),int(r['n']),r['curve']))
assert int(p.ellglobalred(E)[0])==N
a1,a2,a3,a4,a6=map(int,E[:5])
ap={}
for v in range(2,B+1):
 if any(v%d==0 for d in range(2,math.isqrt(v)+1)):continue
 count=1+sum((y*y+a1*x*y+a3*y-x**3-a2*x*x-a4*x-a6)%v==0 for x in range(v) for y in range(v))
 ap[v]=v+1-count
an=[0]*(B+1);an[1]=1
for n in range(2,B+1):
 v=next(p for p in ap if n%p==0);m=n//v
 if m%v:an[n]=ap[v]*an[m]
 elif N%v==0:an[n]=ap[v]*an[m]
 else:an[n]=ap[v]*an[m]-v*an[m//v]
assert list(map(int,p.ellan(E,B)))==an[1:]
lo,hi=q_bounds(N); L=H=F(0)
for n in range(1,B+1):
 a=F(2*an[n],n)
 L+=a*(lo**n if a>=0 else hi**n)
 H+=a*(hi**n if a>=0 else lo**n)
s=F(float(r['S']));R=F(float(r['round_bound']))
err=min(abs(s-L),abs(s-H)) if not L<=s<=H else F(0)
print('row',r['m'],r['n'],r['curve'],'N',N,'B',B)
print('stored S',r['S'],'stored R',r['round_bound'])
print('lower bound |stored binary64 S - exact partial sum|',float(err))
print('error / stored R',float(err/R),'strictly exceeds',err>R)
text=F(r['S']); print('decimal-text S error lower bound',float(min(abs(text-L),abs(text-H))))
assert err>R
