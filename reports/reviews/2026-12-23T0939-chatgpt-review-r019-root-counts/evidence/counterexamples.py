from fractions import Fraction
from cypari2 import Pari
import covering_qc_series as cs
from bseries import BSeries,shift
P=Pari(); cs.configure(P)
p=11
g=BSeries(P,p,[P(0),P(1)],1,0)
L=BSeries(P,p,[P(11)+P('O(11^2)'),P(0)],10,1)
lg=P(11)
print('input L0',L.c[0], 'logG',lg)
a,j,ks=cs.refine_for_k(p,g,[L],[lg],0,1)
print('returned',a,j,ks,'actual quotient precision',P.padicprec(L.c[0]/lg,p))
print('two compatible exact possibilities:',11//11,(11+121)//11,'mod 121')
E=P.ellinit([0,0,0,-1,1]); T=P.ellformallog(E,12,'t')
d=P.exp(5*T**2/2).polcoef(10,'t')
print('sigma perturbation example E:y^2=x^3-x+1 p=5 a_p',P.ellap(E,5))
print('L(t)',T,'[t^10] exp(5 L(t)^2/2)',d,'valuation',P.valuation(d,5))
# Prove shifted-tail mutation wrong on g(T)=11^4*T^3, head N=3.
f=BSeries(P,11,[P(0),P(0),P(0)],1,0)
h=shift(f,1,1)
print('shift g=11^3*T^3, N=3, a=1,j=1: true omitted constant valuation 3, bound',h.err[0],'; mutated bound',h.err[0]+1)
from bseries import compose_small,recip_coeff
u=BSeries(P,11,[P(11)+P('O(11^200)')]+[P(0)]*6,1,1)
v=compose_small(u,recip_coeff(P),a_e=0)
exact=P(1)/12
print('compose_small reciprocal cutoff',v.neglected_from,'reported precision',P.padicprec(v.c[0],11),
      'error valuation against 1/12',P.valuation(v.c[0]-exact,11))
from covering_qc_series import strassmann
c=[P('O(11^100)')]*200; c[0]=P(121); c[121]=P(1)
f=BSeries(P,11,c,Fraction(1,10000),Fraction(1985,1000),1)
print('generic envelope finite-window example',strassmann(11,f),
      'env(1331)',f.env(1331),'allowed coefficient 1 at index 1331 has valuation 0')
