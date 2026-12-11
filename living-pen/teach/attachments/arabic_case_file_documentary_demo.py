#!/usr/bin/env python3
"""Arabic-text timing aligner (original demo for the Living Pen teaching program).

Idea distilled from the arabic-case-file-documentary skill (lessons only, no
code copied): a documentary montage must pin every visual beat to the exact
spoken word. This demo takes word-level timestamps (as a speech recogniser
would give) plus the script lines, binds each line to the timestamps of its
words, validates full coverage, and emits a shot plan with a suggested beat
per line.

Run:  python3 arabic_case_file_documentary_demo.py
Stdlib only. Exit code 0 when every line binds cleanly.
"""
import json
import re
import sys

ARABIC_LETTERS = re.compile(r"[\u0621-\u064A\u0671-\u06D3]")
ARABIC_DIGITS = re.compile(r"[\u0660-\u0669]")
WESTERN_DIGITS = re.compile(r"\d")
PUNCT = re.compile(r"[^\w\u0600-\u06FF]+")


def normalise(word):
    """Strip punctuation and diacritics so a script word matches its spoken form."""
    word = re.sub(r"[\u064B-\u0652\u0670]", "", word)  # tashkeel
    word = PUNCT.sub("", word)
    return word


def is_arabic(word):
    return bool(ARABIC_LETTERS.search(word))


def word_weight(word):
    """Rough spoken length in abstract units: Arabic letters carry about half
    a unit each (vowels are usually unwritten); digits are spoken longer."""
    n = len(ARABIC_LETTERS.findall(word))
    if n:
        weight = max(1, round(n / 2))
    else:
        weight = max(1, len(re.findall(r"[aeiouy]+", word.lower())))
    if ARABIC_DIGITS.search(word) or WESTERN_DIGITS.search(word):
        weight += 3
    return weight


def bind_lines(words, lines):
    """words: list of dicts {word, start, end} in spoken order.
    lines: list of script line strings.
    Returns (plan, problems): plan entries carry start/end/duration/words,
    problems lists every coverage or ordering fault found."""
    flat = [normalise(w["word"]) for w in words]
    plan, problems = [], []
    cursor = 0
    for li, line in enumerate(lines, 1):
        line_words = [normalise(w) for w in line.split() if normalise(w)]
        if not line_words:
            problems.append(f"line {li}: empty after normalisation")
            continue
        start_idx = None
        for j in range(cursor, len(flat) - len(line_words) + 1):
            if flat[j:j + len(line_words)] == line_words:
                start_idx = j
                break
        if start_idx is None:
            problems.append(
                f"line {li}: words not found in order after word {cursor} "
                f"({line_words[0]!r} ...)"
            )
            continue
        if start_idx > cursor:
            skipped = [words[k]["word"] for k in range(cursor, start_idx)]
            problems.append(
                f"line {li}: {len(skipped)} spoken word(s) skipped before it: {skipped}"
            )
        end_idx = start_idx + len(line_words) - 1
        entry = {
            "line": li,
            "text": line,
            "start": round(words[start_idx]["start"], 2),
            "end": round(words[end_idx]["end"], 2),
            "words": len(line_words),
        }
        entry["duration"] = round(entry["end"] - entry["start"], 2)
        plan.append(entry)
        cursor = end_idx + 1
    if cursor < len(words):
        leftover = [w["word"] for w in words[cursor:]]
        problems.append(f"{len(leftover)} spoken word(s) after the last line: {leftover}")
    return plan, problems


def suggest_beat(text):
    """Pick a documentary beat from the line's content (Arabic case-file style)."""
    if WESTERN_DIGITS.search(text) or ARABIC_DIGITS.search(text):
        if len(text.split()) <= 4:
            return "YEAR_CARD"
        return "DOC_FOCUS"
    if any(k in text for k in ("سري", "مرفوض", "فشل")):
        return "STAMP"
    if any(k in text for k in ("خريطة", "مدينة", "طريق", "وصل")):
        return "CONNECT"
    if len(text.split()) <= 3:
        return "NAME_TAG"
    return "REVEAL_PHOTO"


def estimate_line_starts(lines, total_seconds, speech_spans):
    """Fallback when no word timestamps exist: share the spoken time across
    lines by word weight, then snap each start to the nearest silence end
    (within 1.2 s), exactly the strategy the source skill documents."""
    weights = [sum(word_weight(w) for w in line.split()) for line in lines]
    total_weight = sum(weights) or 1
    spoken = sum(b - a for a, b in speech_spans)
    silence_ends = [b for _, b in speech_spans] + [0.0]

    def map_fraction(frac):
        x = frac * spoken
        for a, b in speech_spans:
            if x <= b - a:
                return a + x
            x -= b - a
        return total_seconds

    starts, acc = [], 0
    for w in weights:
        t = map_fraction(acc / total_weight)
        near = min(silence_ends, key=lambda e: abs(e - t))
        starts.append(round(near if abs(near - t) < 1.2 else t, 2))
        acc += w
    return starts


def main():
    # Sample: word timestamps as a recogniser would return (seconds).
    words = [
        {"word": "في", "start": 0.40, "end": 0.55},
        {"word": "صيف", "start": 0.55, "end": 0.85},
        {"word": "عام", "start": 0.85, "end": 1.05},
        {"word": "1914", "start": 1.05, "end": 1.60},
        {"word": "وصل", "start": 2.10, "end": 2.45},
        {"word": "الموكب", "start": 2.45, "end": 2.90},
        {"word": "إلى", "start": 2.90, "end": 3.10},
        {"word": "سراييفو", "start": 3.10, "end": 3.70},
        {"word": "الوثيقة", "start": 4.40, "end": 4.85},
        {"word": "سري", "start": 4.85, "end": 5.15},
        {"word": "للغاية", "start": 5.15, "end": 5.60},
    ]
    lines = [
        "في صيف عام 1914",
        "وصل الموكب إلى سراييفو",
        "الوثيقة سري للغاية",
    ]
    plan, problems = bind_lines(words, lines)
    print("== Arabic timing aligner: shot plan ==")
    for entry in plan:
        beat = suggest_beat(entry["text"])
        print(
            f"line {entry['line']}: [{entry['start']:5.2f} - {entry['end']:5.2f}] "
            f"({entry['duration']:.2f}s, {entry['words']} words) "
            f"beat={beat} :: {entry['text']}"
        )
    print(f"coverage: {len(plan)}/{len(lines)} lines bound, "
          f"{sum(e['words'] for e in plan)}/{len(words)} words used")
    if problems:
        print("PROBLEMS:")
        for p in problems:
            print("  -", p)
        return 1
    print("validation: OK — no skipped words, no leftover words")

    # Fallback estimator demo: same lines, no word timestamps.
    spans = [(0.0, 1.60), (2.10, 3.70), (4.40, 5.60)]
    starts = estimate_line_starts(lines, 5.60, spans)
    print("estimated starts without word timestamps:", starts)
    print(json.dumps({"starts": starts, "beats": [suggest_beat(l) for l in lines]},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
