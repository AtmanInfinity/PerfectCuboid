import csv,math,collections,json
from pathlib import Path
from cypari2 import Pari
from lcert_census import CURVES,curve_for
from fiber_status import summary
import sys
root=Path(__file__).parent/'snapshot'
sys.path.insert(0,str(root/'tests'))
from test_r020_counts import _r020_status
from test_r030_counts import EXTRA
C=root/'data/census'
def pairs(p):
 with open(p,newline='') as f:return {(int(r['m']),int(r['n'])) for r in csv.DictReader(f)}
allf={(m,n) for m in range(101,151) for n in range(1,m) if math.gcd(m,n)==1 and (m-n)%2}
old=pairs(C/'jobs/undecided_after_r030_m101_150.csv')
new=pairs(C/'covering_qc_proved_m101_150.csv')
openf=pairs(C/'open_fibers_m101_150.csv')
cond=pairs(C/'open_fibers_conditional_m101_150.csv')
base=_r020_status(extra_lcert=EXTRA)
assert old=={k for k,v in base.items() if not v}
assert old-new==openf and new<=old and len(allf)==2542
magma=set()
with open(C/'magma_descent_m101_150.csv') as f:
 for r in csv.DictReader(f):
  if r.get('status')=='ok' and r['rank_bound']=='0' and r['torsion']==r['required_torsion']:
   if r['curve'] in ('uv','uw','vw') or int(r['n'])>=0:magma.add((int(r['m']),int(r['n'])))
# Conditional selection is also checked by the canonical routine, including covering guards.
conditional=_r020_status(extra_lcert=EXTRA,covering_qc_proved=[str(C/'covering_qc_proved_m101_150.csv')],magma_descent=[str(C/'magma_descent_m101_150.csv')])
assert cond=={k for k,v in conditional.items() if not v}
with open(C/'parity_triage_m101_150.csv') as f:
 signs=collections.defaultdict(dict)
 for r in csv.DictReader(f):signs[int(r['m']),int(r['n'])][r['curve']]=int(r['root_number'])
negative={k for k in old if len(signs[k])==8 and all(s==-1 for s in signs[k].values())}
P=Pari();P.allocatemem(100_000_000,1_000_000_000,silent=True)
for m,n in sorted(negative):
 for c,v in signs[m,n].items():
  E=P.ellminimalmodel(curve_for(P,m,n,c))
  assert int(P.ellrootno(E))==v,(m,n,c)
print(json.dumps({'fibers':len(allf),'before':len(old),'new':len(new),'settled':len(allf)-len(openf),'open':len(openf),'conditional_open':len(cond),'all_negative_before':sorted(negative),'negative_new':len(negative&new),'negative_remaining':sorted(negative&openf),'root_numbers_recomputed':sum(len(signs[k]) for k in negative)},indent=2))
