"""Independent quotient reconstruction from the three displayed sextics."""
import csv,json,collections,itertools,math,hashlib
from pathlib import Path
from cypari2 import Pari
from covering_qc import curve_spec,build_quotients
from sympy import factorint
root=Path(__file__).parent/'snapshot'
P=Pari();P.allocatemem(200_000_000,2_000_000_000,silent=True)
rs=list(csv.DictReader((root/'data/census/covering_qc_proved_m101_150.csv').open()))
primes=set()
def val(E):return tuple(str(E[i]) for i in (9,10)) # c4,c6
for r in rs:
 m,n=map(int,(r['m'],r['n']));u=m*m-n*n;v=2*m*n;w=m*m+n*n
 spec={'X_pm':(2,((u+v)**2,-(u+v)**2,(u-v)**2)),
       'X_puv':(-1,(w*w,(u-v)**2,2*w*w)),
       'X_muv':(-1,(w*w,(u+v)**2,2*w*w))}
 c,roots=spec[r['family']]
 a,b,d=roots; R=a*b*d; H=a*b+a*d+b*d; S=a+b+d
 # phi1=(c s,c y), phi2=(-cR/s,cR y/x^3)
 co1=[0,-c*S,0,c*c*H,-c**3*R]
 co2=[0,c*H,0,c*c*R*S,c**3*R*R]
 # independent identity for second quotient, polynomial in s
 # (c R)^2 c prod(s-r)/s^3 == (-cR/s)^3 + c H(-cR/s)^2 + c² R S(-cR/s)+c³R²
 for s in (1,2,3,7):
  assert (c*R)**2*c*(s-a)*(s-b)*(s-d)==(-c*R)**3+c*H*(-c*R)**2*s-c**3*R*R*S*s*s+c**3*R*R*s**3
 _,e1,_,_,e2,_=build_quotients(P,c,roots)
 for idx,(co,E) in enumerate(zip((co1,co2),(e1,e2))):
  em=P.ellminimalmodel(P.ellinit(co))
  assert val(em)==val(E),(m,n,idx)
  tors=P.elltors(em)
  assert int(tors[0])>=4 and all(int(x)%2==0 for x in tors[1]) or int(tors[0])>=4
 uval=abs(2*u*v*w*(u+v)*(u-v));primes.update(factorint(uval))
nr={p:next(a for a in range(1,p) if pow(a,(p-1)//2,p)==p-1) for p in primes if p>2}
print(json.dumps({'models_checked':2*len(rs),'minimal_c4_c6_agree':True,'odd_bad_primes':len(nr),'largest_bad_prime':max(nr),'max_least_nonresidue':max(nr.values())}))
