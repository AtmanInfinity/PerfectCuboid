"""Independent symbolic checks. Requires SymPy."""
import sympy as s
U,V,W,T,A,B,C=s.symbols('U V W T A B C', nonzero=True)
I=s.I
# Reduce by the defining quadrics, using monic polynomial division.
def red(expr):
    z=s.expand(expr)
    for var, rhs in [(A,T*T+U*U),(B,T*T+V*V),(C,T*T+W*W),(W,U*U+V*V)]:
        z=s.rem(z,var**2-rhs,var)
        z=s.expand(z)
    return s.expand(z)
def check(name,expr):
    r=red(expr)
    print(name, 'PASS' if r==0 else 'FAIL', '' if r==0 else str(r)[:250])
    return r==0
def halves(d,e,a,b):
    x=(T+a)*(T+b); y=x*(a+b)
    # Q lies on y²=x(x+d²)(x+e²)
    return x,y
for d,e,a,b,name in [(U,V,A,B,'UV'),(U,W,A,C,'UW'),(V,W,B,C,'VW')]:
    x,y=halves(d,e,a,b)
    check('half '+name, y*y-x*(x+d*d)*(x+e*e))
    # 2Q + (0,0) has X=T². X(2Q) = (x²-b)^2/(4 y²), X(P+(0,0))=b/X(P)
    # equivalently X(2Q)=d²e²/T²
    check('double '+name, (x*x-d*d*e*e)**2-4*y*y*T*T)
x=T*T+A*B+A*C+B*C
y=(A+B)*(A+C)*(B+C)
check('half A',y*y-(x+U*U)*(x+V*V)*(x+W*W))
# d_infty polynomial identity from note
S=(1-I)*(C+T)*(U+I*V)*(W*A+U*C-I*V*T)*(W*B+V*C+I*U*T)
check('infinity S^2',S*S-2*(W*A+U*C)*(W*B+V*C)*W**4*((C+T)**4-(U+I*V)**4))
R=(A+B)*(A*B-U*V)+C*(A*B+T*T-U*V)
check('cross-cover R^2',R*R-2*(A+C)*(B+C)*(A*B-U*V)*(T*T-U*V+A*B))
# s=(U B - V A)/(W T); quartic products using denominator W*T
num=U*B-V*A
for sign in [1]:
    # (s²-1)(s²-((U+/-V)/W)²) = square class dplus
    # clear denominators; target 4U²V²(AB-UV)(T²-UV+AB)/(T⁴W⁴)
    check('cross identity '+str(sign),(num**2-W**2*T**2)*(num**2-(U+sign*V)**2*T**2)-4*U**2*V**2*(A*B-U*V)*(T*T-U*V+A*B))

# On E_AB, 2Q has X=T² and Y=T*y_A*y_B.
d,e,a,b=s.symbols('d e a b', nonzero=True)
x=(T+a)*(T+b); y=x*(a+b)
def red2(z):
 for var,rhs in [(a,T*T+d*d),(b,T*T+e*e)]:
  z=s.rem(s.expand(z),var*var-rhs,var)
 return s.factor(z)
slope_num=3*x*x+2*(d*d+e*e)*x+d*d*e*e
assert red2(-2*y*y+slope_num*(x-T*T)-2*y*T*a*b)==0
print('double ordinate PASS')
# Genus-two maps of Proposition 1.1, identities in z=s².
z=s.symbols('z')
rp=U+V;rm=U-V
qp=(z-1)*(z-(rp/W)**2);qm=(z-1)*(z-(rm/W)**2);ww=(z-(rp/W)**2)*(z-(rm/W)**2)
def rf(z):
 a,b=s.fraction(s.factor(z))
 return s.factor(s.rem(a,W**2-U**2-V**2,W)/s.rem(b,W**2-U**2-V**2,W))
for name,x2,yy2,rhs in [
 ('X_pm',rp**2*qm/qp,(W**3*((rp**2*qm/qp)-rp**2)**2/(2*U*V*rp**2))**2*z*qp,lambda x2:2*(x2-rp**2)*(x2+rp**2)*(x2-rm**2)),
 ('X_puv',W**2*ww/qp,(W*((W**2*ww/qp)-W**2)**2/(2*U*V))**2*z*qp,lambda x2:-(x2-W**2)*(x2-rm**2)*(x2-2*W**2)),
 ('X_muv',W**2*ww/qm,(W*((W**2*ww/qm)-W**2)**2/(2*U*V))**2*z*qm,lambda x2:-(x2-W**2)*(x2-rp**2)*(x2-2*W**2))]:
 assert rf(yy2-rhs(x2))==0,name
 print(name,'PASS')
# 2-torsion translation identity used in Theorem 2.1.
c,r1,r2,r3,x=s.symbols('c r1 r2 r3 x',nonzero=True)
e1=c*r1;e2=c*r2;e3=c*r3
X1=c*x*x; X2=-c*r1*r2*r3/(x*x)
a1=(e1-e2)*(e1-e3)/(X1-e1)
a2=( (-c*r2*r3+c*r1*r3)*(-c*r2*r3+c*r1*r2) )/(X2+c*r2*r3)
assert s.factor(a2-x*x*a1)==0
print('2-torsion ratio PASS')
