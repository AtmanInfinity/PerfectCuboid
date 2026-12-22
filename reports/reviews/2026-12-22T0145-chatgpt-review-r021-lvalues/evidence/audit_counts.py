"""Check hashes, R-021 candidate selection, stored decisions, and fiber counts.
Usage: PYTHONPATH=repo/src python audit_counts.py INPUT REPO OUT
"""
import csv,hashlib,json,sys,zipfile
from pathlib import Path
inp,repo,out=map(Path,sys.argv[1:])
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
req=json.loads((inp/'review-request.json').read_text())
checks=[]
for r in req['files']:
    p=repo/r['path']
    if not p.exists():p=inp/r['path']
    checks.append(dict(path=r['path'],match=sha(p)==r['sha256']))
assert all(r['match'] for r in checks)
outer=[]
for line in (inp/'SHA256SUMS.txt').read_text().splitlines():
    h,name=line.split(None,1);outer.append(dict(path=name,match=sha(inp/name)==h))
assert all(r['match'] for r in outer)
with zipfile.ZipFile(inp/'repository-e4de306.zip') as z:comment=z.comment.decode()
assert comment==req['commit']
def key(r):return int(r['m']),int(r['n']),r['curve']
D=repo/'data'
iv=read(D/'census/open_invariants_m101_150.csv')
assert len(iv)==len(set(map(key,iv)))==896
assert len({key(r)[:2] for r in iv})==128
eligible=[r for r in iv if r['root_number']=='1' and r['torsion']==r['required_torsion']
          and int(r['conductor'])<2**64 and r['rank_upper']!='0']
prior=set()
for p in (D/'lvalues').glob('*.csv'):
    if p.name=='lcert_c15_open_m101_150.csv':continue
    rs=read(p)
    if rs and 'curve' in rs[0]:prior.update(map(key,rs))
jobs=read(D/'lvalues/jobs/lcert_c15_open_jobs.csv')
assert {key(r) for r in eligible}-prior==set(map(key,jobs))
results=read(D/'lvalues/lcert_c15_open_m101_150.csv')
ivmap={key(r):r for r in iv}
first=sorted(jobs,key=lambda r:int(ivmap[key(r)]['conductor']))[:82]
assert {key(r) for r in first}==set(map(key,results))
from fractions import Fraction as F
for r in results:
    s,t,e=map(F,(r['S'],r['tail_bound'],r['round_bound']))
    assert (abs(s)>t+e)==(r['certified']=='True')
    if r['certified']=='False':assert abs(s)<F(1,10000)
    assert int(r['conductor'])==int(ivmap[key(r)]['conductor'])
cert=[dict(m=r['m'],n=r['n'],curve=r['curve']) for r in results if r['certified']=='True']
assert {(int(r['m']),int(r['n']),r['curve']) for r in cert}=={(109,84,'e_minus'),(144,137,'uv')}
from fiber_status import collect,summary
kw=dict(e3_census=str(D/'census/fiber_census_m2_150.json'),
 e3_lvalues=str(D/'lvalues/e3_lvalues_ambiguous_m2_150.csv'),
 pair_census=str(D/'census/pair_census_m101_150.csv'),
 e2_census=str(D/'census/e2_census_undecided_m101_150.csv'),
 isogeny_rank=[str(D/'census/isogeny_rank_m101_150_complete.csv')],
 lcert=[str(D/'lvalues'/n) for n in ('lcert_m101_150.csv','covering_lcert_m101_150.csv','covering_lcert_r019_m101_150.csv')],
 covering=[str(D/'census'/n) for n in ('covering_m101_150.csv','covering_etr_m101_150.csv')])
before=collect(101,150,**kw)
kw['lcert'].append(str(D/'lvalues/lcert_c15_open_m101_150.csv'))
after=collect(101,150,**kw)
opens={(int(r['m']),int(r['n'])) for r in read(D/'census/open_fibers_m101_150.csv')}
assert opens=={k for k,v in after.items() if not v}
cover={(int(r['m']),int(r['n'])):r for r in read(D/'census/covering_m101_150.csv')}
assert cover[109,84]['other_classes']=='0'
outcome=dict(commit_comment=comment,file_checks=checks,package_checks=outer,
 invariant_rows=len(iv),eligible_before_prior=len(eligible),eligible_after_prior=len(jobs),
 evaluated=len(results),max_evaluated_conductor=max(int(r['conductor']) for r in results),
 min_unevaluated_conductor=min(int(ivmap[key(r)]['conductor']) for r in jobs if key(r) not in {key(x) for x in results}),
 certificates=cert,uncertified=len(results)-len(cert),before=summary(before),after=summary(after),
 covering_109_84_other_classes=cover[109,84]['other_classes'],open_list_matches=True)
out.write_text(json.dumps(outcome,indent=2)+'\n')
print(json.dumps({k:v for k,v in outcome.items() if k not in ('file_checks','package_checks')},indent=2))
