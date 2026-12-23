"""Compare the actual 22 certified curves' apgen values with PARI ellap."""
import json,subprocess,random
from pathlib import Path
from fiber_curves import new_pari
from lcert_census import curve_for
p=new_pari(10**8,38); root=Path(__file__).parent
jobs=[j for j in json.loads((root/'jobs.json').read_text()) if j['certified']]
rng=random.Random(1523); count=0
for j in jobs:
 E=p.ellminimalmodel(curve_for(p,j['m'],j['n'],j['curve']))
 for start in [2,10000,10**6,10**8,10**9,2**31+10000,j['B']-10000]:
  lo=start if start==2 else start+rng.randrange(0,1000);hi=lo+1000
  args=j['args']+[str(lo),str(hi)]
  special=[]
  for a,b in zip(j['special'][::2],j['special'][1::2]):
   if lo<=int(a)<=hi:special.extend([a,b])
  v=subprocess.run(args+special,check=True,capture_output=True,text=True)
  aps=list(map(int,v.stdout.split()))
  ps=[]; q=int(p.nextprime(lo))
  while q<=hi:ps.append(q);q=int(p.nextprime(q+1))
  assert len(ps)==len(aps)
  for q,a in zip(ps,aps):
   b=int(p.ellap(E,q));assert a==b,(j['m'],j['n'],j['curve'],q,a,b)
  count+=len(ps)
 print(j['m'],j['n'],j['curve'],'seven windows agree',flush=True)
print('total PARI ellap comparisons',count)
