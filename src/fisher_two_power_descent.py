# SPDX-FileCopyrightText: 2026 AtmanInfinity
# SPDX-License-Identifier: Apache-2.0
"""Draft independent verifier for Fisher's 2-power-isogeny descent ([fisher2015]).

Computes exact 2-isogeny Selmer groups Sel^(phi)(E) and Sel^(phi_hat)(E') for
curves of the form

    E : y^2 = x^3 + a x^2 + b x,
    E': y^2 = x^3 - 2a x^2 + (a^2 - 4b) x,

using only Python + PARI/GP (via ``src/pari_descent_adapter.py``) and zero
GRH / Magma assumptions. This is the Level-1 foundation for replacing Magma's
``TwoPowerIsogenyDescentRankBound`` on ``(65, 12) e_tr`` (``E_r^(795795)``).

For each squarefree d | b (signed), the homogeneous space

    H_d : w^2 = d u^4 + a u^2 v^2 + (b / d) v^4

is checked for local solubility over R and every prime p | 2 * b * (a^2 - 4b).
For Level-2+ lifting along the dual isogeny, ``conic_lift_form`` constructs the
ternary quadratic form to be solved over Q via ``pari_descent_adapter.rational_conic_point``.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import gcd, isqrt

from pari_descent_adapter import hilbert_bit, rational_conic_point


@dataclass(frozen=True)
class TwoIsogenySelmerResult:
    """Exact Level-1 2-isogeny descent result for y^2 = x^3 + a x^2 + b x."""

    a: int
    b: int
    sel_phi: tuple[int, ...]
    sel_phi_hat: tuple[int, ...]
    support_primes: tuple[int, ...]
    dim_phi: int
    dim_phi_hat: int
    rank_upper_bound: int


def _prime_factors(n: int, pari) -> list[int]:
    """Return sorted distinct prime divisors of |n|."""
    if n == 0:
        raise ValueError("cannot factor 0")
    fac = pari.factor(abs(n))
    return sorted(int(fac[i, 0]) for i in range(fac.nrows()))


def _real_soluble_quartic(d: int, a: int, c: int) -> bool:
    """Return True iff w^2 = d u^4 + a u^2 v^2 + c v^4 has a nonzero real point."""
    if d > 0 or c > 0:
        return True
    # d < 0 and c < 0: need some t >= 0 with d t^2 + a t + c > 0
    return a > 0 and (a * a - 4 * d * c >= 0)


_PADIC_CLOSURES: dict[int, object] = {}


def _get_padic_closure(pari):
    key = id(pari)
    fn = _PADIC_CLOSURES.get(key)
    if fn is None:
        fn = pari(
            "(d, a, c, p) -> "
            "my(chk(t) = if(t == 0, 1, my(v = valuation(t, p)); "
            "  if(v % 2, 0, if(p == 2, (t / 2^v) % 8 == 1, kronecker(t / p^v, p) == 1)))); "
            "my(kmax = if(p == 2, 16, 10)); "
            "my(ok(F) = "
            "  if(chk(subst(F, x, 0)) || chk(polcoeff(F, 4)), return(1)); "
            "  my(m = min(p^2, 200)); "
            "  for(u = 0, m - 1, if(chk(subst(F, x, u)), return(1))); "
            "  my(R = if(F % p == 0, [], polrootsmod(F, p))); "
            "  for(i = 1, #R, my(r = lift(R[i])); "
            "    if(chk(subst(F, x, r)), return(1)); "
            "    for(j = 1, kmax, if(chk(subst(F, x, r + p^j)), return(1)))); "
            "  my(P = if(F == 0, [], polrootspadic(F, p, 1 + 2*valuation(d*c*(a^2 - 4*d*c), p) + 6))); "
            "  if(#P > 0, return(1)); 0); "
            "if(ok(d*x^4 + a*x^2 + c) || ok(c*x^4 + a*x^2 + d), 1, 0)"
        )
        _PADIC_CLOSURES[key] = fn
    return fn


_BATCH_CLOSURES: dict[int, object] = {}


def _get_batch_closure(pari):
    """Cached GP closure checking all candidates (d, c) across all support primes in one crossing."""
    key = id(pari)
    fn = _BATCH_CLOSURES.get(key)
    if fn is None:
        fn = pari(
            "(ds, a, cs, ps) -> "
            "my(out = List()); "
            "for(idx = 1, #ds, "
            "  my(d = ds[idx], c = cs[idx], good = 1); "
            "  for(ip = 1, #ps, "
            "    my(p = ps[ip]); "
            "    my(chk(t) = if(t == 0, 1, my(v = valuation(t, p)); "
            "      if(v % 2, 0, if(p == 2, (t / 2^v) % 8 == 1, kronecker(t / p^v, p) == 1)))); "
            "    my(kmax = if(p == 2, 16, 10)); "
            "    my(ok(F) = "
            "      if(chk(subst(F, x, 0)) || chk(polcoeff(F, 4)), return(1)); "
            "      my(m = min(p^2, 200)); "
            "      for(u = 0, m - 1, if(chk(subst(F, x, u)), return(1))); "
            "      my(R = if(F % p == 0, [], polrootsmod(F, p))); "
            "      for(i = 1, #R, my(r = lift(R[i])); "
            "        if(chk(subst(F, x, r)), return(1)); "
            "        for(j = 1, kmax, if(chk(subst(F, x, r + p^j)), return(1)))); "
            "      my(P = if(F == 0, [], polrootspadic(F, p, 1 + 2*valuation(d*c*(a^2 - 4*d*c), p) + 6))); "
            "      if(#P > 0, return(1)); 0); "
            "    if(!(ok(d*x^4 + a*x^2 + c) || ok(c*x^4 + a*x^2 + d)), good = 0; break)); "
            "  if(good, listput(out, d))); "
            "Vec(out)"
        )
        _BATCH_CLOSURES[key] = fn
    return fn


def _val(n: int, p: int) -> int:
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def _shift(f: list[int], x0: int, step: int) -> list[int]:
    """Coefficients (low degree first) of f(x0 + step * t) as a polynomial in t."""
    out = [0] * len(f)
    for i in range(len(f) - 1, -1, -1):
        # Horner: out = out * (x0 + step t) + f[i]
        nxt = [0] * len(f)
        for j, c in enumerate(out):
            if c:
                nxt[j] += c * x0
                if j + 1 < len(f):
                    nxt[j + 1] += c * step
        nxt[0] += f[i]
        out = nxt
    return out


def _zp_square_value(f: list[int], p: int, max_depth: int = 200) -> bool:
    """True iff f(x) is a square in Q_p for some x in Z_p (f(x) = 0 counts).

    Exact Hensel recursion over residue classes x = x0 + p^k t. On a class, g(t) = f(x0 + p^k t)
    = g0 + (terms with valuation >= m). If v(g0) < m the square class of every value is fixed
    (for p = 2 when m - v(g0) >= 3), so the class is decided; otherwise it is split into p
    subclasses. A class still open at max_depth counts as soluble, which can only enlarge the
    Selmer set (the rank bound stays valid).
    """
    stack = [(0, 1, 0)]
    while stack:
        x0, step, depth = stack.pop()
        g = _shift(f, x0, step)
        g0 = g[0]
        if g0 == 0:
            return True
        rest = [c for c in g[1:] if c]
        m = min(_val(c, p) for c in rest) if rest else None
        v0 = _val(g0, p)
        need = 3 if p == 2 else 1
        if m is None or m - v0 >= need:
            if v0 % 2 == 0:
                u = g0 // p**v0
                if (u % 8 == 1) if p == 2 else pow(u % p, (p - 1) // 2, p) == 1:
                    return True
            continue
        if depth >= max_depth:
            return True
        stack.extend((x0 + step * t, step * p, depth + 1) for t in range(p))
    return False


def padic_soluble_quartic_exact(d: int, a: int, c: int, p: int) -> bool:
    """Return True iff w^2 = d u^4 + a u^2 v^2 + c v^4 has a nonzero Q_p point (exact test)."""
    return _zp_square_value([c, 0, a, 0, d], p) or _zp_square_value([d, 0, a, 0, c], p)


def _padic_soluble_quartic(d: int, a: int, c: int, p: int, pari) -> bool:
    """Return True iff w^2 = d u^4 + a u^2 v^2 + c v^4 has a nonzero Q_p point.

    The GP closure only finds points; when it finds none, the exact test decides.
    """
    return bool(int(_get_padic_closure(pari)(d, a, c, p))) or padic_soluble_quartic_exact(d, a, c, p)


def _basis_from_subgroup(elems: list[int], primes: list[int]) -> int:
    """Return F_2-dimension of a multiplicative subgroup inside <-1, primes>."""
    if not elems:
        return 0
    gens = [-1] + primes
    rows: list[int] = []
    for e in elems:
        mask = 0
        rem = e
        if rem < 0:
            mask |= 1
            rem = -rem
        for i, p in enumerate(primes, start=1):
            cnt = 0
            while rem % p == 0:
                rem //= p
                cnt += 1
            if cnt % 2 == 1:
                mask |= 1 << i
        if rem != 1:
            raise ValueError(f"element {e} outside ambient basis {gens}")
        # Gaussian elimination over F_2
        for r in rows:
            lsb = r & -r
            if mask & lsb:
                mask ^= r
        if mask:
            rows.append(mask)
    return len(rows)


def _signed_divisors_from_primes(primes: list[int]) -> list[int]:
    """Return all signed squarefree products of subsets of primes."""
    out = [1]
    for p in primes:
        out += [x * p for x in out]
    return out + [-x for x in out]


def compute_two_isogeny_selmer_phi(a: int, b: int, pari, support: list[int]) -> tuple[int, ...]:
    """Compute Sel^(phi)(E) for E: y^2 = x^3 + a x^2 + b x in one batched GP call."""
    b_primes = _prime_factors(b, pari)
    candidates = _signed_divisors_from_primes(b_primes)
    ds: list[int] = []
    cs: list[int] = []
    for d in candidates:
        if b % d != 0:
            raise ArithmeticError(f"internal error: {d} does not divide {b}")
        c = b // d
        if _real_soluble_quartic(d, a, c):
            ds.append(d)
            cs.append(c)
    if not ds:
        return ()
    found = {int(v) for v in _get_batch_closure(pari)(ds, a, cs, support)}
    # The batch closure only finds local points, so a candidate it rejects may still be locally
    # soluble (for example a 2-adic point with u divisible by 8). Decide those exactly.
    for d, c in zip(ds, cs, strict=True):
        if d not in found and all(padic_soluble_quartic_exact(d, a, c, p) for p in support):
            found.add(d)
    return tuple(d for d in ds if d in found)


def two_isogeny_selmer(a: int, b: int, pari) -> TwoIsogenySelmerResult:
    """Compute exact Sel^(phi)(E) and Sel^(phi_hat)(E') for E: y^2 = x^3 + ax^2 + bx."""
    if b == 0 or (a * a - 4 * b) == 0:
        raise ValueError("curve is singular")
    a_dual = -2 * a
    b_dual = a * a - 4 * b
    support = sorted(set([2] + _prime_factors(b, pari) + _prime_factors(b_dual, pari)))
    sel_phi = compute_two_isogeny_selmer_phi(a, b, pari, support)
    sel_phi_hat = compute_two_isogeny_selmer_phi(a_dual, b_dual, pari, support)
    dim_phi = _basis_from_subgroup(list(sel_phi), support)
    dim_phi_hat = _basis_from_subgroup(list(sel_phi_hat), support)
    # Standard 2-isogeny rank bound: rank(E) <= dim Sel^(phi) + dim Sel^(phi_hat) - 2
    rank_bound = max(0, dim_phi + dim_phi_hat - 2)
    return TwoIsogenySelmerResult(
        a=a,
        b=b,
        sel_phi=sel_phi,
        sel_phi_hat=sel_phi_hat,
        support_primes=tuple(support),
        dim_phi=dim_phi,
        dim_phi_hat=dim_phi_hat,
        rank_upper_bound=rank_bound,
    )


def conic_lift_point(d: int, a: int, c: int, pari) -> tuple[Fraction, Fraction, Fraction]:
    """Find a rational point on the diagonal conic d X^2 + c Y^2 = Z^2 if soluble."""
    H = [[d, 0, 0], [0, c, 0], [0, 0, -1]]
    return rational_conic_point(pari, H)


def verify_65_12_level1(pari) -> TwoIsogenySelmerResult:
    """Run exact Level-1 2-isogeny descent on (65, 12) E_r^(795795)."""
    g = 795795
    a_r, b_r = -25465440, -202235731763521
    a_tw = a_r * g
    b_tw = b_r * g * g
    return two_isogeny_selmer(a_tw, b_tw, pari)


def verify_full_2selmer_level2(a: int, b: int) -> dict:
    """Compute and PARI-free-verify Level-2 full 2-Selmer for full-2-torsion E.

    Requires ``a^2 - 4*b`` to be a perfect square so all three 2-torsion roots are
    rational. Reuses ``descent_cert.certify_full_2selmer`` and
    ``descent_cert.verify_full_2selmer_certificate`` with zero Magma or GRH.
    """
    from descent_cert import certify_full_2selmer, verify_full_2selmer_certificate

    disc_sq = a * a - 4 * b
    if disc_sq < 0:
        raise ValueError("a^2 - 4*b is negative; curve does not have full rational 2-torsion")
    s = isqrt(disc_sq)
    if s * s != disc_sq:
        raise ValueError("a^2 - 4*b is not a perfect square; curve lacks full rational 2-torsion")
    e1 = (-a + s) // 2
    e2 = (-a - s) // 2
    cert = certify_full_2selmer(e1, e2, 0)
    if not verify_full_2selmer_certificate(cert):
        raise RuntimeError("PARI-free verification of full 2-Selmer certificate failed")
    return cert


def verify_65_12_level2() -> dict:
    """Verify exact Level-2 full 2-Selmer on (65, 12) E_r^(795795) (drops rank<= from 4 to 2)."""
    g = 795795
    a_r, b_r = -25465440, -202235731763521
    return verify_full_2selmer_level2(a_r * g, b_r * g * g)


def _check_hilbert_obstruction_pair(d1: int, d2: int, support: tuple[int, ...], pari) -> int:
    """Return parity of sum of Hilbert symbol bits (d1, d2)_v over support + real."""
    places: list[str | int] = ["real"] + list(support)
    return sum(hilbert_bit(pari, d1, d2, p) for p in places) % 2


def is_perfect_square(n: int) -> bool:
    """Exact integer square check."""
    if n < 0:
        return False
    r = isqrt(n)
    return r * r == n


def _is_coprime(x: int, y: int) -> bool:
    return gcd(x, y) == 1


def main() -> None:
    """CLI entrypoint for exact Level-1/Level-2 descent (default: (65, 12) E_r^(795795))."""
    import argparse
    import json

    from cypari2 import Pari

    ap = argparse.ArgumentParser(description="Independent Fisher Level-1/Level-2 2-isogeny descent verifier.")
    ap.add_argument("--a", type=int, default=None, help="curve coefficient a in y^2 = x^3 + a x^2 + b x")
    ap.add_argument("--b", type=int, default=None, help="curve coefficient b in y^2 = x^3 + a x^2 + b x")
    ap.add_argument("--level2", action="store_true", help="also run PARI-free full 2-Selmer (Level 2)")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = ap.parse_args()

    pari = Pari()
    if args.a is not None and args.b is not None:
        a, b = args.a, args.b
        label = f"E(a={a}, b={b})"
    else:
        g = 795795
        a, b = -25465440 * g, -202235731763521 * g * g
        label = "(65, 12) E_r^(795795)"

    res = two_isogeny_selmer(a, b, pari)
    payload = {
        "curve": label,
        "dim_phi": res.dim_phi,
        "dim_phi_hat": res.dim_phi_hat,
        "rank_upper_bound_level1": res.rank_upper_bound,
        "len_sel_phi": len(res.sel_phi),
        "sel_phi_hat": list(res.sel_phi_hat),
        "support_primes": list(res.support_primes),
    }
    if args.level2:
        cert = verify_full_2selmer_level2(a, b)
        payload["level2_selmer_dim"] = cert["selmer_dim"]
        payload["rank_upper_bound_level2"] = cert["rank_upper"]
        payload["level2_verified"] = True
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        msg = (
            f"{label}: dim Sel^(phi)={res.dim_phi} (|Sel|={len(res.sel_phi)}), "
            f"dim Sel^(phi_hat)={res.dim_phi_hat} ({list(res.sel_phi_hat)}), "
            f"level-1 rank<= {res.rank_upper_bound}"
        )
        if args.level2:
            msg += (
                f", level-2 selmer_dim={payload['level2_selmer_dim']} "
                f"rank<= {payload['rank_upper_bound_level2']} (PARI-free verified)"
            )
        print(msg)


if __name__ == "__main__":
    main()
