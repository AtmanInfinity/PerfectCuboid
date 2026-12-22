"""Tighter independent finite sums for the two R-021 curves.
Usage: python tight_sums.py sample.csv cert-bounds.json pari-prefix output-directory [seconds]
"""
import csv,json,math,subprocess,sys,time,resource
from pathlib import Path
from fractions import Fraction as F
from concurrent.futures import ThreadPoolExecutor,as_completed
sample,bounds,prefix,out=sys.argv[1:5]
limit=int(sys.argv[5]) if len(sys.argv)>5 else 1200
d=Path(out);d.mkdir(parents=True,exist_ok=True)
root=Path(prefix).resolve();exe=(d/'independent_sum').resolve()
subprocess.run(['gcc','-O3','-std=c11','-D_DEFAULT_SOURCE','-fno-fast-math',
 '-I'+str(root/'include'),str(Path(__file__).with_name('independent_sum.c')),
 '-L'+str(root/'lib'),'-Wl,-rpath,'+str(root/'lib'),'-lpari','-lgmp','-lm','-o',str(exe)],check=True)
def tail_hi(q,B):
    D=1<<256;hi=(q.numerator*D+q.denominator-1)//q.denominator
    acc=D;n=B+1
    while n:
        if n&1:acc=(acc*hi+D-1)//D
        hi=(hi*hi+D-1)//D;n//=2
    return 4*F(acc,D)/(1-q)
def run(j):
    r,b=j;N=int(r['conductor']);qd=b['qd'];qh=F(qd+1,2**63)
    B=int(r['terms'])+math.ceil(math.log(1e7)*math.sqrt(N)/(2*math.pi))+100
    while tail_hi(qh,B)>F(1,10**7):B+=1000
    T=tail_hi(qh,B)
    args=[str(exe),str(N),str(B),str(qd),r['a_invariants']]
    rec=dict(m=r['m'],n=r['n'],curve=r['curve'],B=B,qd=qd,
       tail_upper_fraction=str(T),tail_upper=float(T),command=args,timeout_seconds=limit)
    def mem():resource.setrlimit(resource.RLIMIT_AS,(5*1024**3,5*1024**3))
    t=time.monotonic()
    try:
        p=subprocess.run(args,text=True,capture_output=True,timeout=limit,preexec_fn=mem)
        rec.update(status='ok' if p.returncode==0 and 'S ' in p.stdout else 'error',
                   stdout=p.stdout,stderr=p.stderr,returncode=p.returncode)
        if rec['status']=='ok':
            vals=dict(line.split(' ',1) for line in p.stdout.splitlines())
            S,A=F(vals['S']),F(vals['ABSUM'])
            R=32*(B+2)*F(1,2**64)*A*(1+F(1,10**18))+abs(S)/10**20
            rec.update(round_bound_fraction=str(R),round_bound=float(R),nonzero=abs(S)>T+R)
    except subprocess.TimeoutExpired as e:
        rec.update(status='timeout',stdout=str(e.stdout or ''),stderr=str(e.stderr or ''))
    rec['seconds']=round(time.monotonic()-t,3)
    (d/f"{r['m']}-{r['n']}-{r['curve']}.json").write_text(json.dumps(rec,indent=2)+'\n')
    return rec
rows=list(zip(csv.DictReader(open(sample)),json.load(open(bounds))))[:2]
with ThreadPoolExecutor(max_workers=2) as pool:
    for f in as_completed([pool.submit(run,j) for j in rows]):
        r=f.result();print(r['m'],r['n'],r['status'],r['seconds'],flush=True)
exe.unlink(missing_ok=True)
