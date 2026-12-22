import csv,math,pathlib,json
from fractions import Fraction as F
from intervals import *
h=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader((h.parent/'repo/data/lvalues/lcert_c18_batch1_m151_250.csv').open()))
pi=pi_bounds();results=[]
for row in rows:
 N,B=int(row['conductor']),int(row['terms'])
 lo=exp_bounds(up(2*pi[1]/sqrtlo(F(N))))[0]
 hi=exp_bounds(down(2*pi[0]/sqrthi(F(N))))[1]
 qd=math.floor(lo*2**63);assert hi<F(qd+1,2**63)
 qh=F(qd+1,2**63);T=4*powup(qh,B+1)/(1-qh)
 binary=F(float(row['tail_bound']));decimal=F(row['tail_bound'])
 S=abs(F(row['S']));R=F(float(row['round_bound']))
 # Independently bound the absolute sum without trusting the stored round_bound.
 Amax=4*(math.isqrt(B)+1)*(1+(B-1).bit_length())
 Rmax=64*F(B+2,2**64)*Amax*(1+F(1,10**18))+S/10**20
 margin=S-F(math.ulp(float(S)))-T-Rmax
 results.append(dict(m=int(row['m']),n=int(row['n']),curve=row['curve'],
  binary_tail_upper=binary>=T,decimal_tail_upper=decimal>=T,
  equals_nearest=float(T)==float(binary),equals_up=(math.nextafter(float(T),math.inf) if F(float(T))<T else float(T))==float(binary),
  binary_deficit_ulps=float((T-binary)/F(math.ulp(float(binary)))),
  margin_certified=S-F(math.ulp(float(S)))>T+F(math.nextafter(float(R),math.inf)),
  independent_margin_positive=margin>0,stored_certified=row['certified']=='True'))
d=dict(rows=len(rows),binary_tail_failures=sum(not r['binary_tail_upper'] for r in results),
 decimal_tail_failures=sum(not r['decimal_tail_upper'] for r in results),
 nearest_matches=sum(r['equals_nearest'] for r in results),up_matches=sum(r['equals_up'] for r in results),
 max_deficit_ulps=max(r['binary_deficit_ulps'] for r in results),
 certified_binary_tail_failures=sum(r['stored_certified'] and not r['binary_tail_upper'] for r in results),
 independent_margin_failures=sum(r['stored_certified'] and not r['independent_margin_positive'] for r in results),
 certified_margin_failures=sum(r['stored_certified'] and not r['margin_certified'] for r in results),results=results)
(h/'bounds-audit.json').write_text(json.dumps(d,indent=2)+'\n')
print({k:v for k,v in d.items() if k!='results'})
