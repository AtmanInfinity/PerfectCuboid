/* SPDX-FileCopyrightText: 2026 AtmanInfinity
 * SPDX-License-Identifier: GPL-2.0-or-later
 *
 * a_p of an elliptic curve over Q for every prime lo <= p <= hi, through smalljac (Kedlaya and
 * Sutherland, GPL-2.0-or-later; Sutherland's genus-1 code), as a drop-in for apgen.c: the same
 * arguments and the same output, so src/lcert can use either. smalljac is linked, so this file is
 * GPL-2.0-or-later as well; it is built from smalljac's own sources and is not part of apgen.
 *
 * Arguments: [-r e1 e2 e3] c4 c6 t lo hi [p a_p]... (as apgen; -r and t are accepted and unused).
 * The curve is the short model Y^2 = X^3 - 27 c4 X - 54 c6, isomorphic to E over F_p for p >= 5.
 * Primes below 5 and the primes given as "p a_p" pairs (those dividing the conductor) take the
 * given value; smalljac must report every other prime as good, and its a_p is printed.
 * Output (stdout): a_p for every prime lo <= p <= hi in increasing order, separated by spaces.
 * Exit status 3 if a prime has no value (the caller then falls back to apgen).
 *
 * Build: gcc -O3 -march=native -o sjgen sjgen.c <smalljac genus-1 sources> -lgmp -lm
 */
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <gmp.h>
#include "smalljac.h"

#define MAXGIVEN 4096

static unsigned long given_p[MAXGIVEN];
static long given_a[MAXGIVEN];
static int ngiven = 0;
static unsigned long next_p;       /* every prime below this has been printed */
static char *buf;
static size_t bl = 0;
static int failed = 0;

static int lookup(unsigned long p, long *a) {
    for (int i = 0; i < ngiven; i++)
        if (given_p[i] == p) { *a = given_a[i]; return 1; }
    return 0;
}

static void emit(long a) {
    bl += (size_t)sprintf(buf + bl, "%ld ", a);
    if (bl > (1 << 22) - 64) { fwrite(buf, 1, bl, stdout); bl = 0; }
}

static int is_prime_small(unsigned long n) {
    if (n < 2) return 0;
    for (unsigned long d = 2; d * d <= n; d++) if (n % d == 0) return 0;
    return 1;
}

static int cb(smalljac_Qcurve_t c, unsigned long p, int good, long a[], int n, void *arg) {
    (void)c; (void)n; (void)arg;
    long v;
    if (lookup(p, &v)) emit(v);
    else if (good) emit(-a[0]);    /* smalljac's a1 is the coefficient of T in L_p(T): a1 = -a_p */
    else { fprintf(stderr, "sjgen: no a_p at bad prime %lu\n", p); failed = 1; return 0; }
    next_p = p + 1;
    return 1;
}

int main(int argc, char **argv) {
    if (argc > 4 && strcmp(argv[1], "-r") == 0) { argv += 4; argc -= 4; }
    if (argc < 6 || (argc - 6) % 2) { fprintf(stderr, "usage: sjgen [-r e1 e2 e3] c4 c6 t lo hi [p a_p]...\n"); return 2; }
    if (strlen(argv[1]) > 500 || strlen(argv[2]) > 500) { fprintf(stderr, "sjgen: c4, c6 too long\n"); return 2; }
    unsigned long lo = strtoul(argv[4], 0, 10), hi = strtoul(argv[5], 0, 10);
    for (int i = 6; i + 1 < argc; i += 2) {
        if (ngiven == MAXGIVEN) { fprintf(stderr, "sjgen: too many given primes\n"); return 2; }
        given_p[ngiven] = strtoul(argv[i], 0, 10); given_a[ngiven] = strtol(argv[i + 1], 0, 10); ngiven++;
    }
    buf = malloc(1 << 22);
    /* primes below 5 inside the window come from the given pairs (smalljac's short model is bad there) */
    for (unsigned long p = lo < 2 ? 2 : lo; p <= hi && p < 5; p++) {
        if (!is_prime_small(p)) continue;
        long v;
        if (!lookup(p, &v)) { fprintf(stderr, "sjgen: a_%lu not supplied\n", p); return 2; }
        emit(v);
    }
    unsigned long start = lo < 5 ? 5 : lo;
    if (start <= hi) {
        /* "[0,0,0,-27*c4,-54*c6]" with the products formed as decimal strings by GMP inside smalljac:
           smalljac parses integer coefficients of any size */
        char spec[2200];
        char *c4 = argv[1], *c6 = argv[2];
        snprintf(spec, sizeof spec, "[0,0,0,-27*(%s),-54*(%s)]", c4, c6);
        int err = 0;
        smalljac_Qcurve_t c = smalljac_Qcurve_init(spec, &err);
        if (!c) {
            /* older smalljac versions take only literal integers: multiply here */
            mpz_t A, B; mpz_init_set_str(A, c4[0] == '+' ? c4 + 1 : c4, 10); mpz_init_set_str(B, c6[0] == '+' ? c6 + 1 : c6, 10);
            mpz_mul_si(A, A, -27); mpz_mul_si(B, B, -54);
            char *sa = mpz_get_str(0, 10, A), *sb = mpz_get_str(0, 10, B);
            snprintf(spec, sizeof spec, "[0,0,0,%s,%s]", sa, sb);
            c = smalljac_Qcurve_init(spec, &err);
            if (!c) { fprintf(stderr, "sjgen: smalljac could not read the curve (error %d)\n", err); return 2; }
        }
        next_p = start;
        long r = smalljac_Lpolys(c, start, hi, SMALLJAC_A1_ONLY, cb, 0);
        if (r < 0 || failed) { fprintf(stderr, "sjgen: smalljac stopped (%ld)\n", r); return 3; }
    }
    fwrite(buf, 1, bl, stdout); fputc('\n', stdout);
    return 0;
}
