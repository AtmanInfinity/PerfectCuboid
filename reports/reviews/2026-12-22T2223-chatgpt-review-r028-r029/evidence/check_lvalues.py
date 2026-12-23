"""Independent segmented sum with repository apgen coefficients. PARI spot checks are separate."""
import ast,csv,json,math,os,pathlib,subprocess,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from fractions import Fraction as F
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
import sympy as sp
from intervals import *
h=pathlib.Path(__file__).resolve().parent
repo=pathlib.Path(os.environ.get('REPO',h.parent/'repo')).resolve()
gp=os.environ.get('GP','gp')
def dec(x,mode):
 with localcontext() as c:
  c.prec=28;c.rounding=mode
  return str(Decimal(x.numerator)/Decimal(x.denominator))
def pair(a,b):return [dec(a,ROUND_FLOOR),dec(b,ROUND_CEILING)]
def gp_run(code):
 p=subprocess.run([gp,'-fq'],input=code,text=True,capture_output=True,check=True,timeout=120)
 if p.stderr.strip():raise RuntimeError(p.stderr)
 return p.stdout
def model(r):
 m,n=int(r['m']),int(r['n']);c=r['curve'];u=m*m-n*n;v=2*m*n;w=m*m+n*n
 if c in ('uv','uw'):
  a,b=(u,v) if c=='uv' else (u,w); roots=[0,(a-b)**2,(a+b)**2]
 elif c in ('e_plus','e_minus'):
  z=u+v if c=='e_plus' else u-v;roots=[2*w*z,-2*w*z,w*w+z*z]
 else:raise ValueError(c)
 a,b,d=roots;co=[0,-a-b-d,0,a*b+a*d+b*d,-a*b*d]
 out=gp_run(f'E=ellminimalmodel(ellinit({co}));print("MODEL|",E[1..5]);print("N|",ellglobalred(E)[1]);print("ROOT|",ellrootno(E));print("TORS|",elltors(E)[1]);print("B|",[E.b2,E.b4,E.b6]);print("C|",[E.c4,E.c6]);')
 z=dict(l.split('|',1) for l in out.splitlines() if '|' in l)
 return z
def process(r):
 start=time.monotonic();z=model(r);N=int(z['N']);t=int(z['TORS']);root=int(z['ROOT']);assert N==int(r['conductor']) and root==1
 assert t==(4 if r['curve'] in ('uv','uw') else 8)
 b2,b4,b6=ast.literal_eval(z['B']);x=sp.Symbol('x')
 rr=sp.polys.polytools.ground_roots(4*x**3+b2*x*x+2*b4*x+b6,x)
 roots=sorted((F(int(y.p),int(y.q)) for y in rr),reverse=True);assert len(roots)==3
 e1,e2,e3=roots;sl,sh=sqrtlo(e1-e3),sqrthi(e1-e3)
 al=ah=F(1);bl=sqrtlo((e1-e2)/(e1-e3));bh=sqrthi((e1-e2)/(e1-e3))
 for _ in range(20):al,ah,bl,bh=down((al+bl)/2),up((ah+bh)/2),sqrtlo(al*bl),sqrthi(ah*bh)
 pi=pi_bounds();ol,oh=2*pi[0]/(sh*ah),2*pi[1]/(sl*bl)
 xl=2*pi[0]/sqrthi(F(N));xh=2*pi[1]/sqrtlo(F(N))
 qlo=exp_bounds(up(xh))[0];qhi=exp_bounds(down(xl))[1]
 qd=(qlo*2**63).__floor__();assert qhi<F(qd+1,2**63)
 qh=F(qd+1,2**63);B=int(r['terms'])
 if os.environ.get('TIGHT'):
  rate=2*math.pi/math.sqrt(N);target=float(ol)/(t*t*100)
  B=max(B,math.ceil(math.log(4/(-math.expm1(-rate))/target)/rate))
 T=4*powup(qh,B+1)/(1-qh)
 c4,c6=ast.literal_eval(z['C']); er=list(sp.polys.polytools.ground_roots(x**3-27*c4*x-54*c6,x));assert len(er)==3
 special=ast.literal_eval(gp_run(f'print(factor(abs({N}))[,1]~)\n').strip().replace('~','')) if False else None
 # Discriminant primes include all bad primes of the minimal model.
 special=ast.literal_eval(gp_run(f'E=ellinit({z["MODEL"]});v=Set(concat([2,3],Vec(factor(abs(E.disc))[,1])));print(vector(#v,i,[v[i],ellap(E,v[i])]))\n').strip())
 apgen=repo/'src/lcert/apgen.c';exe=h/'apgen'
 head=[str(exe),'-r',*map(str,er),str(c4),str(c6),str(t),'2',str(B)]
 for p,a in special:
  if p<=B:head.extend([str(p),str(a)])
 with open(h/f'apgen-{r["m"]}-{r["n"]}-{r["curve"]}.err','w') as err:
  p=subprocess.Popen(head,stdout=subprocess.PIPE,stderr=err)
  try:
   s=subprocess.run([str(h/'independent-sum'),str(B),str(N),str(qd)],stdin=p.stdout,text=True,capture_output=True,timeout=2400)
   p.stdout.close();rc=p.wait(timeout=60)
  except BaseException:
   p.kill();p.wait();raise
 if s.returncode or rc:raise RuntimeError(f'sum={s.returncode}, apgen={rc}, {s.stderr}')
 vals=dict(l.split(' ',1) for l in s.stdout.splitlines());S=F(vals['S']);A=F(vals['A'])
 R=64*(B+2)*F(1,2**64)*A*(1+F(1,10**18))+abs(S)/10**20
 lo,hi=S-T-R,S+T+R
 kl,kh=lo/oh*t*t,hi/ol*t*t
 # Separate high-precision PARI evaluation, not used as a rigorous bound.
 pari_l=None
 out=dict(m=int(r['m']),n=int(r['n']),curve=r['curve'],model=ast.literal_eval(z['MODEL']),N=N,torsion=t,root_number=root,B=B,
  S=vals['S'],A=vals['A'],tail_upper=dec(T,ROUND_CEILING),rounding_upper=dec(R,ROUND_CEILING),
  L=pair(lo,hi),omega=pair(ol,oh),k_interval=pair(kl,kh),integer_range=[math.ceil(kl),math.floor(kh)],
  nonzero=lo>0 or hi<0,stored_S=r['S'],stored_round=r['round_bound'],pari_ellL1=pari_l,seconds=round(time.monotonic()-start,1))
 print('DONE',out['m'],out['n'],out['curve'],out['nonzero'],out['integer_range'],out['seconds'],flush=True)
 return out
rows=list(csv.DictReader(open(repo/'data/lvalues/lcert_c18_batch2_m151_250.csv')))
rows=sorted((r for r in rows if r['certified']=='True'),key=lambda r:int(r['terms']))[:int(os.environ.get('SAMPLE','10'))]
rows+=list(r for r in csv.DictReader(open(repo/'data/lvalues/lcert_c18_large_m101_150.csv')) if r['certified']=='True')
if os.environ.get('TIGHT'):rows=rows[:1]
if os.environ.get('RETRY'):
 retry=json.loads((h/'lvalue-retry-list.json').read_text())['errors'];keys={(int(e['row']['m']),int(e['row']['n']),e['row']['curve']) for e in retry};rows=[r for r in rows if (int(r['m']),int(r['n']),r['curve']) in keys]
results=[];errors=[]
with ThreadPoolExecutor(max_workers=int(os.environ.get('WORKERS','3'))) as ex:
 fs={ex.submit(process,r):r for r in rows}
 for f in as_completed(fs):
  try:results.append(f.result())
  except Exception as e:errors.append(dict(row=fs[f],error=repr(e)));print('ERROR',repr(e),flush=True)
  (h/('lvalue-tight.json' if os.environ.get('TIGHT') else 'lvalue-retry.json' if os.environ.get('RETRY') else 'lvalue-results.json')).write_text(json.dumps(dict(results=results,errors=errors,requested=len(rows)),indent=2)+'\n')
