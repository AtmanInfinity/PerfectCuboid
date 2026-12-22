"""Check the rational constants in the normal-range rounding bound."""
from fractions import Fraction as F
import json,sys
t=F(10**9+2,2**64)
D=t/(1-t)
# Ratio of the derived bound to t, increasing for 0 <= t <= tmax.
ratio=((16/(1-16*t)+1/(1-t))/(1-D)+1/(1-t))/(1-D)
assert ratio<19<32
out=dict(t_max=str(t),ratio_upper=str(ratio),less_than_19=ratio<19,
         condition='normal arithmetic, nearest rounding, 64-bit significand; qd >= 1/8, B <= 10^9')
json.dump(out,open(sys.argv[1],'w'),indent=2);print(out)
