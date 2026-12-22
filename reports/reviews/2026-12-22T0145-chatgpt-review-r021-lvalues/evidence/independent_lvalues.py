"""Independent R-021 model reconstruction and PARI/GP L(1) checks.
Usage: python3 independent_lvalues.py sample.csv /path/to/gp output_directory [seconds]
No project Python modules are imported. Jobs are scheduled in conductor order.
"""
import csv,json,math,subprocess,sys,time,resource
from pathlib import Path
from fractions import Fraction
from concurrent.futures import ThreadPoolExecutor,as_completed
sample,gp,d=sys.argv[1:4]; d=Path(d);d.mkdir(parents=True,exist_ok=True)
limit=int(sys.argv[4]) if len(sys.argv)>4 else 300
def invariants(a):
    a1,a2,a3,a4,a6=a
    b2=a1*a1+4*a2;b4=a1*a3+2*a4;b6=a3*a3+4*a6
    return b2*b2-24*b4,-b2**3+36*b2*b4-216*b6
def iso(a,b):
    c,d=invariants(a);e,f=invariants(b)
    if not c or not e:return (c,d)==(e,f)
    q=Fraction(c,e)
    if q<=0:return False
    x=math.isqrt(math.isqrt(q.numerator));y=math.isqrt(math.isqrt(q.denominator))
    return x**4==q.numerator and y**4==q.denominator and Fraction(x,y)**6*f==d
def model(m,n,name):
    u=m*m-n*n;v=2*m*n;w=m*m+n*n
    if name=='uv': roots=(0,(u-v)**2,(u+v)**2)
    elif name in ('e_plus','e_minus'):
        r=u+v if name=='e_plus' else u-v
        roots=(2*w*r,-2*w*r,w*w+r*r)
    else:raise ValueError(name)
    a,b,c=roots
    return [0,-(a+b+c),0,a*b+a*c+b*c,-a*b*c]
def limit_memory():resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def run(r):
    m,n=int(r['m']),int(r['n']); a=model(m,n,r['curve']);listed=json.loads(r['a_invariants'])
    assert iso(a,listed), (m,n,a,listed)
    inp='default(parisizemax,3000000000);default(parisize,128000000);default(realprecision,38);\n'
    inp+=f'E=ellminimalmodel(ellinit({a}));print("META|",ellglobalred(E)[1],"|",ellrootno(E),"|",elltors(E)[1]);\n'
    inp+='L=ellL1(E);om=abs(E.omega[1])*(if(E.disc>0,2,1));print("L|",L);print("OMEGA|",om);print("RATIO|",L/om);print("PREC|",precision(L));\n'
    rec=dict(m=m,n=n,curve=r['curve'],rebuilt_model=a,listed_model=listed,iso=True,input=inp,timeout_seconds=limit)
    t=time.monotonic()
    try:
        p=subprocess.run([gp,'-q','-f'],input=inp,text=True,capture_output=True,timeout=limit,preexec_fn=limit_memory)
        rec.update(stdout=p.stdout,stderr=p.stderr,exit_code=p.returncode)
        fields={s.split('|')[0]:s.split('|')[1:] for s in p.stdout.splitlines() if '|' in s}
        rec['status']='ok' if p.returncode==0 and 'RATIO' in fields else 'error'
        rec['fields']=fields
        if rec['status']=='ok':
            meta=list(map(int,fields['META']))
            rec['metadata_match']=meta==[int(r['conductor']),int(r['root_number']),int(r['required_torsion'])]
    except subprocess.TimeoutExpired as e:
        def dec(x):return x.decode(errors='replace') if isinstance(x,bytes) else (x or '')
        rec.update(status='timeout',stdout=dec(e.stdout),stderr=dec(e.stderr))
    rec['seconds']=round(time.monotonic()-t,3)
    (d/f"{m}-{n}-{r['curve']}.json").write_text(json.dumps(rec,indent=2)+'\n')
    return rec
rows=sorted(csv.DictReader(open(sample)),key=lambda r:int(r['conductor']))
with ThreadPoolExecutor(max_workers=2) as pool:
    futures=[pool.submit(run,r) for r in rows]
    for f in as_completed(futures):
        r=f.result();print(r['m'],r['n'],r['curve'],r['status'],r['seconds'],flush=True)
