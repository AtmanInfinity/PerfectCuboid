"""Conservative replay for the counterexample fiber, replacing the q=17 target by a full local-height difference superset."""
import sys
from fractions import Fraction
sys.path.insert(0,'review20/src')
import t2_qc
from local_heights import w_table_minimal
from fiber_curves import new_pari
P=new_pari()
old=t2_qc.exact_t2_W_q
def corrected(pari,U,V,W,nameA,EAm,chA,nameB,EBm,chB,q,**kw):
 if q==17:
  return sorted({a-b for a in w_table_minimal(pari,EAm,q)|{Fraction(0)}
                         for b in w_table_minimal(pari,EBm,q)|{Fraction(0)}})
 return old(pari,U,V,W,nameA,EAm,chA,nameB,EBm,chB,q,**kw)
t2_qc.exact_t2_W_q=corrected
r=t2_qc.prove_fiber_t2(P,107,84,pairs=(('uv','vw'),),max_effort=0,sat_B=500,ell_max=4000)
print(r,flush=True)
