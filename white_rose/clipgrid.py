"""
بوابة عقد مصدر طويل إلى شورتات معنونة (film.clipgrid).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``clipgrid`` في القلم الحي: مصدر طويل واحد
يدخل وشورتات 9:16 معنونة تخرج والنشر بسياسة؛ هنا
تُختار لحظات أفضل خطاف غير المتداخلة من مرشحين
معلنين فعلًا، وتُحسب مناطق كل تخطيط وقطع تعليقات
موقوتة بالكلمات، وتُصيَّر ورقة الاتصال محليًا،
وتُفرض سياسة النشر (لا شيء ينشر بلا اعتماد).
نموذج Aashish-po/clip-grid مدروس منها (MIT كما
دوّنها القلم في مسح الاكتشاف run 211: مولّد مقاطع
محلي أولًا يحوّل فيديوهات طويلة وبثًا إلى شورتات
1080x1920 معنونة بثمانية تخطيطات مكانية وتعليقات
موقوتة بالكلمات ونشر مضبوط بسياسة؛ عقد فقط،
التطبيق المضيف ومزودو ASR/LLM ونشر المنصات
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث clipgrid وclip-grid في white_rose لم يجد
شيئًا): ``film.shortpack`` مجلد استوديو واحد
وخطافات تُسجَّل هناك؛ clipgrid تبدأ من مرشحين
كثيرين في مصدر طويل واحد وتثبت أن المجموعة
المختارة لا تتداخل وتلائم 9:16 وتطيع السياسة.

- :func:`clipgrid_layout_regions` مناطق تخطيط.
- :func:`clipgrid_caption_chunks` قطع تعليقات.
- :func:`clipgrid_compile` اختيار وتجميع الشورتات.
- :func:`clipgrid_png_bytes` ورقة اتصال 9:16.
- :func:`clipgrid_svg_text` ملخص SVG.
- :func:`clipgrid_manifest_text` بيان المختار.
- :func:`clipgrid_export_json_text` تصدير JSON.
- :func:`clipgrid_export_csv_text` تصدير CSV.
البوابة ``clipgrid_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title,
source_duration_s, candidates, policy, width,
height, rendered, status, accepted} بثماني ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد والبصمة
مربوطان بالمشترك (طيّ تدقيق 210). تحذير واحد خاص
بالوردة: كل المختار بتخطيط واحد يجعل الشورتات
رتيبة الشكل فيحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف Aashish-po/clip-grid (MIT كما
دوّنها القلم، عقد فقط) وتطبيقه ومزودوه ونشر
منصاته يبقون خارجًا؛ البوابة تختار وتصيّر وتحكم
هنا محليًا.
"""

import csv
import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.clipgrid"

# ثمانية تخطيطات مكانية؛ المناطق (x, y, w, h) كسور
# من إطار 9:16 وتبلطه بلا تداخل.
CLIPGRID_LAYOUTS = {
    "full-frame": (("video", 0.0, 0.0, 1.0, 1.0),),
    "face-top": (("face", 0.0, 0.0, 1.0, 0.4),
                 ("scene", 0.0, 0.4, 1.0, 0.6)),
    "face-bottom": (("scene", 0.0, 0.0, 1.0, 0.6),
                    ("face", 0.0, 0.6, 1.0, 0.4)),
    "split-stack": (("top", 0.0, 0.0, 1.0, 0.5),
                    ("bottom", 0.0, 0.5, 1.0, 0.5)),
    "picture-in-picture": (("scene", 0.0, 0.0, 1.0, 0.75),
                           ("inset", 0.0, 0.75, 0.5, 0.25),
                           ("caption", 0.5, 0.75, 0.5, 0.25)),
    "caption-band": (("video", 0.0, 0.0, 1.0, 0.8),
                     ("caption", 0.0, 0.8, 1.0, 0.2)),
    "blur-fill": (("fill-top", 0.0, 0.0, 1.0, 0.25),
                  ("video", 0.0, 0.25, 1.0, 0.5),
                  ("fill-bottom", 0.0, 0.75, 1.0, 0.25)),
    "grid-2x2": (("q1", 0.0, 0.0, 0.5, 0.5),
                 ("q2", 0.5, 0.0, 0.5, 0.5),
                 ("q3", 0.0, 0.5, 0.5, 0.5),
                 ("q4", 0.5, 0.5, 0.5, 0.5)),
}
CLIPGRID_CAPTION_STYLES = ("bounce", "hype", "clean")
CLIPGRID_PLATFORMS = ("youtube-shorts", "instagram-reels",
                      "tiktok")
CLIPGRID_GUARANTEES = (
    ("declared", "title, source duration and contract-only "
     "licence declared; a claimed non-contract licence "
     "blocks"),
    ("selection", "best-hook candidates selected greedily, "
     "non-overlapping, inside the source, within the "
     "policy duration and count bounds; every rejection "
     "carries its reason"),
    ("layouts", "each selected clip uses one of the eight "
     "layouts whose regions tile the 9:16 frame"),
    ("captions", "word-timed captions chunked at most four "
     "words, inside the clip span, first word within the "
     "3s hook window, text fits the caption width"),
    ("hook", "every selected clip clears the policy "
     "minimum hook score and carries a title"),
    ("policy", "publishing only to known platforms and "
     "only when the policy approves it; unapproved "
     "publishing blocks"),
    ("rendered", "the selected set is really rendered "
     "locally as a 9:16 contact sheet and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
CLIPGRID_STATUSES = ("completed", "failed")
CLIPGRID_MAX_ITEMS = 65536
CLIPGRID_HOOK_WINDOW_S = 3.0
CLIPGRID_MAX_CHUNK_WORDS = 4
CLIPGRID_MAX_CHUNK_CHARS = 42

_clipgrid_num = _gate_num_finite_named
_clipgrid_hash = _gate_hash


def clipgrid_layout_regions(layout, width=1080, height=1920):
    """مناطق بكسل لتخطيط واحد في إطار 9:16."""
    if layout not in CLIPGRID_LAYOUTS:
        raise ValueError("unknown layout %r" % (layout,))
    width = int(_clipgrid_num(width, "width"))
    height = int(_clipgrid_num(height, "height"))
    if width < 90 or height < 160 or \
            abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    return [{"name": name,
             "x": round(x * width), "y": round(y * height),
             "w": round(w * width), "h": round(h * height)}
            for name, x, y, w, h in CLIPGRID_LAYOUTS[layout]]


def clipgrid_caption_chunks(words, clip_start_s):
    """تقطيع توقيتات كلمات (ثوانٍ مطلقة) إلى قطع
    تعليقات نسبة إلى بداية المقطع، أربع كلمات على
    الأكثر لكل قطعة."""
    if not isinstance(words, list) or not words:
        raise ValueError("words must be a non-empty list")
    rows = []
    for w in words:
        if not isinstance(w, dict):
            raise ValueError("each word must be a dict")
        rows.append({
            "w": str(w.get("w") or ""),
            "start_s": round(_clipgrid_num(
                w.get("start_s"), "start_s"), 6),
            "end_s": round(_clipgrid_num(
                w.get("end_s"), "end_s"), 6)})
    chunks = []
    for i in range(0, len(rows), CLIPGRID_MAX_CHUNK_WORDS):
        part = rows[i:i + CLIPGRID_MAX_CHUNK_WORDS]
        text = " ".join(p["w"] for p in part)
        chunks.append({
            "text": text,
            "start_s": round(part[0]["start_s"]
                             - clip_start_s, 6),
            "end_s": round(part[-1]["end_s"]
                           - clip_start_s, 6),
            "words": len(part), "chars": len(text),
            "fits": len(text) <= CLIPGRID_MAX_CHUNK_CHARS})
    return rows, chunks


def _clipgrid_policy(policy):
    p = policy if isinstance(policy, dict) else {}
    out = {
        "min_s": round(_clipgrid_num(
            p.get("min_s", 10), "min_s"), 6),
        "max_s": round(_clipgrid_num(
            p.get("max_s", 60), "max_s"), 6),
        "max_clips": int(_clipgrid_num(
            p.get("max_clips", 5), "max_clips")),
        "min_hook": round(_clipgrid_num(
            p.get("min_hook", 50), "min_hook"), 6),
        "publish": bool(p.get("publish", False)),
        "approved": bool(p.get("approved", False)),
        "platforms": [str(x) for x in
                      (p.get("platforms") or [])]}
    if out["min_s"] <= 0 or out["max_s"] < out["min_s"]:
        raise ValueError("policy duration bounds invalid")
    if out["max_clips"] < 1:
        raise ValueError("max_clips must be at least 1")
    if not 0 <= out["min_hook"] <= 100:
        raise ValueError("min_hook must be within 0..100")
    return out


def clipgrid_compile(title, source_duration_s, candidates,
                     policy=None, width=540, height=960):
    """اختيار وتجميع شورتات 9:16 معنونة من مصدر طويل
    واحد. يعيد التجميع المبصوم الذي تعيد البوابة
    اشتقاقه حرفيًا: مقاطع مختارة بمناطق تخطيط وقطع
    تعليقات، ومرشحون مرفوضون بأسبابهم، وحكم سياسة
    مقاس."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    source = _clipgrid_num(source_duration_s,
                           "source_duration_s")
    if source <= 0:
        raise ValueError("source_duration_s must be positive")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("candidates must be a non-empty list")
    if len(candidates) > CLIPGRID_MAX_ITEMS:
        raise ValueError("too many candidates")
    pol = _clipgrid_policy(policy)
    width = int(_clipgrid_num(width, "width"))
    height = int(_clipgrid_num(height, "height"))
    clipgrid_layout_regions("full-frame", width, height)

    rows = []
    for c in candidates:
        if not isinstance(c, dict):
            raise ValueError("each candidate must be a dict")
        rows.append({
            "id": str(c.get("id") or ""),
            "title": str(c.get("title") or ""),
            "start_s": round(_clipgrid_num(
                c.get("start_s"), "start_s"), 6),
            "end_s": round(_clipgrid_num(
                c.get("end_s"), "end_s"), 6),
            "hook": round(_clipgrid_num(
                c.get("hook", 0), "hook"), 6),
            "layout": str(c.get("layout") or ""),
            "caption_style": str(c.get("caption_style")
                                 or "clean"),
            "words": c.get("words")})
    ids = [r["id"] for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1 or not i})

    def reject_reason(r, taken):
        dur = r["end_s"] - r["start_s"]
        if r["id"] in dup:
            return "duplicate-id"
        if r["start_s"] < 0 or r["end_s"] > source \
                or dur <= 0:
            return "outside-source"
        if dur < pol["min_s"]:
            return "too-short"
        if dur > pol["max_s"]:
            return "too-long"
        if not 0 <= r["hook"] <= 100:
            return "hook-out-of-range"
        if r["hook"] < pol["min_hook"]:
            return "below-min-hook"
        if not r["title"].strip():
            return "untitled"
        if r["layout"] not in CLIPGRID_LAYOUTS:
            return "unknown-layout"
        if r["caption_style"] not in CLIPGRID_CAPTION_STYLES:
            return "unknown-caption-style"
        try:
            words, chunks = clipgrid_caption_chunks(
                r["words"], r["start_s"])
        except (ValueError, TypeError):
            return "bad-words"
        if any(not w["w"].strip() or w["end_s"] <= w["start_s"]
               or w["start_s"] < r["start_s"]
               or w["end_s"] > r["end_s"] for w in words):
            return "words-outside-clip"
        if any(words[i]["start_s"] < words[i - 1]["end_s"]
               for i in range(1, len(words))):
            return "words-overlap"
        if chunks[0]["start_s"] > CLIPGRID_HOOK_WINDOW_S:
            return "hook-too-late"
        if not all(ch["fits"] for ch in chunks):
            return "caption-overflow"
        if any(r["start_s"] < t[1] and t[0] < r["end_s"]
               for t in taken):
            return "overlaps-selected"
        return None

    ranked = sorted(rows, key=lambda r: (-r["hook"],
                                         r["start_s"], r["id"]))
    selected, rejected, taken = [], [], []
    for r in ranked:
        reason = reject_reason(r, taken)
        if reason is None and len(selected) >= pol["max_clips"]:
            reason = "over-max-clips"
        if reason is not None:
            rejected.append({"id": r["id"], "hook": r["hook"],
                             "reason": reason})
            continue
        words, chunks = clipgrid_caption_chunks(
            r["words"], r["start_s"])
        taken.append((r["start_s"], r["end_s"]))
        selected.append({
            "id": r["id"], "title": r["title"],
            "start_s": r["start_s"], "end_s": r["end_s"],
            "duration_s": round(r["end_s"] - r["start_s"], 6),
            "hook": r["hook"], "layout": r["layout"],
            "caption_style": r["caption_style"],
            "regions": clipgrid_layout_regions(
                r["layout"], width, height),
            "chunks": chunks,
            "words": len(words)})
    selected.sort(key=lambda r: r["start_s"])
    unknown_platforms = [p for p in pol["platforms"]
                         if p not in CLIPGRID_PLATFORMS]
    publish_blocked = bool(pol["publish"] and (
        not pol["approved"] or not pol["platforms"]
        or unknown_platforms))
    stats = {
        "candidates": len(rows), "selected": len(selected),
        "rejected": len(rejected),
        "selected_s": round(sum(r["duration_s"]
                                for r in selected), 6),
        "mean_hook": round(sum(r["hook"] for r in selected)
                           / len(selected), 6)
        if selected else None,
        "layouts_used": sorted({r["layout"]
                                for r in selected}),
        "duplicate_ids": dup,
        "unknown_platforms": unknown_platforms,
        "publish": pol["publish"],
        "publish_blocked": publish_blocked,
        "ship_ready": bool(selected) and not publish_blocked}
    body = {"kind": "clipgrid-compile", "title": str(title),
            "source_duration_s": round(source, 6),
            "width": width, "height": height, "policy": pol,
            "selected": selected, "rejected": rejected,
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        clipgrid_png_bytes(title, source, candidates, policy,
                           width, height,
                           _compiled=body)).hexdigest()
    body["sha256"] = _clipgrid_hash(body)
    return body


def clipgrid_png_bytes(title, source_duration_s, candidates,
                       policy=None, width=540, height=960,
                       _compiled=None):
    """تصيير المجموعة المختارة ورقة اتصال من مصغّرات
    9:16: مناطق التخطيط والعنوان والخطاف وأول قطعة
    تعليق لكل مقطع. بكسلات حقيقية مرسومة محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or clipgrid_compile(
        title, source_duration_s, candidates, policy,
        width, height)
    sel = body["selected"]
    cols = max(1, min(4, len(sel)))
    rows_n = max(1, math.ceil(len(sel) / cols))
    tw, th = 270, 480
    img = Image.new("RGB", (cols * tw + (cols + 1) * 8,
                            rows_n * th + (rows_n + 1) * 8),
                    (16, 16, 20))
    draw = ImageDraw.Draw(img)
    palette = [(64, 96, 160), (160, 64, 96), (64, 160, 96),
               (160, 128, 64)]
    for i, clip in enumerate(sel):
        ox = 8 + (i % cols) * (tw + 8)
        oy = 8 + (i // cols) * (th + 8)
        for j, region in enumerate(clip["regions"]):
            x = ox + region["x"] * tw // body["width"]
            y = oy + region["y"] * th // body["height"]
            w = max(2, region["w"] * tw // body["width"])
            h = max(2, region["h"] * th // body["height"])
            draw.rectangle([x, y, x + w - 2, y + h - 2],
                           fill=palette[j % len(palette)],
                           outline=(240, 240, 240), width=1)
            draw.text((x + 6, y + 6), region["name"],
                      fill=(255, 255, 255))
        draw.rectangle([ox, oy + th - 64, ox + tw, oy + th],
                       fill=(0, 0, 0))
        draw.text((ox + 8, oy + th - 58),
                   clip["title"][:34], fill=(255, 255, 255))
        draw.text((ox + 8, oy + th - 40),
                   "hook %.0f %s %.0f-%.0fs"
                   % (clip["hook"], clip["layout"],
                      clip["start_s"], clip["end_s"]),
                   fill=(255, 220, 120))
        if clip["chunks"]:
            draw.text((ox + 8, oy + th - 22),
                      clip["chunks"][0]["text"][:38],
                      fill=(160, 255, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _clipgrid_args(d):
    return (d.get("title"), d.get("source_duration_s"),
            d.get("candidates"), d.get("policy"),
            d.get("width", 540), d.get("height", 960))


def clipgrid_svg_text(title, source_duration_s, candidates,
                      policy=None, **kw):
    proof = clipgrid_compile(title, source_duration_s,
                             candidates, policy, **kw)
    st = proof["stats"]
    bars = []
    for i, clip in enumerate(proof["selected"]):
        bars.append(
            '<rect x="%d" y="%d" width="%d" height="18" '
            'fill="#4060a0"/><text x="20" y="%d" '
            'font-size="13">%s hook %.0f %s</text>'
            % (20, 30 + i * 30, int(clip["hook"] * 4),
               44 + i * 30, clip["id"], clip["hook"],
               clip["layout"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">selected %d ship %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), st["selected"],
               st["ship_ready"]))


def clipgrid_manifest_text(title, source_duration_s,
                           candidates, policy=None, **kw):
    proof = clipgrid_compile(title, source_duration_s,
                             candidates, policy, **kw)
    st = proof["stats"]
    lines = ["clipgrid %s" % title,
             "source %.3fs candidates %d selected %d "
             "rejected %d" % (proof["source_duration_s"],
                              st["candidates"],
                              st["selected"],
                              st["rejected"])]
    for clip in proof["selected"]:
        lines.append("clip %s %.1f-%.1fs hook %.0f %s %s"
                     % (clip["id"], clip["start_s"],
                        clip["end_s"], clip["hook"],
                        clip["layout"],
                        clip["caption_style"]))
    for rej in proof["rejected"]:
        lines.append("rejected %s %s" % (rej["id"],
                                         rej["reason"]))
    lines.append("ship_ready %s render %s sha256 %s"
                 % (st["ship_ready"], proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def clipgrid_export_json_text(title, source_duration_s,
                              candidates, policy=None, **kw):
    return json.dumps(clipgrid_compile(
        title, source_duration_s, candidates, policy, **kw),
        indent=2, sort_keys=True) + "\n"


def clipgrid_export_csv_text(title, source_duration_s,
                             candidates, policy=None, **kw):
    proof = clipgrid_compile(title, source_duration_s,
                             candidates, policy, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "start_s", "end_s", "hook",
                     "layout", "caption_style", "chunks",
                     "status"])
    for clip in proof["selected"]:
        writer.writerow([clip["id"], clip["start_s"],
                         clip["end_s"], clip["hook"],
                         clip["layout"],
                         clip["caption_style"],
                         len(clip["chunks"]), "selected"])
    for rej in proof["rejected"]:
        writer.writerow([rej["id"], "", "", rej["hook"],
                         "", "", "", rej["reason"]])
    return buf.getvalue()


def _clipgrid_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("clipgrid-invalid-input", "error",
            "clipgrid bundle must be a dict",
            "declare a clipgrid bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("clipgrid-board-undeclared", "error",
            "clipgrid name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("clipgrid-licence", "error",
            "licence %r is not contract-only "
            "(Aashish-po/clip-grid, MIT; long source to "
            "captioned 9:16 shorts, 8 layouts, policy "
            "publishing; house pattern contract-only, host "
            "app outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = clipgrid_compile(*_clipgrid_args(d))
    except (ValueError, TypeError) as exc:
        add("clipgrid-invalid-input", "error", str(exc),
            "declare candidates/policy the compiler can "
            "hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"candidates": st["candidates"],
                 "selected": st["selected"],
                 "rejected": st["rejected"],
                 "mean_hook": st["mean_hook"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("clipgrid-none-selected", st["selected"] == 0,
             "no candidate survived selection",
             "declare a candidate inside the source, "
             "within bounds, over the hook floor",
             "selection"),
            ("clipgrid-duplicate-ids", st["duplicate_ids"],
             "duplicate candidate ids %s"
             % (st["duplicate_ids"],),
             "give every candidate a unique id",
             "selection"),
            ("clipgrid-publish-unapproved",
             st["publish_blocked"],
             "publishing requested without approval or "
             "with unknown platforms %s"
             % (st["unknown_platforms"],),
             "approve publishing and name known "
             "platforms, or do not publish", "policy"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        if st["selected"] > 1 \
                and len(st["layouts_used"]) == 1:
            add("clipgrid-single-layout", "warning",
                "all %d selected clips use layout %s"
                % (st["selected"], st["layouts_used"][0]),
                "vary layouts across the shorts", "layouts")
        if complete:
            if rendered != proof:
                add("clipgrid-rendered-mismatch", "error",
                    "rendered clipgrid compile differs from "
                    "clipgrid_compile output",
                    "ship clipgrid_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLIPGRID_STATUSES:
        add("clipgrid-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("clipgrid-output-failed", "error",
            "clipgrid marked failed",
            "recompile the shorts; do not ship")
    return findings, complete, verified, facts


def _clipgrid_evaluate(d):
    raw, complete, verified, facts = \
        _clipgrid_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "clipgrid-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding "
                                     "without a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "clipgrid-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _clipgrid_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("clipgrid bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title",
            "source_duration_s", "candidates", "policy")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def clipgrid_plan(d):
    """تخطّط بوابة clipgrid: board/licence/title/
    source_duration_s/candidates/policy + width/height/
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("clipgrid", _clipgrid_normalise,
                      _clipgrid_evaluate, d)


clipgrid_check = _gate_check_fn(
    "clipgrid", "a", _clipgrid_evaluate,
    "clipgrid_coverage",
    doc="تتحقق من قاموس :func:`clipgrid_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


clipgrid_report = _gate_report_fn(
    "clipgrid", clipgrid_check,
    doc="نتيجة البوابة + عدّات لكل كود لمجموعة شورتات.")


def clipgrid_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة clipgrid
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = clipgrid_check(plan)
    lines = ["clipgrid: %d error(s), %d warning(s), "
             "clipgrid_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["clipgrid_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def clipgrid_coverage():
    """ضمانات clipgrid الثماني، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تختار وتصيّر بنفسها
    (أفضل خطاف غير متداخل داخل المصدر، ثمانية
    تخطيطات تبلط 9:16، تعليقات أربع كلمات داخل
    المقطع ونافذة خطاف 3 ثوانٍ، نشر بسياسة معتمدة
    فقط)؛ التطبيق المضيف ومزودوه ونشر منصاته (MIT
    كما دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(CLIPGRID_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in CLIPGRID_GUARANTEES])


def _handler(payload):
    """حكم film.clipgrid على حزمة معلنة.

    بحمولة فيها title وsource_duration_s وcandidates
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("clipgrid needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source_duration_s") is None \
                or bundle.get("candidates") is None:
            raise ValueError(
                "clipgrid needs rendered, or "
                "title+source_duration_s+candidates")
        bundle["rendered"] = clipgrid_compile(
            bundle["title"], bundle["source_duration_s"],
            bundle["candidates"], bundle.get("policy"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = clipgrid_report(clipgrid_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد مصدر طويل إلى شورتات 9:16 معنونة محليًا: مرشحو أفضل خطاف يُختارون جشعًا بلا تداخل داخل المصدر وضمن حدّي مدة وعدد السياسة وكل رفض بسبب، وكل مقطع مختار بتخطيط من ثمانية مناطقها تبلط إطار 9:16، وتعليقات موقوتة بالكلمات مقطعة أربع كلمات على الأكثر داخل مدى المقطع وأول كلمة داخل نافذة خطاف 3 ثوانٍ ونص ملائم لعرض التعليق، وكل مختار يجتاز حد خطاف السياسة ويحمل عنوانًا، ونشر لمنصات معروفة فقط وعند اعتماد السياسة فقط ونشر غير معتمد يحظر، والمجموعة المختارة مصيّرة محليًا فعلًا ورقة اتصال 9:16 مبصومة، والتجميع يُشحن حرفيًا مبصومًا وورقة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (clipgrid clip-grid long source captioned shorts layouts hook policy publishing ship auditable)',
        'board{name}, licence, title, source_duration_s, candidates, policy?, width?, height?, rendered? | title+source_duration_s+candidates, accepted?'),
}
