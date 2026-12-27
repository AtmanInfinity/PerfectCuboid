# Notes for AI agents

Read [`docs/conventions/agent-citizenship.md`](docs/conventions/agent-citizenship.md) first: its rules
(baseline, authorship, licensing, owner authority) apply to every agent and every machine. The other
conventions are listed in [`docs/conventions/README.md`](docs/conventions/README.md).

## Working efficiently

Measured results behind these points are in [`docs/performance.md`](docs/performance.md).

1. **Measure before rewriting.** Profile line by line (`cProfile`, or a `sys.settrace` line timer)
   and rewrite only what the numbers show. Twice the slow part was not where it was expected.
2. **Keep the old code as the reference.** A faster version must give identical output (the same
   candidate sets, rows or bytes) on fixed inputs, checked by a test or a before/after run, and its
   docstring states measured speed only.
3. **One call into PARI, not hundreds.** cypari2's cost is the crossing between Python and PARI.
   Move loops into one GP closure (`pari("(a,b)->...")`, built once and cached), get valuations of a
   whole vector in one call (`bseries.head_vals`), and avoid building GP text in hot code: use
   `pari.Mod(a, p)`, `pari(n) / pari(d)` and `bseries.padic_zero(pari, p, k)` (cached `O(p^k)`).
4. **Compute once what depends only on the curve.** Per-curve series (σ/t, formal logs) are cached;
   per-disk work reuses them.
5. **Exact arithmetic over one denominator.** A Taylor sum of Fractions is far faster as one integer
   numerator over a common denominator (the same rationals; `lcert._exp_neg`).
6. **Long runs and resource scaling** stay in the foreground of their own process and at lower
   priority (`nice`) when they share the machine; a process sent to the background of a session
   that ends is killed. Resumable batch scripts append one JSON line per finished item. Every run
   that may take more than about ten minutes resumes after an interruption, one-off checks and
   outside programs too: before starting it, say how it resumes, and if it cannot, make it (save
   the place after each chunk, or run a stateless program in recorded stages;
   `docs/conventions/code.md`).
   No route stays the default untested: when a step runs long and other routes exist (another
   program, a remote service, a different method), start them side by side, keep the first that
   finishes and stop the slower ones. Before a long run, look for a faster tool to install; for
   example, a generator search tries 4-descent (Magma calculator), PARI `ellrank` at rising effort
   and ratpoints on the 2-covers of the curve and its isogenous partners.
   **Scale concurrency to fit the current machine's CPU and memory budget.** Before launching
   parallel jobs, measure available cores (`nproc`, or the owner's allocated core budget when
   sharing a workstation) and available RAM (`free`), and set worker counts (`--processes`,
   `--threads`, `--memory-gb`) to `min(cpu_budget, floor(avail_ram / worker_ram))` — reserving
   headroom for interactive, proof, or check work when sharing the machine, and scaling *up*
   cleanly on larger hosts (e.g. 4–64+ cores) rather than leaving cores idle at low defaults or
   oversubscribing RAM. To make room for a short urgent job, pause a long one with `kill -STOP`
   and resume it with `kill -CONT` rather than killing it.
   Checkpoint at the natural unit of each tool (a curve, a cover, a chunk of primes, one calculator
   call), not by cutting single computations into arbitrary pieces. Check long runs with one call
   of `tools/run_status.py` rather than reading their logs.
   Whenever reviewing speed, reuse, or efficiency opportunities, also audit CLI flag parity and
   parallelism across pipeline scripts (auto-scaling `--processes 0`, `--deadline`, `--skip-settled`,
   `--cheapest-first`, parallel `--prescreen`, `--open`, and `--memory-gb`).
   Use `tools/fiber_history.py` at cycle start (`--write-open`, `--write-conditional`, `--write-jobs --skip-tried`)
   and end (`--json`, `pytest tests/test_fiber_history.py`); see [`docs/reproduce.md`](docs/reproduce.md).
7. **A new machine or session** is set up with `bash tools/setup_cloud.sh` (pinned packages and a
   short self-test; `--extras` adds the cross-check tools). It installs with uv where uv is present
   (pip otherwise); use one shared environment, not one per experiment. Tests that need PARI need cypari2 in the
   Python that runs pytest (its wheel ships PARI 2.19.1). Run targeted tests while working and
   `python3 tools/check_all.py` once per finished batch.
8. **External tools**: check the licence first ([`agent-citizenship.md`](docs/conventions/agent-citizenship.md),
   rule 5). When a tool's web page is slow or unavailable, see "Tool access" in the same file.
9. **Magma** is used only through the free calculator at <https://magma-maths.org/calc/> (requests to
   `https://calculator.magma-maths.org/execute`, as `src/magma_descent.py` sends them; 300 s per run),
   not the older University of Sydney address (on 2026-12-23 its page answered 403 and its
   `xml/calculator.xml` endpoint, which SageMath's `magma_free` uses, replied that the calculator is
   unavailable). Its results are CONDITIONAL; cite `bosma1997`.
10. **When something is out of reach, find the legitimate way round it.** If a site, package,
    header or version can't be reached, compiled or run here, look for how others have solved it
    before stopping or rebuilding: an official mirror, another package source (conda-forge, PyPI,
    a distribution's source archive), a pre-release, a documented interface, or another method that
    gives the same result. Check its licence and terms, keep within them, and never get past a
    refusal by switching hosts or identities ("Tool access" in
    [`agent-citizenship.md`](docs/conventions/agent-citizenship.md)). Record each route that worked
    in the table there, so the next agent starts from it.
11. **Adopting external code means improving it too, where its licence allows.** Run it unchanged
    first and reproduce its own published examples; then profile it as in rules 1–3, look for speed
    and efficiency gains, and integrate it with the project's code (shared helpers, the same curve
    models and generators, results in the project's formats, tests). Keep every change measured and
    output-identical (rule 2), keep the upstream licence and attribution, vendor licensed code under
    `src/vendor/<name>/` (cite-only code is run as an outside oracle and never copied), and record
    improvements worth offering upstream as side developments (`docs/side-developments.md`).
12. **Know what the project already has before searching or building.** Before any literature
    search, research brief, novelty review or new tool, read `reports/literature/search-log.md`,
    `reports/literature/references.bib`, the latest novelty reviews and `results/ledger.json`.
    A research brief lists what is already known (for example `peschmann2026b` and `cipollini2026`
    settle m ≤ 100; the project works on m > 100) and asks only for what is new since the last
    search, so a report does not spend its effort rediscovering the project's own sources.
    Before relying on a source, check that it has not been retracted, withdrawn or corrected (the
    OpenAlex reference resolver flags retractions; arXiv abstract pages show withdrawals and new
    versions); the daily literature watch repeats this for every entry of `references.bib`.
13. **Before every push, run the pre-push check (including the staleness check) and say whether it is a release milestone.** Follow
    the **Pre-push and release checklist** in [`docs/conventions/releases.md`](docs/conventions/releases.md)
    (including `git fetch --tags`, `python3 tools/release_check.py`, staleness checks on remote/locks/figures/discovery,
    and passing `python3 tools/check_all.py`), and give the owner its verdict with the push request: a
    result labelled `new` or `extension` since the last release tag calls for a release. The owner
    may release anyway, or not.
