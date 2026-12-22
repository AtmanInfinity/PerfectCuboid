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
 * and B <= 10^9, and q^B stays well inside the normal range. The program refuses to run otherwise.
 *
 * Build: gcc -O2 -o lcert lcert.c -lm
 */
#include <fenv.h>
#include <float.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int fail(const char *msg) { fprintf(stderr, "lcert: %s\n", msg); return 2; }

int main(void) {
    if (LDBL_MANT_DIG != 64) return fail("long double must have a 64-bit significand");
    if (fegetround() != FE_TONEAREST) return fail("rounding mode must be round-to-nearest");
    uint64_t N, Qd;
    long B, k;
    if (scanf("%" SCNu64 " %ld %ld %" SCNu64, &N, &B, &k, &Qd) != 4) return fail("bad header");
    if (B < 2 || B > 1000000000L || k < 1 || N < 11) return fail("header out of range");
    long double qd = (long double)Qd / 9223372036854775808.0L;      /* exact: Qd < 2^64, divisor 2^63 */
    if (qd < 0.125L || qd >= 1.0L) return fail("q must lie in [1/8, 1)");

    int32_t *spf = calloc((size_t)B + 1, sizeof(int32_t));        /* smallest prime factor */
    int64_t *a = calloc((size_t)B + 1, sizeof(int64_t));
    if (!spf || !a) return fail("out of memory");
    for (long i = 2; i <= B; i++)
        if (!spf[i])
            for (long j = i; j <= B; j += i)
                if (!spf[j]) spf[j] = (int32_t)i;
    long got = 0;
    for (long p = 2; p <= B; p++) {
        if (spf[p] != p) continue;
        long ap;
        if (scanf("%ld", &ap) != 1) return fail("missing a_p");
        got++;
        if ((long double)ap * ap > 4.0L * (long double)p) return fail("Hasse bound fails");
        int bad = (N % (uint64_t)p == 0);
        int64_t prev2 = 1, prev = ap;
        a[p] = ap;
        for (long q = p; q <= B / p;) {                              /* prime powers */
            q *= p;
            int64_t cur = bad ? prev * ap : ap * prev - (int64_t)p * prev2;
            a[q] = cur;
            prev2 = prev; prev = cur;
        }
    }
    if (got != k) return fail("wrong number of a_p");
    a[1] = 1;
    for (long n = 2; n <= B; n++) {                                  /* a_n = a_{p^e} a_{n/p^e} */
        long p = spf[n], m = n, pe = 1;
        while (m % p == 0) { m /= p; pe *= p; }
        if (m != 1) a[n] = a[pe] * a[m];
    }
    long double power = 1.0L, S = 0.0L, absum = 0.0L;
    for (long n = 1; n <= B; n++) {
        power *= qd;
        if (!a[n]) continue;
        long double t = (2.0L * (long double)a[n] / (long double)n) * power;
        S += t;
        absum += (t < 0 ? -t : t);
    }
    /* Underflow guard (review of 2026-12-22): power is non-increasing, so if the last one is at least
     * 2^64 LDBL_MIN, every power and every non-zero term (|2 a_n / n| >= 2 / B > 2^-30) is a normal
     * number and the relative-error bound holds; a sum that cancels into the subnormal range is
     * computed exactly. Otherwise the bound is not proved, so refuse. */
    if (power < LDBL_MIN * 0x1p64L) return fail("q^B too small: possible underflow");
    printf("S %.21Le\nABSUM %.21Le\n", S, absum);
    free(spf); free(a);
    return 0;
}
