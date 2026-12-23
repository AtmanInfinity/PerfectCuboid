import json
from pathlib import Path
from fiber_curves import new_pari
from lcert_census import curve_for
p=new_pari(10**8,38)
jobs=json.loads((Path(__file__).parent/'jobs.json').read_text())
for j in jobs:
 m,n,c=j['m'],j['n'],j['curve'];U=m*m-n*n;V=2*m*n;W=m*m+n*n
 if c=='uv':
  a,b=U,V
  # Jacobian of z²=(t²+a²)(t²+b²), from face-exclusion.md.
  x=(a-b)**2;y=(a+b)**2
  E=p.ellinit([0,-(x+y),0,x*y,0])
 elif c in ('e_plus','e_minus'):
  R=U+V if c=='e_plus' else U-V
  e,f,g=2*W*R,-2*W*R,W*W+R*R
  E=p.ellinit([0,-(e+f+g),0,e*f+e*g+f*g,-e*f*g])
 else: raise ValueError(c)
 E=p.ellminimalmodel(E); F=p.ellminimalmodel(curve_for(p,m,n,c))
 assert (int(E[9]),int(E[10]))==(int(F[9]),int(F[10])), (m,n,c,E,F)
print('independently constructed models: all',len(jobs),'minimal c4,c6 agree')
