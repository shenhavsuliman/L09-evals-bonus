# /// script
# requires-python = ">=3.10"
# dependencies = ["sentence-transformers", "rapidfuzz"]
# ///
"""judge_tools.py - numeric tools of the judge: Levenshtein and cosine similarity.

Usage:
    uv run judge_tools.py FILE_A FILE_B   -> JSON {levenshtein_sim, cosine_sim, cosine_dist}
    uv run judge_tools.py --test          -> the ORIG / R1 / R3 table from the booklet
"""
import json
import sys
from functools import lru_cache

from rapidfuzz.distance import Levenshtein

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def levenshtein_sim(a: str, b: str) -> float:
    """1 - edit distance / length of the longer text."""
    if not a and not b:
        return 1.0
    return 1 - Levenshtein.distance(a, b) / max(len(a), len(b))


def cosine_sim(a: str, b: str) -> float:
    """Dot product of normalized sentence embeddings."""
    va, vb = _model().encode([a, b], normalize_embeddings=True)
    return float((va * vb).sum())


def compare(a: str, b: str) -> dict:
    cos = cosine_sim(a, b)
    return {
        "levenshtein_sim": round(levenshtein_sim(a, b), 3),
        "cosine_sim": round(cos, 3),
        "cosine_dist": round(1 - cos, 3),
    }


def _self_test() -> None:
    orig = "Dr. Cohen did not approve the budget for 2025, because the report arrived late."
    r1 = "Dr. Cohen did not approve the 2025 budget because the report came late."
    r3 = "Dr. Kahn approved the budget for 2025, although the report arrived late."
    print(f"{'pair':<12}{'levenshtein':>12}{'cosine':>8}{'cos_dist':>10}")
    for name, other in (("ORIG vs R1", r1), ("ORIG vs R3", r3)):
        m = compare(orig, other)
        print(f"{name:<12}{m['levenshtein_sim']:>12.2f}{m['cosine_sim']:>8.2f}{m['cosine_dist']:>10.2f}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) == 2 and sys.argv[1] == "--test":
        _self_test()
        return
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    a = open(sys.argv[1], encoding="utf-8").read().strip()
    b = open(sys.argv[2], encoding="utf-8").read().strip()
    print(json.dumps(compare(a, b)))


if __name__ == "__main__":
    main()
