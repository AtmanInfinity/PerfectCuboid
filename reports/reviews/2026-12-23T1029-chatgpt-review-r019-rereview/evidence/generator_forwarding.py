"""Inspect disk calls with a caller using negated generators."""
from fiber_curves import new_pari
from covering_qc import CoveringQC
import covering_qc_series as cs
p=new_pari(10**8,38)
for prime in (11,19,43,59,67,83, xx:=107):
 try:
  q=CoveringQC(p,101,4,'X_pm',prime,prec=14)
  alt={i:p.ellneg(q.Em[i],q.G[i]) for i in (1,2)}
  q=CoveringQC(p,101,4,'X_pm',prime,prec=14,gens=alt)
  cs.configure(p);seen=[]
  def intercept(kind):
   def call(*args,**kwargs):
    seen.append((kind,kwargs.get('gens') is q.G))
    return {'targets':[]}
   return call
  cs.ordinary_disk=intercept('ordinary')
  cs.weierstrass_disk=intercept('Weierstrass')
  cs.run_qc_proved(q)
  print(prime,'calls and caller-generator identity',seen,flush=True)
  if {k for k,v in seen}=={'ordinary','Weierstrass'}:break
 except (ValueError,RuntimeError) as e: print(prime,type(e).__name__,str(e),flush=True)
