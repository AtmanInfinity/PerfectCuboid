import os,sys,pathlib,subprocess,json,math
from fractions import Fraction as F
from cypari2 import Pari
h=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(h.parent/'repo/src'))
import lcert
p=Pari();p.allocatemem(100000000,1000000000)
lcert.BINARY=str(h/'new-opt')
curves=[[0,-1,1,-10,-20],[1,0,1,4,-6],[1,1,1,-10,-10],[0,0,1,0,-7],[0,0,0,0,1],[0,1,1,-2,0]]
results=[]
for co in curves:
 E=p.ellinit(co);N=int(p.ellglobalred(E)[0])
 for B in (2,3,5,29,30,31,49,257,1000,10000):
  qd=2**63-2**35
  aps=list(map(int,p('vector(0)'))) if False else [int(p.ellap(E,int(q))) for q in p.primes(int(p.primepi(B)))]
  inp=f'{N} {B} {len(aps)} {qd}\n'+' '.join(map(str,aps))+'\n'
  old=subprocess.run([str(h/'old-opt')],input=inp,text=True,capture_output=True,check=True)
  for chunk in (7,30,257,2000000):
   lcert.CHUNK=chunk
   out,err,code=lcert.run_sum(p,E,N,B,qd)
   assert (out,err,code)==(old.stdout,old.stderr,old.returncode),(co,B,chunk)
  results.append([co,B,'identical'])
bounds=[F(0),F(1,3),F(1,10),F(1,2**1075),F(1,2**1074),F(2**53+1,2**53),F(2**1023)]
for x in bounds:
 y=lcert.float_up(x)
 assert F(y)>=x and (y==0 or F(math.nextafter(y,-math.inf))<x)
cases=[('missing','11 5 3 4611686018427387904\n1 1\n'),
 ('extra','11 5 3 4611686018427387904\n1 1 1 1\n'),
 ('hasse','11 5 3 4611686018427387904\n100 1 1\n'),
 ('underflow','11 20000 2262 1152921504606846976\n')]
for label,inp in cases[:3]:
 x=subprocess.run([str(h/'new-opt')],input=inp,text=True,capture_output=True)
 assert x.returncode==2,(label,x.stdout,x.stderr)
(h/'driver-audit.json').write_text(json.dumps(dict(curve_bounds=results,chunks=[7,30,257,2000000],float_up_cases=len(bounds),rejected=[x[0] for x in cases[:3]]),indent=2)+'\n')
print('PASS',len(results),'curve-bound pairs, 4 chunk sizes,',len(bounds),'outward rounding cases')
