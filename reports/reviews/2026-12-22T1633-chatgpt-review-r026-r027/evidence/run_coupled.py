import csv,json,pathlib,sys,traceback
from concurrent.futures import ProcessPoolExecutor
from coupled import run
h=pathlib.Path(__file__).resolve().parent
repo=pathlib.Path(sys.argv[1])
rows=list(csv.DictReader((repo/'data/census/covering_m151_250.csv').open()))
def work(r):
 m,n=map(int,(r['m'],r['n']))
 try:
  z=run(m,n)
  return dict(m=m,n=n,results=z,differences={k:[v,r[k]] for k,v in z.items() if str(v)!=r[k]})
 except Exception as e:return dict(m=m,n=n,error=repr(e))
with (h/'coupled-results.jsonl').open('w') as f,ProcessPoolExecutor(max_workers=3) as ex:
 for x in ex.map(work,rows,chunksize=2):
  f.write(json.dumps(x)+'\n');f.flush()
