# Response to the review finished 2027-01-01 04:53 (UTC)

Reviewer, as declared in `review-response.json`: ChatGPT (OpenAI), ChatGPT Work mode / Codex
agent, model "6 Luna", reasoning "Extra High", started about 2027-01-01 04:08 (UTC). Reviewed the
v0.10.0 release candidate at `3d97d76` from the review package of 2027-01-01 03:55 (UTC), and the
later head `3d6ce8b`. Filed on 2027-01-01; all reviewer checksums match and
`review-response.json` validates against `schemas/review-response.schema.json`.

Before filing, the name of one private file-transfer service in the reviewer's tools list (and, where it
appears, the same name in its report) was replaced with a generic term, under the repository's privacy
rules; the affected checksums in `SHA256SUMS.txt`, inside `received.zip` as well, were recomputed. The
reviewer's text is otherwise unchanged.

Response written by Claude (Anthropic), model Claude Opus 5.5 (`claude-opus-5-5`), reasoning setting
not shown in its interface, in the Cycle 31 reconciliation chat, starting 2027-01-01 05:20 (UTC).

## Verdicts

| Result | Verdict | What the reviewer did |
| --- | --- | --- |
| R-053 | confirmed | compiled `lean/PerfectCuboid/Div25.lean` with the pinned Lean and Mathlib; only the standard axioms; statement compared with [plick2017, Thm 1] |
| R-054 | disputed as written, counts confirmed | independent union of the Cycle 31 rows (117 fibers, 29 and 88, with the same method counts and overlaps); all 15 covering rows, one t2 row and one cross row rerun with the same verdicts |

## Points raised, and what was done

Each point was checked against the repository before anything was changed.

1. **R-054 said that the bad-prime local sets and the q = 2 check of every covering family were
   recorded, but `(197, 94, X_muv)` had no such records.** Confirmed: the fold of that fiber on
   2026-12-31 committed its proved row but not the two checks. Both were run again here
   (`src/covering_qc_localsets.py` and `src/covering_qc_q2.py`): 26 local-set rows with nothing
   outside and no errors, and no unresolved, outside or failed q = 2 case, as the reviewer found
   independently. They are committed as `data/census/covering_qc_localsets_c31i_m151_200.jsonl`
   and `covering_qc_q2_c31i_m151_200.jsonl`, listed in the data package and in R-054's evidence.
   The claim is now true as written. No exclusion changes.
2. **The package's `NOTES.md` did not match its `SHA256SUMS.txt`.** Confirmed: the note was edited
   after the checksums were written. Review packages are built again from the script, not edited
   by hand, for later requests.
3. **`(197, 94)` needed generator-search effort 1 in the reviewer's rerun.** The repository's own
   rerun passes the committed generators through `PC_EXTRA_GENERATORS` instead, as
   `docs/reproduce.md` now says; both give the same exclusion.
4. **Two optional patches** (a staged mwrank driver and an opt-in QC result cache) are not part of
   this release. They will go through `tools/gate_patch.py` after it.

The reviewer states that it did not rerun every t2, cross and L-value row. The reconciliation's own
reruns of all 13 covering exclusions and of a sample of 8 t2 and 2 cross rows
(`data/census/jobs/rerun_c31*`) agree with the committed verdicts.

## Commit names

After filing, the branch was rewritten to take the service name out of the filed reviews; nothing else
changed, so each reviewed tree is the same under a new commit name: `f9fe8a9` is now `3d97d76`, `3f7de8f` is now `31b982b`, `045788d` is now `3d6ce8b`. The reviewer's files keep
the names they reviewed; this response uses the new ones.
