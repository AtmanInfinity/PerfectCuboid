"""Independent rational q, period enclosure and finite-sum check for (109,30), E+.
Usage: python check_sixth.py /absolute/pari/prefix [B]
The default B=950000000 uses segmented arrays and a dynamic prime cache.
"""
import json,math,pathlib,subprocess,sys,time
from fractions import Fraction as F
P=pathlib.Path(sys.argv[1]).resolve()
here=pathlib.Path(__file__).resolve().parent
reuse='--reuse' in sys.argv
B=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2]!='--reuse' else 950_000_000
from intervals import *
pi=pi_bounds()
m,n=109,30
U=m*m-n*n;V=2*m*n;W=m*m+n*n;R=U+V
e,f,g=2*W*R,-2*W*R,W*W+R*R
coef=[0,-e-f-g,0,e*f+e*g+f*g,-e*f*g]
gp=P/'bin/gp'
cmd=f'E=ellinit({coef});M=ellminimalmodel(E);print("MODEL|",M[1..5]);print("N|",ellglobalred(M)[1]);print("ROOT|",ellrootno(M));print("TORS|",elltors(M)[1]);print("OMEGA|",abs(M.omega[1])*(if(M.disc>0,2,1)));\n'
p=subprocess.run([str(gp),'-fq'],input='default(realprecision,70);\n'+cmd,text=True,capture_output=True,check=True)
v=dict(l.split('|',1) for l in p.stdout.splitlines() if '|' in l)
model=v['MODEL'];N=int(v['N']);tors=int(v['TORS']);assert int(v['ROOT'])==1
# Model has a1=a3=0 and three rational roots.
import ast
aa=ast.literal_eval(model);assert aa[0]==aa[2]==0
import sympy as sp
x=sp.Symbol('x');roots=sorted((F(int(z.p),int(z.q)) for z in sp.polys.polytools.all_roots(sp.Poly(x**3+aa[1]*x**2+aa[3]*x+aa[4],x))),reverse=True)
assert len(roots)==3 and roots[0]>roots[1]>roots[2]
e1,e2,e3=roots
sl,sh=sqrtlo(e1-e3),sqrthi(e1-e3)
al=ah=F(1);bl=sqrtlo((e1-e2)/(e1-e3));bh=sqrthi((e1-e2)/(e1-e3))
for _ in range(20):
    al,ah,bl,bh=down((al+bl)/2),up((ah+bh)/2),sqrtlo(al*bl),sqrthi(ah*bh)
# Both real components contribute for positive discriminant.
omega=(2*pi[0]/(sh*ah),2*pi[1]/(sl*bl))
rlo=2*pi[0]/sqrthi(F(N));rhi=2*pi[1]/sqrtlo(F(N))
qlo=exp_bounds(up(rhi))[0];qhi=exp_bounds(down(rlo))[1]
qd=(qlo*2**63).__floor__();assert qhi<F(qd+1,2**63)
qh=F(qd+1,2**63)
tail=4*powup(qh,B+1)/(1-qh)
exe=here/'independent-sum-bin'
t=time.monotonic()
if reuse:
    old=json.loads((here/'sixth-result.json').read_text())
    assert old['B']==B and old['conductor']==N and old['qd']==qd
    values={'S':old['S'],'ABSUM':old['absum']}
    stderr=old['stderr'];elapsed=old['seconds']
else:
    subprocess.run(['gcc','-O3','-std=c11','-D_DEFAULT_SOURCE','-fno-fast-math','-I'+str(P/'include'),str(here/'independent_segment.c'),'-L'+str(P/'lib'),'-Wl,-rpath,'+str(P/'lib'),'-lpari','-lgmp','-lm','-o',str(exe)],check=True)
    with (here/'sixth-kernel.log').open('w') as log:
        z=subprocess.run([str(exe),str(N),str(B),str(qd),model],stdout=subprocess.PIPE,stderr=log,text=True,check=True,timeout=7200)
    values=dict(l.split(' ',1) for l in z.stdout.splitlines())
    stderr=(here/'sixth-kernel.log').read_text();elapsed=round(time.monotonic()-t,2)
S=F(values['S']);A=F(values['ABSUM']);u=F(1,2**64)
# 20(B+2)u covers q displacement, multiplication and summation for B<=10^9.
rounding=20*(B+2)*u*A*(1+F(1,10**18))+abs(S)/10**20
lo,hi=S-tail-rounding,S+tail+rounding
assert lo>0
ratio=(lo/omega[1],hi/omega[0])
kl,kh=ratio[0]*tors**2,ratio[1]*tors**2
def dec(v):
    from decimal import Decimal,localcontext
    with localcontext() as c:
        c.prec=35
        return str(Decimal(v.numerator)/Decimal(v.denominator))
result=dict(m=m,n=n,curve='e_plus',original_coefficients=coef,model=aa,conductor=N,root_number=int(v['ROOT']),torsion=tors,
    B=B,qd=qd,S=values['S'],absum=values['ABSUM'],tail=dec(tail),rounding=dec(rounding),
    L=[dec(lo),dec(hi)],omega=[dec(x) for x in omega],pari_omega=v['OMEGA'],
    ratio=[dec(x) for x in ratio],k_interval=[dec(kl),dec(kh)],
    integer_candidate_range=[math.ceil(kl),math.floor(kh)],
    integer_candidate_count=max(0,math.floor(kh)-math.ceil(kl)+1),seconds=elapsed,
    qd_enclosure_verified=True,positive=lo>0,stderr=stderr,command=[str(exe),str(N),str(B),str(qd),model])
(here/'sixth-result.json').write_text(json.dumps(result,indent=2)+'\n')
exe.unlink(missing_ok=True)
print(json.dumps({k:result[k] for k in ['S','tail','rounding','L','omega','k_interval','integer_candidate_range','integer_candidate_count','seconds']},indent=2))
