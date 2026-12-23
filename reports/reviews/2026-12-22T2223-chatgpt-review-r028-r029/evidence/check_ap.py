"""Compare apgen to independent PARI ellap; include high primes and small group exponents."""
import ast,json,os,random,subprocess,math,pathlib
from cypari2 import Pari
import sympy as s
p=Pari(); h=pathlib.Path(__file__).resolve().parent; rng=random.Random(4078237)
curves=[(210,193,'uw'),(109,84,'e_minus'),(101,4,'e_tr'),(144,137,'uv'),(136,135,'e_plus')]
def model(m,n,c):
 u=m*m-n*n;v=2*m*n;w=m*m+n*n
 if c=='e_tr':
  d=1
  for q,e in s.factorint(2*u*v).items():
   if e%2:d*=int(q)
  roots=[0,-d*(u-v)**2,d*(u+v)**2]
 elif c in ('uv','uw'):
  a,b=(u,v) if c=='uv' else (u,w)
  roots=[0,(a-b)**2,(a+b)**2]
 else:
  z=u+v if c=='e_plus' else u-v;roots=[2*w*z,-2*w*z,w*w+z*z]
 a,b,d=roots;return [0,-a-b-d,0,a*b+a*d+b*d,-a*b*d]
def compare(E,lo,hi):
 E=p.ellminimalmodel(E);c4,c6=int(E[9]),int(E[10]);t=int(p.elltors(E)[0]);x=s.Symbol('x')
 er=list(s.polys.polytools.ground_roots(x**3-27*c4*x-54*c6,x));assert len(er)==3
 special={int(a):int(p.ellap(E,int(a))) for a in p.factor(abs(int(E[11])))[0] if lo<=int(a)<=hi}
 for q in (2,3):
  if lo<=q<=hi:special[q]=int(p.ellap(E,q))
 args=[str(h/'apgen'),'-r',*map(str,er),str(c4),str(c6),str(t),str(lo),str(hi)]
 for q,a in special.items():args.extend([str(q),str(a)])
 run=subprocess.run(args,text=True,capture_output=True,check=True,timeout=120)
 aps=list(map(int,run.stdout.split()));pr=list(s.primerange(lo,hi+1));ref=[int(p.ellap(E,q)) for q in pr]
 assert aps==ref,(lo,hi,[(q,a,b) for q,a,b in zip(pr,aps,ref) if a!=b][:5])
 return dict(lo=lo,hi=hi,primes=len(pr),matches=True,first=pr[0] if pr else None,last=pr[-1] if pr else None)
out=[]
for m,n,c in curves:
 E=p.ellinit(model(m,n,c)); ranges=[]
 for lo in [10000,10**8,2*10**9,2**32-10000]:
  ranges.append(compare(E,lo,lo+9999))
 # Seek unusually low exponents in the curve or its nonsquare twist.
 low=[];Em=p.ellminimalmodel(E);c4,c6=int(Em[9]),int(Em[10]);A=-27*c4;B=-54*c6
 for q in s.primerange(10007,100000):
  if int(Em[11])%q==0:continue
  a=int(p.ellap(Em,q)); cand=[('E',q+1-a),('twist',q+1+a)]
  for typ,card in cand:
   if card%64:continue
   if typ=='E':F=p.ellinit([int(Em[i]) for i in range(5)],q)
   else:
    d=2
    while pow(d,(q-1)//2,q)!=q-1:d+=1
    F=p.ellinit([0,0,0,A*d*d,B*d*d*d],q)
   group=list(map(int,p.ellgroup(F)))
   if group and group[0]<=q//8 and not any(z['type']==typ for z in low):
    z=compare(E,q,q);low.append(dict(p=q,type=typ,group=group,check=z))
  if len(low)==2:break
 out.append(dict(m=m,n=n,curve=c,ranges=ranges,small_exponents=low));print(c,'ranges',sum(x['primes'] for x in ranges),'low',[(z['p'],z['type'],z['group']) for z in low],flush=True)
(h/'ap-results.json').write_text(json.dumps(out,indent=2)+'\n')
