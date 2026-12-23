from fiber_curves import new_pari
from covering_qc import CoveringQC
import covering_qc_series as cs
p=new_pari(10**9,38); cs.configure(p)
q=CoveringQC(p,101,4,'X_pm',11,prec=14,terms=18)
a,b,s,meta=q.run_qc(use_symmetry=False)
print('old no symmetry',a,b,len(s),meta)
try: cs.run_qc_proved(q,use_symmetry=False)
except Exception as e: print(type(e).__name__,str(e))
