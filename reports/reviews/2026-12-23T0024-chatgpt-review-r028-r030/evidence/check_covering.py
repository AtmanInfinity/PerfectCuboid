import csv,json
from covering_census import verify_covering_classes
with open('data/lvalues/lcert_c18_batch2_m151_250.csv') as f:
 rows=[r for r in csv.DictReader(f) if r['certified']=='True' and r['curve'] in ('e_plus','e_minus')]
for r in rows:
 m,n=int(r['m']),int(r['n'])
 v=verify_covering_classes(m,n)
 print(json.dumps(dict(m=m,n=n,other_classes=v['other_classes'])),flush=True)
