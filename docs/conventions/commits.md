# Commit messages

Commit messages follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/).
They are checked automatically with [commitlint](https://commitlint.js.org/) using
`.github/commitlint.config.mjs`.

## Format

```
<type>(<scope>): <summary>

<body: optional, plain factual sentences about what changed and why>

Refs: R-009, R-011
Assisted-by: <tool>:<model>
```

## Types

| Type | Use for |
| --- | --- |
| `results` | records added or changed in `results/ledger.json` |
| `data` | files in `data/` |
| `proof` | Lean proofs in `lean/` |
| `feat` | new research code in `src/` |
| `docs` | documentation and reports |
| `site` | website pages and posts |
| `fix` | a correction to something already published |
| `review` | a review of this project by others, or a literature review, and the response to it |
| `ci` | workflows and checks |
| `chore` | maintenance that changes no content (renames, formatting) |

## Rules

- **Scope** (optional) names the topic: `census`, `lvalues`, `ledger`, `lean`, `readme`.
- **Summary**: imperative mood ("add", "correct"), lowercase, no final full stop, at most
  72 characters including the type.
- **Refs**: ledger IDs affected, if any.
- **Assisted-by**: one line for each AI agent that did the work, in the form
  `Assisted-by: Claude:claude-opus-5-5`. AI agents are never listed as co-authors.
- Messages describe content only. They never mention drafts, plans, private matters or the
  project's own people, and never claim more than the ledger's status tags.
- Published history is not rewritten. Mistakes are corrected with a new `fix` commit.
- Every agent named in `Assisted-by` names its model; reviewers' models and settings are also
  recorded in the review (see [reviews.md](reviews.md)).

## Checking before committing

`tools/check_commits.py` applies these rules (the type list and length come from
`.github/commitlint.config.mjs`, which CI uses). Enable it as a commit hook once per clone with
`git config core.hooksPath tools/hooks`, so a message that breaks a rule is refused at commit
time. `tools/check_all.py` runs it together with every other repository check.

## Examples

```
results(lvalues): add l-value test for undecided fibers

Refs: R-010, R-011
Assisted-by: Claude:claude-opus-5-5
```

```
fix(ledger): restate novelty and credit prior work
```
