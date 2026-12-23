"""Check each stored tail bound against the repository's exact rational bound."""
import csv,json
from fractions import Fraction
from cypari2 import Pari
from lcert import bounds
p=Pari()
for fn in ['data/lvalues/lcert_c18_e2b_m101_150.csv','data/lvalues/lcert_c18_batch2_m151_250.csv']:
 for r in csv.DictReader(open(fn)):
  N,B=int(r['conductor']),int(r['terms'])
  q,T=bounds(p,N,B)
  recorded=Fraction.from_float(float(r['tail_bound']))
  if recorded<T or r['certified']=='True':
   print(json.dumps(dict(file=fn,m=r['m'],n=r['n'],curve=r['curve'],tail_ok=recorded>=T,shortfall=str(T-recorded) if recorded<T else '0',certified=r['certified']=='True')))
