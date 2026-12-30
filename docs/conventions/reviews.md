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
- specific questions, if any;
- for a review of changes not yet in the repository, the patch as one `.mbox`
  (`git format-patch --stdout <base>..HEAD`) and a note that names its base commit and says, for
  each file of the package, whether it belongs in the repository and why.

It also carries the repository at that commit twice: `repository-<sha>.zip` (the files) and
`repository-<sha>.bundle` (a Git bundle with the tags and the `main` branch: `git clone
repository-<sha>.bundle snapshot` gives a checkout with history, so the commit can be verified
and `tools/check_all.py` runs offline, also before the commit is on GitHub).

The package is one ZIP named with the UTC date and time it was built:
`review-package-<YYYY-MM-DD>T<HHMM>Z.zip` (for example `review-package-2026-12-18T0610Z.zip`).

The request never contains private material: drafts, plans, notes, or names of the project's
own people.

## Appendable packages

A package can be extended after it is sealed, for example a handoff package that has to carry work
that is still running when the session that built it may stop. The base package is built as above
and never changes once zipped. Each later addition is a numbered folder inside the same ZIP,
`<package>/appends/NNNN-<YYYY-MM-DD>T<HHMMSS>Z/`, written by `tools/append_review_package.py`:

- `APPEND.json`: its number, its UTC time, the SHA-256 of the predecessor's `SHA256SUMS.txt` (the
  base package's for `0001`), and the commit range `from_commit..to_commit`;
- `repository-<from>-<to>.bundle` (a Git bundle of the new commits) and `commits.mbox`, when the
  repository moved; a clone of the base bundle takes them with `git fetch <bundle> HEAD` (or
  `git am --keep-cr commits.mbox`, which keeps the CRLF line ends of some data files);
- `files/`: supporting files (run results, logs, notes) that are new or changed since the
  previous append, under their paths relative to the run folder, with `files.tsv` listing every
  supporting file and its SHA-256;
- `STATE.md` (what changed and where the work stands) and `CHECKS.txt` (the checks run on this
  append), `MANIFEST.md` and `SHA256SUMS.txt`.

Appends are only ever added: no entry already in the ZIP is rewritten, and the tool appends to a
copy, verifies it and only then moves it over the original, so an interrupted append leaves the
previous ZIP whole. `python3 tools/append_review_package.py verify <zip> [--repo <clone>]` checks
the base sums, each append's sums, the chain of predecessor checksums, the numbering and the
commit ranges, and with `--repo` that each bundle applies. The base gets the full pre-push check;
each append gets at least the fast checks and this verification, recorded in its `CHECKS.txt`.
Supporting files outside the commits are labelled in `STATE.md` as interim, gated or ungated, as
they stand; they enter the repository only through a commit.

## Handoffs between agents

A handoff package passes running work from one agent to another (a new session, another product,
or the owner's next chat). It is built like a review package and may be appended to as above. What
follows is what a receiving agent needs, learned from the cycle-30 handoffs, where a missing item
cost a whole reconciliation. A package without one of these items says so in its `HANDOFF.md`,
with the reason.

**Where the work stands**

- The branch, its `HEAD`, `origin/main`, and the merge base with **every other branch known to be
  active** (another agent's or a channel's), with that branch's name, `HEAD` and owner. Two agents
  working from one base without knowing of each other is the most expensive mistake a handoff can
  hide.
- Whether any process is still running, and for each long run its checkpoint file and the exact
  command that resumes it. The owner's standing stop or resume instruction, quoted with its date.
- The census as `tools/fiber_history.py --write-open` rebuilds it on that `HEAD`, with the open
  list's SHA-256, and the fibers it settles or reopens compared with the last package of every other
  active branch (both lists, not only counts). Counts in `README.md` and `site/` must agree with it
  (`tools/check_census_sync.py` passes) before a package states them.

**What every closure needs**

- A ledger record (or a change to one) for every result labelled `new` or `extension`, with its
  novelty review, in the same commits as the data, never later. Counts are not stated for closures
  that have no record.
- Every input the closure depends on, **committed**: the source job rows with all their settings,
  the exact command lines, the run logs, and every point used that a PARI search did not find
  itself (a `generators_*.csv` with curve, x, y and the route that found it: tool, version, and how
  it was reached, for example Magma through the free calculator, ratpoints with its height bound, or
  project code at a commit). A receiving agent must be able to reproduce the closure from the
  repository alone.
- A label for any assumption: a result that depends on GRH, on a Magma computation, or on anything
  else outside the code says so, and says which computation carries the assumption. A point first
  found with Magma and then checked and saturated in PARI does not make a closure conditional, but
  its route is recorded and Magma is cited [bosma1997].

**What the package carries**

- `HANDOFF.md` (the narrative above), `STATE.json` (machine-readable counts and run state),
  `PROMPT.txt` (a ready prompt for the receiving agent), `ENVIRONMENT.txt` (toolchain versions),
  `SHA256SUMS.txt` over every file, the repository as `.zip` and `.bundle`, the unpushed commits as
  one `.mbox`, and every uncommitted file the work needs, each with a line on why it is not
  committed.
- The output of `python3 tools/check_all.py --keep-going` on that `HEAD`, and, when `lean/`
  changed, the `lake build` log with `#print axioms` for each changed theorem and its peak memory.
- A licence note for every external code, data or method reused (name, licence, URL), and the
  confirmation that nothing came from an unlicensed source.
- The producing agent's product, model and reasoning setting, as its product shows them, in
  `HANDOFF.md` and in `review-request.json` (`prepared_by`, filled from `PREPARED_BY` by
  `tools/make_review_package.py`).
- No real names, computer names, user names or e-mail addresses anywhere in it.

**Where it goes and how big it is**

- One folder per package in the owner's private handoff store, which the owner names to each agent
  outside the repository. The repository never names that store, its folders or its file IDs.
- No file larger than 9 MB: a larger ZIP is split into numbered parts of at most 9 MB, with the
  SHA-256 of each part and of the rejoined file and the command that rejoins it, so that an agent
  with a size-limited connector can still read it. A larger single file is still allowed when the
  owner will attach it to a chat by hand, and the package says so.
- A channel or other agent that knows of files in that store it has not read lists them by name,
  size and time in its own export, so the next agent knows what to ask for.

**What comes back**

- The receiving agent ends with a handback prompt (`HANDBACK-PROMPT.md` in the same folder, and
  printed in full as its last message): the folder path, every file with its size and SHA-256,
  the rejoin command for split files, what it could not provide and why, and the questions that
  need the owner.
- A receiving agent checks every SHA-256 before it uses a file, verifies the bundle, rebuilds the
  census itself, and reproduces closures it takes over; it reports any file that is missing or does
  not match.

## The prompt

The request is sent with this prompt, unchanged except for the parts in angle brackets, which
`tools/make_review_package.py` fills in (the versions from the repository's pin files):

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

Before checking anything, make sure these tools are installed in your environment, at exactly
the versions the repository pins, and install any that are missing (from their official sources,
checking the published SHA-256 where there is one); record the exact version of each in your report:
- Python <python> with these packages, pinned in tools/requirements.txt
  (`pip install -r tools/requirements.txt` installs them):
  <python packages>;
- PARI/GP <pari> (https://pari.math.u-bordeaux.fr/), which the cypari2 wheel above ships;
- Lean <lean> (lean/lean-toolchain) and Mathlib at commit <mathlib>
  (lean/lakefile.toml), if any claim or check involves Lean.
If something cannot be installed, say so and say what you used instead.

Then, for each claim:
1. Check it independently: recompute, reprove or find the error. Say what you ran or read.
2. Give a verdict: "confirmed", "disputed" or "unclear".
3. Give the evidence: files, commands, outputs, or sources with links.
4. Name any prior work that already contains the claim.

If the package holds a patch (a .mbox or .patch file), check the patch too. Apply it with
`git am` to the base commit that the package's notes name, and check that the result has the
same tree as the commit above. Then check each commit, and each file it changes, against the
repository's own rules, and name every rule a commit breaks:
- file names and folders: docs/conventions/layout.md;
- reports (folder, file name, front matter against its schema in schemas/, the bibliography and
  the search log): docs/conventions/reports.md;
- citations: docs/conventions/writing.md, "Citing sources";
- commit messages, including what they must never mention: docs/conventions/commits.md;
- code and tests: docs/conventions/code.md; data: data.md; the ledger: results.md; Lean: lean.md;
  the website: site.md;
- the changelog and release notes: docs/conventions/releases.md;
- licensing: `reuse lint` (REUSE 3.3);
- the pre-push checklist in docs/conventions/releases.md, with `python3 tools/check_all.py`.
Give the result of each check, and say which files of the patch belong in the repository under
these rules. Files of the package outside the patch are supporting material, not part of it.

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

## Reviewing from the repository

A reviewer that can clone the public repository needs no ZIP. Once a release is pushed and tagged,
the request is the prompt below, unchanged except for the parts in angle brackets: the claims are
named by their ledger IDs, and the reviewer reads them, their evidence and its checksums at the tag.
The checklist below applies as for a package.

```
You are reviewing results of an open research project on the perfect cuboid problem.
Repository: https://github.com/AtmanInfinity/PerfectCuboid, release tag <tag>.
Work from a clone of that repository checked out at the tag, not from a copy found elsewhere.
Run `git rev-parse <tag>^{commit}` and check that it prints <sha>; report the result.

First, declare exactly how you are running, as your product shows it:
- the product and mode (chat, deep research, agent, API);
- the model name and version; never write "unknown" (ask first if you cannot see it);
- the reasoning or effort setting (for example "Extra High"), or "none" if there is no such setting;
- the tools you used (web search, code execution, file reading, others);
- whether custom instructions, memory or other outside context were active;
- the date and time you started, with time zone.

Before checking anything, install what the checks need, from official sources, checking the
published SHA-256 where there is one, and record the exact version of each in your report:
- Python 3.13 with every package at the version pinned in tools/requirements.txt, among them
  cypari2 2.2.9, whose wheel ships PARI/GP 2.19.1 (tools/setup_cloud.sh installs them; cypari2
  2.2.9 needs Python 3.13, and older cypari2 releases do not build against PARI 2.19.1);
- a C compiler and GMP, and ratpoints 3.2.0, if you rerun the point searches or L-value sums;
- Lean 4 with the toolchain in lean/lean-toolchain and the Mathlib revision in lean/lakefile.toml
  (docs/reproduce.md lists both), only if a claim involves Lean.
If something cannot be installed, say so and say what you used instead.
Then run `python3 tools/check_all.py` at the tag and report its result.

The claims are the results <ids> in results/ledger.json. For each, read its statement, its
evidence files (check each recorded SHA-256), the notes in docs/math/ that it cites, and its
section of docs/reproduce.md. Answer the checklist in docs/conventions/reviews.md ("Checklist for
reviewers") and these questions:
<questions>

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

Say whether you opened and read every evidence file of the claims. Answer as JSON that validates
against schemas/review-response.schema.json in the repository, with "commit" set to the commit you
checked out. Put any longer explanation in a Markdown report next to it. State only what you
checked; mark guesses as such.

Do not open issues or pull requests, comment, or push anything to the repository: return your
results only to the person who gave you this prompt, as one ZIP named with the date and time you
finished, with time zone: review-<YYYY-MM-DD>T<HHMM><zone>-<your product>.zip, for example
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
