"""Verify quartic/cubic conversion and torsion images; E0 finite-field counts."""
import sympy as s
W,R,X,Y=s.symbols('W R X Y',nonzero=True)
f=(X-2*W*R)*(X+2*W*R)*(X-W**2-R**2)
ss=2*R*Y/(X**2-(2*W*R)**2)
qq=R*(X-2*W**2)*(X-2*R**2)/(W*(X**2-(2*W*R)**2))
res=s.factor((qq**2-(ss**2-1)*(ss**2-(R/W)**2)).subs(Y**2,f))
assert res==0
print('E_pm -> C_pm identity PASS')
for x,y in [(W**2+R**2,0),(2*W**2,2*W*(W**2-R**2)),(2*R**2,2*R*(R**2-W**2))]:
 print('torsion s,q',s.factor(ss.subs({X:x,Y:y})),s.factor(qq.subs({X:x,Y:y})))
print('remaining O, +/-2WR map to poles or boundaries by limits')
for p in [5,13]:
 n=1+sum((y*y-x**3+x)%p==0 for x in range(p) for y in range(p))
 print('E0 F_'+str(p),n);assert n==8
