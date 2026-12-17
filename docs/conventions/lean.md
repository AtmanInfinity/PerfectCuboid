# Lean proofs

The Lean project is in `lean/`. It follows the
[Mathlib style guide](https://leanprover-community.github.io/contribute/style.html) and
[naming conventions](https://leanprover-community.github.io/contribute/naming.html).

## Rules

- Every file builds without errors or `sorry`, and ends with `#print axioms` for each main
  theorem. Only `propext`, `Classical.choice` and `Quot.sound` are accepted.
- Each file begins with a docstring giving the statement in words and the source in the
  literature.
- Shared definitions live in one module and are imported, not repeated (work item F-A).
- Toolchain and Mathlib versions are pinned in `lean/lean-toolchain` and `lean/lakefile.toml`.
- A theorem used as evidence in the ledger is listed with its file and checksum.
