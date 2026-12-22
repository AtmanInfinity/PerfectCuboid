"""Fresh R-024 GP rerun. Usage: python reproduce_rank.py REPO GP NEW_OUTPUT_DIR [LIMIT]."""
import ast,csv,json,pathlib,subprocess,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
repo,gp,out=map(lambda s:pathlib.Path(s).resolve(),sys.argv[1:4])
out.mkdir(parents=True,exist_ok=False)
here=pathlib.Path(__file__).resolve().parent
def rows(p):
    with (repo/p).open(newline='') as f:return list(csv.DictReader(f))
want={(int(r['m']),int(r['n'])) for r in rows('data/census/jobs/undecided_after_r023_m151_250.csv')}
jobs=[(m,n,c) for m,n in sorted(want) for c in ('uv','uw','e2b')]
expected={(int(r['m']),int(r['n']),r['curve']):r for r in rows('data/census/isogeny_rank_m151_250.csv')}
assert len(jobs)==len(set(jobs))==9306 and set(jobs)==set(expected)
jobs.sort()
if len(sys.argv)>4:jobs=jobs[:int(sys.argv[4])]
def part(i):
    inp=f'default(parisizemax,2000000000);\nread("{here}/review_rank.gp");\n'
    for m,n,c in jobs[i::7]:
        inp+=f'iferr(runrow({m},{n},"{c}"),e,print("ERR|{m}|{n}|{c}|",e));\n'
    with (out/f'{i}.out').open('w') as f,(out/f'{i}.err').open('w') as e:
        return subprocess.run([str(gp),'-fq','-s','256M'],input=inp,text=True,stdout=f,stderr=e).returncode
with ThreadPoolExecutor(max_workers=7) as pool:codes=list(pool.map(part,range(7)))
seen=set();bad=[];pos=Counter();fib=set()
for f in sorted(out.glob('*.out')):
    for l in f.read_text().splitlines():
        if not l.startswith('ROW|'):bad.append(l);continue
        _,m,n,c,t,s,z,v=l.split('|',7);k=(int(m),int(n),c);seen.add(k);v=ast.literal_eval(v);r=expected[k]
        if (c=='e2b' and int(s)!=0) or (c!='e2b' and int(t)!=4) or int(z)!=int(r['class_size']) or v!=list(map(int,r['upper_bounds'].split())) or (0 in v)!=(r['rank0']=='True'):
            bad.append(dict(key=k,got=v,expected=r))
        if 0 in v:pos[c]+=1;fib.add(k[:2])
result=dict(requested=len(jobs),completed=len(seen),missing=sorted(set(jobs)-seen),errors=bad,positive=dict(pos),fibers=len(fib),returncodes=codes)
(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('missing','errors')},indent=2))
