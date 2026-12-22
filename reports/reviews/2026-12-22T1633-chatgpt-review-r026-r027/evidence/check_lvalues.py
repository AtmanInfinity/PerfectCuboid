"""Independent R-027 sample. PARI ellanQ_zv and a separate C summation.
Usage: python check_lvalues.py REPO PARI_PREFIX [--workers via PC_WORKERS].
"""
import ast,csv,json,math,os,pathlib,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
import sympy as sp
from intervals import *
repo,P=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:3]);h=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader((repo/'data/lvalues/lcert_c18_batch1_m151_250.csv').open()))
cert=[r for r in rows if r['certified']=='True']
chosen=[]
# One least-cost example from each curve family, then least-cost remaining examples.
for c in ('uv','uw','e_plus','e_minus'):
 chosen.append(min((r for r in cert if r['curve']==c),key=lambda r:int(r['terms'])))
rest=sorted((r for r in cert if r not in chosen),key=lambda r:int(r['terms']))
chosen.extend(rest[:16])
chosen.sort(key=lambda r:int(r['terms']))
assert len(chosen)==len({(r['m'],r['n'],r['curve']) for r in chosen})==20
def dec(x,mode):
 with localcontext() as c:
  c.prec=28;c.rounding=mode
  return str(Decimal(x.numerator)/Decimal(x.denominator))
def pair(a,b):return [dec(a,ROUND_FLOOR),dec(b,ROUND_CEILING)]
def process(row):
 m,n=int(row['m']),int(row['n']);c=row['curve'];u=m*m-n*n;v=2*m*n;w=m*m+n*n
 if c in ('uv','uw'):
  a,b=(u,v) if c=='uv' else (u,w);roots=[0,(a-b)**2,(a+b)**2]
 else:
  r=u+v if c=='e_plus' else u-v;roots=[2*w*r,-2*w*r,w*w+r*r]
 a,b,d=roots;co=[0,-a-b-d,0,a*b+a*d+b*d,-a*b*d]
 gp=f'E=ellminimalmodel(ellinit({co}));print("MODEL|",E[1..5]);print("N|",ellglobalred(E)[1]);print("ROOT|",ellrootno(E));print("TORS|",elltors(E)[1]);print("B2|",E.b2);print("B4|",E.b4);print("B6|",E.b6);\n'
 p=subprocess.run([str(P/'bin/gp'),'-fq'],input=gp,text=True,capture_output=True,check=True,timeout=60)
 z=dict(l.split('|',1) for l in p.stdout.splitlines() if '|' in l)
 if p.stderr.strip():raise RuntimeError(p.stderr)
 N=int(z['N']);tors=int(z['TORS']);assert N==int(row['conductor']) and int(z['ROOT'])==1
 assert tors==(4 if c in ('uv','uw') else 8)
 pi=pi_bounds();rlo=2*pi[0]/sqrthi(F(N));rhi=2*pi[1]/sqrtlo(F(N))
 qlo=exp_bounds(up(rhi))[0];qhi=exp_bounds(down(rlo))[1]
 qd=(qlo*2**63).__floor__();assert qhi<F(qd+1,2**63)
 qh=F(qd+1,2**63)
 # Period of the Neron differential over both real components.
 b2,b4,b6=map(lambda k:int(z[k]),('B2','B4','B6'));x=sp.Symbol('x')
 rr=sp.polys.polytools.ground_roots(4*x**3+b2*x*x+2*b4*x+b6,x)
 roots=sorted((F(int(y.p),int(y.q)) for y in rr),reverse=True);assert len(roots)==3
 e1,e2,e3=roots;sl,sh=sqrtlo(e1-e3),sqrthi(e1-e3)
 al=ah=F(1);bl=sqrtlo((e1-e2)/(e1-e3));bh=sqrthi((e1-e2)/(e1-e3))
 for _ in range(20):
  al,ah,bl,bh=down((al+bl)/2),up((ah+bh)/2),sqrtlo(al*bl),sqrthi(ah*bh)
 ol,oh=2*pi[0]/(sh*ah),2*pi[1]/(sl*bl)
 # Target tail below one thousandth of the spacing Omega/t^2.
 target=float(ol)/(tors*tors*1000);r=2*math.pi/math.sqrt(N)
 B=max(int(row['terms']),math.ceil(math.log(4/(-math.expm1(-r))/target)/r))
 assert B<=10**9
 T=4*powup(qh,B+1)/(1-qh)
 model=z['MODEL'];start=time.monotonic()
 cmd=[str(h/'lvalue-sum-bin'),str(B),str(qd),model]
 run=subprocess.run(cmd,text=True,capture_output=True,check=True,timeout=900)
 vals=dict(l.split(' ',1) for l in run.stdout.splitlines())
 S=F(vals['S']);A=F(vals['A']);R=20*(B+2)*F(1,2**64)*A*(1+F(1,10**18))+abs(S)/10**20
 lo,hi=S-T-R,S+T+R
 kl,kh=lo/oh*tors**2,hi/ol*tors**2
 oldB=int(row['terms']);oldT=4*powup(qh,oldB+1)/(1-qh)
 oldS=F(row['S']);oldR=F(row['round_bound'])
 agrees=abs(S-oldS)<=T+R+oldT+oldR+abs(oldS)/2**52
 return dict(m=m,n=n,curve=c,model=ast.literal_eval(model),N=N,torsion=tors,root_number=1,
  stored_B=oldB,B=B,qd=qd,S=vals['S'],A=vals['A'],tail_upper=dec(T,ROUND_CEILING),
  rounding_upper=dec(R,ROUND_CEILING),L=pair(lo,hi),omega=pair(ol,oh),k_interval=pair(kl,kh),
  integer_range=[math.ceil(kl),math.floor(kh)],nonzero=lo>0 or hi<0,agrees_with_stored=agrees,
  seconds=round(time.monotonic()-start,2),stderr=run.stderr)
out=[];errors=[]
with ThreadPoolExecutor(max_workers=int(os.environ.get('PC_WORKERS','2'))) as pool:
 fs=[(r,pool.submit(process,r)) for r in chosen]
 for r,f in fs:
  try:
   a=f.result();out.append(a);print(a['m'],a['n'],a['curve'],a['B'],a['nonzero'],a['integer_range'],flush=True)
  except Exception as e:
   errors.append(dict(job={k:r[k] for k in ('m','n','curve')},error=repr(e)));print(errors[-1],flush=True)
(h/'lvalue-sample.json').write_text(json.dumps(dict(requested=20,completed=len(out),errors=errors,results=out),indent=2)+'\n')
