"""بوابة الفيلم العمودي الإجرائي (film.vertfilm).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``vertfilm`` في القلم الحي: فيلم عمودي بلا
أصول إطلاقًا — كل بكسل شكل يرسمه الكود (دائرة/
مستطيل/خط/نص بسرعة حركة) وكل صوت إشارة مولّدة
(نغمة/ضجيج) تُركَّب إلى عيّنات حقيقية؛ المشاهد
تبلّط الخط الزمني من الصفر، وعدد الإطارات من
معدل الإطارات المعلن، ومواضع الأشكال تُقاس عند
بداية المشهد ونهايته، وذروة الصوت وRMS والتداخل
والتجاوز والصامت والساكن وتغطية التعليقات وسرعة
قراءتها كلها تُقاس لا تُفترض.
فكرة مضيف فيلم إجرائي مدروسة منها (رخصة المصدر
MIT كما دوّنها القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.pixelfx`` تأثيرات بكسل و``film.particles``
محاكاة جسيمات وجدول اللقطات يجدول لقطات معلنة؛
لا شيء قبلها جمّع فيلمًا عموديًا كاملًا من أشكال
وإشارات مولّدة وقاس صوته على عيّنات حقيقية.

- :func:`vertfilm_compile` تجميع الفيلم وقياسه.
- :func:`vertfilm_wav_bytes` المسار الصوتي WAV.
- :func:`vertfilm_png_bytes` ورقة اتصال PNG.
- :func:`vertfilm_svg_text` خط زمني SVG.
- البوابة ``vertfilm_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, title, scenes,
  width, height, fps, sample_rate, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف الفيلم يبقى خارجًا؛ البوابة تجمّع
المشاهد المعلنة هنا محليًا وتحكم عليها.
"""

import hashlib
import io
import json
import math
import wave

from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.vertfilm"

VERTFILM_GUARANTEES = (
    ("declared", "film declared; licence MIT "
     "(procedural-film host stays outside, no code copied)"),
    ("asset-free", "every pixel is a code-drawn shape and "
     "every sound a synthesised cue; no media assets"),
    ("timed", "scenes tile the timeline; frame counts at "
     "the declared fps measured per scene"),
    ("sounding", "tone/noise cues synthesised to real "
     "samples; peak, RMS, overlaps and overruns measured"),
    ("captioned", "caption coverage and reading speed "
     "measured per scene, never assumed"),
    ("rendered", "contact sheet, SVG timeline and WAV "
     "compiled deterministically and hashed; tampered "
     "output blocks"),
)
VERTFILM_STATUSES = ("completed", "failed")
VERTFILM_SHAPES = ("circle", "rect", "line", "text")
VERTFILM_CUES = ("tone", "noise")
VERTFILM_MAX_SCENES = 64
VERTFILM_MAX_SHAPES = 256
VERTFILM_MAX_CUES = 256
VERTFILM_MAX_DURATION = 180.0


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


def _shape(raw, what):
    if not isinstance(raw, dict):
        raise ValueError("%s shape must be a dict" % what)
    kind = str(raw.get("kind") or "").strip().lower()
    if kind not in VERTFILM_SHAPES:
        raise ValueError("%s shape kind %r unknown"
                         % (what, kind))
    shape = {"kind": kind,
             "id": str(raw.get("id") or "").strip(),
             "text": str(raw.get("text") or "").strip(),
             "color": str(raw.get("color") or "").strip()}
    for key in ("x", "y", "w", "h", "r", "x2", "y2",
                "vx", "vy"):
        shape[key] = _num(raw.get(key, 0),
                          what + " " + key)
    if shape["w"] < 0 or shape["h"] < 0 \
            or shape["r"] < 0:
        raise ValueError("%s shape size negative" % what)
    return shape


def _cue(raw, what):
    if not isinstance(raw, dict):
        raise ValueError("%s cue must be a dict" % what)
    kind = str(raw.get("kind") or "").strip().lower()
    if kind not in VERTFILM_CUES:
        raise ValueError("%s cue kind %r unknown"
                         % (what, kind))
    cue = {"kind": kind,
           "id": str(raw.get("id") or "").strip()}
    for key in ("start", "duration", "freq", "gain"):
        cue[key] = _num(raw.get(key, 0), what + " " + key)
    if cue["start"] < 0 or cue["duration"] <= 0:
        raise ValueError("%s cue timing invalid" % what)
    if kind == "tone" and cue["freq"] <= 0:
        raise ValueError(
            "%s tone freq must be positive" % what)
    if cue["gain"] < 0:
        raise ValueError("%s cue gain negative" % what)
    return cue


def _samples(scenes, total, sample_rate):
    """Synthesise the cue track to real float samples."""
    count = int(round(total * sample_rate))
    samples = [0.0] * count
    for scene in scenes:
        for cue in scene["cues"]:
            begin = int(round((scene["start_s"]
                               + cue["start"])
                              * sample_rate))
            length = int(round(cue["duration"]
                               * sample_rate))
            state = 0x2545F491
            for i in range(length):
                pos = begin + i
                if pos >= count:
                    break
                t = i / float(sample_rate)
                env = min(1.0, t * 40.0,
                          max(0.0, (cue["duration"] - t)
                              * 40.0))
                if cue["kind"] == "tone":
                    value = math.sin(
                        2.0 * math.pi * cue["freq"] * t)
                else:
                    state = (state * 1103515245 + 12345) \
                        & 0x7FFFFFFF
                    value = state / 1073741824.0 - 1.0
                samples[pos] += cue["gain"] * env * value
    return samples


def _pcm16(samples):
    return b"".join(
        int(max(-1.0, min(1.0, s)) * 32767)
        .to_bytes(2, "little", signed=True)
        for s in samples)


def vertfilm_compile(title, scenes, width=540,
                     height=960, fps=24,
                     sample_rate=8000):
    """Compile an asset-free procedural vertical film.

    ``scenes`` is [{id, duration_s, caption, shapes,
    cues}] with shapes {kind circle/rect/line/text,
    x, y, w, h, r, x2, y2, vx, vy, text} drawn by
    code and cues {kind tone/noise, start, duration,
    freq, gain} synthesised to real samples. Scene
    starts tile from zero, frame counts come from the
    declared fps, shape positions are measured at
    scene start and end, and audio peak/RMS, cue
    overlaps/overruns, silent and static scenes and
    caption coverage/reading speed are all measured.
    Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("vertfilm title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    sample_rate = _num(sample_rate, "sample_rate")
    if width <= 0 or height <= width:
        raise ValueError("vertical frame: height > width")
    if fps <= 0 or sample_rate < 1000:
        raise ValueError("fps/sample_rate invalid")
    if not isinstance(scenes, (list, tuple)) or not (
            1 <= len(scenes) <= VERTFILM_MAX_SCENES):
        raise ValueError("scenes 1..%d"
                         % VERTFILM_MAX_SCENES)
    parsed, seen, start = [], set(), 0.0
    total_shapes = total_cues = 0
    for pos, raw in enumerate(scenes):
        if not isinstance(raw, dict):
            raise ValueError("scene %d must be a dict" % pos)
        sid = str(raw.get("id") or "").strip()
        if not sid or sid in seen:
            raise ValueError(
                "scene id missing/duplicate: %r" % (sid,))
        seen.add(sid)
        duration = _num(raw.get("duration_s"),
                        "scene %s duration" % sid)
        if duration <= 0:
            raise ValueError("scene %s duration <= 0" % sid)
        shapes_raw = raw.get("shapes") or []
        cues_raw = raw.get("cues") or []
        if not isinstance(shapes_raw, (list, tuple)) \
                or not isinstance(cues_raw, (list, tuple)):
            raise ValueError("scene %s shapes/cues lists"
                             % sid)
        shapes = [_shape(s, "scene %s" % sid)
                  for s in shapes_raw]
        cues = [_cue(c, "scene %s" % sid)
                for c in cues_raw]
        total_shapes += len(shapes)
        total_cues += len(cues)
        caption = str(raw.get("caption") or "").strip()
        parsed.append({
            "id": sid, "start_s": round(start, 6),
            "duration_s": duration,
            "end_s": round(start + duration, 6),
            "frames": int(round(duration * fps)),
            "caption": caption,
            "caption_cps": round(
                len(caption) / duration, 3) if caption
            else 0.0,
            "shapes": shapes, "cues": cues})
        start += duration
    if start > VERTFILM_MAX_DURATION:
        raise ValueError("film longer than %ss"
                         % VERTFILM_MAX_DURATION)
    if total_shapes > VERTFILM_MAX_SHAPES \
            or total_cues > VERTFILM_MAX_CUES:
        raise ValueError("shape/cue budget exceeded")
    samples = _samples(parsed, start, sample_rate)
    peak = max((abs(s) for s in samples), default=0.0)
    rms = (sum(s * s for s in samples)
           / max(1, len(samples))) ** 0.5
    intervals, overruns = [], []
    for scene in parsed:
        for cue in scene["cues"]:
            begin = scene["start_s"] + cue["start"]
            end = begin + cue["duration"]
            intervals.append((begin, end,
                              cue["id"] or scene["id"]))
            if end > scene["end_s"] + 1e-9:
                overruns.append(cue["id"] or scene["id"])
    overlaps = []
    ordered = sorted(intervals)
    for i in range(len(ordered)):
        for j in range(i + 1, len(ordered)):
            if ordered[j][0] < ordered[i][1] - 1e-9:
                overlaps.append([ordered[i][2],
                                 ordered[j][2]])
    out_of_frame, static, silent, fast = [], [], [], []
    captioned = 0.0
    for scene in parsed:
        if scene["caption"]:
            captioned += scene["duration_s"]
            if scene["caption_cps"] > 25.0:
                fast.append(scene["id"])
        if not scene["cues"]:
            silent.append(scene["id"])
        moved = False
        for shape in scene["shapes"]:
            if shape["vx"] or shape["vy"]:
                moved = True
            for t in (0.0, scene["duration_s"]):
                x = shape["x"] + shape["vx"] * t
                y = shape["y"] + shape["vy"] * t
                ext_x = max(shape["w"], 2 * shape["r"])
                ext_y = max(shape["h"], 2 * shape["r"])
                if x < 0 or y < 0 or x + ext_x > width \
                        or y + ext_y > height:
                    out_of_frame.append(
                        shape["id"] or scene["id"])
                    break
        if not moved:
            static.append(scene["id"])
    out = {
        "title": title, "width": width, "height": height,
        "fps": fps, "sample_rate": sample_rate,
        "scenes": parsed,
        "stats": {
            "scenes": len(parsed),
            "duration_s": round(start, 6),
            "frames": sum(s["frames"] for s in parsed),
            "shapes": total_shapes, "cues": total_cues,
            "samples": len(samples),
            "peak": round(peak, 6),
            "rms": round(rms, 6),
            "caption_coverage": round(
                captioned / start, 6) if start else 0.0,
            "out_of_frame": sorted(set(out_of_frame)),
            "audio_overruns": overruns,
            "audio_overlaps": overlaps,
            "silent_scenes": silent,
            "static_scenes": static,
            "fast_captions": fast}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    out["audio_sha256"] = hashlib.sha256(
        _pcm16(samples)).hexdigest()
    return out


def vertfilm_wav_bytes(title, scenes, width=540,
                       height=960, fps=24,
                       sample_rate=8000):
    """The synthesised cue track as 16-bit mono WAV."""
    req = vertfilm_compile(title, scenes, width, height,
                           fps, sample_rate)
    samples = _samples(req["scenes"],
                       req["stats"]["duration_s"],
                       sample_rate)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(int(sample_rate))
        wav.writeframes(_pcm16(samples))
    return buffer.getvalue()


def _draw_scene(draw, scene, t, scale, ox, oy):
    fills = {"circle": (232, 179, 75),
             "rect": (95, 143, 209),
             "line": (127, 201, 127),
             "text": (240, 240, 245)}
    for shape in scene["shapes"]:
        x = ox + (shape["x"] + shape["vx"] * t) * scale
        y = oy + (shape["y"] + shape["vy"] * t) * scale
        fill = fills.get(shape["kind"], (95, 143, 209))
        if shape["kind"] == "circle":
            r = max(3.0, shape["r"] * scale)
            draw.ellipse([x, y, x + 2 * r, y + 2 * r],
                         fill=fill)
        elif shape["kind"] == "rect":
            draw.rectangle(
                [x, y, x + max(4.0, shape["w"] * scale),
                 y + max(4.0, shape["h"] * scale)],
                fill=fill)
        elif shape["kind"] == "line":
            draw.line(
                [x, y,
                 ox + (shape["x2"] + shape["vx"] * t)
                 * scale,
                 oy + (shape["y2"] + shape["vy"] * t)
                 * scale],
                fill=fill, width=3)
        else:
            draw.text((x, y),
                      (shape["text"] or shape["id"])[:24],
                      fill=fill)


def vertfilm_png_bytes(title, scenes, width=540,
                       height=960, fps=24,
                       sample_rate=8000):
    """Contact sheet: each scene at start/middle/end."""
    from PIL import Image, ImageDraw
    req = vertfilm_compile(title, scenes, width, height,
                           fps, sample_rate)
    scale = 180.0 / max(req["width"], 1.0)
    cell_w, cell_h = 190, int(req["height"] * scale) + 30
    cols = 3
    rows = len(req["scenes"])
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 110),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    for row, scene in enumerate(req["scenes"]):
        for col, frac in enumerate((0.0, 0.5, 1.0)):
            ox = 10 + col * cell_w
            oy = 10 + row * cell_h
            draw.rectangle(
                [ox, oy, ox + 180,
                 oy + int(req["height"] * scale)],
                fill=(38, 44, 66))
            _draw_scene(draw, scene,
                        scene["duration_s"] * frac,
                        scale, ox, oy)
            draw.text((ox + 4, oy + cell_h - 24),
                      "%s t=%.1fs" % (
                          scene["id"],
                          scene["start_s"]
                          + scene["duration_s"] * frac),
                      fill=(180, 180, 195))
        if scene["caption"]:
            draw.text((14, 10 + row * cell_h + 4),
                      scene["caption"][:30],
                      fill=(240, 240, 245))
    st = req["stats"]
    lines = [
        "vertfilm %s: %d scenes, %.1fs, %d frames @%g"
        % (req["title"], st["scenes"], st["duration_s"],
           st["frames"], req["fps"]),
        "audio peak %.3f rms %.3f  captions %.0f%%"
        % (st["peak"], st["rms"],
           100 * st["caption_coverage"]),
        "silent %s  static %s  overlaps %d"
        % (st["silent_scenes"], st["static_scenes"],
           len(st["audio_overlaps"])),
        "vertfilm sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def vertfilm_svg_text(title, scenes, width=540,
                      height=960, fps=24,
                      sample_rate=8000):
    """Scene/cue timeline as SVG, from the compile."""
    req = vertfilm_compile(title, scenes, width, height,
                           fps, sample_rate)
    total = max(req["stats"]["duration_s"], 0.001)
    scale = 860.0 / total
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="%d">'
             % (120 + 44 * len(req["scenes"])),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = ["#5f8fd1", "#e8b34b", "#7fc97f", "#d17fbf"]
    for i, scene in enumerate(req["scenes"]):
        y = 30 + i * 44
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="26" fill="%s" fill-opacity="0.8"/>'
            % (20 + scene["start_s"] * scale, y,
               max(4.0, scene["duration_s"] * scale),
               fills[i % len(fills)]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s %.1fs %d frames</text>'
            % (26 + scene["start_s"] * scale, y + 17,
               scene["id"], scene["duration_s"],
               scene["frames"]))
        for cue in scene["cues"]:
            cx = 20 + (scene["start_s"]
                       + cue["start"]) * scale
            parts.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="6" fill="#e85f5f"/>'
                % (cx, y + 28,
                   max(3.0, cue["duration"] * scale)))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">vertfilm %s: %d scenes, %.1fs, '
        '%d frames, peak %.3f</text>'
        % (70 + 44 * len(req["scenes"]), req["title"],
           st["scenes"], st["duration_s"], st["frames"],
           st["peak"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 540),
            "height": d.get("height", 960),
            "fps": d.get("fps", 24),
            "sample_rate": d.get("sample_rate", 8000)}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("vertfilm-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("vertfilm-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the film host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = vertfilm_compile(
            d.get("title"), d.get("scenes"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("vertfilm-invalid-input", "error", str(exc),
            "declare scenes the film can actually take",
            "timed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "peak": st["peak"],
                 "sha256": proof["sha256"]}
        if st["out_of_frame"]:
            add("vertfilm-out-of-frame", "error",
                "shape(s) leave the vertical frame: %s"
                % (st["out_of_frame"],),
                "keep every shape inside the frame",
                "asset-free")
        if st["peak"] > 0.99:
            add("vertfilm-clipping", "error",
                "synthesised audio peak %.3f clips"
                % st["peak"],
                "lower cue gains below clipping",
                "sounding")
        if st["audio_overruns"]:
            add("vertfilm-audio-overrun", "error",
                "cue(s) run past their scene: %s"
                % (st["audio_overruns"],),
                "end every cue inside its scene",
                "sounding")
        if st["caption_coverage"] < 0.5:
            add("vertfilm-caption-coverage", "error",
                "captions cover only %.0f%% of the film"
                % (100 * st["caption_coverage"]),
                "caption at least half the film",
                "captioned")
        if st["silent_scenes"]:
            add("vertfilm-silent-scene", "warning",
                "scene(s) with no audio cue: %s"
                % (st["silent_scenes"],),
                "give every scene a sound or accept silence",
                "sounding")
        if st["static_scenes"]:
            add("vertfilm-static-scene", "warning",
                "scene(s) where nothing moves: %s"
                % (st["static_scenes"],),
                "move at least one shape per scene",
                "asset-free")
        if st["audio_overlaps"]:
            add("vertfilm-audio-overlap", "warning",
                "overlapping cue pair(s): %s"
                % (st["audio_overlaps"],),
                "separate cues or accept the mix",
                "sounding")
        if st["fast_captions"]:
            add("vertfilm-fast-caption", "warning",
                "caption(s) over 25 chars/s: %s"
                % (st["fast_captions"],),
                "shorten the caption or lengthen the scene",
                "captioned")
        if complete:
            if rendered != proof:
                add("vertfilm-rendered-mismatch", "error",
                    "rendered vertfilm differs from "
                    "vertfilm_compile output",
                    "ship vertfilm_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in VERTFILM_STATUSES:
        add("vertfilm-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("vertfilm-output-failed", "error",
            "vertfilm marked failed",
            "recompile the film; do not ship", "declared")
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
                "code": "vertfilm-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "vertfilm-accept-unknown-code",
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
        raise ValueError("vertfilm bundle must be a dict")
    out = {"film": d.get("film"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "scenes": d.get("scenes")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def vertfilm_plan(d):
    """Plan the procedural vertical-film gate. ``d``
    is {"film": {"name"}, "licence": "MIT", "title",
    "scenes", "width", "height", "fps", "sample_rate",
    "rendered": <vertfilm_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "vertfilm", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "vertfilm_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "vertfilm_verified": verified,
        "facts": facts})
    return normalised


def vertfilm_check(plan):
    """Validate a :func:`vertfilm_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "vertfilm":
        raise ValueError("not a vertfilm_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "vertfilm_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "vertfilm_verified": verified,
            "facts": facts,
            "coverage": vertfilm_coverage()}


def vertfilm_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(vertfilm_check,
                        vertfilm_text, plan)


def vertfilm_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("vertfilm", vertfilm_check, plan)


def vertfilm_coverage():
    """The six vertical-film guarantees, all enforced,
    plus honest pipeline coverage: the shapes are
    drawn and the cues synthesised here; the film
    host that inspired the shape stays outside."""
    return {"total": len(VERTFILM_GUARANTEES),
            "enforced": len(VERTFILM_GUARANTEES),
            "guarantees": [g[0]
                           for g in VERTFILM_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "film, MIT licence"},
                {"stage": "asset-free",
                 "status": "covered",
                 "note": "code shapes, synth cues"},
                {"stage": "timed",
                 "status": "covered",
                 "note": "scenes tile, frames counted"},
                {"stage": "sounding",
                 "status": "covered",
                 "note": "peak/RMS measured on samples"},
                {"stage": "captioned",
                 "status": "covered",
                 "note": "coverage + reading speed"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, title, scenes}
    فيُجمَّع الفيلم هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "vertfilm needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("scenes"):
            raise ValueError(
                "vertfilm needs rendered, or "
                "title+scenes")
        bundle["rendered"] = vertfilm_compile(
            bundle["title"], bundle["scenes"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = vertfilm_report(vertfilm_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الفيلم العمودي الإجرائي: مشاهد بلا أصول "
        "— أشكال يرسمها الكود بسرعة حركة وإشارات "
        "نغمة/ضجيج تُركَّب إلى عيّنات حقيقية — تبلّط "
        "الخط الزمني وإطاراتها وذروة الصوت وRMS "
        "والتداخل والتجاوز والصامت والساكن وتغطية "
        "التعليقات وسرعة قراءتها تُقاس، وورقة اتصال "
        "PNG وخط زمني SVG ومسار WAV قبل الشحن",
        "film{name}, licence, title, scenes, width?, "
        "height?, fps?, sample_rate?, rendered? | "
        "title+scenes, accepted?"),
}
