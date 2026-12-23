# Data files

Data files are described by [`data/datapackage.json`](../../data/datapackage.json), following the
[Frictionless Data Package](https://datapackage.org/) standard. It records, for each file,
its path, format, columns and their meaning, and its license. The automatic checks validate
every CSV file against it.

## Rules

- **Formats**: CSV (comma-separated, UTF-8, header row) for tables; JSON for nested data.
  No spreadsheets or binary formats.
- **Location**: one subfolder per topic (`data/census/`, `data/lvalues/`, `data/bricks/`).
- **Names**: lowercase with `_`; include the range covered (`m2_100`, `m101_150`).
- **Provenance**: every data file is produced by a script in `src/` and is listed as
  evidence in the results ledger with its checksum.
- **Numbers**: exact integers as integers; high-precision reals as strings with their stated
  precision; no rounding in stored data.
- **Changes**: a data file that supports a published result is not edited in place. A
  corrected version gets a new file name, and the ledger is updated in a `fix` commit.
- **Current lists**: the exception is `data/census/open_fibers_*.csv`, which always list the fibers
  still open after the latest result. Before a result changes one, the list it started from is
  copied to `data/census/jobs/undecided_after_<id>_<range>.csv`, and the earlier result's ledger
  evidence points to that copy, which is never edited.
- **Schema integrity**: every table in `datapackage.json` declares its CSV `dialect`,
  `primaryKey`, applicable `foreignKeys`, and field `constraints` (`required`, range bounds,
  or allowed `enum` values) so `frictionless validate` catches duplicate keys, orphaned rows,
  and out-of-domain values automatically.
- Every new file is added to `datapackage.json` in the same change.
