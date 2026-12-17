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

## Posts

Posts live in `site/_posts/`, named `YYYY-MM-DD-short-title.md`, start from
[`site/_templates/post.md`](../../site/_templates/post.md), and have front matter that validates
against [`schemas/post.schema.json`](../../schemas/post.schema.json). Every post has six
sections in this order:

1. **In plain words**: two or three short paragraphs, no formulas.
2. **What we found**: the result, precisely, with ledger IDs.
3. **How it was checked**: proofs, scripts, data, independent checks.
4. **What this does not show**: limits and dependencies.
5. **Files**: links to every file relied on.
6. **AI use**: which agents did what.

Drafts are never stored in the repository.
