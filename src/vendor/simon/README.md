# Denis Simon's GP scripts (vendored, unmodified)

Rank computations for elliptic curves over number fields (`bnfellrank`, 2-descent), used through
`nf_rank` in `src/fiber_curves.py`.

- Author: Denis Simon. Copyright lines, as in the file headers: `ell.gp` Copyright (C) 2011 (version
  of 06/04/2011); `ellcommon.gp` and `qfsolve.gp` Copyright (C) 2014 (versions of 13/01/2014 and
  09/01/2014). `ell.gp` also contains code adapted by Peter Bruin in August 2014 to fix precision
  problems (the count of real roots, as its comment there says).
- License: each file states "Distributed under the terms of the GNU General Public License (GPL)",
  without a version number; under the GPL's own terms that allows any version. `COPYING` holds the
  GPL version 2 text. These files keep their own license. For the rest of this repository, which has
  different licenses for code and for text and data, see the License section of the repository's
  `README.md` and the file-by-file mapping in `REUSE.toml`.
- Source: the passagemath-pari wheel, version 10.8.17, on PyPI (path `sage/ext_data/pari/simon/`),
  fetched without an account. `tools/fetch_simon.py` re-downloads them and prints the checksums below,
  so the copies can be checked against the source at any time.
- Not modified. SHA-256:

```
f137f61c596b4d86c72c294b46bccb8743beac55e5373d74ec7265baaf708800  ell.gp
f0c55d072ca6bc8aa7c55255b353c8d72f4606e78d577dac41ed61d726436eb9  ellcommon.gp
739b6e06cb2c4b3e3adc7318bd327f3f5a3d9acef5fa2b52e68c34b85a0ac998  qfsolve.gp
```
