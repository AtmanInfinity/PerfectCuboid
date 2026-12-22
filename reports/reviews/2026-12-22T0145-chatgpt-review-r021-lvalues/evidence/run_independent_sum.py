"""Run the independent libPARI finite sum. Usage: python run_independent_sum.py SAMPLE BOUNDS LIBROOT OUT [seconds] [first|all]."""
import csv,json,subprocess,sys,time,os,resource
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
sample,bounds,libroot,out=sys.argv[1:5]
limit=int(sys.argv[5]) if len(sys.argv)>5 else 1200
mode=sys.argv[6] if len(sys.argv)>6 else 'first'
d=Path(out);d.mkdir(parents=True,exist_ok=True)
root=Path(libroot).resolve(); exe=d/'independent_sum'
src=Path(__file__).with_name('independent_sum.c')
build=['gcc','-O3','-std=c11','-D_DEFAULT_SOURCE','-fno-fast-math','-I'+str(root/'include'),
       str(src),'-L'+str(root/'lib'),'-Wl,-rpath,'+str(root/'lib'),'-lpari','-lgmp','-lm','-o',str(exe)]
subprocess.run(build,check=True)
rows=list(csv.DictReader(open(sample)));qs=json.load(open(bounds))
jobs=sorted(zip(rows,qs),key=lambda x:int(x[0]['conductor']))
if mode=='first':jobs=jobs[:2]
elif mode=='rest':jobs=jobs[2:]
def run(j):
    r,q=j
    args=[str(exe.resolve()),r['conductor'],r['terms'],str(q['qd']),r['a_invariants']]
    rec=dict(m=r['m'],n=r['n'],curve=r['curve'],command=args,build=build,timeout_seconds=limit)
    def mem():resource.setrlimit(resource.RLIMIT_AS,(5*1024**3,5*1024**3))
    t=time.monotonic()
    try:
        p=subprocess.run(args,text=True,capture_output=True,timeout=limit,preexec_fn=mem)
        rec.update(status='ok' if p.returncode==0 and 'S ' in p.stdout else 'error',
                   stdout=p.stdout,stderr=p.stderr,returncode=p.returncode)
    except subprocess.TimeoutExpired as e:
        rec.update(status='timeout',stdout=str(e.stdout or ''),stderr=str(e.stderr or ''))
    rec['seconds']=round(time.monotonic()-t,3)
    (d/f"{r['m']}-{r['n']}-{r['curve']}.json").write_text(json.dumps(rec,indent=2)+'\n')
    return rec
with ThreadPoolExecutor(max_workers=2) as pool:
    for f in as_completed([pool.submit(run,j) for j in jobs]):
        r=f.result();print(r['m'],r['n'],r['curve'],r['status'],r['seconds'],flush=True)
# The compiled binary is not included in the review archive.
exe.unlink(missing_ok=True)
