# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""threshold.py - which cosine threshold should decide "meaning kept"?

Sweeps 0.60..0.95 against the human labels (labeller A). Positive = meaning kept.
FP = cosine passes a broken output (expensive: a wrong translation reaches the reader).
FN = cosine fails a good output (cheaper: an extra human check).
Recommended threshold = lowest cost, cost = FP_WEIGHT * FP + FN.
Usage: uv run threshold.py   -> results/threshold.png + results/threshold.md
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
FP_WEIGHT = 2
THRESHOLDS = [round(0.60 + 0.05 * i, 2) for i in range(8)]


def main() -> None:
    a_rows = {(r["text"], r["noise"], float(r["level"]), r["seed"]): r
              for r in csv.DictReader(open(ROOT / "results" / "A.csv", encoding="utf-8"))}
    human = [r for r in csv.DictReader(open(ROOT / "results" / "human_a.csv", encoding="utf-8-sig"))
             if r["human_kept"].strip()]
    truth = [h["human_kept"].strip().lower() in ("yes", "y", "כן") for h in human]
    cos = [float(a_rows[(h["text"], h["noise"], float(h["level"]), h["seed"])]["cosine_sim"])
           for h in human]
    lines = [f"human labels: {len(truth)} ({sum(truth)} kept / {len(truth) - sum(truth)} broken)",
             f"cost = {FP_WEIGHT} x FP + FN", "", "threshold  FP  FN  cost"]
    fps, fns, costs = [], [], []
    for t in THRESHOLDS:
        fp = sum(c >= t and not k for c, k in zip(cos, truth))
        fn = sum(c < t and k for c, k in zip(cos, truth))
        fps.append(fp)
        fns.append(fn)
        costs.append(FP_WEIGHT * fp + fn)
        lines.append(f"{t:>9.2f} {fp:>3} {fn:>3} {costs[-1]:>5}")
    best = THRESHOLDS[costs.index(min(costs))]
    lines += ["", f"recommended threshold: {best:.2f} (lowest cost; ties -> the lower threshold)"]
    text = "\n".join(lines)
    (ROOT / "results" / "threshold.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(THRESHOLDS, fps, marker="o", color="#9e2a2b", label="FP: broken output passes")
    ax.plot(THRESHOLDS, fns, marker="o", color="#2a6f97", label="FN: good output fails")
    ax.plot(THRESHOLDS, costs, "--", color="gray", label=f"cost = {FP_WEIGHT}*FP + FN")
    ax.axvline(best, color="black", lw=0.8)
    ax.annotate(f"chosen {best:.2f}", (best, max(costs)), xytext=(-78, -5), textcoords="offset points")
    ax.set_xlabel("cosine threshold")
    ax.set_ylabel(f"count (of {len(truth)} human-labelled rows)")
    ax.set_title("Choosing the cosine threshold against human labels")
    ax.grid(alpha=0.3)
    ax.legend(loc="center right")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "threshold.png", dpi=150)
    print("saved results/threshold.png, results/threshold.md")


if __name__ == "__main__":
    main()
