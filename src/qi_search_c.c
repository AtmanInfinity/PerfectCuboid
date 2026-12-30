/* SPDX-FileCopyrightText: 2026 AtmanInfinity
 * SPDX-License-Identifier: Apache-2.0
 *
 * Clean-room C99 multi-prime mod-p sieve for canonical full-2-torsion
 * 2-covering quadric intersections in P^3:
 *
 *     d1*z1^2 - (e2 - e1)*w^2 = d2*z2^2
 *     d1*z1^2 - (e3 - e1)*w^2 = d3*z3^2
 *
 * For each odd prime p in a small sieve set, precomputes the allowed residue
 * table of t = z1 * w^{-1} mod p (and the w == 0 mod p case). Every prime
 * removes ~75% of candidates before the exact __int128 integer square-root check.
 *
 * Usage:
 *     qi_search_c d1 d2 d3 c2 c3 bound [max_points]
 * where c2 = e2 - e1, c3 = e3 - e1. Prints primitive solutions as:
 *     z1 z2 z3 w
 *
 * Note: uses __int128 exact arithmetic and reports a nonzero exit code if
 * coefficients exceed safe range for the requested bound.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef __int128 i128;
typedef unsigned __int128 u128;

static uint64_t u64_gcd(uint64_t a, uint64_t b) {
    while (b != 0) {
        uint64_t t = a % b;
        a = b;
        b = t;
    }
    return a;
}

static int parse_i128(const char *s, i128 *out) {
    int neg = 0;
    if (*s == '-') {
        neg = 1;
        s++;
    } else if (*s == '+') {
        s++;
    }
    if (*s == '\0') return 0;
    u128 v = 0;
    for (; *s; s++) {
        if (*s < '0' || *s > '9') return 0;
        u128 nv = v * 10 + (unsigned)(*s - '0');
        if (nv < v) return 0;
        v = nv;
    }
    *out = neg ? -(i128)v : (i128)v;
    return 1;
}

static int mod_pos_i128(i128 a, int p) {
    int r = (int)(a % p);
    return r < 0 ? r + p : r;
}

static int pow_mod(int base, int exp, int mod) {
    int64_t res = 1;
    int64_t b = base % mod;
    while (exp > 0) {
        if (exp & 1) res = (res * b) % mod;
        b = (b * b) % mod;
        exp >>= 1;
    }
    return (int)res;
}

static int is_qr_mod_p(int a, int p) {
    a %= p;
    if (a < 0) a += p;
    if (a == 0) return 1;
    return pow_mod(a, (p - 1) / 2, p) == 1;
}

static int is_exact_square_i128(i128 n, i128 *root_out) {
    if (n < 0) return 0;
    if (n == 0) {
        *root_out = 0;
        return 1;
    }
    /* Fast mod-64, mod-63, mod-65 quadratic residue filter */
    unsigned m64 = (unsigned)((u128)n & 63U);
    if (!((0x0202021202030213ULL >> m64) & 1ULL)) return 0;

    /* Integer Newton square root on u128 */
    u128 x = (u128)n;
    /* Good initial guess using bit length */
    int bits = 0;
    u128 tmp = x;
    while (tmp >= ((u128)1 << 32)) {
        tmp >>= 32;
        bits += 32;
    }
    while (tmp) {
        tmp >>= 1;
        bits++;
    }
    u128 r = (u128)1 << ((bits + 1) / 2);
    for (;;) {
        u128 nr = (r + x / r) >> 1;
        if (nr >= r) break;
        r = nr;
    }
    if (r * r == x) {
        *root_out = (i128)r;
        return 1;
    }
    return 0;
}

static void print_i128(i128 v) {
    if (v == 0) {
        putchar('0');
        return;
    }
    char buf[64];
    int i = 0;
    int neg = 0;
    u128 u;
    if (v < 0) {
        neg = 1;
        u = (u128)(-(v + 1)) + 1;
    } else {
        u = (u128)v;
    }
    while (u > 0) {
        buf[i++] = (char)('0' + (int)(u % 10));
        u /= 10;
    }
    if (neg) putchar('-');
    while (i > 0) putchar(buf[--i]);
}

#define NUM_PRIMES 10
static const int SIEVE_PRIMES[NUM_PRIMES] = {5, 7, 11, 13, 17, 19, 23, 29, 31, 37};

int main(int argc, char **argv) {
    if (argc < 7) {
        fprintf(stderr, "usage: %s d1 d2 d3 c2 c3 bound [max_points]\n", argv[0]);
        return 2;
    }
    i128 d1, d2, d3, c2, c3;
    if (!parse_i128(argv[1], &d1) || !parse_i128(argv[2], &d2) ||
        !parse_i128(argv[3], &d3) || !parse_i128(argv[4], &c2) ||
        !parse_i128(argv[5], &c3)) {
        fprintf(stderr, "invalid integer argument\n");
        return 2;
    }
    int64_t bound = strtoll(argv[6], NULL, 10);
    int max_points = (argc >= 8) ? atoi(argv[7]) : 1;
    if (bound <= 0 || max_points <= 0) return 0;

    if (d1 == 0 || d2 == 0 || d3 == 0) {
        fprintf(stderr, "d1, d2, d3 must be nonzero\n");
        return 2;
    }

    /* Guard against __int128 overflow in d1*z1^2 - c2*w^2 */
    u128 max_coeff = 0;
    i128 cs[3] = {d1, c2, c3};
    for (int i = 0; i < 3; i++) {
        u128 ac = cs[i] < 0 ? (u128)(-(cs[i] + 1)) + 1 : (u128)cs[i];
        if (ac > max_coeff) max_coeff = ac;
    }
    u128 b2 = (u128)bound * (u128)bound;
    if (b2 > 0 && max_coeff > (((u128)1 << 124) / b2)) {
        fprintf(stderr, "overflow risk: reduce bound or use bigint fallback\n");
        return 3;
    }

    /* Precompute residue tables for each sieve prime p:
     * allowed_t[k][t] = 1 iff both d2*(d1*t^2 - c2) and d3*(d1*t^2 - c3) are QR mod p.
     * Note: since the equations are even in z1, only t = z1^2 / w^2 mod p matters,
     * so checking all t in [0..p-1] is O(p).
     */
    unsigned char allowed_t[NUM_PRIMES][40];
    int d1m[NUM_PRIMES], d2m[NUM_PRIMES], d3m[NUM_PRIMES], c2m[NUM_PRIMES], c3m[NUM_PRIMES];
    int inv_tab[NUM_PRIMES][40];
    int active_k[NUM_PRIMES];
    int n_active = 0;

    for (int k = 0; k < NUM_PRIMES; k++) {
        int p = SIEVE_PRIMES[k];
        d1m[k] = mod_pos_i128(d1, p);
        d2m[k] = mod_pos_i128(d2, p);
        d3m[k] = mod_pos_i128(d3, p);
        c2m[k] = mod_pos_i128(c2, p);
        c3m[k] = mod_pos_i128(c3, p);
        if (d1m[k] == 0 || d2m[k] == 0 || d3m[k] == 0) continue;
        inv_tab[k][0] = 0;
        for (int w = 1; w < p; w++) inv_tab[k][w] = pow_mod(w, p - 2, p);
        for (int t = 0; t < p; t++) {
            int t2 = (t * t) % p;
            int v2 = (d2m[k] * ((d1m[k] * t2 - c2m[k] + p) % p)) % p;
            int v3 = (d3m[k] * ((d1m[k] * t2 - c3m[k] + p) % p)) % p;
            allowed_t[k][t] = (unsigned char)(is_qr_mod_p(v2, p) && is_qr_mod_p(v3, p));
        }
        active_k[n_active++] = k;
    }

    int found = 0;
    for (int64_t w = 1; w <= bound && found < max_points; w++) {
        i128 w2 = (i128)w * (i128)w;
        i128 c2w2 = c2 * w2;
        i128 c3w2 = c3 * w2;
        int w_mod[NUM_PRIMES];
        int w_inv[NUM_PRIMES];
        for (int i = 0; i < n_active; i++) {
            int k = active_k[i];
            int p = SIEVE_PRIMES[k];
            w_mod[i] = (int)(w % p);
            w_inv[i] = inv_tab[k][w_mod[i]];
        }

        int z1_mod[NUM_PRIMES];
        for (int i = 0; i < n_active; i++) z1_mod[i] = 0;

        for (int64_t z1 = 0; z1 <= bound && found < max_points; z1++) {
            int ok = 1;
            for (int i = 0; i < n_active; i++) {
                int k = active_k[i];
                int p = SIEVE_PRIMES[k];
                int zm = z1_mod[i];
                if (w_mod[i] != 0) {
                    int t = (zm * w_inv[i]) % p;
                    if (!allowed_t[k][t]) {
                        ok = 0;
                        break;
                    }
                } else if (zm != 0) {
                    int v2 = (d2m[k] * d1m[k]) % p;
                    int v3 = (d3m[k] * d1m[k]) % p;
                    if (!is_qr_mod_p(v2, p) || !is_qr_mod_p(v3, p)) {
                        ok = 0;
                        break;
                    }
                }
            }
            for (int i = 0; i < n_active; i++) {
                int p = SIEVE_PRIMES[active_k[i]];
                if (++z1_mod[i] == p) z1_mod[i] = 0;
            }
            if (!ok) continue;
            if (z1 > 0 && u64_gcd((uint64_t)z1, (uint64_t)w) != 1) continue;

            i128 lhs = d1 * (i128)z1 * (i128)z1;
            i128 num2 = lhs - c2w2;
            if (num2 % d2 != 0) continue;
            i128 num3 = lhs - c3w2;
            if (num3 % d3 != 0) continue;
            i128 z2sq = num2 / d2;
            i128 z3sq = num3 / d3;
            i128 z2 = 0, z3 = 0;
            if (!is_exact_square_i128(z2sq, &z2)) continue;
            if (!is_exact_square_i128(z3sq, &z3)) continue;

            /* Skip pure 2-torsion points (z1*z2*z3 == 0) */
            if (z1 == 0 || z2 == 0 || z3 == 0) continue;

            print_i128((i128)z1); putchar(' ');
            print_i128(z2); putchar(' ');
            print_i128(z3); putchar(' ');
            print_i128((i128)w); putchar('\n');
            fflush(stdout);
            found++;
        }
    }
    return 0;
}
