# Lean proofs

The Lean project is in `lean/`. It follows the
[Mathlib style guide](https://leanprover-community.github.io/contribute/style.html) and
[naming conventions](https://leanprover-community.github.io/contribute/naming.html).

## Rules

- Every file builds without errors or `sorry`, and ends with `#print axioms` for each main
  theorem. Only `propext`, `Classical.choice` and `Quot.sound` are accepted.
  The one exception is a Palomar `Challenge.lean` (`lean/Palomar/<Entry>/`), whose statement ends
  in a deliberate `sorry`; its `Solution.lean` follows the rule.
- Each file begins with a docstring giving the statement in words and the source in the
  literature.
- Each file uses the Lean module system: an ordinary comment may come first, then `module`,
  `public import` lines, and `@[expose] public section`; module documentation (`/-! ... -/`) goes
  after the header. The registry Palomar requires this of every `.lean` file in a repository.
- Shared definitions live in one module and are imported, not repeated (work item F-A).
- Toolchain and Mathlib versions are pinned in `lean/lean-toolchain` and `lean/lakefile.toml`.
- A proof that depends on a library with other pins lives in its own Lake package in a subfolder
  of `lean/`, with its own `lean-toolchain`, `lakefile.toml`, `lake-manifest.json` and README
  (`lean/apcheck/`: verified-lcalc, TauCeti and their Mathlib). The main project never imports it.
- A theorem used as evidence in the ledger is listed with its file and checksum.
