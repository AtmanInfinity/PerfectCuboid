import csv, json, math, collections, itertools
from pathlib import Path
from cypari2 import Pari
from covering_qc import curve_spec, build_quotients, find_saturated_generator
from fiber_status import summary
from qc_common import reduce_point
from sympy import factorint, primerange
root=Path(__file__).parent/'snapshot'
C=root/'data/census'
def rows(p):
 with open(p,newline='') as f:return list(csv.DictReader(f))
def pair(r):return int(r['m']),int(r['n'])
pr=rows(C/'covering_qc_proved_m101_150.csv')
cv={pair(r):r for r in rows(C/'covering_m101_150.csv')}
old={}
for name in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv']:
 for r in rows(C/name):
  if r['excluded']=='True':old[(*pair(r),r['family'])]=r
open0={pair(r) for r in rows(C/'jobs/undecided_after_r030_m101_150.csv')}
jobs={k for k in old if k[:2] in open0}
assert jobs=={(*pair(r),r['family']) for r in pr}
assert all(cv[pair(r)]['other_classes']=='0' for r in pr)
assert all(r['excluded']=='True' and r['final_surv']=='0' and not r['note'] for r in pr)
print('jobs',len(jobs),'families',dict(collections.Counter(r['family'] for r in pr)),flush=True)
pari=Pari();pari.allocatemem(200_000_000,2_000_000_000,silent=True)
for r in pr:
 m,n=pair(r); fam=r['family']; s=old[(m,n,fam)]
 for f in ['p','prec','terms','sat_B','effort']:assert int(s[f])==int(r[f]),(m,n,f)
 p=int(r['p']);B=int(r['sat_B']);M=[int(r['M1']),int(r['M2'])]
 c,roots,_,_=curve_spec(m,n,fam)
 _,e1,_,_,e2,_=build_quotients(pari,c,roots)
 assert pari.isprime(p) and p>3
 for i,E in enumerate((e1,e2)):
  assert int(pari.elllocalred(E,p)[1])==1
  assert int(pari.ellap(E,p))%p!=0
  pari.setrand(1)
  up,G,eff=find_saturated_generator(pari,E,max_effort=int(r['effort'])+2,sat_B=B)
  assert up==1 and G is not None and int(pari.ellorder(E,G))==0,(m,n,i)
  card=int(pari.ellcard(E,p))
  order=int(pari.ellorder(pari.ellinit(E,p),reduce_point(pari,G,p)))
  assert M[i] % (p*p) == 0
  assert all(int(l)<B for l in factorint(math.lcm(p*p,order)))
  for z in (p,card,M[i]):
   assert all(int(l)<B for l in factorint(z)),(m,n,i,z,B)
 print(json.dumps({'m':m,'n':n,'family':fam,'rank_and_saturation':'PARI rank bound and ellsaturation','M':M,'p':p,'B':B}),flush=True)
print('all 59 conditions passed',flush=True)
