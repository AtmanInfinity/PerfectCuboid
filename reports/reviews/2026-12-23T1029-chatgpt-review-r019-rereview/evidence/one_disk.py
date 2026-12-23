"""Replay the four examples in docs/math/covering-qc-root-counts.md."""
import json,time,sys
import covering_qc_series as cs
from covering_qc import CoveringQC
from fiber_curves import new_pari
p=new_pari(10**9,38)
for m,n,f in [dict([(4,(101,4,'X_pm')),(56,(101,56,'X_puv')),(84,(101,84,'X_pm')),(53,(104,53,'X_pm'))])[int(sys.argv[1])]]:
 qc=CoveringQC(p,m,n,f,11,prec=14)
 # One branch of Y per x residue, as in the reported comparisons.
 for x in range(1,11):
  if x != int(sys.argv[2]): continue
  fx=int(p.subst(qc.f,'x',x))%11
  if fx and int(p.kronecker(fx,11))!=1:continue
  kind='W' if not fx else 'ordinary'
  cs.configure(p,40,40) if kind=='W' else cs.configure(p,18,30)
  t=time.monotonic()
  try:
   r=cs.weierstrass_disk(m,n,f,11,x,gens=qc.G) if kind=='W' else cs.ordinary_disk(m,n,f,11,x,gens=qc.G)
   ts=r['targets']
   print(json.dumps(dict(m=m,n=n,x=x,kind=kind,targets=len(ts),
      unproved=sum(a['classes'] is None or a['bound'] is None for a in ts),
      different=sum(not a['same'] for a in ts),seconds=round(time.monotonic()-t,1))),flush=True)
  except Exception as e: print(json.dumps(dict(m=m,n=n,x=x,error=repr(e))),flush=True)
