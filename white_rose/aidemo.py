"""بوابة إعادة تشغيل الستوري بورد (film.aidemo).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``aidemo`` في القلم الحي: خطوات ستوري بورد
JSON (انتقال/نقر/كتابة/تمرير/انتظار/تأكيد/تحويم)
تُبلّط الخط الزمني بدقة الإطار، وكل فعل يحمل هدفه
أو رابطه أو نصه، ومسار المؤشر بين الأهداف يُقاس
ويُستوفى بتنعيم smoothstep عند أي زمن، وقصّ
التكبير التلقائي حول الهدف يُحسب ويُحصر داخل
الإطار، وخطوات التأكيد تثبّت النص المتوقع،
وكلمات السرد تقود المدة الغائبة عند 2.5 كلمة/ثانية
وتتحقق من المعلنة، والتعليقات SRT وبيان إعادة
التشغيل وورقة PNG وخط SVG يُجمَّعون حتميًا
ويُهشَّمون.
فكرة مضيف aidemo مدروسة منها (رخصة MIT كما
دوّنها القلم؛ المضيف نفسه غير مضمّن ولا أي رندر
MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.demostudio`` ديمو مسرود بمخطط ولقطة شاشة
و``film.animatic`` لوحات بكاميرا مستوفاة؛ لا شيء
قبلها جمّع خطوات متصفح إلى إعادة تشغيل بمؤشر
وتكبير تلقائي وتأكيدات.

- :func:`aidemo_compile` تجميع إعادة التشغيل وقياسها.
- :func:`aidemo_cursor_at` موضع المؤشر عند زمن.
- :func:`aidemo_png_bytes` ورقة اتصال PNG.
- :func:`aidemo_svg_text` خط زمني SVG.
- :func:`aidemo_srt_text` تعليقات SRT.
- :func:`aidemo_manifest_text` بيان إعادة التشغيل.
- البوابة ``aidemo_plan/check/report/text/coverage``
  تحكم على الحزمة {board, licence, title, steps,
  width, height, fps, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف إعادة التشغيل وأي رندر MP4 يبقون
خارجًا؛ البوابة تجمّع الخطوات المعلنة هنا محليًا
وتحكم عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.aidemo"

AIDEMO_GUARANTEES = (
    ("declared", "demo declared; licence MIT "
     "(aidemo host stays outside, no code copied)"),
    ("replayable", "storyboard steps tile frame-accurately; "
     "every action carries its target, url, text or scroll "
     "payload; cursor path measured step to step"),
    ("zoomed", "auto-zoom crop around each target computed "
     "and clamped inside the frame; tiny targets named"),
    ("asserted", "assert steps pin expected text; a replay "
     "with no assertions blocks"),
    ("voiced", "narration words drive/validate step "
     "duration; overflow, silence and caption coverage "
     "measured"),
    ("rendered", "contact sheet, SVG timeline, SRT and "
     "replay manifest compiled deterministically and "
     "hashed; tampered output blocks"),
)
AIDEMO_STATUSES = ("completed", "failed")
AIDEMO_ACTIONS = ("goto", "click", "type", "scroll",
                  "wait", "assert", "hover")
AIDEMO_TARGET_ACTIONS = ("click", "type", "assert",
                         "hover")
AIDEMO_MAX_STEPS = 128
AIDEMO_MAX_DURATION = 1800.0
AIDEMO_WPS = 2.5
AIDEMO_WPS_MAX = 3.2


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _target(raw, sid):
    """Normalise one step target; measure its centre."""
    tgt = raw.get("target")
    if tgt is None:
        return None
    if not isinstance(tgt, dict):
        raise ValueError("step %s target dict" % sid)
    out = {"selector": str(tgt.get("selector")
                           or "").strip()}
    for key, default in (("x", 0.5), ("y", 0.5),
                         ("w", 0.1), ("h", 0.05)):
        out[key] = _num(tgt.get(key, default),
                        "target %s" % key)
    if out["w"] <= 0 or out["h"] <= 0:
        raise ValueError("step %s target size <= 0" % sid)
    out["cx"] = round(out["x"] + out["w"] / 2.0, 6)
    out["cy"] = round(out["y"] + out["h"] / 2.0, 6)
    out["inside"] = bool(
        0.0 <= out["x"] and 0.0 <= out["y"]
        and out["x"] + out["w"] <= 1.0
        and out["y"] + out["h"] <= 1.0)
    return out


def aidemo_compile(title, steps, width=1280, height=720,
                   fps=30):
    """Compile a JSON storyboard into a replayable demo.

    ``steps`` is [{id, action goto/click/type/scroll/wait/
    assert/hover, target {selector, x, y, w, h} normalised,
    url, text, scroll_y, zoom, duration_s (optional),
    narration, caption}]. Narration words drive a missing
    duration at 2.5 words/s; steps tile with exact frames;
    the cursor path between targets, auto-zoom crop clamped
    inside the frame, typing rate, assertion checkpoints
    and caption coverage are measured. Structural problems
    raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("aidemo title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if not isinstance(steps, (list, tuple)) or not (
            1 <= len(steps) <= AIDEMO_MAX_STEPS):
        raise ValueError("steps 1..%d" % AIDEMO_MAX_STEPS)
    parsed, seen, start = [], set(), 0.0
    cursor = {"x": 0.5, "y": 0.5}
    for pos, raw in enumerate(steps):
        if not isinstance(raw, dict):
            raise ValueError("step %d must be a dict" % pos)
        sid = str(raw.get("id") or "").strip()
        if not sid or sid in seen:
            raise ValueError(
                "step id missing/duplicate: %r" % (sid,))
        seen.add(sid)
        action = str(raw.get("action")
                     or "").strip().lower()
        if action not in AIDEMO_ACTIONS:
            raise ValueError("step %s action %r unknown"
                             % (sid, action))
        target = _target(raw, sid)
        narration = str(raw.get("narration")
                        or "").strip()
        caption = str(raw.get("caption")
                      or narration).strip()
        words = len(narration.split()) if narration else 0
        if raw.get("duration_s") is None:
            duration = max(1.5, words / AIDEMO_WPS
                           + 0.5) if words else 1.5
            derived = True
        else:
            duration = _num(raw.get("duration_s"),
                            "step %s duration" % sid)
            derived = False
        if duration <= 0:
            raise ValueError("step %s duration <= 0" % sid)
        zoom = _num(raw.get("zoom", 1.0), "zoom")
        if zoom < 1.0:
            raise ValueError("step %s zoom < 1" % sid)
        dest = ({"x": target["cx"], "y": target["cy"]}
                if target else dict(cursor))
        dx = (dest["x"] - cursor["x"]) * width
        dy = (dest["y"] - cursor["y"]) * height
        dist = (dx * dx + dy * dy) ** 0.5
        crop = None
        if target and zoom > 1.0:
            cw, ch = 1.0 / zoom, 1.0 / zoom
            cx = min(max(target["cx"] - cw / 2.0, 0.0),
                     1.0 - cw)
            cy = min(max(target["cy"] - ch / 2.0, 0.0),
                     1.0 - ch)
            crop = {"x": round(cx, 6), "y": round(cy, 6),
                    "w": round(cw, 6), "h": round(ch, 6),
                    "contains_target": bool(
                        cx <= target["x"]
                        and cy <= target["y"]
                        and target["x"] + target["w"]
                        <= cx + cw
                        and target["y"] + target["h"]
                        <= cy + ch)}
        text = str(raw.get("text") or "")
        parsed.append({
            "id": sid, "action": action,
            "start_s": round(start, 6),
            "duration_s": round(duration, 6),
            "end_s": round(start + duration, 6),
            "duration_derived": derived,
            "start_frame": int(round(start * fps)),
            "end_frame": int(round((start + duration)
                                   * fps)),
            "frames": int(round(duration * fps)),
            "target": target,
            "url": str(raw.get("url") or "").strip(),
            "text": text,
            "typing_cps": round(len(text) / duration, 3)
            if action == "type" and text else 0.0,
            "scroll_y": _num(raw.get("scroll_y", 0.0),
                             "scroll_y"),
            "zoom": zoom, "crop": crop,
            "cursor_from": dict(cursor),
            "cursor_to": dest,
            "cursor_distance_px": round(dist, 3),
            "cursor_speed_px_s": round(dist / duration, 3),
            "narration": narration, "words": words,
            "words_per_s": round(words / duration, 3)
            if words else 0.0,
            "caption": caption,
            "caption_cps": round(len(caption) / duration, 3)
            if caption else 0.0})
        cursor = dest
        start += duration
    if start > AIDEMO_MAX_DURATION:
        raise ValueError("aidemo longer than %ss"
                         % AIDEMO_MAX_DURATION)
    captioned = sum(s["duration_s"] for s in parsed
                    if s["caption"])
    asserts = [s["id"] for s in parsed
               if s["action"] == "assert"]
    out = {
        "title": title, "width": width, "height": height,
        "fps": fps, "steps": parsed,
        "assertions": asserts,
        "stats": {
            "steps": len(parsed),
            "duration_s": round(start, 6),
            "frames": sum(s["frames"] for s in parsed),
            "words": sum(s["words"] for s in parsed),
            "assertions": len(asserts),
            "caption_coverage": round(
                captioned / start, 6) if start else 0.0,
            "cursor_travel_px": round(sum(
                s["cursor_distance_px"] for s in parsed), 3),
            "missing_target": [
                s["id"] for s in parsed
                if s["action"] in AIDEMO_TARGET_ACTIONS
                and not s["target"]],
            "target_outside": [
                s["id"] for s in parsed
                if s["target"] and not s["target"]["inside"]],
            "missing_payload": [
                s["id"] for s in parsed
                if (s["action"] == "goto" and not s["url"])
                or (s["action"] in ("type", "assert")
                    and not s["text"])],
            "narration_overflow": [
                s["id"] for s in parsed
                if s["words_per_s"] > AIDEMO_WPS_MAX],
            "silent_steps": [s["id"] for s in parsed
                             if not s["narration"]],
            "long_steps": [s["id"] for s in parsed
                           if s["duration_s"] > 8.0],
            "fast_cursor": [
                s["id"] for s in parsed
                if s["cursor_speed_px_s"] > 1500.0],
            "tiny_targets": [
                s["id"] for s in parsed
                if s["target"]
                and s["target"]["w"] * width < 24.0],
            "unzoomed_clicks": [
                s["id"] for s in parsed
                if s["action"] == "click"
                and s["zoom"] <= 1.0],
            "fast_captions": [s["id"] for s in parsed
                              if s["caption_cps"] > 25.0]}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _cursor_parsed(parsed, total, fps, t):
    if t < 0 or t >= total:
        return {"time_s": t, "resolved": False,
                "step": None}
    for step in parsed:
        if step["start_s"] <= t < step["end_s"]:
            offset = t - step["start_s"]
            progress = offset / step["duration_s"]
            eased = progress * progress * (
                3.0 - 2.0 * progress)
            cur = {}
            for key in ("x", "y"):
                cur[key] = round(
                    step["cursor_from"][key] + eased
                    * (step["cursor_to"][key]
                       - step["cursor_from"][key]), 6)
            return {"time_s": round(t, 6), "resolved": True,
                    "step": step["id"],
                    "action": step["action"],
                    "offset_s": round(offset, 6),
                    "frame": int(round(t * fps)),
                    "progress": round(progress, 6),
                    "cursor": cur, "zoom": step["zoom"],
                    "crop": step["crop"]}
    return {"time_s": t, "resolved": False, "step": None}


def aidemo_cursor_at(title, steps, time_s, width=1280,
                     height=720, fps=30):
    """Cursor position at ``time_s``: step, offset, frame,
    smoothstep-interpolated cursor, zoom and crop.
    Out-of-range times raise ValueError."""
    req = aidemo_compile(title, steps, width, height, fps)
    t = _num(time_s, "cursor time")
    hit = _cursor_parsed(req["steps"],
                         req["stats"]["duration_s"], fps, t)
    if not hit["resolved"]:
        raise ValueError("cursor %ss outside demo 0..%ss"
                         % (t, req["stats"]["duration_s"]))
    return hit


def _srt_time(seconds):
    ms = int(round(seconds * 1000))
    return "%02d:%02d:%02d,%03d" % (
        ms // 3600000, (ms // 60000) % 60,
        (ms // 1000) % 60, ms % 1000)


def aidemo_srt_text(title, steps, width=1280, height=720,
                    fps=30):
    """Caption sidecar (SRT) compiled from the steps."""
    req = aidemo_compile(title, steps, width, height, fps)
    cues = []
    for step in req["steps"]:
        if not step["caption"]:
            continue
        cues.append("%d\n%s --> %s\n%s" % (
            len(cues) + 1,
            _srt_time(step["start_s"]),
            _srt_time(step["end_s"]),
            step["caption"]))
    return "\n\n".join(cues) + ("\n" if cues else "")


def aidemo_manifest_text(title, steps, width=1280,
                         height=720, fps=30):
    """Replay manifest: one line per step for the host."""
    req = aidemo_compile(title, steps, width, height, fps)
    lines = ["# aidemo %s %gx%g @%g fps, %.3fs, sha %s"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"],
                req["sha256"][:16])]
    for step in req["steps"]:
        tgt = step["target"] or {}
        lines.append(
            "step %s %s %.3f %.3f %s zoom %.2f" % (
                step["id"], step["action"],
                step["start_s"], step["duration_s"],
                tgt.get("selector") or step["url"] or "-",
                step["zoom"]))
    return "\n".join(lines) + "\n"


def aidemo_png_bytes(title, steps, width=1280, height=720,
                     fps=30):
    """Contact sheet: one step card per step, by code."""
    from PIL import Image, ImageDraw
    req = aidemo_compile(title, steps, width, height, fps)
    cols = min(3, len(req["steps"]))
    rows = (len(req["steps"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = {"goto": (95, 143, 209), "click": (232, 95, 95),
             "type": (127, 201, 127),
             "scroll": (232, 179, 75),
             "wait": (150, 150, 165),
             "assert": (209, 127, 191),
             "hover": (95, 209, 201)}
    for pos, step in enumerate(req["steps"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=(38, 44, 66),
                       outline=fills[step["action"]], width=2)
        draw.text((ox + 12, oy + 10),
                  "%s [%s] %.1f-%.1fs f%d-%d" % (
                      step["id"], step["action"],
                      step["start_s"], step["end_s"],
                      step["start_frame"],
                      step["end_frame"]),
                  fill=(240, 240, 245))
        if step["crop"]:
            c = step["crop"]
            draw.rectangle(
                [ox + 30 + c["x"] * (cell_w - 90),
                 oy + 44 + c["y"] * 96,
                 ox + 30 + (c["x"] + c["w"])
                 * (cell_w - 90),
                 oy + 44 + (c["y"] + c["h"]) * 96],
                outline=(232, 179, 75), width=2)
        if step["target"]:
            t = step["target"]
            draw.rectangle(
                [ox + 30 + t["x"] * (cell_w - 90),
                 oy + 44 + t["y"] * 96,
                 ox + 30 + (t["x"] + t["w"])
                 * (cell_w - 90),
                 oy + 44 + (t["y"] + t["h"]) * 96],
                fill=fills[step["action"]])
        x0 = ox + 30 + step["cursor_from"]["x"] \
            * (cell_w - 90)
        y0 = oy + 44 + step["cursor_from"]["y"] * 96
        x1 = ox + 30 + step["cursor_to"]["x"] \
            * (cell_w - 90)
        y1 = oy + 44 + step["cursor_to"]["y"] * 96
        draw.line([x0, y0, x1, y1], fill=(240, 240, 245),
                  width=2)
        draw.ellipse([x1 - 5, y1 - 5, x1 + 5, y1 + 5],
                     fill=(240, 240, 245))
        draw.text((ox + 12, oy + 156),
                  "cursor %.0fpx zoom %.2fx" % (
                      step["cursor_distance_px"],
                      step["zoom"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + 180),
                  ((step["target"] or {}).get("selector")
                   or step["url"] or step["id"])[:44],
                  fill=(240, 240, 245))
        draw.text((ox + 12, oy + cell_h - 34),
                  step["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "aidemo %s: %d steps, %.1fs, %d frames @%g"
        % (req["title"], st["steps"], st["duration_s"],
           st["frames"], req["fps"]),
        "narration %d words  captions %.0f%%  asserts %d"
        % (st["words"], 100 * st["caption_coverage"],
           st["assertions"]),
        "cursor travel %.0fpx  silent %s"
        % (st["cursor_travel_px"], st["silent_steps"]),
        "aidemo sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def aidemo_svg_text(title, steps, width=1280, height=720,
                    fps=30):
    """Step timeline as SVG, from the compile."""
    req = aidemo_compile(title, steps, width, height, fps)
    total = max(req["stats"]["duration_s"], 0.001)
    scale = 860.0 / total
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="%d">'
             % (120 + 44 * len(req["steps"])),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = {"goto": "#5f8fd1", "click": "#e85f5f",
             "type": "#7fc97f", "scroll": "#e8b34b",
             "wait": "#9696a5", "assert": "#d17fbf",
             "hover": "#5fd1c9"}
    for i, step in enumerate(req["steps"]):
        y = 30 + i * 44
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="26" fill="%s" fill-opacity="0.8"/>'
            % (20 + step["start_s"] * scale, y,
               max(4.0, step["duration_s"] * scale),
               fills[step["action"]]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s [%s] %.1fs f%d</text>'
            % (26 + step["start_s"] * scale, y + 17,
               step["id"], step["action"],
               step["duration_s"], step["start_frame"]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">aidemo %s: %d steps, %.1fs, '
        '%d frames, %d words, %d asserts</text>'
        % (70 + 44 * len(req["steps"]), req["title"],
           st["steps"], st["duration_s"], st["frames"],
           st["words"], st["assertions"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1280),
            "height": d.get("height", 720),
            "fps": d.get("fps", 30)}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("aidemo-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("aidemo-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the aidemo host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = aidemo_compile(
            d.get("title"), d.get("steps"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("aidemo-invalid-input", "error", str(exc),
            "declare steps the replay can actually hold",
            "replayable")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"steps": st["steps"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "words": st["words"],
                 "assertions": st["assertions"],
                 "sha256": proof["sha256"]}
        if st["missing_target"]:
            add("aidemo-missing-target", "error",
                "action(s) with no target: %s"
                % (st["missing_target"],),
                "give every click/type/assert a target",
                "replayable")
        if st["target_outside"]:
            add("aidemo-target-outside", "error",
                "target(s) outside the frame: %s"
                % (st["target_outside"],),
                "keep targets inside 0..1", "zoomed")
        if st["missing_payload"]:
            add("aidemo-missing-payload", "error",
                "step(s) missing url/text payload: %s"
                % (st["missing_payload"],),
                "goto needs url; type/assert need text",
                "replayable")
        if st["assertions"] == 0:
            add("aidemo-no-assertions", "error",
                "replay has no assert steps",
                "pin expected text with assert steps",
                "asserted")
        if st["narration_overflow"]:
            add("aidemo-narration-overflow", "error",
                "narration over %.1f words/s in: %s"
                % (AIDEMO_WPS_MAX,
                   st["narration_overflow"]),
                "lengthen the step or cut words", "voiced")
        if st["caption_coverage"] < 0.5:
            add("aidemo-caption-coverage", "error",
                "captions cover only %.0f%% of the demo"
                % (100 * st["caption_coverage"]),
                "caption at least half the demo", "voiced")
        if st["silent_steps"]:
            add("aidemo-silent-step", "warning",
                "step(s) with no narration: %s"
                % (st["silent_steps"],),
                "voice every step or accept silence",
                "voiced")
        if st["long_steps"]:
            add("aidemo-long-step", "warning",
                "step(s) held over 8s: %s"
                % (st["long_steps"],),
                "split long steps", "replayable")
        if st["fast_cursor"]:
            add("aidemo-fast-cursor", "warning",
                "cursor too fast in: %s"
                % (st["fast_cursor"],),
                "lengthen the step", "replayable")
        if st["tiny_targets"]:
            add("aidemo-tiny-target", "warning",
                "target(s) under 24px wide: %s"
                % (st["tiny_targets"],),
                "zoom in or pick a bigger target", "zoomed")
        if st["unzoomed_clicks"]:
            add("aidemo-unzoomed-click", "warning",
                "click(s) with no auto-zoom: %s"
                % (st["unzoomed_clicks"],),
                "set zoom > 1 on clicks", "zoomed")
        if st["fast_captions"]:
            add("aidemo-fast-caption", "warning",
                "caption(s) over 25 chars/s: %s"
                % (st["fast_captions"],),
                "shorten the caption or lengthen the step",
                "voiced")
        if complete:
            if rendered != proof:
                add("aidemo-rendered-mismatch", "error",
                    "rendered demo differs from "
                    "aidemo_compile output",
                    "ship aidemo_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in AIDEMO_STATUSES:
        add("aidemo-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("aidemo-output-failed", "error",
            "aidemo marked failed",
            "recompile the demo; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason")
                           or "").strip():
            final.append({
                "code": "aidemo-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "aidemo-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("aidemo bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "steps": d.get("steps")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def aidemo_plan(d):
    """Plan the storyboard-replay gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "steps", "width", "height", "fps",
    "rendered": <aidemo_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("aidemo", _normalise,
                      _evaluate, d)


def aidemo_check(plan):
    """Validate an :func:`aidemo_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "aidemo":
        raise ValueError("not an aidemo_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "aidemo_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "aidemo_verified": verified,
            "facts": facts,
            "coverage": aidemo_coverage()}


def aidemo_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(aidemo_check, aidemo_text, plan)


def aidemo_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("aidemo", aidemo_check, plan)


def aidemo_coverage():
    """The six storyboard-replay guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles the
    replay timeline, cursor path, zoom crops, captions
    and manifest itself; the browser replay host that
    inspired the shape and any MP4 render stay outside."""
    return {"total": len(AIDEMO_GUARANTEES),
            "enforced": len(AIDEMO_GUARANTEES),
            "guarantees": [g[0]
                           for g in AIDEMO_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "replayable", "status": "covered",
                 "note": "steps tile, cursor measured"},
                {"stage": "zoomed", "status": "covered",
                 "note": "crop clamped in frame"},
                {"stage": "asserted", "status": "covered",
                 "note": "expected text pinned"},
                {"stage": "voiced", "status": "covered",
                 "note": "words drive/validate duration"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, steps}
    فيُجمَّع الديمو هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "aidemo needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("steps"):
            raise ValueError(
                "aidemo needs rendered, or "
                "title+steps")
        bundle["rendered"] = aidemo_compile(
            bundle["title"], bundle["steps"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = aidemo_report(aidemo_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة إعادة تشغيل الستوري بورد: خطوات "
        "انتقال/نقر/كتابة/تمرير/انتظار/تأكيد/تحويم "
        "تُبلّط بدقة الإطار وكل فعل يحمل هدفه أو "
        "رابطه أو نصه، ومسار المؤشر يُقاس ويُستوفى "
        "بتنعيم عند أي زمن، وقصّ التكبير التلقائي "
        "يُحصر داخل الإطار والأهداف الصغيرة تُسمّى، "
        "وخطوات التأكيد تثبّت النص المتوقع، وكلمات "
        "السرد تقود المدة الغائبة وتتحقق من المعلنة، "
        "والتعليقات SRT وبيان إعادة التشغيل وورقة "
        "PNG وخط SVG قبل الشحن",
        "board{name}, licence, title, steps, width?, "
        "height?, fps?, rendered? | title+steps, "
        "accepted?"),
}
