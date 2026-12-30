"""Draw the site's census figures from fiber-status tables (tools/build_status.py writes them).

    python3 tools/build_status.py st
    python3 tools/make_site_figures.py --bands site/assets/img/fibers-bands.svg st/status_m*.csv
    python3 tools/make_site_figures.py --map-m100 st/status_m2_100.csv site/assets/img/fibers-map-m2-100.svg
    python3 tools/make_site_figures.py --band 101 200 200 site/assets/img/fibers-map-m101-200.svg st/status_m*.csv
    python3 tools/make_site_figures.py --band 201 300 300 site/assets/img/fibers-map-m201-300.svg st/status_m*.csv
    python3 tools/make_site_figures.py --method-bar 2 100 100 site/assets/img/fibers-methods-m2-100.svg st/status_m*.csv
    python3 tools/make_site_figures.py --method-bar 101 200 200 site/assets/img/fibers-methods-m101-200.svg st/status_m*.csv
    python3 tools/make_site_figures.py --method-bar 201 300 300 site/assets/img/fibers-methods-m201-300.svg st/status_m*.csv

The census is shown in bands of 100 values of m. Each bin (fiber) is counted once, under the first test
in ORDER that settles it. A band's bins beyond the last m computed (the third number of --band or
--method-bar) are drawn as "not started". Colours follow docs/conventions/site.md. Needs matplotlib
(version recorded in docs/reproduce.md).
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
    ("quadratic Chabauty", lambda t: t.startswith(("covering_qc", "t2_qc", "cross_qc", "dual_t2_qc", "cross_2b_qc", "h_qc")), "#882255"),
]
INK = "#1d2433"
OPEN = "#000000"
NOT_STARTED = "#dfe3e8"     # light grey with a white outline: no test has been run on these bins yet
CLOSED = "#3d7fb0"          # the site's blue
EARLIER = "#e6a03c"      # amber: settled by earlier work, not yet re-proved here
OPEN_BAR = "#a25d14"
BANDS = [(2, 100), (101, 200), (201, 300)]



def _save(fig, path_out, **kw):
    """Save the figure and strip trailing spaces from each line (matplotlib leaves them in SVG)."""
    fig.savefig(path_out, **kw)
    p = Path(path_out)
    if p.suffix == ".svg":
        text = p.read_text(encoding="utf-8")
        p.write_text("\n".join(line.rstrip() for line in text.split("\n")), encoding="utf-8")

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
    _save(fig, path_out, bbox_inches="tight", pad_inches=0.22, dpi=150, metadata={"Date": None})
    plt.close(fig)
    print(m1, m2, "closed", closed, "open", len(open_pts[0]), "not started", len(todo[0]))


def draw_map_m100(path, path_out):
    """The bins with m <= 100 coloured by the exact same 8-method Paul Tol ORDER palette used in
    every other band map and method bar chart, with the remaining Cipollini-only bins in EARLIER."""
    _style("map100")
    st = read_status([path])
    groups = {i: ([], []) for i in range(len(ORDER))}
    earlier_pts = ([], [])
    for (m, n), tests in st.items():
        i = method(tests)
        target = earlier_pts if i is None else groups[i]
        target[0].append(m)
        target[1].append(n)
    s = _square(103)
    fig, ax = plt.subplots(figsize=(12, 8), layout="constrained")
    for i, (_, _, colour) in enumerate(ORDER):
        if groups[i][0]:
            ax.scatter(*groups[i], s=s, marker="s", color=colour, linewidths=0, rasterized=True)
    if earlier_pts[0]:
        ax.scatter(*earlier_pts, s=s, marker="s", color=EARLIER, linewidths=0, zorder=3, rasterized=True)
    done = sum(len(g[0]) for g in groups.values())
    _axes(ax, 2, 100, f"Bins with 2 ≤ m ≤ 100: all settled by earlier work; {done:,} of {len(st):,} re-proved here")
    handles = [Line2D([], [], marker="s", linestyle="", markersize=9, color=c, label=f"{lab} ({len(groups[i][0]):,})")
               for i, (lab, _, c) in enumerate(ORDER) if groups[i][0]]
    if earlier_pts[0]:
        handles.append(Line2D([], [], marker="s", linestyle="", markersize=9, color=EARLIER,
                              label=f"earlier work only\n(Cipollini) ({len(earlier_pts[0]):,})"))
    _legend(fig, handles)
    _save(fig, path_out, bbox_inches="tight", pad_inches=0.22, dpi=150, metadata={"Date": None})
    plt.close(fig)
    print({lab: len(groups[i][0]) for i, (lab, _, _) in enumerate(ORDER)}, "earlier", len(earlier_pts[0]))


def draw_bands(paths, path_out, done_upto=None):
    """One bar per band of 100: closed, open and not started (for 2-100: re-proved here, and settled
    only by earlier work), sharing the exact EARLIER, OPEN and NOT_STARTED colours with the maps
    and method bar charts. Bins beyond done_upto count as not started; by default done_upto is the
    largest m in the status tables, so the chart cannot fall behind the census."""
    _style("bands")
    st = read_status(paths)
    if done_upto is None:
        done_upto = max(m for m, _ in st)
    plt.rcParams["hatch.color"] = "#9aa3ad"
    fig, ax = plt.subplots(figsize=(12, 4.6))
    rows = []
    for y, (m1, m2) in enumerate(reversed(BANDS)):
        fs = fibers(m1, m2)
        total = len(fs)
        todo = sum(1 for m, _ in fs if m > done_upto)
        closed = sum(1 for f in fs if f[0] <= done_upto and st.get(f))
        opened = total - todo - closed
        parts = ([(closed, CLOSED, "re-proved here", "white"), (opened, EARLIER, "earlier work only", INK)] if m1 == 2 else
                 [(closed, CLOSED, "shown empty", "white"), (opened, OPEN, "open", "white"),
                  (todo, NOT_STARTED, "not started", INK)])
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
               Patch(facecolor=EARLIER, edgecolor=INK, label="2–100: earlier work only"),
               Patch(facecolor=OPEN, edgecolor=INK, label="open"),
               Patch(facecolor=NOT_STARTED, edgecolor=INK, hatch="///", label="not started")]
    leg = ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.45, -0.22), ncols=4, frameon=False, fontsize=10)
    for t in leg.get_texts():
        t.set_color(INK)
    _save(fig, path_out, bbox_inches="tight", pad_inches=0.22, metadata={"Date": None})
    plt.close(fig)


def _wrap_label(label, frac):
    """Wrap multi-word labels onto two lines when the segment is moderately narrow."""
    if label == "covering descent" and frac < 0.22:
        return "covering\ndescent"
    if label == "isogenous curves" and frac < 0.16:
        return "isogenous\ncurves"
    if label == "quadratic Chabauty":
        return "quadratic\nChabauty"
    if label == "covering L-values":
        return "covering\nL-values"
    if label == "pair L-values":
        return "pair\nL-values"
    return label


def draw_method_bar(paths, m1, m2, done_upto, path_out):
    """Stacked horizontal bar chart of a 100-wide band broken down by the first settling method in ORDER,
    using the exact same Paul Tol muted colours across every band (revised from v0.3.0)."""
    _style(f"methodbar{m1}")
    plt.rcParams.update({"font.size": 9.5, "hatch.color": "#6b6b6b", "hatch.linewidth": 0.7})
    st = read_status(paths)
    fs = [f for f in fibers(m1, m2) if f[0] <= done_upto]
    todo = sum(1 for f in fibers(m1, m2) if f[0] > done_upto)
    total = len(fs)
    c = [0] * len(ORDER)
    for f in fs:
        idx = method(st[f])
        if idx is not None:
            c[idx] += 1
    settled = sum(c)
    open_n = total - settled
    is_m100 = m1 == 2

    fig, ax = plt.subplots(figsize=(9.6, 3.35))
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    # Place wide segments directly above the bar; gather narrow segments for staggered leader lines.
    left = 0
    wide = []
    narrow_left = []   # before covering descent (indices < 5)
    narrow_right = []  # after covering descent (indices >= 5)
    for i, ((label, _, colour), k) in enumerate(zip(ORDER, c)):
        if k == 0:
            continue
        ax.bar(left, 1.0, width=k, align="edge", color=colour, edgecolor=INK, linewidth=0.6)
        mid = left + k / 2
        frac = k / total
        if frac >= 0.09:
            wide.append((mid, label, k, frac))
        elif i < 5:
            narrow_left.append((mid, label, k, frac))
        else:
            narrow_right.append((mid, label, k, frac))
        left += k

    # Direct labels for wide segments.
    for mid, label, k, frac in wide:
        ax.text(mid, 1.14, f"{_wrap_label(label, frac)}\n{k:,}", ha="center", va="bottom",
                color=INK, fontsize=9.5, linespacing=1.18)

    # Staggered callouts for narrow segments left of covering descent (isogenous curves, pair L-values).
    pad = total * 0.008
    if len(narrow_left) == 1:
        mid, label, k, _ = narrow_left[0]
        ax.plot([mid, mid], [1.0, 2.28], color="#6b6b6b", linewidth=0.8)
        ax.text(mid, 2.34, f"{label}\n({k:,})", ha="center", va="bottom",
                color=INK, fontsize=9.5, linespacing=1.15)
    elif len(narrow_left) == 2:
        # Leftmost lower, second higher; both aligned right into open space above E_2b / pair curves.
        (m_a, l_a, k_a, _), (m_b, l_b, k_b, _) = narrow_left
        ax.plot([m_a, m_a], [1.0, 2.20], color="#6b6b6b", linewidth=0.8)
        ax.text(m_a - pad, 2.26, f"{l_a} ({k_a:,})", ha="right", va="bottom",
                color=INK, fontsize=9.5)
        ax.plot([m_b, m_b], [1.0, 2.86], color="#6b6b6b", linewidth=0.8)
        ax.text(m_b - pad, 2.92, f"{l_b} ({k_b:,})", ha="right", va="bottom",
                color=INK, fontsize=9.5)
    else:
        for idx, (mid, label, k, _) in enumerate(narrow_left):
            y_top = 2.26 + 0.72 * idx
            ax.plot([mid, mid], [1.0, y_top - 0.05], color="#6b6b6b", linewidth=0.8)
            ax.text(mid - pad, y_top, f"{label} ({k:,})", ha="right", va="bottom",
                    color=INK, fontsize=9.5)

    # Staggered callouts for narrow segments right of covering descent (covering L-values, QC).
    if len(narrow_right) == 1:
        mid, label, k, _ = narrow_right[0]
        ax.plot([mid, mid], [1.0, 2.28], color="#6b6b6b", linewidth=0.8)
        ax.text(mid - pad, 2.34, f"{label} ({k:,})", ha="right", va="bottom",
                color=INK, fontsize=9.5)
    elif len(narrow_right) == 2:
        # Lift covering L-values above pair L-values when both clusters are stacked (2-100).
        y_cov = 3.44 if len(narrow_left) >= 2 else 3.06
        (m_a, l_a, k_a, _), (m_b, l_b, k_b, _) = narrow_right
        ax.plot([m_a, m_a], [1.0, y_cov - 0.06], color="#6b6b6b", linewidth=0.8)
        ax.text(m_a - pad, y_cov, f"{l_a} ({k_a:,})", ha="right", va="bottom",
                color=INK, fontsize=9.5)
        ax.plot([m_b, m_b], [1.0, 2.20], color="#6b6b6b", linewidth=0.8)
        ax.text(m_b + pad, 2.26, f"{_wrap_label(l_b, 0.01)} ({k_b:,})", ha="left", va="bottom",
                color=INK, fontsize=9.5, linespacing=1.15)
    else:
        for idx, (mid, label, k, _) in enumerate(narrow_right):
            y_top = 2.26 + 0.72 * idx
            ax.plot([mid, mid], [1.0, y_top - 0.05], color="#6b6b6b", linewidth=0.8)
            ax.text(mid - pad, y_top, f"{label} ({k:,})", ha="right", va="bottom",
                    color=INK, fontsize=9.5)

    # Trailing bar: earlier work only (for 2-100, EARLIER) or open (for 101-200 / 201-250, OPEN).
    if open_n > 0:
        if is_m100:
            ax.bar(left, 1.0, width=open_n, align="edge", color=EARLIER, edgecolor=INK,
                   linewidth=0.6, hatch="////")
            ax.text(total + total * 0.014, 1.05, f"earlier work\nonly ({open_n:,})", ha="left",
                    va="top", color=OPEN_BAR, fontsize=9.5, linespacing=1.15)
        else:
            ax.bar(left, 1.0, width=open_n, align="edge", color=OPEN, edgecolor=INK,
                   linewidth=0.6)
            ax.text(total + total * 0.014, 1.05, f"open\n{open_n:,}", ha="left",
                    va="top", color=INK, fontsize=9.5, fontweight="bold", linespacing=1.15)

    ax.set_xlim(0, total)
    ax.set_ylim(0, 4.10)
    ax.set_yticks([])
    step = 500 if total < 4000 else 1000
    ticks = [t for t in range(0, total, step) if total - t > step / 3] + [total]
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks])
    ax.tick_params(axis="x", labelsize=9.5, colors=INK)

    if is_m100:
        xlabel = f"bins (fibers) with {m1} ≤ m ≤ {m2}"
        title = (f"{m1} ≤ m ≤ {m2}: {settled:,} of {total:,} bins re-proved here by method; "
                 f"{open_n:,} settled by earlier work only (Cipollini)")
    elif todo > 0:
        xlabel = f"computed bins (fibers) with {m1} ≤ m ≤ {done_upto} (of {total + todo:,} in {m1}–{m2})"
        title = (f"{m1} ≤ m ≤ {done_upto} (of {m1}–{m2}): {settled:,} of {total:,} shown empty by method; "
                 f"{open_n:,} open, {todo:,} not started (m > {done_upto})")
    else:
        xlabel = f"bins (fibers) with {m1} ≤ m ≤ {m2}"
        title = f"{m1} ≤ m ≤ {m2}: {settled:,} of {total:,} bins shown empty by method; {open_n:,} open"

    ax.set_xlabel(xlabel, color=INK, fontsize=10, labelpad=6)
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title(title, loc="left", fontsize=10.5, color=INK, pad=10)
    _save(fig, path_out, bbox_inches="tight", pad_inches=0.22, dpi=150, metadata={"Date": None})
    plt.close(fig)
    print(f"method-bar {m1}-{done_upto}:", dict(zip([o[0] for o in ORDER], c)),
          "tail", open_n, "not_started", todo)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 3 and a[0] == "--bands":
        draw_bands(a[2:], a[1])
    elif len(a) == 3 and a[0] == "--map-m100":
        draw_map_m100(a[1], a[2])
    elif len(a) >= 6 and a[0] == "--band":
        draw_band_map(a[5:], int(a[1]), int(a[2]), int(a[3]), a[4])
    elif len(a) >= 6 and a[0] == "--method-bar":
        draw_method_bar(a[5:], int(a[1]), int(a[2]), int(a[3]), a[4])
    else:
        sys.exit(__doc__)
