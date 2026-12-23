from fiber_curves import new_pari
from covering_qc import CoveringQC,mw_sieve
import covering_qc_series as cs
p=new_pari(10**9,38)
cs.configure(p)
q=CoveringQC(p,101,4,'X_pm',11,prec=14,terms=18)
print('E1m',q.E1m[0:5],'E2m',q.E2m[0:5], 'roots',q.roots,'k_pair',q.k_pair,flush=True)
print('G',q.G,'logG',q.logG,'c_ht',q.c_ht,flush=True)
a,b,old,meta=q.run_qc()
print('old',a,b,len(old),meta,flush=True)
c,d,new,meta=cs.run_qc_proved(q)
print('new',c,d,len(new),meta,'old_only',len(old-new),'new_only',len(new-old),flush=True)
_,_,surv,used=mw_sieve(q,c,d,new)
print('sieve survivors',len(surv),'steps',used,flush=True)
