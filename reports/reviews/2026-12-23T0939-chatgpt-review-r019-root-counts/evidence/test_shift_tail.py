from cypari2 import Pari
from bseries import BSeries,shift

def test_shift_tail_bound():
    p=11
    P=Pari()
    # Exact polynomial f(T)=11^3 T^3, with only coefficients 0..2 stored.
    f=BSeries(P,p,[P(0)]*3,1,0)
    h=shift(f,1,1)
    true_constant=P(p)**3
    observed=int(P.valuation(true_constant-h.c[0],p))
    assert observed >= h.err[0], (observed,h.err[0])
