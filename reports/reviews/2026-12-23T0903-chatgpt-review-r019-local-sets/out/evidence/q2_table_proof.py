"""Check the algebraic q=2 inclusion argument on every requested fiber.
Tables transcribed from Bianchi [bianchi2020, Prop. 2.4, Table 1].
"""
import csv,json,sys,math,itertools
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path('source/src').resolve()))
from fiber_curves import new_pari
from covering_qc import curve_spec,build_quotients,exact_local_W_q
from covering_qc_localsets import vq
p=new_pari(10**9,38)
D=Path('source/data/census');rd=lambda f:list(csv.DictReader((D/f).open()))
op={(r['m'],r['n']) for r in rd('open_fibers_m101_150.csv')}
spec=[(int(r['m']),int(r['n']),r['family']) for f in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv'] for r in rd(f) if r['excluded']=='True' and (r['m'],r['n']) in op]
def table(E):
 lr=p.elllocalred(E,2);kod=int(lr[1]);tam=int(lr[3])
 if kod==1 or tam==1:return {F(0)}
 if kod>4:
  n=kod-4;split=int(p.ellap(E,2))==1
  bad={F(-i*(n-i),n) for i in range(1,n//2+1)} if split else {F(-n,4)}
 elif kod in (3,4,-4,-3):
  bad={{3:F(-1,2),4:F(-2,3),-4:F(-4,3),-3:F(-3,2)}[kod]}
 elif kod<=-5 or kod==-1:
  n=0 if kod==-1 else -kod-4
  bad={F(-1)} if tam==2 else {F(-1),F(-(n+4),4)}
 else:raise ValueError((kod,tam))
 return bad|{F(0)}
out=open('out/evidence/q2-table-proof.jsonl','w')
for m,n,f in spec:
 c,rs,ks,_=curve_spec(m,n,f);rs=tuple(map(F,rs));c=F(c)
 _,E1,ch1,_,E2,ch2=build_quotients(p,int(c),tuple(map(int,rs)))
 u1,r1,u2,r2=map(lambda a:F(str(a)),(ch1[0],ch1[1],ch2[0],ch2[1]))
 W1,W2=table(E1),table(E2)
 for k in ks[:2]:
  rk=rs[k];ri,rj=[r for j,r in enumerate(rs) if j!=k]
  K=c*(rk-ri)*(rk-rj)
  a1=(c*rk-r1)/u1**2;b1=K/u1**2
  a2=(-c*ri*rj+K-r2)/u2**2;b2=K*rk/u2**2
  A1,A2=vq(b1,2),vq(b2,2)
  assert vq(a1,2)>=0 and vq(a2,2)>=0 and A1>=0 and A2>=0 and vq(rk,2)==0
  calculated={a-b for a in W1 for b in W2}|{F(A2-A1)}
  if A1<A2:calculated|={F(j)-b for j in range(1,A2-A1+1) for b in W2}
  if A2<A1:calculated|={a-F(j) for j in range(1,A1-A2+1) for a in W1}
  target=set(exact_local_W_q(p,E1,ch1,E2,ch2,int(c),tuple(map(int,rs)),k,2))
  assert calculated<=target,(m,n,k,calculated-target)
  out.write(json.dumps(dict(m=m,n=n,family=f,k=k,A=[A1,A2],a_valuations=[vq(a1,2),vq(a2,2)],W=[sorted(map(str,W1)),sorted(map(str,W2))],inclusion=True))+'\n')
