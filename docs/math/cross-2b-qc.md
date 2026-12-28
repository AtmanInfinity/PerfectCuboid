# Cross-curve QC pairing $E_\pm$ with $E_{2b}$ (mode `cross_2b`)

Cycle 30. This note extends Section 5 of [`covering-bielliptic-qc.md`](covering-bielliptic-qc.md)
(Theorems 5.1 and 5.2, whose notation it uses) to the pairing of a covering curve $E_\pm$ with $E_{2b}$,
implemented as mode `cross_2b` of `CrossQC` in [`src/cross_qc.py`](../../src/cross_qc.py). It was written
for the fiber $(32, 15)$, where the cycle-27 run of this pairing had no code in the repository.

## The pairing

Assume `other_classes == 0`, fix $\mathrm{pm} \in \{+, -\}$, and pair $P_{\pm}$ of Theorem 5.1 of
[`covering-bielliptic-qc.md`](covering-bielliptic-qc.md) with $P_{2b}$ of its Theorem 5.2 (mode `cross_2b` of `CrossQC`). Put
$$\Delta_q(P) := \sum_{T_k \in E_{\pm, m}(\mathbb{Q})[2]} \lambda_q^{E_{\pm, m}}(P_{\pm, m} + T_k) - \lambda_q^{E_{2b, m}}(P_{2b, m}).$$

1. **Poles.** $X(P_{2b}) = c/T^2$ with $c = U^2 V^2 W^2 = (UVW)^2$, so $P_{2b}$ has exactly the pole of
   $P_{ij}$ in Theorem 5.1 with $d_i d_j$ replaced by $UVW$: order $2$ in $X$ at every branch above
   $T = 0$, finite elsewhere. Part 1 of Theorem 5.1 (which concerns $E_\pm$ only) therefore gives the
   same cancellation of the $-2 v_q(T)$ poles, and $\Delta_q(P) = 0$ identically at every good prime
   $q \nmid 2 U V W R_+ R_-$.
2. **Bad primes.** In each regime of $v_q(T)$ the four-translate orbit sums on $E_{\pm, m}$ are those of
   Theorem 5.1 (`exact_cross_W_q`), and the values of $\lambda_q(P_{2b, m})/\log q$ are those of
   Theorem 5.2 (`exact_dual_t2_W_q`) with $d_i d_j := UVW$. `exact_cross_2b_W_q` in
   [`src/cross_qc.py`](../../src/cross_qc.py) takes, regime by regime, the differences of the two
   finite sets; for $v_q(T)$ large the two asymptotic constants are $A_\pm$ of Theorem 5.1 with
   $d_i d_j := UVW$. Write $\mathcal{E}_n = \{-j(n-j)/n : j \in \{0, 2, 4, \dots\},\ j \le n/2\}$ for the
   even-node values on an $I_n$ fiber and $e$ for the $q$-adic valuation of the side that $q$ divides.
   The $E_{2b}$ values used are: $\mathcal{E}_{2e}$ for $v_q(T) \le 0$ when $q \mid R_\pm$;
   $\mathcal{E}_{4e}$ for $v_q(T) \le e$ when $q \mid W$; and, when $q \mid U$ or $q \mid V$, $\{-3e/2\}$ for
   $v_q(T) \le 0$ if $q \equiv 3 \pmod 4$ (else $\mathcal{E}_{8e}$), and for $1 \le v_q(T) \le e$ the value
   $0$ at $v_q(T) = e$ if $q \equiv 3 \pmod 4$ (else $\mathcal{E}_{8e}$). Primes where either model is not
   minimal, and $q = 2$, use the wider sets of the code.
3. **The $T = \infty$ disk.** $P_{2b}(\infty) = (0, \pm c)$, a rational point of order $4$, so on the
   $u = 1/T = p\tau$ disk the series for $P_{2b}$ is expanded about that point, with base point
   $(0, \pm c)$ in the Mordell–Weil tables.

The sets are checked against sampled $q$-adic points: `tests/test_cross_qc.py`
(`test_cross_2b_local_sets_contain_sampled_local_values`, $q \in \{2, 5, 17, 1249\}$ on $(32, 15)$),
and in cycle 30 every bad prime of $(32, 15)$ ($q \in \{2, 3, 5, 7, 17, 23, 47, 1249, 1759\}$, both signs
of $\mathrm{pm}$, 300 points each) gave no value outside the set. As with Theorems 5.1 and 5.2 the
status is `COMPUTATIONAL`: the regime analysis is the code's, and the sampling is a check, not a proof.
Like Theorems 5.1 and 5.2 as implemented, `CrossQC` counts the roots of the truncated series and checks
only its last coefficients, not a proved bound on the omitted tail (the gap that
[`covering-qc-root-counts.md`](covering-qc-root-counts.md) closes for `src/covering_qc_proved.py`). An
exclusion by this mode is therefore not counted until the root counts are proved.

## Use

`data/census/cross_qc_e2b_c30_32_15_m2_100.csv` (one row per QC prime): no sieve survivors at $p = 83$.
Because of the root-count gap above, it is recorded and not counted (`tools/build_status.py`,
`tools/fiber_history.py`, `tests/test_c30_32_15.py`).
