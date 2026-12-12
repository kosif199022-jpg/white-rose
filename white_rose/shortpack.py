"""
بوابة عقد استوديو الشورت المحلي (film.shortpack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``shortpack`` في القلم الحي: كل حالة العمل في
مجلد استوديو واحد (voice.md وstyle.json وscripts
وtakes وedits) بأسلوب 1080x1920 عند ‎-14 LUFS،
ونصوص بثلاثة خطافات مسجّلة وإعادة خطاف داخل 15
ثانية وطول موقوت بإيقاع الصانع 30-60 ثانية،
ومشاهدات نيتش مقاسة ضد وسيطها فنسبة الشاذ الأفضل
محسوبة لا مدّعاة، وصمت فوق 0.6 ثانية وإعادات
معلّمة تُقص من توقيتات الكلمات فتبلط المقاطع
المحفوظة التحرير، وإشارات كلمات مجمّعة مرتبة داخل
منطقة أمان التعليقات ونص SRT مولّد ومبصوم،
وتحريرات تسمّي نصًا ومأخذًا معروفين بمخرجات
mp4+srt+post كلها حاضرة، وتصديرات مبصومة ومجسّات
تطابق التحرير المجمّع. نموذج
Melvynx/video-agent-skills مدروس منها (MIT موثقة
ببحث ويب 2026-12-12 كما دوّنها القلم: حزمة مهارات
وكيل لShorts/Reels/TikTok/YouTube كل حالة عملها في
مجلد واحد ومحرك محلي Node/Chrome/ffmpeg/whisper.cpp
يحوّل مأخذًا خامًا واحدًا إلى شورت 1080x1920 منتهٍ
— صمت وإعادات مقصوصة وتعليقات كلمة بكلمة في منطقة
الأمان وصوت عند ‎-14 LUFS وملف .srt ونص منشور بجانب
mp4، ونصوص بثلاثة خطافات مسجّلة وإعادة خطاف موقوتة
بإيقاع الصانع مبنية على شاذات نيتش مقاسة ضد وسيط كل
حساب؛ عقد فقط، الوكيل المضيف وNode/Chrome/ffmpeg/
whisper.cpp وأي خدمة مدفوعة اختيارية خارجًا) — لا
كود ولا نص مضمّن، ولا يُدّعى أن المضيف أو محركه
شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث shortpack وvideo-agent في white_rose لم يجد
شيئًا): ``film.samplecut`` مونتاج رأس متكلم،
و``film.barcut`` موسيقى شبكة إيقاع،
و``film.motionstack`` اختيار مكدّس؛ لا شيء قبلها
ربط تخطيط مساحة عمل وتسجيل خطافات ووسائط شاذات
وقص مأخذ ومخرج SRT في بوابة واحدة.

- :func:`shortpack_median` وسيط قيم. -
:func:`shortpack_hook_score` درجة خطاف 0-10. -
:func:`shortpack_cuts` قائمة قص من توقيتات كلمات. -
:func:`shortpack_srt` إشارات إلى نص SRT. -
:func:`shortpack_compile` تجميع العقد. -
:func:`shortpack_at` إشارة تعليق عند زمن محرّر. -
:func:`shortpack_png_bytes` ورقة مأخذ PNG. -
:func:`shortpack_svg_text` مقاطع محفوظة/محذوفة SVG. -
:func:`shortpack_chapters_text` فصول المقاطع. -
:func:`shortpack_manifest_text` بيان الاستوديو. -
:func:`shortpack_export_json_text` تصدير JSON. -
:func:`shortpack_export_csv_text` تصدير CSV. -
البوابة ``shortpack_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, workspace,
scripts, takes, edits, exports, probes, rendered,
status, accepted} بثماني ضمانات. الإعفاءات بكود
دقيق + سبب. الفحص مربوط بمصنع ``gate_check_fn``
المشترك، ومساعد العدد المحدود مربوط بالمشترك.
تحذير واحد خاص بالوردة: أفضل خطاف تحت 5 يحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف Melvynx/video-agent-skills (MIT كما
دوّنها القلم، عقد فقط) ووكيله المضيف ومحركه
Node/Chrome/ffmpeg/whisper.cpp وخدماته المدفوعة
يبقون خارجًا؛ البوابة تحسب الوسيط والخطافات والقص
وSRT وتجمّع وتحكم هنا محليًا.
"""

import hashlib
import json
import math
import re

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named

CAPABILITY = "film.shortpack"

SHORTPACK_GUARANTEES = (
    ("declared", "title and contract-only licence declared; a "
     "claimed non-contract licence blocks"),
    ("workspace", "one studio folder: voice/style/scripts/takes/"
     "edits declared, style is 1080x1920 at -14 LUFS"),
    ("hooks", "each script has 3 scored hooks, a re-hook inside "
     "15s, and a pace-timed length of 30-60s"),
    ("outliers", "niche views measured against their median; "
     "the best outlier ratio is computed, not claimed"),
    ("cuts", "silences over 0.6s and marked retakes are cut "
     "from word timings; kept segments tile the edit"),
    ("captions", "word cues grouped, ordered, inside the "
     "caption safe zone; SRT text generated and hashed"),
    ("edit", "edits name known script+take, 1080x1920, "
     "-14 LUFS, mp4+srt+post outputs all present"),
    ("ship", "hashed exports, probes match the compiled edit"))
SHORTPACK_FOLDERS = ("voice.md", "style.json", "scripts",
                     "takes", "edits")
SHORTPACK_OUTPUTS = ("mp4", "srt", "post")
SHORTPACK_STATUSES = ("completed", "failed")
SHORTPACK_MAX_ITEMS = 65536
SHORTPACK_SAFE_Y = (1100, 1650)
_POWER = ("stop", "never", "secret", "mistake", "free", "why",
          "how", "nobody", "always", "first", "wrong", "truth")




_shortpack_num = _gate_num_finite_named


def _shortpack_sha(v):
    return isinstance(v, str) and len(v) == 64 and all(
        c in "0123456789abcdef" for c in v.lower())


def _shortpack_hash(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()


def shortpack_median(values):
    """Median of a non-empty numeric list (exact, sorted)."""
    vals = sorted(_shortpack_num(v, "value") for v in values or [])
    if not vals:
        raise ValueError("median needs at least one value")
    mid = len(vals) // 2
    if len(vals) % 2:
        return vals[mid]
    return (vals[mid - 1] + vals[mid]) / 2.0


def shortpack_hook_score(text):
    """Deterministic 0-10 hook score from the words alone.

    Rewards a tight length (4-12 words), a concrete number, a
    question, and power words; penalises rambling openers."""
    words = re.findall(r"[A-Za-z0-9']+", str(text or ""))
    if not words:
        return 0.0
    score = 3.0
    if 4 <= len(words) <= 12:
        score += 2.0
    elif len(words) > 18:
        score -= 2.0
    if any(w.isdigit() for w in words):
        score += 1.5
    if "?" in str(text):
        score += 1.0
    lowered = {w.lower() for w in words}
    score += min(2.5, 0.85 * len(lowered & set(_POWER)))
    return round(max(0.0, min(10.0, score)), 3)


def shortpack_cuts(words, duration_s, retakes=None,
                   silence_s=0.6, pad_s=0.15):
    """Cut list from word timings: drop long silences + retakes.

    *words* is [{w,start,end}]; *retakes* is [[start,end],...]
    ranges to remove. Returns kept segments (source times),
    removed ranges, edited duration and caption cues remapped
    onto the edited timeline (<=4 words per cue)."""
    duration = _shortpack_num(duration_s, "duration")
    if duration <= 0:
        raise ValueError("duration must be positive")
    rows = []
    for word in words or []:
        if not isinstance(word, dict) \
                or not str(word.get("w") or "").strip():
            raise ValueError("word rows need w/start/end")
        start = _shortpack_num(word.get("start"), "word start")
        end = _shortpack_num(word.get("end"), "word end")
        if end <= start or start < 0 or end > duration + 1e-9:
            raise ValueError("word times outside the take")
        rows.append({"w": str(word["w"]), "start": start,
                     "end": end})
    rows.sort(key=lambda r: r["start"])
    removed = []
    prev_end = 0.0
    for row in rows:
        if row["start"] - prev_end > silence_s:
            removed.append([round(prev_end + (pad_s if prev_end
                                             else 0.0), 6),
                            round(row["start"] - pad_s, 6)])
        prev_end = max(prev_end, row["end"])
    if duration - prev_end > silence_s:
        removed.append([round(prev_end + pad_s, 6),
                        round(duration, 6)])
    for span in retakes or []:
        start = _shortpack_num(span[0], "retake start")
        end = _shortpack_num(span[1], "retake end")
        if end <= start or start < 0 or end > duration:
            raise ValueError("retake range outside the take")
        removed.append([round(start, 6), round(end, 6)])
    removed = [r for r in removed if r[1] > r[0]]
    removed.sort()
    merged = []
    for start, end in removed:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    kept, cursor = [], 0.0
    for start, end in merged:
        if start > cursor:
            kept.append([round(cursor, 6), round(start, 6)])
        cursor = max(cursor, end)
    if cursor < duration:
        kept.append([round(cursor, 6), round(duration, 6)])

    def remap(t):
        shift = sum(e - s for s, e in merged if e <= t)
        return round(t - shift, 6)

    def dropped(row):
        return any(s <= row["start"] and row["end"] <= e
                   for s, e in merged)

    live = [r for r in rows if not dropped(r)]
    cues = []
    for i in range(0, len(live), 4):
        chunk = live[i:i + 4]
        cues.append({
            "start": remap(chunk[0]["start"]),
            "end": remap(chunk[-1]["end"]),
            "text": " ".join(c["w"] for c in chunk)})
    return {"kept": kept, "removed": merged,
            "edited_s": round(sum(e - s for s, e in kept), 6),
            "cues": cues, "words_kept": len(live),
            "words_total": len(rows)}


def _shortpack_srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def shortpack_srt(cues):
    """Render caption cues as real SRT text."""
    blocks = []
    for i, cue in enumerate(cues or [], 1):
        blocks.append("%d\n%s --> %s\n%s" % (
            i, _shortpack_srt_time(_shortpack_num(cue["start"], "cue start")),
            _shortpack_srt_time(_shortpack_num(cue["end"], "cue end")),
            str(cue["text"])))
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def shortpack_compile(title, workspace, scripts, takes, edits,
                      exports=None, probes=None):
    """Compile a short-form studio contract. Raises ValueError
    on malformed shapes; semantic violations land in stats."""
    if not str(title or "").strip():
        raise ValueError("shortpack title required")
    for name, v in (("scripts", scripts), ("takes", takes),
                    ("edits", edits), ("exports", exports),
                    ("probes", probes)):
        if v is not None and not isinstance(v, list):
            raise ValueError("shortpack %s must be a list" % name)
        if isinstance(v, list) and len(v) > SHORTPACK_MAX_ITEMS:
            raise ValueError("shortpack %s too large" % name)
    ws = workspace if isinstance(workspace, dict) else {}
    style = ws.get("style") if isinstance(ws.get("style"), dict) \
        else {}
    folders = ws.get("folders") or []
    bad_workspace = []
    for folder in SHORTPACK_FOLDERS:
        if folder not in folders:
            bad_workspace.append("missing:" + folder)
    if style.get("width") != 1080 or style.get("height") != 1920:
        bad_workspace.append("style-size")
    try:
        if abs(_shortpack_num(style.get("lufs"), "style lufs") + 14) > 1:
            bad_workspace.append("style-lufs")
    except ValueError:
        bad_workspace.append("style-lufs")
    try:
        voice_words = int(_shortpack_num(ws.get("voice_words"),
                               "voice words"))
        if voice_words < 20:
            bad_workspace.append("voice-thin")
    except ValueError:
        voice_words = 0
        bad_workspace.append("voice-words")
    script_rows, bad_scripts, bad_hooks, bad_outliers = \
        {}, [], [], []
    for script in scripts or []:
        if not isinstance(script, dict) \
                or not str(script.get("id") or "").strip() \
                or script["id"] in script_rows:
            bad_scripts.append(str(script.get("id"))
                               if isinstance(script, dict)
                               else repr(script))
            continue
        sid = script["id"]
        hooks = script.get("hooks") or []
        scored = []
        if len(hooks) != 3:
            bad_hooks.append(sid + ":count")
        for hook in hooks:
            text = hook.get("text") if isinstance(hook, dict) \
                else None
            if not str(text or "").strip() \
                    or not str(hook.get("formula")
                               or "").strip():
                bad_hooks.append(sid + ":hook")
                continue
            computed = shortpack_hook_score(text)
            declared = hook.get("score")
            if declared is not None and abs(
                    _shortpack_num(declared, "hook score")
                    - computed) > 1.5:
                bad_hooks.append(sid + ":score")
            scored.append({"text": str(text),
                           "formula": str(hook["formula"]),
                           "score": computed})
        try:
            rehook = _shortpack_num(script.get("rehook_s"), "rehook")
            pace = _shortpack_num(script.get("pace_wpm"), "pace")
            words_n = _shortpack_num(script.get("words"), "words")
        except ValueError:
            rehook, pace, words_n = -1.0, 0.0, 0.0
        length_s = words_n / pace * 60 if pace > 0 else 0.0
        if not 0 < rehook <= 15:
            bad_hooks.append(sid + ":rehook")
        if not 30 <= length_s <= 60:
            bad_scripts.append(sid + ":length")
        views = script.get("outlier_views") or []
        try:
            median = shortpack_median(views)
            ratio = max(views) / median if median > 0 else 0.0
        except (ValueError, TypeError):
            median, ratio = 0.0, 0.0
        if len(views) < 5 or ratio < 2.0:
            bad_outliers.append(sid)
        script_rows[sid] = {
            "id": sid, "hooks": scored,
            "best_hook": max((h["score"] for h in scored),
                             default=0.0),
            "rehook_s": rehook, "length_s": round(length_s, 3),
            "median_views": median,
            "outlier_ratio": round(ratio, 3)}
    take_rows, bad_takes, bad_cuts = {}, [], []
    for take in takes or []:
        if not isinstance(take, dict) \
                or not str(take.get("id") or "").strip() \
                or take["id"] in take_rows:
            bad_takes.append(str(take.get("id"))
                             if isinstance(take, dict)
                             else repr(take))
            continue
        tid = take["id"]
        try:
            cut = shortpack_cuts(take.get("words"),
                                 take.get("duration_s"),
                                 take.get("retakes"))
        except (ValueError, TypeError, IndexError):
            bad_cuts.append(tid)
            continue
        if not cut["cues"] or cut["edited_s"] <= 0:
            bad_cuts.append(tid + ":empty")
        srt = shortpack_srt(cut["cues"])
        take_rows[tid] = {
            "id": tid, "duration_s": take.get("duration_s"),
            "kept": cut["kept"], "removed": cut["removed"],
            "edited_s": cut["edited_s"], "cues": cut["cues"],
            "words_kept": cut["words_kept"],
            "words_total": cut["words_total"],
            "srt_sha256": hashlib.sha256(
                srt.encode()).hexdigest()}
    edit_rows, bad_edits, bad_captions = [], [], []
    for edit in edits or []:
        if not isinstance(edit, dict) \
                or not str(edit.get("id") or "").strip():
            bad_edits.append(repr(edit))
            continue
        eid = edit["id"]
        if edit.get("script") not in script_rows \
                or edit.get("take") not in take_rows:
            bad_edits.append(eid + ":ref")
            continue
        if edit.get("width") != 1080 \
                or edit.get("height") != 1920:
            bad_edits.append(eid + ":size")
        try:
            if abs(_shortpack_num(edit.get("lufs"), "lufs") + 14) > 1:
                bad_edits.append(eid + ":lufs")
            caption_y = _shortpack_num(edit.get("caption_y"), "caption y")
        except ValueError:
            bad_edits.append(eid + ":lufs")
            caption_y = -1
        if not SHORTPACK_SAFE_Y[0] <= caption_y \
                <= SHORTPACK_SAFE_Y[1]:
            bad_captions.append(eid + ":safe-zone")
        outputs = edit.get("outputs") or []
        for kind in SHORTPACK_OUTPUTS:
            if kind not in outputs:
                bad_edits.append(eid + ":missing-" + kind)
        take = take_rows[edit["take"]]
        edit_rows.append({
            "id": eid, "script": edit["script"],
            "take": edit["take"],
            "edited_s": take["edited_s"],
            "cues": len(take["cues"]),
            "srt_sha256": take["srt_sha256"],
            "outputs": list(outputs)})
    export_rows, bad_exports = [], []
    for exp in exports or []:
        if not isinstance(exp, dict) \
                or exp.get("kind") not in ("mp4", "srt", "post",
                                           "webm", "mov") \
                or not _shortpack_sha(exp.get("sha256")):
            bad_exports.append(str(exp.get("kind"))
                               if isinstance(exp, dict)
                               else repr(exp))
            continue
        export_rows.append({"kind": exp["kind"],
                            "sha256": exp["sha256"]})
    probe_rows, probe_unknown, probe_mismatch = [], [], []
    edits_by_id = {e["id"]: e for e in edit_rows}
    for probe in probes or []:
        if not isinstance(probe, dict) \
                or probe.get("edit") not in edits_by_id:
            probe_unknown.append(str(probe.get("edit"))
                                 if isinstance(probe, dict)
                                 else repr(probe))
            continue
        row = edits_by_id[probe["edit"]]
        probe_rows.append({"edit": probe["edit"],
                           "edited_s": row["edited_s"],
                           "srt_sha256": row["srt_sha256"]})
        if probe.get("expect_srt_sha256") and \
                probe["expect_srt_sha256"] != row["srt_sha256"]:
            probe_mismatch.append(probe["edit"])
    stats = {
        "scripts": len(script_rows),
        "bad_workspace": sorted(set(bad_workspace)),
        "bad_scripts": sorted(set(bad_scripts)),
        "bad_hooks": sorted(set(bad_hooks)),
        "bad_outliers": sorted(set(bad_outliers)),
        "takes": len(take_rows),
        "bad_takes": sorted(set(bad_takes)),
        "bad_cuts": sorted(set(bad_cuts)),
        "edits": len(edit_rows),
        "bad_edits": sorted(set(bad_edits)),
        "bad_captions": sorted(set(bad_captions)),
        "edited_s": round(sum(e["edited_s"]
                              for e in edit_rows), 6),
        "exports": len(export_rows),
        "bad_exports": sorted(set(bad_exports)),
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_mismatches": sorted(set(probe_mismatch))}
    stats["ship_ready"] = not any(
        stats[k] for k in ("bad_workspace", "bad_scripts",
                           "bad_hooks", "bad_outliers",
                           "bad_takes", "bad_cuts", "bad_edits",
                           "bad_captions", "bad_exports",
                           "probe_unknown", "probe_mismatches")) \
        and bool(edit_rows) and bool(export_rows)
    out = {"title": str(title),
           "workspace": {"folders": list(folders),
                         "voice_words": voice_words,
                         "style": style},
           "scripts": [script_rows[k]
                       for k in sorted(script_rows)],
           "takes": [take_rows[k] for k in sorted(take_rows)],
           "edits": edit_rows, "exports": export_rows,
           "probes": probe_rows, "stats": stats}
    out["sha256"] = _shortpack_hash({k: out[k] for k in
                           ("title", "workspace", "scripts",
                            "takes", "edits", "exports",
                            "probes")})
    return out


def shortpack_at(title, workspace, scripts, takes, edits,
                 edit_id, t, **kw):
    """Caption cue on screen at edited time *t* of *edit_id*."""
    req = shortpack_compile(title, workspace, scripts, takes,
                            edits, **kw)
    edit = next((e for e in req["edits"] if e["id"] == edit_id),
                None)
    if edit is None:
        raise ValueError("unknown shortpack edit %r" % (edit_id,))
    take = next(tk for tk in req["takes"]
                if tk["id"] == edit["take"])
    when = _shortpack_num(t, "t")
    cue = next((c for c in take["cues"]
                if c["start"] <= when <= c["end"]), None)
    return {"edit": edit_id, "t": when, "cue": cue,
            "edited_s": edit["edited_s"],
            "sha256": _shortpack_hash({"edit": edit_id, "t": when,
                             "cue": cue})}


def shortpack_png_bytes(title, workspace, scripts, takes, edits,
                        **kw):
    import io
    from PIL import Image, ImageDraw
    req = shortpack_compile(title, workspace, scripts, takes,
                            edits, **kw)
    img = Image.new("RGB", (1100, 460), (24, 24, 32))
    d = ImageDraw.Draw(img)
    d.text((30, 16), "shortpack %s" % req["title"][:52],
           fill=(240, 240, 245))
    if req["takes"]:
        take = req["takes"][0]
        total = max(take["duration_s"] or 1, 1)
        for start, end in take["kept"]:
            x0 = 60 + 980 * start / total
            x1 = 60 + 980 * end / total
            d.rectangle([x0, 120, x1, 190], fill=(53, 165, 140))
        for start, end in take["removed"]:
            x0 = 60 + 980 * start / total
            x1 = 60 + 980 * end / total
            d.rectangle([x0, 120, x1, 190], fill=(200, 80, 80))
        d.text((30, 220), "take %s kept %d removed %d "
               "edited %.2fs cues %d"
               % (take["id"], len(take["kept"]),
                  len(take["removed"]), take["edited_s"],
                  len(take["cues"])), fill=(180, 240, 200))
        if take["cues"]:
            d.text((30, 260), "cue: %s"
                   % take["cues"][0]["text"][:60],
                   fill=(233, 196, 106))
    st = req["stats"]
    d.text((30, 330), "scripts %d takes %d edits %d ship %s"
           % (st["scripts"], st["takes"], st["edits"],
              st["ship_ready"]), fill=(180, 240, 200))
    d.text((30, 390), "sha %s" % req["sha256"][:32],
           fill=(180, 240, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def shortpack_svg_text(title, workspace, scripts, takes, edits,
                       **kw):
    req = shortpack_compile(title, workspace, scripts, takes,
                            edits, **kw)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="340">',
           '<rect width="1100" height="340" fill="#181820"/>']
    if req["takes"]:
        take = req["takes"][0]
        total = max(take["duration_s"] or 1, 1)
        for start, end in take["kept"]:
            out.append('<rect x="%.1f" y="90" width="%.1f" '
                       'height="60" fill="#35a58c"/>'
                       % (60 + 980 * start / total,
                          980 * (end - start) / total))
        for start, end in take["removed"]:
            out.append('<rect x="%.1f" y="90" width="%.1f" '
                       'height="60" fill="#c85050"/>'
                       % (60 + 980 * start / total,
                          980 * (end - start) / total))
    st = req["stats"]
    out.append('<text x="30" y="300" fill="#b4f0c8" '
               'font-size="13">shortpack %s: %d scripts, '
               '%d edits, %.2fs edited</text>'
               % (req["title"], st["scripts"], st["edits"],
                  st["edited_s"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def shortpack_chapters_text(title, workspace, scripts, takes,
                            edits, **kw):
    req = shortpack_compile(title, workspace, scripts, takes,
                            edits, **kw)
    lines = ["# shortpack chapters: %s" % req["title"]]
    for take in req["takes"]:
        lines += ["%s kept %.3f-%.3f" % (take["id"], s, e)
                  for s, e in take["kept"]]
    return "\n".join(lines) + "\n"


def shortpack_manifest_text(title, workspace, scripts, takes,
                            edits, **kw):
    req = shortpack_compile(title, workspace, scripts, takes,
                            edits, **kw)
    st = req["stats"]
    return "\n".join(
        ["shortpack manifest: %s" % req["title"],
         "scripts: %d takes: %d edits: %d"
         % (st["scripts"], st["takes"], st["edits"]),
         "sha256: %s" % req["sha256"]]
        + ["edit %s %.3fs srt %s"
           % (e["id"], e["edited_s"], e["srt_sha256"][:16])
           for e in req["edits"]]) + "\n"


def shortpack_export_json_text(title, workspace, scripts, takes,
                               edits, **kw):
    return json.dumps(shortpack_compile(
        title, workspace, scripts, takes, edits, **kw),
        indent=2, sort_keys=True) + "\n"


def shortpack_export_csv_text(title, workspace, scripts, takes,
                              edits, **kw):
    req = shortpack_compile(title, workspace, scripts, takes,
                            edits, **kw)
    return "\n".join(
        ["edit,script,take,edited_s,cues"]
        + ["%s,%s,%s,%s,%s" % (e["id"], e["script"], e["take"],
                               e["edited_s"], e["cues"])
           for e in req["edits"]]) + "\n"


def _shortpack_kwargs(d):
    return {k: d.get(k) for k in ("exports", "probes")}


def _shortpack_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("shortpack-board-undeclared", "error",
            "shortpack name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("shortpack-licence", "error",
            "licence %r is not contract-only "
            "(Melvynx/video-agent-skills, MIT; local short-form "
            "studio contract; house pattern contract-only, "
            "host/engine/services outside, no code or text "
            "copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = shortpack_compile(
            d.get("title"), d.get("workspace"), d.get("scripts"),
            d.get("takes"), d.get("edits"), **_shortpack_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("shortpack-invalid-input", "error", str(exc),
            "declare a shortpack the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scripts": st["scripts"], "takes": st["takes"],
                 "edits": st["edits"],
                 "edited_s": st["edited_s"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("shortpack-bad-workspace", st["bad_workspace"],
             "workspace broken %s" % (st["bad_workspace"],),
             "voice/style/scripts/takes/edits, 1080x1920, "
             "-14 LUFS", "workspace"),
            ("shortpack-bad-script", st["bad_scripts"],
             "scripts broken %s" % (st["bad_scripts"],),
             "pace-timed 30-60s scripts", "hooks"),
            ("shortpack-bad-hooks", st["bad_hooks"],
             "hooks broken %s" % (st["bad_hooks"],),
             "3 scored hooks + re-hook inside 15s", "hooks"),
            ("shortpack-bad-outliers", st["bad_outliers"],
             "outliers unproven %s" % (st["bad_outliers"],),
             ">=5 views, best >=2x the median", "outliers"),
            ("shortpack-bad-take", st["bad_takes"],
             "takes broken %s" % (st["bad_takes"],),
             "unique take ids", "cuts"),
            ("shortpack-bad-cuts", st["bad_cuts"],
             "cuts broken %s" % (st["bad_cuts"],),
             "word timings inside the take", "cuts"),
            ("shortpack-bad-edit", st["bad_edits"],
             "edits broken %s" % (st["bad_edits"],),
             "known script+take, 1080x1920, -14 LUFS, "
             "mp4+srt+post", "edit"),
            ("shortpack-bad-captions", st["bad_captions"],
             "captions outside safe zone %s"
             % (st["bad_captions"],),
             "caption y inside the safe zone", "captions"),
            ("shortpack-bad-export", st["bad_exports"],
             "exports broken %s" % (st["bad_exports"],),
             "hashed mp4/srt/post", "ship"),
            ("shortpack-probe-unknown", st["probe_unknown"],
             "probes name unknown edits", "probe an edit",
             "ship"),
            ("shortpack-probe-mismatch", st["probe_mismatches"],
             "probe SRT hash mismatches %s"
             % (st["probe_mismatches"],),
             "fix take or probe", "ship"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        weak = sorted(r["id"] for r in proof["scripts"]
                      if r["best_hook"] < 5)
        if weak:
            add("shortpack-weak-hook", "warning",
                "best hook under 5 for %s" % (weak,),
                "sharpen the opening hook", "hooks")
        if complete:
            if rendered != proof:
                add("shortpack-rendered-mismatch", "error",
                    "rendered shortpack compile differs from "
                    "shortpack_compile output",
                    "ship shortpack_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in SHORTPACK_STATUSES:
        add("shortpack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("shortpack-output-failed", "error",
            "shortpack marked failed",
            "recompile the shortpack; do not ship")
    return findings, complete, verified, facts


def _shortpack_evaluate(d):
    raw, complete, verified, facts = _shortpack_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "shortpack-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding without "
                                     "a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "shortpack-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _shortpack_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("shortpack bundle must be a dict")
    out = {k: d.get(k) for k in (
        "board", "licence", "title", "workspace", "scripts",
        "takes", "edits")}
    out.update(_shortpack_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def shortpack_plan(d):
    """تخطّط بوابة shortpack: board/licence/title/
    workspace/scripts/takes/edits + exports/probes/
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("shortpack", _shortpack_normalise,
                      _shortpack_evaluate, d)


shortpack_check = _gate_check_fn(
    "shortpack", "a", _shortpack_evaluate,
    "shortpack_coverage",
    doc="تتحقق من قاموس :func:`shortpack_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


shortpack_report = _gate_report_fn(
    "shortpack", shortpack_check,
    doc="نتيجة البوابة + عدّات لكل كود لاستوديو واحد.")


def shortpack_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة shortpack
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = shortpack_check(plan)
    lines = ["shortpack: %d error(s), %d warning(s), "
             "shortpack_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["shortpack_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                      f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def shortpack_coverage():
    """ضمانات shortpack الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تحسب بنفسها
    (وسيط ونسبة شاذ، درجات خطاف، قائمة قص صمت
    وإعادات من توقيتات كلمات، إشارات تعليق ونص SRT
    مبصوم، تحريرات 1080x1920 عند ‎-14 LUFS بمخرجات
    mp4+srt+post)؛ الوكيل المضيف ومحركه
    Node/Chrome/ffmpeg/whisper.cpp وخدماته المدفوعة
    (MIT كما دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(SHORTPACK_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SHORTPACK_GUARANTEES])


def _handler(payload):
    """حكم film.shortpack على حزمة معلنة.

    بحمولة فيها title وworkspace وscripts وtakes
    وedits بلا rendered يُجمَّع العقد هنا أولًا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "shortpack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("workspace") is None \
                or bundle.get("scripts") is None \
                or bundle.get("takes") is None \
                or bundle.get("edits") is None:
            raise ValueError(
                "shortpack needs rendered, or "
                "title+workspace+scripts+takes+edits")
        bundle["rendered"] = shortpack_compile(
            bundle["title"], bundle["workspace"],
            bundle["scripts"], bundle["takes"],
            bundle["edits"],
            **_shortpack_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = shortpack_report(shortpack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد استوديو الشورت المحلي: مجلد عمل واحد voice وstyle وscripts وtakes وedits بأسلوب 1080x1920 عند ‎-14 LUFS، ونصوص بثلاثة خطافات مسجّلة وإعادة خطاف داخل 15 ثانية وطول موقوت بإيقاع الصانع 30-60 ثانية، ومشاهدات نيتش مقاسة ضد وسيطها فنسبة الشاذ الأفضل محسوبة لا مدّعاة، وصمت فوق 0.6 ثانية وإعادات معلّمة تُقص من توقيتات الكلمات فتبلط المقاطع المحفوظة التحرير، وإشارات كلمات مجمّعة مرتبة داخل منطقة أمان التعليقات ونص SRT مولّد ومبصوم، وتحريرات تسمّي نصًا ومأخذًا معروفين بمخرجات mp4 وsrt وpost كلها حاضرة وتصديرات مبصومة ومجسّات تطابق التحرير المجمّع، وورقة PNG ومقاطع SVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (shortpack video-agent-skills shorts studio hooks outliers median cuts captions srt ship auditable)',
        'board{name}, licence, title, workspace, scripts, takes, edits, exports?, probes?, rendered? | title+workspace+scripts+takes+edits, accepted?'),
}
