"""Audit stored certified inequalities and measure float serialization loss."""
import csv,json,pathlib,sys
from fractions import Fraction as F
repo=pathlib.Path(sys.argv[1]).resolve();here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(repo/'src'))
from lcert import bounds
count=below=0;worst=F(0);minmargin=None;fail=[];newbelow=[]
for p in sorted((repo/'data/lvalues').glob('*.csv')):
 with p.open() as f:
  for r in csv.DictReader(f):
   if r.get('certified')!='True' or 'terms' not in r:continue
   count+=1
   q,T=bounds(None,int(r['conductor']),int(r['terms']))
   stored=F(r['tail_bound']);S=F(r['S']);R=F(r['round_bound']);margin=abs(S)-T-R
   if stored<T:
    below+=1;worst=max(worst,(T-stored)/T)
    if p.name=='lcert_c15_open_m101_150.csv':newbelow.append([r['m'],r['n'],r['curve']])
   if margin<=0:fail.append([p.name,r['m'],r['n'],r['curve']])
   if minmargin is None or margin<minmargin:minmargin=margin
out=dict(certified_rows=count,stored_tail_below_exact_upper=below,max_relative_shortfall=float(worst),
         min_margin_using_exact_tail=float(minmargin),failures=fail,underrounded_in_current_table=newbelow)
(here/'stored-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
