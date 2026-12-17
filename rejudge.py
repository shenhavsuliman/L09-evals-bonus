"""rejudge.py - second A/B test, ONE change: the judge model (sonnet -> haiku).

Same final texts, same judge prompt, same metrics; only the model differs.
Usage: python rejudge.py   -> results/A-judge-haiku.csv (resumes: skips rows already judged)
"""
import csv
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from llm import call, first_json

ROOT = Path(__file__).parent
FIELDS = ["text", "noise", "level", "seed", "judge_score", "meaning_preserved", "cost_usd"]


def judge(rec: dict, prompt: str) -> dict:
    a_row = rec["_row"]
    metrics = {"levenshtein_sim": float(a_row["levenshtein_sim"]),
               "cosine_sim": float(a_row["cosine_sim"])}
    judge_in = (f"ORIGINAL:\n{rec['original']}\n\nFINAL:\n{rec['final']}\n\n"
                f"METRICS (judge_tools.py): {json.dumps(metrics)}")
    res = call("haiku", prompt, judge_in)
    v = first_json(res["text"])
    return {"text": rec["text"], "noise": rec["noise"], "level": rec["level"], "seed": rec["seed"],
            "judge_score": v.get("score"), "meaning_preserved": v.get("meaning_preserved"),
            "cost_usd": round(res["cost_usd"], 5)}


def main() -> None:
    prompt = (ROOT / "versions" / "judge.md").read_text(encoding="utf-8")
    a_rows = {(r["text"], r["noise"], float(r["level"]), int(r["seed"])): r
              for r in csv.DictReader(open(ROOT / "results" / "A.csv", encoding="utf-8"))}
    out = ROOT / "results" / "A-judge-haiku.csv"
    done = set()
    if out.exists():
        done = {(r["text"], r["noise"], float(r["level"]), int(r["seed"]))
                for r in csv.DictReader(open(out, encoding="utf-8"))}
    else:
        with open(out, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, FIELDS).writeheader()
    todo = []
    for line in open(ROOT / "runs" / "log-A.jsonl", encoding="utf-8"):
        rec = json.loads(line)
        k = (rec["text"], rec["noise"], float(rec["level"]), int(rec["seed"]))
        if k in a_rows and k not in done:
            rec["_row"] = a_rows[k]
            todo.append(rec)
    print(f"{len(done)} already judged, {len(todo)} to judge with haiku")
    with ThreadPoolExecutor(4) as pool:
        futures = [pool.submit(judge, rec, prompt) for rec in todo]
        for i, fut in enumerate(as_completed(futures), 1):
            try:
                row = fut.result()
            except Exception as exc:
                print(f"[{i}/{len(todo)}] ERROR {str(exc)[:100]}")
                continue
            with open(out, "a", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, FIELDS).writerow(row)
    print(f"saved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
