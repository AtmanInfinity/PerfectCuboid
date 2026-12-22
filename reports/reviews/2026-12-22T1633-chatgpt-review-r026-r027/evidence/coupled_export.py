"""Independent coupled 2-Selmer sieve. PARI is used only for integer factorization.
Local images are spanned by independently searched Q_v points and the known
local image dimension. Good-prime images use Hensel lifts at T=p and 1/p.
"""
from functools import lru_cache
import itertools,random
from cypari2 import Pari
pari=Pari()
@lru_cache(maxsize=150000)
def factors(n):
 n=abs(n)
 if n==0:raise ValueError('zero')
 if n==1:return ()
 f=pari.factor(n)
 out=tuple(int(f[i,0]) for i in range(f.nrows()))
 assert all(pari.isprime(p) for p in out)
 return out
@lru_cache(maxsize=150000)
def sf(n):
 if not n:raise ValueError('zero')
 f=pari.factor(abs(n));v= -1 if n<0 else 1
 for i in range(f.nrows()):
  if int(f[i,1])&1:v*=int(f[i,0])
 return v
def dim(p):return 1 if p==0 else 3 if p==2 else 2
@lru_cache(maxsize=500000)
def cl(a,p):
 if not a:raise ValueError('zero class')
 if p==0:return int(a<0)
 v=0
 while a%p==0:a//=p;v^=1
 if p==2:
  z=a%8
  return v|((z in (3,7))<<1)|((z in (3,5))<<2)
 return v|((pow(a%p,(p-1)//2,p)==p-1)<<1)
def cfrac(a,b,p):return cl(a,p)^cl(b,p)
def reduce(x,base):
 for k in sorted(base,reverse=True):
  if (x>>k)&1:x^=base[k]
 return x
def add(x,base):
 x=reduce(x,base)
 if not x:return False
 base[x.bit_length()-1]=x;return True
def delta(a,b,roots,p):
 # x=a/b. At a torsion root use the derivative in its own coordinate.
 vals=[]
 for i,e in enumerate(roots[:2]):
  if a==e*b:
   others=[e-f for j,f in enumerate(roots) if j!=i]
   vals.append(cl(others[0]*others[1],p))
  else:vals.append(cfrac(a-e*b,b,p))
 return vals[0]|(vals[1]<<dim(p))
def local(roots,p):
 target=dim(p);base={}
 def consider(a,b):
  # A square RHS in Q_p is exactly the condition for a local point.
  d=delta(a,b,roots,p) if a in [e*b for e in roots] else None
  if d is None:
   f=1
   for e in roots:f*=a-e*b
   if not f or cfrac(f,b**3,p):return
   d=delta(a,b,roots,p)
  add(d,base)
 for e in roots:consider(e,1)
 if len(base)==target:return base
 if p==0:
  r=sorted(roots)
  for a,b in [(r[-1]+1,1),(r[0]+r[1],2),(r[1]+r[2],2)]:consider(a,b)
  if len(base)!=target:raise RuntimeError(('real',roots,base))
  return base
 v=max(0,*(valuation(roots[i]-roots[j],p) for i in range(3) for j in range(i)))
 # Scan points close to roots, integral points and points of negative valuation.
 for k in range(-3,v+6):
  pk=p**abs(k)
  for e in roots+(0,):
   for t in (1,-1,2,-2,3,-3,5,-5,7,-7,11,-11):
    a,b=(e+t*pk,1) if k>=0 else (e*pk+t,pk)
    consider(a,b)
    if len(base)==target:return base
 rng=random.Random((roots[0]^roots[1]^roots[2]^p)&((1<<64)-1))
 for _ in range(400):
  k=rng.randint(-4,v+5);pk=p**abs(k);e=rng.choice(roots+(0,))
  t=rng.randrange(1,max(4,p**2))
  a,b=(e+t*pk,1) if k>=0 else (e*pk+t,pk)
  consider(a,b)
  if len(base)==target:return base
 raise RuntimeError(('local witnesses incomplete',roots,p,len(base),target))
def valuation(n,p):
 n=abs(n);v=0
 while n and n%p==0:n//=p;v+=1
 return v
def affine(eqs,n):
 base={}
 for m,b in eqs:
  x=m;r=b
  while x:
   k=x.bit_length()-1
   if k in base:
    y,s=base[k];x^=y;r^=s
   else:base[k]=(x,r);break
  if not x and r:raise RuntimeError('inconsistent affine space')
 free=[i for i in range(n) if i not in base]
 def solve(mask):
  x=mask
  for k,(v,r) in sorted(base.items()):
   if ((v&x).bit_count()&1)^r:x|=1<<k
  return x
 return [solve(sum(((mask>>i)&1)<<k for i,k in enumerate(free))) for mask in range(1<<len(free))],len(free)
def bits(n,gens):
 s=sf(n);out=0
 for i,g in enumerate(gens):
  if g==-1:
   if s<0:out|=1;s=-s
  elif s%g==0:out|=1<<i;s//=g
 if s!=1:raise RuntimeError(('missing factor',n,s))
 return out
@lru_cache(maxsize=100)
def square_roots(p):
 d={}
 for i in range(p):d.setdefault(i*i%p,[]).append(i)
 return d
def forms(u,v,w,t,ys):
 a,b,c=(t+y for y in ys);yu,yv,yw=ys
 d,e,f=yu+yv,yu+yw,yv+yw
 g,h,i=u*yv+v*yu,u*yw+w*yu,v*yw+w*yv
 return (a*b,a*d,a*c,a*e,b*c,b*f,d*e,d*f,u*v*h*i,u*w*i*g)
def local_good(u,v,w,p):
 out=set();roots=square_roots(p)
 for t in range(1,p):
  opts=[roots.get((t*t+d*d)%p,[]) for d in (u,v,w)]
  for ys in itertools.product(*opts):
   vals=forms(u,v,w,t,ys)
   if any(x%p==0 for x in vals):raise RuntimeError(('nonunit',p,t,ys))
   out.add(tuple(cl(x,p)&2!=0 for x in vals))
 # For T=p and T=1/p the leading square classes are independent of
 # the particular nonzero uniformizer. All ten products have even degree.
 mod=p**10
 def sqrt_one(x):
  r=1
  for _ in range(5):r=(r+x*pow(r,-1,mod))*pow(2,-1,mod)%mod
  assert (r*r-x)%mod==0
  return r
 for t,ys in [(p,[d*sqrt_one((1+(p*pow(d,-1,mod))**2)%mod) for d in (u,v,w)]),
              (1,[sqrt_one((1+(p*d)**2)%mod) for d in (u,v,w)])]:
  for signs in itertools.product((1,-1),repeat=3):
   vls=forms(u,v,w,t,[a*b for a,b in zip(ys,signs)])
   out.add(tuple(cl(x,p)&2!=0 for x in vls))
 return out
def run(m,n, export=False):
 u=m*m-n*n;v=2*m*n;w=m*m+n*n
 specs=[(0,-u*u,-v*v),(0,-u*u,-w*w),(0,-v*v,-w*w),
        (-u*u,-v*v,-w*w),(0,-u**4,-v**4)]
 bads=[sorted(set(p for i in range(3) for j in range(i) for p in factors(roots[i]-roots[j]))-{2}) for roots in specs]
 gens=[-1,2]+sorted(set().union(*map(set,bads)));ng=len(gens);eq=[]
 for c,(roots,bad) in enumerate(zip(specs,bads)):
  allowed=set(bad)|{-1,2}
  for coord in range(2):
   off=(2*c+coord)*ng
   for j,g in enumerate(gens):
    if g not in allowed or g==-1:eq.append((1<<(off+j),0))
  for p in [0,2]+bad:
   d=dim(p);b=local(roots,p)
   # Reduce each global basis vector modulo the local image.
   columns=[]
   for coord in range(2):
    for j,g in enumerate(gens):
     if g in allowed:columns.append((1<<((2*c+coord)*ng+j),reduce(cl(g,p)<<(coord*d),b)))
   for bit in range(2*d):
    mask=0
    for var,col in columns:
     if (col>>bit)&1:mask^=var
    if mask:eq.append((mask,0))
 # Kummer coordinates (first, second, their product) for each quotient.
 rels=[([(0,0),(1,0),(2,0)],1), ([(0,1),(1,1),(3,0)],1),
       ([(0,2),(2,1),(3,1)],1), ([(4,0),(1,1),(2,1)],2*u*v),
       ([(4,1),(0,1),(2,2)],u*w*(u+v)*(v+w))]
 for terms,constant in rels:
  cb=bits(constant,gens)
  for j in range(ng):
   mask=0
   for c,k in terms:
    if k in (0,2):mask^=1<<((2*c)*ng+j)
    if k in (1,2):mask^=1<<((2*c+1)*ng+j)
   eq.append((mask,(cb>>j)&1))
 sols,dimension=affine(eq,10*ng)
 def value(x,slot):
  a=1
  for j,g in enumerate(gens):
   if (x>>(slot*ng+j))&1:a*=g
  return a
 surv=[tuple(value(x,j) for j in range(10)) for x in sols]
 bad=set().union(*map(set,bads))|{2};used=[];images=[]
 p=3
 while len(used)<30 and len(surv)>2:
  if p not in bad and len(factors(p))==1 and factors(p)[0]==p:
   image=local_good(u,v,w,p)
   images.append([p,sorted(sum(int(b)<<i for i,b in enumerate(t)) for t in image)])
   surv=[s for s in surv if tuple(cl(x,p)&2!=0 for x in s) in image]
   used.append(p)
  p+=2
 counts=[0,0,0]
 for s in surv:
  ident=sf(2*sf(s[6]*s[7]))==1 and s[8]==1
  inf=sf(2*u*v*s[8])==1
  counts[0 if ident else 1 if inf else 2]+=1
 if export:return [m,n,u,v,ng,gens,eq,images]
 return dict(selmer_dim=dimension,good_primes_used=' '.join(map(str,used)),survivors=len(surv),
             id_classes=counts[0],inf_classes=counts[1],other_classes=counts[2])
