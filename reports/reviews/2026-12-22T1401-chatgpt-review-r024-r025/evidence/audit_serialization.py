"""Check stored certificates with exact tails and conservative binary64 allowances."""
import csv,json,pathlib,sys
from fractions import Fraction as F
repo=pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0,str(repo/'src'))
from lcert import bounds
rows=0;minmargin=None;worst=None;fails=[]
for f in sorted((repo/'data/lvalues').glob('*.csv')):
    with f.open() as h:
        for r in csv.DictReader(h):
            if r.get('certified')!='True' or 'terms' not in r:continue
            _,T=bounds(None,int(r['conductor']),int(r['terms']))
            S=F(r['S']);R=F(r['round_bound']);eps=F(1,2**52)
            margin=abs(S)*(1-eps)-T-R*(1+eps)
            rows+=1
            if minmargin is None or margin<minmargin:
                minmargin=margin;worst=[f.name,r['m'],r['n'],r['curve']]
            if margin<=0:fails.append([f.name,r['m'],r['n'],r['curve']])
out=dict(rows=rows,min_margin=float(minmargin),worst=worst,failures=fails)
pathlib.Path(__file__).with_name('serialization-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
