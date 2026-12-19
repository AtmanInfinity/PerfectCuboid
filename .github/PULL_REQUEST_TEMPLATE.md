## Summary

<!-- Briefly describe what this pull request changes and why. -->

## Related Ledger IDs / Issues

<!-- List any affected result IDs (e.g., R-018), cycle numbers, or GitHub issue numbers. -->

## Checklist

- [ ] Followed [`docs/conventions/layout.md`](../docs/conventions/layout.md) and [`docs/conventions/commits.md`](../docs/conventions/commits.md) (Conventional Commits; `Assisted-by:` trailer included if AI-assisted).
- [ ] Followed [`docs/conventions/reports.md`](../docs/conventions/reports.md) and [`docs/conventions/agent-citizenship.md`](../docs/conventions/agent-citizenship.md) (no unlicensed third-party code/data copied; sources cited in `reports/literature/references.bib`).
- [ ] Updated `data/datapackage.json` (with keys and constraints) for any new or modified CSV tables.
- [ ] Regenerated derived surfaces (`python3 tools/build_results_page.py` and `python3 tools/build_discovery.py`) if ledger, data, schemas, or governance docs changed.
- [ ] Passed `python3 tools/check_all.py` locally (and `cd lean && lake build` if `lean/` changed).
- [ ] Did not claim to solve the perfect cuboid problem unless backed by a complete, axiom-clean, independently verified proof.
