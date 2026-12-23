"""Independent scalar p-adic lifting of every changed target on fiber (121,42)."""
import json
from cypari2 import Pari
import covering_qc_series as cs
from covering_qc import CoveringQC,find_saturated_generator,curve_spec,build_quotients
from local_heights import lambda_p_point,log_p_point
P=Pari();P.allocatemem(1_000_000_000,3_000_000_000,silent=True)
m,n,fam,p,B,eff=121,42,'X_pm',19,500,1
c,rt,_,_=curve_spec(m,n,fam)
_,e1,ch1,_,e2,ch2=build_quotients(P,c,rt)
P.setrand(1)
g={i:find_saturated_generator(P,E,eff+2,B)[1] for i,E in enumerate((e1,e2),1)}
qc=CoveringQC(P,m,n,fam,p,prec=14,terms=18,sat_B=B,gens=g)
orig_t,orig_r=cs.target_series,cs.refine_for_k
orig_o,orig_w=cs.ordinary_disk,cs.weierstrass_disk
targets=[];refs=[];out=[]
def target(r,t):targets.append(t);return orig_t(r,t)
def refine(*a,**kw):
 result=orig_r(*a,**kw);refs.append((len(targets)-1,result));return result
cs.target_series=target;cs.refine_for_k=refine
def check(kind,fun,*args,**kw):
 targets.clear();refs.clear();res=fun(*args,**kw)
 x0=args[4];N=qc.terms;T=P("T")+P(f"O(T^{N})")
 if kind=='ordinary':
  X=P(x0)+P(p)*T+P(f'O({p}^{qc.prec+5})')
  Y=P.sqrt(P.subst(qc.f,'x',X));ys=kw.get('ys')
  if ys is not None and int(P.lift(Y.polcoef(0)+P(f'O({p})')))%p!=ys%p:Y=-Y
  k=qc.k_pair[0];y0=Y.polcoef(0)
 else:
  wa,wb=qc.w_xs
  k=next(k for xx,k in ((wa,qc.k_pair[1]),(-wa,qc.k_pair[1]),(wb,qc.k_pair[0]),(-wb,qc.k_pair[0])) if xx%p==x0)
  Y=(P(p)+P(f'O({p}^{qc.prec+5})'))*T;X=P(x0)+0*T
  fp=P.deriv(qc.f,'x')
  for _ in range(6):X=X-(P.subst(qc.f,'x',X)-Y*Y)/P.subst(fp,'x',X)
  X=P(x0)+(X-X.polcoef(0));y0=None
 rho,L1,L2=qc.eval_rho_and_logs(X,Y,k,is_weierstrass=kind=='weierstrass')
 for idx,(t,new) in enumerate(zip(targets,res['targets'])):
  try:
   _,roots,rprec=qc.roots_of_series(rho,t);old=[]
   for z in roots:
    if kind=='weierstrass' and (z==0 or int(P.valuation(z,p))>=rprec-1):continue
    pair=[]
    for i,L in enumerate((L1,L2),1):
     v=P.subst(P.truncate(L),'T',z)/qc.logG[i]
     pair.append(None if int(P.valuation(v,p))<0 else int(P.lift(v+P(f'O({p}^2)')))%p**2)
    old.append(str(tuple(pair)))
   if sorted(old)==new['k_proved']:continue
  except (ValueError,TypeError):continue
  for ii,(aa,j,ks) in enumerate(v for i,v in refs if i==idx):
   O=P(f'O({p}^35)')
   def evaluate(z):
    if kind=='ordinary':
     xx=P(x0)+p*z+O;yy=P.sqrt(P.subst(qc.f,'x',xx))
     if int(P.lift(yy+P(f'O({p})')))%p!=int(P.lift(y0+P(f'O({p})')))%p:yy=-yy
    else:
     yy=p*z+O;xx=P(x0)+O;fp=P.deriv(qc.f,'x')
     for _ in range(12):xx=xx-(P.subst(qc.f,'x',xx)-yy*yy)/P.subst(fp,'x',xx)
    pt1=P.ellchangepoint([c*xx*xx,c*yy],qc.ch1)
    pt2=P.ellchangepoint([-c*rt[0]*rt[1]*rt[2]/xx**2,c*rt[0]*rt[1]*rt[2]*yy/xx**3],qc.ch2)
    t1,t2=qc._T_pts(k);qs=[P.elladd(e1,pt1,t1),P.elladd(e2,pt2,t2)]
    ls=[lambda_p_point(P,E,p,25,Q) for E,Q in zip((e1,e2),qs)]
    logs=[log_p_point(P,E,p,25,Q) for E,Q in zip((e1,e2),qs)]
    return (ls[0]-qc.c_ht[1]*logs[0]**2)-(ls[1]-qc.c_ht[2]*logs[1]**2)-t,logs
   z=P(aa)+O;d,logs=evaluate(z)
   for _ in range(5):
    if d==0 or int(P.valuation(d,p))>=12:break
    step=P(p)**2;d2,_=evaluate(z+step);der=(d2-d)/step
    if der==0:raise RuntimeError(f'zero scalar derivative {kind=} {x0=} {idx=} {aa=} {j=} {ks=} {d=} {d2=}')
    z-=d/der;d,logs=evaluate(z)
   v=int(P.valuation(d,p)) if d!=0 else 35
   kd=[int(P.lift(vv/qc.logG[i]+P(f'O({p}^2)')))%p**2 if int(P.valuation(vv,p))>=int(P.valuation(qc.logG[i],p)) else None for i,vv in enumerate(logs,1)]
   out.append({'kind':kind,'x0':x0,'target':idx,'a':aa,'j':j,'proved':ks,'scalar':kd,'v':v,'match':ks==kd})
   assert ks==kd and v>=12,(kind,x0,idx,ks,kd,v)
 return res
cs.ordinary_disk=lambda *a,**kw:check('ordinary',orig_o,*a,**kw)
cs.weierstrass_disk=lambda *a,**kw:check('weierstrass',orig_w,*a,**kw)
cs.run_qc_proved(qc,compare=True)
print(json.dumps({'fiber':[m,n],'changed_target_roots_checked':len(out),'results':out}),flush=True)
assert out
