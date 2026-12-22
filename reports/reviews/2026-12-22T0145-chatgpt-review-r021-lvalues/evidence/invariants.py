"""Recompute all R-021 open-invariant rows using standalone PARI/GP.
Usage: python invariants.py input.csv gp output.jsonl [seconds]
Each GP job is bounded. Successful output is checkpointed by (m,n,curve).
"""
import csv,json,math,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
src,gp,dest=sys.argv[1:4]; limit=int(sys.argv[4]) if len(sys.argv)>4 else 90
def sf(k):
    ans=1;p=2
    while p*p<=k:
        e=0
        while k%p==0:k//=p;e+=1
        if e%2:ans*=p
        p+=1
    return ans*k
def model(m,n,c):
    u=m*m-n*n;v=2*m*n;w=m*m+n*n
    if c in ('uv','uw','vw'):
        a,b={'uv':(u,v),'uw':(u,w),'vw':(v,w)}[c]
        roots=(0,(a-b)**2,(a+b)**2)
    elif c in ('e_plus','e_minus'):
        r=u+v if c=='e_plus' else u-v
        roots=(2*w*r,-2*w*r,w*w+r*r)
    else:
        d=sf(2*u*v)
        roots=(0,-d*(u-v)**2,d*(u+v)**2) if c=='e_tr' else (0,d*(u-v)**2,-d*(u+v)**2)
    a,b,c=roots
    return [0,-a-b-c,0,a*b+a*c+b*c,-a*b*c]
def run(r):
    m,n=int(r['m']),int(r['n']);c=r['curve'];a=model(m,n,c)
    code=f'''default(parisizemax,1000000000);
setrand(1); E=ellminimalmodel(ellinit({a}));
print("META|",ellglobalred(E)[1],"|",ellrootno(E),"|",elltors(E)[1]);
C=ellisomat(E,,1)[1]; lo=0;hi=1000;
for(i=1,#C,setrand(1);R=ellrank(ellinit(C[i]),0);lo=max(lo,R[1]);hi=min(hi,R[2]));
print("RANK|",#C,"|",lo,"|",hi);
'''
    rec=dict(m=m,n=n,curve=c,input=code)
    t=time.monotonic()
    try:
        p=subprocess.run([gp,'-q','-f'],input=code,text=True,capture_output=True,timeout=limit)
        f={s.split('|')[0]:s.split('|')[1:] for s in p.stdout.splitlines() if '|' in s}
        rec.update(stdout=p.stdout,stderr=p.stderr,status='ok' if p.returncode==0 and 'META' in f and 'RANK' in f else 'error')
        if rec['status']=='ok':
            N,w,tors=map(int,f['META']);size,lo,hi=map(int,f['RANK'])
            actual=[N,w,tors,size,lo,hi]
            expected=[int(r[k]) for k in ('conductor','root_number','torsion','iso_size','rank_lower','rank_upper')]
            rec.update(actual=actual,expected=expected,match=actual==expected)
    except subprocess.TimeoutExpired:
        rec['status']='timeout'
    rec['seconds']=round(time.monotonic()-t,3)
    return rec
rows=list(csv.DictReader(open(src)))
p=Path(dest);done=set()
if p.exists():
    for line in p.read_text().splitlines():
        r=json.loads(line)
        if r['status']=='ok':done.add((r['m'],r['n'],r['curve']))
todo=[r for r in rows if (int(r['m']),int(r['n']),r['curve']) not in done]
with p.open('a') as f,ThreadPoolExecutor(max_workers=4) as pool:
    for i,future in enumerate(as_completed([pool.submit(run,r) for r in todo]),1):
        r=future.result();f.write(json.dumps(r)+'\n');f.flush()
        if i%50==0:print(i,'/',len(todo),flush=True)
