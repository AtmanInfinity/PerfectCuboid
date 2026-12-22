"""Independent polynomial check of the E2b torsion identities. Requires SymPy."""
import sympy as s
U,V,W=s.symbols('U V W')
a,b,c=V*W,U*W,U*V
p,q,r=a*a,b*b,c*c
x=a*b+a*c+b*c
y=(a+b)*(a+c)*(b+c)
# Reduce using W²=U²+V².
def zero(e):
    num=s.together(e).as_numer_denom()[0]
    return s.rem(s.expand(num),W**2-U**2-V**2,W).expand()==0
checks={
 'Q on E':zero(y*y-(x+p)*(x+q)*(x+r)),
 'slope Q is a+b+c':zero((3*x*x+2*(p+q+r)*x+p*q+p*r+q*r)-2*y*(a+b+c)),
 'x(2Q)=0':zero((a+b+c)**2-(p+q+r)-2*x),
 'y(2Q)=abc':zero(-y+(a+b+c)*x-a*b*c),
 'x(4Q)=-r':zero((p*q+p*r+q*r)**2-4*p*q*r*(p+q)),
 '4Q differs from T=(-p,0)':not zero(p-r),
}
for label,ok in checks.items(): print(label,ok)
assert all(checks.values())
