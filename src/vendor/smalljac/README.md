# smalljac, genus-1 sources (vendored, unmodified)

The genus-1 part of Andrew V. Sutherland's smalljac (Kedlaya–Sutherland), used by `src/lcert/sjgen.c`
to compute a_p for the certified L-value sums (`src/lcert`, chunks of primes above
`SMALLJAC_FROM`), where it is faster than `apgen.c` and gives byte-identical output
(`tests/test_lcert_sjgen.py`; `docs/performance.md`).

- Author: Andrew V. Sutherland. Copyright lines, as in the file headers: 2007, 2007–2008 and 2008.
- Source: the copy in psage, https://github.com/williamstein/psage, `psage/libs/smalljac`, commit
  `5adc61d280c949343b4ef661654611f01d8dcb19` (2017-07-22). Only the files the genus-1 build needs are
  here; none is changed.
- License: GPL-2.0-or-later, as each file states ("either version 2 of the License, or (at your
  option) any later version"). `COPYING` holds the GPL version 2 text. `src/lcert/sjgen.c` links these
  files and is GPL-2.0-or-later too; the rest of this repository keeps its own license.
- Build (done by `src/lcert/__init__.py`): `gcc -O3 -march=native -fcommon -DSMALLJAC_GENUS=1` with
  GMP. `-fcommon` is needed because the 2008 sources define globals in headers.
