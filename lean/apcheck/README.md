# Checked a_p certificates

A separate Lake package, with its own pins, for the proved check of a_p certificates described in
[`docs/math/ap-certificates.md`](../../docs/math/ap-certificates.md). It builds on
[verified-lcalc](https://github.com/khwilson/verified-lcalc) [wilson2026], whose theorem
`pointOrderTraceCheck_sound` (with TauCeti's proof of the Hasse bound) says that a point of large
enough order in E(F_p) fixes a_p. It is kept apart from the main project in `lean/` because
verified-lcalc needs a different Lean and Mathlib (`lean-toolchain`, `lake-manifest.json`).

| File | Proves |
| --- | --- |
| `APCheck/Fast.lean` | Runnable Jacobian doubling, addition and scalar multiplication, equal to Mathlib's group law (`dblXYZ'_eq`, `toAffine_add'`, `smul'_spec`, `map_smul3`) |
| `APCheck/Word.lean` | Residues mod p < 2^32 in a 64-bit word form a ring isomorphic to `ZMod p` (`toZMod_injective`, `Word.toZMod_mul`) |
| `APCheck/Check.lean` | `fastCheck` and `wordCheck` give the same answer as verified-lcalc's `pointOrderTraceCheck`, so they are sound (`fastCheck_sound`, `wordCheck_sound`) |
| `APCheck/Bench.lean` | A driver that counts accepted certificates; not a proof (its answers rest on the theorems above) |

Each proof file ends with `#print axioms`; a correct build prints only `propext`,
`Classical.choice` and `Quot.sound`.

Toolchain: Lean v4.37.0-rc1; verified-lcalc 38ab3f3, TauCeti e0e414c and Mathlib 31ce06e
(all pinned in `lake-manifest.json`). Build from this folder, using TauCeti's prebuilt cache:

```bash
export LAKE_CONFIG=$PWD/.lake/packages/VerifiedLmfdb/tools/tauceti-cache.toml
export LAKE_CACHE_DIR=$PWD/.lake/cache LAKE_ARTIFACT_CACHE=true LAKE_RESTORE_ARTIFACTS=true
lake update   # first time only: fetches the pinned packages
lake build
lake env lean APCheck/Check.lean   # prints the axioms
```

Speed (measured on 2 cores, primes near 10^9): `wordCheck` about 8.5 ms per prime,
verified-lcalc's own check about 2 ms. So the checker is used on samples of primes and on all
small primes, not on every prime of a long sum.
