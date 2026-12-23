import csv,json,math,pathlib,os
from fractions import Fraction as F
from cypari2 import Pari
from intervals import *
p=Pari();r=pathlib.Path(os.environ['REPO']);h=pathlib.Path(__file__).resolve().parent
pi=pi_bounds()
def model(m,n,c):
 u=m*m-n*n;v=2*m*n;w=m*m+n*n
 if c in ('uv','uw','vw'):
  a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c];roots=[0,(a-b)**2,(a+b)**2]
 else:
  z=u+v if c=='e_plus' else u-v;roots=[2*w*z,-2*w*z,w*w+z*z]
 a,b,d=roots;return p.ellinit([0,-a-b-d,0,a*b+a*d+b*d,-a*b*d])
out=[]
for f in ['lcert_c18_batch2_m151_250.csv','lcert_c18_large_m101_150.csv']:
 for row in csv.DictReader((r/'data/lvalues'/f).open()):
  m,n,c=int(row['m']),int(row['n']),row['curve'];E=p.ellminimalmodel(model(m,n,c))
  N=int(p.ellglobalred(E)[0]);t=int(p.elltors(E)[0]);w=int(p.ellrootno(E));B=int(row['terms'])
  assert N==int(row['conductor']) and w==1 and t==(4 if c in ('uv','uw','vw') else 8)
  xl=2*pi[0]/sqrthi(F(N));xh=2*pi[1]/sqrtlo(F(N))
  qlo=exp_bounds(up(xh))[0];qhi=exp_bounds(down(xl))[1];qd=int(qlo*2**63)
  assert qhi<F(qd+1,2**63)
  qh=F(qd+1,2**63);T=4*powup(qh,B+1)/(1-qh)
  storedT=F(float(row['tail_bound']));S=F(row['S']);R=F(row['round_bound'])
  assert (abs(S)>storedT+R)==(row['certified']=='True')
  out.append(dict(file=f,m=m,n=n,curve=c,N=N,torsion=t,root=w,B=B,certified=row['certified']=='True',
   stored_tail_at_least_exact_upper=storedT>=T,tail_fraction_upper=float(T),S=row['S'],
   stored_margin=float(abs(S)-storedT-R)))
(h/'certificate-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print('Models',len(out),'certified',sum(x['certified'] for x in out),'tail rounded below',sum(not x['stored_tail_at_least_exact_upper'] for x in out))
