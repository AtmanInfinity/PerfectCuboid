from cypari2 import Pari
from fractions import Fraction
import sys
sys.path.insert(0,'review20/src')
from t2_qc import t2_curve, exact_t2_W_q
from local_heights import psi
P=Pari(); m,n,q,t=107,84,17,975
u,v,w=m*m-n*n,2*m*n,m*m+n*n
def val(x):return int(P.valuation(x,q))
y=[P.sqrt(P(f'{t*t+d*d}+O({q}^40)')) for d in (u,v,w)]
print('m,n,q,T',m,n,q,t,'U,V,W',u,v,w)
print('valuations of squared y',*[val(t*t+d*d) for d in (u,v,w)])
print('units mod 17',*[((t*t+d*d)//q**val(t*t+d*d))%q for d in (u,v,w)])
for name,yy in [('uv',t*y[0]*y[1]),('vw',t*y[1]*y[2])]:
 E,Em,ch=t2_curve(P,u,v,w,name)
 R=P.ellchangepoint([P(t*t),yy],ch)
 print(name,'change u valuation',val(ch[0]),'kod',P.elllocalred(Em,q)[1])
 # Use [2]R on the nonsingular locus and the division polynomial to compute lambda_q.
 R2=P.ellmul(Em,R,2)
 z=2*R[1]+Em[0]*R[0]+Em[2]
 print('v(x(R)), v(x(2R)), v(psi2(R))',val(R[0]),val(R2[0]),val(z))
 if name=='uv':
  deriv=2*R2[1]+Em[0]*R2[0]+Em[2]
  print('v(dF/dy at 2R)',val(deriv));assert val(deriv)==0
 lam=Fraction(max(0,-val(R2[0]))-2*val(z),4)
 print('lambda/log(17)',lam)
 if name=='uv': am,cm=Em,ch
 else: print('code target Delta',exact_t2_W_q(P,u,v,w,'uv',am,cm,'vw',Em,ch,q))
