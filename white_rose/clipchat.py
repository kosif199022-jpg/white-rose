"""
بوابة عقد لحظات مرتّبة بردود الفعل إلى مقاطع 9:16
(film.clipchat).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``clipchat`` في القلم الحي: لحظات من مصدر
طويل تُسجَّل من إشارات خطاف وضحك وعلوّ صوت ودردشة
بث، وتُختار الأفضل غير المتداخلة، وتُثبت مسارات
كاميرا افتراضية داخل قص 9:16، ويُحاسَب قص الصمت
المميت ثانية بثانية، وكل مقطع مختار يحمل حزمة نشر
كاملة، وتعديلات الدردشة سلسلة هاش قابلة للتراجع.
نموذج hajdu-patrik/clippy مدروس منها (MIT بشارة
README كما دوّنها القلم في مسح الاكتشاف run 212:
مقصّ محلي يحوّل فيديوهات وبودكاست وبثًا طويلًا إلى
مقاطع عمودية 9:16 — نموذج محلي يرتّب اللحظات
بالخطاف قارئًا ردود الفعل (ضحك ولحظات عالية
ودردشة بث)، وكاميرا افتراضية تؤطّر المتحدث أو
وجهًا فوق لعبة، وصمت مميت يُقص، وصوت يُتقن، وكل
مقطع يُشحن بغلاف وعنوان ووصف وسؤال تعليق وهاشتاغات
وعنوان ثانٍ A/B ونص منشور جاهز؛ والتعديلات تُطلب
بالدردشة وتُتراجع؛ عقد فقط، التطبيق المضيف
ومنزّله وASR/LLM والنشر خارجًا) — لا كود ولا نص
مضمّن، ولا يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث clipchat وclippy في white_rose لم يجد شيئًا):
``film.clipgrid`` درجة خطافها معلنة وتخطيطاتها
وسياسة نشرها محورها؛ clipchat تشتق الدرجة من
إشارات ردود الفعل وتثبت التأطير ومحاسبة الصمت
وحزمة النشر. و``film.shortpack`` مجلد استوديو
واحد لشورت واحد؛ clipchat تبدأ من مرشحين كثيرين
في مصدر طويل واحد.

- :func:`clipchat_score` درجة مرجّحة بردود الفعل.
- :func:`clipchat_camera_path` مسار كاميرا افتراضية.
- :func:`clipchat_deadair` محاسبة قص الصمت المميت.
- :func:`clipchat_compile` ترتيب واختيار وتجميع.
- :func:`clipchat_png_bytes` ورقة اتصال 9:16.
- :func:`clipchat_svg_text` ملخص SVG.
- :func:`clipchat_manifest_text` بيان المختار.
- :func:`clipchat_export_json_text` تصدير JSON.
- :func:`clipchat_export_csv_text` تصدير CSV.
البوابة ``clipchat_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, preset,
source_duration_s, candidates, edits, policy, width,
height, rendered, status, accepted} بثماني ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد والبصمة
مربوطان بالمشترك (طيّ تدقيق 210). تحذير واحد خاص
بالوردة: مقاطع مختارة بلا أي تعديل دردشة معلن
تُشحن بلا جولة مراجعة دردشة فيحذّر (القلم لا تحذير
عنده؛ موثّق، ولا يغيّر حقائق الإثبات الجيدة/السيئة:
الجيدة فيها تعديل واحد والسيئة تعديلها خاطئ).

حد صريح: مضيف hajdu-patrik/clippy (MIT كما دوّنها
القلم، عقد فقط) وتطبيقه ومنزّله وASR/LLM ونشره
يبقون خارجًا؛ البوابة تسجّل وتختار وتصيّر وتحكم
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

CAPABILITY = "film.clipchat"

CLIPCHAT_PRESETS = ("podcast", "facecam-stream",
                    "video-promo", "quick-shorts",
                    "funny-montage", "own-video")
CLIPCHAT_FRAMINGS = ("speaker", "facecam-game", "full")
# أوزان ردود الفعل: الخطاف يهيمن والباقي يكسر التعادل.
CLIPCHAT_WEIGHTS = {"hook": 0.55, "laughter": 0.15,
                    "loud": 0.15, "chat": 0.15}
CLIPCHAT_GUARANTEES = (
    ("declared", "title, preset, source duration and "
     "contract-only licence declared; a claimed "
     "non-contract licence blocks"),
    ("ranking", "score computed from hook + laughter + "
     "loud + chat signals; best moments selected "
     "non-overlapping inside the source; every rejection "
     "carries its reason"),
    ("framing", "virtual-camera keyframes keep the "
     "speaker inside the 9:16 crop, scale bounded, "
     "motion smooth between keyframes"),
    ("deadair", "dead-air cuts inside each clip are "
     "accounted: kept + cut equals the clip span, no "
     "kept segment is pure silence"),
    ("postpack", "each selected clip carries cover, "
     "title, distinct A/B title, description, comment "
     "question, hashtags and ready post text"),
    ("chatedits", "chat edit ops form an undoable hash "
     "chain; every op names its clip and can be undone "
     "back to the base hash"),
    ("rendered", "the selected set is really rendered "
     "locally as a 9:16 contact sheet and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
CLIPCHAT_STATUSES = ("completed", "failed")
CLIPCHAT_MAX_ITEMS = 65536
CLIPCHAT_MAX_PAN = 0.25
CLIPCHAT_MIN_SCALE = 1.0
CLIPCHAT_MAX_SCALE = 2.5
CLIPCHAT_SILENCE_DB = -45.0

_clipchat_num = _gate_num_finite_named
_clipchat_hash = _gate_hash


def clipchat_score(signals):
    """درجة لحظة مرجّحة بردود الفعل، 0..100."""
    if not isinstance(signals, dict):
        raise ValueError("signals must be a dict")
    total = 0.0
    for name, weight in CLIPCHAT_WEIGHTS.items():
        value = _clipchat_num(signals.get(name, 0), name)
        if not 0 <= value <= 100:
            raise ValueError("%s must be within 0..100"
                             % name)
        total += weight * value
    return round(total, 6)


def clipchat_camera_path(keyframes):
    """التحقق من إطارات كاميرا افتراضية {t_s, cx, cy,
    scale}: قص عرضه 1/scale مركزه (cx, cy) يبقى داخل
    إطار المصدر، والمراكز المتتالية تتحرك CLIPCHAT_MAX_PAN
    على الأكثر."""
    if not isinstance(keyframes, list) or not keyframes:
        raise ValueError("keyframes must be a non-empty list")
    rows = []
    for k in keyframes:
        if not isinstance(k, dict):
            raise ValueError("each keyframe must be a dict")
        rows.append({
            "t_s": round(_clipchat_num(k.get("t_s"), "t_s"), 6),
            "cx": round(_clipchat_num(k.get("cx"), "cx"), 6),
            "cy": round(_clipchat_num(k.get("cy"), "cy"), 6),
            "scale": round(_clipchat_num(
                k.get("scale"), "scale"), 6)})
    problems = []
    for i, r in enumerate(rows):
        half = 0.5 / r["scale"] if r["scale"] else 9
        if not CLIPCHAT_MIN_SCALE <= r["scale"] \
                <= CLIPCHAT_MAX_SCALE:
            problems.append("scale-out-of-range")
        if r["cx"] - half < -1e-9 or r["cx"] + half > 1 + 1e-9 \
                or r["cy"] - half < -1e-9 \
                or r["cy"] + half > 1 + 1e-9:
            problems.append("crop-outside-frame")
        if i and r["t_s"] <= rows[i - 1]["t_s"]:
            problems.append("keyframes-not-ordered")
        if i and math.hypot(r["cx"] - rows[i - 1]["cx"],
                            r["cy"] - rows[i - 1]["cy"]) \
                > CLIPCHAT_MAX_PAN:
            problems.append("camera-jump")
    return rows, sorted(set(problems))


def clipchat_deadair(segments, start_s, end_s):
    """محاسبة قص الصمت: مقاطع {start_s, end_s, db}
    تبلط مدى المقطع؛ المحفوظ فوق أرضية الصمت."""
    if not isinstance(segments, list) or not segments:
        raise ValueError("segments must be a non-empty list")
    rows = []
    for s in segments:
        if not isinstance(s, dict):
            raise ValueError("each segment must be a dict")
        rows.append({
            "start_s": round(_clipchat_num(
                s.get("start_s"), "start_s"), 6),
            "end_s": round(_clipchat_num(
                s.get("end_s"), "end_s"), 6),
            "db": round(_clipchat_num(s.get("db"), "db"), 6)})
    rows.sort(key=lambda r: r["start_s"])
    problems = []
    cursor = start_s
    kept = cut = 0.0
    for r in rows:
        if abs(r["start_s"] - cursor) > 1e-6 \
                or r["end_s"] <= r["start_s"]:
            problems.append("segments-do-not-tile")
        cursor = r["end_s"]
        span = r["end_s"] - r["start_s"]
        if r["db"] <= CLIPCHAT_SILENCE_DB:
            cut += span
        else:
            kept += span
    if abs(cursor - end_s) > 1e-6:
        problems.append("segments-do-not-tile")
    if kept <= 0:
        problems.append("all-dead-air")
    return {"kept_s": round(kept, 6),
            "cut_s": round(cut, 6),
            "segments": len(rows),
            "problems": sorted(set(problems))}


def _clipchat_postpack(pack):
    p = pack if isinstance(pack, dict) else {}
    out = {k: str(p.get(k) or "").strip() for k in
           ("cover", "title", "title_b", "description",
            "question", "post_text")}
    tags = p.get("hashtags") or []
    out["hashtags"] = [str(t).strip() for t in tags] \
        if isinstance(tags, list) else []
    problems = []
    for k in ("cover", "title", "title_b", "description",
              "question", "post_text"):
        if not out[k]:
            problems.append("missing-" + k)
    if out["title"] and out["title"] == out["title_b"]:
        problems.append("ab-title-not-distinct")
    if not out["hashtags"] or any(
            not t.startswith("#") or len(t) < 2
            for t in out["hashtags"]):
        problems.append("bad-hashtags")
    if out["question"] and "?" not in out["question"] \
            and "؟" not in out["question"]:
        problems.append("question-not-a-question")
    return out, problems


def clipchat_compile(title, preset, source_duration_s,
                     candidates, edits=None, policy=None,
                     width=540, height=960):
    """ترتيب واختيار وتجميع مقاطع 9:16 مسجّلة بردود
    الفعل مع مسار كاميرا ومحاسبة صمت وحزمة نشر وسلسلة
    تعديلات دردشة قابلة للتراجع. يعيد التجميع المبصوم
    الذي تعيد البوابة اشتقاقه حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if preset not in CLIPCHAT_PRESETS:
        raise ValueError("unknown preset %r" % (preset,))
    source = _clipchat_num(source_duration_s,
                           "source_duration_s")
    if source <= 0:
        raise ValueError("source_duration_s must be positive")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("candidates must be a non-empty list")
    if len(candidates) > CLIPCHAT_MAX_ITEMS:
        raise ValueError("too many candidates")
    pol = policy if isinstance(policy, dict) else {}
    min_s = _clipchat_num(pol.get("min_s", 10), "min_s")
    max_s = _clipchat_num(pol.get("max_s", 60), "max_s")
    max_clips = int(_clipchat_num(pol.get("max_clips", 5),
                                  "max_clips"))
    min_score = _clipchat_num(pol.get("min_score", 50),
                              "min_score")
    if min_s <= 0 or max_s < min_s or max_clips < 1 \
            or not 0 <= min_score <= 100:
        raise ValueError("policy bounds invalid")
    width = int(_clipchat_num(width, "width"))
    height = int(_clipchat_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")

    rows = []
    for c in candidates:
        if not isinstance(c, dict):
            raise ValueError("each candidate must be a dict")
        rows.append({
            "id": str(c.get("id") or ""),
            "start_s": round(_clipchat_num(
                c.get("start_s"), "start_s"), 6),
            "end_s": round(_clipchat_num(
                c.get("end_s"), "end_s"), 6),
            "signals": c.get("signals"),
            "framing": str(c.get("framing") or "speaker"),
            "keyframes": c.get("keyframes"),
            "segments": c.get("segments"),
            "postpack": c.get("postpack")})
    ids = [r["id"] for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1 or not i})

    def evaluate(r):
        dur = r["end_s"] - r["start_s"]
        if r["id"] in dup:
            return "duplicate-id", None, None, None, None
        if r["start_s"] < 0 or r["end_s"] > source \
                or dur <= 0:
            return "outside-source", None, None, None, None
        if dur < min_s:
            return "too-short", None, None, None, None
        if dur > max_s:
            return "too-long", None, None, None, None
        try:
            score = clipchat_score(r["signals"])
        except (ValueError, TypeError):
            return "bad-signals", None, None, None, None
        if score < min_score:
            return "below-min-score", score, None, None, None
        if r["framing"] not in CLIPCHAT_FRAMINGS:
            return "unknown-framing", score, None, None, None
        try:
            camera, problems = clipchat_camera_path(
                r["keyframes"])
        except (ValueError, TypeError):
            return "bad-keyframes", score, None, None, None
        if problems:
            return problems[0], score, None, None, None
        if camera[0]["t_s"] < r["start_s"] \
                or camera[-1]["t_s"] > r["end_s"]:
            return "keyframes-outside-clip", score, None, \
                None, None
        try:
            deadair = clipchat_deadair(
                r["segments"], r["start_s"], r["end_s"])
        except (ValueError, TypeError):
            return "bad-segments", score, None, None, None
        if deadair["problems"]:
            return deadair["problems"][0], score, None, \
                None, None
        pack, problems = _clipchat_postpack(r["postpack"])
        if problems:
            return problems[0], score, None, None, None
        return None, score, camera, deadair, pack

    ranked = []
    for r in rows:
        reason, score, camera, deadair, pack = evaluate(r)
        ranked.append((r, reason, score, camera, deadair,
                       pack))
    ranked.sort(key=lambda x: (-(x[2] or -1),
                               x[0]["start_s"], x[0]["id"]))
    selected, rejected, taken = [], [], []
    for r, reason, score, camera, deadair, pack in ranked:
        if reason is None and any(
                r["start_s"] < t[1] and t[0] < r["end_s"]
                for t in taken):
            reason = "overlaps-selected"
        if reason is None and len(selected) >= max_clips:
            reason = "over-max-clips"
        if reason is not None:
            rejected.append({"id": r["id"], "score": score,
                             "reason": reason})
            continue
        taken.append((r["start_s"], r["end_s"]))
        selected.append({
            "id": r["id"], "start_s": r["start_s"],
            "end_s": r["end_s"],
            "duration_s": round(r["end_s"] - r["start_s"], 6),
            "score": score, "signals": {
                k: round(_clipchat_num(
                    r["signals"].get(k, 0), k), 6)
                for k in CLIPCHAT_WEIGHTS},
            "framing": r["framing"], "camera": camera,
            "deadair": deadair, "postpack": pack})
    selected.sort(key=lambda r: r["start_s"])

    # سلسلة تعديلات دردشة قابلة للتراجع فوق المختار.
    base = _clipchat_hash(
        {"selected": [s["id"] for s in selected]})
    chain, problems, cursor = [], [], base
    edit_rows = edits if isinstance(edits, list) else []
    if edits is not None and not isinstance(edits, list):
        problems.append("edits-not-a-list")
    known = {s["id"] for s in selected}
    for e in edit_rows:
        if not isinstance(e, dict) \
                or not str(e.get("ask") or "").strip() \
                or str(e.get("clip") or "") not in known:
            problems.append("bad-edit-op")
            continue
        nxt = _clipchat_hash(
            {"prev": cursor, "clip": e["clip"],
             "ask": str(e["ask"]).strip()})
        chain.append({"clip": str(e["clip"]),
                      "ask": str(e["ask"]).strip(),
                      "prev": cursor, "hash": nxt})
        cursor = nxt
    stats = {
        "candidates": len(rows), "selected": len(selected),
        "rejected": len(rejected),
        "mean_score": round(sum(s["score"] for s in selected)
                            / len(selected), 6)
        if selected else None,
        "kept_s": round(sum(s["deadair"]["kept_s"]
                            for s in selected), 6),
        "dead_air_cut_s": round(
            sum(s["deadair"]["cut_s"] for s in selected), 6),
        "edits": len(chain), "edit_problems": problems,
        "duplicate_ids": dup,
        "ship_ready": bool(selected) and not problems}
    body = {"kind": "clipchat-compile", "title": str(title),
            "preset": preset,
            "source_duration_s": round(source, 6),
            "width": width, "height": height,
            "policy": {"min_s": min_s, "max_s": max_s,
                       "max_clips": max_clips,
                       "min_score": min_score},
            "selected": selected, "rejected": rejected,
            "edit_base": base, "edit_chain": chain,
            "edit_head": cursor, "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        clipchat_png_bytes(title, preset, source_duration_s,
                           candidates, edits, policy,
                           width, height,
                           _compiled=body)).hexdigest()
    body["sha256"] = _clipchat_hash(body)
    return body


def clipchat_png_bytes(title, preset, source_duration_s,
                       candidates, edits=None, policy=None,
                       width=540, height=960, _compiled=None):
    """تصيير المختار ورقة اتصال من مصغّرات 9:16: صندوق
    قص الكاميرا والدرجة وثواني المحفوظ/المقصوص وعنوان
    النشر لكل مقطع. بكسلات حقيقية مرسومة محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or clipchat_compile(
        title, preset, source_duration_s, candidates,
        edits, policy, width, height)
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
        draw.rectangle([ox, oy, ox + tw - 2, oy + th - 66],
                       fill=palette[i % len(palette)],
                       outline=(240, 240, 240), width=1)
        for k in clip["camera"]:
            half = 0.5 / k["scale"]
            draw.rectangle(
                [ox + (k["cx"] - half) * tw,
                 oy + (k["cy"] - half) * (th - 64),
                 ox + (k["cx"] + half) * tw,
                 oy + (k["cy"] + half) * (th - 64)],
                outline=(255, 255, 255), width=2)
            draw.ellipse([ox + k["cx"] * tw - 4,
                          oy + k["cy"] * (th - 64) - 4,
                          ox + k["cx"] * tw + 4,
                          oy + k["cy"] * (th - 64) + 4],
                         fill=(255, 220, 120))
        draw.rectangle([ox, oy + th - 64, ox + tw, oy + th],
                       fill=(0, 0, 0))
        draw.text((ox + 8, oy + th - 58),
                   clip["postpack"]["title"][:34],
                   fill=(255, 255, 255))
        draw.text((ox + 8, oy + th - 40),
                   "score %.1f %s %.0f-%.0fs"
                   % (clip["score"], clip["framing"],
                      clip["start_s"], clip["end_s"]),
                   fill=(255, 220, 120))
        draw.text((ox + 8, oy + th - 22),
                   "kept %.1fs dead-air cut %.1fs"
                   % (clip["deadair"]["kept_s"],
                      clip["deadair"]["cut_s"]),
                   fill=(160, 255, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _clipchat_args(d):
    return (d.get("title"), d.get("preset"),
            d.get("source_duration_s"), d.get("candidates"),
            d.get("edits"), d.get("policy"),
            d.get("width", 540), d.get("height", 960))


def clipchat_svg_text(title, preset, source_duration_s,
                      candidates, edits=None, policy=None,
                      **kw):
    proof = clipchat_compile(title, preset,
                             source_duration_s, candidates,
                             edits, policy, **kw)
    st = proof["stats"]
    bars = []
    for i, clip in enumerate(proof["selected"]):
        bars.append(
            '<rect x="%d" y="%d" width="%d" height="18" '
            'fill="#4060a0"/><text x="20" y="%d" '
            'font-size="13">%s score %.1f %s</text>'
            % (20, 30 + i * 30, int(clip["score"] * 4),
               44 + i * 30, clip["id"], clip["score"],
               clip["framing"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">selected %d ship %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), st["selected"],
               st["ship_ready"]))


def clipchat_manifest_text(title, preset, source_duration_s,
                           candidates, edits=None,
                           policy=None, **kw):
    proof = clipchat_compile(title, preset,
                             source_duration_s, candidates,
                             edits, policy, **kw)
    st = proof["stats"]
    lines = ["clipchat %s preset %s" % (title, preset),
             "source %.3fs candidates %d selected %d "
             "rejected %d" % (proof["source_duration_s"],
                              st["candidates"],
                              st["selected"],
                              st["rejected"])]
    for clip in proof["selected"]:
        lines.append("clip %s %.1f-%.1fs score %.1f %s "
                     "kept %.1fs cut %.1fs"
                     % (clip["id"], clip["start_s"],
                        clip["end_s"], clip["score"],
                        clip["framing"],
                        clip["deadair"]["kept_s"],
                        clip["deadair"]["cut_s"]))
    for rej in proof["rejected"]:
        lines.append("rejected %s %s" % (rej["id"],
                                         rej["reason"]))
    lines.append("edits %d head %s ship_ready %s render %s "
                 "sha256 %s"
                 % (st["edits"], proof["edit_head"][:12],
                    st["ship_ready"], proof["render_sha256"],
                    proof["sha256"]))
    return "\n".join(lines) + "\n"


def clipchat_export_json_text(title, preset,
                              source_duration_s, candidates,
                              edits=None, policy=None, **kw):
    return json.dumps(clipchat_compile(
        title, preset, source_duration_s, candidates,
        edits, policy, **kw), indent=2, sort_keys=True) + "\n"


def clipchat_export_csv_text(title, preset,
                             source_duration_s, candidates,
                             edits=None, policy=None, **kw):
    proof = clipchat_compile(title, preset,
                             source_duration_s, candidates,
                             edits, policy, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "start_s", "end_s", "score",
                     "framing", "kept_s", "cut_s", "status"])
    for clip in proof["selected"]:
        writer.writerow([clip["id"], clip["start_s"],
                         clip["end_s"], clip["score"],
                         clip["framing"],
                         clip["deadair"]["kept_s"],
                         clip["deadair"]["cut_s"],
                         "selected"])
    for rej in proof["rejected"]:
        writer.writerow([rej["id"], "", "", rej["score"],
                         "", "", "", rej["reason"]])
    return buf.getvalue()


def _clipchat_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("clipchat-invalid-input", "error",
            "clipchat bundle must be a dict",
            "declare a clipchat bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("clipchat-board-undeclared", "error",
            "clipchat name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("clipchat-licence", "error",
            "licence %r is not contract-only "
            "(hajdu-patrik/clippy, MIT per README; reaction-"
            "ranked moments, virtual camera, dead-air cut, "
            "post pack, chat edits; house pattern "
            "contract-only, host app outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = clipchat_compile(*_clipchat_args(d))
    except (ValueError, TypeError) as exc:
        add("clipchat-invalid-input", "error", str(exc),
            "declare candidates/policy the compiler can "
            "hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"candidates": st["candidates"],
                 "selected": st["selected"],
                 "rejected": st["rejected"],
                 "mean_score": st["mean_score"],
                 "dead_air_cut_s": st["dead_air_cut_s"],
                 "edits": st["edits"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("clipchat-none-selected", st["selected"] == 0,
             "no candidate survived ranking",
             "declare a moment inside the source, within "
             "bounds, over the score floor", "ranking"),
            ("clipchat-duplicate-ids", st["duplicate_ids"],
             "duplicate candidate ids %s"
             % (st["duplicate_ids"],),
             "give every candidate a unique id", "ranking"),
            ("clipchat-bad-edit", st["edit_problems"],
             "chat edit problems %s"
             % (st["edit_problems"],),
             "every chat edit names a selected clip and "
             "an ask", "chatedits"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        if st["selected"] > 0 and st["edits"] == 0 \
                and not st["edit_problems"]:
            add("clipchat-no-chat-edits", "warning",
                "no chat edit pass declared for %d "
                "selected clips" % st["selected"],
                "ask at least one chat edit, or waive "
                "with a reason", "chatedits")
        if complete:
            if rendered != proof:
                add("clipchat-rendered-mismatch", "error",
                    "rendered clipchat compile differs from "
                    "clipchat_compile output",
                    "ship clipchat_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLIPCHAT_STATUSES:
        add("clipchat-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("clipchat-output-failed", "error",
            "clipchat marked failed",
            "recompile the clips; do not ship")
    return findings, complete, verified, facts


def _clipchat_evaluate(d):
    raw, complete, verified, facts = \
        _clipchat_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "clipchat-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding "
                                     "without a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "clipchat-accept-unknown-code",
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


def _clipchat_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("clipchat bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "preset",
            "source_duration_s", "candidates", "edits",
            "policy")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def clipchat_plan(d):
    """تخطّط بوابة clipchat: board/licence/title/preset/
    source_duration_s/candidates/edits/policy + width/
    height/rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("clipchat", _clipchat_normalise,
                      _clipchat_evaluate, d)


clipchat_check = _gate_check_fn(
    "clipchat", "a", _clipchat_evaluate,
    "clipchat_coverage",
    doc="تتحقق من قاموس :func:`clipchat_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


clipchat_report = _gate_report_fn(
    "clipchat", clipchat_check,
    doc="نتيجة البوابة + عدّات لكل كود لمجموعة مقاطع.")


def clipchat_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة clipchat
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = clipchat_check(plan)
    lines = ["clipchat: %d error(s), %d warning(s), "
             "clipchat_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["clipchat_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def clipchat_coverage():
    """ضمانات clipchat الثماني، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تسجّل وترتّب وتؤطّر
    وتحاسب وتصيّر بنفسها (درجة من خطاف وضحك وعلوّ
    ودردشة، أفضل لحظات غير متداخلة داخل المصدر،
    كاميرا افتراضية داخل قص 9:16، محفوظ+مقصوص يساوي
    مدى المقطع، حزمة نشر كاملة، سلسلة تعديلات دردشة
    قابلة للتراجع لهاش الأساس)؛ التطبيق المضيف
    ومنزّله وASR/LLM ونشره (MIT كما دوّنها القلم،
    عقد فقط) يبقون خارجًا."""
    return _gate_coverage(CLIPCHAT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in CLIPCHAT_GUARANTEES])


def _handler(payload):
    """حكم film.clipchat على حزمة معلنة.

    بحمولة فيها title وpreset وsource_duration_s
    وcandidates بلا rendered يُجمَّع العقد هنا أولًا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("clipchat needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("preset") \
                or bundle.get("source_duration_s") is None \
                or bundle.get("candidates") is None:
            raise ValueError(
                "clipchat needs rendered, or "
                "title+preset+source_duration_s+candidates")
        bundle["rendered"] = clipchat_compile(
            bundle["title"], bundle["preset"],
            bundle["source_duration_s"],
            bundle["candidates"], bundle.get("edits"),
            bundle.get("policy"), bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = clipchat_report(clipchat_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد لحظات مرتّبة بردود الفعل إلى مقاطع 9:16 محليًا: الدرجة محسوبة من إشارات خطاف وضحك وعلوّ صوت ودردشة وأفضل اللحظات مختارة غير متداخلة داخل المصدر وكل رفض بسبب، وإطارات كاميرا افتراضية تُبقي المتحدث داخل قص 9:16 بمقياس محدود وحركة ناعمة بين الإطارات، وقص صمت مميت داخل كل مقطع محاسَب محفوظه ومقصوصه يساويان مدى المقطع ولا مقطع محفوظ صمت خالص، وكل مقطع مختار يحمل غلافًا وعنوانًا وعنوان A/B مميزًا ووصفًا وسؤال تعليق وهاشتاغات ونص منشور جاهزًا، وعمليات تعديل دردشة سلسلة هاش قابلة للتراجع كل عملية تسمّي مقطعها وتُتراجع لهاش الأساس، والمجموعة المختارة مصيّرة محليًا فعلًا ورقة اتصال 9:16 مبصومة، والتجميع يُشحن حرفيًا مبصومًا وورقة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (clipchat clippy reaction ranked moments virtual camera dead air post pack chat edits undoable ship auditable)',
        'board{name}, licence, title, preset, source_duration_s, candidates, edits?, policy?, width?, height?, rendered? | title+preset+source_duration_s+candidates, accepted?'),
}
