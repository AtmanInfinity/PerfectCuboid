import sympy as S
from fiber_curves import new_pari
from covering_qc import curve_spec,build_quotients
c,r,i,j,z,Y=S.symbols('c r i j z Y',nonzero=True)
s=z*z
# Leading local parameters after translation by the respective 2-torsion points.
t1=(c*s-c*r)/(c*Y)
t2=(-c*r*i*j/s+c*i*j)/(c*r*i*j*Y/z**3)
ratio=S.factor(t1/t2)
print('ratio of leading parameters',ratio,'at z^2=r:',S.simplify(ratio.subs(r,z*z)))
P=new_pari(10**9,38)
cc,roots,_,_=curve_spec(101,4,'X_pm')
_,E1,ch1,_,E2,ch2=build_quotients(P,cc,roots)
print('roots',roots,'change scales u1,u2',ch1[0],ch2[0])
for idx in [0,2]:
 xw=S.integer_nthroot(abs(roots[idx]),2)[0] if hasattr(S,'integer_nthroot') else 0
 if xw*xw!=roots[idx]: continue
 print('xw',xw,'kappa+',P(xw)*ch1[0]/ch2[0], 'kappa-',-P(xw)*ch1[0]/ch2[0])
