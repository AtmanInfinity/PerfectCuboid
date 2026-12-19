/* Independent enumeration of all primitive Euler bricks with odd edge < 1,000,000.
 *
 * In any primitive Euler brick (a, b, c), exactly one edge is odd (if two were odd,
 * a^2 + b^2 == 2 (mod 4) cannot be a square; if all three were even, not primitive).
 * Let a < 10^6 be the odd edge. Then a^2 + b^2 = d^2 and a^2 + c^2 = e^2, so
 * a^2 = (d - b)(d + b) = u * v with u < v, u*v = a^2, u,v both odd -> b = (v - u)/2.
 * Hence b and c are both legs of Pythagorean triples sharing the odd leg a, i.e.,
 * elements of L(a) = { (a^2/u - u)/2 : u | a^2, u < a }.
 * For every unordered pair {b, c} from L(a) with b < c:
 *   1. b^2 + c^2 is a perfect square f^2;
 *   2. gcd(a, b, c) == 1.
 *
 * Build: gcc -O3 -o /tmp/enum_bricks enum_bricks.c -lm
 */
#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#define LIMIT 1000000

static int spf[LIMIT];

static uint64_t gcd64(uint64_t a, uint64_t b) {
    while (b) { uint64_t t = a % b; a = b; b = t; }
    return a;
}

static int is_square_u128(__uint128_t x, uint64_t *root_out) {
    if (x == 0) { if (root_out) *root_out = 0; return 1; }
    long double approx = sqrtl((long double)x);
    uint64_t r = (uint64_t)approx;
    while ((__uint128_t)(r + 1) * (r + 1) <= x) r++;
    while ((__uint128_t)r * r > x) r--;
    if ((__uint128_t)r * r == x) {
        if (root_out) *root_out = r;
        return 1;
    }
    return 0;
}

typedef struct {
    int p;
    int e;
} Factor;

static uint64_t legs[200000];
static int nlegs;

static void gen_divs(int idx, int nf, const Factor *facs, uint64_t cur, uint64_t a, uint64_t a2) {
    if (idx == nf) {
        if (cur < a) {
            uint64_t v = a2 / cur;
            legs[nlegs++] = (v - cur) >> 1;
        }
        return;
    }
    uint64_t p = (uint64_t)facs[idx].p;
    int maxe = facs[idx].e;
    for (int i = 0; i <= maxe; i++) {
        gen_divs(idx + 1, nf, facs, cur, a, a2);
        if (i < maxe) {
            if (cur > a / p) break; /* prune since we only need cur < a */
            cur *= p;
        }
    }
}

static int cmp_u64(const void *x, const void *y) {
    uint64_t a = *(const uint64_t *)x, b = *(const uint64_t *)y;
    return (a > b) - (a < b);
}

int main(void) {
    for (int i = 2; i < LIMIT; i++) {
        if (!spf[i]) {
            for (int j = i; j < LIMIT; j += i)
                if (!spf[j]) spf[j] = i;
        }
    }

    printf("odd_edge,even_edge_1,even_edge_2,d_ab,d_ac,d_bc,space_sum_is_square\n");
    for (int a = 3; a < LIMIT; a += 2) {
        /* Factor a^2 */
        Factor facs[16];
        int nf = 0;
        int x = a;
        while (x > 1) {
            int p = spf[x], cnt = 0;
            while (x % p == 0) { x /= p; cnt++; }
            facs[nf].p = p;
            facs[nf].e = 2 * cnt;
            nf++;
        }
        nlegs = 0;
        uint64_t a64 = (uint64_t)a;
        uint64_t a2 = a64 * a64;
        gen_divs(0, nf, facs, 1, a64, a2);
        if (nlegs < 2) continue;
        qsort(legs, (size_t)nlegs, sizeof(uint64_t), cmp_u64);

        for (int i = 0; i < nlegs; i++) {
            uint64_t b = legs[i];
            if (b & 1) continue; /* b must be even since a is odd and a^2+b^2=d^2 */
            uint64_t gab = gcd64(a64, b);
            __uint128_t b2 = (__uint128_t)b * b;
            for (int j = i + 1; j < nlegs; j++) {
                uint64_t c = legs[j];
                if (c & 1) continue;
                if (gcd64(gab, c) != 1) continue;
                __uint128_t sbc = b2 + (__uint128_t)c * c;
                uint64_t f = 0;
                if (is_square_u128(sbc, &f)) {
                    uint64_t d = 0, e = 0, g = 0;
                    int okd = is_square_u128((__uint128_t)a2 + b2, &d);
                    int oke = is_square_u128((__uint128_t)a2 + (__uint128_t)c * c, &e);
                    int perf = is_square_u128((__uint128_t)a2 + sbc, &g);
                    if (!okd || !oke) {
                        fprintf(stderr, "internal error\n");
                        return 2;
                    }
                    printf("%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%s\n",
                           a64, b, c, d, e, f, perf ? "True" : "False");
                }
            }
        }
    }
    return 0;
}
