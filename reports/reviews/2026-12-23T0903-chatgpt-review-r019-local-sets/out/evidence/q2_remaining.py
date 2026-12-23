import csv,json,sys,subprocess,concurrent.futures,time
from pathlib import Path
D=Path('source/data/census')
rd=lambda f:list(csv.DictReader((D/f).open()))
op={(r['m'],r['n']) for r in rd('open_fibers_m101_150.csv')}
spec=[(int(r['m']),int(r['n']),r['family']) for f in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv'] for r in rd(f) if r['excluded']=='True' and (r['m'],r['n']) in op]
done={(x['m'],x['n']) for x in map(json.loads,open('out/evidence/q2-batch.jsonl'))}
if len(sys.argv)>1:
 m,n,f=map(str,sys.argv[1:]);sys.path.insert(0,str(Path('source/src').resolve()))
 from fiber_curves import new_pari
 from covering_qc_q2 import q2_classes,q2_tails
 p=new_pari(10**9,38);print('RESULT'+json.dumps(dict(m=int(m),n=int(n),family=f,result=dict(classes=q2_classes(p,int(m),int(n),f),tails=q2_tails(p,int(m),int(n),f)))),flush=True)
else:
 def run(s):
  start=time.monotonic()
  try:
   p=subprocess.run([sys.executable,__file__,*map(str,s)],capture_output=True,text=True,timeout=180)
   lines=[x[6:] for x in p.stdout.splitlines() if x.startswith('RESULT')]
   if p.returncode or not lines:raise RuntimeError(p.stderr[-500:])
   row=json.loads(lines[0])
  except Exception as e:row=dict(m=s[0],n=s[1],family=s[2],error=repr(e)[:500])
  row['seconds']=round(time.monotonic()-start,2);return row
 with open('out/evidence/q2-remainder.jsonl','w',buffering=1) as f,concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
  for row in ex.map(run,[s for s in spec if s[:2] not in done]):
   f.write(json.dumps(row)+'\n');print(row['m'],row['n'],row.get('error','ok'),row['seconds'],flush=True)
