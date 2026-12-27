"""PARI-free 2-isogeny and positive-witness full 2-Selmer certifier and verifier over Q.

Mathematics (Silverman [silverman2009, X.4.9, VII.6.3]; see docs/math/isogeny-descent-certificates.md):

1. Exact 2-isogeny descent (`certify_rank_zero`, `verify_certificate`):
   For E: y^2 = x^3 + a x^2 + b x and dual E': Y^2 = X^3 - 2a X^2 + (a^2 - 4b) X, certifies
   2^rank(E(Q)) <= |S| * |S'| / 4 by attaching an explicit local obstruction witness (real sign,
   O(log p) odd-prime valuation/quadratic-residue proof, or finite mod-p^k exhaustion) to every
   excluded squarefree divisor.

2. Positive-witness F2-matrix full 2-Selmer descent (`certify_full_2selmer`,
   `verify_full_2selmer_certificate`, `certify_isogeny_graph_2selmer`):
   For any split cubic E: y^2 = (x - e1)(x - e2)(x - e3) with distinct integers e1, e2, e3:
   - By Tate's local order formula (Mattuck's theorem), the local image L_v = delta_v(E(Q_v)) in
     (Q_v^*/Q_v^{*2})^2 has exact F2-dimension d_v = 1 (v = R), 3 (v = 2), or 2 (odd prime p).
   - Exhibiting d_v explicit local points in E(Q_v) (either 2-torsion points or rational x with
     (x - e1)(x - e2)(x - e3) a verified Q_v-square by Hensel's lemma) whose delta_v images are
     F2-linearly independent proves that those vectors span L_v completely.
   - Intersecting all local constraints over F2 yields the exact 2-Selmer dimension; dim = 2 proves
     rank(E(Q)) = 0. Walking the pure-algebraic full-2-torsion 2-isogeny graph certifies rank 0 on
     isogenous split cubics with zero PARI dependency.

Dependency: Python 3 standard library only.

    PYTHONPATH=src python3 src/descent_cert.py --test-fibers 2 25
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from math import gcd, isqrt


def _is_probable_prime(n: int) -> bool:
    """Deterministic Miller-Rabin primality test (exact for all n < 3.3e24)."""
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n == p:
            return True
        if n % p == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:
        if a >= n:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_rho(n: int) -> int:
    if n % 2 == 0:
        return 2
    for c in range(1, 100):
        x, y, d = 2, 2, 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
        if d != n:
            return d
    raise RuntimeError(f"Pollard rho failed for {n}")


def prime_factors(n: int) -> list[int]:
    """Sorted distinct prime factors of |n| > 0."""
    n = abs(n)
    if n == 0:
        raise ValueError("cannot factor 0")
    out: set[int] = set()
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31):
        if n % p == 0:
            out.add(p)
            while n % p == 0:
                n //= p

    def _rec(m: int) -> None:
        if m == 1:
            return
        if _is_probable_prime(m):
            out.add(m)
            return
        d = _pollard_rho(m)
        _rec(d)
        _rec(m // d)

    _rec(n)
    return sorted(out)


def vp(n: int, p: int) -> int:
    """p-adic valuation of nonzero integer n."""
    if n == 0:
        return 10**9
    n = abs(n)
    if p == 2:
        return (n & -n).bit_length() - 1
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def legendre(x: int, p: int) -> int:
    """Legendre symbol (x/p) for odd prime p, returning -1, 0, or 1."""
    x %= p
    if x == 0:
        return 0
    r = pow(x, (p - 1) // 2, p)
    return -1 if r == p - 1 else r


def tonelli_shanks(n: int, p: int) -> int:
    """Return r in [0, p-1] with r^2 == n (mod p) for odd prime p and legendre(n, p) == 1."""
    n %= p
    if n == 0:
        return 0
    if p % 4 == 3:
        return pow(n, (p + 1) // 4, p)
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while legendre(z, p) != -1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(n, q, p), pow(n, (q + 1) // 2, p)
    while t != 1:
        i, tt = 1, (t * t) % p
        while tt != 1:
            tt = (tt * tt) % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, (b * b) % p, (t * b * b) % p, (r * b) % p
    return r


# ---------------------------------------------------------------------------
# Part 1: Elementary 2-isogeny descent certifier and verifier
# ---------------------------------------------------------------------------


def verify_real_obstruction(a: int, b: int, d: int) -> bool:
    """Verify d u^4 + a u^2 v^2 + (b/d) v^4 < 0 for all (u, v) in R^2 \\ {(0, 0)}."""
    if d == 0 or b % d != 0:
        return False
    c = b // d
    return d < 0 and c < 0 and (a <= 0 or a * a - 4 * b < 0)


def verify_odd_prime_obstruction(a: int, b: int, d: int, p: int, sqrt_disc: int | None = None) -> bool:
    """Verify O(log p) valuation/quadratic obstruction proving C_d(Q_p) = empty for odd prime p."""
    if p <= 2 or not _is_probable_prime(p) or d == 0 or b % d != 0:
        return False
    c = b // d
    vd, va, vc = vp(d, p), vp(a, p), vp(c, p)

    if not (vd < min(va + 2, vc + 4) and (vd % 2 == 1 or legendre(d // (p**vd), p) == -1)):
        return False
    if not (vc < min(va + 2, vd + 4) and (vc % 2 == 1 or legendre(c // (p**vc), p) == -1)):
        return False

    m = min(vd, va, vc)
    pm = p**m
    d0, a0, c0 = (d // pm) % p, (a // pm) % p, (c // pm) % p

    if m % 2 == 1:
        if d0 == 0 and a0 == 0:
            return c0 != 0
        if d0 == 0:
            return c0 == 0 or legendre((-c0 * pow(a0, p - 2, p)) % p, p) == -1
        disc = (a0 * a0 - 4 * d0 * c0) % p
        leg_disc = legendre(disc, p)
        if leg_disc == -1:
            return True
        inv2d = pow((2 * d0) % p, p - 2, p)
        if disc == 0:
            t0 = (-a0 * inv2d) % p
            return t0 == 0 or legendre(t0, p) == -1
        if sqrt_disc is None or (sqrt_disc * sqrt_disc) % p != disc:
            return False
        t1 = ((-a0 + sqrt_disc) * inv2d) % p
        t2 = ((-a0 - sqrt_disc) * inv2d) % p
        return (t1 == 0 or legendre(t1, p) == -1) and (t2 == 0 or legendre(t2, p) == -1)

    if d0 == 0 and a0 == 0:
        return legendre(c0, p) == -1
    if c0 == 0 and a0 == 0:
        return legendre(d0, p) == -1
    if d0 == 0 and c0 == 0:
        return legendre(a0, p) == -1
    if d0 != 0:
        disc = (a0 * a0 - 4 * d0 * c0) % p
        if disc == 0 and legendre(d0, p) == -1:
            t0 = (-a0 * pow((2 * d0) % p, p - 2, p)) % p
            return t0 == 0 or legendre(t0, p) == -1
    return False


def verify_mod_obstruction(a: int, b: int, d: int, p: int, k: int) -> bool:
    """Verify C_d(Z/p^k Z) has no primitive solution (min(v_p(u), v_p(v)) == 0) by exhaustion."""
    if p < 2 or k < 1 or not _is_probable_prime(p) or d == 0 or b % d != 0:
        return False
    mod = p**k
    if mod > 512:
        raise ValueError(f"mod exhaustion limit exceeded: {p}^{k} = {mod}")
    c = b // d
    dm, am, cm = d % mod, a % mod, c % mod
    squares = {(w * w) % mod for w in range(mod)}
    u2_vals = [(u * u) % mod for u in range(mod)]
    for u in range(mod):
        u2 = u2_vals[u]
        u4 = (u2 * u2) % mod
        u_div = u % p == 0
        for v in range(mod):
            if u_div and v % p == 0:
                continue
            v2 = u2_vals[v]
            v4 = (v2 * v2) % mod
            if (dm * u4 + am * u2 * v2 + cm * v4) % mod in squares:
                return False
    return True


def find_obstruction(a: int, b: int, d: int, primes: list[int]) -> dict | None:
    """Search for an elementary local obstruction proving C_d(Q_v) = empty."""
    if verify_real_obstruction(a, b, d):
        return {"kind": "real"}
    for p in primes:
        if p == 2:
            for k in (1, 2, 3, 4, 5, 6):
                if verify_mod_obstruction(a, b, d, 2, k):
                    return {"kind": "mod", "p": 2, "k": k}
        else:
            c = b // d
            m = min(vp(d, p), vp(a, p), vp(c, p))
            pm = p**m
            d0, a0, c0 = (d // pm) % p, (a // pm) % p, (c // pm) % p
            sqrt_disc = None
            if m % 2 == 1 and d0 != 0:
                disc = (a0 * a0 - 4 * d0 * c0) % p
                if legendre(disc, p) == 1:
                    sqrt_disc = tonelli_shanks(disc, p)
            if verify_odd_prime_obstruction(a, b, d, p, sqrt_disc):
                w: dict = {"kind": "odd_prime_quad", "p": p}
                if sqrt_disc is not None:
                    w["sqrt_disc"] = sqrt_disc
                return w
            if p <= 23:
                for k in (1, 2, 3):
                    if p**k <= 512 and verify_mod_obstruction(a, b, d, p, k):
                        return {"kind": "mod", "p": p, "k": k}
    return None


def _squarefree_divisors(primes: list[int]) -> list[int]:
    divs = [1]
    for p in primes:
        divs += [x * p for x in divs]
    return sorted([-x for x in divs] + divs)


def _squarefree_part(n: int) -> int:
    sign = -1 if n < 0 else 1
    n = abs(n)
    out = 1
    for p in prime_factors(n):
        if vp(n, p) % 2 == 1:
            out *= p
    return sign * out


def certify_isogeny_side(a: int, b: int, max_primes: int = 12) -> dict:
    """Compute locally soluble divisors and obstruction witnesses for y^2 = x^3 + a x^2 + b x."""
    if b == 0 or a * a - 4 * b == 0:
        raise ValueError(f"singular curve: a={a}, b={b}")
    bp = prime_factors(b)
    if len(bp) > max_primes:
        raise ValueError(f"too many prime factors in b ({len(bp)} > {max_primes})")
    check_primes = sorted(set([2] + bp + prime_factors(a * a - 4 * b)))
    trivial = {1, _squarefree_part(b)}
    disc = a * a - 4 * b
    if disc > 0:
        r = isqrt(disc)
        if r * r == disc and (-a + r) % 2 == 0:
            for root in ((-a + r) // 2, (-a - r) // 2):
                if root != 0:
                    trivial.add(_squarefree_part(root))

    survivors, witnesses = [], {}
    for d in _squarefree_divisors(bp):
        if d in trivial:
            survivors.append(d)
            continue
        obs = find_obstruction(a, b, d, check_primes)
        if obs is None:
            survivors.append(d)
        else:
            witnesses[str(d)] = obs
    return {"a": a, "b": b, "b_primes": bp, "survivors": sorted(survivors), "witnesses": witnesses}


def certify_rank_zero(a: int, b: int, max_primes: int = 12) -> dict:
    """Run exact 2-isogeny descent on E: y^2 = x^3 + a x^2 + b x and its dual E'."""
    side_e = certify_isogeny_side(a, b, max_primes=max_primes)
    side_ep = certify_isogeny_side(-2 * a, a * a - 4 * b, max_primes=max_primes)
    prod = len(side_e["survivors"]) * len(side_ep["survivors"])
    rank_upper = max(0, (prod // 4).bit_length() - 1) if prod >= 4 else 0
    return {
        "a": a,
        "b": b,
        "E": side_e,
        "E_dual": side_ep,
        "selmer_product": prod,
        "rank_upper": rank_upper,
        "proved_rank0": prod == 4,
    }


def verify_witness(a: int, b: int, d: int, w: dict) -> bool:
    """Independently verify a single local obstruction witness."""
    kind = w.get("kind")
    if kind == "real":
        return verify_real_obstruction(a, b, d)
    if kind == "odd_prime_quad":
        return verify_odd_prime_obstruction(a, b, d, w["p"], w.get("sqrt_disc"))
    if kind == "mod":
        return verify_mod_obstruction(a, b, d, w["p"], w["k"])
    return False


def verify_certificate(cert: dict) -> bool:
    """Independently verify an entire 2-isogeny descent certificate."""
    a, b = cert["a"], cert["b"]
    if b == 0 or a * a - 4 * b == 0:
        return False
    prod = 1
    for key, sa, sb in (("E", a, b), ("E_dual", -2 * a, a * a - 4 * b)):
        side = cert[key]
        if side["a"] != sa or side["b"] != sb:
            return False
        rem = abs(sb)
        for p in side["b_primes"]:
            if not _is_probable_prime(p) or rem % p != 0:
                return False
            while rem % p == 0:
                rem //= p
        if rem != 1:
            return False
        all_divs = set(_squarefree_divisors(side["b_primes"]))
        surv = set(side["survivors"])
        wit = side["witnesses"]
        if not surv.issubset(all_divs):
            return False
        for d in all_divs - surv:
            if str(d) not in wit or not verify_witness(sa, sb, d, wit[str(d)]):
                return False
        prod *= len(surv)
    return prod == cert["selmer_product"] and (not cert["proved_rank0"] or prod == 4)


def certify_split_cubic(e1: int, e2: int, e3: int, max_primes: int = 12) -> dict:
    """Try all three 2-isogenies of y^2 = (x - e1)(x - e2)(x - e3); return best certificate."""
    best = None
    for shift, others in ((e1, (e2, e3)), (e2, (e1, e3)), (e3, (e1, e2))):
        r1, r2 = others[0] - shift, others[1] - shift
        a, b = -(r1 + r2), r1 * r2
        try:
            cert = certify_rank_zero(a, b, max_primes=max_primes)
        except ValueError:
            continue
        cert["shift"] = shift
        if best is None or cert["selmer_product"] < best["selmer_product"]:
            best = cert
        if cert["proved_rank0"]:
            return cert
    if best is None:
        raise ValueError("all three 2-isogenies exceeded max_primes")
    return best


# ---------------------------------------------------------------------------
# Part 2: Positive-witness F2-matrix full 2-Selmer certifier and verifier
# ---------------------------------------------------------------------------


def _is_qv_square_int(num: int, den: int, p: int) -> bool:
    """Exact check whether nonzero num/den is a square in Q_v (p == 0 means R)."""
    if num == 0:
        return False
    if p == 0:
        return (num > 0) == (den > 0)
    vn, vd = vp(num, p), vp(den, p)
    if (vn - vd) & 1:
        return False
    un = num // (p**vn) if vn else num
    ud = den // (p**vd) if vd else den
    if p == 2:
        return (un * ud) & 7 == 1
    return legendre(un * ud, p) == 1


def _qv_class_int(num: int, den: int, p: int) -> tuple[int, ...]:
    """Map nonzero num/den to F2^{d_v} representing Q_v*/Q_v^{*2} (d=1 for R, 3 for 2, 2 for odd p)."""
    if p == 0:
        return (1 if (num < 0) != (den < 0) else 0,)
    vn, vd = vp(num, p), vp(den, p)
    un = num // (p**vn) if vn else num
    ud = den // (p**vd) if vd else den
    if p == 2:
        m = (un * ud) & 7
        return ((vn - vd) & 1, 1 if m in (3, 7) else 0, 1 if m in (3, 5) else 0)
    return ((vn - vd) & 1, 1 if legendre(un * ud, p) == -1 else 0)


def is_qv_square(q: Fraction, p: int) -> bool:
    """Exact check whether nonzero Fraction q is a square in Q_v (p == 0 means R)."""
    return _is_qv_square_int(q.numerator, q.denominator, p)


def qv_class(q: Fraction, p: int) -> tuple[int, ...]:
    """Map nonzero Fraction q to F2^{d_v} representing Q_v*/Q_v^{*2} (d=1 for R, 3 for 2, 2 for odd p)."""
    return _qv_class_int(q.numerator, q.denominator, p)


def _parse_local_point(token: str) -> str | Fraction:
    if token in ("e1", "e2", "e3"):
        return token
    return Fraction(token)


def _format_local_point(pt: str | Fraction) -> str:
    if isinstance(pt, str):
        return pt
    return f"{pt.numerator}/{pt.denominator}" if pt.denominator != 1 else str(pt.numerator)


def delta_v(pt: str | Fraction, e1: int, e2: int, e3: int, p: int) -> tuple[int, ...]:
    """2-descent map delta_v(P) in (Q_v*/Q_v^{*2})^2 = F2^{2 d_v} for P on y^2 = (x-e1)(x-e2)(x-e3)."""
    if pt == "e1":
        a, b = Fraction((e1 - e2) * (e1 - e3)), Fraction(e1 - e2)
    elif pt == "e2":
        a, b = Fraction(e2 - e1), Fraction((e2 - e1) * (e2 - e3))
    elif pt == "e3":
        a, b = Fraction(e3 - e1), Fraction(e3 - e2)
    else:
        a, b = pt - e1, pt - e2
    return qv_class(a, p) + qv_class(b, p)


def f2_rank(vecs: list[list[int] | tuple[int, ...]]) -> int:
    """Rank over F2 of a list of 0/1 vectors of equal length."""
    basis: list[tuple[int, list[int]]] = []
    for v in vecs:
        cur = list(v)
        for piv, b in basis:
            if cur[piv]:
                cur = [c ^ x for c, x in zip(cur, b)]
        if any(cur):
            basis.append((cur.index(1), cur))
    return len(basis)


def _f2_nullspace_equations(vecs: list[tuple[int, ...]], dim: int) -> list[list[int]]:
    """Return rows of a matrix M over F2 with ker(M) = span(vecs)."""
    mat = [list(v) for v in vecs]
    pivs: list[int] = []
    r = 0
    for c in range(dim):
        found = next((i for i in range(r, len(mat)) if mat[i][c]), None)
        if found is None:
            continue
        mat[r], mat[found] = mat[found], mat[r]
        for i in range(len(mat)):
            if i != r and mat[i][c]:
                mat[i] = [a ^ b for a, b in zip(mat[i], mat[r])]
        pivs.append(c)
        r += 1
    free = [c for c in range(dim) if c not in pivs]
    eqs = []
    for f in free:
        row = [0] * dim
        row[f] = 1
        for i, pc in enumerate(pivs):
            row[pc] = mat[i][f]
        eqs.append(row)
    return eqs


def _hensel_sqrt_odd(n: int, p: int, prec: int) -> int:
    v = vp(n, p)
    u = n // (p**v)
    r = tonelli_shanks(u, p)
    mod = p**prec
    inv2 = pow(2, -1, mod)
    for _ in range(4):
        r = ((r + u * pow(r, -1, mod)) * inv2) % mod
    return r * (p ** (v // 2))


def find_local_image_witnesses(e1: int, e2: int, e3: int, p: int) -> tuple[list[str | Fraction], list[tuple[int, ...]]]:
    """Find d_v explicit points in E(Q_v) whose delta_v images span E(Q_v)/2E(Q_v)."""
    target_dim = 1 if p == 0 else (3 if p == 2 else 2)
    chosen: list[str | Fraction] = []
    vecs: list[tuple[int, ...]] = []

    def try_add(pt: str | Fraction) -> bool:
        if not isinstance(pt, str):
            fx = (pt - e1) * (pt - e2) * (pt - e3)
            if not is_qv_square(fx, p):
                return False
        v = delta_v(pt, e1, e2, e3, p)
        if f2_rank(vecs + [v]) > len(vecs):
            chosen.append(pt)
            vecs.append(v)
            return True
        return False

    def try_add_int(num: int, den: int) -> bool:
        d1 = num - den * e1
        d2 = num - den * e2
        d3 = num - den * e3
        if not _is_qv_square_int(d1 * d2 * d3 * den, 1, p):
            return False
        v = _qv_class_int(d1, den, p) + _qv_class_int(d2, den, p)
        if f2_rank(vecs + [v]) > len(vecs):
            chosen.append(Fraction(num, den))
            vecs.append(v)
            return True
        return False

    for tok in ("e1", "e2", "e3"):
        try_add(tok)
        if len(vecs) == target_dim:
            return chosen, vecs

    roots = sorted((e1, e2, e3))
    if p == 0:
        for num, den in ((roots[2] + 1, 1), (roots[0] + roots[1], 2)):
            if try_add_int(num, den) and len(vecs) == target_dim:
                return chosen, vecs

    if p > 2:
        for ei, ej, ek in ((e1, e2, e3), (e2, e1, e3), (e3, e1, e2)):
            dj, dk = ei - ej, ei - ek
            if _is_qv_square_int(dj, 1, p) and _is_qv_square_int(dk, 1, p):
                prec = max(4, (vp(dj, p) + vp(dk, p)) // 2 + 4)
                rj = _hensel_sqrt_odd(dj, p, prec)
                rk = _hensel_sqrt_odd(dk, p, prec)
                for sgn in (1, -1):
                    if try_add_int(ei + sgn * rj * rk, 1) and len(vecs) == target_dim:
                        return chosen, vecs

    v_scale = max(vp(e2 - e1, p), vp(e3 - e1, p), vp(e3 - e2, p)) if p > 0 else 0
    ts_small = (1, -1, 2, -2, 3, -3, 5, -5, 7, -7, 11, -11, 13, 17, 19, 23)
    for k in range(-2, v_scale + 6):
        if k >= 0:
            pk = p**k
            for base in (e1, e2, e3, 0):
                for t in ts_small:
                    if try_add_int(base + t * pk, 1) and len(vecs) == target_dim:
                        return chosen, vecs
        else:
            den = p ** (-k)
            for base in (e1, e2, e3, 0):
                bden = base * den
                for t in ts_small:
                    if try_add_int(bden + t, den) and len(vecs) == target_dim:
                        return chosen, vecs
    for k in range(-1, v_scale + 8):
        if k >= 0:
            pk = p**k
            for base in (e1, e2, e3):
                for t in range(1, 80):
                    dt = t * pk
                    if try_add_int(base + dt, 1) and len(vecs) == target_dim:
                        return chosen, vecs
                    if try_add_int(base - dt, 1) and len(vecs) == target_dim:
                        return chosen, vecs
        else:
            den = p ** (-k)
            for base in (e1, e2, e3):
                bden = base * den
                for t in range(1, 80):
                    if try_add_int(bden + t, den) and len(vecs) == target_dim:
                        return chosen, vecs
                    if try_add_int(bden - t, den) and len(vecs) == target_dim:
                        return chosen, vecs
    raise RuntimeError(f"could not span local image L_{p} for {(e1, e2, e3)}")


def _build_selmer_matrix(
    e1: int, e2: int, e3: int, odd_primes: list[int], local_vecs: dict[int, list[tuple[int, ...]]]
) -> tuple[int, list[list[int]]]:
    d12, d13, d23 = e2 - e1, e3 - e1, e3 - e2
    gens = [-1, 2] + odd_primes
    ng = len(gens)
    p1_set = {-1} | {p for p in [2] + odd_primes if d12 % p == 0 or d13 % p == 0}
    p2_set = {-1} | {p for p in [2] + odd_primes if d12 % p == 0 or d23 % p == 0}
    p3_set = {-1} | {p for p in [2] + odd_primes if d13 % p == 0 or d23 % p == 0}
    rows: list[list[int]] = []
    for idx, g in enumerate(gens):
        if g not in p1_set:
            r = [0] * (2 * ng)
            r[idx] = 1
            rows.append(r)
        if g not in p2_set:
            r = [0] * (2 * ng)
            r[ng + idx] = 1
            rows.append(r)
        if g not in p3_set:
            r = [0] * (2 * ng)
            r[idx] = 1
            r[ng + idx] = 1
            rows.append(r)
    for p in [0, 2] + odd_primes:
        dv = 1 if p == 0 else (3 if p == 2 else 2)
        eqs = _f2_nullspace_equations(local_vecs[p], 2 * dv)
        g_loc = [qv_class(Fraction(g), p) for g in gens]
        for eq in eqs:
            row = [0] * (2 * ng)
            for idx in range(ng):
                s1 = s2 = 0
                for j in range(dv):
                    s1 ^= eq[j] & g_loc[idx][j]
                    s2 ^= eq[dv + j] & g_loc[idx][j]
                row[idx] = s1
                row[ng + idx] = s2
            rows.append(row)
    return 2 * ng, rows


def certify_full_2selmer(e1: int, e2: int, e3: int) -> dict:
    """Compute a compact positive-witness full 2-Selmer certificate for y^2=(x-e1)(x-e2)(x-e3)."""
    if len({e1, e2, e3}) != 3:
        raise ValueError(f"roots must be distinct: {(e1, e2, e3)}")
    d12, d13, d23 = e2 - e1, e3 - e1, e3 - e2
    odd_primes = sorted(set(prime_factors(d12) + prime_factors(d13) + prime_factors(d23)) - {2})
    witnesses: dict[str, list[str]] = {}
    local_vecs: dict[int, list[tuple[int, ...]]] = {}
    for p in [0, 2] + odd_primes:
        pts, vecs = find_local_image_witnesses(e1, e2, e3, p)
        witnesses[str(p)] = [_format_local_point(pt) for pt in pts]
        local_vecs[p] = vecs
    ncols, rows = _build_selmer_matrix(e1, e2, e3, odd_primes, local_vecs)
    selmer_dim = ncols - f2_rank(rows)
    rank_upper = selmer_dim - 2
    return {
        "kind": "full_2selmer_positive_witness",
        "roots": [e1, e2, e3],
        "odd_primes": odd_primes,
        "witnesses": witnesses,
        "selmer_dim": selmer_dim,
        "rank_upper": rank_upper,
        "proved_rank0": rank_upper == 0,
    }


def verify_full_2selmer_certificate(cert: dict) -> bool:
    """Independently verify a positive-witness full 2-Selmer certificate (zero PARI)."""
    if cert.get("kind") != "full_2selmer_positive_witness":
        return False
    roots = cert.get("roots")
    if not isinstance(roots, list) or len(roots) != 3 or len(set(roots)) != 3:
        return False
    e1, e2, e3 = roots
    odd_primes = cert.get("odd_primes", [])
    if len(odd_primes) != len(set(odd_primes)):
        return False
    for p in odd_primes:
        if not isinstance(p, int) or p <= 2 or not _is_probable_prime(p):
            return False
    # Verify 2 and odd_primes exhaust all prime factors of (e2-e1), (e3-e1), (e3-e2).
    all_ps = [2] + odd_primes
    for diff in (e2 - e1, e3 - e1, e3 - e2):
        rem = abs(diff)
        for p in all_ps:
            while rem % p == 0:
                rem //= p
        if rem != 1:
            return False

    witnesses = cert.get("witnesses", {})
    local_vecs: dict[int, list[tuple[int, ...]]] = {}
    for p in [0, 2] + odd_primes:
        dv = 1 if p == 0 else (3 if p == 2 else 2)
        toks = witnesses.get(str(p))
        if not isinstance(toks, list) or len(toks) != dv:
            return False
        vecs = []
        for tok in toks:
            pt = _parse_local_point(tok)
            if not isinstance(pt, str):
                fx = (pt - e1) * (pt - e2) * (pt - e3)
                if not is_qv_square(fx, p):
                    return False
            vecs.append(delta_v(pt, e1, e2, e3, p))
        if f2_rank(vecs) != dv:
            return False
        local_vecs[p] = vecs

    ncols, rows = _build_selmer_matrix(e1, e2, e3, odd_primes, local_vecs)
    selmer_dim = ncols - f2_rank(rows)
    rank_upper = selmer_dim - 2
    return (
        selmer_dim == cert.get("selmer_dim")
        and rank_upper == cert.get("rank_upper")
        and (rank_upper == 0) == cert.get("proved_rank0")
    )


def _canon_roots(roots: tuple[int, int, int]) -> tuple[int, int, int]:
    rs = sorted(roots)
    r0 = rs[0]
    rs = [r - r0 for r in rs]
    g = gcd(rs[1], rs[2])
    sq = 1
    for p in prime_factors(g):
        sq *= p ** (vp(g, p) // 2)
    return (0, rs[1] // (sq * sq), rs[2] // (sq * sq))


def _isogeny_step(roots: tuple[int, int, int], root_idx: int) -> tuple[int, int, int] | None:
    """Return canonicalized 2-isogenous split cubic via kernel <(roots[root_idx], 0)> if split over Q."""
    ei = roots[root_idx]
    others = [roots[j] for j in range(3) if j != root_idx]
    r1, r2 = others[0] - ei, others[1] - ei
    prod = r1 * r2
    if prod <= 0:
        return None
    s = isqrt(prod)
    if s * s != prod:
        return None
    return _canon_roots((0, -(r1 + r2) + 2 * s, -(r1 + r2) - 2 * s))


def full_2torsion_isogeny_graph(e1: int, e2: int, e3: int) -> dict[tuple[int, int, int], list[int]]:
    """BFS over all split cubics reachable by rational 2-isogenies; maps curve -> step indices."""
    start = _canon_roots((e1, e2, e3))
    paths: dict[tuple[int, int, int], list[int]] = {start: []}
    queue = [start]
    while queue:
        cur = queue.pop(0)
        for idx in range(3):
            nxt = _isogeny_step(cur, idx)
            if nxt is not None and nxt not in paths:
                paths[nxt] = paths[cur] + [idx]
                queue.append(nxt)
    return paths


def certify_isogeny_graph_2selmer(e1: int, e2: int, e3: int) -> dict:
    """Find best positive-witness full 2-Selmer certificate across the full-2-torsion 2-isogeny graph."""
    paths = full_2torsion_isogeny_graph(e1, e2, e3)
    best = None
    for curve, step_path in paths.items():
        cert = certify_full_2selmer(*curve)
        wrapped = {
            "kind": "isogeny_graph_full_2selmer",
            "initial_roots": [e1, e2, e3],
            "isogeny_path": step_path,
            "certificate": cert,
            "rank_upper": cert["rank_upper"],
            "proved_rank0": cert["proved_rank0"],
        }
        if best is None or cert["rank_upper"] < best["rank_upper"]:
            best = wrapped
        if cert["proved_rank0"]:
            return wrapped
    assert best is not None
    return best


def verify_isogeny_graph_certificate(wrapped: dict) -> bool:
    """Verify the algebraic 2-isogeny chain and the terminal positive-witness 2-Selmer certificate."""
    if wrapped.get("kind") != "isogeny_graph_full_2selmer":
        return False
    init = wrapped.get("initial_roots")
    if not isinstance(init, list) or len(init) != 3 or len(set(init)) != 3:
        return False
    cur = _canon_roots((init[0], init[1], init[2]))
    for idx in wrapped.get("isogeny_path", []):
        if idx not in (0, 1, 2):
            return False
        nxt = _isogeny_step(cur, idx)
        if nxt is None:
            return False
        cur = nxt
    cert = wrapped.get("certificate", {})
    if list(cur) != cert.get("roots"):
        return False
    if not verify_full_2selmer_certificate(cert):
        return False
    return (
        wrapped.get("rank_upper") == cert["rank_upper"]
        and wrapped.get("proved_rank0") == cert["proved_rank0"]
    )


def curve_roots(m: int, n: int, curve: str) -> tuple[int, int, int]:
    """Split-cubic roots (e1, e2, e3) for cuboid factor curve 'vw', 'uw', 'uv', or 'e2b'."""
    from fiber_curves import sides

    u, v, w = sides(m, n)
    if curve == "vw":
        return (0, (m - n) ** 4, (m + n) ** 4)
    if curve == "uw":
        return (0, -(u * u), -(w * w))
    if curve == "uv":
        return (0, -(u * u), -(v * v))
    if curve == "e2b":
        return (0, -(u**4), -(v**4))
    raise ValueError(f"unknown curve: {curve!r}")


def certify_census(
    e3_excluded: str,
    pair_census: str,
    e2_census: str,
    isogeny_census: str,
    out_csv: str,
) -> dict:
    """Certify and independently verify all descent-excluded curves in the input census CSVs."""
    import csv
    import json

    jobs: dict[tuple[int, int, str], str] = {}
    with open(e3_excluded, newline="") as f:
        for r in csv.DictReader(f):
            jobs[(int(r["m"]), int(r["n"]), "vw")] = "R-009"
    with open(pair_census, newline="") as f:
        for r in csv.DictReader(f):
            for c in r["excluded_by"].split():
                if c in ("uv", "uw"):
                    jobs.setdefault((int(r["m"]), int(r["n"]), c), "R-013")
    with open(e2_census, newline="") as f:
        for r in csv.DictReader(f):
            if "e2b" in r["excluded_by"].split():
                jobs.setdefault((int(r["m"]), int(r["n"]), "e2b"), "R-013")
    with open(isogeny_census, newline="") as f:
        for r in csv.DictReader(f):
            if r["rank0"] == "True":
                jobs.setdefault((int(r["m"]), int(r["n"]), r["curve"]), "R-015")

    rows = []
    fibs_all: set[tuple[int, int]] = set()
    fibs_cert: set[tuple[int, int]] = set()
    by_source: dict[str, list[int]] = {}
    for (m, n, c), src in sorted(jobs.items()):
        fibs_all.add((m, n))
        wrapped = certify_isogeny_graph_2selmer(*curve_roots(m, n, c))
        ok = verify_isogeny_graph_certificate(wrapped)
        if not ok:
            raise RuntimeError(f"verifier rejected {(m, n, c)}")
        proved = wrapped["proved_rank0"]
        if proved:
            fibs_cert.add((m, n))
        by_source.setdefault(src, [0, 0])
        by_source[src][1] += 1
        if proved:
            by_source[src][0] += 1
        rows.append(
            {
                "m": m,
                "n": n,
                "curve": c,
                "source": src,
                "isogeny_steps": len(wrapped["isogeny_path"]),
                "odd_primes": len(wrapped["certificate"]["odd_primes"]),
                "selmer_dim": wrapped["certificate"]["selmer_dim"],
                "rank_upper": wrapped["rank_upper"],
                "proved_rank0": proved,
                "cert_bytes": len(json.dumps(wrapped)),
                "verified": ok,
            }
        )

    with open(out_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    proved_rows = [r for r in rows if r["proved_rank0"]]
    return {
        "curves_total": len(rows),
        "curves_certified": len(proved_rows),
        "fibers_total": len(fibs_all),
        "fibers_certified": len(fibs_cert),
        "avg_cert_bytes": round(sum(r["cert_bytes"] for r in proved_rows) / len(proved_rows), 1),
        "by_source": by_source,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="PARI-free 2-Selmer descent certifier.")
    parser.add_argument("--test-fibers", type=int, nargs=2, metavar=("M1", "M2"))
    parser.add_argument(
        "--certify-census",
        nargs=5,
        metavar=("E3_CSV", "PAIR_CSV", "E2_CSV", "ISO_CSV", "OUT_CSV"),
    )
    args = parser.parse_args()
    if args.test_fibers:
        from fiber_curves import fibers

        m1, m2 = args.test_fibers
        proved = total = 0
        for m, n in fibers(m1, m2):
            wrapped = certify_isogeny_graph_2selmer(0, (m - n) ** 4, (m + n) ** 4)
            assert verify_isogeny_graph_certificate(wrapped)
            total += 1
            if wrapped["proved_rank0"]:
                proved += 1
        print(f"E3 fibers {m1} <= m <= {m2}: {proved}/{total} certified rank 0 (PARI-free)")
    if args.certify_census:
        stats = certify_census(*args.certify_census)
        print(stats)


if __name__ == "__main__":
    main()
