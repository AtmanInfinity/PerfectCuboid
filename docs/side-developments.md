# Side developments

Tools and findings from this project that may be useful elsewhere. Filing rules:
[conventions/layout.md](conventions/layout.md#side-developments).

| Item | Kind | Where | Status | Where to share, and why |
| --- | --- | --- | --- | --- |
| Certified non-vanishing of L(E, 1) | Tool | [`src/lcert/`](../src/lcert/), [`docs/math/certified-l-values.md`](math/certified-l-values.md) | Tested (known-answer tests; 1,305 curves certified) | In this repository's releases (Zenodo DOI). The formula is standard; the useful part is a small, tested implementation that runs where PARI's `ellL1` is slow. |
| Checked a_p certificates | Tool | [`docs/math/ap-certificates.md`](math/ap-certificates.md), [`lean/apcheck/`](../lean/apcheck/README.md) | Proved checks built (`wordCheck_sound`); used on samples; not yet fast enough for whole sums | When faster: in this repository's releases, and possibly offered upstream to verified-lcalc (a fast C finder for its existing point-order check). |
| Rank zero through the isogeny class | Tool | [`src/isogeny_rank.py`](../src/isogeny_rank.py) | Tested | In releases only; the method is standard. |
| PARI-free positive-witness 2-Selmer certifier | Tool | [`src/descent_cert.py`](../src/descent_cert.py), [`docs/math/isogeny-descent-certificates.md`](math/isogeny-descent-certificates.md) | Tested (Cremona curves, tamper resistance, 1,000+ cuboid curves certified) | In releases only; standard full 2-descent over $\mathbb{F}_2$ packaged as compact (~650-byte), PARI-free independently verifiable certificates. |
| PARI/GP: p-adic height depends on the model | Finding about other software | [`docs/notes/software/pari-ellpadicheight-model.md`](notes/software/pari-ellpadicheight-model.md) | Public note; not filed with PARI | The note itself is the public record. The PARI bug tracker would be the place for a report: the documentation promises results independent of the model, and other users would get wrong p-adic heights. |
