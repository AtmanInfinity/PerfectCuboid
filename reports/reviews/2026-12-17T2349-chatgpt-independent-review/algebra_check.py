#!/usr/bin/env python3
"""Symbolic checks and independent comparison of sampled isogeny-class outputs."""
import os,json,csv
from pathlib import Path
import sympy as s
R=Path(os.environ['REPO']); O=Path(os.environ['OUTPUT'])
a,b=s.symbols('a b',positive=True)
u=a*a-b*b; v=2*a*b; w=a*a+b*b
p=v*v*w*w; q=u*u*w*w; r=u*u*v*v
X=v*w*u*w+v*w*u*v+u*w*u*v
Y=(v*w+u*w)*(v*w+u*v)*(u*w+u*v)
A=p+q+r; B=p*q+p*r+q*r
z=s.symbols('z')
def zero(expr): return s.Poly(expr,a,b).is_zero
checks={
 'point_on_curve':zero(Y**2-(X+p)*(X+q)*(X+r)),
 'double_x_zero':zero((3*X**2+2*A*X+B)**2-(A+2*X)*(2*Y)**2),
 'fourQ_x_root':zero(B**2-(A-r)*4*(u*u*v*v*w*w)**2),
 'shift_to_U4_V4':zero((p-r)-v**4) and zero((q-r)-u**4),
}
# Verify the two maps by clearing denominators, with a symbolic free t.
t,U,V,W=s.symbols('t U V W', nonzero=True)
ww2=(t*t+U*U)*(t*t+V*V)*(t*t+W*W)
xx=(U*V*W/t)**2; yy2=(U*U*V*V*W*W)**2*ww2/t**6
checks['e2b_map']=s.factor(yy2-(xx+V**2*W**2)*(xx+U**2*W**2)*(xx+U**2*V**2))==0
# Pair quartic birational map x=A²+B²-2(z-t²), y=2t(2z-2t²-A²-B²).
z,A,B,t=s.symbols('z A B t')
x=A*A+B*B-2*(z-t*t); y=2*t*(2*z-2*t*t-A*A-B*B)
expr=s.expand(y*y-x*(x-(A+B)**2)*(x-(A-B)**2))
checks['pair_jacobian_map']=s.rem(expr,z*z-(t*t+A*A)*(t*t+B*B),z).expand()==0
with (R/'data/census/isogeny_rank_m101_150.csv').open() as f:
 orig={(int(x['m']),int(x['n']),x['curve']):x for x in csv.DictReader(f)}
comparisons=[]
for row in json.loads((O/'r015-sample.json').read_text()):
 for c in row['candidates']:
  old=orig[row['m'],row['n'],c['curve']]
  bounds=list(map(int,old['upper_bounds'].split()))
  comparisons.append(dict(m=row['m'],n=row['n'],curve=c['curve'],
   size_matches=int(old['class_size'])==c['class_size'],
   bounds_multiset_matches=sorted(bounds)==sorted(c['upper_bounds']),
   flag_matches=(old['rank0']=='True')==c['rank0']))
out=dict(symbolic_checks=checks,isogeny_comparisons=comparisons)
(O/'algebra-check.json').write_text(json.dumps(out,indent=2)+'\n')
print(checks,'isogeny comparisons',len(comparisons),'size matches',sum(c['size_matches'] for c in comparisons),
      'bounds matches',sum(c['bounds_multiset_matches'] for c in comparisons),'flags',sum(c['flag_matches'] for c in comparisons))
