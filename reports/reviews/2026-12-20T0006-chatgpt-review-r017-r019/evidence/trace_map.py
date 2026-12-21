"""Verify the trace cubic map by the invariant differential."""
import sympy as s
l,k,w=s.symbols('l k w'); I=s.I
h=k*(l**4-1)/2+2*I*l*l
def red(z):
 n,d=s.fraction(s.cancel(z))
 return s.factor(s.rem(n,w*w-h,w)/s.rem(d,w*w-h,w))
x=(16*(1-I)*w+8*(l+1)**2-8*I*k*(l*l-1))/(l-1)**2
dx=s.diff(x,l)+s.diff(x,w)*s.diff(h,l)/(2*w)
y=red(dx*w)
f=(x+8)*(x-(8-8*k))*(x-(8+8*k))
ratio=red(f/y**2)
print('f(x)/(w dx/dl)^2 =',ratio)
