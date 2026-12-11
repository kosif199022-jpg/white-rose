"""film_project_demo.py — original demo for the film-project lesson.

Idea learned from the film_project attachment: a lyric film binds on-screen
words to word timestamps. This demo implements that binding from scratch:

  * loads timed words (a small built-in sample, or a words.json file given
    with --words),
  * groups the words of each lyric line into one captioned shot,
  * validates that no word is dropped, no shot is empty, and word times
    inside a line are contiguous and non-overlapping,
  * emits a shot plan with frame numbers at 30 fps.

Usage:
    python3 film_project_demo.py
    python3 film_project_demo.py --words data/words.json [--fps 30]
"""

import argparse
import json
import sys

FPS_DEFAULT = 30

# Small built-in sample (own data, same shape as a words.json line list).
SAMPLE_LINES = [
    {
        "start": 2.0,
        "end": 6.033,
        "text": "line one sample",
        "words": [
            {"word": "one", "start": 2.0, "end": 3.0},
            {"word": "two", "start": 3.0, "end": 4.5},
            {"word": "three", "start": 4.5, "end": 6.033},
        ],
    },
    {
        "start": 7.0,
        "end": 12.967,
        "text": "line two sample",
        "words": [
            {"word": "four", "start": 7.0, "end": 9.5},
            {"word": "five", "start": 9.5, "end": 12.967},
        ],
    },
]


def to_frame(t, fps):
    """Seconds -> integer frame number at the given frame rate."""
    return int(round(t * fps))


def validate_line(line, index):
    """Check one line's word timings; return a list of error strings."""
    errors = []
    words = line.get("words", [])
    if not words:
        errors.append("line %d: no words" % index)
        return errors
    if abs(words[0]["start"] - line["start"]) > 0.001:
        errors.append("line %d: first word starts %.3f, line starts %.3f"
                      % (index, words[0]["start"], line["start"]))
    if abs(words[-1]["end"] - line["end"]) > 0.001:
        errors.append("line %d: last word ends %.3f, line ends %.3f"
                      % (index, words[-1]["end"], line["end"]))
    for j, w in enumerate(words):
        if w["end"] <= w["start"]:
            errors.append("line %d word %d (%s): end <= start"
                          % (index, j, w["word"]))
        if j > 0:
            prev = words[j - 1]
            if w["start"] < prev["end"] - 0.001:
                errors.append("line %d: word %d starts before previous ends"
                              % (index, j))
            if w["start"] > prev["end"] + 0.001:
                errors.append("line %d: gap between word %d and word %d"
                              % (index, j - 1, j))
    return errors


def build_shot_plan(lines, fps):
    """Bind each lyric line to one captioned shot with frame numbers."""
    shots = []
    for i, line in enumerate(lines):
        words = line["words"]
        shots.append({
            "shot": i + 1,
            "caption": " ".join(w["word"] for w in words),
            "start_s": line["start"],
            "end_s": line["end"],
            "start_frame": to_frame(line["start"], fps),
            "end_frame": to_frame(line["end"], fps),
            "word_frames": [
                (w["word"], to_frame(w["start"], fps), to_frame(w["end"], fps))
                for w in words
            ],
        })
    return shots


def main(argv=None):
    ap = argparse.ArgumentParser(description="Bind timed lyric words into captioned shots.")
    ap.add_argument("--words", help="path to a words.json file (default: built-in sample)")
    ap.add_argument("--fps", type=int, default=FPS_DEFAULT, help="frames per second (default 30)")
    args = ap.parse_args(argv)

    if args.words:
        with open(args.words, encoding="utf-8") as fh:
            data = json.load(fh)
        lines = data["lines"]
        print("loaded %d lines from %s" % (len(lines), args.words))
    else:
        lines = SAMPLE_LINES
        print("using built-in sample: %d lines" % len(lines))

    errors = []
    for i, line in enumerate(lines):
        errors.extend(validate_line(line, i))
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print("  - " + e)
        return 1

    shots = build_shot_plan(lines, args.fps)
    total_words = sum(len(line["words"]) for line in lines)
    bound_words = sum(len(s["word_frames"]) for s in shots)
    assert bound_words == total_words, "a word was dropped while binding"
    assert all(s["word_frames"] for s in shots), "an empty shot was produced"

    print("validation OK: %d words bound into %d shots, none dropped, none empty"
          % (total_words, len(shots)))
    print("fps: %d" % args.fps)
    for s in shots:
        print("shot %d: frames %d-%d (%.3fs-%.3fs) | %s"
              % (s["shot"], s["start_frame"], s["end_frame"],
                 s["start_s"], s["end_s"], s["caption"]))
        for word, f0, f1 in s["word_frames"]:
            print("    %-12s frames %d-%d" % (word, f0, f1))
    print("done: %d shots, %d words" % (len(shots), total_words))
    return 0


if __name__ == "__main__":
    sys.exit(main())
