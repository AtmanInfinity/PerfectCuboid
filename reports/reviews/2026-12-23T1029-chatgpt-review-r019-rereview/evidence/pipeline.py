"""Replay the requested (101,4) sieve after explicit configuration."""
import covering_qc_series as cs
from fiber_curves import new_pari
from covering_qc import CoveringQC,mw_sieve
p=new_pari(10**9,38);cs.configure(p)
q=CoveringQC(p,101,4,'X_pm',11,prec=14,terms=18)
m1,m2,old,_=q.run_qc(use_symmetry=True)
a,b,new,_=cs.run_qc_proved(q)
print('moduli',a,b,'match old',(a,b)==(m1,m2),'candidates',len(new),'equal old',new==old,flush=True)
M1,M2,surv,meta=mw_sieve(q,a,b,new)
print('sieve final moduli',M1,M2,'survivors',len(surv),'metadata',meta,flush=True)
