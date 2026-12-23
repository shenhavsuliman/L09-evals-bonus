"""ab_test.py - paired permutation test: is version B better than version A?

H0: B is not better than A. Pairs by (text, noise, level, seed). 10,000 random sign flips,
seed 0, one-sided p. Runs on judge_score and on cosine_sim.
Usage: python ab_test.py   -> results/ab.md
"""
import csv
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).parent
N_PERM = 10_000


def load(version: str) -> dict:
    rows = csv.DictReader(open(ROOT / "results" / f"{version}.csv", encoding="utf-8"))
    return {(r["text"], r["noise"], r["level"], r["seed"]): r for r in rows}


def permutation_test(diffs: list[float], seed: int = 0) -> float:
    """One-sided p: share of sign-flipped means >= the observed mean."""
    rng = random.Random(seed)
    observed = statistics.mean(diffs)
    hits = sum(
        statistics.mean(d if rng.random() < 0.5 else -d for d in diffs) >= observed - 1e-12
        for _ in range(N_PERM))
    return hits / N_PERM


def main() -> None:
    a, b = load("A"), load("B")
    keys = sorted(set(a) & set(b))
    lines = ["H0: version B is not better than version A",
             f"pairs: {len(keys)} (same texts, noise levels and seed)"]
    verdicts = []
    for metric in ("judge_score", "cosine_sim"):
        va = [float(a[k][metric]) for k in keys]
        vb = [float(b[k][metric]) for k in keys]
        diffs = [y - x for x, y in zip(va, vb)]
        p = permutation_test(diffs)
        sd = statistics.stdev(diffs) if len(diffs) > 1 else 0
        effect = statistics.mean(diffs) / sd if sd else 0
        lines.append(f"{metric:<12} A {statistics.mean(va):.2f} B {statistics.mean(vb):.2f} "
                     f"diff {statistics.mean(diffs):+.2f} p = {p:.3f} effect size {effect:.2f}")
        verdicts.append((metric, p))
    parts = []
    for metric, p in verdicts:
        if p < 0.05:
            parts.append(f"on {metric} we reject H0 (p<0.05)")
        else:
            parts.append(f"on {metric} we cannot reject H0 - no improvement was proven "
                         f"(this is not proof that B is worse)")
    lines.append("Conclusion: " + "; ".join(parts) + ".")
    text = "\n".join(lines)
    (ROOT / "results" / "ab.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
