#!/usr/bin/env python3
"""Cartoon-short timing tool — an original demo inspired by the cartoon-short-kit.

Given a list of story beats (each with a spoken line) and a narration rate in
words per second, it:
  * estimates each shot's duration from its words,
  * inserts a breath gap between beats,
  * converts everything to frames at a chosen fps,
  * validates the result against cartoon pacing rules,
  * prints a timed shot sheet.

Example beats are the narration phrases of the kit's soldier example, used
here only as sample input data.
"""

BEATS = [
    ("hook",     "A Roman soldier stood guard at a bridge for 30 years,"),
    ("refuse",   "refusing to leave his post."),
    ("collapse", "Even when the empire collapsed, he stayed."),
    ("crazy",    "People called him crazy."),
    ("workers",  "But when workers finally removed his helmet,"),
    ("inside",   "they discovered a message carved inside:"),
    ("shock",    "The bridge is not safe."),
    ("under-a",  "Beneath it,"),
    ("under-b",  "the wooden supports had been slowly rotting for centuries."),
]

FPS = 30
DEFAULT_WPS = 2.8          # narration words per second
GAP = 0.35                 # breath gap between beats, in seconds
MIN_SHOT = 0.8             # shortest readable shot
MAX_SHOT = 6.0             # longest shot before the eye wanders
MIN_GAP = 0.2              # shortest acceptable pause between phrases


def count_words(text):
    return len(text.split())


def build_sheet(beats, wps=DEFAULT_WPS, gap=GAP, fps=FPS):
    """Return a list of shot dicts with start/end times and frame numbers."""
    sheet = []
    t = 0.0
    for shot_id, line in beats:
        words = count_words(line)
        dur = words / wps
        sheet.append({
            "id": shot_id,
            "text": line,
            "words": words,
            "start": t,
            "end": t + dur,
            "dur": dur,
            "f_start": int(round(t * fps)),
            "f_end": int(round((t + dur) * fps)),
        })
        t += dur + gap
    total = t - gap  # no trailing gap after the last shot
    return sheet, total


def validate(sheet, total, wps, gap):
    """Check the sheet against cartoon pacing rules; return warning strings."""
    warnings = []
    if wps > 3.2:
        warnings.append(
            f"rate {wps:.2f} wps is too fast for a cartoon voiceover "
            f"(keep it at or under 3.20 wps)")
    if gap < MIN_GAP:
        warnings.append(
            f"gap {gap:.2f}s is shorter than the {MIN_GAP:.2f}s minimum breath")
    for s in sheet:
        if s["dur"] < MIN_SHOT:
            warnings.append(
                f"shot '{s['id']}' is only {s['dur']:.2f}s "
                f"({s['words']} words) — below the {MIN_SHOT:.1f}s minimum; "
                f"add a held beat or merge it")
        if s["dur"] > MAX_SHOT:
            warnings.append(
                f"shot '{s['id']}' runs {s['dur']:.2f}s — over the "
                f"{MAX_SHOT:.1f}s maximum; split it or add a camera move")
    first = sheet[0]
    if first["dur"] < 1.5:
        warnings.append(
            f"hook shot '{first['id']}' is only {first['dur']:.2f}s — "
            f"the opening hook needs at least 1.50s to land")
    if total > 60:
        warnings.append(
            f"total {total:.2f}s exceeds the 60s short format; cut beats")
    return warnings


def main():
    import sys
    wps = float(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_WPS
    sheet, total = build_sheet(BEATS, wps=wps)
    warnings = validate(sheet, total, wps, GAP)

    print(f"Cartoon-shot timing sheet  |  {FPS} fps  |  {wps:.2f} words/s  |  gap {GAP:.2f}s")
    print("-" * 96)
    print(f"{'shot':<10}{'words':>6}  {'start':>7} {'end':>7} {'dur':>6}  {'frames':>11}  line")
    print("-" * 96)
    for s in sheet:
        frames = f"f{s['f_start']:>4}-{s['f_end']:<4}"
        print(f"{s['id']:<10}{s['words']:>6}  {s['start']:>6.2f}s {s['end']:>6.2f}s "
              f"{s['dur']:>5.2f}s  {frames:>11}  {s['text']}")
    print("-" * 96)
    print(f"TOTAL: {len(sheet)} shots, {sum(s['words'] for s in sheet)} words, "
          f"{total:.2f}s, {int(round(total * FPS))} frames")
    print()
    if warnings:
        print("PACING WARNINGS:")
        for w in warnings:
            print(f"  ! {w}")
    else:
        print("PACING: OK — every shot passes the timing rules.")


if __name__ == "__main__":
    main()
