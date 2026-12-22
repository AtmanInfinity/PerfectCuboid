"""Audit checksums, reconstruct the seeded sample and parse recorded Magma transcripts.
Run python3 audit_results.py INPUTDIR REPO EVIDENCE. Does not contact Magma.
"""
import csv,hashlib,json,random,re,sys,zipfile
from fractions import Fraction as F
from pathlib import Path
inp,repo,out=map(Path,sys.argv[1:4])
def read(p):return list(csv.DictReader(p.open()))
def sha(b):return hashlib.sha256(b).hexdigest()
req=json.loads((inp/'review-request.json').read_text())
checks=[]
for f in req['files']:
 p=repo/f['path']
 if not p.exists():p=inp/f['path']
 checks.append(dict(path=f['path'],match=sha(p.read_bytes())==f['sha256']))
outer=[]
for line in (inp/'SHA256SUMS.txt').read_text().splitlines():
 h,n=line.split(None,1);outer.append(dict(path=n,match=sha((inp/n).read_bytes())==h))
with zipfile.ZipFile(inp/'repository-3e73b9c.zip') as z:comment=z.comment.decode()
sample=read(inp/'r023-magma-sample.csv')
pairs=read(repo/'data/census/pair_census_m151_250.csv')
e2=read(repo/'data/census/e2_census_undecided_m151_250.csv')
key=lambda r:(int(r['m']),int(r['n']))
rng=random.Random(2026122201)
p=rng.sample([r for r in pairs if r['excluded_by']],20)
want=[(*key(r),rng.choice(r['excluded_by'].split())) for r in p]
want += [(*key(r),'e2b') for r in rng.sample([r for r in e2 if 'e2b' in r['excluded_by'].split()],15)]
controls=[(*key(r),c) for r in pairs for c in ('uv','uw','vw') if int(r[c+'_rank_lower'])>0]
want+=rng.sample(controls,5)
sample_match=want==[(*key(r),r['curve']) for r in sample]
initial=json.loads((out/'magma-initial.json').read_text())
retry={r['index']:r for r in json.loads((out/'magma-descent-retries.json').read_text())}
rank={r['index']:r for r in json.loads((out/'magma-rank-retries.json').read_text())}
def output_block(s):
 return s.split('separator "Resize output"')[0].split('generic: torsion ')[-1] if 'generic: torsion ' in s else s
def valid_point(point,a):
 try:
  x,y,z=map(F,point.strip('()').split(' : '));assert z==1
  a1,a2,a3,a4,a6=a
  return y*y+a1*x*y+a3*y==x**3+a2*x*x+a4*x+a6 and 2*y+a1*x+a3==0
 except (ValueError,AssertionError,ZeroDivisionError):return False
results=[]
for i,r in enumerate(sample):
 s=retry.get(i,initial[i]).get('snapshot') or ''
 block=output_block(s)
 points=re.findall(r'point (\([^)]*\)) bound (\d+)',block)
 tors_all=re.findall(r'(?:generic: )?torsion (\d+)',s)
 tor=int(tors_all[-1]) if tors_all else None
 rbs=re.findall(r'rankbounds (\d+) (\d+)',s)
 rb=re.search(r'(\d+) (\d+)', ' '.join(rbs[-1])) if rbs else re.search(r'rankbounds (\d+) (\d+)',rank.get(i,{}).get('snapshot') or '')
 a=json.loads(r['a_invariants'])
 results.append(dict(index=i,m=int(r['m']),n=int(r['n']),curve=r['curve'],role=r['role'],
   required_torsion=int(r['required_torsion']),torsion=tor,
   rankbounds=list(map(int,rb.groups())) if rb else None,
   rankbounds_retry_status=rank.get(i,{}).get('status'),
   points=[dict(point=p,bound=int(b),valid_2torsion=valid_point(p,a)) for p,b in points],
   best_bound=min((int(b) for _,b in points),default=None)))
(out/'magma-results.json').write_text(json.dumps(results,indent=2)+'\n')
(out/'input-check.json').write_text(json.dumps(dict(commit_comment=comment,commit_matches=comment==req['commit'],
 file_checks=checks,package_checks=outer,seed=2026122201,seeded_sample_matches=sample_match),indent=2)+'\n')
sys.path.insert(0,str(repo/'src'))
from fiber_status import collect,summary
status=collect(151,250,pair_census=str(repo/'data/census/pair_census_m151_250.csv'),
               e2_census=str(repo/'data/census/e2_census_undecided_m151_250.csv'))
opens={key(r) for r in read(repo/'data/census/open_fibers_m151_250.csv')}
r012={key(r) for r in read(repo/'data/census/e3_rank0_m151_250_pari_check.csv')}
counts=dict(**summary(status),pair_excluded=sum(bool(r['excluded_by']) for r in pairs),
 e2_rows=len(e2),e2b_excluded=sum('e2b' in r['excluded_by'].split() for r in e2),
 open_list_matches=opens=={k for k,v in status.items() if not v},
 r012_count=len(r012),r012_all_vw=all('pair_vw' in status[k] for k in r012))
(out/'stored-counts.json').write_text(json.dumps(counts,indent=2)+'\n')
print('checks',all(x['match'] for x in checks+outer),'sample',sample_match,'counts',counts)
print('Magma',len(results),'complete points',sum(len(r['points'])==3 for r in results),
 'valid points',sum(p['valid_2torsion'] for r in results for p in r['points']),
 'torsion matches',sum(r['torsion']==r['required_torsion'] for r in results),
 'excluded zero',sum(r['role']=='excluded' and r['best_bound']==0 for r in results),
 'controls positive',sum(r['role']=='control_positive_rank' and r['best_bound'] is not None and r['best_bound']>=1 for r in results),
 'rankbounds available',sum(r['rankbounds'] is not None for r in results))
