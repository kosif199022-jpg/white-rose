"""Constellation dua reel timeline gate (from the Red Rose Living Pen engine pen dua-constellation,
2026-12-13): one star per supplication lit by a thread from the praying hands, then the stars
gather into one light. This White Rose capability checks and expands a declared timeline into
exact per-element frames; it renders nothing and changes no words.
Rules checked: hard-cut text windows that never overlap, each star tied to one line and lit at
that line's first frame, gather after the last star, title after the gather starts, owner handle,
audio declared as stream copy.
"""
from .drawing_dynamics import integer

ICONS = {"droplet", "crescent", "compass", "leaf", "heart", "wheat"}
THREAD, POP_DELAY, POP = 7, 6, 9


def timeline(payload):
    frames = integer(payload.get("frames", 0), "frames", 2, 30 * 600)
    lines = payload.get("lines")
    if not isinstance(lines, list) or not 1 <= len(lines) <= 60:
        raise ValueError("lines must be a list of 1..60 windows")
    issues, out_lines = [], []
    prev_b = -1
    for i, ln in enumerate(lines):
        if not isinstance(ln, dict):
            raise ValueError("each line must be an object")
        a = integer(ln.get("a"), "a", 0, frames - 1); b = integer(ln.get("b"), "b", 0, frames - 1)
        if b < a:
            issues.append(f"line {i}: ends before it starts")
        if a <= prev_b:
            issues.append(f"line {i}: overlaps line {i - 1} (hard cuts may not overlap)")
        text = ln.get("text")
        if not isinstance(text, str) or not text.strip():
            issues.append(f"line {i}: approved text is required")
        out_lines.append({"index": i, "a": a, "b": b, "frames": b - a + 1, "gap_before": a - prev_b - 1 if i else a})
        prev_b = b
    stars = payload.get("stars", [])
    if not isinstance(stars, list) or len(stars) > 24:
        raise ValueError("stars must be a list of at most 24")
    out_stars, used = [], set()
    for j, s in enumerate(stars):
        li = integer(s.get("line"), "line", 0, len(lines) - 1); icon = s.get("icon")
        if icon not in ICONS:
            issues.append(f"star {j}: unknown icon {icon!r}")
        if li in used:
            issues.append(f"star {j}: line {li} already has a star")
        used.add(li); a = out_lines[li]["a"]
        out_stars.append({"star": j, "icon": icon, "line": li, "thread": [a, a + THREAD],
                          "pop": [a + POP_DELAY, a + POP_DELAY + POP]})
    if [s["line"] for s in out_stars] != sorted(s["line"] for s in out_stars):
        issues.append("stars must light in line order")
    g = payload.get("gather")
    if g is not None:
        gs, ge = integer(g.get("start"), "start", 0, frames - 1), integer(g.get("end"), "end", 0, frames - 1)
        if ge <= gs:
            issues.append("gather must end after it starts")
        if out_stars and gs < out_stars[-1]["pop"][1]:
            issues.append("gather starts before the last star has settled")
        t = payload.get("title_start")
        if t is not None and integer(t, "title_start", 0, frames - 1) < gs:
            issues.append("title appears before the gather starts")
    if payload.get("handle", "@elkosif") != "@elkosif":
        issues.append("handle must be the owner's @elkosif")
    if payload.get("audio", "stream_copy") != "stream_copy":
        issues.append("audio must be declared stream_copy (owner audio untouched)")
    if out_lines and out_lines[-1]["b"] >= frames:
        issues.append("last line runs past the reel")
    return {"ok": not issues, "issues": issues, "lines": out_lines, "stars": out_stars,
            "text_coverage": sum(l["frames"] for l in out_lines) / frames,
            "renders": False, "note": "timeline gate only; rendering lives in the Red Rose pen dua-constellation engine"}


HANDLERS = {"film.constellation_timeline": timeline}
INFO = {"film.constellation_timeline": ("بوابة خط زمن ريل الدعاء النجمي: نوافذ نص بقطع حاد بلا تداخل، نجمة لكل دعوة تضيء مع أول إطار لسطرها، تجمّع بعد آخر نجمة، عنوان بعد التجمّع، يوزر المالك وصوت منسوخ",
                                        "frames, lines[{a,b,text}], stars[{line,icon}]?, gather{start,end}?, title_start?, handle?, audio?")}
