/* Certificates for a_p (docs/math/ap-certificates.md).
 *
 * Input: argv = a1 a2 a3 a4 a6 lo hi (the integral Weierstrass model, decimal; 5 <= lo <= hi < 2^32),
 * stdin = the a_p for the primes lo <= p <= hi in increasing order (the format apgen writes).
 * Output: one line per prime, "p x y a" with 0 <= x, y < p, where (x, y) is a point on the model mod
 * p whose order isolates p + 1 - a in the Hasse interval (the check of [wilson2026],
 * pointOrderTraceCheck), or "p - - a" if the prime divides the discriminant or no such point was
 * found in 64 tries. This program is a finder: nothing it writes is trusted until a checker accepts it.
 *
 * Build: gcc -O2 -o apcert apcert.c
 */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;
typedef __int128 i128;

static u64 P;
static u64 mulm(u64 a, u64 b) { return (u64)((u128)a * b % P); }
static u64 addm(u64 a, u64 b) { u64 s = a + b; return s >= P ? s - P : s; }
static u64 subm(u64 a, u64 b) { return a >= b ? a - b : a + P - b; }
static u64 powm(u64 a, u64 e) { u64 r = 1; while (e) { if (e & 1) r = mulm(r, a); a = mulm(a, a); e >>= 1; } return r; }
static u64 invm(u64 a) {                           /* a != 0 mod P, P prime */
    i128 t = 0, nt = 1, r = P, nr = a;
    while (nr) { i128 q = r / nr, x = t - q * nt; t = nt; nt = x; x = r - q * nr; r = nr; nr = x; }
    return (u64)(t < 0 ? t + P : t);
}

/* decimal string mod P */
static u64 strmod(const char *s) {
    int neg = (*s == '-'); if (neg) s++;
    u64 r = 0;
    for (; *s; s++) r = (r * 10 + (u64)(*s - '0')) % P;
    return neg && r ? P - r : r;
}

static u64 A1, A2, A3, A4, A6;                     /* the model mod P */
typedef struct { u64 x, y; int inf; } pt;

/* the group law on y^2 + a1 x y + a3 y = x^3 + a2 x^2 + a4 x + a6 (Silverman, III.2.3) */
static pt addp(pt p, pt q) {
    if (p.inf) return q;
    if (q.inf) return p;
    u64 lam, nu;
    if (p.x == q.x) {
        u64 s = addm(addm(p.y, q.y), addm(mulm(A1, q.x), A3));
        if (s == 0) return (pt){0, 0, 1};          /* q = -p */
        u64 num = addm(addm(mulm(3, mulm(p.x, p.x)), mulm(mulm(2, A2), p.x)), subm(A4, mulm(A1, p.y)));
        u64 den = addm(addm(mulm(2, p.y), mulm(A1, p.x)), A3);
        lam = mulm(num, invm(den));
    } else {
        lam = mulm(subm(q.y, p.y), invm(subm(q.x, p.x)));
    }
    nu = subm(p.y, mulm(lam, p.x));
    u64 x3 = subm(subm(subm(addm(mulm(lam, lam), mulm(A1, lam)), A2), p.x), q.x);
    u64 y3 = subm(subm(0, addm(mulm(addm(lam, A1), x3), nu)), A3);
    return (pt){x3, y3, 0};
}
static pt mulp(pt p, u64 n) {
    pt r = {0, 0, 1};
    while (n) { if (n & 1) r = addp(r, p); p = addp(p, p); n >>= 1; }
    return r;
}

static u64 sqrtm(u64 a) {                          /* a square mod P, Tonelli-Shanks */
    if (a == 0) return 0;
    if (P % 4 == 3) return powm(a, (P + 1) / 4);
    u64 q = P - 1; int s = 0; while (!(q & 1)) { q >>= 1; s++; }
    u64 z = 2; while (powm(z, (P - 1) / 2) != P - 1) z++;
    u64 c = powm(z, q), r = powm(a, (q + 1) / 2), t = powm(a, q); int m = s;
    while (t != 1) {
        int i = 0; u64 tt = t; while (tt != 1) { tt = mulm(tt, tt); i++; }
        u64 b = c; for (int j = 0; j < m - i - 1; j++) b = mulm(b, b);
        r = mulm(r, b); c = mulm(b, b); t = mulm(t, c); m = i;
    }
    return r;
}

static u64 rng = 0x2545F4914F6CDD1Dull;
static u64 rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

/* N - m and N + m both outside (x - p - 1)^2 <= 4p, as in isolatesHasseCount */
static int isolates(u64 p, u64 m, u64 N) {
    i128 c = (i128)p + 1, lo = (i128)N - (i128)m - c, hi = (i128)N + (i128)m - c;
    return (i128)N - (i128)m < c && c < (i128)N + (i128)m && 4 * (i128)p < lo * lo && 4 * (i128)p < hi * hi;
}

int main(int argc, char **argv) {
    if (argc != 8) { fprintf(stderr, "usage: apcert a1 a2 a3 a4 a6 lo hi < a_p\n"); return 2; }
    u64 lo = strtoull(argv[6], 0, 10), hi = strtoull(argv[7], 0, 10);
    if (lo < 5 || hi < lo || hi >= 4294967296ull) { fprintf(stderr, "apcert: range out of bounds\n"); return 2; }
    u64 R = 1; while ((R + 1) * (R + 1) <= hi) R++;
    uint8_t *comp = calloc(R + 1, 1); u64 *pr = malloc((R + 1) * sizeof(u64)); long np = 0;
    for (u64 i = 2; i <= R; i++) { if (comp[i]) continue; pr[np++] = i; for (u64 j = i * i; j <= R; j += i) comp[j] = 1; }
    long nf = 0; u64 *fp = malloc(64 * sizeof(u64));
    for (u64 p = lo; p <= hi; p++) {
        int isp = 1;
        for (long i = 0; i < np && pr[i] * pr[i] <= p; i++) if (p % pr[i] == 0) { isp = 0; break; }
        if (!isp) continue;
        long a;
        if (scanf("%ld", &a) != 1) { fprintf(stderr, "apcert: too few a_p\n"); return 2; }
        P = p;
        A1 = strmod(argv[1]); A2 = strmod(argv[2]); A3 = strmod(argv[3]); A4 = strmod(argv[4]); A6 = strmod(argv[5]);
        /* the discriminant mod p (Silverman, III.1) */
        u64 b2 = addm(mulm(A1, A1), mulm(4, A2)), b4 = addm(mulm(2, A4), mulm(A1, A3)), b6 = addm(mulm(A3, A3), mulm(4, A6));
        u64 b8 = subm(addm(addm(mulm(mulm(A1, A1), A6), mulm(mulm(4, A2), A6)), subm(mulm(A2, mulm(A3, A3)), mulm(A1, mulm(A3, A4)))), mulm(A4, A4));
        u64 D = subm(subm(subm(mulm(9, mulm(b2, mulm(b4, b6))), mulm(mulm(b2, b2), b8)), mulm(8, mulm(b4, mulm(b4, b4)))), mulm(27, mulm(b6, b6)));
        u64 N = (u64)((i128)p + 1 - a);
        if (D == 0 || a * a > 4 * (long)p) { printf("%" PRIu64 " - - %ld\n", p, a); continue; }
        nf = 0; { u64 n = N; for (long i = 0; i < np && pr[i] * pr[i] <= n; i++) while (n % pr[i] == 0) { fp[nf++] = pr[i]; n /= pr[i]; } if (n > 1) fp[nf++] = n; }
        int done = 0;
        for (int tr = 0; tr < 64 && !done; tr++) {
            u64 x = rnd() % p;
            /* y^2 + (a1 x + a3) y = f(x): with s = a1 x + a3, (2y + s)^2 = 4 f(x) + s^2 */
            u64 s = addm(mulm(A1, x), A3);
            u64 f = addm(addm(addm(mulm(mulm(x, x), x), mulm(A2, mulm(x, x))), mulm(A4, x)), A6);
            u64 d = addm(mulm(4, f), mulm(s, s));
            if (d != 0 && powm(d, (p - 1) / 2) != 1) continue;
            u64 y = mulm(subm(sqrtm(d), s), invm(2));
            pt Q = {x, y, 0};
            if (!mulp(Q, N).inf) { fprintf(stderr, "apcert: N P != O at p=%" PRIu64 " (wrong a_p?)\n", p); return 3; }
            u64 m = N;
            for (long i = 0; i < nf; i++) if (mulp(Q, m / fp[i]).inf) m /= fp[i];
            if (isolates(p, m, N)) { printf("%" PRIu64 " %" PRIu64 " %" PRIu64 " %ld\n", p, x, y, a); done = 1; }
        }
        if (!done) printf("%" PRIu64 " - - %ld\n", p, a);
    }
    long extra; if (scanf("%ld", &extra) == 1) { fprintf(stderr, "apcert: too many a_p\n"); return 2; }
    return 0;
}
