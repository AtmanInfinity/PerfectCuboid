"""Check necessary trace conditions by exact polynomial resultants."""
import sympy as s
l,k,a,b=s.symbols('l k a b', nonzero=True)
f=a*a-b*b-4*l*l
g=2*a*b+k*(l**4-1)
F=4*b**4+16*l*l*b*b-k*k*(l**4-1)**2
for e in [-8,8+8*k,8-8*k]:
 roots=[-8,8-8*k,8+8*k]
 fp=s.prod(e-r for r in roots if r!=e)
 H=(16*a+8*(l+1)**2-e*(l-1)**2)**2+(16*b-8*k*(l*l-1))**2-fp*(l-1)**4
 H=s.expand(H)
 H=s.rem(H,f,a)
 # eliminate a with 2ab = -k(l^4-1); drop b=0 separately
 h=s.factor(s.resultant(H,g,a))
 res=s.factor(s.resultant(h,F,b))
 print('e=',e,'resultant=',res,flush=True)
