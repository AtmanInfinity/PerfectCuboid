import csv,itertools,json,sys
from pathlib import Path
sys.path.insert(0,str(Path('source/src').resolve()))
from fiber_curves import new_pari,sides
from covering_qc import curve_spec
from covering_qc_localsets import vq
p=new_pari();d=Path('source/data/census');rd=lambda f:list(csv.DictReader((d/f).open()))
op={(r['m'],r['n']) for r in rd('open_fibers_m101_150.csv')}
spec=[(int(r['m']),int(r['n']),r['family']) for f in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv'] for r in rd(f) if r['excluded']=='True' and (r['m'],r['n']) in op]
vals=[]
for m,n,f in spec:
 c,rs,_,_=curve_spec(m,n,f);u,v,w=sides(m,n)
 for q in map(int,p.factor(abs(2*u*v*w*(u+v)*(u-v)))[0]):
  if q!=2:vals.append((max(vq(a-b,q) for a,b in itertools.combinations((0,)+rs,2)),m,n,q))
print(json.dumps(dict(max_vmax=max(vals),above_seven=sum(a[0]>7 for a in vals),prime_fiber_pairs=len(vals))))
