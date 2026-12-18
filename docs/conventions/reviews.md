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

The request never contains private material: drafts, plans, notes, or names of the project's
own people.

## The prompt

The request is sent with this prompt, unchanged except for the parts in angle brackets:

```
You are reviewing results of an open research project on the perfect cuboid problem.
Repository: <url> at commit <sha>. The attached request (JSON) lists the claims, files and
checksums.

For each claim:
1. Check it independently: recompute, reprove or find the error. Say what you ran or read.
2. Give a verdict: "confirmed", "disputed" or "unclear".
3. Give the evidence: files, commands, outputs, or sources with links.
4. Name any prior work that already contains the claim.

Answer as JSON that validates against review-response.schema.json (attached). Put any longer
explanation in a Markdown report next to it. State only what you checked; mark guesses as such.
```

## What comes back

A response that validates against [`schemas/review-response.schema.json`](../../schemas/review-response.schema.json),
plus any report and files. It is stored unchanged in `reports/reviews/<YYYY-MM-DD>-<reviewer>-<topic>/`
with `SHA256SUMS.txt`, and answered in `response.md` there. Each verdict is added to the
`checked_by` list of the result it concerns. A response that does not validate is still kept,
and noted as such in `response.md`.
