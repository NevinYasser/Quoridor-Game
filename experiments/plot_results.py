"""Build charts and a Markdown summary from measured CSVs, without rerunning games."""

import csv
from statistics import mean, median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .run_tournaments import MATCHES, RESULTS


def read(name):
    with (RESULTS / name).open(newline="") as f:
        return list(csv.DictReader(f))


def chart(title, ylabel):
    fig, ax = plt.subplots(figsize=(8.6, 4.5), layout="constrained")
    fig.set_facecolor("#fff8eb")
    ax.set_facecolor("#fff8eb")
    ax.set_title(title, loc="left", fontsize=17, fontfamily="serif", pad=18)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.grid(axis="y", alpha=0.22)
    ax.set_axisbelow(True)
    return fig, ax


def main():
    games, pruning, profiles = map(read, ("games.csv", "pruning.csv", "depth.csv"))
    lines = [
        "# Recorded results",
        "",
        (
            "Each row counts wins for the first named opponent. "
            "Greedy is the default Easy setting. Games stop at 200 plies."
        ),
        "",
        "| Match | Games | Wins | Losses | Draws | Win rate |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    labels, rates = [], []
    for a, b in MATCHES:
        group = [r for r in games if (r["a"], r["b"]) == (a, b)]
        n = len(group)
        wins = sum(r["winner"] == a for r in group)
        losses = sum(r["winner"] == b for r in group)
        labels.append(f"{a} vs {b}")
        rates.append(100 * wins / n)
        lines.append(
            f"| {labels[-1]} | {n} | {wins} | {losses} | {n - wins - losses} | {rates[-1]:.0f}% |"
        )
    fig, ax = chart("Alternating starts", "Win rate (%)")
    bars = ax.bar(labels, rates, color=["#b97937"] + ["#953626"] * 3, width=0.62)
    ax.bar_label(bars, fmt="%.0f%%", padding=4)
    for i, target in ((1, 70), (3, 90)):
        ax.hlines(target, i - 0.38, i + 0.38, color="#2a1712", lw=2)
        ax.text(
            i,
            target - 3,
            f"Target {target}%",
            ha="center",
            va="top",
            color="white" if rates[i] >= target else "black",
        )
    ax.set_ylim(0, 114)
    fig.savefig(RESULTS / "wins.png", dpi=155)
    plain, pruned, t1, t2 = [
        mean(float(r[k]) for r in pruning)
        for k in ("plain", "pruned", "plain_seconds", "pruned_seconds")
    ]
    fig, ax = chart("Search at depth three", "Mean nodes per position")
    bars = ax.bar(
        ["Minimax", "Ordered alpha-beta"],
        [plain, pruned],
        color=["#b97937", "#953626"],
        width=0.54,
    )
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_ylim(0, plain * 1.16)
    fig.savefig(RESULTS / "pruning.png", dpi=155)
    fig, ax = chart("Completed search depth against Greedy", "Depth (plies)")
    depths = []
    for r, color in zip(profiles, ("#953626", "#b97937")):
        values = list(map(int, r["depths"].split()))
        depths.extend(values)
        ax.plot(
            range(1, len(values) + 1),
            values,
            marker="o",
            label=r["starter"] + " starts",
            color=color,
        )
    ax.set_xlabel("Hard move number")
    ax.legend(frameon=False)
    fig.savefig(RESULTS / "depth.png", dpi=155)
    plt.close("all")
    peak = max(float(r["max_seconds"]) for r in games + profiles)
    hard = [int(d) for r in games for d in r["depths"].split()]
    lines.extend(
        [
            "",
            "![Win rates](wins.png)",
            "",
            (
                "Each pair of games starts with the same two random turns per player, "
                "then swaps sides. Plies exclude these opening turns."
            ),
            "",
            (
                f"Across {len(pruning)} positions at depth three, Minimax averaged {plain:,.1f} nodes "
                f"({1000 * t1:.1f} ms) and ordered alpha-beta averaged {pruned:,.1f} nodes "
                f"({1000 * t2:.1f} ms). Both returned the same score on every position. "
                f"Pruning saved {100 * (1 - pruned / plain):.1f}% of nodes. Ordering adds work per node, "
                "so runtime does not fall by exactly the same proportion."
            ),
            "",
            "![Pruning](pruning.png)",
            "",
            (
                f"Across {len(hard)} Hard turns in all tournament games, the mean completed "
                f"depth was {mean(hard):.2f} plies (median {median(hard):g}). The chart shows "
                f"two profile games. A forced result ends "
                f"search early. The longest Hard decision across the profiles and tournaments was {peak:.4f} s."
            ),
            "",
            "![Depth](depth.png)",
            "",
            "## Wall inventory sensitivity",
            "",
            (
                "With a higher inventory weight the search preserves a wall and moves the pawn. "
                "Coordinates below are zero-based. Rebuild the position with the indicated seed."
            ),
            "",
            "~~~",
            (RESULTS / "weights.txt").read_text().strip(),
            "~~~",
        ]
    )
    (RESULTS / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:10]))


if __name__ == "__main__":
    main()
