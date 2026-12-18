#!/usr/bin/env python3
"""Merge independently evaluated numerical L1 zeros."""
import os,csv,json
from pathlib import Path
O=Path(os.environ['OUTPUT']); R=Path(os.environ['REPO'])
parts=['zero-prefix.jsonl']+[f'zero-part-{a}-{b}.jsonl' for a,b in [(163,175),(175,190),(190,205)]]
rows=[json.loads(s) for n in parts for s in (O/n).read_text().splitlines()]
with (R/'data/lvalues/e3_lvalues_ambiguous_m2_150.csv').open() as f:
 expected=[r for r in csv.DictReader(f) if r['L1_zero']=='True']
assert len(rows)==len(expected)==205
for a,b in zip(rows,expected):
 assert (a['m'],a['n'])==(int(b['m']),int(b['n'])) and a['numerical_zero']
(O/'zero-check.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
print('Merged',len(rows),'numerical zero checks.')
