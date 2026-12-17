# /// script
# requires-python = ">=3.10"
# dependencies = ["pandas", "matplotlib"]
# ///
"""plot.py (bonus) - quality vs noise, mean +- sd over texts and seeds, three metrics.

Usage: uv run plot.py --version A   -> results/noise-A.png
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
METRICS = [("cosine_sim", "cosine", "#2a6f97"),
           ("levenshtein_sim", "Levenshtein", "#e09f3e"),
           ("judge_norm", "judge score / 5", "#9e2a2b")]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="A")
    a = ap.parse_args()
    df = pd.read_csv(ROOT / "results" / f"{a.version}.csv")
    df["judge_norm"] = df["judge_score"] / 5
    clean = df[df["noise"] == "none"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, kind in zip(axes, ["char", "word"]):
        part = pd.concat([clean.assign(noise=kind), df[df["noise"] == kind]])
        g = part.groupby("level")
        for i, (col, label, color) in enumerate(METRICS):
            mean, sd = g[col].mean(), g[col].std()
            x = mean.index * 100 + (i - 1) * 0.8           # tiny offset so the bars do not hide
            ax.errorbar(x, mean, yerr=sd, marker="o", capsize=3, label=label, color=color)
        for lvl, n in g.size().items():                     # n under every point (blocked loops are missing)
            ax.annotate(f"n={n}", (lvl * 100, -0.02), ha="center", fontsize=7, color="dimgray")
        ax.set_title(f"{kind} noise")
        ax.set_xlabel("noise level (%)")
        ax.set_xticks([0, 10, 20, 30, 40, 50])
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("score (0-1): mean +- sd")
    axes[0].set_ylim(-0.05, 1.1)
    axes[1].legend(loc="upper right")
    n_texts, n_seeds = df["text"].nunique(), df["seed"].nunique()
    planned = n_texts * 11 * n_seeds
    fig.suptitle(f"Translation loop quality vs noise - {len(df)} of {planned} loops "
                 f"({n_texts} texts x 11 noise levels x {n_seeds} seeds; "
                 f"{planned - len(df)} blocked by the safety filter)")
    fig.tight_layout()
    out = ROOT / "results" / f"noise-{a.version}.png"
    fig.savefig(out, dpi=150)
    print(f"saved {out.relative_to(ROOT)}")
    table = df.groupby(["noise", "level"])[["cosine_sim", "levenshtein_sim", "judge_score"]]
    print(table.agg(["mean", "std"]).round(2).to_string())


if __name__ == "__main__":
    main()
