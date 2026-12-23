# Covering-curve QC: proved root counts on residue disks

This note concerns gap (a) of the `R-019` withdrawal: the old root finder of
[`src/covering_qc.py`](../../src/covering_qc.py) truncates the power series $\rho(T) - \tau$ and
counts the roots of the truncation, with no bound on the omitted tail. It records how
[`src/bseries.py`](../../src/bseries.py) and [`src/covering_qc_series.py`](../../src/covering_qc_series.py)
replace that count by a proved one, and what the result still rests on. It has not been
independently reviewed, and no fiber is counted on it. The bad-prime target sets $\tau$ are the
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
$\log(1 + u)$, $1/(1 + u)$, $\sqrt{1 + u}$ (odd $p$) and with series of integral coefficients. Each
rule is an elementary estimate stated in the code; `tests/test_bseries.py` checks each against
120-term exact expansions and checks that a bound one unit too strong is caught.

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
  $\sigma = z \exp(-c z^2/2 - \dots)$ from PARI's value of $c$ (`ellpadics2`); if $c$ is right to at
  least one $p$-adic digit, the difference from the Mazur–Tate series is a factor
  $\exp(\delta z^2/2)$ with $\operatorname{ord}_p(\delta) \ge 1$, whose coefficients
  $(\delta/2)^n / n!$ are integral. Correctness of $c$ is the input of the $p$-adic height itself
  [mazursteintate2006], not a new dependency. On Weierstrass disks $m = 2$, and the singularities
  of $\log t$ and $\log \psi_2$ cancel exactly.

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
  $\operatorname{ord}_p(\log G_i) + 2$. Then $k_i = L_i / \log G_i \bmod p^2$ is constant on the class.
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

**The sieve on proved input.** `run_qc_proved` in
[`src/covering_qc_series.py`](../../src/covering_qc_series.py) is `CoveringQC.run_qc` with only the root
handling replaced by the proved counts ([`src/covering_qc.py`](../../src/covering_qc.py) stays as the
`R-019` record pins it). On (101, 4) $X_\pm$ at $p = 11$ it gives the same 84 candidates as the old
code, and `mw_sieve` on them ends with no survivors (primes 929, 947, 167, 2909, 2963). If both repairs and
the rest of the `R-019` pipeline (the covering classes, the Mordell–Weil generators and their
saturation) hold up under review, this excludes the fiber (101, 4), on which every attached curve has
root number $-1$ (see [`parity-triage.md`](parity-triage.md)). It is not counted now.

**Still needed before use:** the same runs on the remaining fibers and families, and an
independent review.
