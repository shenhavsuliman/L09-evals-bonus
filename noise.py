"""noise.py - deterministic character / word noise for the translation loop.

Usage:
    uv run noise.py FILE --type char|word --level 0.2 --seed 42
    uv run noise.py --demo texts/t4.txt
"""
import argparse
import random
import sys
import re

KEYBOARD_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm",
                 "קראטוןםפ", "שדגכעיחלךף", "זסבהנמצתץ"]   # English + Hebrew layout
RANDOM_WORDS = [
    "banana", "spaceship", "violin", "pillow", "volcano", "teapot", "giraffe",
    "umbrella", "lantern", "carrot", "rocket", "pebble", "trumpet", "cactus",
]
RANDOM_WORDS_HE = ["בננה", "חללית", "כינור", "כרית", "הר געש", "קומקום", "ג'ירפה",
                   "מטריה", "פנס", "גזר", "טיל", "חלוק", "חצוצרה", "קקטוס"]


def _neighbours(ch: str) -> str:
    low = ch.lower()
    for row in KEYBOARD_ROWS:
        i = row.find(low)
        if i >= 0:
            near = row[max(i - 1, 0):i] + row[i + 1:i + 2]
            return near.upper() if ch.isupper() else near
    return ""


def char_noise(text: str, level: float, seed: int = 42) -> str:
    """Damage a fraction `level` of the letters: keyboard neighbour, delete or swap."""
    rng = random.Random(seed)
    chars = list(text)
    letters = [i for i, c in enumerate(chars) if c.isalpha()]
    picked = sorted(rng.sample(letters, round(len(letters) * level)))
    deleted = set()
    for i in picked:
        if i in deleted:
            continue
        action = rng.choice(["neighbour", "delete", "swap"])
        if action == "neighbour" and _neighbours(chars[i]):
            chars[i] = rng.choice(_neighbours(chars[i]))
        elif action == "swap" and i + 1 < len(chars) and chars[i + 1].isalpha():
            chars[i], chars[i + 1] = chars[i + 1], chars[i]
        else:
            deleted.add(i)
    return "".join(c for i, c in enumerate(chars) if i not in deleted)


def word_noise(text: str, level: float, seed: int = 42) -> str:
    """Replace a fraction `level` of the words with unrelated words; keep punctuation."""
    rng = random.Random(seed)
    pool = RANDOM_WORDS_HE if re.search(r"[\u0590-\u05FF]", text) else RANDOM_WORDS
    tokens = re.findall(r"\S+|\s+", text)
    words = [i for i, t in enumerate(tokens) if re.search(r"\w", t)]
    for i in rng.sample(words, round(len(words) * level)):
        m = re.match(r"^(\W*)(.*?)(\W*)$", tokens[i])
        tokens[i] = m.group(1) + rng.choice(pool) + m.group(3)
    return "".join(tokens)


def apply_noise(text: str, kind: str, level: float, seed: int = 42) -> str:
    if kind == "none" or level == 0:
        return text
    return (char_noise if kind == "char" else word_noise)(text, level, seed)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--type", choices=["char", "word"], default="char")
    ap.add_argument("--level", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--demo", metavar="FILE")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.demo:
        text = open(a.demo, encoding="utf-8").read().strip()
        for kind in ("char", "word"):
            for level in (0.2, 0.4):
                print(f"{kind} {int(level * 100)}%: {apply_noise(text, kind, level, a.seed)}\n")
        return
    text = open(a.file, encoding="utf-8").read()
    print(apply_noise(text, a.type, a.level, a.seed))


if __name__ == "__main__":
    main()
