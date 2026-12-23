"""Check odd-prime tails by factoring Möbius numerators and denominators over Q."""
import csv,itertools,math,sys
from fractions import Fraction as F
from pathlib import Path
from fiber_curves import new_pari,sides
from covering_qc import curve_spec,build_quotients
P=new_pari(10**8,38)
def v(x,q):
 x=F(x)
 if not x: raise ValueError("zero")
 n,d=x.numerator,x.denominator; out=0
 while n%q==0:n//=q;out+=1
 while d%q==0:d//=q;out-=1
 return out
def square(x,q):
 if not x:return False
 a=v(x,q);u=x/F(q)**a
 return a%2==0 and pow((u.numerator*pow(u.denominator%q,-1,q))%q,(q-1)//2,q)==1
def linval(a,b,z,t,positive,q):
 # v(a*s+b), s=z+q^t u or s=q^t u at infinity; root must be in {0,r_i}.
 if not a:return (v(b,q),0)
 root=-b/a
 if positive:
  return (v(a,q),1) if z==root else (v(a,q)+v(z-root,q),0)
 return (v(a,q),1)
def lam(w,pair,m):
 if min(w)<0:return -min(w)
 if not m or min(w[i] for i in pair)<=0:return F(0)
 M=min(sum(w,F(0))/2,F(m,2))
 return -M*(m-M)/m
d=Path(sys.argv[1]);opened={(r['m'],r['n']) for r in csv.DictReader((d/'open_fibers_m101_150.csv').open())}
specs=[(int(r['m']),int(r['n']),r['family']) for fn in ('covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv') for r in csv.DictReader((d/fn).open()) if r['excluded']=='True' and (r['m'],r['n']) in opened]
count=0;max_bp=0;max_nr=0; failures=[]; max_t0=0
for mm,nn,fam in specs:
 c,rs,(ka,kb),_=curve_spec(mm,nn,fam);c=F(c);rs=tuple(map(F,rs));R=math.prod(rs);zs=(F(0),)+rs
 _,E1,ch1,_,E2,ch2=build_quotients(P,int(c),tuple(map(int,rs)))
 u1,r1,u2,r2=map(lambda x:F(str(x)),(ch1[0],ch1[1],ch2[0],ch2[1]))
 es=[[(c*r-r1)/u1**2 for r in rs],[(-c*rs[(j+1)%3]*rs[(j+2)%3]-r2)/u2**2 for j in range(3)]]
 U,V,W=sides(mm,nn)
 for q in (int(x) for x in P.factor(abs(2*U*V*W*(U+V)*(U-V)))[0] if int(x)!=2):
  kod=[int(P.elllocalred(E,q)[1]) for E in (E1,E2)]; assert min(kod)>=1
  ms=[k-4 if k>=5 else 0 for k in kod]
  pairs=[next(((a,b) for a,b in itertools.combinations(range(3),2) if v(e[a]-e[b],q)>0),(0,1)) for e in es]
  vmax=max(v(a-b,q) for a,b in itertools.combinations(zs,2))
  nr=next(i for i in range(2,q) if pow(i,(q-1)//2,q)!=1);max_nr=max(max_nr,nr)
  for k in (ka,kb):
   ri,rj=[r for j,r in enumerate(rs) if j!=k];e=c*rs[k];f=-c*ri*rj
   K=(e-c*ri)*(e-c*rj);J=(f+c*rs[k]*ri)*(f+c*rs[k]*rj)
   # (numerator slope, intercept, denominator slope, intercept)
   maps=[((e-r1)*c, -(e-r1)*e+K, u1**2*c,-u1**2*e),
         (-(f-r2)*f+J, -(f-r2)*c*R,-u2**2*f,-u2**2*c*R)]
   polys=[]
   for i,(a,b,d0,e0) in enumerate(maps):
    pol=[(a-x*d0,b-x*e0) for x in es[i]]+[(d0,e0)]
    for aa,bb in pol: assert (aa and -bb/aa in zs) or (not aa and bb),(mm,nn,q,pol)
    polys.append(pol)
   for zi,z in enumerate(zs):
    ends=[(True,vmax+1),(True,vmax+2)]+([(False,-vmax-1),(False,-vmax-2)] if zi==0 else [])
    for positive,t in ends:
     step=2 if positive else -2
     units=[u for u in (1,nr) if all(square(s,q) and square(c*math.prod(s-r for r in rs),q)
             for s in [(z+F(q)**tt*u if positive else F(q)**tt*u) for tt in (t,t+step)])]
     if not units:continue
     count+=1
     ws=[]
     for pol in polys:
      coeff=[]
      for aa,bb in pol:
       alpha,beta=linval(aa,bb,z,t,positive,q)
       coeff.append((alpha+beta*t,beta*step))
      da,db=coeff[-1];ws.append([(a-da,b-db) for a,b in coeff[:-1]])
     cuts=[]
     def cut(a,b):
      if b and F(-a,b)>=0:cuts.append(F(-a,b))
     for i,ww in enumerate(ws):
      for a,b in ww:cut(a,b)
      for (a,b),(c1,d1) in itertools.combinations(ww,2):cut(a-c1,b-d1)
      cut(sum(a for a,b in ww)-ms[i],sum(b for a,b in ww))
     H=max(0,math.floor(max(cuts,default=F(-1)))+1);max_bp=max(max_bp,H)
     def delta(h):
      w=[[a+b*h for a,b in row] for row in ws]
      return lam(w[0],pairs[0],ms[0])-lam(w[1],pairs[1],ms[1])
     vals=[delta(h) for h in range(H+3)]
     if len(set(vals[H:]))!=1:failures.append((mm,nn,q,k,zi,t,'nonconstant'))
     t0=1+max((j for j,x in enumerate(vals) if x!=vals[H]),default=-1)
     end=t+step*t0;thi=vmax+max(7,(max(ms)+1)//2+3)
     if (positive and end>thi) or (not positive and end< -7):failures.append((mm,nn,q,k,zi,t,'outside'))
     max_t0=max(max_t0,t0)
print('fibers',len(specs),'tails',count,'max_first_final_piece_step',max_bp,'max_t0_step',max_t0,'max_least_nonresidue',max_nr,'failures',failures[:20], 'total_failures',len(failures))
