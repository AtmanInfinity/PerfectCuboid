# License for text and data

**Text** (including `docs/`, `reports/`, `site/` and the Markdown files at the top level) and the
**results ledger** (`results/`) are licensed under the
[Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
You may share and adapt them for any purpose, provided you give appropriate credit, link to the
license, and indicate if changes were made.

**Data tables** (`data/`) computed by this project are dedicated to the public domain under
[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/), from release v0.2.0 on;
copies in earlier releases keep the license they were released under (CC BY 4.0). You may use them
for any purpose without conditions. If you use them in research, please cite the project
(`CITATION.cff`); that is a request, not a condition. Two kinds of files are exceptions:

- tables that contain data taken from the [LMFDB](https://www.lmfdb.org/), which licenses its data
  under CC BY-SA: `data/census/magma_validation_lmfdb.csv`, `data/census/magma_validation_lmfdb.jsonl`
  and `data/census/jobs/magma_validation_lmfdb.csv` are licensed under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/);
- the raw replies of the Magma online calculator, kept as received
  (`data/census/magma_descent_m101_150.jsonl`, `data/census/magma_isogenous_check_m101_150.jsonl`,
  `data/census/magma_descent_c24_m2_100.jsonl`),
  stay under CC BY 4.0.

Each file's license is stated in [`REUSE.toml`](../REUSE.toml), and in `data/datapackage.json` for
the data files.

Code and Lean proofs are licensed separately under the Apache License 2.0 (see `LICENSE`).
