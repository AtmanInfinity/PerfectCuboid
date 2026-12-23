"""Exhaust all finite odd-q valuation patterns by a root trie.
The Möbius formulas and multiplicative local heights are used directly.
PARI supplies minimal models, Kodaira symbols, and the project's comparison sets.
"""
import csv,json,sys,itertools,math
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path('source/src').resolve()))
from fiber_curves import new_pari,sides
from covering_qc import curve_spec,build_quotients,exact_local_W_q
from covering_qc_localsets import vq,is_sq
p=new_pari(10**9,38)
D=Path('source/data/census')
rd=lambda f:list(csv.DictReader((D/f).open()))
opened={(r['m'],r['n']) for r in rd('open_fibers_m101_150.csv')}
specs=[(int(r['m']),int(r['n']),r['family']) for f in ['covering_qc_m101_150.csv','covering_qc_r020_m101_150.csv'] for r in rd(f) if r['excluded']=='True' and (r['m'],r['n']) in opened]
def height(ws,pair,m):
 if min(ws)<0:return F(-min(ws))
 if m==0 or min(ws[j] for j in pair)<=0:return F(0)
 a=min(F(sum(ws),2),F(m,2))
 return -a*(m-a)/m
out=open('out/evidence/odd-classes-audit.jsonl','w',buffering=1)
for m,n,fam in specs:
 c,rs,(ka,kb),_=curve_spec(m,n,fam); rs=tuple(map(F,rs)); c=F(c); R=math.prod(rs)
 _,E1,ch1,_,E2,ch2=build_quotients(p,int(c),tuple(map(int,rs)))
 u1,r1,u2,r2=map(lambda a:F(str(a)),(ch1[0],ch1[1],ch2[0],ch2[1]))
 es=[[(c*r-r1)/u1**2 for r in rs],[(-c*rs[(j+1)%3]*rs[(j+2)%3]-r2)/u2**2 for j in range(3)]]
 U,V,W=sides(m,n)
 qs=[int(q) for q in p.factor(abs(2*U*V*W*(U+V)*(U-V)))[0] if int(q)!=2]
 for q in qs:
  kod=[int(p.elllocalred(E,q)[1]) for E in (E1,E2)];assert min(kod)>=1
  ms=[v-4 if v>=5 else 0 for v in kod]
  pairs=[next(((a,b) for a,b in itertools.combinations(range(3),2) if vq(e[a]-e[b],q)>0),(0,1)) for e in es]
  pts=(F(0),)+rs; vmax=max(vq(a-b,q) for a,b in itertools.combinations(pts,2))
  thi=vmax+max(7,(max(ms)+1)//2+3)
  reps={}
  def accept(s):
   if s==0 or s in rs:return
   if is_sq(s,q) and is_sq(c*math.prod(s-r for r in rs),q):
    V=tuple(vq(s-r,q) for r in pts);reps.setdefault(V,s)
  nr=next(u for u in range(2,q) if pow(u,(q-1)//2,q)!=1)
  for t in range(-7,0):
   for u in (1,nr):accept(F(q)**t*u)
  stack=[(0,0,tuple(int(r) for r in pts))]
  while stack:
   a,L,rr=stack.pop()
   if L>thi:continue
   mod=q**(L+1);old=q**L
   children={}
   for r in rr:children.setdefault(r%mod,[]).append(r)
   for b,sub in children.items():stack.append((b,L+1,tuple(sub)))
   # All other children have the same valuation vector. Find any soluble one.
   for u in range(q):
    b=a+old*u
    if b in children:continue
    if is_sq(F(b),q) and is_sq(c*math.prod(F(b)-r for r in rs),q):
     accept(F(b));break
  for k in (ka,kb):
   rk=rs[k];ri,rj=[rs[j] for j in range(3) if j!=k]
   K=c*(rk-ri)*(rk-rj); e=c*rk; ee=-c*ri*rj
   maps=[(c*(e-r1),-(e-r1)*c*rk+c*K,u1**2*c,-u1**2*c*rk),
         (-(ee-r2)*ee+c*K*ri*rj,-(ee-r2)*c*R,-u2**2*ee,-u2**2*c*R)]
   seen=set()
   for s in reps.values():
    ws=[ [vq((a*s+b)/(d*s+e0)-ej,q) for ej in es[i]] for i,(a,b,d,e0) in enumerate(maps)]
    seen.add(height(ws[0],pairs[0],ms[0])-height(ws[1],pairs[1],ms[1]))
   target=set(exact_local_W_q(p,E1,ch1,E2,ch2,int(c),tuple(map(int,rs)),k,q))
   out.write(json.dumps(dict(m=m,n=n,family=fam,q=q,k=k,patterns=len(reps),seen=sorted(map(str,seen)),claimed=sorted(map(str,target)),outside=sorted(map(str,seen-target))))+'\n')
 print(m,n,flush=True)
