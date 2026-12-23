"""Validate recomputed sums and exact rational error margins from the recorded output."""
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal,localcontext,ROUND_FLOOR
import json,math,csv
root=Path(__file__).parent
jobs={(j['m'],j['n'],j['curve']):j for j in json.loads((root/'jobs.json').read_text())}
rows={(int(r['m']),int(r['n']),r['curve']):r for r in csv.DictReader((root/'snapshot/data/lvalues/lcert_c18_batch3_m151_250.csv').open())}
with localcontext() as c:
 c.prec=90
 def atan(k,n):
  t=Decimal(1)/k; x=t; s=Decimal(0)
  for i in range(n): s+=t/(2*i+1);t*= -x*x
  return s
 pi=16*atan(5,80)-4*atan(239,30)
 for k,j in jobs.items():
  q=(-2*pi/Decimal(j['N']).sqrt()).exp()
  assert int((q*2**63).to_integral_value(rounding=ROUND_FLOOR))==j['Q'],k
print('all 81 dyadic floors agree with independent 90-digit calculation')
for name in ['independent-sums.jsonl','uncertified-sums.jsonl']:
 data=[json.loads(x) for x in (root/name).open()]
 maxdiff=F(0); minmargin=None
 for d in data:
  assert 'error' not in d,d
  k=d['m'],d['n'],d['curve'];j=jobs[k]; r=rows[k]
  S=F(d['S_ind']); A=F(d['absum']); T=F(j['tail_exact'])
  R=64*(j['B']+1)*F(1,2**64)*A+abs(S)/10**20
  diff=abs(S-F(r['S']))
  # Stored decimal is the round trip representation of a binary64 value.
  stored_R=F(r['round_bound'])+F(math.ulp(float(r['round_bound'])))
  s_allow=F(math.ulp(float(r['S'])))
  assert diff <= R+stored_R+s_allow,(k,float(diff),float(R+stored_R+s_allow))
  if j['certified']:
   margin=abs(S)-T-R
   assert margin>0,(k,float(margin))
   minmargin=margin if minmargin is None else min(minmargin,margin)
  maxdiff=max(maxdiff,diff)
 print(name,'rows',len(data),'max |S_ind-S_stored|',float(maxdiff),'minimum certified margin',None if minmargin is None else float(minmargin))
