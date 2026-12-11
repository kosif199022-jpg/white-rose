#!/usr/bin/env python3
"""Look / beat / caption planner (Living Pen lesson demo for khaam-styles).

Original code written for the khaam-styles lesson. It does NOT copy the
skill's scripts: it re-implements the CONTRACT's planning rules in Python --
nine beats in order, one key word per line, caption cards of 3-5 words, cue
onsets never inside a word, one clock for three looks -- and emits a timed
caption / shot plan that a renderer can consume.

Usage: python3 khaam_styles_demo.py
"""
import json

FPS = 30
WORD_DUR = 0.28        # seconds a spoken word lasts (measured take)
WORD_GAP = 0.10        # seconds between words inside a line
LINE_GAP = 0.35        # seconds of silence between lines
FILM_TAIL = 0.9        # film ends 0.9 s after the last word
CARD_LEAD = 0.06       # a card appears 0.06 s before its first word
CORE_MARGIN = 0.03     # a word's core is start+30 ms .. end-30 ms
MAX_WORDS_PER_SEC = 2.7
SHORT_WORDS = (100, 125)
CARD_WORDS = (3, 5)    # words per card (1-2 only at a sentence end / key word)
CARD_SECS = (0.8, 2.2)
MAX_CUE_GAP = 8.0      # no stretch longer than 8 s without a cue
MIN_CUES = 30          # cues per film (sample plan is scaled down; see note)

BEATS = ["hook", "who", "felt", "part", "step1", "step2", "loop", "extra", "payoff"]
LOOKS = {
    "flat": "one framing per line; the thing cut open, parts landing on words",
    "paper3d": "about two shots per line; faces and reactions carry the line",
    "world3d": "one continuous camera; the place carries the line",
}


def build_words(lines):
    """Assign measured-style timings to every word of the plan."""
    words, t = [], 0.0
    for ln, line in enumerate(lines, 1):
        slot = t
        for w in line["words"]:
            words.append({"line": ln, "raw": w, "t0": round(t, 3), "t1": round(t + WORD_DUR, 3)})
            t += WORD_DUR + WORD_GAP
        t += LINE_GAP - WORD_GAP  # the line gap replaces the last word gap
        line["slot"] = [round(slot, 3), round(t - LINE_GAP, 3)]
    film_s = round(words[-1]["t1"] + FILM_TAIL, 3)
    return words, film_s


def cardify(words, lines):
    """Pack words into caption cards: 3-5 words, never across a line.

    A card may break early (at 3+ words) on a sentence end ('؟' or '.') or
    on the line's key word; a 1-2 word card is allowed only there. After
    packing a line, a short tail card (< 3 words) is rebalanced by pulling
    words back from the previous card, so no card is left 1-2 words long
    unless it ends on a sentence end or the key word.
    """
    key_of = {ln: lines[ln - 1]["key"] for ln in range(1, len(lines) + 1)}
    cards = []
    for ln in range(1, len(lines) + 1):
        lw = [w for w in words if w["line"] == ln]
        cur, line_cards = [], []
        for w in lw:
            cur.append(w)
            ends_sentence = w["raw"].endswith(("؟", "."))
            is_key = w["raw"] == key_of[ln]
            if (len(cur) >= CARD_WORDS[1]
                    or (len(cur) >= CARD_WORDS[0] and (ends_sentence or is_key))
                    or w is lw[-1]):
                line_cards.append(cur)
                cur = []
        # rebalance a short tail card by pulling words from the previous one
        while (len(line_cards) >= 2 and len(line_cards[-1]) < CARD_WORDS[0]
               and len(line_cards[-2]) > CARD_WORDS[0]):
            line_cards[-1].insert(0, line_cards[-2].pop())
        cards.extend(line_cards)
    out = []
    for i, c in enumerate(cards, 1):
        out.append({
            "id": "c%d" % i,
            "line": c[0]["line"],
            "text": " ".join(w["raw"] for w in c),
            "n": len(c),
            "start": round(c[0]["t0"] - CARD_LEAD, 3),
            "end": round(c[-1]["t1"] + CARD_LEAD, 3),
        })
    return out


def gaps_of(words):
    """Voice gaps: between consecutive words, plus the tail after the last."""
    gaps = []
    for a, b in zip(words, words[1:]):
        if b["t0"] - a["t1"] > 0.02:
            gaps.append((round(a["t1"], 3), round(b["t0"], 3)))
    gaps.append((words[-1]["t1"], words[-1]["t1"] + FILM_TAIL))
    return gaps


def nearest_gap(t, gaps, reach=0.6):
    """Middle of the voice pause nearest t within reach seconds, else t."""
    best = None
    for s, e in gaps:
        m = (s + e) / 2.0
        if abs(m - t) <= reach and (best is None or abs(m - t) < abs(best - t)):
            best = m
    return round(best, 3) if best is not None else round(t, 3)


def place_cues(events, words, gaps):
    """Place every cue onset in a pause (shared rule): never inside a word."""
    placed = []
    for ev in events:
        onset = nearest_gap(ev["anchor"], gaps)
        placed.append({"t": ev["anchor"], "onset": onset,
                       "family": ev["family"], "sound": ev["sound"], "why": ev["why"]})
    return sorted(placed, key=lambda c: c["onset"])


def validate(lines, words, film_s, cards, cues):
    """Check the plan against the CONTRACT rules. Returns error strings."""
    errs = []
    if len(lines) != 9:
        errs.append("need exactly 9 lines (beats), got %d" % len(lines))
    for i, (ln, beat) in enumerate(zip(lines, BEATS)):
        if ln.get("beat") != beat:
            errs.append("line %d: beat should be %s, got %s" % (i + 1, beat, ln.get("beat")))
    total = sum(len(ln["words"]) for ln in lines)
    if not SHORT_WORDS[0] <= total <= SHORT_WORDS[1]:
        errs.append("short film needs %d-%d words, got %d" % (SHORT_WORDS[0], SHORT_WORDS[1], total))
    for ln in lines:
        n = ln["words"].count(ln["key"])
        if n != 1:
            errs.append("line %d: key word %r must appear exactly once, appears %d"
                        % (ln["n"], ln["key"], n))
    span = words[-1]["t1"] - words[0]["t0"]
    pace = total / span
    if pace > MAX_WORDS_PER_SEC:
        errs.append("pace %.2f words/s exceeds %.1f" % (pace, MAX_WORDS_PER_SEC))
    if abs(film_s - (words[-1]["t1"] + FILM_TAIL)) > 1e-6:
        errs.append("film_s must be last word + %.1f s" % FILM_TAIL)
    for c in cards:
        if c["n"] < CARD_WORDS[0] or c["n"] > CARD_WORDS[1]:
            tail = c["text"].split()[-1]
            if not (tail.endswith(("؟", ".")) or tail == lines[c["line"] - 1]["key"]):
                errs.append("card %s: %d words (need %d-%d, or 1-2 at a sentence end / key word)"
                            % (c["id"], c["n"], CARD_WORDS[0], CARD_WORDS[1]))
        dur = c["end"] - c["start"]
        if not CARD_SECS[0] <= dur <= CARD_SECS[1]:
            errs.append("card %s: %.2f s on screen (need %.1f-%.1f s)"
                        % (c["id"], dur, CARD_SECS[0], CARD_SECS[1]))
    for cue in cues:
        for w in words:
            if w["t0"] + CORE_MARGIN < cue["onset"] < w["t1"] - CORE_MARGIN:
                errs.append("cue %s at %.3f s falls inside the word %r (%.3f-%.3f)"
                            % (cue["sound"], cue["onset"], w["raw"], w["t0"], w["t1"]))
    prev = 0.0
    for cue in cues:
        if cue["onset"] - prev > MAX_CUE_GAP:
            errs.append("no cue for %.1f s before %.3f s (max %.0f s)"
                        % (cue["onset"] - prev, cue["onset"], MAX_CUE_GAP))
        prev = cue["onset"]
    if film_s - prev > MAX_CUE_GAP:
        errs.append("no cue for %.1f s at the end of the film" % (film_s - prev))
    return errs, total, pace


def plan_shots(lines, look):
    """One shot plan per look, from the same clock (same lines, same words)."""
    shots = []
    for ln in lines:
        if look == "flat":
            shots.append("L%d: one framing, %s" % (ln["n"], ln["shot"]))
        elif look == "paper3d":
            shots.append("L%d: shot A (%s) / shot B (reaction on %r)"
                         % (ln["n"], ln["shot"], ln["key"]))
        else:
            shots.append("L%d: camera key at %.2f s, %s" % (ln["n"], ln["slot"][0], ln["shot"]))
    return shots


SAMPLE_LINES = [
    {"n": 1, "beat": "hook",
     "words": "في صيف بلغت فيه الحرارة خمسين درجة وقف سالم أمام بيت قديم بارد".split(),
     "key": "خمسين", "shot": "high over the quarter, the sea behind in haze"},
    {"n": 2, "beat": "who",
     "words": "سالم طفل في العاشرة يهرب من الشمس ويدخل بيت جده القديم".split(),
     "key": "سالم", "shot": "behind Salem at walking distance, to the threshold"},
    {"n": 3, "beat": "felt",
     "words": "دخل سالم الغرفة فأحس بهواء بارد ينزل على رأسه من فوق".split(),
     "key": "بارد", "shot": "high three-quarter in front of him as he sits"},
    {"n": 4, "beat": "part",
     "words": "فوق السطح برج مربع مفتوح من أربع جهات اسمه البرجيل".split(),
     "key": "البرجيل", "shot": "up the front between the two palms, the tower whole"},
    {"n": 5, "beat": "step1",
     "words": "الريح تجيء من البحر فتضرب في الفتحة ولا تجد طريقا غير تحت".split(),
     "key": "البحر", "shot": "a loop out over the sea, then in with the wind"},
    {"n": 6, "beat": "step2",
     "words": "داخل البرج جداران يقسمانه إلى أربع ممرات ينزل الهواء في ممر منها".split(),
     "key": "ممرات", "shot": "straight down over the open top: the X, the four shafts"},
    {"n": 7, "beat": "loop",
     "words": "والممرات الثانية يطلع منها الهواء الحار لأن الريح تسحبه وراءها".split(),
     "key": "الحار", "shot": "back up: the warm air rising in the other three shafts"},
    {"n": 8, "beat": "extra",
     "words": "وبعض الجيران يعلق قماشا مبلولا في الفتحة فالهواء يبرد أكثر".split(),
     "key": "قماشا", "shot": "on with the wind to the neighbour's wet cloth"},
    {"n": 9, "beat": "payoff",
     "words": "يعني بيت أجدادنا يبرد بالريح بلا كهرباء فهل تنام الليلة على السطح؟".split(),
     "key": "السطح؟", "shot": "back and up over the quarter into dusk, the wide"},
]

SAMPLE_EVENTS = [
    {"anchor": 0.0, "family": "bed", "sound": "swell", "why": "the film opens high over the hot quarter"},
    {"anchor": 6.5, "family": "hit", "sound": "stone", "why": "his foot on the door's stone sill"},
    {"anchor": 12.0, "family": "bed", "sound": "shimmer", "why": "the cool room: the heat falls away"},
    {"anchor": 17.0, "family": "hit", "sound": "stone", "why": "the tower's name lands on the tower seen whole"},
    {"anchor": 21.5, "family": "whoosh", "sound": "gust", "why": "the camera swings out over the sea"},
    {"anchor": 26.0, "family": "tick", "sound": "click", "why": "over the open top: the two walls cross in an X"},
    {"anchor": 30.5, "family": "whoosh", "sound": "rise", "why": "the camera climbs back up over the top"},
    {"anchor": 35.0, "family": "pop", "sound": "drop", "why": "a drop falls from the cloth's hem"},
    {"anchor": 38.5, "family": "bed", "sound": "swell", "why": "dusk settles over the quarter and the sea"},
]


def run_case(title, lines, events):
    print("=" * 68)
    print(title)
    print("=" * 68)
    words, film_s = build_words(lines)
    cards = cardify(words, lines)
    gaps = gaps_of(words)
    cues = place_cues(events, words, gaps)
    # the closing chime: 0.06 s after the last word, in the tail gap
    cues.append({"t": round(words[-1]["t1"] + 0.06, 3),
                 "onset": round(words[-1]["t1"] + 0.06, 3),
                 "family": "pop", "sound": "chime", "why": "the last word is said; a soft chime closes the film"})
    cues.sort(key=lambda c: c["onset"])
    errs, total, pace = validate(lines, words, film_s, cards, cues)
    print("lines: %d  words: %d  film_s: %.2f s  pace: %.2f words/s"
          % (len(lines), total, film_s, pace))
    print("caption cards: %d  cues: %d (CONTRACT wants >= %d in a full film; "
          "this demo plan is scaled down)" % (len(cards), len(cues), MIN_CUES))
    if errs:
        print("VERDICT: FAIL (%d violations)" % len(errs))
        for e in errs:
            print("  - " + e)
        return
    print("VERDICT: PASS — plan satisfies the CONTRACT rules")
    print("\n-- timed caption cards --")
    for c in cards:
        print("  %s  L%d  %5.2f-%5.2f s  (%d words)  %s"
              % (c["id"], c["line"], c["start"], c["end"], c["n"], c["text"]))
    print("\n-- cues (onset placed in a voice gap) --")
    for c in cues:
        print("  %6.2f s  %-7s %-8s %s" % (c["onset"], c["family"], c["sound"], c["why"]))
    for look in ("flat", "paper3d", "world3d"):
        print("\n-- shots: %s (%s) --" % (look, LOOKS[look]))
        for s in plan_shots(lines, look):
            print("  " + s)
    print()
    print(json.dumps({"look": "flat", "film_s": film_s, "words": total,
                      "cards": len(cards), "cues": len(cues)}, ensure_ascii=False))


def main():
    run_case("CASE A — the wind-tower plan (9 lines, one key word each)", SAMPLE_LINES, SAMPLE_EVENTS)

    # CASE B: a broken plan, to show the validator catching violations.
    broken = [dict(ln, words=list(ln["words"])) for ln in SAMPLE_LINES]
    broken[3]["words"] = broken[3]["words"][:-1]          # line 4 loses its key word
    broken[0]["words"] += "جدا جدا جدا جدا جدا".split()   # 5 extra words: 106 total, still in range...
    broken[1]["words"] += "كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة كلمة".split()
    broken[5]["beat"] = "step1"                          # beat order broken
    bad_events = [{"anchor": 1.0, "family": "hit", "sound": "thud",
                   "why": "deliberately placed inside a word"}]
    # force one cue inside a word core to show the cue rule firing
    words_b, film_b = build_words(broken)
    gaps_b = gaps_of(words_b)
    cues_b = place_cues(bad_events, words_b, gaps_b)
    cues_b[0]["onset"] = round(words_b[3]["t0"] + 0.1, 3)  # inside word 4's core
    errs, total, pace = validate(broken, words_b, film_b, cardify(words_b, broken), cues_b)
    print("=" * 68)
    print("CASE B — a broken plan (missing key word, wrong beat, cue in a word, too many words)")
    print("=" * 68)
    print("lines: %d  words: %d  film_s: %.2f s  pace: %.2f words/s"
          % (len(broken), total, film_b, pace))
    print("VERDICT: FAIL (%d violations)" % len(errs))
    for e in errs:
        print("  - " + e)


if __name__ == "__main__":
    main()
