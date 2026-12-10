"""بوابة الأنيماتيك القابل للبحث (film.animatic).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``animatic`` في القلم الحي: لوحات ستوري بورد
تُبلّط الخط الزمني بدقة الإطار، وأي زمن داخل المدة
يُبحث عنه فيرجع اللوحة والإزاحة والإطار والكاميرا
المستوفاة خطيًا ومزج الانتقال، وحركة الكاميرا
(بان/زوم) والانتقالات (قطع/ذوبان/خبو) تُقاس،
وكلمات الحوار تقود المدة الغائبة عند 2.5 كلمة/ثانية
وتتحقق من المعلنة، والتعليقات SRT والفصول
ffmetadata وبيان ffmpeg concat وورقة PNG وخط SVG
يُجمَّعون حتميًا ويُهشَّمون.
فكرة مضيف أنيماتيك فيديو مدروسة منها (رخصة
contract-only كما دوّنها القلم؛ المضيف نفسه غير
مضمّن ولا أي رندر فيديو) — عقد فقط، لا مضيف ولا
كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.demostudio`` ديمو مسرود من ستوري بورد و
``motion.seek_t`` مشهد دالة في الزمن وجدول اللقطات
جدولة معلنة؛ لا شيء قبلها جمّع لوحات إلى أنيماتيك
بفهرس بحث إطاري وكاميرا مستوفاة عند أي زمن.

- :func:`animatic_compile` تجميع الأنيماتيك وقياسه.
- :func:`animatic_seek` بحث زمن واحد.
- :func:`animatic_png_bytes` ورقة اتصال PNG.
- :func:`animatic_svg_text` خط زمني SVG.
- :func:`animatic_srt_text` تعليقات SRT.
- :func:`animatic_chapters_text` فصول ffmetadata.
- :func:`animatic_manifest_text` بيان concat.
- البوابة ``animatic_plan/check/report/text/coverage``
  تحكم على الحزمة {board, licence, title, panels,
  width, height, fps, seek_times, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الأنيماتيك وأي رندر فيديو يبقون
خارجًا؛ البوابة تجمّع اللوحات المعلنة هنا محليًا
وتحكم عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.animatic"

ANIMATIC_GUARANTEES = (
    ("declared", "animatic declared; licence contract-only "
     "(video-animatic host stays outside, no code copied)"),
    ("seekable", "panels tile frame-accurately; any time "
     "seeks to one panel, offset, frame and interpolated "
     "camera; out-of-range seeks refused"),
    ("camera", "pan/zoom moves measured (distance, ratio, "
     "speed); static long holds and fast moves named"),
    ("transition", "cut/dissolve/fade durations measured "
     "against both neighbouring panels"),
    ("voiced", "dialogue words drive/validate panel "
     "duration; overflow, silence and missing audio cues "
     "named; caption coverage measured"),
    ("rendered", "contact sheet, SVG timeline, SRT, "
     "ffmetadata chapters and ffmpeg concat manifest "
     "compiled deterministically and hashed; tampered "
     "output blocks"),
)
ANIMATIC_STATUSES = ("completed", "failed")
ANIMATIC_MOVES = ("static", "pan", "zoom", "pan-zoom")
ANIMATIC_TRANSITIONS = ("cut", "dissolve", "fade")
ANIMATIC_MAX_PANELS = 128
ANIMATIC_MAX_DURATION = 1800.0
ANIMATIC_WPS = 2.5
ANIMATIC_WPS_MAX = 3.2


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


def _camera(raw, pid):
    """Measure one panel's camera move endpoints."""
    cam = raw.get("camera") or {}
    if not isinstance(cam, dict):
        raise ValueError("panel %s camera dict" % pid)
    move = str(cam.get("move") or "static").strip().lower()
    if move not in ANIMATIC_MOVES:
        raise ValueError("panel %s move %r unknown"
                         % (pid, move))

    def point(key, default):
        p = cam.get(key) or default
        if not isinstance(p, dict):
            raise ValueError("panel %s camera %s dict"
                             % (pid, key))
        out = {"x": _num(p.get("x", 0.5), "camera x"),
               "y": _num(p.get("y", 0.5), "camera y"),
               "scale": _num(p.get("scale", 1.0),
                             "camera scale")}
        if out["scale"] <= 0:
            raise ValueError("panel %s camera scale <= 0"
                             % pid)
        return out

    start = point("from", {})
    end = point("to", start)
    dx, dy = end["x"] - start["x"], end["y"] - start["y"]
    return {"move": move, "from": start, "to": end,
            "distance": round((dx * dx + dy * dy) ** 0.5, 6),
            "zoom_ratio": round(end["scale"]
                                / start["scale"], 6)}


def animatic_compile(title, panels, width=1280, height=720,
                     fps=24, seek_times=()):
    """Compile storyboard panels into a seekable animatic.

    ``panels`` is [{id, duration_s (optional), dialogue,
    caption, action, camera {move, from, to}, transition
    {kind, duration_s}, audio_cue}]. Dialogue words drive a
    missing duration at 2.5 words/s; panels tile with exact
    start/end frames; camera distance/zoom/speed, transition
    fit, caption coverage, silent/long/static panels and
    declared seek probes are measured. Structural problems
    raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("animatic title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if not isinstance(panels, (list, tuple)) or not (
            1 <= len(panels) <= ANIMATIC_MAX_PANELS):
        raise ValueError("panels 1..%d"
                         % ANIMATIC_MAX_PANELS)
    parsed, seen, start = [], set(), 0.0
    for pos, raw in enumerate(panels):
        if not isinstance(raw, dict):
            raise ValueError("panel %d must be a dict" % pos)
        pid = str(raw.get("id") or "").strip()
        if not pid or pid in seen:
            raise ValueError(
                "panel id missing/duplicate: %r" % (pid,))
        seen.add(pid)
        dialogue = str(raw.get("dialogue") or "").strip()
        caption = str(raw.get("caption")
                      or dialogue).strip()
        words = len(dialogue.split()) if dialogue else 0
        if raw.get("duration_s") is None:
            duration = max(2.0, words / ANIMATIC_WPS
                           + 0.5) if words else 2.0
            derived = True
        else:
            duration = _num(raw.get("duration_s"),
                            "panel %s duration" % pid)
            derived = False
        if duration <= 0:
            raise ValueError("panel %s duration <= 0" % pid)
        camera = _camera(raw, pid)
        camera["pan_speed"] = round(
            camera["distance"] / duration, 6)
        trans = raw.get("transition") or {}
        if not isinstance(trans, dict):
            raise ValueError("panel %s transition dict"
                             % pid)
        tkind = str(trans.get("kind")
                    or "cut").strip().lower()
        if tkind not in ANIMATIC_TRANSITIONS:
            raise ValueError("panel %s transition %r"
                             % (pid, tkind))
        tdur = _num(trans.get("duration_s", 0.0),
                    "transition duration")
        if tdur < 0 or (tkind == "cut" and tdur > 0):
            raise ValueError(
                "panel %s transition duration invalid" % pid)
        parsed.append({
            "id": pid,
            "start_s": round(start, 6),
            "duration_s": round(duration, 6),
            "end_s": round(start + duration, 6),
            "duration_derived": derived,
            "start_frame": int(round(start * fps)),
            "end_frame": int(round((start + duration)
                                   * fps)),
            "frames": int(round(duration * fps)),
            "action": str(raw.get("action")
                          or "").strip(),
            "dialogue": dialogue, "words": words,
            "words_per_s": round(words / duration, 3)
            if words else 0.0,
            "caption": caption,
            "caption_cps": round(len(caption) / duration, 3)
            if caption else 0.0,
            "camera": camera,
            "transition": {"kind": tkind,
                           "duration_s": tdur},
            "audio_cue": str(raw.get("audio_cue")
                             or "").strip()})
        start += duration
    if start > ANIMATIC_MAX_DURATION:
        raise ValueError("animatic longer than %ss"
                         % ANIMATIC_MAX_DURATION)
    for i, panel in enumerate(parsed):
        tdur = panel["transition"]["duration_s"]
        nxt = parsed[i + 1]["duration_s"] \
            if i + 1 < len(parsed) else None
        panel["transition"]["fits"] = bool(
            tdur < panel["duration_s"]
            and (nxt is None or tdur < nxt)
            and not (nxt is None and tdur > 0))
    probes = []
    for t in seek_times or ():
        t = _num(t, "seek time")
        probes.append(_seek_parsed(parsed, start, fps, t))
    captioned = sum(p["duration_s"] for p in parsed
                    if p["caption"])
    out = {
        "title": title, "width": width, "height": height,
        "fps": fps, "panels": parsed,
        "seek_index": [{"id": p["id"],
                        "start_s": p["start_s"],
                        "end_s": p["end_s"],
                        "start_frame": p["start_frame"],
                        "end_frame": p["end_frame"]}
                       for p in parsed],
        "seek_probes": probes,
        "stats": {
            "panels": len(parsed),
            "duration_s": round(start, 6),
            "frames": sum(p["frames"] for p in parsed),
            "words": sum(p["words"] for p in parsed),
            "caption_coverage": round(
                captioned / start, 6) if start else 0.0,
            "dialogue_overflow": [
                p["id"] for p in parsed
                if p["words_per_s"] > ANIMATIC_WPS_MAX],
            "silent_panels": [p["id"] for p in parsed
                              if not p["dialogue"]],
            "long_holds": [p["id"] for p in parsed
                           if p["duration_s"] > 8.0],
            "static_long": [
                p["id"] for p in parsed
                if p["camera"]["move"] == "static"
                and p["duration_s"] > 6.0],
            "fast_camera": [
                p["id"] for p in parsed
                if p["camera"]["pan_speed"] > 0.25
                or p["camera"]["zoom_ratio"] > 2.0
                or p["camera"]["zoom_ratio"] < 0.5],
            "transition_too_long": [
                p["id"] for p in parsed
                if not p["transition"]["fits"]],
            "missing_audio": [p["id"] for p in parsed
                              if not p["audio_cue"]],
            "fast_captions": [p["id"] for p in parsed
                              if p["caption_cps"] > 25.0],
            "seek_unresolved": [q["time_s"] for q in probes
                                if not q["resolved"]]}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _seek_parsed(parsed, total, fps, t):
    if t < 0 or t >= total:
        return {"time_s": t, "resolved": False,
                "panel": None}
    for panel in parsed:
        if panel["start_s"] <= t < panel["end_s"]:
            offset = t - panel["start_s"]
            progress = offset / panel["duration_s"]
            cam = panel["camera"]
            interp = {}
            for key in ("x", "y", "scale"):
                interp[key] = round(
                    cam["from"][key] + progress
                    * (cam["to"][key] - cam["from"][key]), 6)
            tdur = panel["transition"]["duration_s"]
            blend = 0.0
            if tdur > 0 and offset > \
                    panel["duration_s"] - tdur:
                blend = round(
                    (offset - (panel["duration_s"] - tdur))
                    / tdur, 6)
            return {"time_s": round(t, 6), "resolved": True,
                    "panel": panel["id"],
                    "offset_s": round(offset, 6),
                    "frame": int(round(t * fps)),
                    "progress": round(progress, 6),
                    "camera": interp,
                    "transition_blend": blend}
    return {"time_s": t, "resolved": False, "panel": None}


def animatic_seek(title, panels, time_s, width=1280,
                  height=720, fps=24):
    """Seek the compiled animatic: panel, offset, frame,
    interpolated camera and transition blend at ``time_s``;
    out-of-range times raise ValueError."""
    req = animatic_compile(title, panels, width, height,
                           fps)
    t = _num(time_s, "seek time")
    hit = _seek_parsed(req["panels"],
                       req["stats"]["duration_s"], fps, t)
    if not hit["resolved"]:
        raise ValueError("seek %ss outside animatic 0..%ss"
                         % (t, req["stats"]["duration_s"]))
    return hit


def _srt_time(seconds):
    ms = int(round(seconds * 1000))
    return "%02d:%02d:%02d,%03d" % (
        ms // 3600000, (ms // 60000) % 60,
        (ms // 1000) % 60, ms % 1000)


def animatic_srt_text(title, panels, width=1280,
                      height=720, fps=24):
    """Caption sidecar (SRT) compiled from the panels."""
    req = animatic_compile(title, panels, width, height,
                           fps)
    cues = []
    for panel in req["panels"]:
        if not panel["caption"]:
            continue
        cues.append("%d\n%s --> %s\n%s" % (
            len(cues) + 1,
            _srt_time(panel["start_s"]),
            _srt_time(panel["end_s"]),
            panel["caption"]))
    return "\n\n".join(cues) + ("\n" if cues else "")


def animatic_chapters_text(title, panels, width=1280,
                           height=720, fps=24):
    """ffmetadata chapters, one per panel (seek points)."""
    req = animatic_compile(title, panels, width, height,
                           fps)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    for panel in req["panels"]:
        lines += ["[CHAPTER]", "TIMEBASE=1/1000",
                  "START=%d" % round(panel["start_s"]
                                     * 1000),
                  "END=%d" % round(panel["end_s"] * 1000),
                  "title=%s" % panel["id"]]
    return "\n".join(lines) + "\n"


def animatic_manifest_text(title, panels, width=1280,
                           height=720, fps=24):
    """ffmpeg concat-demuxer manifest, one clip per panel."""
    req = animatic_compile(title, panels, width, height,
                           fps)
    lines = ["# animatic %s %gx%g @%g fps, %.3fs"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"])]
    for panel in req["panels"]:
        lines.append("file 'panels/%s.mp4'" % panel["id"])
        lines.append("duration %.3f"
                     % panel["duration_s"])
    return "\n".join(lines) + "\n"


def animatic_png_bytes(title, panels, width=1280,
                       height=720, fps=24):
    """Contact sheet: one panel card per panel, by code."""
    from PIL import Image, ImageDraw
    req = animatic_compile(title, panels, width, height,
                           fps)
    cols = min(3, len(req["panels"]))
    rows = (len(req["panels"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = {"static": (95, 143, 209),
             "pan": (127, 201, 127),
             "zoom": (232, 179, 75),
             "pan-zoom": (209, 127, 191)}
    for pos, panel in enumerate(req["panels"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        cam = panel["camera"]
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=(38, 44, 66),
                       outline=fills[cam["move"]], width=2)
        draw.text((ox + 12, oy + 10),
                  "%s %.1f-%.1fs f%d-%d" % (
                      panel["id"], panel["start_s"],
                      panel["end_s"], panel["start_frame"],
                      panel["end_frame"]),
                  fill=(240, 240, 245))
        # camera path inside the card
        x0 = ox + 30 + cam["from"]["x"] * (cell_w - 90)
        y0 = oy + 50 + cam["from"]["y"] * 90
        x1 = ox + 30 + cam["to"]["x"] * (cell_w - 90)
        y1 = oy + 50 + cam["to"]["y"] * 90
        draw.line([x0, y0, x1, y1], fill=(232, 179, 75),
                  width=3)
        draw.ellipse([x0 - 6, y0 - 6, x0 + 6, y0 + 6],
                     fill=(127, 201, 127))
        draw.ellipse([x1 - 6, y1 - 6, x1 + 6, y1 + 6],
                     fill=(232, 95, 95))
        draw.text((ox + 12, oy + 160),
                  "%s dist %.2f zoom %.2fx -> %s %.1fs" % (
                      cam["move"], cam["distance"],
                      cam["zoom_ratio"],
                      panel["transition"]["kind"],
                      panel["transition"]["duration_s"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + 184),
                  (panel["action"] or panel["id"])[:44],
                  fill=(240, 240, 245))
        draw.text((ox + 12, oy + cell_h - 34),
                  panel["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "animatic %s: %d panels, %.1fs, %d frames @%g"
        % (req["title"], st["panels"], st["duration_s"],
           st["frames"], req["fps"]),
        "dialogue %d words  captions %.0f%%  audio %d/%d"
        % (st["words"], 100 * st["caption_coverage"],
           st["panels"] - len(st["missing_audio"]),
           st["panels"]),
        "silent %s  long %s  transition %s"
        % (st["silent_panels"], st["long_holds"],
           st["transition_too_long"]),
        "animatic sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def animatic_svg_text(title, panels, width=1280,
                      height=720, fps=24):
    """Panel timeline as SVG, from the compile."""
    req = animatic_compile(title, panels, width, height,
                           fps)
    total = max(req["stats"]["duration_s"], 0.001)
    scale = 860.0 / total
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="%d">'
             % (120 + 44 * len(req["panels"])),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = {"static": "#5f8fd1", "pan": "#7fc97f",
             "zoom": "#e8b34b", "pan-zoom": "#d17fbf"}
    for i, panel in enumerate(req["panels"]):
        y = 30 + i * 44
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="26" fill="%s" fill-opacity="0.8"/>'
            % (20 + panel["start_s"] * scale, y,
               max(4.0, panel["duration_s"] * scale),
               fills[panel["camera"]["move"]]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s [%s] %.1fs f%d</text>'
            % (26 + panel["start_s"] * scale, y + 17,
               panel["id"], panel["camera"]["move"],
               panel["duration_s"],
               panel["start_frame"]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">animatic %s: %d panels, %.1fs, '
        '%d frames, %d words</text>'
        % (70 + 44 * len(req["panels"]), req["title"],
           st["panels"], st["duration_s"],
           st["frames"], st["words"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1280),
            "height": d.get("height", 720),
            "fps": d.get("fps", 24),
            "seek_times": d.get("seek_times") or ()}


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
        add("animatic-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("animatic-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only; the animatic host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = animatic_compile(
            d.get("title"), d.get("panels"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("animatic-invalid-input", "error", str(exc),
            "declare panels the animatic can actually hold",
            "seekable")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"panels": st["panels"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "words": st["words"],
                 "sha256": proof["sha256"]}
        if st["transition_too_long"]:
            add("animatic-transition-too-long", "error",
                "transition does not fit its panels: %s"
                % (st["transition_too_long"],),
                "shorten the dissolve/fade", "transition")
        if st["dialogue_overflow"]:
            add("animatic-dialogue-overflow", "error",
                "dialogue over %.1f words/s in: %s"
                % (ANIMATIC_WPS_MAX,
                   st["dialogue_overflow"]),
                "lengthen the panel or cut words",
                "voiced")
        if st["seek_unresolved"]:
            add("animatic-seek-unresolved", "error",
                "seek probe(s) outside the animatic: %s"
                % (st["seek_unresolved"],),
                "seek inside 0..duration", "seekable")
        if st["caption_coverage"] < 0.5:
            add("animatic-caption-coverage", "error",
                "captions cover only %.0f%% of the animatic"
                % (100 * st["caption_coverage"]),
                "caption at least half the animatic",
                "voiced")
        if st["silent_panels"]:
            add("animatic-silent-panel", "warning",
                "panel(s) with no dialogue: %s"
                % (st["silent_panels"],),
                "voice every panel or accept silence",
                "voiced")
        if st["long_holds"]:
            add("animatic-long-hold", "warning",
                "panel(s) held over 8s: %s"
                % (st["long_holds"],),
                "split long holds", "camera")
        if st["static_long"]:
            add("animatic-static-long", "warning",
                "static panel(s) over 6s: %s"
                % (st["static_long"],),
                "move the camera or split", "camera")
        if st["fast_camera"]:
            add("animatic-fast-camera", "warning",
                "camera too fast in: %s"
                % (st["fast_camera"],),
                "slow the pan/zoom", "camera")
        if st["missing_audio"]:
            add("animatic-missing-audio", "warning",
                "panel(s) with no audio cue: %s"
                % (st["missing_audio"],),
                "name an audio cue per panel", "voiced")
        if st["fast_captions"]:
            add("animatic-fast-caption", "warning",
                "caption(s) over 25 chars/s: %s"
                % (st["fast_captions"],),
                "shorten the caption or lengthen the panel",
                "voiced")
        if complete:
            if rendered != proof:
                add("animatic-rendered-mismatch", "error",
                    "rendered animatic differs from "
                    "animatic_compile output",
                    "ship animatic_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ANIMATIC_STATUSES:
        add("animatic-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("animatic-output-failed", "error",
            "animatic marked failed",
            "recompile the animatic; do not ship",
            "declared")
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
                "code": "animatic-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "animatic-accept-unknown-code",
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
        raise ValueError("animatic bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "panels": d.get("panels")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def animatic_plan(d):
    """Plan the seekable-animatic gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "panels", "width", "height", "fps",
    "seek_times", "rendered": <animatic_compile output>,
    "status", "accepted": [...]}. Ready needs zero errors
    AND completeness AND verification."""
    return _gate_plan("animatic", _normalise,
                      _evaluate, d)


def animatic_check(plan):
    """Validate an :func:`animatic_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "animatic":
        raise ValueError("not an animatic_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "animatic_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "animatic_verified": verified,
            "facts": facts,
            "coverage": animatic_coverage()}


def animatic_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(animatic_check,
                        animatic_text, plan)


def animatic_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("animatic", animatic_check, plan)


def animatic_coverage():
    """The six seekable-animatic guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles the
    seek index, camera interpolation, captions, chapters
    and manifest itself; the animatic host that inspired
    the shape and any video render stay outside."""
    return {"total": len(ANIMATIC_GUARANTEES),
            "enforced": len(ANIMATIC_GUARANTEES),
            "guarantees": [g[0]
                           for g in ANIMATIC_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, contract-only licence"},
                {"stage": "seekable", "status": "covered",
                 "note": "frame-exact seek index + probes"},
                {"stage": "camera", "status": "covered",
                 "note": "pan/zoom measured + interpolated"},
                {"stage": "transition", "status": "covered",
                 "note": "fit vs both neighbours"},
                {"stage": "voiced", "status": "covered",
                 "note": "words drive/validate duration"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, panels}
    فيُجمَّع الأنيماتيك هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "animatic needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("panels"):
            raise ValueError(
                "animatic needs rendered, or "
                "title+panels")
        bundle["rendered"] = animatic_compile(
            bundle["title"], bundle["panels"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = animatic_report(animatic_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الأنيماتيك القابل للبحث: لوحات ستوري "
        "بورد تُبلّط الخط الزمني بدقة الإطار وأي زمن "
        "يُبحث عنه فيرجع اللوحة والإزاحة والإطار "
        "والكاميرا المستوفاة ومزج الانتقال، وحركة "
        "الكاميرا والانتقالات تُقاس مقابل الجارين، "
        "وكلمات الحوار تقود المدة الغائبة وتتحقق من "
        "المعلنة، والصامت والطويل والساكن والسريع "
        "وغياب إشارة الصوت تُسمّى، والتعليقات SRT "
        "وفصول ffmetadata وبيان concat وورقة PNG "
        "وخط SVG قبل الشحن",
        "board{name}, licence, title, panels, width?, "
        "height?, fps?, seek_times?, rendered? | "
        "title+panels, accepted?"),
}
