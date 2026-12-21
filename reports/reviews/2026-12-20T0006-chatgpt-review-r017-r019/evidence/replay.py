"""Recompute covering classifications and audit row counts. Run at workspace root."""
import csv,json,sys,hashlib,zipfile,collections,math
from pathlib import Path
from fractions import Fraction
root=Path('review20')
sys.path.insert(0,str(root/'src'))
import fiber_status,covering_census
def rows(f):
 with (root/f).open() as fp:return list(csv.DictReader(fp))
def paths(p):return [str(x) for x in sorted((root/p).glob('*.csv'))]
def stat(**kwargs):return fiber_status.collect(101,150,**kwargs)
def ds(p):return str(root/p)
c='data/census/';l='data/lvalues/'
base=dict(e3_census=ds(c+'fiber_census_m101_150.json'),e3_lvalues=ds(l+'e3_lvalues_ambiguous_m2_150.csv'),
 pair_census=ds(c+'pair_census_m101_150.csv'),e2_census=ds(c+'e2_census_undecided_m101_150.csv'),
 pair_lvalues=[ds(l+'pair_lvalues_numeric_m101_150.csv')],isogeny_rank=[ds(c+'isogeny_rank_m101_150.csv'),ds(c+'isogeny_rank_m101_150_complete.csv')],
 lcert=[ds(l+x) for x in ['e3_lcert_m2_150.csv','lcert_m101_150.csv','lcert_uv_cycle9_m101_150.csv']])
cov=[ds(c+'covering_m101_150.csv')]
base0=stat(**base)
base1=stat(**base,covering=cov)
base2=stat(**{**base,'lcert':base['lcert']+[ds(l+'covering_lcert_m101_150.csv')]},covering=cov)
base3=stat(**{**base,'lcert':base['lcert']+[ds(l+'covering_lcert_m101_150.csv'),ds(l+'covering_lcert_r019_m101_150.csv')]},covering=cov)
base4=stat(**{**base,'lcert':base['lcert']+[ds(l+'covering_lcert_m101_150.csv'),ds(l+'covering_lcert_r019_m101_150.csv')]},covering=cov,covering_qc=[ds(c+'covering_qc_m101_150.csv')])
base5=stat(**{**base,'lcert':base['lcert']+[ds(l+'covering_lcert_m101_150.csv'),ds(l+'covering_lcert_r019_m101_150.csv')]},covering=cov,covering_qc=[ds(c+'covering_qc_m101_150.csv')],t2_qc=[ds(c+'t2_qc_m101_150.csv')])
report={'counts':[fiber_status.summary(s) for s in [base0,base1,base2,base3,base4,base5]]}
report['open_final']=[list(k) for k,v in base5.items() if not v]
report['increments']=[len({k for k,v in b.items() if v and not a[k]}) for a,b in zip([base0,base1,base2,base3,base4],[base1,base2,base3,base4,base5])]
# exact input checksum and complete byte reads
req=json.loads((root/'review-request.json').read_text())
manifest={}
for item in req['files']:
 p=root/item['path'];b=p.read_bytes();h=hashlib.sha256(b).hexdigest()
 assert h==item['sha256'],p
 manifest[item['path']]={'bytes':len(b),'sha256':h}
report['files_read_and_hashed']=len(manifest)
# Every recorded L-value comparison, using exact decimal-to-rational conversion
for name in ['covering_lcert_m101_150.csv','covering_lcert_r019_m101_150.csv']:
 rr=rows(l+name); report[name]=[]
 for r in rr:
  a=abs(Fraction(r['S'])); b=Fraction(r['tail_bound'])+Fraction(r['round_bound'])
  report[name].append([int(r['m']),int(r['n']),r['curve'],r['certified'],a>b,str(a-b)])
  assert (r['certified']=='True')==(a>b)
# Compare all 423 independently regenerated class counts
results=[]
for r in rows(c+'covering_m101_150.csv'):
 m,n=int(r['m']),int(r['n'])
 actual=covering_census.verify_covering_classes(m,n)
 for field in ['selmer_dim','survivors','id_classes','inf_classes','other_classes']:
  if int(r[field])!=actual[field]:results.append([m,n,field,r[field],actual[field]])
 assert r['good_primes_used']==' '.join(map(str,actual['good_primes_used'])),(m,n)
report['covering_replay_mismatches']=results
print(json.dumps(report,indent=2))
