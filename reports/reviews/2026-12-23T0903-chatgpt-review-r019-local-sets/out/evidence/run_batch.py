import csv,sys,json,time,traceback
from pathlib import Path
sys.path.insert(0,str(Path('source/src').resolve()))
from fiber_curves import new_pari
from covering_qc_q2 import q2_classes,q2_tails
from covering_qc_localsets import tail_check
p=new_pari(10**9,38)
d=Path('source/data/census')
opened={(r['m'],r['n']) for r in csv.DictReader((d/'open_fibers_m101_150.csv').open())}
specs=[(int(r['m']),int(r['n']),r['family']) for f in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv'] for r in csv.DictReader((d/f).open()) if r['excluded']=='True' and (r['m'],r['n']) in opened]
mode=sys.argv[1]
with open('out/evidence/'+mode+'-batch.jsonl','w',buffering=1) as f:
 for m,n,fam in specs:
  t=time.monotonic()
  try:
   if mode=='q2': result={'classes':q2_classes(p,m,n,fam),'tails':q2_tails(p,m,n,fam)}
   elif mode=='tails': result=tail_check(p,m,n,fam)
   else: raise ValueError(mode)
   row={'m':m,'n':n,'family':fam,'result':result,'seconds':round(time.monotonic()-t,2)}
  except Exception as e:
   traceback.print_exc();row={'m':m,'n':n,'family':fam,'error':repr(e)}
  f.write(json.dumps(row)+'\n');print(mode,m,n,round(time.monotonic()-t,1),flush=True)
