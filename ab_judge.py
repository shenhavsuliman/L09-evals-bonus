"""ab_judge.py - second A/B test: is the sonnet judge more accurate than the haiku judge?

One change only: the judge model. Same finals, same prompt.
H0: the sonnet judge is not more accurate than the haiku judge (against the human labels).
Paired permutation test on per-row correctness (1 = judge agrees with labelling round 1), 10,000 sign
flips, seed 0, one-sided p; effect size = mean diff / sd diff. Also: agreement between the two
judges on all loops, and the cost of each judge.
Usage: python ab_judge.py   -> results/ab-judge.md
"""
import csv
import statistics
from pathlib import Path

from ab_test import permutation_test

ROOT = Path(__file__).parent


def key(r: dict) -> tuple:
    return (r["text"], r["noise"], float(r["level"]), int(r["seed"]))


def main() -> None:
    sonnet = {key(r): r for r in csv.DictReader(open(ROOT / "results" / "A.csv", encoding="utf-8"))}
    haiku = {key(r): r for r in csv.DictReader(open(ROOT / "results" / "A-judge-haiku.csv", encoding="utf-8"))}
    human = [r for r in csv.DictReader(open(ROOT / "results" / "human_a.csv", encoding="utf-8-sig"))
             if r["human_kept"].strip() and key(r) in haiku]
    truth = [h["human_kept"].strip().lower() in ("yes", "y", "כן") for h in human]
    s_ok = [float((sonnet[key(h)]["meaning_preserved"] == "True") == t) for h, t in zip(human, truth)]
    h_ok = [float((haiku[key(h)]["meaning_preserved"] == "True") == t) for h, t in zip(human, truth)]
    diffs = [s - h for s, h in zip(s_ok, h_ok)]
    p = permutation_test(diffs)
    sd = statistics.stdev(diffs) if len(diffs) > 1 else 0
    effect = statistics.mean(diffs) / sd if sd else 0
    both = sorted(set(sonnet) & set(haiku))
    same = sum(sonnet[k]["meaning_preserved"] == haiku[k]["meaning_preserved"] for k in both) / len(both)
    cost_s = sum(float(sonnet[k]["testing_cost_usd"]) for k in both)
    cost_h = sum(float(haiku[k]["cost_usd"]) for k in both)
    verdict = ("we reject H0 (p<0.05): the sonnet judge is more accurate" if p < 0.05 else
               "we cannot reject H0 - no accuracy advantage for sonnet was proven")
    discordant = sum(d != 0 for d in diffs)
    cm_lines = ["", "confusion vs human (positive = meaning kept):  TP FP FN TN  prec  rec"]
    for name, judged in (("sonnet", sonnet), ("haiku", haiku)):
        pred = [judged[key(h)]["meaning_preserved"] == "True" for h in human]
        tp = sum(p_ and t for p_, t in zip(pred, truth))
        fp = sum(p_ and not t for p_, t in zip(pred, truth))
        fn = sum(not p_ and t for p_, t in zip(pred, truth))
        tn = len(truth) - tp - fp - fn
        prec = tp / (tp + fp) if tp + fp else 0
        rec = tp / (tp + fn) if tp + fn else 0
        cm_lines.append(f"  {name:<44}{tp:>2} {fp:>2} {fn:>2} {tn:>2}  {prec:.2f}  {rec:.2f}")
    power = (f"power: only {discordant} rows differ between the judges, so the smallest possible "
             f"one-sided p is 1/2^{discordant} = {0.5 ** discordant:.3f}"
             + (" - this test could not reach p < 0.05 at all" if 0.5 ** discordant >= 0.05 else ""))
    text = "\n".join([
        "H0: the sonnet judge is not more accurate than the haiku judge",
        f"human-labelled rows: {len(human)}",
        f"accuracy vs human   sonnet {statistics.mean(s_ok):.2f}   haiku {statistics.mean(h_ok):.2f}",
        f"diff {statistics.mean(diffs):+.3f}   p = {p:.3f}   effect size {effect:.2f}",
        f"the two judges agree on meaning_preserved in {same:.0%} of {len(both)} loops",
        f"judge cost on {len(both)} loops: sonnet ${cost_s:.2f}, haiku ${cost_h:.2f}",
        power,
        f"Conclusion: {verdict}.", *cm_lines])
    (ROOT / "results" / "ab-judge.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
