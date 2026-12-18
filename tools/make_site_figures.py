"""Draw the site's progress chart from a fiber-status table (src/fiber_status.py).

    python3 tools/make_site_figures.py STATUS.csv site/assets/img/fibers-101-150.svg

Each fiber is counted once, under the first test in ORDER that settles it. Colours follow
docs/conventions/site.md. Needs matplotlib (version recorded in docs/reproduce.md).
"""
import csv
import sys

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt

# (label, test-name predicate, colour); the order decides which test a fiber is counted under
ORDER = [
    ("E3 curve", lambda t: t.startswith("e3_"), "#123c5a"),
    ("pair curves", lambda t: t.startswith("pair_") and t.count("_") == 1, "#1f5f8b"),
    ("E_2b curve", lambda t: t == "e2b_descent", "#3d7fb0"),
    ("isogenous curves", lambda t: t.endswith("_iso"), "#6a9fc8"),
    ("certified L-values", lambda t: t.endswith("_Lcert"), "#9dc0dc"),
]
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


def draw(path_in, path_out):
    c, total = counts(path_in)
    settled = sum(c)
    plt.rcParams.update({"font.size": 9, "hatch.color": "#6b6b6b", "hatch.linewidth": 0.8, "svg.fonttype": "none", "svg.hashsalt": "fibers",
                         "font.family": "DejaVu Sans"})
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    left, narrow = 0, 0
    for (label, _, colour), k in zip(ORDER, c):
        ax.bar(left, 1, width=k, align="edge", color=colour, edgecolor=INK, linewidth=0.6)
        mid = left + k / 2
        if k >= 300:                                   # wide segment: label centred above it
            ax.text(mid, 1.25, f"{label}\n{k:,}", ha="center", va="bottom", color=INK)
        elif k >= 200:                                 # medium: right-aligned, clear of its left neighbour
            ax.text(left + k - 8, 1.25, f"{label}\n{k:,}", ha="right", va="bottom", color=INK)
        else:                                          # thin segment: higher label with a leader line
            ax.plot([mid, mid], [1.0, 2.55], color="#6b6b6b", linewidth=0.8)
            ax.text(mid + (-12 if narrow == 0 else 12), 2.6, f"{label}\n{k:,}",
                    ha="right" if narrow == 0 else "left", va="bottom", color=INK)
            narrow += 1
        left += k
    ax.bar(left, 1, width=total - settled, align="edge", color="#e3e8ef", edgecolor=INK, linewidth=0.6,
           hatch="////")
    ax.text(left + (total - settled) / 2, 1.25, f"open\n{total - settled:,}", ha="center", va="bottom", color=INK)
    ax.set_xlim(0, total)
    ax.set_ylim(0, 3.6)
    ax.set_yticks([])
    ax.set_xticks([0, 500, 1000, 1500, 2000, total], ["0", "500", "1,000", "1,500", "2,000", f"{total:,}"])
    ax.set_xlabel("bins (fibers) with 101 ≤ m ≤ 150", color=INK)
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.set_title(f"{settled:,} of {total:,} bins are shown to hold no perfect cuboid; {total - settled:,} are open",
                 loc="left", fontsize=9, color=INK)
    fig.savefig(path_out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    print(dict(zip([o[0] for o in ORDER], c)), "open", total - settled)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    draw(*sys.argv[1:])
