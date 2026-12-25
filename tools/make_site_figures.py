"""Draw the site's census figures from fiber-status tables (tools/build_status.py writes them).

    python3 tools/build_status.py st
    python3 tools/make_site_figures.py --bands site/assets/img/fibers-bands.svg st/status_m*.csv
    python3 tools/make_site_figures.py --map-m100 st/status_m2_100.csv site/assets/img/fibers-map-m2-100.svg
    python3 tools/make_site_figures.py --band 101 200 200 site/assets/img/fibers-map-m101-200.svg st/status_m*.csv
    python3 tools/make_site_figures.py --band 201 300 250 site/assets/img/fibers-map-m201-300.svg st/status_m*.csv

The census is shown in bands of 100 values of m. Each bin (fiber) is counted once, under the first test
in ORDER that settles it. A band's bins beyond the last m computed (the third number of --band) are
drawn as "not started". Colours follow docs/conventions/site.md. Needs matplotlib (version recorded in
docs/reproduce.md).
"""
import csv
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from fiber_curves import fibers

# (label, test-name predicate, colour); the order decides which test a fiber is counted under.
# One fixed colour per method in every chart (Paul Tol's "muted" scheme, safe for colour-blind
# readers; docs/conventions/site.md), so a method has the same colour in each band's chart.
ORDER = [
    ("E3 curve", lambda t: t.startswith("e3_"), "#332288"),
    ("pair curves", lambda t: t.startswith("pair_") and t.count("_") == 1, "#88ccee"),
    ("E_2b curve", lambda t: t in ("e2b_descent", "e2b_Lcert"), "#44aa99"),   # descent or L-value
    ("isogenous curves", lambda t: t.endswith("_iso"), "#117733"),
    ("pair L-values", lambda t: t.startswith("pair_") and t.endswith("_Lcert"), "#999933"),
    ("covering descent", lambda t: t.startswith("covering_") and not t.endswith("_Lcert") and not t.startswith("covering_qc_"), "#ddcc77"),
    ("covering L-values", lambda t: t.startswith("covering_") and t.endswith("_Lcert"), "#cc6677"),
    ("quadratic Chabauty", lambda t: t.startswith(("covering_qc_", "t2_qc_", "cross_qc_", "dual_t2_qc_", "cross_2b_qc_")), "#882255"),
]
INK = "#1d2433"
OPEN = "#000000"
NOT_STARTED = "#dfe3e8"     # light grey with a white outline: no test has been run on these bins yet
CLOSED = "#3d7fb0"          # the site's blue
EARLIER = "#e6a03c"      # amber: settled by earlier work, not yet re-proved here
OPEN_BAR = "#a25d14"
BANDS = [(2, 100), (101, 200), (201, 300)]


def _style(salt):
    plt.rcParams.update({"font.size": 11, "svg.fonttype": "none", "svg.hashsalt": salt,
                         "font.family": "DejaVu Sans"})


def read_status(paths):
    """(m, n) -> list of test names, from status tables (m, n, settled_by)."""
    out = {}
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                out[(int(r["m"]), int(r["n"]))] = r["settled_by"].split()
    return out


def method(tests):
    for i, (_, pred, _) in enumerate(ORDER):
        if any(pred(t) for t in tests):
            return i
    return None


def _legend(fig, handles):
    leg = fig.legend(handles=handles, loc="outside right center", frameon=False, fontsize=10, handletextpad=0.4)
    for t in leg.get_texts():
        t.set_color(INK)


def _axes(ax, m1, m2, title):
    ax.set_xlim(m1 - 1.5, m2 + 1.5)
    ax.set_ylim(0, m2 + 1)
    ax.set_xlabel("m", color=INK, style="italic")
    ax.set_ylabel("n", color=INK, style="italic")
    for side in ("right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title(title, loc="left", fontsize=12, color=INK)


def _square(n_points_wide):
    """Marker area (points²) so that neighbouring bins nearly touch in a 9-inch-wide plot."""
    side = 9 * 72 / n_points_wide * 0.82
    return side * side


def draw_band_map(paths, m1, m2, done_upto, path_out):
    """Every bin (m, n) with m1 <= m <= m2, coloured by the first method that settles it; open bins
    black; bins with m > done_upto, not yet computed, light grey."""
    _style(f"band{m1}")
    st = read_status(paths)
    groups = {i: ([], []) for i in range(len(ORDER))}
    open_pts, todo = ([], []), ([], [])
    for m, n in fibers(m1, m2):
        if m > done_upto:
            todo[0].append(m)
            todo[1].append(n)
            continue
        i = method(st[(m, n)])
        target = open_pts if i is None else groups[i]
        target[0].append(m)
        target[1].append(n)
    s = _square(m2 - m1 + 3)
    fig, ax = plt.subplots(figsize=(12, 8), layout="constrained")
    for i, (_, _, colour) in enumerate(ORDER):
        if groups[i][0]:
            ax.scatter(*groups[i], s=s, marker="s", color=colour, linewidths=0, rasterized=True)
    ax.scatter(*open_pts, s=s, marker="s", color=OPEN, linewidths=0, zorder=3, rasterized=True)
    if todo[0]:
        ax.scatter(*todo, s=s, marker="s", color=NOT_STARTED, edgecolors="white", linewidths=0.4, rasterized=True)
        ax.axvline(done_upto + 0.5, color="#6b6b6b", linewidth=1, linestyle="--")
    closed = sum(len(g[0]) for g in groups.values())
    done = closed + len(open_pts[0])
    title = f"Bins with {m1} ≤ m ≤ {m2}: {closed:,} of {done:,} computed shown empty, {len(open_pts[0]):,} open"
    if todo[0]:
        title += f"; {len(todo[0]):,} not started (m > {done_upto})"
    _axes(ax, m1, m2, title)
    handles = [Line2D([], [], marker="s", linestyle="", markersize=9, color=c, label=f"{lab} ({len(groups[i][0]):,})")
               for i, (lab, _, c) in enumerate(ORDER) if groups[i][0]]
    handles.append(Line2D([], [], marker="s", linestyle="", markersize=9, color=OPEN, label=f"open ({len(open_pts[0]):,})"))
    if todo[0]:
        handles.append(Line2D([], [], marker="s", linestyle="", markersize=9, color=NOT_STARTED,
                              markeredgecolor="#9aa3ad", label=f"not started ({len(todo[0]):,})"))
    _legend(fig, handles)
    fig.savefig(path_out, bbox_inches="tight", dpi=150, metadata={"Date": None})
    plt.close(fig)
    print(m1, m2, "closed", closed, "open", len(open_pts[0]), "not started", len(todo[0]))


def draw_map_m100(path, path_out):
    """The bins with m <= 100: which ones this project re-proved, and how, against those settled only in
    the literature (Cipollini; all 1,072 Peschmann fibers are re-proved here)."""
    _style("map100")
    groups = {"E3, 2-descent\n(R-008)": ("#332288", [], []),
              "E3, L-value\n(R-010)": ("#8a84cc", [], []),
              "other, descent\n(R-035)": ("#44aa99", [], []),
              "other, L-value\n(R-035, R-037)": ("#cc6677", [], []),
              "covering QC\n(R-037, R-044)": ("#882255", [], []),
              "literature only\n(Cipollini)": (EARLIER, [], [])}
    keys = list(groups)
    st = read_status([path])
    for (m, n), tests in st.items():
        if "e3_descent" in tests:
            k = keys[0]
        elif any(t.startswith("e3_") for t in tests):
            k = keys[1]
        elif any(t.endswith("_Lcert") for t in tests):
            k = keys[3]
        elif any(t.startswith("covering_qc_") for t in tests):
            k = keys[4]
        elif tests:
            k = keys[2]
        else:
            k = keys[5]
        groups[k][1].append(m)
        groups[k][2].append(n)
    s = _square(103)
    fig, ax = plt.subplots(figsize=(12, 8), layout="constrained")
    for k, (colour, ms, ns) in groups.items():
        ax.scatter(ms, ns, s=s, marker="s", color=colour, linewidths=0, rasterized=True)
    done = sum(len(v[1]) for k, v in groups.items() if k != keys[5])
    _axes(ax, 2, 100, f"Bins with 2 ≤ m ≤ 100: all settled by earlier work; {done:,} of {len(st):,} re-proved here")
    _legend(fig, [Line2D([], [], marker="s", linestyle="", markersize=9, color=c,
                         label=f"{k.splitlines()[0]} ({len(ms):,})\n{k.splitlines()[1]}")
                  for k, (c, ms, _) in groups.items()])
    fig.savefig(path_out, bbox_inches="tight", dpi=150, metadata={"Date": None})
    plt.close(fig)
    print({k.replace("\n", " "): len(v[1]) for k, v in groups.items()})


def draw_bands(paths, path_out, done_upto=250):
    """One bar per band of 100: closed, open and not started (for 2-100: re-proved here, and settled
    only by earlier work)."""
    _style("bands")
    st = read_status(paths)
    plt.rcParams["hatch.color"] = "#9aa3ad"
    fig, ax = plt.subplots(figsize=(12, 4.6))
    rows = []
    for y, (m1, m2) in enumerate(reversed(BANDS)):
        fs = fibers(m1, m2)
        total = len(fs)
        todo = sum(1 for m, _ in fs if m > done_upto)
        closed = sum(1 for f in fs if f[0] <= done_upto and st[f])
        opened = total - todo - closed
        parts = ([(closed, CLOSED, "re-proved here", "white"), (opened, EARLIER, "earlier work only", INK)] if m1 == 2 else
                 [(closed, CLOSED, "shown empty", "white"), (opened, OPEN_BAR, "open", "white"),
                  (todo, "white", "not started", INK)])
        left = 0
        for k, colour, label, txt in parts:
            if k:
                ax.barh(y, k, left=left, height=0.62, color=colour, edgecolor=INK, linewidth=0.6,
                        hatch="///" if label == "not started" else None)
                if k / total > 0.06:
                    ax.text(left + k / 2, y, f"{k:,}", ha="center", va="center", color=txt, fontsize=10)
            left += k
        rows.append(f"{m1}–{m2}\n({total:,} bins)")
        note = (f"{100 * closed / total:.1f} % re-proved here" if m1 == 2 else
                f"{100 * closed / (total - todo):.1f} % of the {total - todo:,} computed")
        ax.text(total * 1.01, y, note, va="center", ha="left", color=INK, fontsize=10)
    ax.set_yticks(range(len(BANDS)), rows)
    ax.set_xlim(0, max(len(fibers(*b)) for b in BANDS) * 1.3)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.set_xlabel("bins (fibers)", color=INK)
    for side in ("right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title("The census in bands of 100 values of m", loc="left", fontsize=12, color=INK)
    from matplotlib.patches import Patch
    handles = [Patch(facecolor=CLOSED, edgecolor=INK, label="shown empty (2–100: re-proved here)"),
               Patch(facecolor=EARLIER, edgecolor=INK, label="2–100: settled by earlier work only"),
               Patch(facecolor=OPEN_BAR, edgecolor=INK, label="open"),
               Patch(facecolor="white", edgecolor=INK, hatch="///", label="not started")]
    leg = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, -0.22), ncols=4, frameon=False, fontsize=10)
    for t in leg.get_texts():
        t.set_color(INK)
    fig.savefig(path_out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "--bands":
        draw_bands(a[2:], a[1])
    elif len(a) == 3 and a[0] == "--map-m100":
        draw_map_m100(a[1], a[2])
    elif len(a) >= 6 and a[0] == "--band":
        draw_band_map(a[5:], int(a[1]), int(a[2]), int(a[3]), a[4])
    else:
        sys.exit(__doc__)
