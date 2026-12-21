"""Exact decimal inequalities, rational exponential bounds, curve metadata, and independent fixed-point L sample."""
from fractions import Fraction as F
from math import isqrt
from array import array
import csv,sys
sys.path.insert(0,'review20/src')
from cypari2 import Pari
from lcert_census import curve_for,EXPECTED_TORSION
P=Pari(); P.allocatemem(100000000,1000000000)
def atan_bounds(z,n=65):
 a=sum(((-1)**j * z**(2*j+1)/ (2*j+1) for j in range(n)),F(0))
 b=a+(-1)**n*z**(2*n+1)/(2*n+1)
 return min(a,b),max(a,b)
a,b=atan_bounds(F(1,5)); c,d=atan_bounds(F(1,239))
pilo,pihi=16*a-4*d,16*b-4*c
def qbounds(N):
 D=1<<256; s=isqrt(N*D*D)
 lo,hi=F(s,D),F(s+1,D)
 xl,xh=2*pilo/hi,2*pihi/lo
 def expb(x):
  v=F(1); t=F(1)
  for i in range(1,15):
   t*= -x/i;v+=t
  return v-t*x/15,v
 return expb(xh)[0],expb(xl)[1]
D=1<<128
def ceilf(x):return -(-x.numerator//x.denominator)
def mulup(a,b):return (a*b+D-1)//D
def powup(a,n):
 r=D
 while n:
  if n&1:r=mulup(r,a)
  a=mulup(a,a);n//=2
 return r
rows=[]
for fn in ['covering_lcert_m101_150.csv','covering_lcert_r019_m101_150.csv']:
 with open('review20/data/lvalues/'+fn) as f:
  rows.extend(csv.DictReader(f))
for r in rows:
 m,n=int(r['m']),int(r['n']); name=r['curve'];N=int(r['conductor']);B=int(r['terms'])
 E=P.ellminimalmodel(curve_for(P,m,n,name))
 actualN=int(P.ellglobalred(E)[0]);tors=int(P.elltors(E)[0]);root=int(P.ellrootno(E))
 assert actualN==N and tors==EXPECTED_TORSION[name] and root==1,(m,n,name,actualN,N,tors,root)
 ql,qh=qbounds(N); q63=int(ql*(1<<63))
 assert q63==int(qh*(1<<63))
 q_up=ceilf(qh*D)
 tail=F(4*powup(q_up,B+1),D-q_up)
 assert tail<=F(r['tail_bound']),(m,n, 'tail',float(tail),r['tail_bound'])
 ok=abs(F(r['S']))>F(r['tail_bound'])+F(r['round_bound'])
 assert ok==(r['certified']=='True')
 print('row',m,n,name,'N',N,'tors',tors,'w',root,'tail_verified',True,'inequality',ok,flush=True)
print('all rows',len(rows),flush=True)
r=next(r for r in rows if (r['m'],r['n'],r['curve'])==('102','43','e_tr'))
N=int(r['conductor']);B=int(r['terms']);E=P.ellminimalmodel(curve_for(P,102,43,'e_tr'))
ql,qh=qbounds(N);D=1<<96;Q=int(ql*D);assert Q==int(qh*D)
spf=array('I',[0])*(B+1)
for p in range(2,isqrt(B)+1):
 if not spf[p]:
  for j in range(p*p,B+1,p):
   if not spf[j]:spf[j]=p
ap=P("(E,B)->my(v=vectorsmall(primepi(B)),i=0); forprime(p=2,B,v[i++]=ellap(E,p)); v")(E,B)
aps=iter(map(int,ap))
a=array('q',[0])*(B+1);a[1]=1
for p in range(2,B+1):
 if not spf[p]:
  spf[p]=p;apv=next(aps);a[p]=apv
  z=p;prev2,prev=1,apv
  while z<=B//p:
   z*=p;cur=apv*prev-(0 if N%p==0 else p*prev2)
   a[z]=cur;prev2,prev=prev,cur
for n in range(2,B+1):
 p=spf[n];m=n;pe=1
 while m%p==0:m//=p;pe*=p
 if m!=1:a[n]=a[pe]*a[m]
power=D;S=0
for n in range(1,B+1):
 power=power*Q//D
 S+=(2*a[n]*power)//n
# Each q^n approximation error <= 2n/D; |2a_n/n| <= 4; term floor < 1/D.
err=F(4*B*(B+1)+B,D)
diff=abs(F(S,D)-F(r['S']))
print('sample',102,43,'B',B,'S_fixed',float(F(S,D)),'recorded',r['S'],'difference',float(diff),'fixed_error',float(err),'recorded_round_bound',r['round_bound'],flush=True)
assert diff+err<F(r['round_bound'])
