#!/usr/bin/env python3
"""faceless-shorts demo: a words -> shots planner (original code, written for
the Living Pen lesson on the faceless-shorts skill).

Given timed words (the output of a words.py-style alignment) and one style's
caption rules, the planner:
  * cuts one shot per script line, just before the line starts,
  * groups the line's words into caption chunks the style allows,
  * validates that every word is covered exactly once, that no caption
    starts before its shot, and that shot lengths stay in a sane band,
  * compares the real spoken span against an estimate.py-style duration
    estimate (words per second + a per-letter cost + punctuation pauses).

Two styles are shown on the same words so the Pen can see how a style
changes the plan without changing the timing: Tall Tale (one word at a
time, short words paired) and Deep Dive (2-3 word chunks, longest word
highlighted). The sample words are the first three lines of the Tall Tale
example ("The Girl Who Was Mailed To Grandma"), with their real timings.
"""

# --- sample input: timed words, (word, line, start, end) ------------------
WORDS = [
    ("In", 0, 0.30, 0.40), ("1914,", 0, 0.44, 1.32), ("a", 0, 2.16, 2.30),
    ("couple", 0, 2.34, 2.50), ("in", 0, 2.54, 2.76), ("Idaho", 0, 2.80, 3.26),
    ("mailed", 0, 3.30, 3.66), ("their", 0, 3.70, 3.94), ("five", 0, 3.98, 4.28),
    ("year", 0, 4.32, 4.48), ("old", 0, 4.52, 4.68), ("daughter", 0, 4.72, 5.00),
    ("to", 1, 5.19, 5.30), ("her", 1, 5.34, 5.44), ("grandma's", 1, 5.48, 6.04),
    ("house.", 1, 6.08, 6.40),
    ("With", 2, 6.76, 6.82), ("the", 2, 6.86, 6.98), ("stamps", 2, 7.02, 7.26),
    ("stuck", 2, 7.30, 7.54), ("right", 2, 7.58, 7.86), ("on", 2, 7.90, 8.04),
    ("her", 2, 8.08, 8.18), ("coat.", 2, 8.22, 8.48),
]
LINES = [(0, 0.30, 5.187), (1, 5.187, 6.541), (2, 6.721, 8.483)]

# --- style rules (the Pen's style-pack discipline, as data) -----------------
SHORT_WORDS = set("a an the to of in on at by and but or so is it he she we i "
                  "his her my no up for was".split())

STYLES = {
    "tall-tale": dict(cut=0.06, lead=0.03, mode="one_word",
                      max_shot=3.0, min_shot=1.5),
    "deep-dive": dict(cut=0.08, lead=0.05, mode="chunks",
                      max_shot=3.0, min_shot=1.5),
}


def strip_punct(word):
    return word.strip(".,!?;:'\"")


def ends_sentence(word):
    return word.rstrip().endswith((".", "!", "?"))


def chunk_one_word(words):
    """One caption per word; a short word may join the next word if the pair
    stays short and neither word ends a sentence."""
    chunks, i = [], 0
    while i < len(words):
        w = words[i]
        if (strip_punct(w[0]).lower() in SHORT_WORDS and i + 1 < len(words)
                and len(w[0]) + 1 + len(words[i + 1][0]) <= 11
                and not ends_sentence(w[0]) and not ends_sentence(words[i + 1][0])):
            chunks.append([w, words[i + 1]])
            i += 2
        else:
            chunks.append([w])
            i += 1
    return chunks


def chunk_words(words, mode):
    """Group a line's words into caption chunks for the style's mode."""
    if mode == "one_word":
        return chunk_one_word(words)
    chunks, i = [], 0
    while i < len(words):
        # 2-3 words per chunk; 4 words left means 2 + 2, never 3 + 1.
        rest = len(words) - i
        size = 2 if rest == 4 else min(3, rest)
        chunks.append(words[i:i + size])
        i += size
    return chunks


def highlight(chunk):
    """The word a chunk spotlights: longest word wins (deep-dive rule)."""
    return max(chunk, key=lambda w: len(strip_punct(w[0])))[0]


def estimate_timing(words, lines, wps=2.8, speed=1.05, lead=0.3, gap=0.18, outro=1.2):
    """estimate.py-style guess: a line's pure speech lasts n_words / (wps *
    speed) seconds, shared out among its words in proportion to
    (letters + 2.5) each; commas add 0.16 s, mid-line sentence ends add
    0.32 s, and each line is followed by `gap` seconds. Returns the
    estimated total duration (lead + lines + gaps + outro)."""
    t = lead
    for li, _start, _end in lines:
        toks = [w for w in words if w[1] == li]
        letters = [max(1, len("".join(c for c in w[0] if c.isalnum()))) for w in toks]
        base = len(toks) / (wps * speed)
        unit = base / sum(letter + 2.5 for letter in letters)
        for w, letter in zip(toks, letters):
            t += (letter + 2.5) * unit
            if w[0].endswith(","):
                t += 0.16
            elif w[0][-1] in ".!?" and w is not toks[-1]:
                t += 0.32
        t += gap
    return t - gap + outro


def plan_shots(words, lines, style):
    """One shot per line. Shot starts `cut` seconds before its line; its
    length runs to the next shot's start (last shot runs to line end + 0.3)."""
    shots = []
    for idx, (li, start, end) in enumerate(lines):
        at = 0.0 if idx == 0 else round(start - style["cut"], 3)
        nxt = lines[idx + 1][1] - style["cut"] if idx + 1 < len(lines) else end + 0.3
        line_words = [w for w in words if w[1] == li]
        chunks = chunk_words(line_words, style["mode"])
        caps = []
        for ch in chunks:
            show = round(ch[0][2] - style["lead"], 3)
            text = " ".join(w[0] for w in ch)
            caps.append((show, text, highlight(ch) if style["mode"] == "chunks" else None))
        shots.append(dict(id=f"S{idx + 1:02d}", line=li, at=at,
                          dur=round(nxt - at, 3), chunks=caps,
                          words=len(line_words)))
    return shots


def validate(shots, words, style):
    """Coverage, ordering and duration checks. Returns a list of problems
    (empty means the plan is clean)."""
    problems = []
    seen = []
    for sh in shots:
        for _show, text, _hl in sh["chunks"]:
            seen.extend(text.split(" "))
    if sorted(seen) != sorted(w[0] for w in words):
        problems.append("coverage: some words missing or duplicated")
    for sh in shots:
        if sh["chunks"] and sh["chunks"][0][0] < sh["at"] - 0.001:
            problems.append(f'{sh["id"]}: first caption before shot start')
        if sh["dur"] < style["min_shot"]:
            problems.append(f'{sh["id"]}: shot {sh["dur"]}s shorter than '
                            f'{style["min_shot"]}s target')
        if sh["dur"] > style["max_shot"] + 3.0:
            problems.append(f'{sh["id"]}: shot {sh["dur"]}s far over target')
    return problems


def main():
    total_words = len(WORDS)
    span = LINES[-1][2] - LINES[0][1]
    est = estimate_timing(WORDS, LINES)
    real_total = LINES[-1][2] + 1.2  # last line end + outro, same basis as the estimate
    print(f"words: {total_words}  spoken span: {span:.3f}s  "
          f"estimate: {est:.3f}s  real (end+outro): {real_total:.3f}s  "
          f"delta: {est - real_total:+.3f}s")
    for name, style in STYLES.items():
        shots = plan_shots(WORDS, LINES, style)
        problems = validate(shots, WORDS, style)
        print(f"\n== {name} (cut {style['cut']}s, lead {style['lead']}s, "
              f"mode {style['mode']}) ==")
        for sh in shots:
            caps = " | ".join(
                f"{show:.2f} {text}" + (f" *{hl}*" if hl else "")
                for show, text, hl in sh["chunks"])
            print(f"{sh['id']} line {sh['line']} at {sh['at']:.3f} "
                  f"dur {sh['dur']:.3f}s words {sh['words']}: {caps}")
        print(f"validation: {'PASS' if not problems else 'FAIL: ' + '; '.join(problems)}")
    print(f"\nshots per style: {len(LINES)}  total words covered: {total_words}")


if __name__ == "__main__":
    main()
