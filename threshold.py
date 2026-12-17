# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""threshold.py - which cosine threshold should decide "meaning kept"?

Sweeps 0.60..0.99 in steps of 0.01 against the human labels (labeller A). Positive = meaning kept.
FP = cosine passes a broken output (expensive: a wrong translation reaches the reader).
FN = cosine fails a good output (cheaper: an extra human check).
cost = FP_WEIGHT * FP + FN. The recommended threshold is the MIDDLE of the lowest-cost range
(not its edge): halfway between the highest-cosine broken output and the next kept one.
Sensitivity: the same choice with FP weights 1, 2 and 3.
Usage: uv run threshold.py   -> results/threshold.png + results/threshold.md
"""
import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
FP_WEIGHT = 2
THRESHOLDS = [round(0.60 + 0.01 * i, 2) for i in range(40)]          # 0.60 .. 0.99


def sweep(cos: list[float], truth: list[bool], weight: int):
    fps = [sum(c >= t and not k for c, k in zip(cos, truth)) for t in THRESHOLDS]
    fns = [sum(c < t and k for c, k in zip(cos, truth)) for t in THRESHOLDS]
    costs = [weight * fp + fn for fp, fn in zip(fps, fns)]
    best_ts = [t for t, c in zip(THRESHOLDS, costs) if c == min(costs)]
    middle = best_ts[len(best_ts) // 2]
    return fps, fns, costs, best_ts, middle


def main() -> None:
    a_rows = {(r["text"], r["noise"], float(r["level"]), r["seed"]): r
              for r in csv.DictReader(open(ROOT / "results" / "A.csv", encoding="utf-8"))}
    human = [r for r in csv.DictReader(open(ROOT / "results" / "human_a.csv", encoding="utf-8-sig"))
             if r["human_kept"].strip()]
    truth = [h["human_kept"].strip().lower() in ("yes", "y", "כן") for h in human]
    cos = [float(a_rows[(h["text"], h["noise"], float(h["level"]), h["seed"])]["cosine_sim"])
           for h in human]
    fps, fns, costs, best_ts, best = sweep(cos, truth, FP_WEIGHT)
    lines = [f"human labels: {len(truth)} ({sum(truth)} kept / {len(truth) - sum(truth)} broken)",
             f"cost = {FP_WEIGHT} x FP + FN", "", "threshold  FP  FN  cost"]
    for t, fp, fn, c in zip(THRESHOLDS, fps, fns, costs):
        if round(t * 100) % 5 == 0 or t in best_ts:
            lines.append(f"{t:>9.2f} {fp:>3} {fn:>3} {c:>5}" + ("  <- lowest" if t in best_ts else ""))
    top_broken = max(c for c, k in zip(cos, truth) if not k)
    next_kept = min(c for c, k in zip(cos, truth) if k and c > top_broken)
    best = round((top_broken + next_kept) / 2, 3)     # widest margin inside the lowest-cost range
    lines += ["", f"lowest cost {min(costs)} for thresholds {best_ts[0]:.2f}..{best_ts[-1]:.2f}",
              f"highest cosine of a broken output: {top_broken:.3f}; next kept output: {next_kept:.3f}",
              f"recommended threshold: {best:.3f} (halfway between them = widest margin, FP = 0)", "",
              "sensitivity (FP weight -> lowest-cost range):"]
    for w in (1, 2, 3):
        _, _, c, ts, _ = sweep(cos, truth, w)
        lines.append(f"  weight {w}: cost {min(c)} at {ts[0]:.2f}..{ts[-1]:.2f}")
    kept = sorted(c for c, k in zip(cos, truth) if k)
    lines += ["", "cosine of the outputs the human kept: " + ", ".join(f"{c:.3f}" for c in kept)]
    text = "\n".join(lines)
    (ROOT / "results" / "threshold.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(THRESHOLDS, fps, color="#9e2a2b", label="FP: broken output passes")
    ax.plot(THRESHOLDS, fns, color="#2a6f97", label="FN: good output fails")
    ax.plot(THRESHOLDS, costs, "--", color="gray", label=f"cost = {FP_WEIGHT}*FP + FN")
    ax.axvspan(best_ts[0] - 0.005, best_ts[-1] + 0.005, color="gray", alpha=0.15, label="lowest-cost range")
    ax.axvline(best, color="black", lw=0.8)
    ax.annotate(f"chosen {best:.3f}", (best, max(costs)), xytext=(-78, -5), textcoords="offset points")
    ax.set_xlabel("cosine threshold")
    ax.set_ylabel(f"count (of {len(truth)} human-labelled rows)")
    ax.set_title("Choosing the cosine threshold against human labels")
    ax.grid(alpha=0.3)
    ax.legend(loc="center left")
    fig.tight_layout()
    fig.savefig(ROOT / "results" / "threshold.png", dpi=150)
    print("saved results/threshold.png, results/threshold.md")


if __name__ == "__main__":
    main()
