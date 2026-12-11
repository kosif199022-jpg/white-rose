#!/usr/bin/env python3
"""Fares Motion demo — original code for the Living Pen lesson.

A text-animation planner inspired by the pro-motion skill's ideas:
given one caption line and one of five easing presets, it computes
per-word entrance timings (slide + blur-in), finds each move's peak-speed
frame, and validates the plan against the skill's timing rules:
entrances must fit inside the comp, words must enter in order with a
stagger, and overlapping camera moves must hand over while the previous
move is in its slow tail (83-95% travelled).

No source code from the zip is used here; the easing math is a fresh
implementation of the standard cubic-bezier inversion.
"""

# Five easing presets, described by their (out-influence, in-influence).
# out/in are the AE keyframe-velocity influences, 0..1.
PRESETS = {
    "sharp_start_hard": (0.0001, 1.0),   # launches at once, long slow tail
    "sharp_start_soft": (0.32, 1.0),     # quick launch, no shock
    "sharp_mid": (0.70, 0.75),           # whip in the middle
    "sharp_end": (1.0, 0.35),            # slow build, strong arrival
    "sharp_end_hard": (1.0, 0.0001),     # creeps, then slams into place
}

FPS = 30
ENTRANCE_FRAMES = 20      # one word's slide+blur entrance
SLIDE_PX = 127            # entrance slide distance
BLUR_FROM = 37.5          # blur at entrance start, easing to 0


def ae_ease(out_inf, in_inf, p):
    """AE-style ease: p = time progress 0..1 -> value progress 0..1.

    Maps to cubic-bezier(out, 0, 1 - in, 1) and inverts it by bisection.
    Speed is zero at both keys, as in the source's graphs.
    """
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    x1, y1, x2, y2 = out_inf, 0.0, 1.0 - in_inf, 1.0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        t = (lo + hi) / 2.0
        mt = 1.0 - t
        x = 3 * mt * mt * t * x1 + 3 * mt * t * t * x2 + t ** 3
        if x < p:
            lo = t
        else:
            hi = t
    t = (lo + hi) / 2.0
    mt = 1.0 - t
    return 3 * mt * t * t * y2 + t ** 3


def peak_frame(f0, f1, preset):
    """Frame of maximum speed inside a two-key move (sampled at 0.25 f)."""
    out_inf, in_inf = PRESETS[preset]
    best, at = -1.0, f0
    f = float(f0)
    while f < f1:
        v = abs(ae_ease(out_inf, in_inf, (f + 0.25 - f0) / (f1 - f0))
                - ae_ease(out_inf, in_inf, (f - f0) / (f1 - f0)))
        if v > best:
            best, at = v, f
        f += 0.25
    return round(at)


def plan_caption(line, preset, stagger=12, start_frame=0):
    """Plan one caption line: one entrance per word, staggered in order."""
    words = line.split()
    out_inf, in_inf = PRESETS[preset]
    plan = []
    for i, word in enumerate(words):
        f0 = start_frame + i * stagger
        f1 = f0 + ENTRANCE_FRAMES
        plan.append({
            "word": word,
            "start": f0,
            "end": f1,
            "peak": peak_frame(f0, f1, preset),
            "slide_px": SLIDE_PX,
            "blur_from": BLUR_FROM,
            "mid_blur": round(BLUR_FROM * (1 - ae_ease(out_inf, in_inf, 0.5)), 1),
        })
    return plan


def validate_caption(plan, comp_frames):
    """Check the caption plan against the timing rules."""
    problems = []
    for w in plan:
        if w["end"] > comp_frames:
            problems.append(f"{w['word']}: ends at f{w['end']} past comp end f{comp_frames}")
        if not (w["start"] <= w["peak"] <= w["end"]):
            problems.append(f"{w['word']}: peak frame outside its entrance")
    for a, b in zip(plan, plan[1:]):
        if b["start"] <= a["start"]:
            problems.append(f"{b['word']}: does not start after {a['word']}")
    return problems


def validate_overlap(nulls):
    """Check the overlap rule: each next move starts when the previous
    one has travelled 83-95% of its distance."""
    problems = []
    for prev, nxt in zip(nulls, nulls[1:]):
        out_inf, in_inf = PRESETS[prev["preset"]]
        travelled = ae_ease(out_inf, in_inf,
                            (nxt["f0"] - prev["f0"]) / (prev["f1"] - prev["f0"]))
        pct = round(travelled * 100, 1)
        if not (83 <= pct <= 95):
            problems.append(
                f"{nxt['name']} starts when {prev['name']} is only {pct}% done")
        else:
            print(f"  overlap OK: {nxt['name']} starts at {pct}% of {prev['name']}")
    return problems


def main():
    line = "تعلم التحريك خطوة بخطوة"
    preset = "sharp_start_hard"
    comp_frames = 112
    print("Fares Motion demo — caption planner")
    print(f"line: {line} | preset: {preset} | fps: {FPS} | comp: {comp_frames} frames")
    print(f"entrance: {ENTRANCE_FRAMES} frames, slide {SLIDE_PX}px, blur {BLUR_FROM} -> 0")
    plan = plan_caption(line, preset, stagger=12)
    for w in plan:
        print(f"  f{w['start']:>3}-f{w['end']:<3} peak f{w['peak']:<3} "
              f"mid-blur {w['mid_blur']:<5} word: {w['word']}")
    problems = validate_caption(plan, comp_frames)
    print("caption validation:", "PASS" if not problems else problems)

    print("overlap-rig validation (reference 4-null rig):")
    nulls = [
        {"name": "Null 1", "preset": "sharp_start_hard", "f0": 0, "f1": 40},
        {"name": "Null 3", "preset": "sharp_mid", "f0": 20, "f1": 73},
        {"name": "Null 4", "preset": "sharp_mid", "f0": 60, "f1": 109},
        {"name": "Null 8", "preset": "sharp_end_hard", "f0": 89, "f1": 119},
    ]
    problems = validate_overlap(nulls)
    print("overlap validation:", "PASS" if not problems else problems)

    # Peak-speed sanity: a hard sharp-start move peaks at its first frame.
    print(f"peak of a sharp-start-hard move f0-40: f{peak_frame(0, 40, 'sharp_start_hard')}")
    print(f"peak of a sharp-mid move f20-73: f{peak_frame(20, 73, 'sharp_mid')}")
    print(f"peak of a sharp-end-hard move f89-119: f{peak_frame(89, 119, 'sharp_end_hard')}")


if __name__ == "__main__":
    main()
