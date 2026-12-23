import csv,sys
from fiber_curves import new_pari
from covering_qc_localsets import tail_check
p=new_pari(10**8,38)
from pathlib import Path
d=Path(sys.argv[1]).parent
opened={(r['m'],r['n']) for r in csv.DictReader((d/'open_fibers_m101_150.csv').open())}
rows=[r for fn in ('covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv') for r in csv.DictReader((d/fn).open()) if r['excluded']=='True' and (r['m'],r['n']) in opened]
n=0;bad=[];over=[]
for r in rows:
 v=tail_check(p,int(r['m']),int(r['n']),r['family']); n+=v['rows']
 if v['bad_slope']: bad.append((v['spec'],v['bad_slope']))
 if v['t0_over']: over.append((v['spec'],v['t0_over']))
 print(v['spec'],v['rows'],len(v['bad_slope']),len(v['t0_over']),flush=True)
print('SUMMARY',len(rows),n,'bad',bad,'over',over)
