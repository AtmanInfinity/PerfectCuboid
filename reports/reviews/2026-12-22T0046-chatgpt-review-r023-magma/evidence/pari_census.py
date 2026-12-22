"""Independently rerun the R-023 census with PARI/GP. Usage: python3 pari_census.py GP OUTDIR
Runs one GP process per fiber, at most eight concurrently, with a 60-second
hard timeout per fiber. Saves results as they finish and resumes completed jobs.
"""
import json,math,subprocess,sys,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
gp,out=sys.argv[1],Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def run(job):
 m,n,stage=job;u,v,w=m*m-n*n,2*m*n,m*m+n*n
 if stage=='pairs':
  roots=[(0,(a-b)**2,(a+b)**2) for a,b in [(u,v),(u,w),(v,w)]]
 else:roots=[(0,-u**4,-v**4)]
 code='default(parisizemax,536870912);\n'
 for j,(a,b,c) in enumerate(roots):
  co=[0,-a-b-c,0,a*b+a*c+b*c,-a*b*c]
  code+=f'setrand(1); E=ellminimalmodel(ellinit({co})); rr=ellrank(E,0); print("RESULT|",elltors(E)[1],"|",rr[1],"|",rr[2]);\n'
 t=time.monotonic();rec=dict(m=m,n=n,stage=stage)
 try:
  p=subprocess.run([gp,'-q','-f'],input=code,text=True,capture_output=True,timeout=60)
  lines=[x.split('|') for x in p.stdout.splitlines() if x.startswith('RESULT|')]
  rec.update(status='ok' if p.returncode==0 and len(lines)==len(roots) else 'error',
             values=[list(map(int,x[1:])) for x in lines],stderr=p.stderr,stdout=p.stdout)
 except subprocess.TimeoutExpired:rec.update(status='timeout')
 rec['seconds']=round(time.monotonic()-t,3)
 return rec
def execute(jobs,name):
 path=out/(name+'.jsonl');done={}
 if path.exists():
  for line in path.read_text().splitlines():
   r=json.loads(line)
   if r['status']=='ok':done[(r['m'],r['n'])]=r
 pending=[j for j in jobs if j[:2] not in done]
 with path.open('a') as f,ThreadPoolExecutor(max_workers=8) as pool:
  for future in as_completed([pool.submit(run,j) for j in pending]):
   r=future.result();f.write(json.dumps(r)+'\n');f.flush()
   if r['status']=='ok':done[r['m'],r['n']]=r
 return done
fibers=[(m,n,'pairs') for m in range(151,251) for n in range(1,m) if math.gcd(m,n)==1 and (m-n)%2]
pairs=execute(fibers,'pari-pairs')
def pair_excluded(r):return any(t==4 and hi==0 for t,lo,hi in r['values'])
remaining=[(m,n,'e2b') for m,n,_ in fibers if (m,n) in pairs and not pair_excluded(pairs[m,n])]
e2=execute(remaining,'pari-e2b')
settled_pairs=sum(pair_excluded(r) for r in pairs.values())
settled_e2=sum(r['values'][0][2]==0 for r in e2.values())
summary=dict(fibers=len(fibers),pairs_completed=len(pairs),pair_excluded=settled_pairs,
             remaining=len(remaining),e2_completed=len(e2),e2_excluded=settled_e2,
             settled=settled_pairs+settled_e2,open=len(fibers)-settled_pairs-settled_e2,
             incomplete_pairs=len(fibers)-len(pairs),incomplete_e2=len(remaining)-len(e2))
(out/'pari-census-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary,flush=True)
