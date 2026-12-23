"""round2_check.py - do the conclusions survive the second labelling round?

The threshold and the judge A/B test use round 1 (human_a.csv). This repeats both against round 2
(human_b.csv) without choosing anything again.
Usage: uv run --with matplotlib round2_check.py   -> results/round2-check.md
"""
import csv
import statistics
from pathlib import Path

from ab_judge import key
from ab_test import permutation_test
from threshold import FP_WEIGHT, sweep

ROOT = Path(__file__).parent
CHOSEN = 0.944


def read(name: str, enc: str = "utf-8") -> list[dict]:
    return list(csv.DictReader(open(ROOT / "results" / name, encoding=enc)))


def main() -> None:
    sonnet = {key(r): r for r in read("A.csv")}
    haiku = {key(r): r for r in read("A-judge-haiku.csv")}
    lines = []
    for name, file in (("round 1", "human_a.csv"), ("round 2", "human_b.csv")):
        rows = read(file, "utf-8-sig")
        truth = [r["human_kept"] == "yes" for r in rows]
        cos = [float(sonnet[key(r)]["cosine_sim"]) for r in rows]
        fp = sum(c >= CHOSEN and not t for c, t in zip(cos, truth))
        fn = sum(c < CHOSEN and t for c, t in zip(cos, truth))
        _, _, costs, best = sweep(cos, truth, FP_WEIGHT)
        ok = [[float((j[key(r)]["meaning_preserved"] == "True") == t) for r, t in zip(rows, truth)]
              for j in (sonnet, haiku)]
        p = permutation_test([s - h for s, h in zip(*ok)])
        lines += [f"{name}: kept {sum(truth)}, broken {len(truth) - sum(truth)}",
                  f"  threshold {CHOSEN}: FP {fp}, FN {fn}, cost {FP_WEIGHT * fp + fn}"
                  f" (lowest possible {min(costs)}, at {', '.join(f'{t:.2f}' for t in best)})",
                  f"  accuracy: sonnet {statistics.mean(ok[0]):.3f}, haiku {statistics.mean(ok[1]):.3f},"
                  f" p = {p:.3f}"]
    text = "\n".join(lines)
    (ROOT / "results" / "round2-check.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
