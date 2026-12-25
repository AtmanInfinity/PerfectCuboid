"""Draw the site's progress chart from a fiber-status table (src/fiber_status.py).

    python3 tools/make_site_figures.py STATUS.csv site/assets/img/fibers-101-150.svg
    python3 tools/make_site_figures.py STATUS.csv site/assets/img/fibers-151-250.svg "151 ≤ m ≤ 250"
    python3 tools/make_site_figures.py --share STATUS_101_150.csv STATUS_151_250.csv site/assets/img/fibers-share.svg
    python3 tools/make_site_figures.py --map STATUS_101_150.csv STATUS_151_250.csv site/assets/img/fibers-map.svg
    python3 tools/make_site_figures.py --map-m100 STATUS_2_100.csv site/assets/img/fibers-map-m100.svg

Each fiber is counted once, under the first test in ORDER that settles it. Colours follow
docs/conventions/site.md. Needs matplotlib (version recorded in docs/reproduce.md).
"""
import csv
import sys

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt

# (label, test-name predicate, colour); the order decides which test a fiber is counted under.
# One fixed colour per method in every chart (Paul Tol's "muted" scheme, safe for colour-blind
# readers; docs/conventions/site.md), so a method has the same colour in each range's chart.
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
RANGE_COLOURS = ["#123c5a", "#6a9fc8", "#3d7fb0"]   # the site's blue ramp: 101-150, 151-250, both
INK = "#1d2433"


def counts(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    out = [0] * len(ORDER)
    for r in rows:
        tests = r["settled_by"].split()
        for i, (_, pred, _) in enumerate(ORDER):
            if any(pred(t) for t in tests):
                out[i] += 1
                break
    return out, len(rows)


def draw(path_in, path_out, range_label="101 ≤ m ≤ 150"):
    c, total = counts(path_in)
    settled = sum(c)
    plt.rcParams.update({
        "font.size": 9,
        "hatch.color": "#6b6b6b",
        "hatch.linewidth": 0.8,
        "svg.fonttype": "none",
        "svg.hashsalt": "fibers",
        "font.family": "DejaVu Sans",
    })
    fig, ax = plt.subplots(figsize=(7.8, 3.2))
    left = 0
    narrow_slots = []
    for (label, _, colour), k in zip(ORDER, c):
        if k == 0:
            continue
        ax.bar(left, 1, width=k, align="edge", color=colour, edgecolor=INK, linewidth=0.6)
        mid = left + k / 2
        if k >= 250:
            display = "covering\ndescent" if label == "covering descent" else label
            if total >= 4000 and k < 0.2 * total:  # the wider chart has narrower wide segments
                display = display.replace(" ", "\n", 1)
            ax.text(mid, 1.18, f"{display}\n{k:,}", ha="center", va="bottom", color=INK)
        else:
            narrow_slots.append((mid, label, k))
        left += k

    # Stagger narrow-segment callouts across clean tiers so labels never overlap or cross lines.
    n_narrow = len(narrow_slots)
    for idx, (mid, label, k) in enumerate(narrow_slots):
        if n_narrow == 4 and idx == 0:
            y_top, tx, ha, text = 2.35, mid - 15, "right", f"{label}\n{k:,}"
        elif n_narrow == 4 and idx == 1:
            y_top, tx, ha, text = 3.55, mid - 12, "right", f"{label} ({k:,})"
        elif n_narrow == 4 and idx == 2:
            y_top, tx, ha, text = 3.55, mid + 12, "left", f"covering L-values ({k:,})"
        elif n_narrow == 4 and idx == 3:
            y_top, tx, ha, text = 2.35, mid + 12, "left", f"quadratic\nChabauty ({k:,})"
        elif n_narrow == 3 and idx == 0:
            y_top, tx, ha, text = 2.35, mid - 15, "right", f"{label}\n{k:,}"
        elif n_narrow == 3 and idx == 1:
            y_top, tx, ha, text = 3.35, mid, "center", f"{label} ({k:,})"
        elif n_narrow == 3 and idx == 2:
            y_top, tx, ha, text = 2.35, total, "right", f"covering\nL-values ({k:,})"
        elif idx == n_narrow - 1 and mid > 0.85 * total:  # last callout near the right edge
            y_top, tx, ha, text = 3.35, mid - 12, "right", f"{label} ({k:,})"
        else:
            y_top = 2.45 + 0.8 * (idx % 2)
            tx = mid - 12 if idx == 0 else mid + 12
            ha = "right" if idx == 0 else "left"
            text = f"{label}\n{k:,}"
        ax.plot([mid, mid], [1.0, y_top - 0.06], color="#6b6b6b", linewidth=0.8)
        ax.text(tx, y_top, text, ha=ha, va="bottom", color=INK)

    open_n = total - settled
    ax.bar(left, 1, width=open_n, align="edge", color="#e9ecef", edgecolor=INK, linewidth=0.6,
           hatch="////")
    ax.text(total + 15, 1.18, f"open\n{open_n:,}", ha="left", va="bottom", color="#a25d14")
    ax.set_xlim(0, total)
    ax.set_ylim(0, 4.35)
    ax.set_yticks([])
    step = 500 if total < 4000 else 2000
    ticks = [t for t in range(0, total, step) if total - t > step / 3] + [total]
    ax.set_xticks(ticks, [f"{t:,}" for t in ticks])
    ax.set_xlabel(f"bins (fibers) with {range_label}", color=INK)
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title(f"{settled:,} of {total:,} bins are shown to hold no perfect cuboid; {open_n:,} are open",
                 loc="left", fontsize=9, color=INK)
    fig.savefig(path_out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    print(dict(zip([o[0] for o in ORDER], c)), "open", open_n)


def draw_map(paths, path_out):
    """Every bin (m, n) of the status tables as a small square at (m, n), coloured by the first method
    that settles it (the colours of ORDER); open bins are black squares."""
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none", "svg.hashsalt": "map",
                         "font.family": "DejaVu Sans"})
    pts = {i: ([], []) for i in range(len(ORDER))}
    open_pts = ([], [])
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                m, n, tests = int(r["m"]), int(r["n"]), r["settled_by"].split()
                for i, (_, pred, _) in enumerate(ORDER):
                    if any(pred(t) for t in tests):
                        pts[i][0].append(m)
                        pts[i][1].append(n)
                        break
                else:
                    open_pts[0].append(m)
                    open_pts[1].append(n)
    fig, ax = plt.subplots(figsize=(6.8, 4.2), layout="constrained")
    for i, (label, _, colour) in enumerate(ORDER):
        if pts[i][0]:
            ax.scatter(*pts[i], s=1.6, marker="s", color=colour, linewidths=0, label=f"{label} ({len(pts[i][0]):,})",
                       rasterized=True)
    ax.scatter(*open_pts, s=6, marker="s", color="#000000", linewidths=0, label=f"open ({len(open_pts[0]):,})", zorder=3)
    ax.set_xlabel("m", color=INK, style="italic")
    ax.set_ylabel("n", color=INK, style="italic")
    for side in ("right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title("Every bin (m, n) with 101 ≤ m ≤ 250, by the first test that shows it empty",
                 loc="left", fontsize=9, color=INK)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="s", linestyle="", markersize=6, color=c, label=f"{lab} ({len(pts[i][0]):,})")
               for i, (lab, _, c) in enumerate(ORDER) if pts[i][0]]
    handles.append(Line2D([], [], marker="s", linestyle="", markersize=6, color="#000000",
                          label=f"open ({len(open_pts[0]):,})"))
    leg = fig.legend(handles=handles, loc="outside right center", frameon=False, fontsize=8, handletextpad=0.3)
    for t in leg.get_texts():
        t.set_color(INK)
    fig.savefig(path_out, bbox_inches="tight", dpi=200, metadata={"Date": None})
    plt.close(fig)
    print("open", len(open_pts[0]), {ORDER[i][0]: len(pts[i][0]) for i in pts})


def draw_map_m100(path, path_out):
    """The bins with m <= 100: which ones this project re-proved, and how (E3 2-descent, R-008; E3
    certified L-value, R-010; other curves by descent or certified L-value, R-035), against those settled
    only in the literature (Peschmann, Cipollini)."""
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none", "svg.hashsalt": "map100",
                         "font.family": "DejaVu Sans"})
    groups = {"E3 by 2-descent (R-008)": ("#332288", [], []),
              "E3 by certified L-value (R-010)": ("#8a84cc", [], []),
              "other curves, rank 0 by descent (R-035)": ("#44aa99", [], []),
              "other curves, certified L-value (R-035)": ("#cc6677", [], []),
              "literature only:\nPeschmann, Cipollini": ("#d9dee3", [], [])}
    keys = list(groups)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            tests = r["settled_by"].split()
            if "e3_descent" in tests:
                k = keys[0]
            elif any(t.startswith("e3_") for t in tests):
                k = keys[1]
            elif any(t.endswith("_Lcert") for t in tests):
                k = keys[3]
            elif tests:
                k = keys[2]
            else:
                k = keys[4]
            groups[k][1].append(int(r["m"]))
            groups[k][2].append(int(r["n"]))
    fig, ax = plt.subplots(figsize=(6.8, 4.2), layout="constrained")
    for k, (colour, ms, ns) in groups.items():
        ax.scatter(ms, ns, s=7, marker="s", color=colour, linewidths=0, rasterized=True)
    ax.set_xlabel("m", color=INK, style="italic")
    ax.set_ylabel("n", color=INK, style="italic")
    for side in ("right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title("Every bin (m, n) with m ≤ 100, by how this project re-proved it",
                 loc="left", fontsize=9, color=INK)
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="s", linestyle="", markersize=6, color=c, label=f"{k} ({len(ms):,})")
               for k, (c, ms, _) in groups.items()]
    leg = fig.legend(handles=handles, loc="outside right center", frameon=False, fontsize=8, handletextpad=0.3)
    for t in leg.get_texts():
        t.set_color(INK)
    fig.savefig(path_out, bbox_inches="tight", dpi=200, metadata={"Date": None})
    plt.close(fig)
    print({k: len(v[1]) for k, v in groups.items()})


def draw_share(path_a, path_b, path_out):
    """Bar chart of the share of fibers settled in 101-150, 151-250 and both, from two status tables."""
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none", "svg.hashsalt": "share",
                         "font.family": "DejaVu Sans"})
    ca, ta = counts(path_a)
    cb, tb = counts(path_b)
    rows = [("101 ≤ m ≤ 150", sum(ca), ta), ("151 ≤ m ≤ 250", sum(cb), tb),
            ("101 ≤ m ≤ 250", sum(ca) + sum(cb), ta + tb)]
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    for i, ((label, s, t), colour) in enumerate(zip(rows, RANGE_COLOURS)):
        pct = 100 * s / t
        ax.bar(i, pct, width=0.6, color=colour, edgecolor=INK, linewidth=0.6)
        ax.text(i, pct + 2, f"{pct:.1f} %", ha="center", va="bottom", color=INK, fontweight="semibold")
        ax.text(i, pct / 2, f"{s:,}\nof {t:,}", ha="center", va="center",
                color="white" if i != 1 else INK)
    ax.set_xticks(range(3), [r[0] for r in rows])
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100 %"])
    ax.set_ylabel("share settled", color=INK)
    for side in ("right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title("Share of the bins (fibers) shown to hold no perfect cuboid", loc="left", fontsize=9, color=INK)
    fig.savefig(path_out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    print([(r[0], r[1], r[2], round(100 * r[1] / r[2], 1)) for r in rows])


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--share":
        draw_share(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == "--map-m100":
        draw_map_m100(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 4 and sys.argv[1] == "--map":
        draw_map(sys.argv[2:-1], sys.argv[-1])
    elif len(sys.argv) in (3, 4):
        draw(*sys.argv[1:])
    else:
        sys.exit(__doc__)
