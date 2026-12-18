"""Verify the torsion of E_2b over the field Q(a, b) of rational functions.

E_2b: Y^2 = (X + V^2 W^2)(X + U^2 W^2)(X + U^2 V^2), with U = a^2 - b^2, V = 2ab, W = a^2 + b^2
(see docs/math/face-exclusion.md). The script checks, as identities of rational functions:

1. Q = (VW*UW + VW*UV + UW*UV, (VW + UW)(VW + UV)(UW + UV)) lies on E_2b;
2. 2Q = (0, +-U^2 V^2 W^2) and 8Q = O, 4Q != O, so Q has order 8;
3. with the 2-torsion point T = (-V^2 W^2, 0), the 16 points iQ + jT are distinct;
4. X(4Q) = -U^2 V^2 (so 4Q is the 2-torsion point (-U^2 V^2, 0)).

Prints one line per check and exits with an error if any check fails.

    python3 src/e2b_torsion.py
"""
import cypari2

pari = cypari2.Pari()
pari("""
U=a^2-b^2; V=2*a*b; W=a^2+b^2; p=V^2*W^2; q=U^2*W^2; r=U^2*V^2;
E=ellinit([0,p+q+r,0,p*q+p*r+q*r,p*q*r]);
s=[V*W,U*W,U*V]; X0=s[1]*s[2]+s[1]*s[3]+s[2]*s[3]; Y0=(s[1]+s[2])*(s[1]+s[3])*(s[2]+s[3]);
Q=[X0,Y0]; if(!ellisoncurve(E,Q), Q=[X0,-Y0]); T=[-p,0];
""")
checks = {
    "Q on E_2b": "ellisoncurve(E,Q)",
    "2Q = (0, +-U^2V^2W^2)": "my(R=ellmul(E,Q,2)); R[1]==0 && (R[2]==U^2*V^2*W^2 || R[2]==-U^2*V^2*W^2)",
    "4Q != O": "ellmul(E,Q,4)!=[0]",
    "8Q = O": "ellmul(E,Q,8)==[0]",
    "16 distinct points": "#Set(concat(vector(8,i,vector(2,j,elladd(E,ellmul(E,Q,i-1),ellmul(E,T,j-1))))))==16",
    "X(4Q) = -U^2 V^2": "ellmul(E,Q,4)[1]==-U^2*V^2",
}
ok = True
for name, expr in checks.items():
    res = bool(pari(expr))
    ok &= res
    print(f"{'ok  ' if res else 'FAIL'} {name}")
if not ok:
    raise SystemExit(1)
