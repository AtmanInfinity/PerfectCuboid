import csv,json,sys,pathlib,collections,os,hashlib,zipfile
r=pathlib.Path(os.environ.get('REPO',pathlib.Path(__file__).resolve().parent.parent/'repo'))
h=pathlib.Path(__file__).resolve().parent
def rows(s):return list(csv.DictReader((r/s).open()))
def keys(s):return [(int(x['m']),int(x['n']),x['curve']) for x in rows(s)]
def fibers(s):return {(int(x['m']),int(x['n'])) for x in rows(s)}
L='data/lvalues/';J=L+'jobs/';C='data/census/'
b1=keys(L+'lcert_c18_batch1_m151_250.csv');b2=keys(L+'lcert_c18_batch2_m151_250.csv')
o=keys(J+'lcert_c18_open_jobs_m151_250.csv');large=keys(J+'lcert_c18_large_jobs_m151_250.csv')
remaining=[k for k in o if k not in set(b1)]
assert len(b2)==len(set(b2)) and not set(b1)&set(b2)
assert set(b2)<=set(remaining)|set(large)
b2large=[k for k in b2 if k in set(large)]
assert len(b2large)==2
assert set(b2)-set(b2large)<=set(remaining)
c1={k[:2] for k,x in zip(b1,rows(L+'lcert_c18_batch1_m151_250.csv')) if x['certified']=='True'}
c2={k[:2] for k,x in zip(b2,rows(L+'lcert_c18_batch2_m151_250.csv')) if x['certified']=='True'}
not_recorded=set(remaining)-set(b2)
omission_counts=dict(total=len(not_recorded),settled_in_batch1=sum(k[:2] in c1 for k in not_recorded),settled_only_in_batch2=sum(k[:2] in c2-c1 for k in not_recorded),still_open=sum(k[:2] not in c1|c2 for k in not_recorded))
cert=[x for x in rows(L+'lcert_c18_batch2_m151_250.csv') if x['certified']=='True']
old=fibers(C+'jobs/undecided_after_r027_m151_250.csv')
settled={(int(x['m']),int(x['n'])) for x in cert}
assert settled<=old
sys.path.insert(0,str(r/'src'))
from fiber_status import collect,summary
sys.path.insert(0,str(r/'tests'))
from test_r020_counts import _r020_status
def path(s):return str(r/s)
status=collect(151,250,pair_census=path(C+'pair_census_m151_250.csv'),e2_census=path(C+'e2_census_undecided_m151_250.csv'),
 isogeny_rank=[path(C+'isogeny_rank_m151_250.csv')],covering=[path(C+'covering_m151_250.csv'),path(C+'covering_etr_m151_250.csv')],
 lcert=[path(L+'lcert_c18_batch1_m151_250.csv'),path(L+'lcert_c18_batch2_m151_250.csv')])
assert {k for k,v in status.items() if not v}==fibers(C+'open_fibers_m151_250.csv')==old-settled
extra=[path(L+'lcert_c18_large_m101_150.csv'),path(L+'lcert_c15_open_m101_150.csv')]
base=_r020_status(extra_lcert=extra);cond=_r020_status(extra_lcert=extra,magma_descent=[path(C+'magma_descent_m101_150.csv')])
assert {k for k,v in base.items() if not v}==fibers(C+'open_fibers_m101_150.csv')
assert {k for k,v in cond.items() if not v}==fibers(C+'open_fibers_conditional_m101_150.csv')
six=keys(L+'lcert_c18_large_m101_150.csv');sj=keys(J+'lcert_c18_large_jobs_m101_150.csv')
assert set(six)==set(sj) and len(six)==6
sixcert=[x for x in rows(L+'lcert_c18_large_m101_150.csv') if x['certified']=='True']
pairs={(int(x['m']),int(x['n'])) for x in sixcert}
before=fibers(C+'jobs/undecided_after_r025_m101_150.csv')
beforecond=fibers(C+'jobs/undecided_after_r025_conditional_m101_150.csv')
assert before-{k for k,v in base.items() if not v}==pairs
assert beforecond=={k for k,v in cond.items() if not v}
out=dict(batch1=len(b1),open_jobs=len(o),large_jobs=len(large),batch2=len(b2),batch2_large=b2large,open_jobs_not_in_either_batch=omission_counts,
 new_fibers=sorted(settled),certified_by_curve=dict(collections.Counter(x['curve'] for x in cert)),r028=summary(status),
 r029=summary(base),r029_conditional=summary(cond),r029_certified=sixcert,
 r029_new_vs_unconditional=sorted(pairs),r029_already_conditional=sorted(pairs-beforecond))
(h/'counts.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
