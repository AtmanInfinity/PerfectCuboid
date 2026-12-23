"""Independent local-height sets via division polynomials and certified p-adic balls.
Only PARI minimal models are shared. No project height or enumeration code is used
until the optional comparison at the end.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json, sys
import sympy as S
from cypari2 import Pari
p=Pari(); p.allocatemem(200_000_000, 1_000_000_000)
x=S.Symbol('x'); t=S.Symbol('t')
def poly(e, var=x): return S.Poly(e,var,domain=S.QQ)
def frac(a): return F(str(a))
def val(a,q):
    a=F(a)
    if not a:return 10**9
    n,d=a.numerator,a.denominator; v=0
    while n%q==0:n//=q;v+=1
    while d%q==0:d//=q;v-=1
    return v
def unit(a,q):
    a=F(a); v=val(a,q); b=a/F(q)**v; mod=8 if q==2 else q
    return (b.numerator*pow(b.denominator,-1,mod))%mod
def square(a,q):
    if not a:return True
    v=val(a,q); u=unit(a,q)
    return v%2==0 and (u==1 if q==2 else pow(u,(q-1)//2,q)==1)
def divpol(ainvs,n):
    a1,a2,a3,a4,a6=map(S.Rational,ainvs)
    b2=a1*a1+4*a2;b4=2*a4+a1*a3;b6=a3*a3+4*a6
    b8=a1*a1*a6+4*a2*a6-a1*a3*a4+a2*a3*a3-a4*a4
    f=poly(4*x**3+b2*x**2+2*b4*x+b6)
    base={0:poly(0),1:poly(1),2:poly(1),
      3:poly(3*x**4+b2*x**3+3*b4*x**2+3*b6*x+b8),
      4:poly(2*x**6+b2*x**5+5*b4*x**4+10*b6*x**3+10*b8*x**2+(b2*b8-b4*b6)*x+b4*b8-b6*b6)}
    @lru_cache(None)
    def g(k):
        if k in base:return base[k]
        if k%2:
            m=(k-1)//2
            return (f**2 if m%2==0 else poly(1))*g(m+2)*g(m)**3-(f**2 if m%2 else poly(1))*g(m-1)*g(m+1)**3
        m=k//2
        return g(m)*(g(m+2)*g(m-1)**2-g(m-2)*g(m+1)**2)
    B=(f if n%2==0 else poly(1))*g(n)**2
    A=poly(x)*B-(f if n%2 else poly(1))*g(n+1)*g(n-1)
    assert A.degree()==n*n and B.degree()==n*n-1
    assert S.gcd(A,B).degree()==0
    return A,B
def homogeneous(P,a,b,d):
    # t^d P(a+b/t)
    T=poly(t,t); N=poly(a*t+b,t)
    return sum((S.Rational(c)*N**(P.degree()-j)*T**(d-(P.degree()-j))
                for j,c in enumerate(P.all_coeffs())),poly(0,t))
def affine(P,a,b):
    return P.compose(poly(a+b*t,t)).replace(x,t) if False else poly(P.as_expr().subs(x,a+b*t),t)
def bounds(P,z,L,q):
    # exact coefficients in P(z+q^L h); v(h)>=0
    h=S.Symbol('h')
    H=S.Poly(P.as_expr().subs(t,S.Rational(z.numerator,z.denominator)+S.Rational(q)**L*h),h,domain=S.QQ)
    cs=[val(F(str(H.nth(j))),q) for j in range(max(0,H.degree())+1)]
    return cs[0],min(cs), min(cs[1:],default=10**9)
def evaluate(P,z): return F(str(P.eval(S.Rational(z.numerator,z.denominator))))
def vmin(FP,JP,z,L,q):
    f,fl,ft=bounds(FP,z,L,q); j,jl,jt=bounds(JP,z,L,q)
    if f<ft and j<jt:return min(f,j)
    if f<ft and jl>=f:return f
    if j<jt and fl>=j:return j
    return None
def get_min(FP,JP,z,q):
    return min(val(evaluate(FP,z),q),val(evaluate(JP,z),q))
def fixed_square(P,z,L,q):
    v,lo,tail=bounds(P,z,L,q); h=3 if q==2 else 1
    if v>=10**9 or tail<v+h:return None
    return square(evaluate(P,z),q)
def make(m,n,fam,k,q):
    U=m*m-n*n; V=2*m*n; W=m*m+n*n
    if fam=='X_pm': c=2; roots=((U+V)**2,-(U+V)**2,(U-V)**2)
    elif fam=='X_puv':c=-1;roots=(W*W,(U-V)**2,2*W*W)
    elif fam=='X_muv':c=-1;roots=(W*W,(U+V)**2,2*W*W)
    rk=roots[k]; ri,rj=[r for j,r in enumerate(roots) if j!=k]; R=roots[0]*roots[1]*roots[2]
    E1=p.ellinit([0,-c*sum(roots),0,c*c*sum(roots[i]*roots[j] for i in range(3) for j in range(i+1,3)),-c**3*R])
    E2=p.ellinit([0,c*sum(roots[i]*roots[j] for i in range(3) for j in range(i+1,3)),0,c*c*R*sum(roots),c**3*R*R])
    minimal=[]
    for E in (E1,E2):
        M=p.ellminimalmodel(E); ch=p("(e)->my(v);ellminimalmodel(e,&v);v")(E)
        ns=int(p.elllocalred(M,q)[3])
        minimal.append((M,frac(ch[0]),frac(ch[1]),ns))
    K=F(c*(rk-ri)*(rk-rj))
    a1=(F(c*rk)-minimal[0][2])/minimal[0][1]**2
    b1=K/minimal[0][1]**2
    a2=(F(-c*ri*rj)+K-minimal[1][2])/minimal[1][1]**2
    b2=K*rk/minimal[1][1]**2
    ds=[v[3]**2 for v in minimal]
    AB=[divpol([frac(v[0][j]) for j in range(5)],v[3]) for v in minimal]
    return c,roots,rk,ri,rj,[(a1,b1),(a2,b2)],ds,AB,[v[3] for v in minimal]
def solve(m,n,fam,k,q):
    c,roots,rk,ri,rj,ab,ds,AB,ns=make(m,n,fam,k,q)
    # t=s-rk, X_i=a_i+b_i/t. The v(t) terms cancel in the height difference.
    pairs=[]
    for (a,b),d,(A,B) in zip(ab,ds,AB):
        aa=homogeneous(A,S.Rational(a),S.Rational(b),d)
        bb=homogeneous(B,S.Rational(a),S.Rational(b),d-1)*poly(t,t)
        pairs.append((aa,bb))
    H1=poly(t+rk,t); H2=poly(c*(t+rk)*t*(t+rk-ri)*(t+rk-rj),t)
    roots1=set(map(F,(-rk,0,ri-rk,rj-rk)))
    def delta(z,pairs):
        return -F(get_min(*pairs[0],z,q),ds[0])+F(get_min(*pairs[1],z,q),ds[1])
    result=set(); nodes=0; deep=0; roots_seen=0
    def process(pairs, H1,H2, roots1, startL, chart):
        nonlocal nodes,deep,roots_seen
        stack=[(F(0),startL)]
        while stack:
            z,L=stack.pop();nodes+=1;deep=max(deep,L)
            if L>80:raise RuntimeError(('depth',z,L))
            ms=[vmin(*a,z,L,q) for a in pairs]
            fixed=[fixed_square(H,z,L,q) for H in (H1,H2)]
            if all(v is not None for v in ms):
                d=-F(ms[0],ds[0])+F(ms[1],ds[1])
                if all(v is not None for v in fixed):
                    if all(fixed):result.add(d)
                    continue
                # A ball around one root. Outside factors have constant square
                # classes, so only valuation parity and unit class of t-root matter.
                inside=[r for r in roots1 if val(z-r,q)>=L]
                h=3 if q==2 else 1
                if len(inside)==1 and all(val(inside[0]-r,q)+h<=L for r in roots1 if r!=inside[0]):
                    r=inside[0]; roots_seen+=1
                    units=(1,3,5,7) if q==2 else range(1,q)
                    for d0 in (L,L+1):
                        for u in units:
                            w=r+F(q)**d0*u
                            if evaluate(H1,w) and evaluate(H2,w) and square(evaluate(H1,w),q) and square(evaluate(H2,w),q):
                                result.add(d);break
                        else:continue
                        break
                    # Include the center if it is an actual point with Q_i != O.
                    # At t=0 the first chart has Q_i=O. In the inverse chart z=0
                    # represents infinity, which is excluded from this computation.
                    if r and square(evaluate(H1,r),q) and square(evaluate(H2,r),q):
                        result.add(d)
                    elif chart=='t' and r!=-0 and evaluate(H1,r)==0 and square(evaluate(H2,r),q):
                        result.add(d)
                    elif chart=='t' and r!=0 and evaluate(H2,r)==0 and square(evaluate(H1,r),q):
                        result.add(d)
                    continue
            for u in range(q):stack.append((z+F(q)**L*u,L+1))
    process(pairs,H1,H2,roots1,0,'t')
    # z=1/t in q Z_q, X_i=a_i+b_i*z.
    pairs2=[(affine(A,S.Rational(a),S.Rational(b)),affine(B,S.Rational(a),S.Rational(b))) for (a,b),(A,B) in zip(ab,AB)]
    h1=poly(t*(1+rk*t),t)
    h2=poly(c*t*(1+rk*t)*(1+(rk-ri)*t)*(1+(rk-rj)*t),t)
    rr={F(0)}|{F(1,r) for r in roots1 if r}
    process(pairs2,h1,h2,rr,1,'z')
    return sorted(map(str,result)),dict(nodes=nodes,max_depth=deep,root_discs=roots_seen,ns=ns)
if __name__=='__main__':
    for m,n,fam,q in [(101,4,'X_pm',17),(106,39,'X_puv',29),(101,4,'X_pm',2),(106,39,'X_puv',2)]:
        c,rs,rk,*_=make(m,n,fam,0,q)
        ks=(0,2) if fam=='X_pm' else (0,1)
        for k in ks:
            vals,meta=solve(m,n,fam,k,q)
            print(json.dumps(dict(m=m,n=n,family=fam,q=q,k=k,values=vals,**meta)),flush=True)
