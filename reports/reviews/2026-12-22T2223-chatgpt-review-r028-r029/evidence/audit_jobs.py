import csv,math,json,pathlib,os
from cypari2 import Pari
p=Pari();r=pathlib.Path(os.environ['REPO']);h=pathlib.Path(__file__).resolve().parent
def read(f):return list(csv.DictReader((r/'data/lvalues'/f).open()))
def key(x):return int(x['m']),int(x['n']),x['curve']
def model(m,n,c):
 u=m*m-n*n;v=2*m*n;w=m*m+n*n
 if c in ('uv','uw','vw'):
  a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c];roots=[0,(a-b)**2,(a+b)**2]
 else:
  z=u+v if c=='e_plus' else u-v;roots=[2*w*z,-2*w*z,w*w+z*z]
 a,b,d=roots;return p.ellinit([0,-a-b-d,0,a*b+a*d+b*d,-a*b*d])
def terms(N):
 a=2*math.pi/math.sqrt(N);return math.ceil(math.log(4/(-math.expm1(-a))/1e-3)/a)
large=read('jobs/lcert_c18_large_jobs_m151_250.csv');b1=read('lcert_c18_batch1_m151_250.csv');b2=read('lcert_c18_batch2_m151_250.csv')
out=[]
for x in large:
 m,n,c=key(x);E=p.ellminimalmodel(model(m,n,c));N=int(p.ellglobalred(E)[0])
 out.append(dict(m=m,n=n,curve=c,N=N,B=terms(N),root=int(p.ellrootno(E)),torsion=int(p.elltors(E)[0])))
out.sort(key=lambda x:(x['B'],x['m'],x['n'],x['curve']))
s1={key(x)[:2] for x in b1 if x['certified']=='True'};s2={key(x)[:2] for x in b2 if x['certified']=='True'}
chosen={key(x) for x in b2};largekeys={key(x) for x in large};b2large=chosen&largekeys
print('sorted large first 5',[(key(x),x['N']) for x in out[:5]],flush=True)
print('b2 large',sorted(b2large),'initial settled skip',[(key(x),key(x)[:2] in s1) for x in out[:5]],flush=True)
(h/'jobs.json').write_text(json.dumps(dict(large_sorted=out,batch2_large=sorted(b2large),initial_settled=sorted(s1)),indent=2)+'\n')
