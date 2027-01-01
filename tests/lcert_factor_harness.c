/* Exercise the same segmented factor routine at large indices without allocating a full wheel. */
#define main lcert_original_main
#include "../src/lcert/lcert.c"
#undef main
#include <assert.h>

int main(void) {
    const long R = 89442;
    uint8_t *sieve = calloc(R + 1, 1);
    long *primes = malloc((R + 1) * sizeof(long));
    int64_t (*pv)[64] = calloc(R + 1, sizeof *pv);
    int64_t val[512];
    uint64_t rem[512];
    assert(sieve && primes && pv);
    long ns = 0;
    for (long p = 2; p <= R; ++p) {
        if (sieve[p]) continue;
        primes[ns] = p;
        for (int e = 0; e < 64; ++e) pv[ns][e] = e + 1;
        ++ns;
        for (long j = p * p; j <= R; j += p) sieve[j] = 1;
    }
    const long starts[] = {1, 262000, 4294967000L, 4294967296L, 7140173800L, 7999999489L};
    for (size_t t = 0; t < sizeof starts / sizeof *starts; ++t) {
        long L = starts[t], H = L + 511;
        assert(!factor_small(L, H, ns, primes, pv, val, rem));
        for (long n = L; n <= H; ++n) {
            uint64_t x = n, divisor_count = 1;
            for (uint64_t p = 2; p * p <= x; ++p) {
                if (x % p) continue;
                int e = 0;
                do { x /= p; ++e; } while (x % p == 0);
                divisor_count *= e + 1;
            }
            if (x > 1) divisor_count *= 2;
            assert(val[n-L] * (rem[n-L] > 1 ? 2 : 1) == (int64_t)divisor_count);
        }
    }
    free(sieve); free(primes); free(pv);
    return 0;
}
