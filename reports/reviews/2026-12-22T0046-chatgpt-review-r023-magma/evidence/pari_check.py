"""Rebuild and check the supplied sample with PARI/GP. Run python3 pari_check.py SAMPLE GP OUT.
Each job has a 60-second timeout. Results are appended as JSON lines.
"""
import csv,json,math,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from fractions import Fraction
from pathlib import Path
sample,gp,out=sys.argv[1:4]
def inv(a):
    a1,a2,a3,a4,a6=a
    b2=a1*a1+4*a2;b4=a1*a3+2*a4;b6=a3*a3+4*a6
    return b2*b2-24*b4,-b2**3+36*b2*b4-216*b6
def model(r):
    m,n=int(r['m']),int(r['n']);u,v,w=m*m-n*n,2*m*n,m*m+n*n
    if r['curve']=='e2b': roots=(-v*v*w*w,-u*u*w*w,-u*u*v*v)
    else:
        a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[r['curve']]
        roots=(0,(a-b)**2,(a+b)**2)
    x,y,z=roots
    return [0,-(x+y+z),0,x*y+x*z+y*z,-x*y*z]
def iso(a,b):
    c,d=inv(a);e,f=inv(b)
    if not c or not e:return (c,d)==(e,f)
    q=Fraction(c,e)
    if q<0:return False
    x=math.isqrt(math.isqrt(q.numerator));y=math.isqrt(math.isqrt(q.denominator))
    return x**4==q.numerator and y**4==q.denominator and Fraction(x,y)**6*f==d
def run(item):
    i,r=item;a=json.loads(r['a_invariants']);m=model(r)
    code='setrand(1); E=ellinit('+str(a)+'); rr=ellrank(E,0); print("RESULT|",elltors(E)[1],"|",rr[1],"|",rr[2],"|",ellglobalred(E)[1]);\n'
    result={'index':i,'m':int(r['m']),'n':int(r['n']),'curve':r['curve'],'role':r['role'],
            'rebuilt_model':m,'listed_model':a,'rational_isomorphism':iso(a,m),'input':code}
    start=time.monotonic()
    try:
        p=subprocess.run([gp,'-q','-f'],input=code,text=True,capture_output=True,timeout=60)
        result.update(stdout=p.stdout,stderr=p.stderr,returncode=p.returncode,status='ok' if p.returncode==0 and 'RESULT|' in p.stdout else 'error')
        if result['status']=='ok':
            _,t,lo,hi,cond=p.stdout.strip().split('|')
            result.update(torsion=int(t),rank_lower=int(lo),rank_upper=int(hi),conductor=int(cond))
    except subprocess.TimeoutExpired as e:result.update(status='timeout',stdout=str(e.stdout or ''),stderr=str(e.stderr or ''))
    result['seconds']=round(time.monotonic()-start,3)
    return result
rows=list(csv.DictReader(open(sample)))
with open(out,'w') as f,ThreadPoolExecutor(max_workers=4) as pool:
    for future in as_completed([pool.submit(run,x) for x in enumerate(rows)]):
        r=future.result();f.write(json.dumps(r)+'\n');f.flush()
        print(r['index'],r['status'],r.get('rank_upper'),r['seconds'],flush=True)
