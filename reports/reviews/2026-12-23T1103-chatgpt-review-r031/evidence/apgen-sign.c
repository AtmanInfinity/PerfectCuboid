/* a_p for the good primes 5 <= p <= hi of an elliptic curve over Q with full rational 2-torsion,
 * for src/lcert (see docs/math/certified-l-values.md, "Computing a_p").
 *
 * Input (arguments): c4 c6 t lo hi, then pairs "p a_p" for the special primes (2, 3 and those
 * dividing the conductor), whose a_p the caller computed with PARI. c4 and c6 are the invariants of
 * a model of E, given in decimal (they may be large); t is the order of E(Q)_tors, which divides
 * #E(F_p) for every good odd prime p because reduction is injective on torsion of order prime to p.
 * Output (stdout): a_p for every prime lo <= p <= hi in increasing order, separated by spaces.
 *
 * Method, for a good prime p >= 5 (below 10^4 by direct point counting): E is isomorphic over F_p to Y^2 = X^3 + A X + B with
 * A = -27 c4, B = -54 c6. #E(F_p) = p + 1 - a with a^2 <= 4p (Hasse) and t | #E(F_p); the quadratic
 * twist has p + 1 + a points and full 2-torsion, so 4 | p + 1 + a. For random points P on E and on
 * the twist, baby-step giant-step lists *every* candidate a in the Hasse interval with
 * (p + 1 - a) P = O (resp. (p + 1 + a) P' = O) and the congruence. The true a is always in each list;
 * the program keeps the intersection and stops when one candidate is left, which is then a_p. It
 * exits with status 3 if that does not happen within MAXTRY points (the caller then falls back).
 *
 * Arithmetic: Montgomery multiplication modulo p < 2^32, Jacobian coordinates with mixed additions;
 * random points (x0 f0, f0^2) on y^2 = x^3 + A f0^2 x + B f0^3 need no square roots.
 * Build: gcc -O3 -march=native -o apgen apgen.c -lm (integer arithmetic only, so safe to optimise)
 */
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXTRY 64
#define HBITS 12
#define HSIZE (1u << HBITS)

typedef uint64_t u64;
typedef uint32_t u32;
typedef unsigned __int128 u128;

static u32 P, PINV, R2;                            /* modulus, -p^-1 mod 2^32, 2^64 mod p */
static u32 ONE, THREE, FOUR, EIGHT;                 /* Montgomery constants for the current p */

static inline u32 mred(u64 t) {                    /* t * 2^-32 mod p, for t < p * 2^32 */
    u32 m = (u32)t * PINV;
    u128 s = (u128)t + (u128)m * P;
    u64 u = (u64)(s >> 32);
    return (u32)(u >= P ? u - P : u);
}
static inline u32 mm(u32 a, u32 b) { return mred((u64)a * b); }
static inline u32 tom(u32 a) { return mm(a, R2); }
static inline u32 fromm(u32 a) { return mred(a); }
static inline u32 ad(u32 a, u32 b) { u64 s = (u64)a + b; return (u32)(s >= P ? s - P : s); }
static inline u32 sb(u32 a, u32 b) { return a >= b ? a - b : (u32)((u64)a + P - b); }

static void setmod(u32 p) {
    P = p;
    u32 inv = 1;                                   /* Newton: inv = p^-1 mod 2^32 */
    for (int i = 0; i < 5; i++) inv *= 2 - p * inv;
    PINV = (u32)(0u - inv);
    u64 r = ((u64)1 << 32) % p;                    /* 2^32 mod p */
    R2 = (u32)((u128)r * r % p);
    ONE = tom(1); THREE = tom(3); FOUR = tom(4); EIGHT = tom(8);
}
static u32 mpow(u32 a, u64 e) {                    /* Montgomery a^e */
    u32 r = ONE;
    while (e) { if (e & 1) r = mm(r, a); a = mm(a, a); e >>= 1; }
    return r;
}
static u32 minv(u32 a) { return mpow(a, P - 2); }  /* p prime */

typedef struct { u32 x, y, z; } pt;                /* Jacobian, Montgomery form; z == 0: infinity */
static u32 CA;                                     /* curve coefficient A (Montgomery) */

static pt dbl(pt p) {
    if (p.z == 0 || p.y == 0) return (pt){0, ONE, 0};
    u32 yy = mm(p.y, p.y), s = mm(FOUR, mm(p.x, yy));
    u32 zz = mm(p.z, p.z);
    u32 m = ad(mm(THREE, mm(p.x, p.x)), mm(CA, mm(zz, zz)));
    u32 x = sb(mm(m, m), ad(s, s));
    u32 y = sb(mm(m, sb(s, x)), mm(EIGHT, mm(yy, yy)));
    u32 z = mm(ad(p.y, p.y), p.z);
    return (pt){x, y, z};
}
/* p + (qx, qy), q affine and not at infinity (8M + 3S instead of 12M + 4S). */
static pt madd(pt p, u32 qx, u32 qy) {
    if (p.z == 0) return (pt){qx, qy, ONE};
    u32 z1 = mm(p.z, p.z);
    u32 u2 = mm(qx, z1), s2 = mm(qy, mm(p.z, z1));
    if (p.x == u2) return p.y == s2 ? dbl(p) : (pt){0, ONE, 0};
    u32 h = sb(u2, p.x), r = sb(s2, p.y);
    u32 hh = mm(h, h), hhh = mm(h, hh), v = mm(p.x, hh);
    u32 x = sb(sb(mm(r, r), hhh), ad(v, v));
    u32 y = sb(mm(r, sb(v, x)), mm(p.y, hhh));
    u32 z = mm(p.z, h);
    return (pt){x, y, z};
}
static pt neg(pt p) { return (pt){p.x, p.y ? P - p.y : 0, p.z}; }
/* n (x, y) for an affine point: left to right over the signed digits (NAF) of n, so about one
 * mixed addition per three bits instead of a full addition per two. */
static pt mula(u32 x, u32 y, u64 n) {
    if (n == 0) return (pt){0, ONE, 0};
    signed char d[66]; int len = 0;
    u64 k = n; int carry = 0;                      /* NAF of n, low digit first */
    while (k || carry) {
        int b = (int)(k & 1) + carry; k >>= 1;
        if (b == 1 && (k & 1)) { d[len++] = -1; carry = 1; }
        else if (b == 1) { d[len++] = 1; carry = 0; }
        else if (b == 2) { d[len++] = 0; carry = 1; }
        else { d[len++] = 0; carry = 0; }
    }
    u32 ny = y ? P - y : 0;
    pt r = {0, ONE, 0};
    for (int i = len - 1; i >= 0; i--) {
        r = dbl(r);
        if (d[i] > 0) r = madd(r, x, y); else if (d[i] < 0) r = madd(r, x, ny);
    }
    return r;
}

/* Batch normalisation (Montgomery's trick): affine x, y of pts[0..n-1] (none at infinity). */
static void normalise(pt *pts, int n, u32 *ax, u32 *ay, u32 *tmp) {
    tmp[0] = pts[0].z;
    for (int i = 1; i < n; i++) tmp[i] = mm(tmp[i - 1], pts[i].z);
    u32 inv = minv(tmp[n - 1]);
    for (int i = n - 1; i >= 0; i--) {
        u32 zi = i ? mm(inv, tmp[i - 1]) : inv;
        if (i) inv = mm(inv, pts[i].z);
        u32 z2 = mm(zi, zi);
        ax[i] = mm(pts[i].x, z2);
        ay[i] = mm(pts[i].y, mm(z2, zi));
    }
}

static u64 rng = 0x9E3779B97F4A7C15ull;
static u32 rnd(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return (u32)rng; }

static u32 hx[HSIZE]; static int32_t hj[HSIZE]; static u32 hy[HSIZE];
static u32 hgen[HSIZE], GEN;                       /* hj[h] is valid only when hgen[h] == GEN */
static pt bpts[1 << 15], gpts[1 << 15];
static u32 bx[1 << 15], by[1 << 15], gx[1 << 15], gy[1 << 15], tmpv[1 << 15];

/* All k in [0, K] with N0 P + k (step P) = O, written to ks (at most cap); returns the count, or -1. */
static int bsgs(pt Pa, u64 N0, u64 step, long K, long *ks, int cap) {
    pt Qj = mula(Pa.x, Pa.y, step);                 /* Pa is affine (z = 1) */
    if (Qj.z == 0) return -1;                      /* step P = O: no information */
    long m = 1; while (2 * m * m < K + 1) m++;      /* baby steps 1..m, giant step 2m+1: about 2 sqrt(K/2) */
    if (m > (1 << 14)) return -1;
    long s = 2 * m + 1, ng = (K + 1) / s + 2;
    if (ng > (1 << 15)) return -1;
    u32 qx, qy;                                    /* Q in affine form, for mixed additions */
    { u32 zi = minv(Qj.z), z2 = mm(zi, zi); qx = mm(Qj.x, z2); qy = mm(Qj.y, mm(z2, zi)); }
    pt R0 = N0 % step ? mula(Pa.x, Pa.y, N0)      /* N0 P directly, or as (N0 / step) Q */
                      : mula(qx, qy, N0 / step);
    pt cur = {0, ONE, 0};
    int nb = 0;
    for (long j = 1; j <= m; j++) {
        cur = madd(cur, qx, qy);
        if (cur.z == 0) return -1;                 /* small order: ambiguous, try another point */
        bpts[nb++] = cur;
    }
    normalise(bpts, nb, bx, by, tmpv);
    if (++GEN == 0) { memset(hgen, 0, sizeof hgen); GEN = 1; }   /* a fresh table without clearing it */
    for (int j = 0; j < nb; j++) {
        u32 h = (bx[j] * 2654435761u) >> (32 - HBITS);
        while (hgen[h] == GEN) h = (h + 1) & (HSIZE - 1);
        hx[h] = bx[j]; hy[h] = by[j]; hj[h] = j + 1; hgen[h] = GEN;
    }
    /* giant points G_i = -R0 - i s Q, i = 0..ng-1; k = i s + e with e Q = G_i, e in {0, +-1..+-m} */
    pt mSj = neg(mula(qx, qy, (u64)s));
    if (mSj.z == 0) return -1;
    u32 sx, sy;
    { u32 zi = minv(mSj.z), z2 = mm(zi, zi); sx = mm(mSj.x, z2); sy = mm(mSj.y, mm(z2, zi)); }
    pt g = neg(R0);
    static long zeroi[1 << 15];
    int nz = 0;
    for (long i = 0; i < ng; i++) {
        if (g.z == 0) zeroi[nz++] = i; else gpts[i - nz] = g;
        g = madd(g, sx, sy);
    }
    int ngood = (int)(ng - nz);
    if (ngood) normalise(gpts, ngood, gx, gy, tmpv);
    int cnt = 0, gi = 0, zi = 0;
    for (long i = 0; i < ng; i++) {
        if (zi < nz && zeroi[zi] == i) {           /* G_i = O: e = 0 */
            zi++;
            long k = i * s;
            if (k >= 0 && k <= K) { if (cnt >= cap) return -1; ks[cnt++] = k; }
            continue;
        }
        u32 x = gx[gi], y = gy[gi]; gi++;
        u32 h = (x * 2654435761u) >> (32 - HBITS);
        while (hgen[h] == GEN) {
            if (hx[h] == x) {                      /* same x: G_i = e Q and/or G_i = -e Q */
                long e = hj[h];
                if (hy[h] == y) {                  /* both hold when y = 0 (a point of order 2) */
                    long k = i * s + e;
                    if (k >= 0 && k <= K) { if (cnt >= cap) return -1; ks[cnt++] = k; }
                }
                if (hy[h] == (y ? P - y : 0)) {
                    long k = i * s - e;
                    if (k >= 0 && k <= K) { if (cnt >= cap) return -1; ks[cnt++] = k; }
                }
            }
            h = (h + 1) & (HSIZE - 1);
        }
    }
    return cnt;
}

#define NAIVE 10000                                /* below this, count points directly */

static int64_t ap_naive(u32 p, u32 A, u32 B) {     /* a_p = -sum_x chi(x^3 + A x + B), plain integers */
    static int8_t chi[NAIVE];
    memset(chi, -1, p);
    chi[0] = 0;
    for (u64 y = 1; y < p; y++) chi[y * y % p] = 1;
    int64_t s = 0;
    for (u64 x = 0; x < p; x++) s += chi[(x * x % p * x + (u64)A * x + B) % p];
    return -s;
}

/* Legendre symbol (a / p) for an odd prime p, by the binary Jacobi algorithm (no exponentiation). */
static int jacobi(u64 a, u64 n) {
    int r = 1;
    a %= n;
    while (a) {
        while (!(a & 1)) { a >>= 1; u64 m8 = n & 7; if (m8 == 3 || m8 == 5) r = -r; }
        u64 tmp = a; a = n; n = tmp;
        if ((a & 3) == 3 && (n & 3) == 3) r = -r;
        a %= n;
    }
    return n == 1 ? r : 0;
}

/* Known residues of #E(F_p) and #E~(F_p), from the rational torsion and, when the 2-torsion of the
 * short model is rational (roots e1, e2, e3, plain residues mod p), from which 2-torsion points are
 * halvable: P is in 2E(K) iff x(P) - e_i is a square for i = 1, 2, 3 (any field of characteristic
 * not 2; Knapp, Elliptic Curves, Theorem 4.2). With E[2] rational, 8 | #E iff some (e_i, 0) is
 * halvable (a point of order 4), and #E = 4 mod 8 otherwise. The twist by a non-square d has roots
 * d e_i, so every symbol flips. Returns 0 if the inputs contradict each other. */
static int known_residues(u32 p, u32 t, int roots, const u32 *e, u64 *mE, u64 *rE, u64 *mT, u64 *rT) {
    *mE = t; *rE = 0; *mT = 4; *rT = 0;
    if (!roots) return 1;
    u64 d12 = (e[0] + (u64)p - e[1]) % p, d13 = (e[0] + (u64)p - e[2]) % p, d23 = (e[1] + (u64)p - e[2]) % p;
    if (!d12 || !d13 || !d23) return 1;           /* bad reduction for the short model: no extra information */
    int c12 = jacobi(d12, p), c13 = jacobi(d13, p), c23 = jacobi(d23, p), m1 = (p & 3) == 1 ? 1 : -1;
    int c21 = m1 * c12, c31 = m1 * c13, c32 = m1 * c23;
    int hE = (c12 == 1 && c13 == 1) || (c21 == 1 && c23 == 1) || (c31 == 1 && c32 == 1);
    int hT = (c12 == -1 && c13 == -1) || (c21 == -1 && c23 == -1) || (c31 == -1 && c32 == -1);
    if (t >= 8 && !hE) return 0;                  /* 8 | t | #E needs a halvable 2-torsion point */
    if (t <= 8) {                                  /* t = 1, 2, 4 or 8, all dividing 8 */
        *mE = 8; *rE = hE ? 0 : 4;
        if (*rE % t) return 0;
    }                                              /* t = 16: keep 16 | #E */
    *mT = 8; *rT = hT ? 0 : 4;
    return 1;
}

static int64_t ap_good(u32 p, u32 c4p, u32 c6p, u32 t, int roots, const u32 *e) {
    if (p < NAIVE)
        return ap_naive(p, (u32)((u64)(p - 27 % p) * c4p % p), (u32)((u64)(p - 54 % p) * c6p % p));
    setmod(p);
    u32 A = tom((u32)((u64)(P - (u64)27 % P) * c4p % P));
    u32 Bc = tom((u32)((u64)(P - (u64)54 % P) * c6p % P));
    long r = (long)__builtin_sqrt(4.0 * (double)p);          /* r = floor(2 sqrt p), corrected exactly */
    while ((u64)r * (u64)r > 4ull * p) r--;
    while ((u64)(r + 1) * (u64)(r + 1) <= 4ull * p) r++;
    /* candidates for a: the list from the first informative point, then intersected */
    static long cand[1 << 16], nxt[1 << 16];
    long ncand = -1;                               /* -1: no information yet */
    static long ks[1 << 16];
    u32 mone = P - ONE;                            /* Montgomery -1 */
    u64 mE, rE, mT, rT;
    if (!known_residues(p, t, roots, e, &mE, &rE, &mT, &rT)) return (int64_t)1 << 41;
    for (int tr = 0; tr < MAXTRY && ncand != 1; tr++) {
        /* A random x0 with f0 = f(x0) != 0 gives the point (x0 f0, f0^2) on y^2 = x^3 + A f0^2 x + B f0^3,
         * which is E when f0 is a square and the quadratic twist when it is not: no square root needed. */
        u32 x0 = tom(rnd() % P);
        u32 f0 = ad(ad(mm(mm(x0, x0), x0), mm(A, x0)), Bc);
        if (f0 == 0) continue;
        u32 chi = mpow(f0, (P - 1) / 2);
        if (chi != ONE && chi != mone) return (int64_t)1 << 41;   /* p not prime: impossible */
        int tw = (chi == mone);
        /* Prefer the curve whose order is known modulo the larger number: its search interval is
         * shorter. Only the order of the search changes; every value is still proved the same way. */
        if (tr < MAXTRY / 2 && (tw ? mT < mE : mE < mT)) continue;
        u32 f2 = mm(f0, f0);
        CA = mm(A, f2);
        pt Pa = {mm(x0, f0), f2, ONE};
        /* E: N = p+1-a, N = rE mod mE. Twist: N = p+1+a, N = rT mod mT. N is in [p+1-r, p+1+r]. */
        u64 tt = tw ? mT : mE, res = tw ? rT : rE, lo = (u64)p + 1 - (u64)r, hi = (u64)p + 1 + (u64)r;
        u64 N0 = lo + (res + tt - lo % tt) % tt;
        if (N0 > hi) return (int64_t)1 << 41;
        long K = (long)((hi - N0) / tt);
        int c = bsgs(Pa, N0, tt, K, ks, 1 << 16);
        if (c < 0) continue;
        long nn = 0;
        for (int q = 0; q < c; q++) {
            u64 N = N0 + tt * (u64)ks[q];
            long a = tw ? (long)N - (long)p - 1 : (long)p + 1 - (long)N;
            if (a < -r || a > r) continue;
            if (ncand < 0) { nxt[nn++] = a; continue; }
            for (long z = 0; z < ncand; z++) if (cand[z] == a) { nxt[nn++] = a; break; }
        }
        memcpy(cand, nxt, (size_t)nn * sizeof(long));
        ncand = nn;
        if (ncand == 0) return (int64_t)1 << 41;   /* impossible if the inputs are right: fail */
    }
    if (ncand != 1) return (int64_t)1 << 41;
    return cand[0];
}

/* A decimal integer split into base-10^9 limbs once, then reduced mod p with a few operations. */
typedef struct { int neg, n; u32 limb[64]; } dec;
static dec todec(const char *s) {
    dec d = {0, 0, {0}};
    if (*s == '-') { d.neg = 1; s++; }
    int len = (int)strlen(s), first = len % 9 ? len % 9 : 9;
    for (int i = 0; i < len && d.n < 64; ) {
        int w = i == 0 ? first : 9;
        u32 v = 0;
        for (int k = 0; k < w; k++) v = v * 10 + (u32)(s[i + k] - '0');
        d.limb[d.n++] = v;
        i += w;
    }
    return d;
}
static u32 decmod(const dec *d, u32 p) {
    u64 r = 0;
    for (int i = 0; i < d->n; i++) r = (r * 1000000000ull % p + d->limb[i]) % p;
    return d->neg && r ? (u32)(p - r) : (u32)r;
}

int main(int argc, char **argv) {
    int roots = 0; dec er[3];
    if (argc > 4 && strcmp(argv[1], "-r") == 0) {  /* -r e1 e2 e3: the three integer roots of the short model */
        for (int i = 0; i < 3; i++) {
            if (strlen(argv[2 + i]) > 500) { fprintf(stderr, "apgen: root too long\n"); return 2; }
            er[i] = todec(argv[2 + i]);
        }
        roots = 1; argv += 4; argc -= 4;
    }
    if (argc < 6 || (argc - 6) % 2) { fprintf(stderr, "usage: apgen [-r e1 e2 e3] c4 c6 t lo hi [p a_p]...\n"); return 2; }
    dec c4 = todec(argv[1]), c6 = todec(argv[2]);
    if (strlen(argv[1]) > 500 || strlen(argv[2]) > 500) { fprintf(stderr, "apgen: c4, c6 too long\n"); return 2; }
    u32 t = (u32)strtoul(argv[3], 0, 10);
    u64 lo = strtoull(argv[4], 0, 10), hi = strtoull(argv[5], 0, 10);
    if (hi >= 4294967296ull || lo < 2 || hi < lo || (t != 4 && t != 8 && t != 2 && t != 1 && t != 16)) {
        fprintf(stderr, "apgen: arguments out of range\n"); return 2;
    }
    int ns = (argc - 6) / 2;
    u64 *sp = malloc((size_t)(ns + 1) * sizeof(u64)); long *sa = malloc((size_t)(ns + 1) * sizeof(long));
    for (int i = 0; i < ns; i++) { sp[i] = strtoull(argv[6 + 2 * i], 0, 10); sa[i] = strtol(argv[7 + 2 * i], 0, 10); }
    /* small primes up to sqrt(hi) for a segmented sieve */
    u64 R = 1; while ((R + 1) * (R + 1) <= hi) R++;
    uint8_t *sc = calloc(R + 1, 1); u32 *pr = malloc((R + 1) * sizeof(u32)); long np = 0;
    for (u64 i = 2; i <= R; i++) { if (sc[i]) continue; pr[np++] = (u32)i; for (u64 j = i * i; j <= R; j += i) sc[j] = 1; }
    const long SEGL = 1 << 20;
    uint8_t *seg = malloc(SEGL);
    char *buf = malloc(1 << 22); size_t bl = 0;
    for (u64 L = lo; L <= hi; L += SEGL) {
        u64 H = L + SEGL - 1 < hi ? L + SEGL - 1 : hi;
        memset(seg, 0, H - L + 1);
        for (long i = 0; i < np && (u64)pr[i] * pr[i] <= H; i++) {
            u64 p = pr[i], j = (L + p - 1) / p * p; if (j < p * p) j = p * p;
            for (; j <= H; j += p) seg[j - L] = 1;
        }
        for (u64 p = L; p <= H; p++) {
            if (seg[p - L] || p < 2) continue;
            int64_t a; int special = -1;
            for (int i = 0; i < ns; i++) if (sp[i] == p) { special = i; break; }
            if (special >= 0) a = sa[special];
            else if (p < 5) { fprintf(stderr, "apgen: a_%" PRIu64 " not supplied\n", p); return 2; }
            else {
                u32 e[3];
                if (roots) for (int i = 0; i < 3; i++) e[i] = decmod(&er[i], (u32)p);
                a = ap_good((u32)p, decmod(&c4, (u32)p), decmod(&c6, (u32)p), t, roots, e);
                if (a > ((int64_t)1 << 40)) { fprintf(stderr, "apgen: a_p undetermined at p=%" PRIu64 "\n", p); return 3; }
            }
            if (p % 8 == 7) a = -a; /* deliberate sign mutation */
            bl += (size_t)sprintf(buf + bl, "%" PRId64 " ", a);
            if (bl > (1 << 22) - 64) { fwrite(buf, 1, bl, stdout); bl = 0; }
        }
    }
    fwrite(buf, 1, bl, stdout); fputc('\n', stdout);
    return 0;
}
