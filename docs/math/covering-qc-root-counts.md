# Covering-curve QC: proved root counts on residue disks

This note concerns gap (a) of the `R-019` withdrawal: the old root finder of
[`src/covering_qc.py`](../../src/covering_qc.py) truncates the power series $\rho(T) - \tau$ and
counts the roots of the truncation, with no bound on the omitted tail. It records how
[`src/bseries.py`](../../src/bseries.py) and [`src/covering_qc_series.py`](../../src/covering_qc_series.py)
replace that count by a proved one, and what the result still rests on. The corrected version has
been confirmed by the review of `R-032`, which counts 59 fibers on it (see "Use" below). The bad-prime target sets $\tau$ are the
subject of [`covering-qc-local-sets.md`](covering-qc-local-sets.md).

## Setting

$X : Y^2 = c(x^2 - r_1)(x^2 - r_2)(x^2 - r_3)$ is a covering curve of
[`covering-bielliptic-qc.md`](covering-bielliptic-qc.md), $p$ an ordinary prime of good reduction for
both quotients $E_1, E_2$ (rank 1 each), and $Q_i$ the 2-torsion translates of the images of a point of
$X$. On a residue disk, parametrised by $T \in \mathbb{Z}_p$,
$$\rho(T) = \bigl(\lambda_p(Q_1) - c_1 L_1^2\bigr) - \bigl(\lambda_p(Q_2) - c_2 L_2^2\bigr),$$
with $\lambda_p$ the $p$-adic local height at $p$ and $L_i$ the formal logarithm divided by
$m_i = \#E_i(\mathbb{F}_p)$ [bianchi2020], [mazursteintate2006], [harvey2008]. A rational point of
$X$ in the disk is a zero of $\rho - \tau$ for one of the finitely many targets $\tau$.

## Series with proved bounds

A `BSeries` stores the first $N$ coefficients of a series in $T$ and a bound valid for every index,
$$\operatorname{ord}_p(c_k) \ge s k + b - e \lfloor \log_p k \rfloor,$$
kept through sums, products, inverses, refits to a smaller slope and composition with
$\log(1 + u)$, $1/(1 + u)$, $\sqrt{1 + u}$ (odd $p$) and with series whose coefficients have a stated
envelope. Each rule is an elementary estimate stated in the code; `tests/test_bseries.py` checks each
against 120-term exact expansions and checks that a bound one unit too strong is caught. Two rules
carry an explicit error:

- `compose_small` sums $F(u) = \sum a_n u^n$ only for $n < n_{\text{stop}}$ (the precision, or the
  number of $a_n$ known). The omitted terms add to every coefficient an amount of order at least
  $n_{\text{stop}}(b + a_s) + a_b - a_e(\lfloor \log_p n_{\text{stop}} \rfloor + 1)$, where
  $\operatorname{ord}(u_k) \ge sk + b$ and $\operatorname{ord}(a_n) \ge a_s n + a_b - a_e \lfloor\log_p n\rfloor$;
  each returned coefficient carries that error.
- `shift` to $g(a + p^j U)$ ($a$ an integer, $j \ge 0$, $e = 0$, $s > 0$) carries the error
  $sN + b + jn$ of the omitted coefficients $k \ge N$ at each index $n$; a polynomial example shows
  that this bound is attained.

A bound on all the omitted coefficients uses the exact minimum of the envelope over $k \ge N$
(`env_min_from`: on each block $p^r \le k < p^{r+1}$ the envelope increases, and past the block where
$s p^r (p - 1) \ge e$ the blocks only increase), not a window of indices.

## Building $\rho$

- **Disk coordinates.** On an ordinary disk $x = x_0 + pT$ with $f(x_0)$ a unit square,
  $Y = y_0\sqrt{1 + w(T)}$ with $\operatorname{ord}_p(w_k) \ge k$. On the disk of a rational
  Weierstrass point $W = (x_w, 0)$, $Y = pT$ and $x = x_w + g(Y^2)$ with $g$ the reversion of
  $f(x_w + h)$, integral because $f'(x_w)$ is a unit.
- **Local heights.** $\lambda_p(Q) = -\tfrac{2}{m^2}\bigl(\log(t(mQ)/\psi_m(Q)) + \log S(t(mQ))\bigr)$,
  with $mQ$ in the formal group, $t = -x/y$, $S = \sigma/t$ and $\sigma$ the $p$-adic sigma function on
  the short model $y^2 = x^3 + a_4 x + a_6$ at $p$ ($p > 3$). By Mazur and Tate [mazurtate1991], as
  recalled in [blakestad2023, §3], for an ordinary curve over a complete discrete valuation ring of
  residue characteristic $p > 2$, $\sigma$ is the unique power series with integral coefficients, odd
  in $t$ and with leading term $t$, that satisfies the characterising identities. The code builds
  $\sigma = z \exp(-c z^2/2 - \dots)$ from PARI's value of $c$ (`ellpadics2`, absolute precision $D$:
  $c = c_{\text{can}} + \delta$ with $\operatorname{ord}_p(\delta) \ge D$). So
  $\sigma = \sigma_{\text{can}} \exp(-\delta z^2/2)$ with $z = L(t)$. The coefficient of $t^k$ in
  $(\delta L^2/2)^j/j!$ is a sum of products of $2j$ coefficients of $L$ of degrees $k_i \ge 1$, each
  of order at least $-\log_p k_i$; with $v_p(j!) < j/(p-1)$ and $\prod k_i \le (k/2j)^{2j}$ its order
  is at least $j(A - 2\log_p(k/2j))$, $A = D - 1/(p-1)$, and minimising over $k/2j \ge 1$ gives
  $\operatorname{ord} \ge -\varepsilon k$ with $\varepsilon = 1/(e \ln p \, p^{A/2})$
  (`sigma_envelope`, which rounds $\varepsilon$ up in exact arithmetic). So every coefficient of
  $S = \sigma/t$ has order at least $-\varepsilon k$; at the precisions used $\varepsilon < 10^{-10}$.
  The code computes $S$ to $NT + 4$ terms, so the $NT - 1$ coefficients that `compose_small` treats
  as known are true ones; `compose_small` bounds the rest by the envelope. (Before the second review
  of 2026-12-23 the series was computed to $4N + 20$ terms and padded to $NT$; that review showed
  that the padding can overstate precision for small $N$, though not at the settings used.) (The first version claimed the factor integral because
  $\operatorname{ord}(\delta) \ge 1$; that holds in $z$ but not after substituting $z = L(t)$: the
  review of 2026-12-23 gave a counterexample at $p = 5$.) Correctness of $c$ to its stated precision
  is also the input of the $p$-adic height itself [mazursteintate2006], and the bound depends on it:
  PARI's `ellpadics2` must be the constant of the canonical sigma in this normalisation, $(\log\sigma)'' = -(x + c)$; `tests/test_fiber_curves.py` checks the resulting height
  against a published value [harvey2008]. PARI's values on the minimal and the short model differ by
  exactly the translation of $x$, as they should; the code checks this on every disk
  (`check_c_models`) and stops otherwise.
- **The value of $c$ cancels from $\rho$.** Changing $c$ by $\delta$ changes $\lambda_p(Q)$ by
  $\delta z(Q)^2$ and the height constant $c_i = h_p(G_i)/\log(G_i)^2$ by $\delta$, so
  $\lambda_p(Q_i) - c_i \log(Q_i)^2$ does not change. The code takes $\lambda_p$ (short model,
  precision $D_1$) and $c_i$ (PARI's height on the minimal model, precision $D_2$) from two values of
  $c$, so $\rho$ carries the error $(\delta_1 - \delta_2) \log(Q_i)^2$ with
  $\operatorname{ord} \ge \min(D_1, D_2)$ for each $i$; it is added to $\rho$ as an error term
  (`c_error`).
- On Weierstrass disks $m = 2$, and the singularities of $\log t$ and $\log \psi_2$ cancel exactly.

## Counting roots

- **Strassmann.** If the minimum valuation among the coefficients of $g = \rho - \tau$ is attained
  last at index $N_0$, every stored coefficient is known beyond that valuation, and the proved bound
  on the omitted tail lies above it, then $g$ has at most $N_0$ zeros in $\mathbb{Z}_p$.
- **Isolating roots** (`verify_roots`). Recursion on residue classes $a + p^j U$, with the shifted
  series and the error left by its omitted tail carried along: a class with bound 0 holds no root; a
  class with bound 1 holds exactly one root, which lies in $\mathbb{Z}_p$ (it is unique, hence fixed by
  Galois); otherwise the class is split.
- **The sieve's input** (`refine_for_k`). For each isolated root the class is narrowed until every
  coefficient of $L_i(a + p^j U)$ beyond the constant, and the tail errors, exceed
  $\operatorname{ord}_p(\log G_i) + 2$. Then $k_i = L_i / \log G_i \bmod p^2$ is constant on the class,
  provided the quotient is known to two digits, which needs both the constant term and $\log G_i$
  to enough precision: the code refuses when it is not, and records $k_i$ as non-integral only when the constant term's valuation
  is proved below $\operatorname{ord}(\log G_i)$. (The first version did not check the constant's
  precision; the review of 2026-12-23 gave an input where it returned one of two possible values.)
- **Weierstrass disks.** $\rho$ is even in $T$ (the involution $Y \mapsto -Y$ fixes the disk and
  $\rho$). For the target $\tau = \rho(W)$, $g = T^2 H$. The code removes the double root $T = 0$ only
  after showing that $H(0) \ne 0$ to the working precision, and then counts every root of $H$,
  including any in the class of $0$ (a root there would be another point near $W$).

## $\rho(W)$ is a target

For a rational point $P$ with $Q_1, Q_2 \ne O$, the global $p$-adic heights decompose into local terms,
$h_p(Q) = \sum_v \lambda_v(Q)$, and $h_p(Q_i) = c_i L_i(Q_i)^2$ (rank 1), so
$\rho(P) = -\sum_{q \ne p} F_q(P)$ with $F_v(P) = \lambda_v(Q_1) - \lambda_v(Q_2)$; this is the identity
that defines the targets. At a rational Weierstrass point $W$ ($s = r_k$) both $Q_i$ are $O$, so the
identity does not apply directly. It still holds there in the following sense.

*Near $O$ every local term has the same leading part.* In the normalisation used for the targets
(Lemma A of [`covering-qc-local-sets.md`](covering-qc-local-sets.md), with
$h_p(Q) = \lambda_p(Q) + \sum_{q \ne p} \lambda_q(Q)$ and $\lambda_q(Q)$ equal to Lemma A's value times
$\log_p q$), for $Q$ in the kernel of reduction at $v$ on a model minimal at $v$, with $t = -x/y$: at
$q \ne p$, $\lambda_q(Q) = \max(0, -v_q(x(Q))) \log_p q = 2 v_q(t(Q)) \log_p q$ exactly (since
$v_q(x) = -2 v_q(t)$ there); at $p$, $\lambda_p(Q) = -2 \log_p t(Q) + O(t)$, since
$\lambda_p = -\tfrac{2}{m^2}\bigl(\log(t(mQ)/\psi_m(Q)) + \log S(t(mQ))\bigr)$ with
$t(mQ) = m t + O(t^2)$, $\psi_m(Q) = m\, t^{1 - m^2}(1 + O(t))$ and $S = 1 + O(t)$ [mazursteintate2006].
The two leading parts cancel for rational $t$ by the product formula, as they must. (A change of model
at $v$ changes each $\lambda_v$ by a constant, the same for every point; it is fixed once and for all
by the models used.)

*The ratio of the local parameters has a limit.* By Part 1 of
[`covering-bielliptic-qc.md`](covering-bielliptic-qc.md), $x(Q_1)$ and $x(Q_2)$ both have a simple pole in
$s - r_k$, so $t(Q_1)/t(Q_2)$ tends to a nonzero rational number $\kappa$ as $P \to W$ (in every
$v$-adic topology at once, $\kappa$ being a value of a rational function on $X$).

*Conclusion.* Hence each $F_v$ extends continuously to $W$, with $F_q(W) = 2 v_q(\kappa) \log_p q$ for
$q \ne p$ and $F_p(W) = -2 \log_p \kappa$, and $L_i(W) = 0$. Since $\kappa \in \mathbb{Q}^\times$,
$\log_p \kappa = \sum_{q \ne p} v_q(\kappa) \log_p q$ (with $\log_p p = 0$ and $\log_p(-1) = 0$), so
$$\rho(W) = F_p(W) = -\sum_{q \ne p} F_q(W).$$
At each bad prime, $F_q(W)/\log_p q$ is the constant value of the tail of $\Delta_q$ at $z = r_k$
(Claim D of [`covering-qc-local-sets.md`](covering-qc-local-sets.md), and the pole disc of Claim E at
$q = 2$), which lies in the enumerated set; at good primes it is 0. So $\rho(W)$ is one of the targets.
On every Weierstrass disk of (101, 4) $X_\pm$ at $p = 11$, exactly one target agrees with $\rho(W)$ to
the working precision, as this predicts.

## Check

On (101, 4) $X_\pm$ at $p = 11$, all eight disks with points (126 targets): every target has a proved Strassmann
bound and proved root classes, and the pairs $(k_1, k_2) \bmod 121$ equal those of the old code, target
by target (`tests/test_covering_qc_series.py` runs one ordinary and one Weierstrass disk). The same
holds on every disk with points of three more fibers at $p = 11$: (101, 56) $X_{+,uv}$ (4 disks,
1,944 targets), (101, 84) $X_\pm$ (8 disks, 396 targets) and (104, 53) $X_\pm$ (8 disks, 528 targets),
with no target left unproved.

**Where the old root finder went wrong.** On (113, 58) $X_\pm$ at $p = 43$ the old code and the
proved one give 9,568 candidates each, but 752 differ on each side (both sieve to none). The
difference comes from one ordinary disk, $x \equiv 21$: on 47 roots the old code records
$k_1 \equiv 0 \bmod 43^2$ where the proved count gives other values. Its series $L_1(T)$ is stored to
the absolute precision $18 - k$ at $T^k$, so its value at a root that is a unit is known only to
$O(43)$; divided by $\log G_1$ (valuation 1) this is "zero to precision", and the old code then
returns $k_1 = 0$ after checking the precision of the root, not of the value. Raising the old code's
precision to 24 digits does not help (the value comes out as $O(43^{-1})$). The proved count narrows
the class first, so that every coefficient beyond the constant is small, and reads $k_1$ from the
constant term. This is the kind of failure for which `R-019` was withdrawn: the old candidate set for
this fiber was not a valid input to the sieve, although its sieve happened to end with no survivors.
(Found on 2026-12-23 by comparing the $(k_1, k_2)$ pairs of the two codes disk by disk.)

**The sieve on proved input.** `run_qc_proved` in
[`src/covering_qc_series.py`](../../src/covering_qc_series.py) is `CoveringQC.run_qc` with only the root
handling replaced by the proved counts ([`src/covering_qc.py`](../../src/covering_qc.py) stays as the
`R-019` record pins it). Every residue disk uses the caller's Mordell–Weil generators, so each $k_i$
counts multiples of the same generators that `mw_sieve` uses (the first version searched for them
again on each disk, at the lowest `ellrank` effort; the review of 2026-12-23 confirmed this defect,
fixed in `58a6856`). The disks use their own working precision, and `use_symmetry=False` is not
ported (it raises an error). On (101, 4) $X_\pm$ at $p = 11$ it gives the same 84 candidates as the old
code, and `mw_sieve` on them ends with no survivors (primes 929, 947, 167, 2909, 2963). If both repairs and
the rest of the `R-019` pipeline (the covering classes, the Mordell–Weil generators and their
saturation) hold up under review, this excludes the fiber (101, 4), on which every attached curve has
root number $-1$ (see [`parity-triage.md`](parity-triage.md)). It is not counted now.

**Review.** The independent review of 2026-12-23
([`reports/reviews/2026-12-23T0939-chatgpt-review-r019-root-counts`](../../reports/reviews/2026-12-23T0939-chatgpt-review-r019-root-counts/REPORT.md))
disputed the first version (commit `d057c06`): the integrality of $\sigma/t$, the unchecked precision
of the constant in `refine_for_k`, the error omitted by `compose_small`, the fixed window in the
Strassmann tail and the generators on each disk. Each is corrected above. The reviewer confirmed the
Strassmann and Hensel reasoning under a proved tail, the disk coordinates, the signs and the limit
$\kappa$ at $W$, and reproduced the (101, 4) computation (84 candidates, none surviving). Prior work
with explicit precision bounds for this kind of computation: [bianchipadurariu2022, §§3.3–3.5].

**Second review.** The re-review of 2026-12-23
([`reports/reviews/2026-12-23T1029-chatgpt-review-r019-rereview`](../../reports/reviews/2026-12-23T1029-chatgpt-review-r019-rereview/REPORT.md))
confirmed the σ bound and the cancellation of $c$, and disputed five further points (σ/t to too few
terms, the precision of log G in `refine_for_k`, floating point in `sigma_envelope`, a fresh-start
failure, and `tail_check`); each is corrected, as its response records.

**Use (`R-032`).** [`src/covering_qc_proved.py`](../../src/covering_qc_proved.py) runs the corrected
code on all 59 withdrawn exclusions still open, with each row's own settings:
[`data/census/covering_qc_proved_m101_150.csv`](../../data/census/covering_qc_proved_m101_150.csv).
Every one ends with no sieve survivor. On 55 the proved candidates equal the old ones; on (113, 58),
(121, 42), (124, 41) and (131, 100) they differ in content, not number: the old root finder put
$k_2 \equiv 0 \pmod{p^2}$ on one quotient where the proved count finds the true residues. Only the proved
candidates are used. The review of `R-032` (2026-12-23, [`reports/reviews/2026-12-23T1624-chatgpt-review-r032`](../../reports/reviews/2026-12-23T1624-chatgpt-review-r032/REPORT.md)) read the corrected text and code, reran all 59 rows and confirmed them.
