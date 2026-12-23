"""make_human.py (bonus) - labelling sheets: 40 loops, no score or judge column.

Picks 40 loops (sampling rng seeded with 1 - not a noise seed), spread over all noise levels and texts. Writes:
  results/human_a.csv, results/human_b.csv   - one per labelling round
  results/human-sheet.md                     - the same 40 pairs, easy to read
Usage: python make_human.py
"""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).parent
N = 40


def main() -> None:
    if (ROOT / "results" / "human_a.csv").exists():
        raise SystemExit("results/human_a.csv exists - move it away first, or its labels would be lost")
    finals = {}
    for line in open(ROOT / "runs" / "log-A.jsonl", encoding="utf-8"):
        r = json.loads(line)
        finals[(r["text"], r["noise"], float(r["level"]), int(r["seed"]))] = r
    rng = random.Random(1)
    by_level = {}
    for k in sorted(finals):
        by_level.setdefault((k[1], k[2]), []).append(k)
    picked = []
    for keys in by_level.values():                     # about the same number per noise level
        picked += rng.sample(keys, min(len(keys), N // len(by_level)))
    rest = [k for k in sorted(finals) if k not in picked]
    picked += rng.sample(rest, N - len(picked))
    rng.shuffle(picked)
    rows = [{"id": i, "text": k[0], "noise": k[1], "level": k[2], "seed": k[3],
             "original": finals[k]["original"], "final": finals[k]["final"]}
            for i, k in enumerate(picked, 1)]
    for who in ("a", "b"):
        with open(ROOT / "results" / f"human_{who}.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["id", "text", "noise", "level", "seed", "original", "final", "human_kept"])
            for r in rows:
                w.writerow([r["id"], r["text"], r["noise"], r["level"], r["seed"],
                            r["original"], r["final"], ""])
    md = ["# דף תיוג – 40 זוגות", "",
          "לכל זוג: האם **המשמעות** של המקור נשמרה בתרגום הסופי? ענו yes או no.", ""]
    for r in rows:
        md += [f"## {r['id']}", "", "**ORIGINAL:**", "", r["original"], "",
               "**FINAL:**", "", r["final"], "", "---", ""]
    (ROOT / "results" / "human-sheet.md").write_text("\n".join(md), encoding="utf-8")
    print(f"saved human_a.csv, human_b.csv, human-sheet.md ({len(rows)} rows)")


if __name__ == "__main__":
    main()
