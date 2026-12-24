"""Draw the site's progress chart from a fiber-status table (src/fiber_status.py).

    python3 tools/make_site_figures.py STATUS.csv site/assets/img/fibers-101-150.svg
    python3 tools/make_site_figures.py STATUS.csv site/assets/img/fibers-151-250.svg "151 ≤ m ≤ 250"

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
    ("E_2b curve", lambda t: t in ("e2b_descent", "e2b_Lcert"), "#3d7fb0"),   # descent or L-value
    ("isogenous curves", lambda t: t.endswith("_iso"), "#6a9fc8"),
    ("pair L-values", lambda t: t.startswith("pair_") and t.endswith("_Lcert"), "#9dc0dc"),
    ("covering descent", lambda t: t.startswith("covering_") and not t.endswith("_Lcert") and not t.startswith("covering_qc_"), "#2b6f9e"),
    ("covering L-values", lambda t: t.startswith("covering_") and t.endswith("_Lcert"), "#b9d4e8"),
    ("quadratic Chabauty", lambda t: t.startswith(("covering_qc_", "t2_qc_", "cross_qc_", "dual_t2_qc_", "cross_2b_qc_")), "#4d89b3"),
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


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    draw(*sys.argv[1:])
