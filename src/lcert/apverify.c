// SPDX-FileCopyrightText: 2026 AtmanInfinity
// SPDX-License-Identifier: Apache-2.0
/* Clean-room independent verifier for elliptic-curve a_p certificates.
 *
 * Implements the Hasse-interval point-order trace check (wilson2026) in pure C99
 * using 64-bit modular arithmetic without GMP or PARI, independently of apgen.c
 * and apcert.c. Reads the integral Weierstrass model "a1 a2 a3 a4 a6" on argv
 * and certificate lines "p x y a" on stdin.
 *
 * Build: gcc -O2 -Wall -Wextra -o apverify apverify.c
 */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;
typedef __int128 i128;

typedef struct { u64 x, y, z; } Jac;

static u64 mod_add(u64 a, u64 b, u64 p) {
    u64 s = a + b;
    return s >= p ? s - p : s;
}

static u64 mod_sub(u64 a, u64 b, u64 p) {
    return a >= b ? a - b : a + p - b;
}

static u64 mod_mul(u64 a, u64 b, u64 p) {
    return (u64)((u128)a * b % p);
}

static u64 mod_pow(u64 a, u64 e, u64 p) {
    u64 r = 1 % p;
    while (e) {
        if (e & 1) r = mod_mul(r, a, p);
        a = mod_mul(a, a, p);
        e >>= 1;
    }
    return r;
}

static int is_prime_u64(u64 n) {
    if (n < 2) return 0;
    static const u64 small[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (size_t i = 0; i < sizeof(small) / sizeof(small[0]); i++) {
        if (n == small[i]) return 1;
        if (n % small[i] == 0) return 0;
    }
    u64 d = n - 1, s = 0;
    while ((d & 1) == 0) { d >>= 1; s++; }
    /* Deterministic Miller-Rabin bases for all n < 2^64 (Jaeschke/Sinclair). */
    static const u64 bases[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    for (size_t i = 0; i < sizeof(bases) / sizeof(bases[0]); i++) {
        u64 a = bases[i];
        if (a >= n) continue;
        u64 x = mod_pow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        int ok = 0;
        for (u64 r = 1; r < s; r++) {
            x = mod_mul(x, x, n);
            if (x == n - 1) { ok = 1; break; }
        }
        if (!ok) return 0;
    }
    return 1;
}

static u64 parse_mod(const char *s, u64 p) {
    int neg = (*s == '-');
    if (neg) s++;
    u64 r = 0;
    for (; *s; s++) {
        if (*s < '0' || *s > '9') { fprintf(stderr, "bad int: %s\n", s); exit(2); }
        r = (u64)(((u128)r * 10 + (u64)(*s - '0')) % p);
    }
    return (neg && r) ? (p - r) : r;
}

static u64 disc_mod_p(u64 a1, u64 a2, u64 a3, u64 a4, u64 a6, u64 p) {
    u64 b2 = mod_add(mod_mul(a1, a1, p), mod_mul(4 % p, a2, p), p);
    u64 b4 = mod_add(mod_mul(2 % p, a4, p), mod_mul(a1, a3, p), p);
    u64 b6 = mod_add(mod_mul(a3, a3, p), mod_mul(4 % p, a6, p), p);
    u64 b8 = mod_sub(
        mod_add(mod_add(mod_mul(mod_mul(a1, a1, p), a6, p), mod_mul(4 % p, mod_mul(a2, a6, p), p), p),
                mod_mul(mod_mul(a2, a3, p), a3, p), p),
        mod_add(mod_mul(a4, a4, p), mod_mul(mod_mul(a1, a3, p), a4, p), p),
        p);
    u64 t1 = mod_mul(mod_mul(b2, b2, p), b8, p);
    u64 t2 = mod_mul(8 % p, mod_mul(mod_mul(b4, b4, p), b4, p), p);
    u64 t3 = mod_mul(27 % p, mod_mul(b6, b6, p), p);
    u64 t4 = mod_mul(9 % p, mod_mul(mod_mul(b2, b4, p), b6, p), p);
    return mod_sub(t4, mod_add(mod_add(t1, t2, p), t3, p), p);
}

static int on_curve(u64 a1, u64 a2, u64 a3, u64 a4, u64 a6, u64 x, u64 y, u64 p) {
    u64 lhs = mod_add(mod_mul(y, y, p),
                      mod_add(mod_mul(mod_mul(a1, x, p), y, p), mod_mul(a3, y, p), p), p);
    u64 x2 = mod_mul(x, x, p);
    u64 x3 = mod_mul(x2, x, p);
    u64 rhs = mod_add(mod_add(x3, mod_mul(a2, x2, p), p),
                      mod_add(mod_mul(a4, x, p), a6, p), p);
    return lhs == rhs;
}

/* Short-Weierstrass Jacobian arithmetic after transforming p > 3 curve to Y^2 = X^3 + A X + B. */
static Jac jac_dbl(Jac P, u64 A, u64 p) {
    if (P.z == 0 || P.y == 0) return (Jac){1, 1, 0};
    u64 y2 = mod_mul(P.y, P.y, p);
    u64 S = mod_mul(4 % p, mod_mul(P.x, y2, p), p);
    u64 x2 = mod_mul(P.x, P.x, p);
    u64 z2 = mod_mul(P.z, P.z, p);
    u64 z4 = mod_mul(z2, z2, p);
    u64 M = mod_add(mod_mul(3 % p, x2, p), mod_mul(A, z4, p), p);
    u64 x3 = mod_sub(mod_mul(M, M, p), mod_add(S, S, p), p);
    u64 y4 = mod_mul(y2, y2, p);
    u64 y3 = mod_sub(mod_mul(M, mod_sub(S, x3, p), p), mod_mul(8 % p, y4, p), p);
    u64 z3 = mod_mul(2 % p, mod_mul(P.y, P.z, p), p);
    return (Jac){x3, y3, z3};
}

static Jac jac_add(Jac P, Jac Q, u64 A, u64 p) {
    if (P.z == 0) return Q;
    if (Q.z == 0) return P;
    u64 z1z1 = mod_mul(P.z, P.z, p);
    u64 z2z2 = mod_mul(Q.z, Q.z, p);
    u64 u1 = mod_mul(P.x, z2z2, p);
    u64 u2 = mod_mul(Q.x, z1z1, p);
    u64 s1 = mod_mul(P.y, mod_mul(Q.z, z2z2, p), p);
    u64 s2 = mod_mul(Q.y, mod_mul(P.z, z1z1, p), p);
    if (u1 == u2) {
        if (s1 != s2) return (Jac){1, 1, 0};
        return jac_dbl(P, A, p);
    }
    u64 H = mod_sub(u2, u1, p);
    u64 R = mod_sub(s2, s1, p);
    u64 H2 = mod_mul(H, H, p);
    u64 H3 = mod_mul(H, H2, p);
    u64 u1H2 = mod_mul(u1, H2, p);
    u64 x3 = mod_sub(mod_sub(mod_mul(R, R, p), H3, p), mod_add(u1H2, u1H2, p), p);
    u64 y3 = mod_sub(mod_mul(R, mod_sub(u1H2, x3, p), p), mod_mul(s1, H3, p), p);
    u64 z3 = mod_mul(mod_mul(P.z, Q.z, p), H, p);
    return (Jac){x3, y3, z3};
}

static Jac jac_mul(Jac P, u64 k, u64 A, u64 p) {
    Jac R = {1, 1, 0};
    Jac Q = P;
    while (k) {
        if (k & 1) R = jac_add(R, Q, A, p);
        Q = jac_dbl(Q, A, p);
        k >>= 1;
    }
    return R;
}

static size_t distinct_prime_factors(u64 n, u64 out[64]) {
    size_t cnt = 0;
    for (u64 d = 2; d * d <= n; d += (d == 2 ? 1 : 2)) {
        if (n % d == 0) {
            out[cnt++] = d;
            while (n % d == 0) n /= d;
        }
    }
    if (n > 1) out[cnt++] = n;
    return cnt;
}

static int isolates_hasse(u64 p, u64 order, i128 count) {
    /* Hasse interval: [p + 1 - floor(2*sqrt(p)), p + 1 + floor(2*sqrt(p))]. */
    /* Find floor(2*sqrt(p)) exactly using 128-bit arithmetic. */
    u128 four_p = (u128)4 * (u128)p;
    u64 s = 0;
    while ((u128)(s + 1) * (u128)(s + 1) <= four_p) {
        if ((u128)(s + 65536) * (u128)(s + 65536) <= four_p) s += 65536;
        else if ((u128)(s + 256) * (u128)(s + 256) <= four_p) s += 256;
        else s++;
    }
    i128 lo = (i128)p + 1 - (i128)s;
    i128 hi = (i128)p + 1 + (i128)s;
    if (count < lo || count > hi || order == 0) return 0;
    if ((u128)count % (u128)order != 0) return 0;
    /* Unique multiple of `order` in [lo, hi] iff (count - order < lo) && (count + order > hi). */
    return (count - (i128)order < lo) && (count + (i128)order > hi);
}

int main(int argc, char **argv) {
    if (argc != 6) {
        fprintf(stderr, "usage: %s a1 a2 a3 a4 a6 < certs\n", argv[0]);
        return 2;
    }
    char line[256];
    u64 ok = 0, bad = 0, skipped = 0;
    while (fgets(line, sizeof(line), stdin)) {
        char sp[64], sx[64], sy[64], sa[64];
        if (sscanf(line, "%63s %63s %63s %63s", sp, sx, sy, sa) != 4) continue;
        if (sx[0] == '-') { skipped++; continue; }
        u64 p = strtoull(sp, NULL, 10);
        u64 x = strtoull(sx, NULL, 10);
        u64 y = strtoull(sy, NULL, 10);
        int64_t a = strtoll(sa, NULL, 10);
        if (p < 5 || p >= (1ULL << 32) || !is_prime_u64(p) || x >= p || y >= p) { bad++; continue; }
        u64 a1 = parse_mod(argv[1], p), a2 = parse_mod(argv[2], p);
        u64 a3 = parse_mod(argv[3], p), a4 = parse_mod(argv[4], p), a6 = parse_mod(argv[5], p);
        if (disc_mod_p(a1, a2, a3, a4, a6, p) == 0) { bad++; continue; }
        if (!on_curve(a1, a2, a3, a4, a6, x, y, p)) { bad++; continue; }

        /* Transform to short Weierstrass: Y = 2y + a1*x + a3, X = 36*(x + b2/12) -> over F_p (p>=5):
         * u = 6: Y2^2 = X2^3 + A*X2 + B with b2 = a1^2+4a2, b4 = 2a4+a1a3,
         * X2 = 36*x + 3*b2, Y2 = 108*(2*y + a1*x + a3), A = -27*(b2^2 - 24*b4). */
        u64 b2 = mod_add(mod_mul(a1, a1, p), mod_mul(4 % p, a2, p), p);
        u64 b4 = mod_add(mod_mul(2 % p, a4, p), mod_mul(a1, a3, p), p);
        u64 A = mod_mul(mod_sub(0, 27 % p, p), mod_sub(mod_mul(b2, b2, p), mod_mul(24 % p, b4, p), p), p);
        u64 X2 = mod_add(mod_mul(36 % p, x, p), mod_mul(3 % p, b2, p), p);
        u64 Y2 = mod_mul(108 % p, mod_add(mod_mul(2 % p, y, p), mod_add(mod_mul(a1, x, p), a3, p), p), p);
        Jac P = {X2, Y2, 1};

        i128 count = (i128)p + 1 - (i128)a;
        if (count <= 0) { bad++; continue; }
        u64 n = (u64)count;
        if (jac_mul(P, n, A, p).z != 0) { bad++; continue; }

        u64 primes[64];
        size_t np = distinct_prime_factors(n, primes);
        u64 ord = n;
        for (size_t i = 0; i < np; i++) {
            u64 q = primes[i];
            while (ord % q == 0 && jac_mul(P, ord / q, A, p).z == 0) {
                ord /= q;
            }
        }
        if (isolates_hasse(p, ord, count)) ok++; else bad++;
    }
    printf("accepted %" PRIu64 " rejected %" PRIu64 " skipped %" PRIu64 "\n", ok, bad, skipped);
    return bad ? 1 : 0;
}
