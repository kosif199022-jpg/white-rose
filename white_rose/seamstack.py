"""
بوابة عقد تخطيط لكل مشهد وتعليق على اللحام
(film.seamstack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``seamstack`` في القلم الحي: لحظات تُختار من
النص المفرّغ وحده، وكل مشهد يُعاد تأطيره بحسب
محتواه (متكلم واحد تتبّع وجه، متكلمان مكدّسان
والتعليق على لحامهما حيث لا يغطي أحدًا، شاشة فوق
مقدّم، ولا أحد ضباب)، وخصوصية النص وحده، وقص
بنقرة كلمة، وملاءمة دبلجة، ودورة عمليات وكيل؛
هنا تُحسب التخطيطات والهندسة والخصوصية والقص
والدبلجة والعمليات محليًا وتُصيَّر الورقة هنا.
نموذج mutonby/openshorts مدروس منها (MIT كما
دوّنها القلم في مسح الاكتشاف run 213: مولّد مقاطع
مستضاف ذاتيًا يحوّل فيديوهات طويلة إلى شورتات
9:16، لحظات من النص المفرّغ فقط والفيديو نفسه لا
يغادر الجهاز، كل مشهد معاد تأطيره بحسب محتواه،
تعليقات بمستوى الكلمة، دبلجة، وسطح MCP/API
للوكلاء process/list/recut/publish؛ عقد فقط،
التطبيق المضيف وASR/LLM/المتتبّع/الدبلجة والنشر
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف شُغّل.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث seamstack وopenshorts في white_rose لم يجد
شيئًا): ``film.clipgrid`` تخطيطات معلنة وقطع
تعليقات وسياسة نشر؛ ``film.shortpack`` مجلد
استوديو واحد وخطافات مسجّلة؛ seamstack تشتق
التخطيط من محتوى المشهد وتثبت هندسة تعليق اللحام
وخصوصية النص وحده ودورة عمليات الوكيل.

- :func:`seamstack_layout` تخطيط يفرضه المحتوى.
- :func:`seamstack_geometry` مناطق وشريط تعليق.
- :func:`seamstack_compile` اختيار وتجميع المقاطع.
- :func:`seamstack_png_bytes` ورقة تخطيط 9:16.
- :func:`seamstack_svg_text` ملخص SVG.
- :func:`seamstack_manifest_text` بيان المختار.
- :func:`seamstack_export_json_text` تصدير JSON.
- :func:`seamstack_export_csv_text` تصدير CSV.
البوابة ``seamstack_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title,
source_duration_s, clips, transcript, payload,
job_ops, policy, width, height, rendered, status,
accepted} بثماني ضمانات. الإعفاءات بكود دقيق +
سبب. الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك. تحذير
واحد خاص بالوردة: كل المختار بتخطيط واحد يجعل
الشورتات رتيبة الشكل فيحذّر (القلم لا تحذير عنده؛
موثّق، ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف mutonby/openshorts (MIT كما دوّنها
القلم، عقد فقط) وتطبيقه وASR/LLM/متتبّعه ودبلجته
ونشره يبقون خارجًا؛ البوابة تحسب وتصيّر وتحكم هنا
محليًا.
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

CAPABILITY = "film.seamstack"

SEAMSTACK_LAYOUTS = ("track", "stack", "screen", "blur")
SEAMSTACK_OPS = ("process", "list", "recut", "publish")
SEAMSTACK_GUARANTEES = (
    ("declared", "title, source duration and contract-only "
     "licence declared; a claimed non-contract licence "
     "blocks"),
    ("layout", "each scene's layout is computed from its "
     "content (screen+presenter, two speakers stack, one "
     "speaker track, none blur) and the declared layout "
     "must match; scenes tile the clip"),
    ("seam", "faces stay inside their region and clear of "
     "the caption band, which sits on the seam for stack "
     "and screen layouts"),
    ("privacy", "only transcript text is declared as "
     "leaving the machine; video, audio, frames or images "
     "in the sent payload block"),
    ("recut", "word-click recut segments reference real "
     "transcript words inside the clip, ordered and "
     "non-overlapping, duration recomputed; a dub track "
     "fits the clip duration and its caption language"),
    ("jobops", "agent job ops follow process -> list -> "
     "recut/publish, name selected clips, and publish "
     "needs explicit approval"),
    ("rendered", "the selected set is really rendered "
     "locally as a 9:16 layout sheet and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
SEAMSTACK_STATUSES = ("completed", "failed")
SEAMSTACK_MAX_ITEMS = 65536
SEAMSTACK_CAPTION_H = 0.08
SEAMSTACK_DUB_TOL = 0.05
SEAMSTACK_SENT_OK = ("transcript_text",)
SEAMSTACK_SENT_NEVER = ("video", "audio", "frames",
                        "images", "image", "frame")

# (regions, seam) لكل تخطيط؛ كسور من إطار 9:16 الناتج.
_REGION_TABLE = {
    "stack": ([{"kind": "speaker", "y": 0.0, "h": 0.5},
               {"kind": "speaker", "y": 0.5, "h": 0.5}], 0.5),
    "screen": ([{"kind": "screen", "y": 0.0, "h": 0.62},
                {"kind": "speaker", "y": 0.62, "h": 0.38}],
               0.62),
    "track": ([{"kind": "speaker", "y": 0.0, "h": 1.0}],
              0.84),
    "blur": ([{"kind": "blur", "y": 0.0, "h": 1.0}], 0.84),
}

_seamstack_num = _gate_num_finite_named
_seamstack_hash = _gate_hash


def seamstack_layout(scene):
    """التخطيط الذي يفرضه محتوى مشهد واحد."""
    if not isinstance(scene, dict):
        raise ValueError("scene must be a dict")
    speakers = scene.get("speakers") or []
    if not isinstance(speakers, list):
        raise ValueError("speakers must be a list")
    if scene.get("screen") and speakers:
        return "screen"
    return {0: "blur", 1: "track"}.get(len(speakers),
                                       "stack")


def seamstack_geometry(scene):
    """مناطق الناتج وشريط التعليق لمشهد، ومشاكل
    الهندسة: وجه خارج منطقته أو شريط يغطي وجهًا.
    الإحداثيات كسور 9:16 ناتجة؛ كل متكلم يعلن وجهه
    {cx, cy, w, h} كما أعاد المتتبّع تأطيره."""
    layout = seamstack_layout(scene)
    speakers = scene.get("speakers") or []
    table, seam = _REGION_TABLE[layout]
    regions = [dict(r) for r in table]
    band = {"y": round(seam - SEAMSTACK_CAPTION_H / 2, 6),
            "h": SEAMSTACK_CAPTION_H}
    slots = [r for r in regions if r["kind"] == "speaker"]
    problems, faces = [], []
    for i, sp in enumerate(speakers):
        if i >= len(slots):
            problems.append("too-many-speakers")
            break
        face = sp.get("face") if isinstance(sp, dict) else None
        if not isinstance(face, dict):
            problems.append("face-undeclared")
            continue
        try:
            cx, cy, w, h = (_seamstack_num(face.get(k), k)
                            for k in ("cx", "cy", "w", "h"))
        except (ValueError, TypeError):
            problems.append("bad-face")
            continue
        slot = slots[i]
        faces.append({"id": str(sp.get("id") or ""),
                      "cx": round(cx, 6), "cy": round(cy, 6),
                      "w": round(w, 6), "h": round(h, 6),
                      "region_y": slot["y"]})
        if w <= 0 or h <= 0 or cx - w / 2 < -1e-9 \
                or cx + w / 2 > 1 + 1e-9 \
                or cy - h / 2 < slot["y"] - 1e-9 \
                or cy + h / 2 > slot["y"] + slot["h"] + 1e-9:
            problems.append("face-outside-region")
        if cy - h / 2 < band["y"] + band["h"] - 1e-9 \
                and band["y"] < cy + h / 2 - 1e-9:
            problems.append("caption-covers-face")
    return {"layout": layout, "regions": regions,
            "caption_band": band, "faces": faces,
            "problems": sorted(set(problems))}


def _seamstack_recut(recut, words, start_s, end_s):
    """إعادة حساب قص نقرة كلمة: المقاطع أزواج
    [أول كلمة، آخر كلمة] في النص؛ يعيد
    (duration_s, problems)."""
    if recut is None:
        return None, []
    segs = recut.get("segments") \
        if isinstance(recut, dict) else None
    if not isinstance(segs, list) or not segs:
        return None, ["bad-recut"]
    total, cursor, problems = 0.0, None, []
    for seg in segs:
        if not isinstance(seg, (list, tuple)) \
                or len(seg) != 2:
            problems.append("bad-recut")
            continue
        i = int(_seamstack_num(seg[0], "word"))
        j = int(_seamstack_num(seg[1], "word"))
        if i < 0 or j >= len(words) or j < i:
            problems.append("recut-word-out-of-range")
            continue
        a, b = words[i]["start_s"], words[j]["end_s"]
        if a < start_s - 1e-9 or b > end_s + 1e-9:
            problems.append("recut-outside-clip")
        if cursor is not None and a < cursor - 1e-9:
            problems.append("recut-not-ordered")
        cursor = b
        total += b - a
    return round(total, 6), sorted(set(problems))


def _seamstack_dub(dub, duration_s):
    if dub is None:
        return None, []
    if not isinstance(dub, dict) \
            or not str(dub.get("lang") or "").strip():
        return None, ["bad-dub"]
    try:
        dur = _seamstack_num(dub.get("duration_s"),
                             "duration_s")
    except (ValueError, TypeError):
        return None, ["bad-dub"]
    problems = []
    if duration_s <= 0 or abs(dur - duration_s) \
            > SEAMSTACK_DUB_TOL * duration_s:
        problems.append("dub-duration-mismatch")
    if str(dub.get("caption_lang") or "") \
            != str(dub.get("lang")):
        problems.append("dub-caption-lang-mismatch")
    return {"lang": str(dub["lang"]),
            "duration_s": round(dur, 6)}, problems


def _seamstack_policy(policy):
    pol = policy if isinstance(policy, dict) else {}
    out = {"min_s": _seamstack_num(pol.get("min_s", 15),
                                   "min_s"),
           "max_s": _seamstack_num(pol.get("max_s", 60),
                                   "max_s"),
           "max_clips": int(_seamstack_num(
               pol.get("max_clips", 15), "max_clips")),
           "min_score": _seamstack_num(
               pol.get("min_score", 50), "min_score")}
    if out["min_s"] <= 0 or out["max_s"] < out["min_s"] \
            or out["max_clips"] < 1 \
            or not 0 <= out["min_score"] <= 100:
        raise ValueError("policy bounds invalid")
    return out


def seamstack_compile(title, source_duration_s, clips,
                      transcript=None, payload=None,
                      job_ops=None, policy=None,
                      width=540, height=960):
    """اختيار لحظات وتجميع تخطيطات لكل مشهد بهندسة
    تعليق لحام وخصوصية نص وحده وقص نقرة كلمة
    وملاءمة دبلجة ودورة عمليات وكيل. يعيد التجميع
    المبصوم الذي تعيد البوابة اشتقاقه حرفيًا."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    source = _seamstack_num(source_duration_s,
                            "source_duration_s")
    if source <= 0:
        raise ValueError("source_duration_s must be positive")
    if not isinstance(clips, list) or not clips:
        raise ValueError("clips must be a non-empty list")
    if len(clips) > SEAMSTACK_MAX_ITEMS:
        raise ValueError("too many clips")
    pol = _seamstack_policy(policy)
    width = int(_seamstack_num(width, "width"))
    height = int(_seamstack_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")

    words = []
    for w in transcript or []:
        if not isinstance(w, dict):
            raise ValueError("each transcript word is a dict")
        words.append({
            "w": str(w.get("w") or ""),
            "start_s": round(_seamstack_num(
                w.get("start_s"), "start_s"), 6),
            "end_s": round(_seamstack_num(
                w.get("end_s"), "end_s"), 6)})
    transcript_text = " ".join(w["w"] for w in words)

    rows = []
    for c in clips:
        if not isinstance(c, dict):
            raise ValueError("each clip must be a dict")
        rows.append({
            "id": str(c.get("id") or ""),
            "start_s": round(_seamstack_num(
                c.get("start_s"), "start_s"), 6),
            "end_s": round(_seamstack_num(
                c.get("end_s"), "end_s"), 6),
            "score": c.get("score"),
            "hook": str(c.get("hook") or "").strip(),
            "titles": c.get("titles"),
            "scenes": c.get("scenes"),
            "recut": c.get("recut"), "dub": c.get("dub")})
    ids = [r["id"] for r in rows]
    dup = sorted({i for i in ids if ids.count(i) > 1 or not i})

    def evaluate(r):
        dur = r["end_s"] - r["start_s"]
        if r["id"] in dup:
            return "duplicate-id", None
        if r["start_s"] < 0 or r["end_s"] > source \
                or dur <= 0:
            return "outside-source", None
        if dur < pol["min_s"]:
            return "too-short", None
        if dur > pol["max_s"]:
            return "too-long", None
        try:
            score = _seamstack_num(r["score"], "score")
        except (ValueError, TypeError):
            return "bad-score", None
        if not 0 <= score <= 100:
            return "bad-score", None
        if score < pol["min_score"]:
            return "below-min-score", score
        if not r["hook"]:
            return "missing-hook", score
        titles = r["titles"] if isinstance(
            r["titles"], dict) else {}
        clean = {str(k): str(v).strip()
                 for k, v in titles.items() if str(v).strip()}
        if len(clean) < 2:
            return "titles-per-platform-missing", score
        scenes = r["scenes"]
        if not isinstance(scenes, list) or not scenes:
            return "bad-scenes", score
        cursor, scene_rows = r["start_s"], []
        for s in scenes:
            if not isinstance(s, dict):
                return "bad-scenes", score
            try:
                a = _seamstack_num(s.get("start_s"),
                                   "start_s")
                b = _seamstack_num(s.get("end_s"), "end_s")
                geo = seamstack_geometry(s)
            except (ValueError, TypeError):
                return "bad-scenes", score
            if abs(a - cursor) > 1e-6 or b <= a:
                return "scenes-do-not-tile", score
            cursor = b
            if str(s.get("layout") or "") != geo["layout"]:
                return "layout-mismatch", score
            if geo["problems"]:
                return geo["problems"][0], score
            scene_rows.append({
                "start_s": round(a, 6), "end_s": round(b, 6),
                "layout": geo["layout"],
                "regions": geo["regions"],
                "caption_band": geo["caption_band"],
                "faces": geo["faces"]})
        if abs(cursor - r["end_s"]) > 1e-6:
            return "scenes-do-not-tile", score
        recut_s, problems = _seamstack_recut(
            r["recut"], words, r["start_s"], r["end_s"])
        if problems:
            return problems[0], score
        dub, problems = _seamstack_dub(r["dub"], dur)
        if problems:
            return problems[0], score
        return None, {"score": round(score, 6),
                      "titles": clean, "scenes": scene_rows,
                      "recut_s": recut_s, "dub": dub}

    ranked = [(r,) + evaluate(r) for r in rows]
    ranked.sort(key=lambda x: (
        -(x[2]["score"] if isinstance(x[2], dict)
          else (x[2] or -1)), x[0]["start_s"], x[0]["id"]))
    selected, rejected, taken = [], [], []
    for r, reason, detail in ranked:
        score = detail["score"] \
            if isinstance(detail, dict) else detail
        if reason is None and any(
                r["start_s"] < t[1] and t[0] < r["end_s"]
                for t in taken):
            reason = "overlaps-selected"
        if reason is None \
                and len(selected) >= pol["max_clips"]:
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
            "score": detail["score"], "hook": r["hook"],
            "titles": detail["titles"],
            "scenes": detail["scenes"],
            "layouts": [s["layout"]
                        for s in detail["scenes"]],
            "recut_s": detail["recut_s"],
            "dub": detail["dub"]})
    selected.sort(key=lambda r: r["start_s"])

    # خصوصية النص وحده: ما يجوز أن يغادر الجهاز.
    pay = payload if isinstance(payload, dict) else {}
    sent = [str(x) for x in pay.get("sent") or []] \
        if isinstance(pay.get("sent"), list) else []
    privacy_problems = []
    for item in sent:
        if item in SEAMSTACK_SENT_NEVER:
            privacy_problems.append("media-leaves-machine")
        elif item not in SEAMSTACK_SENT_OK:
            privacy_problems.append("undeclared-payload")
    privacy = {
        "sent": sent,
        "transcript_words": len(words),
        "transcript_bytes": len(
            transcript_text.encode("utf-8")),
        "transcript_sha256": hashlib.sha256(
            transcript_text.encode("utf-8")).hexdigest(),
        "problems": sorted(set(privacy_problems))}

    # آلة حالات دورة عمليات الوكيل.
    known = {s["id"] for s in selected}
    stage, op_rows, op_problems = "new", [], []
    ops = job_ops if isinstance(job_ops, list) else []
    if job_ops is not None and not isinstance(job_ops, list):
        op_problems.append("job-ops-not-a-list")
    for op in ops:
        name = str(op.get("op") or "") \
            if isinstance(op, dict) else ""
        clip = str(op.get("clip") or "") \
            if isinstance(op, dict) else ""
        if name not in SEAMSTACK_OPS:
            op_problems.append("unknown-op")
            continue
        if name == "process" and stage != "new":
            op_problems.append("process-out-of-order")
            continue
        if name == "list" and stage not in (
                "processed", "listed", "recut", "published"):
            op_problems.append("list-before-process")
            continue
        if name in ("recut", "publish"):
            if stage not in ("listed", "recut", "published"):
                op_problems.append(name + "-before-list")
                continue
            if clip not in known:
                op_problems.append(name + "-unknown-clip")
                continue
            if name == "publish" and not op.get("approved"):
                op_problems.append("publish-not-approved")
                continue
        stage = {"process": "processed", "list": "listed",
                 "recut": "recut",
                 "publish": "published"}[name]
        op_rows.append({"op": name, "clip": clip or None,
                        "stage": stage})
    layouts = {}
    for s in selected:
        for name in s["layouts"]:
            layouts[name] = layouts.get(name, 0) + 1
    stats = {
        "clips": len(rows), "selected": len(selected),
        "rejected": len(rejected),
        "mean_score": round(sum(s["score"] for s in selected)
                            / len(selected), 6)
        if selected else None,
        "layouts": layouts,
        "privacy_problems": privacy["problems"],
        "job_stage": stage, "job_ops": len(op_rows),
        "job_problems": sorted(set(op_problems)),
        "duplicate_ids": dup,
        "ship_ready": bool(selected)
        and not privacy["problems"] and not op_problems}
    body = {"kind": "seamstack-compile", "title": str(title),
            "source_duration_s": round(source, 6),
            "width": width, "height": height,
            "policy": pol,
            "selected": selected, "rejected": rejected,
            "privacy": privacy, "job_ops": op_rows,
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        seamstack_png_bytes(title, source_duration_s, clips,
                            transcript, payload, job_ops,
                            policy, width, height,
                            _compiled=body)).hexdigest()
    body["sha256"] = _seamstack_hash(body)
    return body


def seamstack_png_bytes(title, source_duration_s, clips,
                        transcript=None, payload=None,
                        job_ops=None, policy=None,
                        width=540, height=960, _compiled=None):
    """تصيير المقاطع المختارة ورقة تخطيط: مناطق ووجوه
    وشريط تعليق على اللحام. بكسلات حقيقية محليًا."""
    from PIL import Image, ImageDraw
    body = _compiled or seamstack_compile(
        title, source_duration_s, clips, transcript,
        payload, job_ops, policy, width, height)
    sel = body["selected"]
    cols = max(1, min(4, len(sel)))
    rows_n = max(1, math.ceil(len(sel) / cols))
    tw, th = 270, 480
    img = Image.new("RGB", (cols * tw + (cols + 1) * 8,
                            rows_n * th + (rows_n + 1) * 8),
                    (16, 16, 20))
    draw = ImageDraw.Draw(img)
    palette = {"speaker": (64, 96, 160),
               "screen": (64, 140, 110),
               "track": (64, 96, 160), "blur": (90, 90, 100)}
    for i, clip in enumerate(sel):
        ox = 8 + (i % cols) * (tw + 8)
        oy = 8 + (i // cols) * (th + 8)
        scene = clip["scenes"][0]
        for region in scene["regions"]:
            y0 = oy + region["y"] * (th - 64)
            y1 = oy + (region["y"] + region["h"]) * (th - 64)
            draw.rectangle([ox, y0, ox + tw - 2, y1 - 2],
                           fill=palette[region["kind"]],
                           outline=(240, 240, 240), width=1)
            draw.text((ox + 8, y0 + 6), region["kind"],
                      fill=(255, 255, 255))
        for face in scene["faces"]:
            draw.ellipse(
                [ox + (face["cx"] - face["w"] / 2) * tw,
                 oy + (face["cy"] - face["h"] / 2) * (th - 64),
                 ox + (face["cx"] + face["w"] / 2) * tw,
                 oy + (face["cy"] + face["h"] / 2) * (th - 64)],
                outline=(255, 220, 120), width=2)
        band = scene["caption_band"]
        draw.rectangle(
            [ox + 20, oy + band["y"] * (th - 64),
             ox + tw - 22,
             oy + (band["y"] + band["h"]) * (th - 64)],
            fill=(0, 0, 0), outline=(255, 220, 120), width=1)
        draw.text((ox + 28, oy + band["y"] * (th - 64) + 4),
                  clip["hook"][:30], fill=(255, 255, 255))
        draw.rectangle([ox, oy + th - 64, ox + tw, oy + th],
                       fill=(0, 0, 0))
        draw.text((ox + 8, oy + th - 58),
                   "%s %s" % (clip["id"],
                              "+".join(clip["layouts"])),
                   fill=(255, 255, 255))
        draw.text((ox + 8, oy + th - 40),
                   "score %.1f %.0f-%.0fs"
                   % (clip["score"], clip["start_s"],
                      clip["end_s"]), fill=(255, 220, 120))
        draw.text((ox + 8, oy + th - 22),
                   "recut %s dub %s"
                   % (clip["recut_s"],
                      clip["dub"]["lang"] if clip["dub"]
                      else "-"), fill=(160, 255, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _seamstack_args(d):
    return (d.get("title"), d.get("source_duration_s"),
            d.get("clips"), d.get("transcript"),
            d.get("payload"), d.get("job_ops"),
            d.get("policy"), d.get("width", 540),
            d.get("height", 960))


def seamstack_svg_text(title, source_duration_s, clips,
                       transcript=None, payload=None,
                       job_ops=None, policy=None, **kw):
    proof = seamstack_compile(title, source_duration_s,
                              clips, transcript, payload,
                              job_ops, policy, **kw)
    st = proof["stats"]
    bars = []
    for i, clip in enumerate(proof["selected"]):
        bars.append(
            '<rect x="%d" y="%d" width="%d" height="18" '
            'fill="#4060a0"/><text x="20" y="%d" '
            'font-size="13">%s score %.1f %s</text>'
            % (20, 30 + i * 30, int(clip["score"] * 4),
               44 + i * 30, clip["id"], clip["score"],
               "+".join(clip["layouts"])))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">selected %d ship %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), st["selected"],
               st["ship_ready"]))


def seamstack_manifest_text(title, source_duration_s, clips,
                            transcript=None, payload=None,
                            job_ops=None, policy=None, **kw):
    proof = seamstack_compile(title, source_duration_s,
                              clips, transcript, payload,
                              job_ops, policy, **kw)
    st = proof["stats"]
    lines = ["seamstack %s" % title,
             "source %.3fs clips %d selected %d rejected %d"
             % (proof["source_duration_s"], st["clips"],
                st["selected"], st["rejected"])]
    for clip in proof["selected"]:
        lines.append("clip %s %.1f-%.1fs score %.1f %s "
                     "recut %s"
                     % (clip["id"], clip["start_s"],
                        clip["end_s"], clip["score"],
                        "+".join(clip["layouts"]),
                        clip["recut_s"]))
    for rej in proof["rejected"]:
        lines.append("rejected %s %s" % (rej["id"],
                                         rej["reason"]))
    lines.append("privacy sent %s words %d job %s ship %s "
                 "render %s sha256 %s"
                 % (proof["privacy"]["sent"],
                    proof["privacy"]["transcript_words"],
                    st["job_stage"], st["ship_ready"],
                    proof["render_sha256"], proof["sha256"]))
    return "\n".join(lines) + "\n"


def seamstack_export_json_text(title, source_duration_s,
                               clips, transcript=None,
                               payload=None, job_ops=None,
                               policy=None, **kw):
    return json.dumps(seamstack_compile(
        title, source_duration_s, clips, transcript,
        payload, job_ops, policy, **kw),
        indent=2, sort_keys=True) + "\n"


def seamstack_export_csv_text(title, source_duration_s,
                              clips, transcript=None,
                              payload=None, job_ops=None,
                              policy=None, **kw):
    proof = seamstack_compile(title, source_duration_s,
                              clips, transcript, payload,
                              job_ops, policy, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "start_s", "end_s", "score",
                     "layouts", "recut_s", "status"])
    for clip in proof["selected"]:
        writer.writerow([clip["id"], clip["start_s"],
                         clip["end_s"], clip["score"],
                         "+".join(clip["layouts"]),
                         clip["recut_s"], "selected"])
    for rej in proof["rejected"]:
        writer.writerow([rej["id"], "", "", rej["score"],
                         "", "", rej["reason"]])
    return buf.getvalue()


def _seamstack_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("seamstack-invalid-input", "error",
            "seamstack bundle must be a dict",
            "declare a seamstack bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("seamstack-board-undeclared", "error",
            "seamstack name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("seamstack-licence", "error",
            "licence %r is not contract-only "
            "(mutonby/openshorts, MIT; per-scene layout, "
            "stacked speakers with seam captions, "
            "transcript-only moment picking, word-click "
            "recut, dubbing, MCP job ops; house pattern "
            "contract-only, host app outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = seamstack_compile(*_seamstack_args(d))
    except (ValueError, TypeError) as exc:
        add("seamstack-invalid-input", "error", str(exc),
            "declare clips/transcript the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"clips": st["clips"],
                 "selected": st["selected"],
                 "rejected": st["rejected"],
                 "mean_score": st["mean_score"],
                 "layouts": st["layouts"],
                 "job_stage": st["job_stage"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("seamstack-none-selected", st["selected"] == 0,
             "no clip survived selection",
             "declare a moment inside the source, within "
             "bounds, over the score floor, with matching "
             "layouts", "layout"),
            ("seamstack-duplicate-ids", st["duplicate_ids"],
             "duplicate clip ids %s" % (st["duplicate_ids"],),
             "give every clip a unique id", "layout"),
            ("seamstack-privacy", st["privacy_problems"],
             "payload problems %s"
             % (st["privacy_problems"],),
             "only transcript_text may leave the machine",
             "privacy"),
            ("seamstack-job-ops", st["job_problems"],
             "job op problems %s" % (st["job_problems"],),
             "process, then list, then recut/publish "
             "selected clips; publish needs approval",
             "jobops"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        if st["selected"] > 1 and len(st["layouts"]) == 1:
            add("seamstack-single-layout", "warning",
                "all %d selected clips use layout %s"
                % (st["selected"],
                   next(iter(st["layouts"]))),
                "vary layouts across the shorts", "layout")
        if complete:
            if rendered != proof:
                add("seamstack-rendered-mismatch", "error",
                    "rendered seamstack compile differs from "
                    "seamstack_compile output",
                    "ship seamstack_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SEAMSTACK_STATUSES:
        add("seamstack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("seamstack-output-failed", "error",
            "seamstack marked failed",
            "recompile the clips; do not ship")
    return findings, complete, verified, facts


def _seamstack_evaluate(d):
    raw, complete, verified, facts = \
        _seamstack_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "seamstack-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding "
                                     "without a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "seamstack-accept-unknown-code",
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


def _seamstack_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("seamstack bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "source_duration_s",
            "clips", "transcript", "payload", "job_ops",
            "policy")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def seamstack_plan(d):
    """تخطّط بوابة seamstack: board/licence/title/
    source_duration_s/clips/transcript/payload/job_ops/
    policy + width/height/rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("seamstack", _seamstack_normalise,
                      _seamstack_evaluate, d)


seamstack_check = _gate_check_fn(
    "seamstack", "a", _seamstack_evaluate,
    "seamstack_coverage",
    doc="تتحقق من قاموس :func:`seamstack_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


seamstack_report = _gate_report_fn(
    "seamstack", seamstack_check,
    doc="نتيجة البوابة + عدّات لكل كود لمجموعة مقاطع.")


def seamstack_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة seamstack
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = seamstack_check(plan)
    lines = ["seamstack: %d error(s), %d warning(s), "
             "seamstack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["seamstack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def seamstack_coverage():
    """ضمانات seamstack الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تشتق التخطيطات
    وتفحص هندسة اللحام والخصوصية والقص والعمليات
    بنفسها؛ التطبيق المضيف وASR/LLM/متتبّعه ودبلجته
    ونشره (MIT كما دوّنها القلم، عقد فقط) يبقون
    خارجًا."""
    return _gate_coverage(SEAMSTACK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SEAMSTACK_GUARANTEES])


def _handler(payload):
    """حكم film.seamstack على حزمة معلنة.

    بحمولة فيها title وsource_duration_s وclips بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("seamstack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("source_duration_s") is None \
                or bundle.get("clips") is None:
            raise ValueError(
                "seamstack needs rendered, or "
                "title+source_duration_s+clips")
        bundle["rendered"] = seamstack_compile(
            bundle["title"], bundle["source_duration_s"],
            bundle["clips"], bundle.get("transcript"),
            bundle.get("payload"), bundle.get("job_ops"),
            bundle.get("policy"), bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = seamstack_report(seamstack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد تخطيط لكل مشهد وتعليق على اللحام محليًا: لحظات تُختار بلا تداخل داخل المصدر وضمن حدّي مدة وعدد وحد درجة، وتخطيط كل مشهد محسوب من محتواه (شاشة ومقدّم screen، متكلمان stack، متكلم track، لا أحد blur) والمعلن يجب أن يطابق والمشاهد تبلط المقطع، ووجوه داخل منطقتها وخالية من شريط التعليق الجالس على اللحام في stack وscreen، ونص مفرّغ وحده معلن مغادرًا الجهاز وفيديو أو صوت أو إطارات أو صور في الحمولة تحظر، ومقاطع قص نقرة كلمة تشير لكلمات نص حقيقية داخل المقطع مرتبة بلا تداخل ومدتها معاد حسابها ومسار دبلجة يلائم مدة المقطع ولغة تعليقه، وعمليات وكيل process ثم list ثم recut/publish تسمّي مقاطع مختارة ونشر يحتاج اعتمادًا صريحًا، والمجموعة المختارة مصيّرة محليًا فعلًا ورقة تخطيط 9:16 مبصومة، والتجميع يُشحن حرفيًا مبصومًا وورقة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (seamstack openshorts per-scene layout seam captions transcript privacy recut dub jobops ship auditable)',
        'board{name}, licence, title, source_duration_s, clips, transcript?, payload?, job_ops?, policy?, width?, height?, rendered? | title+source_duration_s+clips, accepted?'),
}
