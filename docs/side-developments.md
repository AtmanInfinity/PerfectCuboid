# Side developments

Tools and findings from this project that may be useful elsewhere. Filing rules:
[conventions/layout.md](conventions/layout.md#side-developments).

| Item | Kind | Where | Status | Where to share, and why |
| --- | --- | --- | --- | --- |
| Certified non-vanishing of L(E, 1) | Tool | [`src/lcert/`](../src/lcert/), [`docs/math/certified-l-values.md`](math/certified-l-values.md) | Tested (known-answer tests; 1,283 curves certified) | In this repository's releases (Zenodo DOI). The formula is standard; the useful part is a small, tested implementation that runs where PARI's `ellL1` is slow. |
| Rank zero through the isogeny class | Tool | [`src/isogeny_rank.py`](../src/isogeny_rank.py) | Tested | In releases only; the method is standard. |
| PARI/GP: p-adic height depends on the model | Finding about other software | [`docs/notes/software/pari-ellpadicheight-model.md`](notes/software/pari-ellpadicheight-model.md) | Not reported | PARI bug tracker: the documentation promises results independent of the model, and other users would get wrong p-adic heights. |
