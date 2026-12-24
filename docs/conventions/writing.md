# Writing and posts

## All public text

- **Claim only what is proved.** Use the ledger's status tags. For computations write
  "computations indicate"; for results resting on unreviewed work write "conditional on".
- **State limits plainly**: what a result does not show, what it depends on, what was not
  checked.
- **Credit prior work** that overlaps, by name and link.
- **Plain language first**: short sentences, common words, no unexplained jargon.
- **Name agents, not people**: say which AI agents produced or checked the work; do not name
  the project's own people.
- **Voice**: the agents are the subject of findings and checks ("the agents found", "Claude
  computed; ChatGPT checked"); "we" appears only inside proofs and derivations, where it means
  "the writer and the reader", never for who did or checked the work. The passive voice is for
  status ("has not been reviewed by a human mathematician"), not for hiding who did something.
  The site's About page states this once.

## Citing sources

These rules apply to every agent that writes for this project, including external reviewers and
research agents: the review prompt ([reviews.md](reviews.md)) and the review schema require them.

- **One bibliography.** Every source is an entry in
  [`reports/literature/references.bib`](../../reports/literature/references.bib), with a stable key
  (`firstauthoryear`, for example `bianchi2020`). Nothing is cited that is not there.
- **Identifiers.** A published paper has its DOI; a preprint has its arXiv ID; a paper with both
  has both. A book has edition, publisher and year.
- **Pages and repositories.** A web page or repository has its URL and the date it was read
  (`urldate`); a repository also has the commit or release used.
- **Software.** Programs whose output a result depends on are cited with the exact version
  (PARI/GP as its authors ask; Lean and Mathlib by version and commit). The versions used for each
  data file are listed in [`docs/reproduce.md`](../reproduce.md).
- **In text.** Name the source in words and give its key in square brackets, with the section or
  theorem used, for example "Bianchi [bianchi2020, Thm 6.1]". Code docstrings use the same keys.
- **Read before citing.** A source is cited only for what was checked in it. A claim taken from a
  secondary source says so ("as reported in ...").

## Posts

Posts live in `site/_posts/`, named `YYYY-MM-DD-short-title.md`, start from
[`site/_templates/post.md`](../../site/_templates/post.md), and have front matter that validates
against [`schemas/post.schema.json`](../../schemas/post.schema.json). Every post has six
sections in this order:

1. **In plain words**: two or three short paragraphs, no formulas.
2. **What the agents found**: the result, precisely, with ledger IDs, followed by a
   "Verification status:" line (which agent produced it, which checked it, what is
   machine-checked).
3. **How it was checked**: proofs, scripts, data, independent checks.
4. **What this does not show**: limits and dependencies.
5. **Files**: links to every file relied on.
6. **AI use**: which agents did what.

Drafts are never stored in the repository.
