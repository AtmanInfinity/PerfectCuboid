#!/usr/bin/env python3
"""Independently sum central L values with a conservative arithmetic error bound.
Requires PARI for exact prime traces and conductor, GCC, and IEEE extended long double.
"""
import os,sys,math,json,csv,subprocess,tempfile
from pathlib import Path
from decimal import Decimal as D,Context,ROUND_FLOOR,ROUND_CEILING
from fractions import Fraction
import cypari2
R=Path(os.environ['REPO']); O=Path(os.environ['OUTPUT'])
lo=Context(prec=50,rounding=ROUND_FLOOR); hi=Context(prec=50,rounding=ROUND_CEILING)
def dec(f,c): return c.divide(D(f.numerator),D(f.denominator))
def atan(n,k=60):
 s=sum((Fraction((-1)**j,(2*j+1)*n**(2*j+1)) for j in range(k)),Fraction(0))
 t=s+Fraction((-1)**k,(2*k+1)*n**(2*k+1))
 return min(s,t),max(s,t)
a,b=atan(5);c,d=atan(239)
pil=dec(16*a-4*d,lo);pih=dec(16*b-4*c,hi)
def qb(N):
 sl=lo.next_minus(lo.sqrt(D(N)));sh=hi.next_plus(hi.sqrt(D(N)))
 return lo.next_minus(lo.exp(lo.divide(lo.multiply(D(-2),pih),sl))),hi.next_plus(hi.exp(hi.divide(hi.multiply(D(-2),pil),sh)))
def power_hi(q,n):
 v=D(1)
 while n:
  if n&1: v=hi.multiply(v,q)
  q=hi.multiply(q,q);n//=2
 return v
P=cypari2.Pari();P.allocatemem(256000000,1500000000)
def curve(m,n,c):
 u,v,w=m*m-n*n,2*m*n,m*m+n*n
 a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c]
 return P.ellinit([0,-2*(a*a+b*b),0,(a*a-b*b)**2,0])
mode=sys.argv[1]
if mode in ('e3all','e3part'):
 with (R/'data/lvalues/e3_lcert_m2_150.csv').open() as f: rows=list(csv.DictReader(f))
 if mode=='e3part':
  start,stop=map(int,sys.argv[2:4]); rows=rows[start:stop]
  mode=f'e3part-{start}-{stop}'
elif mode=='r016':
 keys={(r['m'],r['n'],c['curve']) for r in json.loads((O/'r016-sample.json').read_text()) for c in r['checks']}
 with (R/'data/lvalues/lcert_m101_150.csv').open() as f:
  rows=[r for r in csv.DictReader(f) if (int(r['m']),int(r['n']),r['curve']) in keys]
elif mode=='extra-uw':
 rows=[]
 for line in (O/'triage-pool.jsonl').read_text().splitlines():
  v=json.loads(line)
  if v['curve']=='uw' and not v['attempted']:
   E=curve(v['m'],v['n'],'uw'); N=int(P.ellglobalred(E)[0])
   t=2*math.pi/math.sqrt(N); B=math.ceil(math.log(4/(-math.expm1(-t))/.001)/t)
   rows.append(dict(m=v['m'],n=v['n'],curve='uw',conductor=N,terms=B,certified=None,S=None))
elif mode=='core':
 rows=[json.loads(s) for s in (O/'lcheck-core.jsonl').read_text().splitlines()]
 rows=[dict(r,conductor=r['N'],terms=r['B'],certified=str(r['certified']),S=r['S']) for r in rows]
else: raise ValueError(mode)
u=D(2)**-64
with tempfile.TemporaryDirectory() as td:
 exe=str(Path(td)/'sum')
 subprocess.run(['gcc','-O2','-fno-fast-math','-ffp-contract=off','-fexcess-precision=standard',
                 str(O/'independent_sum.c'),'-lm','-o',exe],check=True)
 with (O/('independent-'+mode+'.jsonl')).open('w') as f:
  for i,r in enumerate(rows):
   m,n,c=int(r['m']),int(r['n']),r['curve'];B=int(r['terms']);E=curve(m,n,c)
   N=int(P.ellglobalred(E)[0]); assert N==int(r['conductor']) and int(P.ellrootno(E))==1
   ql,qh=qb(N); num,den=ql.as_integer_ratio(); Q=(num*(1<<63))//den
   assert Q>=1<<62 and hi.subtract(hi.multiply(qh,D(1<<63)),D(Q))<2
   assert B<1000000000 and D(B)*u<D('0.001') and power_hi(qh,B)>D('1e-100')
   aps=P('(E,B)->my(v=vectorsmall(primepi(B)),i=0);forprime(p=2,B,v[i++]=ellap(E,p));v')(E,B)
   inp=f'{N} {B} {Q}\n'+' '.join(str(int(x)) for x in aps)+'\n'
   z=subprocess.run([exe],input=inp,text=True,capture_output=True,check=True)
   S,M=map(D,z.stdout.split())
   # Conservative bound for dyadic q approximation, recurrence, products and naive summation.
   err=hi.multiply(hi.multiply(D(32*(B+2)),u),M)
   tail=hi.divide(hi.multiply(D(4),power_hi(qh,B+1)),lo.subtract(D(1),qh))
   low=lo.subtract(lo.subtract(S,err),tail); high=hi.add(hi.add(S,err),tail)
   result=dict(m=m,n=n,curve=c,N=N,B=B,sum=str(S),round_upper=str(err),tail_upper=str(tail),
     L_lower=str(low),L_upper=str(high),nonzero=low>0 or high<0,
     recorded_certified=(None if r['certified'] is None else str(r['certified'])=='True'),recorded_S=(None if r['S'] is None else str(r['S'])))
   f.write(json.dumps(result)+'\n');f.flush()
   if (i+1)%25==0 or i+1==len(rows): print(mode,i+1,'/',len(rows),flush=True)
