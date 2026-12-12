"""بوابة عقد إعلان الجملة الواحدة (film.adplan).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``adplan`` في القلم الحي: موجز جملة واحدة
(جملة ومنتج وجمهور ودعوة ووصفة) وسؤالان أو ثلاثة
أسئلة استقبال مجابة، ولقطات ستوري بورد تبلط القطعة
بنص وصورة ثابتة رخيصة ببصمة لكل لقطة وانتقال
معلن، ومعاينة الصور الثابتة والتكلفة معتمدتان
قبل أي أصل مولّد والتكلفة الكلية لا تتجاوز
المعتمدة وحصة الصور الثابتة مقاسة صغيرة، وأصول
مولّدة (لقطة وموسيقى وصوت ومؤثر) بمعرف ووسم
وبصمة وتكلفة مرتبطة بلقطات معروفة ولا غنى عن
موسيقى وصوت ومؤثر، وتعليقات متحركة تغطي القطعة
بقطع محدودة الكلمات، وتصدير mp4 مطلوب بمعدل
القطعة، ومجسّات {t_s, expect_shot} تُتحقق ضد
الخط، وحالة أي زمن حتمية ومُجزّأة. نموذج
brandup-academy/cutkit-ai مدروس منها (MIT،
5 نجوم كما دوّن القلم؛ عقد فقط، المضيف خارجًا)
— لا مضيف ولا كود ولا نص مضمّن، ولا يُدّعى أن
مساعد المضيف أو توليد أصوله أو تصييره شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث adplan وcutkit في white_rose لم يجد شيئًا):
``film.threegate`` بوابات قرار مخرج،
و``film.editrun`` جولة تحرير مرحلية،
و``film.actlock`` قفل فصول إعلان مستودع،
و``film.brief``/manifest موجز بمراحل؛ لا شيء
قبلها جمّع تدفق معاينة الصور الرخيصة ثم اعتماد
التكلفة ثم توليد الأصول بتكلفة لكل لقطة في عقد
واحد.

- :func:`adplan_compile` تجميع العقد.
- :func:`adplan_at` حالة القطعة عند زمن.
- :func:`adplan_export_json_text` تصدير JSON.
- :func:`adplan_export_csv_text` تصدير CSV.
- :func:`adplan_png_bytes` ورقة ستوري بورد PNG.
- :func:`adplan_svg_text` أشرطة لقطات SVG.
- :func:`adplan_chapters_text` فصول اللقطات.
- :func:`adplan_manifest_text` بيان الإعلان.
- البوابة ``adplan_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, brief, shots, duration_s, fps, questions,
  approvals, assets, captions, exports, probes,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف brandup-academy/cutkit-ai (MIT،
عقد فقط) ومساعده وتوليد أصوله وتصييره يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text
from .gate_report import \
    gate_apply_accepted as _gate_apply_accepted
from .gate_report import \
    gate_evaluate as _gate_evaluate
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.adplan"

ADPLAN_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(brandup-academy/cutkit-ai, MIT; one-sentence "
     "ad contract -- house pattern contract-only, "
     "host outside, no code or text copied, and a "
     "claimed non-contract licence blocks)"),
    ("brief", "the one-sentence brief declares "
     "sentence, product, audience, call to action "
     "and recipe, and two or three intake questions "
     "are answered; a missing brief field or an "
     "unanswered question blocks"),
    ("storyboard", "storyboard shots tile the piece "
     "with copy and a cheap still (hash) each; an "
     "overlap, gap, missing copy or missing still "
     "blocks and a shot under one second warns"),
    ("approval", "the stills preview and the cost "
     "are approved before any generated asset: "
     "generating without preview approval, or a "
     "total cost over the approved cost, blocks; "
     "still costs staying a small share of the "
     "total is measured"),
    ("assets", "generated assets (shot, music, "
     "voice, sfx) declare id, label, hash and cost "
     "and bind known shots; a missing music, voice "
     "or sfx asset, an unhashed asset or an asset "
     "for an unknown shot blocks"),
    ("captions", "animated captions cover the "
     "piece with bounded words per chunk; coverage "
     "under half blocks and over 4 words/s warns; "
     "transitions between shots are declared"),
    ("totals", "totals are measured: shots, still "
     "cost, generated cost, total vs approved cost, "
     "caption coverage; exports declare a required "
     "mp4 at the piece fps, probes {t_s, "
     "expect_shot} verify the timeline, adplan_at "
     "is deterministic and hashed, out-of-range "
     "refused, and report, sheet, SVG, manifest "
     "and export JSON/CSV are compiled "
     "deterministically and hashed"),
)
ADPLAN_STATUSES = ("completed", "failed")
ADPLAN_MAX_ITEMS = 65536
ADPLAN_ASSET_KINDS = ("shot", "music", "voice",
                      "sfx", "other")
ADPLAN_EXPORT_KINDS = ("mp4", "mov", "srt", "vtt",
                       "wav", "other")
ADPLAN_TRANSITIONS = ("cut", "fade", "wipe",
                      "dissolve", "zoom", "other")


def _adplan_num(value, what):
    what = "adplan " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _adplan_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار ولقطة ونص
    وتعليق وانتقال إلى اللقطة وحصة التكلفة
    المعتمدة التراكمية؛ مُجزّأة وحتمية."""
    shot = None
    copy = None
    transition = None
    for row in req["shots"]:
        if row["start_s"] <= t_s < row["end_s"]:
            shot = row["id"]
            copy = row["copy"]
            transition = row["transition_in"]
            break
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            caption = row["text"]
            break
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "shot": shot, "copy": copy,
             "caption": caption,
             "transition_in": transition,
             "total_cost": req["stats"]["total_cost"],
             "approved_cost":
                 req["stats"]["approved_cost"]}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state



def adplan_compile(title, brief, shots,
                   duration_s=None, fps=30,
                   questions=None, approvals=None,
                   assets=None, captions=None,
                   exports=None, probes=None):
    """تجمّع عقد إعلان جملة واحدة: موجز وأسئلة
    استقبال ولقطات ستوري بورد بصور ثابتة رخيصة
    واعتماد معاينة وتكلفة وأصول مولّدة وتعليقات
    وانتقالات وتصديرات. ترجع مجاميع مقاسة وقوائم
    صفوف سيئة وبصمة محتوى. ترفع ValueError على
    أشكال مشوّهة؛ الانتهاكات الدلالية تهبط في
    ``stats``."""
    if not str(title or "").strip():
        raise ValueError("adplan title required")
    fps = _adplan_num(fps, "fps")
    for name, value in (("shots", shots),
                        ("questions", questions),
                        ("assets", assets),
                        ("captions", captions),
                        ("exports", exports),
                        ("probes", probes)):
        if value is not None and not isinstance(
                value, list):
            raise ValueError("adplan %s must be a list"
                             % name)
        if isinstance(value, list) and len(
                value) > ADPLAN_MAX_ITEMS:
            raise ValueError("adplan %s too many" % name)
    if not isinstance(brief, dict):
        raise ValueError("adplan brief must be a dict")
    if approvals is not None and not isinstance(
            approvals, dict):
        raise ValueError(
            "adplan approvals must be a dict")
    approvals = approvals or {}
    brief_out = {
        k: str(brief.get(k) or "").strip()
        for k in ("sentence", "product", "audience",
                  "cta", "recipe")}
    bad_brief = [k for k, v in brief_out.items()
                 if not v]
    question_rows = []
    bad_questions = []
    for row in questions or []:
        if not isinstance(row, dict):
            raise ValueError(
                "adplan question must be a dict")
        q = str(row.get("question") or "").strip()
        a = str(row.get("answer") or "").strip()
        question_rows.append({"question": q,
                              "answer": a})
        if not q or not a:
            bad_questions.append(q or "?")
    shot_rows = []
    bad_shots = []
    duplicate_shots = []
    seen = set()
    unlabelled = []
    short_shots = []
    still_cost = 0.0
    for row in shots or []:
        if not isinstance(row, dict):
            raise ValueError(
                "adplan shot must be a dict")
        sid = str(row.get("id") or "").strip()
        label = str(row.get("label") or "").strip()
        start = round(_adplan_num(
            row.get("start_s"), "shot start_s"), 6)
        end = round(_adplan_num(
            row.get("end_s"), "shot end_s"), 6)
        copy = str(row.get("copy") or "").strip()
        still_hash = str(
            row.get("still_hash") or "").strip()
        s_cost = _adplan_num(
            row.get("still_cost", 0), "still_cost")
        transition = str(
            row.get("transition_in") or "cut").strip()
        if sid in seen:
            duplicate_shots.append(sid)
        seen.add(sid)
        if not label:
            unlabelled.append(sid)
        if (not sid or end <= start or start < 0
                or not copy or not still_hash
                or s_cost < 0
                or transition not in
                ADPLAN_TRANSITIONS):
            bad_shots.append(sid or "?")
        if 0 < end - start < 1.0:
            short_shots.append(sid)
        still_cost += max(s_cost, 0.0)
        shot_rows.append({
            "id": sid, "label": label,
            "start_s": start, "end_s": end,
            "copy": copy, "still_hash": still_hash,
            "still_cost": round(s_cost, 6),
            "transition_in": transition})
    duration = _adplan_num(
        duration_s if duration_s is not None else
        max([r["end_s"] for r in shot_rows] or [0]),
        "duration_s")
    duration = round(duration, 6)
    tiling_bad = []
    cursor = 0.0
    for row in shot_rows:
        if abs(row["start_s"] - cursor) > 1e-6:
            tiling_bad.append(row["id"])
        cursor = max(cursor, row["end_s"])
    if shot_rows and abs(cursor - duration) > 1e-6:
        tiling_bad.append("duration")
    preview_approved = bool(
        approvals.get("preview_approved"))
    cost_approved = bool(
        approvals.get("cost_approved"))
    approved_cost = round(_adplan_num(
        approvals.get("approved_cost", 0),
        "approved_cost"), 6)
    asset_rows = []
    bad_assets = []
    duplicate_assets = []
    seen_a = set()
    generated_cost = 0.0
    kinds = set()
    for row in assets or []:
        if not isinstance(row, dict):
            raise ValueError(
                "adplan asset must be a dict")
        aid = str(row.get("id") or "").strip()
        label = str(row.get("label") or "").strip()
        kind = str(row.get("kind") or "").strip()
        a_hash = str(row.get("hash") or "").strip()
        cost = _adplan_num(row.get("cost", 0),
                           "asset cost")
        shot_ref = str(
            row.get("shot") or "").strip() or None
        generated = bool(row.get("generated", True))
        if aid in seen_a:
            duplicate_assets.append(aid)
        seen_a.add(aid)
        if not label:
            unlabelled.append(aid)
        kinds.add(kind)
        if (not aid or kind not in ADPLAN_ASSET_KINDS
                or not a_hash or cost < 0
                or (shot_ref is not None
                    and shot_ref not in seen)):
            bad_assets.append(aid or "?")
        if generated:
            generated_cost += max(cost, 0.0)
        asset_rows.append({
            "id": aid, "label": label, "kind": kind,
            "hash": a_hash, "cost": round(cost, 6),
            "shot": shot_ref, "generated": generated})
    missing_kinds = [k for k in ("music", "voice",
                                 "sfx")
                     if k not in kinds]
    total_cost = round(still_cost + generated_cost, 6)
    over_budget = total_cost > approved_cost + 1e-9
    unapproved_generation = bool(
        asset_rows and any(r["generated"]
                           for r in asset_rows)
        and not (preview_approved and cost_approved))
    caption_rows = []
    big_chunks = []
    fast_captions = []
    timeline_outside = []
    covered = 0.0
    for row in captions or []:
        if not isinstance(row, dict):
            raise ValueError(
                "adplan caption must be a dict")
        start = round(_adplan_num(
            row.get("start_s"), "caption start_s"), 6)
        end = round(_adplan_num(
            row.get("end_s"), "caption end_s"), 6)
        text = str(row.get("text") or "").strip()
        words = text.split()
        if len(words) > 6 or len(text) > 42:
            big_chunks.append(text[:24])
        if end > start and len(words) / (
                end - start) > 4:
            fast_captions.append(text[:24])
        if start < 0 or end > duration or end <= start:
            timeline_outside.append(text[:24])
        covered += max(0.0, min(end, duration)
                       - max(start, 0.0))
        caption_rows.append({
            "start_s": start, "end_s": end,
            "text": text, "words": words})
    coverage = round(covered / duration, 6) \
        if duration > 0 else 0.0
    export_rows = []
    bad_exports = []
    fps_mismatch = []
    has_mp4 = False
    for row in exports or []:
        if not isinstance(row, dict):
            raise ValueError(
                "adplan export must be a dict")
        eid = str(row.get("id") or "").strip()
        kind = str(row.get("kind") or "").strip()
        e_fps = _adplan_num(row.get("fps", fps),
                            "export fps")
        if not eid or kind not in ADPLAN_EXPORT_KINDS:
            bad_exports.append(eid or "?")
        if kind == "mp4":
            has_mp4 = True
            if e_fps != fps:
                fps_mismatch.append(eid)
        export_rows.append({
            "id": eid,
            "label": str(row.get("label") or ""),
            "kind": kind, "fps": e_fps})
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration")
    probe_rows = []
    probe_unknown = []
    probe_mismatches = []
    for row in probes or []:
        if not isinstance(row, dict):
            raise ValueError(
                "adplan probe must be a dict")
        t_s = round(_adplan_num(row.get("t_s"),
                                "probe t_s"), 6)
        expect = row.get("expect_shot")
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(t_s)
            probe_rows.append({
                "t_s": t_s, "expect_shot": expect,
                "shot": None, "passed": False})
            continue
        state = _adplan_state(
            {"shots": shot_rows,
             "captions": caption_rows, "fps": fps,
             "stats": {"total_cost": total_cost,
                       "approved_cost":
                           approved_cost}}, t_s)
        passed = expect is None or \
            state["shot"] == expect
        if not passed:
            probe_mismatches.append(
                [t_s, expect, state["shot"]])
        probe_rows.append({
            "t_s": t_s, "expect_shot": expect,
            "shot": state["shot"], "passed": passed})
    stats = {
        "shots": len(shot_rows),
        "questions": len(question_rows),
        "assets": len(asset_rows),
        "still_cost": round(still_cost, 6),
        "generated_cost": round(generated_cost, 6),
        "total_cost": total_cost,
        "approved_cost": approved_cost,
        "still_share": round(
            still_cost / total_cost, 6)
        if total_cost > 0 else 0.0,
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "no_shots": not shot_rows,
        "no_assets": not asset_rows,
        "bad_brief": bad_brief,
        "bad_questions": bad_questions,
        "question_count_bad": not (
            2 <= len(question_rows) <= 3),
        "bad_shots": bad_shots,
        "duplicate_shots": duplicate_shots,
        "duplicate_assets": duplicate_assets,
        "tiling_bad": tiling_bad,
        "short_shots": short_shots,
        "bad_assets": bad_assets,
        "missing_kinds": missing_kinds,
        "over_budget": over_budget,
        "unapproved_generation":
            unapproved_generation,
        "preview_approved": preview_approved,
        "cost_approved": cost_approved,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "bad_exports": bad_exports,
        "fps_mismatch": fps_mismatch,
        "missing_mp4": not has_mp4,
        "bad_format": bad_format,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled,
    }
    stats["ship_ready"] = not any((
        stats["no_shots"], stats["no_assets"],
        bad_brief, bad_questions,
        stats["question_count_bad"], bad_shots,
        duplicate_shots, duplicate_assets,
        tiling_bad, bad_assets, missing_kinds,
        over_budget, unapproved_generation,
        big_chunks, timeline_outside, bad_exports,
        fps_mismatch, stats["missing_mp4"],
        bad_format, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(),
           "brief": brief_out,
           "questions": question_rows,
           "shots": shot_rows,
           "approvals": {
               "preview_approved": preview_approved,
               "cost_approved": cost_approved,
               "approved_cost": approved_cost},
           "assets": asset_rows,
           "captions": caption_rows,
           "exports": export_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": int(round(duration * fps)),
           "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req



def adplan_at(title, brief, shots, t_s, **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    t_s = _adplan_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "adplan t_s %r outside the piece" % (t_s,))
    return _adplan_state(req, t_s)


def adplan_png_bytes(title, brief, shots, **kwargs):
    """ورقة ستوري بورد/تكلفة بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16),
              "adplan %s: %s"
              % (req["title"],
                 req["brief"]["sentence"][:56]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140),
               (160, 220, 160), (200, 170, 240)]
    draw.text((30, 55), "shots",
              fill=(200, 210, 230))
    draw.rectangle([150, 50, 760, 76],
                   fill=(52, 56, 72))
    for i, r in enumerate(req["shots"]):
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle(
            [x0, 53, max(x1, x0 + 2), 73],
            fill=colours[i % len(colours)])
        draw.text((x0 + 3, 56), r["id"][:10],
                  fill=(20, 20, 28))
    draw.text((30, 95), "captions",
              fill=(200, 210, 230))
    draw.rectangle([150, 90, 760, 116],
                   fill=(52, 56, 72))
    for r in req["captions"]:
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle([x0, 93, max(x1, x0 + 2), 113],
                       fill=(233, 196, 106))
    st = req["stats"]
    draw.text((30, 140),
              "still cost %.2f generated %.2f "
              "total %.2f approved %.2f"
              % (st["still_cost"],
                 st["generated_cost"],
                 st["total_cost"],
                 st["approved_cost"]),
              fill=(180, 240, 200))
    bar_w = 610
    draw.rectangle([150, 170, 150 + bar_w, 196],
                   fill=(52, 56, 72))
    if st["approved_cost"] > 0:
        frac = min(st["total_cost"]
                   / st["approved_cost"], 1.0)
        draw.rectangle(
            [150, 173, 150 + bar_w * frac, 193],
            fill=(53, 165, 140)
            if not st["over_budget"]
            else (220, 90, 90))
    draw.text((30, 175), "cost",
              fill=(200, 210, 230))
    draw.text((30, 220),
              "assets %s"
              % " > ".join(
                  "%s:%s" % (r["kind"], r["id"])
                  for r in req["assets"][:6]),
              fill=(180, 240, 200))
    draw.text((30, 250),
              "preview approved %s cost approved %s "
              "captions %.0f%% exports %s"
              % (st["preview_approved"],
                 st["cost_approved"],
                 100 * st["caption_coverage"],
                 ",".join("%s:%s" % (r["id"],
                                     r["kind"])
                          for r in req["exports"])),
              fill=(180, 240, 200))
    draw.text((30, 290),
              "copy %s"
              % " | ".join(r["copy"][:28]
                           for r in req["shots"][:3]),
              fill=(200, 210, 230))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def adplan_svg_text(title, brief, shots, **kwargs):
    """أشرطة لقطات/تعليقات وشريط تكلفة SVG."""
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["shots"], "#35a58c"),
            (req["captions"], "#e9c46a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            label = r.get("id") or r["text"][:12]
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, label))
    st = req["stats"]
    out.append(
        '<text x="30" y="200" fill="#b4f0c8" '
        'font-size="13">adplan %s: %d shots, still '
        '%.2f, total %.2f of approved %.2f, '
        'captions %.0f%%</text>'
        % (req["title"], st["shots"],
           st["still_cost"], st["total_cost"],
           st["approved_cost"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def adplan_chapters_text(title, brief, shots,
                         **kwargs):
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    lines = ["# adplan chapters: %s" % req["title"]]
    for r in req["shots"]:
        lines.append("%.3f %s %s"
                     % (r["start_s"], r["id"],
                        r["copy"]))
    return "\n".join(lines) + "\n"


def adplan_manifest_text(title, brief, shots,
                         **kwargs):
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    st = req["stats"]
    lines = ["adplan manifest: %s" % req["title"],
             "sentence: %s"
             % req["brief"]["sentence"],
             "shots: %d assets: %d"
             % (st["shots"], st["assets"]),
             "still_cost: %.2f total_cost: %.2f "
             "approved_cost: %.2f"
             % (st["still_cost"], st["total_cost"],
                st["approved_cost"]),
             "sha256: %s" % req["sha256"]]
    for r in req["assets"]:
        lines.append("asset %s %s %s %.2f"
                     % (r["id"], r["kind"],
                        r["hash"], r["cost"]))
    return "\n".join(lines) + "\n"


def adplan_export_json_text(title, brief, shots,
                            **kwargs):
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def adplan_export_csv_text(title, brief, shots,
                           **kwargs):
    req = adplan_compile(title, brief, shots,
                         **kwargs)
    lines = ["id,kind,hash,cost,shot,generated"]
    for r in req["assets"]:
        lines.append("%s,%s,%s,%.2f,%s,%s"
                     % (r["id"], r["kind"], r["hash"],
                        r["cost"], r["shot"] or "",
                        r["generated"]))
    return "\n".join(lines) + "\n"


def _adplan_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 30),
            "questions": d.get("questions"),
            "approvals": d.get("approvals"),
            "assets": d.get("assets"),
            "captions": d.get("captions"),
            "exports": d.get("exports"),
            "probes": d.get("probes")}


def _adplan_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("adplan-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("adplan-licence", "error",
            "licence %r is not contract-only "
            "(brandup-academy/cutkit-ai, MIT; "
            "one-sentence ad contract; house "
            "pattern contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = adplan_compile(
            d.get("title"), d.get("brief"),
            d.get("shots"), **_adplan_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("adplan-invalid-input", "error", str(exc),
            "declare an ad the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shots": st["shots"],
                 "assets": st["assets"],
                 "still_cost": st["still_cost"],
                 "total_cost": st["total_cost"],
                 "approved_cost":
                     st["approved_cost"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_shots"] or st["no_assets"],
             "adplan-empty",
             "storyboard shots and generated "
             "assets must be declared",
             "declare shots and assets",
             "storyboard"),
            (st["bad_format"], "adplan-format",
             "declared format %s is not sane"
             % (st["bad_format"],),
             "fps 24|25|30|60, positive duration",
             "storyboard"),
            (st["bad_brief"] or st["bad_questions"]
             or st["question_count_bad"],
             "adplan-brief",
             "brief field missing %s, unanswered "
             "question %s, or question count "
             "outside 2-3"
             % (st["bad_brief"],
                st["bad_questions"]),
             "one sentence, product, audience, "
             "cta, recipe; answer 2-3 questions",
             "brief"),
            (st["bad_shots"] or st["tiling_bad"]
             or st["duplicate_shots"],
             "adplan-storyboard",
             "bad shot %s (missing copy/still, "
             "bad transition), shots do not tile "
             "%s, or duplicate shot %s"
             % (st["bad_shots"], st["tiling_bad"],
                st["duplicate_shots"]),
             "tiling shots with copy and a "
             "cheap still each", "storyboard"),
            (st["unapproved_generation"]
             or st["over_budget"],
             "adplan-approval",
             "generated assets without preview+"
             "cost approval, or total cost %.2f "
             "over approved %.2f"
             % (st["total_cost"],
                st["approved_cost"]),
             "approve the stills preview and "
             "the cost before generating",
             "approval"),
            (st["bad_assets"] or st["missing_kinds"]
             or st["duplicate_assets"],
             "adplan-assets",
             "bad asset %s (unknown kind/shot, "
             "missing hash), missing asset kind "
             "%s, or duplicate asset %s"
             % (st["bad_assets"],
                st["missing_kinds"],
                st["duplicate_assets"]),
             "hashed shot/music/voice/sfx "
             "assets bound to known shots",
             "assets"),
            (st["big_chunks"],
             "adplan-caption-chunk",
             "caption chunk over 6 words/42 "
             "chars: %s" % (st["big_chunks"],),
             "chunk captions for reading",
             "captions"),
            (st["bad_exports"] or st["fps_mismatch"]
             or st["missing_mp4"],
             "adplan-exports",
             "bad export %s, mp4 fps differs "
             "from piece fps %s, or required "
             "mp4 missing"
             % (st["bad_exports"],
                st["fps_mismatch"]),
             "export an mp4 at piece fps",
             "totals"),
            (st["probe_unknown"],
             "adplan-unknown-probe",
             "probe time outside the piece: %s"
             % (st["probe_unknown"],),
             "probe inside the piece",
             "storyboard"),
            (st["probe_mismatches"],
             "adplan-probe-mismatch",
             "probe shot differs: %s"
             % (st["probe_mismatches"],),
             "fix shots or the probe; "
             "evaluation is deterministic",
             "storyboard"),
            (st["timeline_outside"],
             "adplan-timeline-outside",
             "caption outside the %.3fs piece: %s"
             % (proof["duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the piece",
             "captions"),
            (st["caption_coverage"] < 0.5,
             "adplan-caption-coverage",
             "captions cover only %.0f%% of "
             "the piece"
             % (100 * st["caption_coverage"],),
             "caption at least half the piece",
             "captions"),
        ]
        for hit, code, message, fix, stage in checks:
            if hit:
                add(code, "error", message, fix, stage)
        warnings = [
            (st["short_shots"], "adplan-short-shot",
             "shot(s) under one second: %s"
             % (st["short_shots"],),
             "give each shot a readable beat",
             "storyboard"),
            (st["still_share"] > 0.25,
             "adplan-stills-not-cheap",
             "storyboard stills are %.0f%% of "
             "the total cost, not cheap"
             % (100 * st["still_share"],),
             "keep the preview stills cheap",
             "approval"),
            (st["unlabelled"], "adplan-unlabelled",
             "unlabelled shot/asset %s"
             % (st["unlabelled"],),
             "label every shot and asset",
             "storyboard"),
            (st["fast_captions"],
             "adplan-fast-caption",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captions"),
        ]
        for hit, code, message, fix, stage in warnings:
            if hit:
                add(code, "warning", message, fix, stage)
        if complete:
            if rendered != proof:
                add("adplan-rendered-mismatch",
                    "error",
                    "rendered adplan compile "
                    "differs from adplan_compile "
                    "output",
                    "ship adplan_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in ADPLAN_STATUSES:
        add("adplan-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("adplan-output-failed", "error",
            "adplan marked failed",
            "recompile the ad; do not ship",
            "declared")
    return findings, complete, verified, facts


def _adplan_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'adplan', raw, accepted, errors_first=True)


def _adplan_evaluate(d):
    return _gate_evaluate(_adplan_raw_findings,
                          _adplan_apply_accepted, d)


def _adplan_normalise(d):
    return _gate_normalise(
        d, 'adplan',
        ('board', 'licence', 'title', 'brief',
         'shots'),
        _adplan_kwargs)


def adplan_plan(d):
    """تخطّط بوابة adplan. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "brief", "shots", "duration_s", "fps",
    "questions", "approvals", "assets",
    "captions", "exports", "probes",
    "rendered": <adplan_compile output>,
    "status", "accepted": [...]}. الجاهزية تحتاج
    صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("adplan", _adplan_normalise,
                      _adplan_evaluate, d)


def adplan_check(plan):
    """تتحقق من قاموس :func:`adplan_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("adplan", "an",
                       _adplan_evaluate,
                       adplan_coverage, plan)


def adplan_report(plan):
    """نتيجة البوابة + عدّات لكل كود لفيلم واحد."""
    return _gate_report(adplan_check, adplan_text,
                        plan)


def adplan_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة."""
    return _gate_text("adplan", adplan_check, plan)


def adplan_coverage():
    """ضمانات adplan السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد إعلان الجملة الواحدة المعلن بنفسها (موجز،
    أسئلة استقبال، صور ستوري بورد ثابتة، اعتماد
    معاينة وتكلفة، أصول مولّدة، تعليقات،
    انتقالات)؛ مضيف cutkit-ai (MIT، عقد فقط)
    وتوليد أصوله وتصييره يبقون خارجًا."""
    return _gate_coverage(
        ADPLAN_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('brief', 'covered',
          'one sentence, 2-3 answered questions'),
         ('storyboard', 'covered',
          'tiling shots, copy, cheap stills'),
         ('approval', 'covered',
          'preview+cost approved before assets'),
         ('assets', 'covered',
          'hashed shot/music/voice/sfx assets'),
         ('captions', 'covered',
          'bounded chunks, transitions declared'),
         ('totals', 'covered',
          'cost totals, mp4 export, probes')])


def _handler(payload):
    """حكم film.adplan على حزمة معلنة.

    بحمولة فيها title وbrief وshots بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("adplan needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("brief") is None \
                or bundle.get("shots") is None:
            raise ValueError(
                "adplan needs rendered, or "
                "title+brief+shots")
        bundle["rendered"] = adplan_compile(
            bundle["title"], bundle["brief"],
            bundle["shots"], **_adplan_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = adplan_report(adplan_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد إعلان الجملة الواحدة: موجز "
        "جملة ومنتج وجمهور ودعوة ووصفة وسؤالا "
        "استقبال مجابان، ولقطات ستوري بورد تبلط "
        "القطعة بنص وصورة ثابتة رخيصة ببصمة "
        "وانتقال معلن، ومعاينة الصور والتكلفة "
        "معتمدتان قبل أي أصل مولّد والتكلفة "
        "الكلية داخل المعتمدة، وأصول مولّدة "
        "لقطة وموسيقى وصوت ومؤثر ببصمات وتكاليف "
        "مرتبطة بلقطات معروفة، وتعليقات تغطي "
        "القطعة، ومجسات لقطة عند زمن تتحقق ضد "
        "المحسوب، وورقة PNG وأشرطة SVG وفصول "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(adplan one-sentence ad brief intake "
        "questions storyboard stills preview cost "
        "approval generated assets captions "
        "transitions ship auditable cutkit)",
        "board{name}, licence, title, brief, "
        "shots, duration_s?, fps?, questions?, "
        "approvals?, assets?, captions?, "
        "exports?, probes?, rendered? "
        "| title+brief+shots, accepted?"),
}
