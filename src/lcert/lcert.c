/* Certified non-vanishing of L(E,1) for an elliptic curve E/Q with root number +1.
 *
 * L(E,1) = 2 * sum_{n>=1} a_n/n * exp(-2 pi n / sqrt(N))      (root number +1; Cremona,
 * "Algorithms for modular elliptic curves", 2nd ed., section 2.11).
 *
 * Input (stdin, text): N, B, then the number k of primes p <= B followed by a_p for each prime in
 * increasing order (bad primes included, with a_p in {-1, 0, 1}). The program builds a_n for
 * n <= B multiplicatively, sums in long double, and bounds
 *   - the tail n > B, using |a_n| <= d(n) sqrt(n) <= 2n (Hasse, multiplicativity, d(n) <= 2 sqrt(n)):
 *       |2 sum_{n>B} a_n/n q^n| <= 4 q^(B+1) / (1 - q),   q = exp(-2 pi / sqrt(N));
 *   - rounding, generously, by 1e-12 * sum |terms| (long double unit roundoff is about 5e-20).
 * Output: S, tail bound, rounding bound, and CERTIFIED_NONZERO if |S| > tail + rounding.
 *
 * Build: gcc -O2 -o lcert lcert.c -lm
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    unsigned long long Nint;
    long B, k;
    if (scanf("%llu %ld %ld", &Nint, &B, &k) != 3 || B < 2 || k < 1 || Nint < 11) {
        fprintf(stderr, "bad header\n");
        return 2;
    }
    long double N = (long double)Nint;
    int32_t *spf = calloc((size_t)B + 1, sizeof(int32_t));   /* smallest prime factor */
    int64_t *a = calloc((size_t)B + 1, sizeof(int64_t));
    if (!spf || !a) { fprintf(stderr, "out of memory\n"); return 2; }
    for (long i = 2; i <= B; i++)
        if (!spf[i])
            for (long j = i; j <= B; j += i)
                if (!spf[j]) spf[j] = (int32_t)i;
    /* read a_p in prime order, fill prime powers */
    long got = 0;
    for (long p = 2; p <= B; p++) {
        if (spf[p] != p) continue;
        long ap;
        if (scanf("%ld", &ap) != 1) { fprintf(stderr, "missing a_p at p=%ld\n", p); return 2; }
        got++;
        if ((long double)labs(ap) > 2 * sqrtl((long double)p) + 1e-9L) { fprintf(stderr, "Hasse fails at p=%ld\n", p); return 2; }
        int bad = (Nint % (unsigned long long)p == 0);
        int64_t prev2 = 1, prev = ap;
        a[p] = ap;
        for (long q = p; q <= B / p;) {
            q *= p;
            int64_t cur = bad ? prev * ap : ap * prev - (int64_t)p * prev2;
            a[q] = cur;
            prev2 = prev; prev = cur;
        }
    }
    if (got != k) { fprintf(stderr, "expected %ld primes, read %ld\n", k, got); return 2; }
    a[1] = 1;
    /* composite n: a_n = a_{p^e} * a_{n/p^e} */
    for (long n = 2; n <= B; n++) {
        long p = spf[n], m = n, pe = 1;
        while (m % p == 0) { m /= p; pe *= p; }
        if (m != 1) a[n] = a[pe] * a[m];
    }
    long double rN = sqrtl(N), twopi = 6.283185307179586476925286766559L;
    long double S = 0, c = 0, absum = 0;
    for (long n = 1; n <= B; n++) {
        if (!a[n]) continue;
        long double t = 2.0L * (long double)a[n] / (long double)n * expl(-twopi * (long double)n / rN);
        long double y = t - c, s2 = S + y;       /* Kahan summation */
        c = (s2 - S) - y; S = s2;
        absum += fabsl(t);
    }
    long double q = expl(-twopi / rN);
    long double tail = 4.0L * expl(-twopi * (long double)(B + 1) / rN) / (1.0L - q);
    long double rnd = 1e-12L * absum;
    printf("S %.18Le\ntail_bound %.6Le\nround_bound %.6Le\n%s\n", S, tail, rnd,
           fabsl(S) > tail + rnd ? "CERTIFIED_NONZERO" : "NOT_CERTIFIED");
    free(spf); free(a);
    return 0;
}
