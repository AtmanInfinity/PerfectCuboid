#!/usr/bin/env python3
"""Count recorded tail bounds above the documented default tolerance."""
import csv,json,os
from decimal import Decimal as D
from pathlib import Path
R=Path(os.environ['REPO']);O=Path(os.environ['OUTPUT'])
out={}
for file in ['e3_lcert_m2_150.csv','lcert_m101_150.csv']:
 with (R/'data/lvalues'/file).open() as f: rows=list(csv.DictReader(f))
 out[file]=dict(rows=len(rows),above_default=sum(D(r['tail_bound'])>D('.001') for r in rows),
                max_recorded_tail=str(max(D(r['tail_bound']) for r in rows)))
(O/'bound-inventory.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
