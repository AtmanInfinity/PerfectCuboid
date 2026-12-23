"""Exact rational intervals used by the independent L-value audit."""
import math
from fractions import Fraction as F
def atan_bounds(d,k=100):
    s=sum((F((-1)**j,(2*j+1)*d**(2*j+1)) for j in range(k)),F(0))
    t=F(1,(2*k+1)*d**(2*k+1))
    return (s,s+t) if k%2==0 else (s-t,s)
D=1<<256
def down(x):return F(x.numerator*D//x.denominator,D)
def up(x):return -down(-x)
def sqrtlo(x):return F(math.isqrt(x.numerator*D*D//x.denominator),D)
def sqrthi(x):return sqrtlo(x)+F(1,D)
def mulup(x,y):return up(x*y)
def powup(x,n):
    z=F(1)
    while n:
        if n&1:z=mulup(z,x)
        x=mulup(x,x);n//=2
    return z
def exp_bounds(x):
    assert 0<x<1
    # Alternating exponential series, odd and even partial sums.
    s=t=F(1)
    for j in range(1,82):
        t=-t*x/j;s+=t
        if j==80:hi=s
    return s,hi
def pi_bounds():
    a,b=atan_bounds(5);c,d=atan_bounds(239)
    return 16*a-4*d,16*b-4*c
def powdown(x,n):
    z=F(1)
    while n:
        if n&1:z=down(z*x)
        x=down(x*x);n//=2
    return z
