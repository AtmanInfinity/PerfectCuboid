"""Recheck all recorded positive margins with an analytic absolute-sum bound."""
import csv,json,math,pathlib,os
from fractions import Fraction as F
from intervals import pi_bounds,sqrtlo,sqrthi,exp_bounds,up,down,powup
h=pathlib.Path(__file__).resolve().parent
r=pathlib.Path(os.environ.get('REPO',h.parent/'repo'))
pi=pi_bounds(); out=[]
for name in ('lcert_c18_batch2_m151_250.csv','lcert_c18_large_m101_150.csv'):
 for row in csv.DictReader((r/'data/lvalues'/name).open()):
  if row['certified']!='True':continue
  B=int(row['terms']);N=int(row['conductor']);S=F(row['S'])
  xl=2*pi[0]/sqrthi(F(N));xh=2*pi[1]/sqrtlo(F(N))
  qlo=exp_bounds(up(xh))[0];qhi=exp_bounds(down(xl))[1]
  qd=int(qlo*2**63);qh=F(qd+1,2**63);assert qhi<qh
  T=4*powup(qh,B+1)/(1-qh)
  # Sum_{n<=B}|2 a_n q^n/n| <= 2 sum d(n)/sqrt(n)
  # <= 4 sqrt(B) H_B <= 4 ceil(sqrt(B)) (1+ceil(log2 B)).
  A=4*(math.isqrt(B)+1)*(1+B.bit_length())
  R=64*(B+2)*F(1,2**64)*A*(1+F(1,10**18))+abs(S)*F(1,2**52)
  margin=abs(S)-T-R
  out.append(dict(file=name,m=int(row['m']),n=int(row['n']),curve=row['curve'],B=B,
                  conservative_margin=float(margin),positive=margin>0))
assert all(x['positive'] for x in out)
(h/'margin-audit.json').write_text(json.dumps(out,indent=2)+'\n')
print('PASS',len(out),'minimum conservative margin',min(x['conservative_margin'] for x in out))
