# Website style

The site (`site/`, built by GitHub Pages with Jekyll and the minima theme) uses one set of
colours, type and figure rules. The theme lives in `site/assets/main.scss`; figures in
`site/assets/img/`.

## Colours

| Role | Colour | Used for |
| --- | --- | --- |
| Ink | `#1d2433` | body text, edges in diagrams |
| Background | `#fbfaf7` | page |
| Primary blue | `#1f5f8b` | links, face diagonals, the main data series |
| Dark blue | `#123c5a` | headings, visited links, the first data category |
| Blue ramp | `#123c5a`, `#1f5f8b`, `#3d7fb0`, `#6a9fc8`, `#9dc0dc` | ordered categories in charts (the ranges of m) |
| Method colours | E3 curve `#332288`, pair curves `#88ccee`, E_2b curve `#44aa99`, isogenous curves `#117733`, pair L-values `#999933`, covering descent `#ddcc77`, covering L-values `#cc6677`, quadratic Chabauty `#882255` (Paul Tol's "muted" scheme) | one fixed colour per method in every chart (`tools/make_site_figures.py`) |
| Amber | `#c2711b` (lines), `#a25d14` (text) | the space diagonal, "open" status, the header rule |
| Grey | `#6b6b6b` text, `#9aa3ad` hidden lines, `#d9dee3` rules, `#e9ecef` open/undecided fills | secondary marks |

Blue and amber stay distinguishable for the common forms of colour blindness. Colour is never the
only cue: diagrams use dashes and line weight too, and charts label every category directly.

## Type

System sans-serif (`system-ui` and fallbacks), 17 px body, line height 1.6; headings semibold.

## Figures

- SVG, one file per figure, named in lowercase with hyphens (`perfect-cuboid.svg`).
- Every figure has alt text in the page and a caption that says what it shows; SVGs drawn by hand
  carry `<title>` and `<desc>`.
- Numbers in a figure come from files in the repository, by the code that draws it; charts follow
  the same rules as the project's other scientific figures (direct labels, smallest text 9 pt at
  the width shown).
- A figure is checked by rendering it at the size it is shown before it is committed.
- Figures shown on GitHub get a light background (a white card in hand-drawn SVGs; matplotlib's
  white figure background), so they stay readable in dark mode.
