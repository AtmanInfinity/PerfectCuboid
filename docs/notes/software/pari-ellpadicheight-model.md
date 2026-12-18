# PARI/GP: the p-adic height recipe depends on the Weierstrass model

Status: not reported. Found 2026-12-17 with PARI/GP 2.19.1 (through cypari2).

## What the documentation says

The documentation of `ellpadicheight(E, p, n, P)` describes the returned vector [f, g] as the
coordinates of the cyclotomic p-adic height in the basis ω = dx/(2y + a₁x + a₃), η = xω of
H¹_dR(E) ⊗ Q_p, and obtains the canonical height for good ordinary p as
`ellpadicheight(E,p,n,P) * [1,-s2]~` with `s2 = ellpadics2(E,p,n)`, that is f − s₂·g. The
section on curves over Q states that all functions should return a correct result whether the
model is minimal or not.

## What we observe

Under the change of variables x = x′ + r (PARI `[1, r, 0, 0]`), the canonical height must not
change. In PARI 2.19.1, g and s₂ transform as expected (g′ = g, s₂′ = s₂ + r), but f changes by
−r·g, whereas the class fω + gη requires f′ = f + r·g. So f − s₂·g changes by −2r·g.

Minimal example (37a1, P = (0, 0), p = 5):

```
E = ellinit([0,0,1,-1,0]); P = [0,0]; p = 5; n = 8;
h(E,P) = my(v = ellpadicheight(E,p,n,P)); v[1] - ellpadics2(E,p,n)*v[2];
F = ellchangecurve(E, [1,3,0,0]); Q = ellchangepoint(P, [1,3,0,0]);
h(E,P) - h(F,Q)
\\ expected: O(5^8)    observed (2.19.1): 5^2 + 4*5^4 + 2*5^5 + 3*5^6 + 5^7 + 2*5^8 + O(5^9)
```

On the original model the value agrees, up to sign convention, with the published 5-adic height
of 37a (Harvey [harvey2008, §7], Sage: 4·5 + 3·5² + 3·5³ + 4·5⁴ + O(5⁵)).

Both models in the example are minimal (u = 1), so this is not a question of minimal models.
Other changes of model, same curve and point (PARI 2.19.1):

| Change `[u, r, s, t]` | Change in f − s₂·g |
| --- | --- |
| `[1, 3, 0, 0]` | 5² + 4·5⁴ + … (wrong) |
| `[1, 0, 1, 0]` | O(5⁹) (correct) |
| `[1, 0, 0, 2]` | O(5⁹) (correct) |
| `[1, 1, 1, 1]` | 2·5² + 3·5³ + … (wrong) |
| `[2, 0, 0, 0]` | 4·5 + 3·5² + … (wrong; this model is not minimal at 2) |

`ellpadicregulator(E, p, n, [P])` changes by exactly the same amounts, so it inherits the problem.
The check h(2P) = 4h(P) cannot detect it: the error −2r·g is itself quadratic in P.

## Effect on this project and workaround

The curves E_2a and E_2b of a fiber are given by non-reduced models; heights computed on them
were wrong by a constant times Log(P)². `src/fiber_curves.py` (`padic_height`) now moves to
`ellminimalmodel` first. Tests: `tests/test_fiber_curves.py` (the published 37a value and
invariance under three changes of model). No ledger result used the p-adic height.

## Theory

With x = x′ + r, the differentials satisfy ω′ = ω and η′ = x′ω = η − rω, so the class fω + gη has
coordinates f′ = f + r·g, g′ = g in the new basis. The documented identity s₂ = b₂/12 − E₂/12
(with E₂ depending only on (E, ω)) gives s₂′ = s₂ + r, which PARI reproduces. Then f′ − s₂′g′ =
f − s₂g: the canonical height does not depend on the model (Mazur, Stein and Tate [mazursteintate2006]; Stein and
Wuthrich [steinwuthrich2013]).

## Search for prior reports (2026-12-17)

The PARI documentation (html-stable), the pari-users and pari-dev archives and the web were
searched for reports of `ellpadicheight` or `ellpadics2` depending on the model; none was found.
Related, fixed problems exist for other functions (for example `ellheight` on non-minimal models
over number fields, pari-users, December 2023). A similar but different problem in SageMath's
p-adic heights (non-minimal models) was reported as Sage issue #34790 [sage34790] and fixed. A literature
and changelog search (2026-12-17) found no report or fix for this one; the PARI bug list itself
could not be read from here.

## Where to share

This project has not filed the problem with the PARI bug tracker
(https://pari.math.u-bordeaux.fr/Bugs/); this public note is the record of it. Anyone who
wishes may report it there with the minimal example above.
