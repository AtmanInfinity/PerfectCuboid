import csv,json,pathlib,sys
from concurrent.futures import ProcessPoolExecutor
from pf_graph import graph,curves
h=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader(open(pathlib.Path(sys.argv[1])/'data/census/covering_m151_250.csv')))
names=['e_plus','e_minus','e_tr','e_tr_m1']
def work(r):
 m,n=int(r['m']),int(r['n']);ans={}
 try:
  for name,roots in zip(names,curves(m,n)):
   if r[name+'_pf_rank0']=='True':ans[name]=graph(roots)
  return dict(m=m,n=n,verified=ans)
 except Exception as e:return dict(m=m,n=n,error=repr(e),verified=ans)
with (h/'pf-results.jsonl').open('w') as f,ProcessPoolExecutor(max_workers=2) as ex:
 for x in ex.map(work,rows,chunksize=2):
  f.write(json.dumps(x)+'\n');f.flush()
