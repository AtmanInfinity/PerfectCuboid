"""Independent finite-field validation of apcert output using Python integers."""
import pathlib,subprocess,json,math
from cypari2 import Pari
import sympy as sp
p=Pari();h=pathlib.Path(__file__).resolve().parent
O=None
def add(P,Q,A,l):
 if P is O:return Q
 if Q is O:return P
 x,y=P;u,v=Q
 if x==u and (y+v)%l==0:return O
 s=((3*x*x+A)*pow(2*y,-1,l) if x==u else (v-y)*pow(u-x,-1,l))%l
 z=(s*s-x-u)%l
 return z,(s*(x-z)-y)%l
def mul(P,n,A,l):
 out=O
 while n:
  if n&1:out=add(out,P,A,l)
  P=add(P,P,A,l);n>>=1
 return out
def verify(co,l,x,y,a):
 a1,a2,a3,a4,a6=co;b2=a1*a1+4*a2;b4=2*a4+a1*a3;b6=a3*a3+4*a6
 c4=b2*b2-24*b4;c6=-b2**3+36*b2*b4-216*b6
 A=(-c4*pow(48,-1,l))%l;B=(-c6*pow(864,-1,l))%l
 X=(x+b2*pow(12,-1,l))%l;Y=(y+(a1*x+a3)*pow(2,-1,l))%l
 assert (Y*Y-X**3-A*X-B)%l==0
 N=l+1-a;assert N>0 and mul((X,Y),N,A,l) is O
 m=N
 for q,e in sp.factorint(N).items():
  for _ in range(e):
   if mul((X,Y),m//q,A,l) is O:m//=q
   else:break
 assert N%m==0 and N-m<l+1<N+m
 assert (N-m-l-1)**2>4*l and (N+m-l-1)**2>4*l
 return m
curves=[[0,0,0,-1,0],[1,1,1,-10,-10],[0,-6,0,1,0]]
out=[]
for co in curves:
 E=p.ellinit(co)
 for lo,hi in [(5,2000),(100000,101000),(2**32-1200,2**32-200)]:
  primes=list(sp.primerange(lo,hi+1));aps=[int(p.ellap(E,l)) for l in primes]
  run=subprocess.run([str(h/'apcert'),*map(str,co),str(lo),str(hi)],input=' '.join(map(str,aps)),text=True,capture_output=True,check=True)
  lines=[x.split() for x in run.stdout.splitlines()];assert len(lines)==len(primes)
  passed=0;skip=0
  for (l,x,y,a),prime,ref in zip(lines,primes,aps):
   assert int(l)==prime and int(a)==ref
   if x=='-':skip+=1;continue
   verify(co,prime,int(x),int(y),int(a));passed+=1
  out.append(dict(model=co,lo=lo,hi=hi,primes=len(primes),verified=passed,skipped=skip))
(h/'witness-results.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS',sum(x['verified'] for x in out),'skipped',sum(x['skipped'] for x in out))
