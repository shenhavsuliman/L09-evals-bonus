# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""role_usage.py - tokens and minutes of the PRODUCT calls vs the TESTING calls (10/90 audit).

The main run saved tokens and seconds per loop, not per agent, so this measures a sample:
the 6 texts x (no noise, char 20%) x seed 42 = 12 loops, 48 calls. Same agents, same prompts.
The sample is only for usage; its translations and scores are not added to A.csv.
Usage: uv run role_usage.py   -> results/role-usage.csv + results/role-usage.md
"""
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import run_loop
from llm import call

ROOT = Path(__file__).parent
FIELDS = ["text", "noise", "level", "role", "input_tokens", "output_tokens", "cost_usd", "seconds"]


def measure(job: tuple) -> list[dict]:
    text, noise, level = job
    original = run_loop.read(ROOT / "texts" / f"{text}.txt")
    current, rows = run_loop.apply_noise(original, noise, level, 42), []

    def add(role: str, res: dict) -> None:
        rows.append({"text": text, "noise": noise, "level": level, "role": role,
                     **{k: res[k] for k in FIELDS[4:]}})

    for agent, _ in (run_loop.HE_LOOP if text == "t6" else run_loop.EN_LOOP):
        res = call("haiku", run_loop.read(ROOT / "versions" / "A" / f"{agent}.md"), current)
        current = res["text"]
        add("product", res)
    with run_loop._metric_lock:
        metrics = run_loop.compare(original, current)
    judge_in = (f"ORIGINAL:\n{original}\n\nFINAL:\n{current}\n\n"
                f"METRICS (judge_tools.py): {json.dumps(metrics)}")
    add("testing", call("sonnet", run_loop.read(ROOT / "versions" / "judge.md"), judge_in))
    return rows


def main() -> None:
    jobs = [(f"t{i}", n, lv) for n, lv in (("none", 0.0), ("char", 0.2)) for i in range(1, 7)]
    with ThreadPoolExecutor(4) as pool:
        rows = [r for part in pool.map(measure, jobs) for r in part]
    with open(ROOT / "results" / "role-usage.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    lines = ["sample: 12 loops (6 texts x none / char 20%, seed 42)", "",
             "role      calls  tokens in  tokens out  minutes  cost $"]
    total = {k: sum(r[k] for r in rows) for k in FIELDS[4:]}
    share = {}
    for role in ("product", "testing"):
        part = [r for r in rows if r["role"] == role]
        s = {k: sum(r[k] for r in part) for k in FIELDS[4:]}
        share[role] = {k: s[k] / total[k] for k in s}
        lines.append(f"{role:<9} {len(part):>5} {s['input_tokens']:>10} {s['output_tokens']:>11} "
                     f"{s['seconds'] / 60:>8.1f} {s['cost_usd']:>7.3f}")
    t = share["testing"]
    lines += ["", f"testing share: tokens in {t['input_tokens']:.0%}, tokens out {t['output_tokens']:.0%}, "
                  f"minutes {t['seconds']:.0%}, cost {t['cost_usd']:.0%}"]
    text = "\n".join(lines)
    (ROOT / "results" / "role-usage.md").write_text("```\n" + text + "\n```\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
