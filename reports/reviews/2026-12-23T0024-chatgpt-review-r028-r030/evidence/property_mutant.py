import sys
sys.path.insert(0,'tests')
import test_apgen_properties as t
from unittest.mock import patch
from cypari2 import Pari
p=Pari();p.allocatemem(200000000,1000000000)
real=t.apgen
counts=[0,0]
def mutant(pari,E,lo,hi):
    a=real(pari,E,lo,hi)
    q=int(pari.nextprime(lo)); out=[]
    for v in a:
        w=-v if q%8==7 else v
        counts[0]+=1; counts[1]+=w!=v
        out.append(w)
        q=int(pari.nextprime(q+1))
    return out
print('samples',t.SAMPLE,flush=True)
with patch.object(t,'apgen',mutant):
    for m,n,c in t.SAMPLE:
        for lo in (10**6,10**9):
            t.test_hasse_torsion_isogeny_twist(p,m,n,c,lo)
            print('pass',m,n,c,lo,flush=True)
print('outputs checked',counts[0],'wrong signs',counts[1])
