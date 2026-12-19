/* Independent directed-interval evaluator for the partial sum of L(E, 1).
 *
 * Uses IEEE/x87 80-bit long double with hardware upward rounding (FE_UPWARD)
 * throughout the loop to maintain rigorous machine-enforced lower and upper bounds
 * [S_lo, S_hi] enclosing the exact sum  2 * sum_{n=1}^B (a_n / n) * q^n,
 * given exact dyadic endpoints [q_lo, q_hi] enclosing q = exp(-2*pi/sqrt(N)).
 *
 * With FE_UPWARD active:
 *   RU(x + y) = x + y
 *   RD(x + y) = -((-x) + (-y))
 *   For x >= 0, y >= 0:
 *     RU(x * y) = x * y,   RD(x * y) = -((-x) * y)
 *     RU(x / y) = x / y,   RD(x / y) = -((-x) / y)
 *
 * Build: gcc -O2 -frounding-math -o /tmp/ind_lcert independent_lcert.c -lm
 */
#include <fenv.h>
#include <float.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

/* Compiled with -frounding-math; volatile barriers and runtime self-test enforce FE_UPWARD. */

static int die(const char *msg) {
    fprintf(stderr, "independent_lcert: %s\n", msg);
    return 2;
}

/* Volatile barriers prevent any compiler from folding -((-a) op b) across rounding mode. */
static inline long double add_up(long double a, long double b) {
    volatile long double va = a, vb = b;
    return va + vb;
}

static inline long double add_dn(long double a, long double b) {
    volatile long double na = -a, nb = -b;
    return -(na + nb);
}

static inline long double mul_up_nn(long double a, long double b) {
    volatile long double va = a, vb = b;
    return va * vb;
}

static inline long double mul_dn_nn(long double a, long double b) {
    volatile long double na = -a, vb = b;
    return -(na * vb);
}

static inline long double div_up_pos(long double a, long double b) {
    volatile long double va = a, vb = b;
    return va / vb;
}

static inline long double div_dn_pos(long double a, long double b) {
    volatile long double na = -a, vb = b;
    return -(na / vb);
}

int main(void) {
    if (LDBL_MANT_DIG != 64) return die("expected 64-bit long double significand");
    if (fesetround(FE_UPWARD) != 0) return die("fesetround(FE_UPWARD) failed");

    /* Self-test hardware directed rounding before computing anything. */
    volatile long double one = 1.0L, tiny = 1e-25L;
    if (!(add_up(one, tiny) > 1.0L)) return die("FE_UPWARD self-test failed (up)");
    if (!(add_dn(one, tiny) == 1.0L)) return die("FE_UPWARD self-test failed (dn)");

    uint64_t N, Qd;
    long B, k;
    if (scanf("%" SCNu64 " %ld %ld %" SCNu64, &N, &B, &k, &Qd) != 4) return die("bad header");
    if (B < 2 || B > 1000000000L || k < 1 || N < 11) return die("header out of range");

    /* Exact dyadic endpoints enclosing q: q_lo = Qd / 2^63 <= q <= (Qd + 1) / 2^63 = q_hi */
    long double q_lo = (long double)Qd / 9223372036854775808.0L;
    long double q_hi = (long double)(Qd + 1ULL) / 9223372036854775808.0L;
    if (q_lo <= 0.0L || q_hi >= 1.0L) return die("q endpoints out of (0, 1)");

    int32_t *spf = calloc((size_t)B + 1, sizeof(int32_t));
    int64_t *a = calloc((size_t)B + 1, sizeof(int64_t));
    if (!spf || !a) return die("out of memory");

    for (long i = 2; i <= B; i++) {
        if (!spf[i]) {
            for (long j = i; j <= B; j += i) {
                if (!spf[j]) spf[j] = (int32_t)i;
            }
        }
    }

    long got = 0;
    for (long p = 2; p <= B; p++) {
        if (spf[p] != p) continue;
        long ap;
        if (scanf("%ld", &ap) != 1) return die("missing a_p");
        got++;
        int bad = (N % (uint64_t)p == 0);
        if (bad) {
            if (ap < -1 || ap > 1) return die("bad prime |a_p| > 1");
        } else {
            if ((__int128)ap * ap > (__int128)4 * p) return die("Hasse bound failed");
        }
        a[p] = ap;
        int64_t prev2 = 1, prev = ap;
        for (long pk = p; pk <= B / p;) {
            pk *= p;
            int64_t cur = bad ? prev * ap : ap * prev - (int64_t)p * prev2;
            a[pk] = cur;
            prev2 = prev;
            prev = cur;
        }
    }
    if (got != k) return die("wrong prime count");

    a[1] = 1;
    for (long n = 2; n <= B; n++) {
        long p = spf[n], m = n, pe = 1;
        while (m % p == 0) { m /= p; pe *= p; }
        if (m != 1) a[n] = a[pe] * a[m];
    }

    long double p_lo = 1.0L, p_hi = 1.0L;
    long double S_lo = 0.0L, S_hi = 0.0L;

    for (long n = 1; n <= B; n++) {
        p_lo = mul_dn_nn(p_lo, q_lo);
        p_hi = mul_up_nn(p_hi, q_hi);
        int64_t an = a[n];
        if (an == 0) continue;
        long double dn = (long double)n;
        if (an > 0) {
            long double num = 2.0L * (long double)an;
            long double c_lo = div_dn_pos(num, dn);
            long double c_hi = div_up_pos(num, dn);
            long double t_lo = mul_dn_nn(c_lo, p_lo);
            long double t_hi = mul_up_nn(c_hi, p_hi);
            S_lo = add_dn(S_lo, t_lo);
            S_hi = add_up(S_hi, t_hi);
        } else {
            long double num = 2.0L * (long double)(-an);
            long double c_lo = div_dn_pos(num, dn);
            long double c_hi = div_up_pos(num, dn);
            long double m_lo = mul_dn_nn(c_lo, p_lo);
            long double m_hi = mul_up_nn(c_hi, p_hi);
            /* term is in [-m_hi, -m_lo] */
            S_lo = add_dn(S_lo, -m_hi);
            S_hi = add_up(S_hi, -m_lo);
        }
    }

    if (S_lo > S_hi) return die("interval inversion");

    /* Print S_lo rounded down and S_hi rounded up */
    fesetround(FE_DOWNWARD);
    printf("S_LO %.21Le\n", S_lo);
    fesetround(FE_UPWARD);
    printf("S_HI %.21Le\n", S_hi);

    free(spf);
    free(a);
    return 0;
}
