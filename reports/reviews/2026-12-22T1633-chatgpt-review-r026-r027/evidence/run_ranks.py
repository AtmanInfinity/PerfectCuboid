import csv,pathlib,subprocess,sys,json,ast,concurrent.futures
repo,gp=map(lambda p:pathlib.Path(p).resolve(),sys.argv[1:3]);h=pathlib.Path(__file__).resolve().parent
read=lambda p:list(csv.DictReader((repo/p).open()))
jobs=[(int(r['m']),int(r['n'])) for r in read('data/census/jobs/undecided_after_r024_m151_250.csv')]
expected={(int(r['m']),int(r['n'])):r for r in read('data/census/covering_m151_250.csv')}
assert len(jobs)==len(set(jobs))==2112 and set(jobs)==set(expected)
out=h/'rank-run';out.mkdir(exist_ok=False)
def run(i):
 s=f'default(parisizemax,2000000000);\nread("{h}/rank.gp");\n'
 for m,n in jobs[i::8]:s+=f'iferr(row({m},{n}),e,print("ERR|{m}|{n}|",e));\n'
 with (out/f'{i}.out').open('w') as f,(out/f'{i}.err').open('w') as e:
  return subprocess.run([str(gp),'-fq','-s','256M'],input=s,text=True,stdout=f,stderr=e).returncode
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:codes=list(ex.map(run,range(8)))
seen=set();errors=[];counts=[0]*4;excluded=set()
names=['e_plus','e_minus','e_tr','e_tr_m1']
for f in sorted(out.glob('*.out')):
 for l in f.read_text().splitlines():
  if not l.startswith('ROW|'):errors.append(l);continue
  _,m,n,c,t,s,up=l.split('|');m,n,c,t,s=map(int,(m,n,c,t,s));c-=1;k=(m,n,c);seen.add(k)
  r=expected[m,n];u=ast.literal_eval(up);name=names[c]
  if t!=int(r[name+'_torsion']) or s!=int(r[name+'_iso_size']) or u!=list(map(int,r[name+'_iso_upper'].split())):
   errors.append(dict(key=k,tors=t,size=s,upper=u))
  if 0 in u and t==[8,8,4,4][c]:
   counts[c]+=1;excluded.add((m,n))
missing=sorted({(m,n,c) for m,n in jobs for c in range(4)}-seen)
d=dict(fibers=len(jobs),curves=len(seen),missing=missing,errors=errors,returncodes=codes,rank0_counts=dict(zip(names,counts)),excluded=len(excluded))
(h/'rank-summary.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2))
