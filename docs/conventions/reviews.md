# External reviews

Other AI agents, and people, are asked to check this project's results. Reviews improve the
results; they are **not gates**. No release, post or commit waits for a review, and a missing
review never blocks anything. What a result has been checked by is recorded in its ledger entry
(`checked_by`), so readers can see it.

## When

- After a batch of new or changed ledger records, before or after they are released.
- When a result is labelled `extension` or `new`, a review is requested as soon as practical.
- Suggested rhythm while work is active: one request a week. It is a habit, not a rule.

## What is sent

One request per review, built from [`schemas/review-request.schema.json`](../../schemas/review-request.schema.json):

- the repository and the exact commit;
- the files the reviewer needs, each with its SHA-256;
- the claims to check, each quoted from the ledger with its ID;
- specific questions, if any.

It also carries the repository at that commit twice: `repository-<sha>.zip` (the files) and
`repository-<sha>.bundle` (a Git bundle: `git clone repository-<sha>.bundle snapshot` gives a
checkout with history, so the commit can be verified and `tools/check_all.py` runs offline, also
before the commit is on GitHub).

The package is one ZIP named with the UTC date and time it was built:
`review-package-<YYYY-MM-DD>T<HHMM>Z.zip` (for example `review-package-2026-12-18T0610Z.zip`).

The request never contains private material: drafts, plans, notes, or names of the project's
own people.

## The prompt

The request is sent with this prompt, unchanged except for the parts in angle brackets:

```
You are reviewing results of an open research project on the perfect cuboid problem.
Repository: <url> at commit <sha>. The attached request (JSON) lists the claims, files and
checksums.

First, declare exactly how you are running, as your product shows it:
- the product and mode (chat, deep research, agent, API);
- the model name and version; never write "unknown" (ask first if you cannot see it);
- the reasoning or effort setting (for example "Extra High"), or "none" if there is no such setting;
- the tools you used (web search, code execution, file reading, others);
- whether custom instructions, memory or other outside context were active;
- the date and time you started, with time zone.

Before checking anything, make sure these tools are installed in your environment, and install
any that are missing (from their official sources, checking the published SHA-256 where there is
one); record the exact version of each in your report:
- PARI/GP 2.19.1 (https://pari.math.u-bordeaux.fr/), and cypari2 for the repository's Python code;
- Lean 4 with the toolchain in the repository's lean/lean-toolchain, and the Mathlib revision
  pinned in lean/lakefile.toml, if any claim or check involves Lean;
- Python 3 with pytest, SymPy and jsonschema.
If something cannot be installed, say so and say what you used instead.

Then, for each claim:
1. Check it independently: recompute, reprove or find the error. Say what you ran or read.
2. Give a verdict: "confirmed", "disputed" or "unclear".
3. Give the evidence: files, commands, outputs, or sources with links.
4. Name any prior work that already contains the claim.

Cite every source to the project's standard (docs/conventions/writing.md, "Citing sources"):
list each one in "sources" with a key (first author and year, e.g. bianchi2020), authors, title,
year, and its DOI and/or arXiv ID; a web page or repository with its URL and the date you read it;
software with its exact version or commit. Refer to sources in text by key, with the section or
theorem used. Cite only what you read yourself; mark anything taken second-hand as such.

Say whether you opened and read every file in the request. Answer as JSON that validates
against review-response.schema.json (attached). Put any longer explanation in a Markdown report
next to it. State only what you checked; mark guesses as such.

Return everything as one ZIP named with the date and time you finished, with time zone:
review-<YYYY-MM-DD>T<HHMM><zone>-<your product>.zip, for example
review-2026-12-18T0115-0500-chatgpt.zip. Put the same date and time in your report.
```

## Checklist for reviewers

Built from past errors; every review of a fiber result answers each point.

- Is each curve in the code the curve in the written argument, including the quadratic twist?
  (Compare reduced minimal models, not only j-invariants.)
- Is each torsion condition checked on the exact curve the argument uses?
- For p-adic methods: is the root count proved complete for the whole series, and are bad-prime
  local heights justified at every bad prime, including points that reduce to a singular point?
- Do the counts follow from the stored data with `src/fiber_status.py`, and do the published
  known-answer tests pass?

## What comes back

A response that validates against [`schemas/review-response.schema.json`](../../schemas/review-response.schema.json),
plus any report and files. The reviewer's declared product, model, version and reasoning setting are copied into
`response.md` and into every `checked_by` entry the review supports (for example
"ChatGPT (OpenAI), model Luna 6, reasoning Extra High"). It is stored unchanged in
`reports/reviews/<YYYY-MM-DD>T<HHMM>-<reviewer>-<topic>/`, the time being when the reviewer started
(in the reviewer's declared time zone; folders filed before 2026-12-18 carry the date only),
with `SHA256SUMS.txt`, and answered in `response.md` there. Each verdict is added to the
`checked_by` list of the result it concerns. A response that does not validate is still kept,
and noted as such in `response.md`.

The folder holds the ZIP as it arrived (`received.zip`, byte for byte) and, for reading, the
reviewer's top-level report, response JSON and `SHA256SUMS.txt` taken out of it unchanged, next to
our `response.md`. Keeping the ZIP whole keeps a release archive under the 1,000 files that
Zenodo's preview lists. `tools/file_review.py` files a returned ZIP this way;
`tests/test_review_archives.py` checks every entry of each `SHA256SUMS.txt`. Folders filed before
2026-12-24 were packed the same way by `tools/pack_review.py` (a deterministic ZIP of the files as
they were filed); `2026-12-17-chatgpt-abc-and-descent/` stays unpacked because the ledger links
into it. The reviewer's report files are not link-checked (they may link into the ZIP); our
`response.md` is.
