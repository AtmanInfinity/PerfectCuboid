import csv, json, pathlib, collections, sys
from fiber_status import collect, summary
P=pathlib.Path
def rows(p):
    with open(p,newline='') as f: return list(csv.DictReader(f))
def keys(p): return {(int(r['m']),int(r['n'])) for r in rows(p)}
C=dict(e3_census='data/census/fiber_census_m101_150.json',e3_lvalues='data/lvalues/e3_lvalues_ambiguous_m2_150.csv',
       pair_census='data/census/pair_census_m101_150.csv',e2_census='data/census/e2_census_undecided_m101_150.csv',
       isogeny_rank=['data/census/isogeny_rank_m101_150_complete.csv'],
       lcert=['data/lvalues/lcert_m101_150.csv','data/lvalues/covering_lcert_m101_150.csv',
              'data/lvalues/covering_lcert_r019_m101_150.csv','data/lvalues/lcert_c15_open_m101_150.csv',
              'data/lvalues/lcert_c18_large_m101_150.csv','data/lvalues/lcert_c18_e2b_m101_150.csv'],
       covering=['data/census/covering_m101_150.csv','data/census/covering_etr_m101_150.csv'],
       magma_descent=['data/census/magma_descent_m101_150.csv'])
for cond in (False,True):
    d=C.copy()
    if not cond: d.pop('magma_descent')
    s=collect(101,150,**d)
    actual={k for k,v in s.items() if not v}
    target=keys('data/census/open_fibers'+('_conditional' if cond else '')+'_m101_150.csv')
    print('101-150 conditional',cond,summary(s),'list differences', sorted(actual-target),sorted(target-actual))
D=dict(pair_census='data/census/pair_census_m151_250.csv',e2_census='data/census/e2_census_undecided_m151_250.csv',
       isogeny_rank=['data/census/isogeny_rank_m151_250.csv'],
       covering=['data/census/covering_m151_250.csv','data/census/covering_etr_m151_250.csv'],
       lcert=['data/lvalues/lcert_c18_batch1_m151_250.csv','data/lvalues/lcert_c18_batch2_m151_250.csv'])
s=collect(151,250,**D)
actual={k for k,v in s.items() if not v}; target=keys('data/census/open_fibers_m151_250.csv')
print('151-250',summary(s),'list differences',sorted(actual-target),sorted(target-actual))
b=rows('data/lvalues/lcert_c18_batch2_m151_250.csv')
print('batch2',len(b),'certified',collections.Counter(r['curve'] for r in b if r['certified']=='True'),
      'maxN',max(int(r['conductor']) for r in b),'maxB',max(int(r['terms']) for r in b))
jobs=[tuple(r[k] for k in ('m','n','curve')) for r in rows('data/lvalues/jobs/lcert_c18_large_jobs_m151_250.csv')]
batch={tuple(r[k] for k in ('m','n','curve')) for r in b}
print('first 3 large',[(j,j in batch) for j in jobs[:3]],'large count',len(jobs))
for f in ['data/lvalues/lcert_c18_e2b_m101_150.csv','data/lvalues/lcert_c18_batch2_m151_250.csv']:
    rr=rows(f)
    print(f,'cert margins',min(abs(float(r['S']))-float(r['tail_bound'])-float(r['round_bound']) for r in rr if r['certified']=='True'))
