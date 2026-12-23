import csv,json,math,collections
from pathlib import Path
from fiber_status import collect,summary
root=Path(__file__).parent/'snapshot'; c=root/'data/census'; l=root/'data/lvalues'
def read(p):
 with p.open() as f:return list(csv.DictReader(f))
def mn(r):return int(r['m']),int(r['n'])
fibers={(m,n) for m in range(151,251) for n in range(1,m) if math.gcd(m,n)==1 and (m+n)%2}
pair=read(c/'pair_census_m151_250.csv');e2=read(c/'e2_census_undecided_m151_250.csv');iso=read(c/'isogeny_rank_m151_250.csv')
cov=read(c/'covering_m151_250.csv')+read(c/'covering_etr_m151_250.csv')
covered={mn(r) for r in cov if r['other_classes']=='0'}
settled={mn(r) for r in pair if r['excluded_by'].strip()}
settled|={mn(r) for r in e2 if 'e2b' in r['excluded_by'].split()}
settled|={mn(r) for r in iso if r['rank0']=='True'}
settled|={mn(r) for r in cov if r['excluded']=='True' and r['excluded_by'].strip()}
print('fibers',len(fibers),'pre-L',len(settled),'other classes nonzero',sum(r['other_classes']!='0' for r in cov))
for i in (1,2,3):
 rows=read(l/f'lcert_c18_batch{i}_m151_250.csv')
 new={mn(r) for r in rows if r['certified']=='True' and (r['curve'] not in ('e_plus','e_minus','e_tr','e_tr_m1') or mn(r) in covered)}
 print('batch',i,'cert fibers',len(new),'new',len(new-settled))
 settled|=new
print('excluded',len(settled),'open',len(fibers-settled))
listed={mn(r) for r in read(c/'open_fibers_m151_250.csv')}
assert listed==fibers-settled
s=collect(151,250,pair_census=str(c/'pair_census_m151_250.csv'),e2_census=str(c/'e2_census_undecided_m151_250.csv'),isogeny_rank=[str(c/'isogeny_rank_m151_250.csv')],covering=[str(c/'covering_m151_250.csv'),str(c/'covering_etr_m151_250.csv')],lcert=[str(l/f'lcert_c18_batch{i}_m151_250.csv') for i in (1,2,3)])
assert {k for k,v in s.items() if not v}==listed
print('fiber_status',summary(s),'open list exact match')
