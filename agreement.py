"""agreement.py - do the two labelling rounds (same person) agree? Agreement % and Cohen's kappa.

kappa = (p_observed - p_chance) / (1 - p_chance): 1 = full agreement, 0 = no better than chance.
Usage: python agreement.py   -> results/agreement.md
"""
import csv
from pathlib import Path

ROOT = Path(__file__).parent


def labels(who: str) -> dict:
    rows = csv.DictReader(open(ROOT / "results" / f"human_{who}.csv", encoding="utf-8-sig"))
    return {r["id"]: r["human_kept"].strip().lower() in ("yes", "y", "כן")
            for r in rows if r["human_kept"].strip()}


def cohen_kappa(x: list[bool], y: list[bool]) -> float:
    n = len(x)
    p_obs = sum(a == b for a, b in zip(x, y)) / n
    px, py = sum(x) / n, sum(y) / n
    p_chance = px * py + (1 - px) * (1 - py)
    return (p_obs - p_chance) / (1 - p_chance) if p_chance < 1 else 1.0


def main() -> None:
    a, b = labels("a"), labels("b")
    ids = sorted(set(a) & set(b), key=int)
    if not ids:
        raise SystemExit(f"no rows labelled in both rounds yet (round 1: {len(a)}, round 2: {len(b)}) - "
                         "fill human_kept in results/human_b.csv first")
    x, y = [a[i] for i in ids], [b[i] for i in ids]
    agree = sum(p == q for p, q in zip(x, y)) / len(ids)
    kappa = cohen_kappa(x, y)
    disagree = [i for i in ids if a[i] != b[i]]
    text = (f"rows labelled in both rounds: {len(ids)}\n"
            f"round 1 says kept: {sum(x)}, round 2 says kept: {sum(y)}\n"
            f"agreement: {agree:.0%}\n"
            f"Cohen's kappa: {kappa:.2f}\n"
            f"disagreements (ids): {', '.join(disagree) or 'none'}")
    (ROOT / "results" / "agreement.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
