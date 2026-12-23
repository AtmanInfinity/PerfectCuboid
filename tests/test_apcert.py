"""src/lcert/apcert.c: every certificate it writes is checked with PARI (docs/math/ap-certificates.md)."""
import subprocess

from fiber_curves import new_pari
from lcert import build_apcert, build_apgen, short_model_roots
from open_invariants import curve


def test_certificates_check_with_pari():
    pari = new_pari(10**9, 38)
    E = pari.ellminimalmodel(curve(pari, 109, 84, "e_minus"))
    special = sorted({2, 3} | {int(q) for q in pari.factor(abs(int(E[11])))[0]})
    lo, hi = 5, 30000
    args = [build_apgen(), *short_model_roots(pari, E), str(E[9]), str(E[10]), str(int(pari.elltors(E)[0])), str(lo), str(hi)]
    for p in special:
        args += [str(p), str(int(pari.ellap(E, p)))]
    aps = subprocess.run(args, capture_output=True, text=True, check=True).stdout
    out = subprocess.run([build_apcert(), *(str(E[i]) for i in range(5)), str(lo), str(hi)],
                         input=aps, capture_output=True, text=True, check=True).stdout.split()
    rows = [out[i:i + 4] for i in range(0, len(out), 4)]
    assert len(rows) == int(pari.primepi(hi)) - int(pari.primepi(lo - 1))
    certified = 0
    for p, x, y, a in rows:
        p, a = int(p), int(a)
        assert a == int(pari.ellap(E, p))
        if x == "-":
            continue
        Ep = pari.ellinit(E, p)
        P = [int(x), int(y)]
        assert int(pari.ellisoncurve(Ep, P))
        o, N = int(pari.ellorder(Ep, P)), p + 1 - a
        assert N % o == 0 and 4 * p < (N - o - p - 1) ** 2 and 4 * p < (N + o - p - 1) ** 2
        certified += 1
    assert certified > 0.99 * len(rows)


def test_refuses_missing_or_wrong_a_p():
    """y^2 = x^3 - x: no a_p at all is refused (2); a false a_5 is caught by N P != O (3)."""
    cmd = [build_apcert(), "0", "0", "0", "-1", "0", "5", "100"]
    assert subprocess.run(cmd, input="", capture_output=True, text=True, check=False).returncode == 2
    assert subprocess.run(cmd, input="3", capture_output=True, text=True, check=False).returncode == 3
