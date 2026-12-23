import pathlib,subprocess,os,json
from cypari2 import Pari
from fractions import Fraction as F
p=Pari();h=pathlib.Path(__file__).resolve().parent;r=pathlib.Path(os.environ['REPO'])
import sys
sys.path.insert(0,str(r/'src'))
import lcert
from covering_census import covering_ell_curve
from fiber_curves import pair_curve
out=[]
for E in [pair_curve(p,210,193,'uw'),pair_curve(p,144,137,'uv'),covering_ell_curve(p,109,84,'e_minus'),covering_ell_curve(p,136,135,'e_plus')]:
 N=int(p.ellglobalred(E)[0])
 for B in [100,1000,10000,100000]:
  q,_=lcert.bounds(p,N,B);k=int(p.primepi(B))
  f=p('(E,a,b)->my(v=vectorsmall(primepi(b)),i=0);forprime(l=a,b,v[i++]=ellap(E,l));v')
  aps=f(E,2,B);inp=' '.join(map(str,aps))
  a=subprocess.run([str(h/'independent-sum'),str(B),str(N),str(q)],input=inp,text=True,capture_output=True,check=True)
  b=subprocess.run([lcert.build()],input=f'{N} {B} {k} {q}\n'+inp,text=True,capture_output=True,check=True)
  sa=dict(x.split() for x in a.stdout.splitlines());sb=dict(x.split() for x in b.stdout.splitlines())
  assert F(sa['S'])==F(sb['S']) and F(sa['A'])==F(sb['ABSUM']),(sa,sb)
  out.append([N,B,True])
(h/'independent-sum-tests.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS',len(out))
