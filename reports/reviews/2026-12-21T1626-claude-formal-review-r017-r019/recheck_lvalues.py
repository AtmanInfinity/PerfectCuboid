"""Formal review: recheck the three E_+/E_- certified L-values (R-018, R-019) on independently built curves."""
import sys, json
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[3] / "src"))  # repository src/
import cypari2
from lcert import certify
pari = cypari2.Pari(); pari.allocatemem(4 * 10**9)
def curve(r):
    e1, e2, e3 = r
    return pari.ellminimalmodel(pari.ellinit([0, -(e1+e2+e3), 0, e1*e2+e1*e3+e2*e3, -e1*e2*e3]))
for m, n, name in ((136, 135, "e_plus"), (101, 92, "e_minus"), (145, 48, "e_minus")):
    U, V, W = m*m-n*n, 2*m*n, m*m+n*n
    R = U + V if name == "e_plus" else U - V
    E = curve((2*W*R, -2*W*R, W*W + R*R))
    out = {"m": m, "n": n, "curve": name, "torsion": int(pari.elltors(E)[0]), "root_number": int(pari.ellrootno(E)),
           "conductor": str(pari.ellglobalred(E)[0])}
    out.update(certify(pari, E, tail=1e-3, first_tail=1.0))
    print(json.dumps(out), flush=True)
