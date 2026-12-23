import csv,json,sys,concurrent.futures,traceback
from pathlib import Path
from cypari2 import Pari
from covering_qc_localsets import tail_check
from covering_qc_q2 import q2_classes,q2_tails
root=Path(__file__).parent
rows=list(csv.DictReader((root/'snapshot/data/census/covering_qc_proved_m101_150.csv').open()))
def check(r):
 p=Pari();p.allocatemem(500_000_000,2_000_000_000,silent=True)
 m,n,f=int(r['m']),int(r['n']),r['family']
 try:
  a=tail_check(p,m,n,f);b=q2_classes(p,m,n,f);c=q2_tails(p,m,n,f)
  assert not a['bad_slope'] and not a['t0_over'],a
  for v in b['by_k'].values():assert v['unresolved']==0 and v['n_outside']==0,v
  for v in c['by_k'].values():assert not v['outside'] and not v['failed'],v
  return {'m':m,'n':n,'family':f,'tail_rows':a['rows'],'q2_leaves':sum(v['leaves'] for v in b['by_k'].values()),'classes':b,'tails':c}
 except Exception as e:return {'m':m,'n':n,'error':repr(e),'trace':traceback.format_exc()}
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=3) as ex,open(root/'local-audit.jsonl','w',buffering=1) as out:
  for result in ex.map(check,rows):
   out.write(json.dumps(result)+'\n');print(result['m'],result['n'],result.get('tail_rows'),result.get('error','ok'),flush=True)
