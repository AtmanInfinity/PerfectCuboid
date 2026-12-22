"""Combine two independently accumulated ranges and enclose the sixth L-value.
Run after check_sixth.py PREFIX 529573709 and the tail command in README.
The two sums are combined as exact decimal fractions.
"""
import ast,json,math,pathlib,sys
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
from fractions import Fraction as F
from intervals import *
import sympy as sp
here=pathlib.Path(__file__).resolve().parent
first=json.loads((here/'sixth-result.json').read_text())
assert first['B']==529573709 and first['conductor']==32164244885763480
assert (here/'sixth-tail.exit').read_text().strip()=='0'
tailvals=dict(l.split(' ',1) for l in (here/'sixth-tail.out').read_text().splitlines())
assert set(tailvals)=={'S','ABSUM'}
B=950000000;N=first['conductor'];qd=first['qd']
assert qd==9223371713720589121
S1,S2=F(first['S']),F(tailvals['S'])
A1,A2=F(first['absum']),F(tailvals['ABSUM'])
assert A1>0 and A2>0
S=S1+S2;A=A1+A2;u=F(1,2**64)
rounding=20*(B+2)*u*A*(1+F(1,10**18))+(abs(S1)+abs(S2))/10**20
pi=pi_bounds()
rlo=2*pi[0]/sqrthi(F(N));rhi=2*pi[1]/sqrtlo(F(N))
qlo=exp_bounds(up(rhi))[0];qhi=exp_bounds(down(rlo))[1]
assert (qlo*2**63).__floor__()==qd and qhi<F(qd+1,2**63)
qh=F(qd+1,2**63)
T=4*powup(qh,B+1)/(1-qh)
lo,hi=S-T-rounding,S+T+rounding
assert lo>0
aa=first['model'];assert aa[0]==aa[2]==0
x=sp.Symbol('x')
roots=sorted((F(int(z.p),int(z.q)) for z in sp.polys.polytools.all_roots(sp.Poly(x**3+aa[1]*x**2+aa[3]*x+aa[4],x))),reverse=True)
e1,e2,e3=roots
sl,sh=sqrtlo(e1-e3),sqrthi(e1-e3)
al=ah=F(1);bl=sqrtlo((e1-e2)/(e1-e3));bh=sqrthi((e1-e2)/(e1-e3))
for _ in range(20):
    al,ah,bl,bh=down((al+bl)/2),up((ah+bh)/2),sqrtlo(al*bl),sqrthi(ah*bh)
ol,oh=2*pi[0]/(sh*ah),2*pi[1]/(sl*bl)
rl,rh=lo/oh,hi/ol
tors=first['torsion'];kl,kh=rl*tors**2,rh*tors**2
def dec(v,mode):
    with localcontext() as c:
        c.prec=35;c.rounding=mode
        return str(Decimal(v.numerator)/Decimal(v.denominator))
def pair(a,b):return [dec(a,ROUND_FLOOR),dec(b,ROUND_CEILING)]
out=dict(curve='e_plus',m=109,n=30,model=aa,conductor=N,root_number=first['root_number'],
 torsion=tors,qd=qd,ranges=[[1,first['B']],[first['B']+1,B]],
 S1=first['S'],S2=tailvals['S'],A1=first['absum'],A2=tailvals['ABSUM'],
 tail_upper=dec(T,ROUND_CEILING),rounding_upper=dec(rounding,ROUND_CEILING),
 L=pair(lo,hi),omega=pair(ol,oh),ratio=pair(rl,rh),k_interval=pair(kl,kh),
 integer_candidates=list(range(math.ceil(kl),math.floor(kh)+1)),
 note='k interval is a consistency check. An exact BSD equality is not inferred.')
(here/'sixth-combined.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
