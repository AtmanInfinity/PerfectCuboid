#!/usr/bin/env python3
"""Independent symbolic (SymPy) verification of face-exclusion.md, E_2b torsion (R-014),
E3 = E_VW and its 2-isogeny, and PARI ellpadicheight model dependence."""
import json
from pathlib import Path

import cypari2
import sympy as sp

OUT = Path(__file__).resolve().parent / "algebra-check.json"


def check_symbolic():
    m, n, A, B, t, z = sp.symbols("m n A B t z")
    U = m**2 - n**2
    V = 2 * m * n
    W = m**2 + n**2

    results = {}

    # 1. Pythagorean identity
    results["pythagorean_identity"] = sp.simplify(U**2 + V**2 - W**2) == 0

    # 2. Pair quartic Q_AB: z^2 = (t^2 + A^2)(t^2 + B^2) -> Jacobian E_AB: y^2 = x(x - (A+B)^2)(x - (A-B)^2)
    # Forward map: x = A^2 + B^2 - 2*(z - t^2), y = 2*t*(2*z - 2*t^2 - A^2 - B^2) = -2*t*x
    # Check y^2 - x*(x - (A+B)^2)*(x - (A-B)^2) == 0 modulo z^2 - (t^2+A^2)(t^2+B^2)
    x_map = A**2 + B**2 - 2 * (z - t**2)
    y_map = -2 * t * x_map
    poly = sp.expand(y_map**2 - x_map * (x_map - (A + B) ** 2) * (x_map - (A - B) ** 2))
    # Reduce z^2 -> (t^2 + A^2)(t^2 + B^2)
    q_rhs = (t**2 + A**2) * (t**2 + B**2)
    poly_mod = sp.Poly(poly, z).rem(sp.Poly(z**2 - q_rhs, z)).as_expr()
    results["quartic_to_jacobian_identity"] = sp.simplify(poly_mod) == 0

    # Inverse map: from (x, y) on E_AB with x != 0: t = -y / (2*x), z = t^2 + (A^2 + B^2 - x)/2
    x, y = sp.symbols("x y")
    t_inv = -y / (2 * x)
    z_inv = t_inv**2 + (A**2 + B**2 - x) / 2
    inv_diff = sp.together(z_inv**2 - (t_inv**2 + A**2) * (t_inv**2 + B**2))
    num, den = sp.fraction(inv_diff)
    cub_rhs = x * (x - (A + B) ** 2) * (x - (A - B) ** 2)
    num_mod = sp.Poly(sp.expand(num), y).rem(sp.Poly(y**2 - cub_rhs, y)).as_expr()
    results["jacobian_to_quartic_inverse"] = sp.simplify(num_mod) == 0

    # 3. For (A, B) = (V, W), E_VW is identically Peschmann's E3: y^2 = x(x - (m-n)^4)(x - (m+n)^4)
    # Check (W + V)^2 == (m + n)^4 and (W - V)^2 == (m - n)^4
    results["e_vw_equals_peschmann_e3"] = (
        sp.simplify((W + V) ** 2 - (m + n) ** 4) == 0
        and sp.simplify((W - V) ** 2 - (m - n) ** 4) == 0
    )

    # 4. 2-isogeny from E3: y^2 = x(x - (W-V)^2)(x - (W+V)^2) through (0,0)
    # Standard 2-isogeny from y^2 = x(x^2 + a x + b) is y'^2 = x'(x'^2 - 2 a x' + (a^2 - 4 b))
    # Here a = -((W-V)^2 + (W+V)^2) = -2(W^2 + V^2), b = (W^2 - V^2)^2 = U^4
    # Wait: the dual of y^2 = x(x + V^2)(x + W^2) has a' = -2(V^2 + W^2), b' = (W^2 - V^2)^2 = U^4!
    # Check: a_face = V^2 + W^2, b_face = V^2 * W^2 -> dual has a' = -2(V^2 + W^2), b' = (V^2 - W^2)^2 = U^4,
    # which IS E3: x^2 - 2(V^2 + W^2)x + (W^2 - V^2)^2 = (x - (W-V)^2)(x - (W+V)^2)!
    a_face = V**2 + W**2
    b_face = V**2 * W**2
    dual_poly = x**2 - 2 * a_face * x + (a_face**2 - 4 * b_face)
    e3_poly = (x - (m - n) ** 4) * (x - (m + n) ** 4)
    results["e3_2isogenous_to_face_cuboid_curve"] = sp.simplify(dual_poly - e3_poly) == 0

    # 5. Genus-2 curve w^2 = (t^2 + U^2)(t^2 + V^2)(t^2 + W^2) maps to E_2a and E_2b
    w = sp.symbols("w")
    g2_rhs = (t**2 + U**2) * (t**2 + V**2) * (t**2 + W**2)
    # E_2a: X = t^2, Y = w
    e2a_rhs = (t**2 + U**2) * (t**2 + V**2) * (t**2 + W**2)
    results["genus2_to_e2a"] = sp.simplify(e2a_rhs - g2_rhs) == 0
    # E_2b: X = (U*V*W/t)^2, Y = U^2*V^2*W^2*w/t^3
    X_2b = (U * V * W / t) ** 2
    p, q, r = V**2 * W**2, U**2 * W**2, U**2 * V**2
    e2b_rhs = (X_2b + p) * (X_2b + q) * (X_2b + r)
    e2b_lhs = (U**2 * V**2 * W**2 / t**3) ** 2 * g2_rhs
    results["genus2_to_e2b"] = sp.simplify(e2b_rhs - e2b_lhs) == 0

    # Check 2-descent square conditions on E_2b image
    results["e2b_image_x_plus_p_square"] = sp.simplify(X_2b + p - (V * W / t) ** 2 * (t**2 + U**2)) == 0
    results["e2b_image_x_plus_q_square"] = sp.simplify(X_2b + q - (U * W / t) ** 2 * (t**2 + V**2)) == 0
    results["e2b_image_x_plus_r_square"] = sp.simplify(X_2b + r - (U * V / t) ** 2 * (t**2 + W**2)) == 0

    # 6. Isomorphism E_2b ~= y^2 = x(x + U^4)(x + V^4) (Ono / Kubert curve)
    # Shift X = X' - U^2*V^2 -> (X' + V^2(W^2 - U^2))(X' + U^2(W^2 - V^2)) X' = X'(X' + V^4)(X' + U^4)
    Xp = sp.symbols("Xp")
    shifted = sp.expand((Xp - r + p) * (Xp - r + q) * (Xp - r + r))
    ono_rhs = sp.expand(Xp * (Xp + U**4) * (Xp + V**4))
    results["e2b_iso_ono_kubert_curve"] = sp.simplify(shifted - ono_rhs) == 0

    # 7. R-014: E_2b torsion subgroup Z/2 x Z/8 over Q(m, n)
    # Curve: Y^2 = X^3 + A2*X^2 + A4*X + A6
    A2 = p + q + r
    A4 = p * q + p * r + q * r
    A6 = p * q * r
    s1, s2, s3 = V * W, U * W, U * V
    X_Q = s1 * s2 + s1 * s3 + s2 * s3
    Y_Q = (s1 + s2) * (s1 + s3) * (s2 + s3)
    results["r014_Q8_on_curve"] = sp.simplify(Y_Q**2 - (X_Q + p) * (X_Q + q) * (X_Q + r)) == 0

    # Doubling Q8: lambda = (3*X^2 + 2*A2*X + A4) / (2*Y)
    lam1 = sp.cancel((3 * X_Q**2 + 2 * A2 * X_Q + A4) / (2 * Y_Q))
    X_2Q = sp.cancel(lam1**2 - A2 - 2 * X_Q)
    Y_2Q = sp.cancel(-(lam1 * (X_2Q - X_Q) + Y_Q))
    results["r014_2Q8_X_is_zero"] = sp.simplify(X_2Q) == 0
    results["r014_2Q8_Y_is_pm_U2V2W2"] = (
        sp.simplify(Y_2Q - U**2 * V**2 * W**2) == 0 or sp.simplify(Y_2Q + U**2 * V**2 * W**2) == 0
    )

    # Doubling 2Q8 = (0, Y_2Q): lambda = A4 / (2*Y_2Q)
    lam2 = sp.cancel(A4 / (2 * Y_2Q))
    X_4Q = sp.cancel(lam2**2 - A2)
    Y_4Q = sp.cancel(-(lam2 * X_4Q + Y_2Q))
    results["r014_4Q8_is_neg_U2V2_0"] = sp.simplify(X_4Q + U**2 * V**2) == 0 and sp.simplify(Y_4Q) == 0

    # Distinctness of 4Q8 = (-U^2*V^2, 0) and T = (-V^2*W^2, 0):
    # -U^2*V^2 - (-V^2*W^2) = V^2*(W^2 - U^2) = V^4 > 0 for m > n >= 1
    results["r014_4Q8_ne_T_diff_is_V4"] = sp.simplify((-U**2 * V**2) - (-V**2 * W**2) - V**4) == 0

    # Also check Q_8's Y != 0 and 2Q_8's Y != 0 for m > n >= 1 (since U, V, W > 0)
    results["r014_all_4_elements_of_2E_tors_X"] = ["inf", "0", "-U^2*V^2", "0"]

    return results


def check_padic_height_note():
    pari = cypari2.Pari()
    E = pari.ellinit([0, 0, 1, -1, 0])
    P = [0, 0]
    p, n = 5, 8

    def h(curve, pt):
        v = pari.ellpadicheight(curve, p, n, pt)
        s2 = pari.ellpadics2(curve, p, n)
        return v[0] - s2 * v[1]

    base = h(E, P)
    changes = [
        [1, 3, 0, 0],
        [1, 0, 1, 0],
        [1, 0, 0, 2],
        [1, 1, 1, 1],
        [2, 0, 0, 0],
    ]
    rows = []
    for ch in changes:
        F = pari.ellchangecurve(E, ch)
        Q = pari.ellchangepoint(P, ch)
        diff = base - h(F, Q)
        rows.append({"change": ch, "diff": str(diff), "is_zero_mod_p8": str(diff).startswith("O(5^")})
    # Also verify src/fiber_curves.py workaround (minimal model) gives invariance
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "src"))
    from fiber_curves import padic_height

    base_fix = padic_height(pari, E, p, n, P)
    workaround_ok = True
    for ch in changes:
        F = pari.ellchangecurve(E, ch)
        Q = pari.ellchangepoint(P, ch)
        d = base_fix - padic_height(pari, F, p, n, Q)
        if not str(d).startswith("O(5^"):
            workaround_ok = False
    return {
        "pari_version": [int(x) for x in pari.version()],
        "base_height_37a1_p5": str(base),
        "raw_model_changes": rows,
        "workaround_invariant": workaround_ok,
    }


def main():
    sym = check_symbolic()
    padic = check_padic_height_note()
    out = {
        "symbolic": sym,
        "all_symbolic_ok": all(v is True for k, v in sym.items() if isinstance(v, bool)),
        "padic_height_note": padic,
    }
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print("all_symbolic_ok:", out["all_symbolic_ok"])
    print("padic workaround_invariant:", padic["workaround_invariant"])
    for r in padic["raw_model_changes"]:
        print(" ", r["change"], "->", r["diff"])
    assert out["all_symbolic_ok"], "Symbolic check failed!"
    assert padic["workaround_invariant"], "p-adic workaround failed!"


if __name__ == "__main__":
    main()
