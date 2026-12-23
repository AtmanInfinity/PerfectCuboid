from fiber_curves import new_pari
from covering_qc import CoveringQC
import covering_qc_series as cs
P=new_pari(10**9,38); cs.configure(P)
base=CoveringQC(P,101,4,'X_pm',11,prec=14,terms=18)
T=next(t for t in base.tors[1] if list(t)!=[0])
G2=base.G[2]
G1=P.elladd(base.E1m,base.G[1],T)
q=CoveringQC(P,101,4,'X_pm',11,prec=14,terms=18,gens={1:G1,2:G2})
print('torsion sizes',*[len(q.tors[i]) for i in (1,2)],'T index',next(i for i,t in enumerate(q.tors[1]) if t==T),flush=True)
m1,m2,old,_=q.run_qc()
n1,n2,new,_=cs.run_qc_proved(q)
print('M',m1,m2,n1,n2,'old',len(old),'new',len(new),'old_only',len(old-new),'new_only',len(new-old),flush=True)
# New uses base generator; convert its indices to q.G1 = base.G1 + T.
tors=q.tors[1]
def tors_index(t,a):
    shift=P.ellmul(q.E1m,T,a)
    v=P.elladd(q.E1m,tors[t],P.ellneg(q.E1m,shift))
    return next(i for i,x in enumerate(tors) if x==v)
mapped={(a,tors_index(t,a),b,u) for a,t,b,u in new}
print('after change of basis old_only',len(old-mapped),'new_only',len(mapped-old),flush=True)
