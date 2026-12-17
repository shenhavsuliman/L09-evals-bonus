# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""run_loop.py (bonus) - every text x 11 noise conditions x 3 seeds = 198 loops.

English texts: noise -> EN->FR -> FR->HE -> HE->EN.  Hebrew text (t6): noise -> HE->EN -> EN->FR -> FR->HE.
The judge (sonnet) sees ORIGINAL + FINAL + metrics only.
Every finished loop is appended to results/<V>.csv at once, so an interrupted run loses nothing;
run the same command again and only the missing loops run.
Usage:
    uv run run_loop.py --version A --texts t1          (measure the cost of one text first)
    uv run run_loop.py --version A                     (everything; resumes automatically)
"""
import argparse
import csv
import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from judge_tools import compare
from llm import call, first_json
from noise import apply_noise

ROOT = Path(__file__).parent
LEVELS = [0.1, 0.2, 0.3, 0.4, 0.5]
CONDITIONS = [("none", 0.0)] + [(k, lv) for k in ("char", "word") for lv in LEVELS]   # 11
SEEDS = [42, 43, 44]
EN_LOOP = [("translator-fr", "fr"), ("translator-he", "he"), ("translator-en", "en")]
HE_LOOP = [("translator-en", "en"), ("translator-fr", "fr"), ("translator-he", "he")]
FIELDS = ["text", "lang", "noise", "level", "seed", "cosine_sim", "levenshtein_sim", "judge_score",
          "meaning_preserved", "names_ok", "numbers_ok", "negation_ok", "invented",
          "judge_reason", "input_tokens", "output_tokens", "cost_usd", "seconds",
          "product_cost_usd", "testing_cost_usd"]
_metric_lock = threading.Lock()   # the embedding model is shared between threads
_write_lock = threading.Lock()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def one_loop(version: str, text_id: str, noise: str, level: float, seed: int) -> tuple[dict, dict]:
    original = read(ROOT / "texts" / f"{text_id}.txt")
    hebrew = bool(re.search(r"[֐-׿]", original))
    current = apply_noise(original, noise, level, seed)
    record = {"version": version, "text": text_id, "noise": noise, "level": level, "seed": seed,
              "original": original, "noisy": current}
    calls = []
    for agent, key in (HE_LOOP if hebrew else EN_LOOP):
        res = call("haiku", read(ROOT / "versions" / version / f"{agent}.md"), current)
        current = record[key] = res["text"]
        calls.append(res)
    record["final"] = current
    with _metric_lock:
        metrics = compare(original, current)
    judge_in = (f"ORIGINAL:\n{original}\n\nFINAL:\n{current}\n\n"
                f"METRICS (judge_tools.py): {json.dumps(metrics)}")
    jres = call("sonnet", read(ROOT / "versions" / "judge.md"), judge_in)
    verdict = first_json(jres["text"])
    record["judge"] = verdict
    product = sum(c["cost_usd"] for c in calls)
    row = {
        "text": text_id, "lang": "he" if hebrew else "en", "noise": noise, "level": level,
        "seed": seed, "cosine_sim": metrics["cosine_sim"],
        "levenshtein_sim": metrics["levenshtein_sim"], "judge_score": verdict.get("score"),
        "meaning_preserved": verdict.get("meaning_preserved"),
        "names_ok": verdict.get("names_ok"), "numbers_ok": verdict.get("numbers_ok"),
        "negation_ok": verdict.get("negation_ok"), "invented": verdict.get("invented"),
        "judge_reason": verdict.get("reason", ""),
        "input_tokens": sum(c["input_tokens"] for c in calls) + jres["input_tokens"],
        "output_tokens": sum(c["output_tokens"] for c in calls) + jres["output_tokens"],
        "cost_usd": round(product + jres["cost_usd"], 5),
        "seconds": round(sum(c["seconds"] for c in calls) + jres["seconds"], 1),
        "product_cost_usd": round(product, 5), "testing_cost_usd": round(jres["cost_usd"], 5),
    }
    return row, record


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", required=True, choices=["A", "B"])
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--texts", nargs="*", help="e.g. t1 (default: all)")
    a = ap.parse_args()
    texts = a.texts or sorted(p.stem for p in (ROOT / "texts").glob("t*.txt"))
    out = ROOT / "results" / f"{a.version}.csv"
    log_path = ROOT / "runs" / f"log-{a.version}.jsonl"
    out.parent.mkdir(exist_ok=True)
    log_path.parent.mkdir(exist_ok=True)
    done = set()
    if out.exists():
        done = {(r["text"], r["noise"], float(r["level"]), int(r["seed"]))
                for r in csv.DictReader(open(out, encoding="utf-8"))}
    else:
        with open(out, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, FIELDS).writeheader()
    grid = [(t, n, lv, s) for t in texts for n, lv in CONDITIONS for s in SEEDS
            if (t, n, lv, s) not in done]
    print(f"{len(done)} loops already in {out.name}, {len(grid)} to run")
    errors = 0
    with ThreadPoolExecutor(a.workers) as pool:
        futures = {pool.submit(one_loop, a.version, *g): g for g in grid}
        for i, fut in enumerate(as_completed(futures), 1):
            t, n, lv, s = futures[fut]
            try:
                row, record = fut.result()
            except Exception as exc:          # keep going; the loop stays missing for a rerun
                errors += 1
                print(f"[{i:>3}/{len(grid)}] {t} {n} {lv} seed {s} ERROR {str(exc)[:120]}", flush=True)
                continue
            with _write_lock:
                with open(out, "a", newline="", encoding="utf-8") as f:
                    csv.DictWriter(f, FIELDS).writerow(row)
                with open(log_path, "a", encoding="utf-8") as log:
                    log.write(json.dumps(record, ensure_ascii=False) + "\n")
            ok = "OK" if row["meaning_preserved"] else "FAIL"
            print(f"[{i:>3}/{len(grid)}] {t} {n:<4} {lv:.1f} seed {s} cos {row['cosine_sim']:.2f} "
                  f"judge {row['judge_score']} {ok} ${row['cost_usd']:.4f}", flush=True)
    rows = list(csv.DictReader(open(out, encoding="utf-8")))
    print(f"{out.name}: {len(rows)} loops, {errors} errors this run - "
          f"{sum(int(r['input_tokens']) for r in rows) / 1000:.0f}k tokens in - "
          f"${sum(float(r['cost_usd']) for r in rows):.2f} total")


if __name__ == "__main__":
    main()
