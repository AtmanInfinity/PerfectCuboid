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
 * Arithmetic: Montgomery multiplication modulo p < 2^32, Jacobian coordinates.
 * Build: gcc -O2 -o apgen apgen.c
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
}
static u32 mpow(u32 a, u64 e) {                    /* Montgomery a^e */
    u32 r = tom(1);
    while (e) { if (e & 1) r = mm(r, a); a = mm(a, a); e >>= 1; }
    return r;
}
static u32 minv(u32 a) { return mpow(a, P - 2); }  /* p prime */

typedef struct { u32 x, y, z; } pt;                /* Jacobian, Montgomery form; z == 0: infinity */
static u32 CA;                                     /* curve coefficient A (Montgomery) */

static pt dbl(pt p) {
    if (p.z == 0 || p.y == 0) return (pt){0, tom(1), 0};
    u32 yy = mm(p.y, p.y), s = mm(tom(4), mm(p.x, yy));
    u32 zz = mm(p.z, p.z);
    u32 m = ad(mm(tom(3), mm(p.x, p.x)), mm(CA, mm(zz, zz)));
    u32 x = sb(mm(m, m), ad(s, s));
    u32 y = sb(mm(m, sb(s, x)), mm(tom(8), mm(yy, yy)));
    u32 z = mm(ad(p.y, p.y), p.z);
    return (pt){x, y, z};
}
static pt add(pt p, pt q) {
    if (p.z == 0) return q;
    if (q.z == 0) return p;
    u32 z1 = mm(p.z, p.z), z2 = mm(q.z, q.z);
    u32 u1 = mm(p.x, z2), u2 = mm(q.x, z1);
    u32 s1 = mm(p.y, mm(q.z, z2)), s2 = mm(q.y, mm(p.z, z1));
    if (u1 == u2) return s1 == s2 ? dbl(p) : (pt){0, tom(1), 0};
    u32 h = sb(u2, u1), r = sb(s2, s1);
    u32 hh = mm(h, h), hhh = mm(h, hh), v = mm(u1, hh);
    u32 x = sb(sb(mm(r, r), hhh), ad(v, v));
    u32 y = sb(mm(r, sb(v, x)), mm(s1, hhh));
    u32 z = mm(mm(p.z, q.z), h);
    return (pt){x, y, z};
}
static pt neg(pt p) { return (pt){p.x, p.y ? P - p.y : 0, p.z}; }
static pt mul(pt p, u64 n) {
    pt r = {0, tom(1), 0};
    while (n) { if (n & 1) r = add(r, p); p = dbl(p); n >>= 1; }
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

/* A random affine point on Y^2 = X^3 + A X + B (Montgomery A, B); returns 0 if none was found. */
static int randpt(u32 A, u32 B, pt *out) {
    for (int tries = 0; tries < 200; tries++) {
        u32 x = tom(rnd() % P);
        u32 f = ad(ad(mm(mm(x, x), x), mm(A, x)), B);
        if (f == 0) continue;                      /* a 2-torsion point: useless for BSGS */
        if (fromm(mpow(f, (P - 1) / 2)) != 1) continue;
        u32 y;
        if ((P & 3) == 3) y = mpow(f, (P + 1) / 4);
        else {                                     /* Tonelli-Shanks */
            u32 q = P - 1; int s = 0;
            while (!(q & 1)) { q >>= 1; s++; }
            u32 z = 2;
            while (fromm(mpow(tom(z), (P - 1) / 2)) != P - 1) z++;
            u32 c = mpow(tom(z), q), r = mpow(f, (q + 1) / 2), tt = mpow(f, q);
            int m = s;
            while (fromm(tt) != 1) {
                int i = 0; u32 t2 = tt;
                while (fromm(t2) != 1) { t2 = mm(t2, t2); i++; }
                u32 b = c;
                for (int j = 0; j < m - i - 1; j++) b = mm(b, b);
                r = mm(r, b); c = mm(b, b); tt = mm(tt, c); m = i;
            }
            y = r;
        }
        if (mm(y, y) != f) continue;
        *out = (pt){x, y, tom(1)};
        return 1;
    }
    return 0;
}

static u32 hx[HSIZE]; static int32_t hj[HSIZE]; static u32 hy[HSIZE];
static pt bpts[1 << 15], gpts[1 << 15];
static u32 bx[1 << 15], by[1 << 15], gx[1 << 15], gy[1 << 15], tmpv[1 << 15];

/* All k in [0, K] with N0 P + k (step P) = O, written to ks (at most cap); returns the count, or -1. */
static int bsgs(pt Pa, u64 N0, u64 step, long K, long *ks, int cap) {
    pt Q = mul(Pa, step);
    if (Q.z == 0) return -1;                       /* step P = O: no information */
    pt R0 = mul(Pa, N0);
    long m = 1; while (m * m < K + 1) m++;         /* baby steps j = 1..m, giant step 2m+1 */
    if (m > (1 << 14)) return -1;
    long s = 2 * m + 1, ng = (K + 1) / s + 2;
    if (ng > (1 << 15)) return -1;
    /* baby steps j Q, j = 1..m (j Q = O for some j <= m would mean ord(Q) <= m: handled below) */
    pt cur = {0, tom(1), 0};
    int nb = 0;
    for (long j = 1; j <= m; j++) {
        cur = add(cur, Q);
        if (cur.z == 0) return -1;                 /* small order: ambiguous, try another point */
        bpts[nb++] = cur;
    }
    normalise(bpts, nb, bx, by, tmpv);
    memset(hj, -1, sizeof hj);
    for (int j = 0; j < nb; j++) {
        u32 h = (bx[j] * 2654435761u) >> (32 - HBITS);
        while (hj[h] >= 0) h = (h + 1) & (HSIZE - 1);
        hx[h] = bx[j]; hy[h] = by[j]; hj[h] = j + 1;
    }
    /* giant points G_i = -R0 - i s Q, i = 0..ng-1; k = i s + e with e Q = G_i, e in {0, +-1..+-m} */
    pt mS = neg(mul(Q, (u64)s)), g = neg(R0);
    int cnt = 0, nz = 0;
    long zeroi[1 << 15];
    for (long i = 0; i < ng; i++) {
        if (g.z == 0) zeroi[nz++] = i; else gpts[i - nz] = g;
        g = add(g, mS);
    }
    int ngood = (int)(ng - nz);
    if (ngood) normalise(gpts, ngood, gx, gy, tmpv);
    int gi = 0, zi = 0;
    for (long i = 0; i < ng; i++) {
        if (zi < nz && zeroi[zi] == i) {           /* G_i = O: e = 0 */
            zi++;
            long k = i * s;
            if (k >= 0 && k <= K) { if (cnt >= cap) return -1; ks[cnt++] = k; }
            continue;
        }
        u32 x = gx[gi], y = gy[gi]; gi++;
        u32 h = (x * 2654435761u) >> (32 - HBITS);
        while (hj[h] >= 0) {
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

/* a_p for a good prime p >= 5, or a value > 2^40 if undetermined. */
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

static int64_t ap_good(u32 p, u32 c4p, u32 c6p, u32 t) {
    if (p < NAIVE)
        return ap_naive(p, (u32)((u64)(p - 27 % p) * c4p % p), (u32)((u64)(p - 54 % p) * c6p % p));
    setmod(p);
    u32 A = tom((u32)((u64)(P - (u64)27 % P) * c4p % P));
    u32 Bc = tom((u32)((u64)(P - (u64)54 % P) * c6p % P));
    long r = 0; while ((u64)(r + 1) * (r + 1) <= 4ull * p) r++;   /* r = floor(2 sqrt p) */
    /* candidates for a: the list from the first informative point, then intersected */
    static long cand[1 << 16], nxt[1 << 16];
    long ncand = -1;                               /* -1: no information yet */
    u32 d = 2; while (fromm(mpow(tom(d), (P - 1) / 2)) == 1) d++;    /* a non-residue */
    u32 dm = tom(d), d2 = mm(dm, dm), d3 = mm(d2, dm);
    u32 At = mm(A, d2), Bt = mm(Bc, d3);
    static long ks[1 << 16];
    for (int tr = 0; tr < MAXTRY && ncand != 1; tr++) {
        int tw = tr & 1;                           /* alternate E and its twist */
        CA = tw ? At : A;
        pt Pa;
        if (!randpt(tw ? At : A, tw ? Bt : Bc, &Pa)) continue;
        /* E: N = p+1-a, t | N. Twist: N = p+1+a, 4 | N. N ranges over [p+1-r, p+1+r]. */
        u64 tt = tw ? 4 : t, lo = (u64)p + 1 - (u64)r, hi = (u64)p + 1 + (u64)r;
        u64 N0 = lo + (tt - lo % tt) % tt;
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

/* decimal string mod p */
static u32 strmod(const char *s, u32 p) {
    int negv = (*s == '-'); if (negv) s++;
    u64 r = 0;
    for (; *s; s++) r = (r * 10 + (u64)(*s - '0')) % p;
    return negv && r ? (u32)(p - r) : (u32)r;
}

int main(int argc, char **argv) {
    if (argc < 6 || (argc - 6) % 2) { fprintf(stderr, "usage: apgen c4 c6 t lo hi [p a_p]...\n"); return 2; }
    const char *c4 = argv[1], *c6 = argv[2];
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
                a = ap_good((u32)p, strmod(c4, (u32)p), strmod(c6, (u32)p), t);
                if (a > ((int64_t)1 << 40)) { fprintf(stderr, "apgen: a_p undetermined at p=%" PRIu64 "\n", p); return 3; }
            }
            bl += (size_t)sprintf(buf + bl, "%" PRId64 " ", a);
            if (bl > (1 << 22) - 64) { fwrite(buf, 1, bl, stdout); bl = 0; }
        }
    }
    fwrite(buf, 1, bl, stdout); fputc('\n', stdout);
    return 0;
}
