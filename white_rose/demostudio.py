"""بوابة الستوري بورد إلى ديمو (film.demostudio).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``demostudio`` في القلم الحي: ستوري بورد JSON
(خطوات عنوان/مخطط/لقطة شاشة/كود) يُجمَّع إلى خطة
ديمو مسرودة — كلمات السرد تقود المدة الغائبة عند
2.5 كلمة/ثانية وتتحقق من المعلنة، عقد المخطط
تُرتَّب على شبكة حتمية وأطوال الحواف والإبراز
تُقاس، مستطيل تركيز لقطة الشاشة والليتربوكس
يُقاسان، والتعليقات تُجمَّع SRT وسرعة قراءتها
تُقاس، وبيان ffmpeg concat وورقة PNG وخط SVG
يُجمَّعون حتميًا ويُهشَّمون.
فكرة مضيف ديمو مدروسة منها (رخصة contract-only
كما دوّنها القلم؛ المضيف نفسه غير مضمّن ولا أي
TTS/ffmpeg) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.flowdesc`` منطق سير عمل و``film.readback``
قراءة مخطط راجعة و``film.vertfilm`` فيلم عمودي
إجرائي؛ لا شيء قبلها جمّع ستوري بورد إلى ديمو
مسرود بتوقيت تقوده الكلمات.

- :func:`demostudio_compile` تجميع الديمو وقياسه.
- :func:`demostudio_png_bytes` ورقة ستوري بورد PNG.
- :func:`demostudio_svg_text` خط زمني SVG.
- :func:`demostudio_srt_text` تعليقات SRT.
- :func:`demostudio_manifest_text` بيان concat.
- البوابة ``demostudio_plan/check/report/text/coverage``
  تحكم على الحزمة {demo, licence, title, steps,
  width, height, fps, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الديمو وأي TTS/ffmpeg يبقون خارجًا؛
البوابة تجمّع الخطوات المعلنة هنا محليًا وتحكم
عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.demostudio"

DEMOSTUDIO_GUARANTEES = (
    ("declared", "demo declared; licence contract-only "
     "(demo-studio host stays outside, no code copied)"),
    ("voice-led", "narration word count drives/validates "
     "each step duration; overflow measured in words/s"),
    ("diagram", "flow nodes laid out deterministically; "
     "edge endpoints and highlight resolved, lengths "
     "measured"),
    ("screenshot", "screenshot focus rectangle measured "
     "inside the shot; letterbox scale/pad computed"),
    ("captioned", "SRT cues compiled from step captions; "
     "coverage and reading speed measured"),
    ("rendered", "storyboard sheet, SVG timeline, SRT and "
     "ffmpeg concat manifest compiled deterministically "
     "and hashed; tampered output blocks"),
)
DEMOSTUDIO_STATUSES = ("completed", "failed")
DEMOSTUDIO_KINDS = ("title", "diagram", "screenshot",
                    "code")
DEMOSTUDIO_MAX_STEPS = 64
DEMOSTUDIO_MAX_NODES = 128
DEMOSTUDIO_MAX_EDGES = 256
DEMOSTUDIO_MAX_DURATION = 600.0
DEMOSTUDIO_WPS = 2.5
DEMOSTUDIO_WPS_MAX = 3.2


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


def _layout_nodes(raw, sid, width, height):
    """Grid-layout diagram nodes; measure edges."""
    nodes_raw = raw.get("nodes") or []
    edges_raw = raw.get("edges") or []
    if not isinstance(nodes_raw, (list, tuple)) \
            or not isinstance(edges_raw, (list, tuple)):
        raise ValueError("step %s nodes/edges lists" % sid)
    nodes, seen = [], set()
    for item in nodes_raw:
        if not isinstance(item, dict):
            raise ValueError("step %s node dict" % sid)
        nid = str(item.get("id") or "").strip()
        if not nid or nid in seen:
            raise ValueError(
                "step %s node id missing/duplicate" % sid)
        seen.add(nid)
        nodes.append({"id": nid,
                      "label": str(item.get("label")
                                   or nid).strip()})
    if not nodes:
        cols = 1
    elif len(nodes) <= 4:
        cols = len(nodes)
    else:
        cols = max(1, int(len(nodes) ** 0.5 + 0.999))
    rows = (len(nodes) + cols - 1) // cols if nodes else 1
    cell_w = (width - 160.0) / cols
    cell_h = (height - 220.0) / rows
    for pos, node in enumerate(nodes):
        col, row = pos % cols, pos // cols
        node["x"] = round(80.0 + col * cell_w
                          + cell_w * 0.1, 3)
        node["y"] = round(110.0 + row * cell_h
                          + cell_h * 0.2, 3)
        node["w"] = round(cell_w * 0.8, 3)
        node["h"] = round(min(90.0, cell_h * 0.6), 3)
        node["cx"] = round(node["x"] + node["w"] / 2, 3)
        node["cy"] = round(node["y"] + node["h"] / 2, 3)
    by_id = {n["id"]: n for n in nodes}
    edges, unknown = [], []
    for item in edges_raw:
        if not isinstance(item, dict):
            raise ValueError("step %s edge dict" % sid)
        src = str(item.get("from") or "").strip()
        dst = str(item.get("to") or "").strip()
        length = None
        if src in by_id and dst in by_id:
            dx = by_id[dst]["cx"] - by_id[src]["cx"]
            dy = by_id[dst]["cy"] - by_id[src]["cy"]
            length = round((dx * dx + dy * dy) ** 0.5, 3)
        else:
            unknown.append("%s->%s" % (src, dst))
        edges.append({"from": src, "to": dst,
                      "label": str(item.get("label")
                                   or "").strip(),
                      "length": length})
    highlight = str(raw.get("highlight") or "").strip()
    if highlight and highlight not in by_id:
        unknown.append("highlight:%s" % highlight)
    return nodes, edges, highlight, unknown


def _measure_shot(raw, sid, width, height):
    """Focus-inside and letterbox for a screenshot."""
    shot = raw.get("shot")
    if not isinstance(shot, dict):
        raise ValueError("step %s screenshot needs shot"
                         % sid)
    sw = _num(shot.get("width"),
              "step %s shot width" % sid)
    sh = _num(shot.get("height"),
              "step %s shot height" % sid)
    if sw <= 0 or sh <= 0:
        raise ValueError("step %s shot size invalid" % sid)
    focus = shot.get("focus") or {}
    if not isinstance(focus, dict):
        raise ValueError("step %s focus dict" % sid)
    fx = _num(focus.get("x", 0), "focus x")
    fy = _num(focus.get("y", 0), "focus y")
    fw = _num(focus.get("w", sw), "focus w")
    fh = _num(focus.get("h", sh), "focus h")
    scale = min(width / sw, height / sh)
    drawn_w, drawn_h = sw * scale, sh * scale
    return {
        "width": sw, "height": sh,
        "focus": {"x": fx, "y": fy, "w": fw, "h": fh},
        "focus_inside": bool(
            fx >= 0 and fy >= 0 and fw > 0 and fh > 0
            and fx + fw <= sw and fy + fh <= sh),
        "scale": round(scale, 6),
        "pad_x": round((width - drawn_w) / 2, 3),
        "pad_y": round((height - drawn_h) / 2, 3),
        "letterbox_fraction": round(
            1.0 - (drawn_w * drawn_h) / (width * height), 6)}


def demostudio_compile(title, steps, width=1280,
                       height=720, fps=30):
    """Compile a JSON storyboard into a narrated demo plan.

    ``steps`` is [{id, kind title/diagram/screenshot/code,
    duration_s (optional), narration, caption, heading,
    nodes, edges, highlight, shot, lines}]. Narration
    words drive a missing duration at 2.5 words/s and
    validate a declared one; diagram nodes are laid out
    on a deterministic grid with edge lengths measured;
    screenshot focus/letterbox, caption coverage/speed,
    silent/long/fast steps are all measured. Structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("demostudio title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if not isinstance(steps, (list, tuple)) or not (
            1 <= len(steps) <= DEMOSTUDIO_MAX_STEPS):
        raise ValueError("steps 1..%d"
                         % DEMOSTUDIO_MAX_STEPS)
    parsed, seen, start = [], set(), 0.0
    total_nodes = total_edges = 0
    for pos, raw in enumerate(steps):
        if not isinstance(raw, dict):
            raise ValueError("step %d must be a dict" % pos)
        sid = str(raw.get("id") or "").strip()
        if not sid or sid in seen:
            raise ValueError(
                "step id missing/duplicate: %r" % (sid,))
        seen.add(sid)
        kind = str(raw.get("kind") or "").strip().lower()
        if kind not in DEMOSTUDIO_KINDS:
            raise ValueError("step %s kind %r unknown"
                             % (sid, kind))
        narration = str(raw.get("narration") or "").strip()
        caption = str(raw.get("caption")
                      or narration).strip()
        words = len(narration.split()) if narration else 0
        if raw.get("duration_s") is None:
            duration = max(2.0, words / DEMOSTUDIO_WPS
                           + 0.5) if words else 2.0
            derived = True
        else:
            duration = _num(raw.get("duration_s"),
                            "step %s duration" % sid)
            derived = False
        if duration <= 0:
            raise ValueError("step %s duration <= 0" % sid)
        nodes, edges, highlight, unknown = [], [], "", []
        shot = None
        lines = []
        if kind == "diagram":
            nodes, edges, highlight, unknown = \
                _layout_nodes(raw, sid, width, height)
            if not nodes:
                raise ValueError(
                    "step %s diagram needs nodes" % sid)
        elif kind == "screenshot":
            shot = _measure_shot(raw, sid, width, height)
        elif kind == "code":
            raw_lines = raw.get("lines") or []
            if not isinstance(raw_lines, (list, tuple)) \
                    or not raw_lines:
                raise ValueError(
                    "step %s code needs lines" % sid)
            lines = [str(line) for line in raw_lines]
        total_nodes += len(nodes)
        total_edges += len(edges)
        parsed.append({
            "id": sid, "kind": kind,
            "start_s": round(start, 6),
            "duration_s": round(duration, 6),
            "end_s": round(start + duration, 6),
            "duration_derived": derived,
            "frames": int(round(duration * fps)),
            "heading": str(raw.get("heading")
                           or "").strip(),
            "narration": narration, "words": words,
            "words_per_s": round(words / duration, 3)
            if words else 0.0,
            "caption": caption,
            "caption_cps": round(len(caption) / duration, 3)
            if caption else 0.0,
            "nodes": nodes, "edges": edges,
            "highlight": highlight,
            "unknown_refs": unknown, "shot": shot,
            "lines": lines,
            "longest_line": max((len(l) for l in lines),
                                default=0)})
        start += duration
    if start > DEMOSTUDIO_MAX_DURATION:
        raise ValueError("demo longer than %ss"
                         % DEMOSTUDIO_MAX_DURATION)
    if total_nodes > DEMOSTUDIO_MAX_NODES \
            or total_edges > DEMOSTUDIO_MAX_EDGES:
        raise ValueError("node/edge budget exceeded")
    captioned = sum(s["duration_s"] for s in parsed
                    if s["caption"])
    out = {
        "title": title, "width": width, "height": height,
        "fps": fps, "steps": parsed,
        "stats": {
            "steps": len(parsed),
            "duration_s": round(start, 6),
            "frames": sum(s["frames"] for s in parsed),
            "words": sum(s["words"] for s in parsed),
            "nodes": total_nodes, "edges": total_edges,
            "caption_coverage": round(
                captioned / start, 6) if start else 0.0,
            "unknown_refs": [r for s in parsed
                             for r in s["unknown_refs"]],
            "focus_outside": [s["id"] for s in parsed
                              if s["shot"] and not
                              s["shot"]["focus_inside"]],
            "narration_overflow": [
                s["id"] for s in parsed
                if s["words_per_s"] > DEMOSTUDIO_WPS_MAX],
            "silent_steps": [s["id"] for s in parsed
                             if not s["narration"]],
            "long_steps": [s["id"] for s in parsed
                           if s["duration_s"] > 15.0],
            "fast_captions": [s["id"] for s in parsed
                              if s["caption_cps"] > 25.0],
            "heavy_letterbox": [
                s["id"] for s in parsed if s["shot"]
                and s["shot"]["letterbox_fraction"] > 0.4],
            "long_code_lines": [s["id"] for s in parsed
                                if s["longest_line"] > 80]}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _srt_time(seconds):
    ms = int(round(seconds * 1000))
    return "%02d:%02d:%02d,%03d" % (
        ms // 3600000, (ms // 60000) % 60,
        (ms // 1000) % 60, ms % 1000)


def demostudio_srt_text(title, steps, width=1280,
                        height=720, fps=30):
    """Caption sidecar (SRT) compiled from the storyboard."""
    req = demostudio_compile(title, steps, width, height,
                             fps)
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


def demostudio_manifest_text(title, steps, width=1280,
                             height=720, fps=30):
    """ffmpeg concat-demuxer manifest, one clip per step."""
    req = demostudio_compile(title, steps, width, height,
                             fps)
    lines = ["# demostudio %s %gx%g @%g fps, %.3fs"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"])]
    for step in req["steps"]:
        lines.append("file 'scenes/%s.mp4'" % step["id"])
        lines.append("duration %.3f" % step["duration_s"])
    return "\n".join(lines) + "\n"


def demostudio_png_bytes(title, steps, width=1280,
                         height=720, fps=30):
    """Storyboard sheet: one panel per step, drawn by code."""
    from PIL import Image, ImageDraw
    req = demostudio_compile(title, steps, width, height,
                             fps)
    cols = min(3, len(req["steps"]))
    rows = (len(req["steps"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = {"title": (95, 143, 209),
             "diagram": (127, 201, 127),
             "screenshot": (232, 179, 75),
             "code": (209, 127, 191)}
    for pos, step in enumerate(req["steps"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=(38, 44, 66),
                       outline=fills[step["kind"]], width=2)
        draw.text((ox + 12, oy + 10),
                  "%s [%s] %.1fs" % (step["id"],
                                     step["kind"],
                                     step["duration_s"]),
                  fill=(240, 240, 245))
        if step["kind"] == "diagram":
            scale_x = (cell_w - 60) / req["width"]
            scale_y = (cell_h - 120) / req["height"]
            centres = {}
            for node in step["nodes"]:
                x = ox + 24 + node["x"] * scale_x
                y = oy + 44 + node["y"] * scale_y
                w = max(34.0, node["w"] * scale_x)
                h = max(20.0, node["h"] * scale_y)
                centres[node["id"]] = (x + w / 2, y + h / 2)
                hot = node["id"] == step["highlight"]
                draw.rectangle(
                    [x, y, x + w, y + h],
                    fill=(232, 179, 75) if hot
                    else (95, 143, 209))
                draw.text((x + 4, y + 4), node["label"][:14],
                          fill=(24, 24, 32))
            for edge in step["edges"]:
                if edge["from"] in centres \
                        and edge["to"] in centres:
                    draw.line([centres[edge["from"]],
                               centres[edge["to"]]],
                              fill=(240, 240, 245), width=2)
        elif step["kind"] == "screenshot" and step["shot"]:
            shot = step["shot"]
            sx = (cell_w - 60) / shot["width"]
            sy = (cell_h - 120) / shot["height"]
            focus = shot["focus"]
            draw.rectangle(
                [ox + 24, oy + 44, ox + cell_w - 36,
                 oy + cell_h - 76], fill=(60, 66, 88))
            draw.rectangle(
                [ox + 24 + focus["x"] * sx,
                 oy + 44 + focus["y"] * sy,
                 ox + 24 + (focus["x"] + focus["w"]) * sx,
                 oy + 44 + (focus["y"] + focus["h"]) * sy],
                outline=(232, 95, 95), width=3)
        elif step["kind"] == "code":
            for i, line in enumerate(step["lines"][:6]):
                draw.text((ox + 16, oy + 44 + i * 20),
                          line[:42], fill=(180, 240, 200))
        else:
            draw.text((ox + 16, oy + 70),
                      (step["heading"] or step["id"])[:36],
                      fill=(240, 240, 245))
        draw.text((ox + 12, oy + cell_h - 34),
                  step["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "demostudio %s: %d steps, %.1fs, %d frames @%g"
        % (req["title"], st["steps"], st["duration_s"],
           st["frames"], req["fps"]),
        "narration %d words  captions %.0f%%  nodes %d"
        % (st["words"], 100 * st["caption_coverage"],
           st["nodes"]),
        "silent %s  overflow %s  unknown %s"
        % (st["silent_steps"], st["narration_overflow"],
           st["unknown_refs"]),
        "demostudio sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def demostudio_svg_text(title, steps, width=1280,
                        height=720, fps=30):
    """Step timeline as SVG, from the compile."""
    req = demostudio_compile(title, steps, width, height,
                             fps)
    total = max(req["stats"]["duration_s"], 0.001)
    scale = 860.0 / total
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="%d">'
             % (120 + 44 * len(req["steps"])),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = {"title": "#5f8fd1", "diagram": "#7fc97f",
             "screenshot": "#e8b34b", "code": "#d17fbf"}
    for i, step in enumerate(req["steps"]):
        y = 30 + i * 44
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="26" fill="%s" fill-opacity="0.8"/>'
            % (20 + step["start_s"] * scale, y,
               max(4.0, step["duration_s"] * scale),
               fills[step["kind"]]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s [%s] %.1fs %d words</text>'
            % (26 + step["start_s"] * scale, y + 17,
               step["id"], step["kind"],
               step["duration_s"], step["words"]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">demostudio %s: %d steps, %.1fs, '
        '%d frames, %d words</text>'
        % (70 + 44 * len(req["steps"]), req["title"],
           st["steps"], st["duration_s"], st["frames"],
           st["words"]))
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

    demo = d.get("demo") if isinstance(d, dict) else None
    if not isinstance(demo, dict) \
            or not str(demo.get("name") or "").strip():
        add("demostudio-demo-undeclared", "error",
            "demo name not declared", "declare demo {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("demostudio-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only; the demo host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = demostudio_compile(
            d.get("title"), d.get("steps"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("demostudio-invalid-input", "error", str(exc),
            "declare steps the demo can actually take",
            "voice-led")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"steps": st["steps"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "words": st["words"],
                 "sha256": proof["sha256"]}
        if st["unknown_refs"]:
            add("demostudio-unknown-ref", "error",
                "diagram reference(s) unresolved: %s"
                % (st["unknown_refs"],),
                "point every edge/highlight at a node",
                "diagram")
        if st["focus_outside"]:
            add("demostudio-focus-outside", "error",
                "screenshot focus leaves the shot: %s"
                % (st["focus_outside"],),
                "keep the focus rectangle inside",
                "screenshot")
        if st["narration_overflow"]:
            add("demostudio-narration-overflow", "error",
                "narration over %.1f words/s in: %s"
                % (DEMOSTUDIO_WPS_MAX,
                   st["narration_overflow"]),
                "lengthen the step or cut words",
                "voice-led")
        if st["caption_coverage"] < 0.5:
            add("demostudio-caption-coverage", "error",
                "captions cover only %.0f%% of the demo"
                % (100 * st["caption_coverage"]),
                "caption at least half the demo",
                "captioned")
        if st["silent_steps"]:
            add("demostudio-silent-step", "warning",
                "step(s) with no narration: %s"
                % (st["silent_steps"],),
                "narrate every step or accept silence",
                "voice-led")
        if st["long_steps"]:
            add("demostudio-long-step", "warning",
                "step(s) over 15s: %s" % (st["long_steps"],),
                "split long steps", "voice-led")
        if st["fast_captions"]:
            add("demostudio-fast-caption", "warning",
                "caption(s) over 25 chars/s: %s"
                % (st["fast_captions"],),
                "shorten the caption or lengthen the step",
                "captioned")
        if st["heavy_letterbox"]:
            add("demostudio-heavy-letterbox", "warning",
                "screenshot(s) mostly letterbox: %s"
                % (st["heavy_letterbox"],),
                "match the shot aspect to the frame",
                "screenshot")
        if st["long_code_lines"]:
            add("demostudio-long-code-line", "warning",
                "code line(s) over 80 chars in: %s"
                % (st["long_code_lines"],),
                "wrap code for the frame", "diagram")
        if complete:
            if rendered != proof:
                add("demostudio-rendered-mismatch", "error",
                    "rendered demostudio differs from "
                    "demostudio_compile output",
                    "ship demostudio_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in DEMOSTUDIO_STATUSES:
        add("demostudio-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("demostudio-output-failed", "error",
            "demostudio marked failed",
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
                "code": "demostudio-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "demostudio-accept-unknown-code",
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
        raise ValueError("demostudio bundle must be a dict")
    out = {"demo": d.get("demo"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "steps": d.get("steps")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def demostudio_plan(d):
    """Plan the storyboard-to-demo gate. ``d`` is
    {"demo": {"name"}, "licence": "contract-only",
    "title", "steps", "width", "height", "fps",
    "rendered": <demostudio_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("demostudio", _normalise,
                      _evaluate, d)


def demostudio_check(plan):
    """Validate a :func:`demostudio_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "demostudio":
        raise ValueError("not a demostudio_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "demostudio_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "demostudio_verified": verified,
            "facts": facts,
            "coverage": demostudio_coverage()}


def demostudio_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(demostudio_check,
                        demostudio_text, plan)


def demostudio_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("demostudio", demostudio_check, plan)


def demostudio_coverage():
    """The six storyboard-to-demo guarantees, all
    enforced, plus honest pipeline coverage: the Pen
    compiles timing, layout, captions and manifest
    itself; the demo host that inspired the shape and
    any TTS/ffmpeg render stay outside."""
    return {"total": len(DEMOSTUDIO_GUARANTEES),
            "enforced": len(DEMOSTUDIO_GUARANTEES),
            "guarantees": [g[0]
                           for g in DEMOSTUDIO_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "demo, contract-only licence"},
                {"stage": "voice-led", "status": "covered",
                 "note": "words drive/validate duration"},
                {"stage": "diagram", "status": "covered",
                 "note": "grid layout, edges measured"},
                {"stage": "screenshot", "status": "covered",
                 "note": "focus + letterbox measured"},
                {"stage": "captioned", "status": "covered",
                 "note": "SRT cues + coverage/speed"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {demo, licence, title, steps}
    فيُجمَّع الديمو هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "demostudio needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("steps"):
            raise ValueError(
                "demostudio needs rendered, or "
                "title+steps")
        bundle["rendered"] = demostudio_compile(
            bundle["title"], bundle["steps"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = demostudio_report(demostudio_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الستوري بورد إلى ديمو: خطوات عنوان/"
        "مخطط/لقطة شاشة/كود تُجمَّع إلى ديمو مسرود — "
        "كلمات السرد تقود المدة الغائبة وتتحقق من "
        "المعلنة، عقد المخطط على شبكة حتمية وحوافها "
        "وإبرازها تُقاس، تركيز لقطة الشاشة "
        "والليتربوكس يُقاسان، والتعليقات SRT "
        "وتغطيتها وسرعة قراءتها والصامت والطويل "
        "وسطر الكود الطويل تُسمّى، وورقة PNG وخط "
        "SVG وبيان concat قبل الشحن",
        "demo{name}, licence, title, steps, width?, "
        "height?, fps?, rendered? | title+steps, "
        "accepted?"),
}
