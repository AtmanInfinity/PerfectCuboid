"""Bound the observed effect of short sigma inputs on the four stated examples."""
from fiber_curves import new_pari
from covering_qc import curve_spec,build_quotients
from local_heights import sigma_series
import covering_qc_series as cs
p=new_pari(10**9,38);cs.configure(p)
fn=p("(L,G,N)->my(z=truncate(L)+O('t^N)); z/'t*exp(-subst(truncate(G),'z,z))")
for m,n,f in [(101,4,'X_pm'),(101,56,'X_puv'),(101,84,'X_pm'),(104,53,'X_pm')]:
 c,rs,_,_=curve_spec(m,n,f)
 _,E1,_,_,E2,_=build_quotients(p,c,rs)
 for i,E in enumerate((E1,E2),1):
  S,_=cs.short_model(E)
  a,b=[fn(*sigma_series(p,S,11,24,k),120) for k in (92,180)]
  vals=[]
  for k in range(92,119):
   d=a.polcoef(k)-b.polcoef(k)
   if d==0:
    pr=p.padicprec(d,11)
    v=1000000 if str(pr)=="+oo" else int(pr)
   else: v=int(p.valuation(d,11))
   vals.append((k+v,k,v))
  print(m,n,i,'min n+v(error_n):',min(vals),'first differing',next((k for k in range(119) if a.polcoef(k)!=b.polcoef(k)),None),flush=True)
