"""Combine completed independent sums and compare to stored decimal values."""
import csv,json,os,pathlib
from fractions import Fraction as F
h=pathlib.Path(__file__).resolve().parent
r=pathlib.Path(os.environ.get('REPO',h.parent/'repo'))
files=['lcert_c18_batch2_m151_250.csv','lcert_c18_large_m101_150.csv']
rows={}
for f in files:
 for x in csv.DictReader((r/'data/lvalues'/f).open()):
  rows[(int(x['m']),int(x['n']),x['curve'])]=x
out={}
for f in ['lvalue-results.json','lvalue-retry.json']:
 for x in json.loads((h/f).read_text())['results']:
  key=x['m'],x['n'],x['curve'];y=rows[key]
  # Both sums have a finite precision error. Stored output is binary64.
  allowance=F(x['tail_upper'])+F(x['rounding_upper'])+F(y['tail_bound'])+F(y['round_bound'])+abs(F(y['S']))*F(1,2**52)
  delta=abs(F(x['S'])-F(y['S']))
  out[key]=dict(x,agrees_with_stored=delta<=allowance,absolute_difference=str(float(delta)),comparison_allowance=str(float(allowance)),origin=f)
out=list(out.values())
(h/'combined-lvalues.json').write_text(json.dumps(out,indent=2)+'\n')
print('Completed',len(out),'nonzero',sum(x['nonzero'] for x in out),'agree',sum(x['agrees_with_stored'] for x in out))
