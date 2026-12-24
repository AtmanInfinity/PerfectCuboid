# Code

Research code lives in `src/`; repository tools live in `tools/`.

## Rules

- **Style**: [PEP 8](https://peps.python.org/pep-0008/), checked with [Ruff](https://docs.astral.sh/ruff/).
- **Every script starts with a docstring** stating what it computes, the mathematics it relies
  on, how to run it, and its outputs.
- **Resumable**: a long computation writes each result as soon as it is computed and, when
  restarted, skips what is already done. An interruption never loses finished work. This holds
  for one-off checks and outside programs too: a long loop inside one job (for example a search
  over millions of cases) saves its place after each chunk, and a program that keeps no state of
  its own (for example mwrank) runs in stages, each recorded when it finishes, so a restart loses
  at most one chunk or stage. A cloud session can stop at any moment.
- **Reproducible**: fixed random seeds; software versions recorded in the cycle report;
  no hidden inputs (every input is a file in the repository or a stated public source).
- **Reliability** (built into `run_resumable` in `src/fiber_curves.py`, so every long run gets it):
  each job runs in its own process with a hard deadline; a timeout and an error are recorded
  differently, in the data and in a JSON-lines run log (`OUT.log.jsonl`: a manifest with arguments
  and software versions, one line per job with outcome and duration, heartbeats); a process that
  dies without a result is retried once, deterministic errors are not retried; a run whose first
  jobs all fail stops at once (fail fast). Each cycle starts with `python3 tools/check_runs.py` to
  catch stalled or aborted runs.
- **Honest outputs**: limits of a method (numerical precision, timeouts, randomness) are
  recorded in the output or the docstring, not only in prose elsewhere.
- **DRY (don't repeat yourself)**: every formula, curve construction and routine is written once.
  Fiber enumeration, the curves attached to a fiber, rank and L-value calls with their time
  limits and seeds, and the resumable CSV runner live in `src/fiber_curves.py`; scripts import
  them and contain only what is specific to their computation. The same applies to documents:
  a mathematical argument lives in one note in `docs/math/` and is linked, not restated.
  Results from all tests are combined only by `src/fiber_status.py`; every count of settled
  or open fibers comes from its table.
  Scripts are run from the repository root as `PYTHONPATH=src python3 src/<script>.py ...`.
- **Third-party code is vendored**: every outside script a result depends on is kept in the
  repository, unmodified, in `src/vendor/<name>/` with its license text and a README giving the
  source, version and SHA-256 checksums (Denis Simon's GP scripts: `src/vendor/simon/`;
  `tools/fetch_simon.py` re-checks them against the source). Results must not depend on files
  that exist only outside the repository.
- **Dependencies**: standard tools only (Python 3, PARI/GP through `cypari2`); a new
  dependency is named in the docstring of the script that needs it.

## Testing and mistake-proofing

Based on Wilson et al., "Best Practices for Scientific Computing" (PLoS Biol 2014): plan for mistakes, add assertions,
use a standard test library, turn bugs into tests; and on metamorphic (property) testing for code without an exact oracle
(Kanewala and Chen).

- **Read before first use.** Before a library function is used for any result, read its documentation and turn the
  example printed there into a known-answer test in `tests/`. (Two 2026-12-17 mistakes came from skipping this:
  `ellpadicheight` returns a vector, not a number.)
- **One definition, tested.** Formulas used in more than one place live in `src/fiber_curves.py` with a test
  (e.g. `padic_height`, `padic_log`). Scratch code imports them; it never re-types them.
- **Fail on bad input.** Functions that take a name or option reject unknown values (`ValueError`), never fall back to a
  default silently.
- **Every bug becomes a test** in `tests/`, named after what went wrong.
- **Property checks where the exact answer is unknown:** heights are quadratic (h(kP) = k²h(P)), logarithms are linear,
  ranks agree on isogenous curves, a stated point lies on its curve.
- **Independent jobs run in separate processes**, so one hung case cannot hide the others' results.
- Run `PYTHONPATH=src python3 -m pytest tests` before recording a result; CI runs the same suite.

## Gates before a fiber counts as excluded

These are automatic checks, run by CI on every push. A computation may run freely, but its
exclusions enter `src/fiber_status.py` and a ledger record only when all of them pass. (Outside
reviews are welcome and recorded in `checked_by`, but they are never a gate; see
[reviews.md](reviews.md).)

1. **Code = math.** Every curve the code builds is checked against the formula in `docs/math/`
   (or the cited paper) up to isomorphism over Q, by comparing reduced minimal models
   (`tests/test_curve_models.py`). A new curve, twist or model gets its check in the same commit.
   This gate exists because the withdrawn R-017 to R-019 used a twist of the right curve.
2. **Known answers.** Published counts are reproduced before new ones are trusted
   (`tests/test_known_answers.py`: Peschmann's 359 and 468 for m ≤ 100), together with
   negative controls on fibers whose curves have points (`tests/test_covering_census.py`).
3. **Exact curve, exact torsion.** A torsion condition is checked on the very curve the argument
   names, not on an isogenous one; rank may be taken from any curve in the isogeny class.
4. **Completeness for p-adic methods.** A Chabauty or quadratic Chabauty exclusion needs a written
   lower bound for the valuations of all omitted series coefficients, a root count on the whole
   series (Newton polygon or Strassmann) in every residue disk, local heights at bad primes from a
   published algorithm or a provably larger set, and "undecided" kept as open. Before it is used,
   the code reproduces published examples (positive controls). Checking only the last computed
   coefficients is not enough.
5. **One claim, one certificate.** Each exclusion is a data row that names the fiber, the curve,
   the method and the numbers needed to re-check it (for example an L-value sum with its two error
   bounds), produced by a script in `src/` whose version is pinned by the ledger checksum.
