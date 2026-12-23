"""Independent rational breakpoint proof for the finite odd-prime tails.
Run from workspace root after sourcing env.sh. PARI supplies minimal models and Kodaira types.
"""
import csv,json,sys,itertools,math
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path('source/src').resolve()))
from fiber_curves import new_pari,sides
from covering_qc import curve_spec,build_quotients
from covering_qc_localsets import vq,is_sq,lam_formula
p=new_pari(10**9,38)
d=Path('source/data/census')
opened={(r['m'],r['n']) for r in csv.DictReader((d/'open_fibers_m101_150.csv').open())}
specs=[(int(r['m']),int(r['n']),r['family']) for f in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv'] for r in csv.DictReader((d/f).open()) if r['excluded']=='True' and (r['m'],r['n']) in opened]
out=open('out/evidence/breakpoint-audit.jsonl','w',buffering=1)
for m,n,fam in specs:
 c,rs,(ka,kb),_=curve_spec(m,n,fam); rs=tuple(map(F,rs)); c=F(c); R=math.prod(rs)
 _,E1,ch1,_,E2,ch2=build_quotients(p,int(c),tuple(map(int,rs)))
 u1,r1,u2,r2=map(lambda x:F(str(x)),(ch1[0],ch1[1],ch2[0],ch2[1]))
 es=[[(c*r-r1)/u1**2 for r in rs],[(-c*rs[(j+1)%3]*rs[(j+2)%3]-r2)/u2**2 for j in range(3)]]
 U,V,W=sides(m,n); qs=[int(q) for q in p.factor(abs(2*U*V*W*(U+V)*(U-V)))[0] if int(q)!=2]
 rows=0; maxH=0; max_t0_hi=None; min_t0_lo=None; nonconstant=[]; nonaffine=[]; max_nonres=0; max_m=0; missing=0; max_w0=0; over=[]; max_last_step=0
 for q in qs:
  kod=[int(p.elllocalred(E,q)[1]) for E in (E1,E2)]
  assert min(kod)>=1
  ms=[k-4 if k>=5 else 0 for k in kod]; max_m=max(max_m,*ms)
  pairs=[]
  for e in es:
   pair=next(((a,b) for a,b in itertools.combinations(range(3),2) if vq(e[a]-e[b],q)>0),(0,1))
   pairs.append(pair)
  pts=(F(0),)+rs
  vmax=max(vq(a-b,q) for a,b in itertools.combinations(pts,2))
  nr=next(u for u in range(2,q) if pow(u,(q-1)//2,q)!=1);max_nonres=max(max_nonres,nr)
  for k in (ka,kb):
   rk=rs[k]; ri,rj=[rs[j] for j in range(3) if j!=k]
   K=c**2*(rk-ri)*(rk-rj); K2=K*ri*rj; e=c*rk; ee=-c*ri*rj
   # Each Xi=(a*s+b)/(d*s+e), with integral/rational coefficients.
   maps=[(((e-r1)*c),(-(e-r1)*c*rk+K),u1**2*c,-u1**2*c*rk),
         (((-(ee-r2)*ee+K2)),(-(ee-r2)*c*R),-u2**2*ee,-u2**2*c*R)]
   for a,b,d0,e0 in maps:
    assert d0 and -e0/d0 in pts
   for i,(a,b,d0,e0) in enumerate(maps):
    for ej in es[i]:
     aa,bb=a-ej*d0,b-ej*e0
     assert (aa and -bb/aa in pts) or (not aa and bb), (m,n,q,k,i,aa,bb)
   def ws(s):
    return [[vq((a*s+b)/(d0*s+e0)-ej,q) for ej in es[i]] for i,(a,b,d0,e0) in enumerate(maps)]
   for zi,z in enumerate(pts):
    ends=[(2,vmax+1),(2,vmax+2)]+([(-2,-vmax-1),(-2,-vmax-2)] if zi==0 else [])
    for step,t in ends:
     units=[u for u in (1,nr) if all(is_sq(z+F(q)**tt*u,q) and is_sq(c*math.prod(z+F(q)**tt*u-r for r in rs),q) for tt in (t,t+step))]
     if not units:continue
     u=units[0]; w0=ws(z+F(q)**t*u); w1=ws(z+F(q)**(t+step)*u)
     max_w0=max(max_w0,*(abs(v) for row in w0 for v in row))
     beta=[[w1[i][j]-w0[i][j] for j in range(3)] for i in range(2)]
     assert all(abs(b)<=2 for bs in beta for b in bs)
     roots=[]
     def cut(a,b):
      if b and F(-a,b)>=0: roots.append(F(-a,b))
     for i in range(2):
      for j in range(3):cut(w0[i][j],beta[i][j])
      for a,b in itertools.combinations(range(3),2):cut(w0[i][a]-w0[i][b],beta[i][a]-beta[i][b])
      cut(sum(w0[i])-ms[i],sum(beta[i]))
     H=math.ceil(max(roots,default=0))+2;maxH=max(maxH,H)
     def delta(h):
      w=[[w0[i][j]+h*beta[i][j] for j in range(3)] for i in range(2)]
      return lam_formula(w[0],pairs[0],ms[0])-lam_formula(w[1],pairs[1],ms[1])
     vals=[delta(h) for h in range(H+3)]
     if vals[H]!=vals[H+1] or vals[H]!=vals[H+2]:nonconstant.append([q,k,zi,step,t,H,list(map(str,vals[H:]))])
     if any(vals[h+2]-2*vals[h+1]+vals[h] for h in range(H)):nonaffine.append([q,k,zi,step,t])
     h0=max((h for h,v in enumerate(vals) if v!=vals[-1]),default=-1)+1
     t0=t+step*h0; max_last_step=max(max_last_step,h0)
     thi=vmax+max(7,(max(ms)+1)//2+3)
     if (step>0 and t0>thi) or (step<0 and t0< -7) or h0>=200:over.append([q,k,zi,step,t0,thi])
     if step>0:max_t0_hi=max(t0,max_t0_hi if max_t0_hi is not None else t0)
     else:min_t0_lo=min(t0,min_t0_lo if min_t0_lo is not None else t0)
     rows+=1
 out.write(json.dumps(dict(m=m,n=n,family=fam,rows=rows,max_breakpoint_bound_steps=maxH,max_t0_hi=max_t0_hi,min_t0_lo=min_t0_lo,nonconstant=nonconstant,nonaffine_count=len(nonaffine),nonaffine_examples=nonaffine[:3],max_least_nonresidue=max_nonres,max_m=max_m,max_start_abs_w=max_w0,max_last_step=max_last_step,over=over))+'\n')
 print(m,n,rows,maxH,len(nonconstant),len(nonaffine),flush=True)
