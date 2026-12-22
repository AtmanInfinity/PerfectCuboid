"""Independent GP model construction and candidate filtering for R-027."""
import csv, pathlib, subprocess, math, json, sys
from concurrent.futures import ThreadPoolExecutor
h=pathlib.Path(__file__).resolve().parent;repo=pathlib.Path(sys.argv[1]).resolve();gp=pathlib.Path(sys.argv[2]).resolve()
rows=list(csv.DictReader((repo/'data/census/jobs/undecided_after_r026_m151_250.csv').open()))
code=r"""
sf(n)={my(f=factor(n),s=1);for(i=1,matsize(f)[1],if(f[i,2]%2,s*=f[i,1]));s};
one(m,n)={
 my(u=m^2-n^2,v=2*m*n,w=m^2+n^2,d=sf(2*u*v),a,b,r,roots,E,N,t,sg);
 for(c=1,5,
  if(c<=2,a=u;b=if(c==1,v,w);roots=[0,(a-b)^2,(a+b)^2],
   if(c<=4,r=if(c==3,u+v,u-v);roots=[2*w*r,-2*w*r,w^2+r^2],
    roots=[0,-d*(u-v)^2,d*(u+v)^2]));
  E=ellminimalmodel(ellinit([0,-sum(i=1,3,roots[i]),0,roots[1]*roots[2]+roots[1]*roots[3]+roots[2]*roots[3],-prod(i=1,3,roots[i])]));
  N=ellglobalred(E)[1];t=elltors(E)[1];sg=ellrootno(E);
  print("J|",m,"|",n,"|",c,"|",N,"|",t,"|",sg)
 )
};
"""
names=['uv','uw','e_plus','e_minus','e_tr'];ts=[4,4,8,8,4]
def chunk(i):
 s=code+'\n'
 for r in rows[i::4]:
  m,n=r['m'],r['n'];s+=f'iferr(one({m},{n}),e,print("ERROR|{m}|{n}|",e));\n'
 p=subprocess.run([str(gp),'-fq','-s','256M'],input=s,text=True,capture_output=True,timeout=1800)
 return p.returncode,p.stdout,p.stderr
with ThreadPoolExecutor(max_workers=4) as ex:res=list(ex.map(chunk,range(4)))
out=[];errors=[];counts={'wrong_root':0,'too_many':0,'wrong_torsion':0}
for i,(rc,stdout,stderr) in enumerate(res):
 (h/f'jobs-gp-{i}.out').write_text(stdout);(h/f'jobs-gp-{i}.err').write_text(stderr)
 if rc:errors.append(['exit',i,rc])
 for line in stdout.splitlines():
  if not line.startswith('J|'):errors.append(line);continue
  _,m,n,c,N,t,s=line.split('|');m,n,c,N,t,s=map(int,(m,n,c,N,t,s));c-=1
  if t!=ts[c]:counts['wrong_torsion']+=1;continue
  if s!=1:counts['wrong_root']+=1;continue
  r=2*math.pi/math.sqrt(N)
  B=max(10,math.ceil(math.log(4/(-math.expm1(-r)))/r))
  if B>10**9:counts['too_many']+=1;continue
  out.append(dict(m=m,n=n,curve=names[c],N=N,B=B))
out.sort(key=lambda x:(x['N'],x['m'],x['n'],x['curve']))
stored=list(csv.DictReader((repo/'data/lvalues/jobs/lcert_c18_open_jobs_m151_250.csv').open()))
key=lambda x:(int(x['m']),int(x['n']),x['curve'])
expected=[key(x) for x in out];actual=[key(x) for x in stored]
batch=list(csv.DictReader((repo/'data/lvalues/lcert_c18_batch1_m151_250.csv').open()))
d=dict(fibers=len(rows),curve_count=sum(1 for i in range(4) for l in (h/f'jobs-gp-{i}.out').open() if l.startswith('J|')),
 eligible=len(out),eligible_fibers=len({k[:2] for k in expected}),counts=counts,errors=errors,
 missing=sorted(set(expected)-set(actual)),extra=sorted(set(actual)-set(expected)),duplicates=len(actual)-len(set(actual)),
 same_conductor_order=all(out[i]['N']<=out[i+1]['N'] for i in range(len(out)-1)),
 stored_matches_conductor_order=all(dict((key(x),x['N']) for x in out)[actual[i]]<=dict((key(x),x['N']) for x in out)[actual[i+1]] for i in range(len(actual)-1)),
 batch_is_first=set(map(key,batch))==set(actual[:len(batch)]))
(h/'job-audit.json').write_text(json.dumps(d,indent=2)+'\n')
(h/'job-recomputed.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(d,indent=2))
