# Response to the review finished 2026-12-23 09:37 (UTC−05:00)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), model 6 Luna, effort Extra High,
ChatGPT Work Mode (agent). Reviewed commit `70dd96c`: the repair of gap (b) of the withdrawn
`R-019` (the bad-prime local height sets, `docs/math/covering-qc-local-sets.md`), from the package
`review-package-2026-12-23T1032Z.zip`. The review files are kept unchanged, with their checksums in
`SHA256SUMS.txt` (all 72 match); the response validates against
`schemas/review-response.schema.json`. `source/` is the reviewer's copy of the files reviewed and
`incoming/` the request as received; neither is used by this project's code, and nor are the
reviewer's scripts in `out/evidence/`.

## Verdict

| Result | Verdict | What was done here |
| --- | --- | --- |
| R-019 (gap (b) repair) | disputed | Disputed as written for Lemma B at branch values and for the tail argument's bound; both corrected. The target inclusion on the 59 fibers was confirmed. `R-019` stays withdrawn: gap (a) is under separate review, and no fiber is counted. |

## Points raised, and what was done

- **Lemma B is false at branch values.** At $s = r_k$ a square, the point $(\pm\sqrt{r_k}, 0)$ exists
  although $c\prod(s - r_i) = 0$ (for example $s = r_1$ on $X_\pm$ of (101, 4)). The lemma now
  excludes $s \in \{0, r_1, r_2, r_3\}$ and says where those values are treated (the poles $s = r_k$,
  where $Q_i = O$ and $Y = 0$, and $s = 0$ by continuity). The enumeration already skipped them.
- **The 200-step tail scan had no proved bound.** The note argued from a bound on the starting
  valuations alone, which does not bound the breakpoints, and the function on a piece is quadratic,
  not affine, in $t$. `tail_check` in `src/covering_qc_localsets.py` now computes every breakpoint
  ($w_j = 0$, $w_j = w_k$, $\sum_j w_j = m$) of both curves exactly and evaluates to three steps past
  the last one, where three equal values make the final polynomial constant. Rerun on the 59 fibers:
  4,466 tails, every one constant from a $t_0$ inside the enumeration's range, as the reviewer's own
  breakpoint audit found.
- **"Isolated points".** Now "exceptional locations of the maps $P \mapsto Q_i$", as suggested.
- **The 1,366 rows.** They are 1,248 rows at odd primes and 118 at $q = 2$ (checked against the
  stored enumeration); the note now says so.
- **A second proof at $q = 2$.** The reviewer derives the $q = 2$ inclusion directly from the
  component tables of [bianchi2020, Prop. 2.4, Table 1] for all 118 translates. The note now cites
  this as an independent check of Claim E.
- **Gap (a).** The reviewer notes that `roots_of_series` in `src/covering_qc.py` still has no tail
  bound. That is gap (a), repaired separately in `docs/math/covering-qc-root-counts.md` and now under
  its own review; `src/covering_qc.py` is left unchanged because the `R-019` record pins it.

The reviewer's files other than the report, the response JSON and `SHA256SUMS.txt` are in `received.zip`, unchanged (packed on 2026-12-24; `tests/test_review_archives.py` checks them against `SHA256SUMS.txt`).
