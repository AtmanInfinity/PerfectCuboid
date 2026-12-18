#!/usr/bin/env python3
"""Check R-012 coverage against independently enumerated primitive fibers."""
import os,json,csv,math
from pathlib import Path
R=Path(os.environ['REPO']);O=Path(os.environ['OUTPUT'])
D=R/'reports/reviews/2026-12-17-chatgpt-abc-and-descent/descent'
allf={(m,n) for m in range(151,251) for n in range(1,m) if math.gcd(m,n)==1 and (m-n)%2}
cert=set(); screens=set(); counts={}
for lo,hi in [(151,200),(201,250)]:
 data=json.loads((D/f'screen_m{lo}_{hi}_certificates.json').read_text())
 keys={(x['m'],x['n']) for x in data};cert|=keys;counts[f'{lo}-{hi}']=len(keys)
 with (D/f'screen_m{lo}_{hi}.csv').open() as f: rs=list(csv.DictReader(f))
 screens|={(int(x['m']),int(x['n'])) for x in rs}
 assert keys=={(int(x['m']),int(x['n'])) for x in rs if x['exclude_fiber_candidate']=='True'}
assert screens==allf and cert<=allf
with (R/'data/census/e3_rank0_m151_250_pari_check.csv').open() as f: pari=list(csv.DictReader(f))
pari_keys={(int(x['m']),int(x['n'])) for x in pari}
out=dict(admissible=len(allf),certified=len(cert),not_certified=len(allf-cert),per_range=counts,pari_csv_matches=pari_keys==cert)
(O/'screen-check.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
