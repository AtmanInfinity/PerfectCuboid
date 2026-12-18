#!/usr/bin/env python3
"""Merge independently computed E3 slices after all workers have finished."""
import os,csv,json
from pathlib import Path
O=Path(os.environ['OUTPUT']); R=Path(os.environ['REPO'])
parts=['independent-e3-prefix.jsonl']+[f'independent-e3part-{a}-{b}.jsonl' for a,b in
 [(1020,1030),(1030,1060),(1060,1090),(1090,1120),(1120,1150)]]
rows=[]
for n in parts:
 rows.extend(json.loads(s) for s in (O/n).read_text().splitlines())
with (R/'data/lvalues/e3_lcert_m2_150.csv').open() as f: expected=list(csv.DictReader(f))
assert len(rows)==len(expected)==1150
for a,b in zip(rows,expected):
 assert (a['m'],a['n'],a['curve'])==(int(b['m']),int(b['n']),b['curve'])
 assert a['nonzero'] and a['recorded_certified']
(O/'independent-e3all.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
print('Merged',len(rows),'independent E3 checks.')
