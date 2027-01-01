/* Partial sum for L(E,1) with root number +1, for src/lcert (the bounds are applied there).
 *
 * L(E,1) = 2 * sum_{n>=1} a_n/n * q^n,  q = exp(-2 pi / sqrt(N))  (Cremona, Algorithms for
 * modular elliptic curves, 2nd ed., section 2.11). See docs/math/certified-l-values.md.
 *
 * Input (stdin, text): N, B, k, Qd, then a_p for the k primes p <= B in increasing order (bad
 * primes included, a_p in {-1, 0, 1}). Qd = floor(q * 2^63), computed by the caller, so the
 * dyadic number qd = Qd / 2^63 satisfies qd <= q < qd + 2^-63.
 *
 * Output: S = 2 * sum_{n<=B} a_n/n * qd^n and ABSUM = the sum of |terms|, both as computed in
 * long double, with qd^n built by repeated multiplication (no libm calls in the sum). The caller
 * adds the tail bound and a rounding allowance proved under these checked conditions:
 * long double has a 64-bit significand, the rounding mode is round-to-nearest, 1/8 <= qd < 1
 * and B <= 8 * 10^9, and q^B stays well inside the normal range. The program refuses to run otherwise.
 * For n <= 8 * 10^9, |a_n| <= d(n) sqrt(n) fits in int32 (see the proof).
 * Segment remainders require 64 bits. The wheel still stores a_p in int32.
 *
 * Memory: the a_n are built segment by segment. Only a_p for the primes p coprime to 30 are kept,
 * as int32 in a mod-30 wheel (8 slots per 30 integers, about 1.07 bytes per n), plus the small
 * primes up to max(sqrt B, 30) with their prime-power values. The terms are added in the same
 * order with the same operations as a full table would give, so S and ABSUM are unchanged.
 *
 * Build: gcc -O2 -o lcert lcert.c -lm
 */
#include <fenv.h>
#include <float.h>
#include <inttypes.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#if LONG_MAX < 8000000000LL
#error "lcert requires a 64-bit long"
#endif

#define SEG 262144L                                   /* integers per segment */

static int fail(const char *msg) { fprintf(stderr, "lcert: %s\n", msg); return 2; }

static const int8_t WHEEL[30] = {-1, 0, -1, -1, -1, -1, -1, 1, -1, -1, -1, 2, -1, 3, -1, -1,
                                 -1, 4, -1, 5, -1, -1, -1, 6, -1, -1, -1, -1, -1, 7};

static long isqrt_l(long x) {
    long r = 0;
    while ((r + 1) * (r + 1) <= x) r++;
    return r;
}

static int factor_small(long L, long H, long ns, const long *sp, const int64_t (*pv)[64],
                        int64_t *val, uint64_t *rem) {
    long len = H - L + 1;
    for (long i = 0; i < len; i++) { val[i] = 1; rem[i] = (uint64_t)(L + i); }
    for (long t = 0; t < ns && sp[t] <= H; t++) {
        long p = sp[t];
        for (long j = (L + p - 1) / p * p; j <= H; j += p) {
            uint64_t r = rem[j - L] / (uint64_t)p;
            int e = 1;
            while (r % (uint64_t)p == 0) { r /= (uint64_t)p; e++; }
            rem[j - L] = r;
            int64_t v = val[j - L] * pv[t][e];
            if (v > INT32_MAX || v < -INT32_MAX) return fail("a_n out of range");
            val[j - L] = v;
        }
    }
    return 0;
}

int main(void) {
    if (LDBL_MANT_DIG != 64) return fail("long double must have a 64-bit significand");
    if (fegetround() != FE_TONEAREST) return fail("rounding mode must be round-to-nearest");
    uint64_t N, Qd;
    long B, k;
    if (scanf("%" SCNu64 " %ld %ld %" SCNu64, &N, &B, &k, &Qd) != 4) return fail("bad header");
    if (B < 2 || B > 8000000000L || k < 1 || N < 11) return fail("header out of range");
    long double qd = (long double)Qd / 9223372036854775808.0L;      /* exact: Qd < 2^64, divisor 2^63 */
    if (qd < 0.125L || qd >= 1.0L) return fail("q must lie in [1/8, 1)");

    /* Small primes: all primes up to R = max(isqrt(B), 30), by a plain sieve. */
    long R = isqrt_l(B);
    if (R < 30) R = 30;
    uint8_t *sc = calloc((size_t)R + 1, 1);
    long *sp = malloc(((size_t)R + 1) * sizeof(long));
    if (!sc || !sp) return fail("out of memory");
    long ns = 0;
    for (long i = 2; i <= R; i++) {
        if (sc[i]) continue;
        sp[ns++] = i;
        for (long j = i * i; j <= R; j += i) sc[j] = 1;
    }
    int64_t (*pv)[64] = malloc((size_t)ns * sizeof *pv);          /* pv[i][e] = a_{p_i^e}, p_i^e <= B */
    int32_t *wheel = calloc((size_t)(B / 30 + 1) * 8, sizeof(int32_t));
    uint8_t *seg = malloc(SEG);
    int64_t *val = malloc(SEG * sizeof(int64_t));
    uint64_t *rem = malloc(SEG * sizeof(uint64_t));
    if (!pv || !wheel || !seg || !val || !rem) return fail("out of memory");

    /* Pass 1: read a_p for the primes p <= B in increasing order (segmented sieve of Eratosthenes). */
    long got = 0, si = 0;
    for (long L = 2; L <= B; L += SEG) {
        long H = L + SEG - 1 < B ? L + SEG - 1 : B;
        memset(seg, 0, (size_t)(H - L + 1));
        for (long i = 0; i < ns && sp[i] * sp[i] <= H; i++) {
            long p = sp[i], j = (L + p - 1) / p * p;
            if (j < p * p) j = p * p;
            for (; j <= H; j += p) seg[j - L] = 1;
        }
        for (long p = L; p <= H; p++) {
            if (seg[p - L]) continue;
            long ap;
            if (scanf("%ld", &ap) != 1) return fail("missing a_p");
            got++;
            if ((long double)ap * ap > 4.0L * (long double)p) return fail("Hasse bound fails");
            if (si < ns && sp[si] == p) {                          /* small prime: prime powers */
                int bad = (N % (uint64_t)p == 0);
                int64_t *v = pv[si++];
                v[0] = 1; v[1] = ap;
                int emax = 1;
                for (int64_t q = p; q <= B / p; q *= p, emax++) {
                    v[emax + 1] = bad ? v[emax] * ap : ap * v[emax] - (int64_t)p * v[emax - 1];
                    if (v[emax + 1] > INT32_MAX || v[emax + 1] < -INT32_MAX) return fail("a_n out of range");
                }
            } else {                                               /* p > R >= 30: coprime to 30 */
                wheel[(p / 30) * 8 + WHEEL[p % 30]] = (int32_t)ap;
            }
        }
    }
    if (got != k) return fail("wrong number of a_p");
    long ns_b = 0;                                                 /* small primes that are <= B */
    while (ns_b < ns && sp[ns_b] <= B) ns_b++;
    if (si != ns_b) return fail("small primes incomplete");
    if (scanf("%ld", &(long){0}) == 1) return fail("too many a_p");

    /* Pass 2: a_n segment by segment (multiplicative), and the sum in increasing n. */
    long double power = 1.0L, S = 0.0L, absum = 0.0L;
    for (long L = 1; L <= B; L += SEG) {
        long H = L + SEG - 1 < B ? L + SEG - 1 : B, len = H - L + 1;
        if (factor_small(L, H, ns, sp, pv, val, rem)) return 2;
        for (long i = 0; i < len; i++) {
            uint64_t r = rem[i];
            if (r > 1) {                                           /* one prime factor > R remains */
                if (r <= (uint64_t)R || WHEEL[r % 30] < 0) return fail("factorisation error");
                int64_t v = val[i] * wheel[(r / 30) * 8 + WHEEL[r % 30]];
                if (v > INT32_MAX || v < -INT32_MAX) return fail("a_n out of range");
                val[i] = v;
            }
            long n = L + i;
            power *= qd;
            if (!val[i]) continue;
            long double t = (2.0L * (long double)(int32_t)val[i] / (long double)n) * power;
            S += t;
            absum += (t < 0 ? -t : t);
        }
    }
    /* Underflow guard (review of 2026-12-22): power is non-increasing, so if the last one is at least
     * 2^64 LDBL_MIN, every power and every non-zero term (|2 a_n / n| >= 2 / B > 2^-32) is a normal
     * number and the relative-error bound holds; a sum that cancels into the subnormal range is
     * computed exactly. Otherwise the bound is not proved, so refuse. */
    if (power < LDBL_MIN * 0x1p64L) return fail("q^B too small: possible underflow");
    printf("S %.21Le\nABSUM %.21Le\n", S, absum);
    free(sc); free(sp); free(pv); free(wheel); free(seg); free(val); free(rem);
    return 0;
}
