"""بوابة شبكة الإيقاع لريل بمحركين (film.beatgrid).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``beatgrid`` في القلم الحي: عقد ريل محلي
بمحركين — مونتاج من لقطات محلية المصدر فقط
(footage/photo/drawn/chart/wipe/endcard من
own/drawn/stock، لا مولّد بالذكاء ولا مرفوع)
تُقطع على شبكة BPM معلنة (انحراف القطع عن
الشبكة مقاس: فوق ربع نبضة يحظر وفوق إطار
يحذّر)، وطبقات عنوان/شريحة/قائمة/رسم/مسح/
تعليق/بطاقة نهاية وطبقة مرسومة شفافة بألفا
معلنة مربوطة بلقطات معلنة ولا تتشارك مستوى
z وهي متداخلة، وصوت يخفّض الموسيقى تحته
(duck_gain تحت gain وتغطية التخفيض مقاسة
وكسب أي لحظة محسوب)، وتعليقات كلمة-كلمة
بكلمة مفتاحية تظهر فعلًا في سطرها وتغطية
مقاسة، وإطار غلاف داخل لقطة، ومجسّات
{t_s, expect_shot} تُتحقق ضد اللقطة المحسوبة،
وحالة أي زمن (لقطة وطبقات ونبضة وكلمة تعليق
وكسب مخفّض) حتمية ومُجزّأة. نموذج
Octonove/invokard-studio مدروس منها (MIT per
listing، 6 نجوم كما دوّن القلم؛ ريلات تُصنع
بالكود على جهاز المستخدم: محرك مونتاج بلقطاته
وصوته وموسيقى مخفّضة وتعليقات كلمة-كلمة
بكلمة مفتاحية مظللة وقطع على الإيقاع وعناوين
وشرائح ورسوم ومسحات وبطاقة نهاية وإطار غلاف،
ومحرك رسوم متحركة مرسومة يخرج طبقة شفافة أو
لقطة؛ لا شيء مولّد بالذكاء ولا مرفوع ولا
مدفوع؛ عقد فقط، المضيف خارجًا) — لا مضيف ولا
كود ولا نص مضمّن، ولا يُدّعى أن محركي المضيف
أو تصييره أو كتابة ملفاته شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث beatgrid وinvokard في white_rose
لم يجد شيئًا): ``audio.beat_map`` يقدّر BPM
وشبكة ضربات من صوت فعلي ويربط مشاهد وكلمات
بالضربات، و``film.beatweave`` نسج فحوص
استمرارية لكل نبضة قصصية بالأقسام، ومساعدات
beat_cut_* تراجع/تلصق قطعًا منفردة؛ لا شيء
قبلها جمّع عقد ريل بمحركين كاملًا: قطع على
شبكة BPM معلنة ومصادر محلية فقط وطبقة مرسومة
بألفا وتخفيض موسيقى تحت الصوت وكلمة مفتاحية
وإطار غلاف في بوابة واحدة.

- :func:`beatgrid_compile` تجميع العقد.
- :func:`beatgrid_at` حالة الريل عند زمن.
- :func:`beatgrid_export_json_text` تصدير JSON.
- :func:`beatgrid_export_csv_text` تصدير CSV.
- :func:`beatgrid_png_bytes` ورقة ريل PNG.
- :func:`beatgrid_svg_text` أشرطة وخطوط SVG.
- :func:`beatgrid_chapters_text` فصول اللقطات.
- :func:`beatgrid_manifest_text` بيان الريل.
- البوابة ``beatgrid_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, shots, layers, duration_s, fps, bpm,
  voice, music, cover_s, probes, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Octonove/invokard-studio (MIT
per listing، عقد فقط) ومحركاه وتصييره وكتابة
ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import io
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

CAPABILITY = "film.beatgrid"

BEATGRID_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(Octonove/invokard-studio, MIT per listing, "
     "6 stars; reels made with code on the user's "
     "own machine: a montage engine with own "
     "footage/photos, voice, music ducked under "
     "voice, word-by-word captions with the key "
     "word highlighted, cuts on the beat, headlines/"
     "chips/charts/wipes/end cards and a cover "
     "frame, plus a drawn-animation engine joining "
     "as a transparent layer or a shot; nothing "
     "AI-generated, uploaded or paid; house pattern "
     "contract-only, host outside, no code or text "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("shots", "shots tile the piece with known kinds "
     "(footage/photo/drawn/chart/wipe/endcard) and "
     "local sources only (own/drawn/stock); "
     "AI-generated or uploaded material blocks, "
     "overlaps block, gaps warn, duplicate ids "
     "block, and an end card closes the reel"),
    ("beatgrid", "every cut lands on the declared BPM "
     "grid: deviation past a quarter beat blocks, "
     "past one frame warns; probes {t_s, "
     "expect_shot} are verified against the "
     "computed shot, the state at any time (shot, "
     "layers, beat index/phase, caption word and "
     "key highlight, ducked gain) is deterministic "
     "and hashed, out-of-range refused"),
    ("layers", "headline/chip/list/chart/wipe/caption/"
     "end-card and drawn layers bind to declared "
     "shots, never share a z-level while "
     "overlapping, and a drawn transparent layer "
     "must declare alpha"),
    ("mix", "voice windows duck the music: duck gain "
     "must sit below music gain, the ducked share "
     "of the piece is measured, and the gain at "
     "any instant is computed"),
    ("captions", "word-by-word captions name a key "
     "word that really occurs in the line; caption "
     "coverage under half blocks and reading speed "
     "over 4 words/s warns"),
    ("totals", "totals are measured: shots, cuts on "
     "the grid, layers, voice and duck coverage, "
     "cover shot, caption coverage; report, sheet, "
     "SVG, chapters, manifest and export JSON/CSV "
     "are compiled deterministically and hashed"),
)
BEATGRID_STATUSES = ("completed", "failed")
BEATGRID_MAX_ITEMS = 65536
BEATGRID_SHOT_KINDS = ("footage", "photo", "drawn",
                       "chart", "wipe", "endcard")
BEATGRID_LAYER_KINDS = ("headline", "chip", "list",
                        "chart", "wipe", "caption",
                        "drawn_transparent", "endcard")
BEATGRID_SOURCES = ("own", "drawn", "stock")
BEATGRID_ASPECTS = {"9:16": (9, 16), "16:9": (16, 9),
                    "1:1": (1, 1)}


def _beatgrid_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("beatgrid %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("beatgrid %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("beatgrid %s must be finite"
                         % what)
    return out


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _union_seconds(spans):
    total, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                total += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        total += cur[1] - cur[0]
    return total


def _duplicates(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _beatgrid_state(req, t_s):
    """حالة الريل المحسوبة عند t_s: لقطة وطبقات
    نشطة، مؤشر/طور نبضة، كلمة تعليق وتظليل
    مفتاحي، كسب موسيقى مخفّض؛ مُجزّأة حتمية."""
    shot = None
    for row in sorted(req["shots"],
                      key=lambda r: (r["start_s"],
                                     r["id"])):
        if row["start_s"] <= t_s < row["end_s"] or (
                t_s == row["end_s"]
                == req["duration_s"]):
            shot = row
    layers = [r["id"] for r in sorted(
        req["layers"], key=lambda r: (r["z"], r["id"]))
        if r["start_s"] <= t_s < r["end_s"]]
    beat = 60.0 / req["bpm"] if req["bpm"] > 0 else 0.0
    rel = t_s - req["beat_offset_s"]
    beat_index = int(rel // beat) if beat else 0
    beat_phase = round((rel - beat_index * beat) / beat,
                       6) if beat else 0.0
    caption = None
    for row in req["captions"]:
        if row["start_s"] <= t_s < row["end_s"]:
            words = row["words"]
            span = max(row["end_s"] - row["start_s"],
                       1e-9)
            idx = min(int((t_s - row["start_s"]) / span
                          * len(words)),
                      len(words) - 1) if words else -1
            caption = {
                "word_index": idx,
                "word": words[idx] if idx >= 0 else "",
                "key_word": row["key_word"],
                "key_active": bool(
                    idx >= 0
                    and idx == row["key_index"])}
    ducked = any(v["start_s"] <= t_s < v["end_s"]
                 for v in req["voice"])
    music = req["music"] or {}
    state = {
        "t_s": round(t_s, 6),
        "shot_id": shot["id"] if shot else None,
        "shot_kind": shot["kind"] if shot else None,
        "progress": round(min(max(
            (t_s - shot["start_s"]) / max(
                shot["end_s"] - shot["start_s"], 1e-9),
            0.0), 1.0), 6) if shot else None,
        "layers": layers,
        "beat_index": beat_index,
        "beat_phase": beat_phase,
        "caption": caption,
        "ducked": ducked,
        "music_gain": music.get("duck_gain") if ducked
        else music.get("gain")}
    state["sha256"] = _digest(state)
    return state


def beatgrid_compile(title, shots, layers, duration_s,
                     fps=30, bpm=120, beat_offset_s=0,
                     aspect="9:16", width=None,
                     height=None, voice=None, music=None,
                     cover_s=None, probes=None,
                     captions=None):
    """تجميع عقد ريل محلي بمحركين: لقطات مونتاج
    مقطوعة على شبكة BPM من مصادر محلية فقط،
    طبقات مرسومة بألفا، موسيقى مخفّضة تحت
    الصوت، تعليقات كلمة-كلمة بكلمة مفتاحية
    مظللة، وإطار غلاف."""
    if not str(title or "").strip():
        raise ValueError("beatgrid title required")
    duration = _beatgrid_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("beatgrid duration_s must be > 0")
    fps = _beatgrid_num(fps, "fps")
    bpm = _beatgrid_num(bpm, "bpm")
    offset = round(_beatgrid_num(beat_offset_s,
                                 "beat_offset_s"), 6)
    for name, value in (("shots", shots),
                        ("layers", layers),
                        ("voice", voice),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > BEATGRID_MAX_ITEMS):
            raise ValueError("beatgrid %s must be a list"
                             % name)
    aspect = str(aspect or "").strip()
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if bpm < 40 or bpm > 240:
        bad_format.append("bpm")
    if aspect not in BEATGRID_ASPECTS:
        bad_format.append("aspect")
    elif width is not None and height is not None:
        w = _beatgrid_num(width, "width")
        h = _beatgrid_num(height, "height")
        aw, ah = BEATGRID_ASPECTS[aspect]
        if h <= 0 or abs(w / h - aw / ah) > 0.02 * aw / ah:
            bad_format.append("size")
    beat = 60.0 / bpm if bpm > 0 else 0.0

    shot_rows, bad_shots, outside, nonlocal_src = [], [], [], []
    off_beat_block, off_beat_warn = [], []
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("beatgrid shot must be a dict")
        sid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        source = str(item.get("source") or "own") \
            .strip().lower()
        start = round(_beatgrid_num(item.get("start_s"),
                                    "start_s"), 6)
        end = round(_beatgrid_num(item.get("end_s"),
                                  "end_s"), 6)
        if not sid or kind not in BEATGRID_SHOT_KINDS \
                or end <= start:
            bad_shots.append(sid or "?")
        if source not in BEATGRID_SOURCES \
                or item.get("uploads"):
            nonlocal_src.append(sid or "?")
        if start < 0 or end > duration:
            outside.append(sid or "?")
        deviation = None
        if start > 0 and beat:
            k = round((start - offset) / beat)
            deviation = round(
                abs(start - offset - k * beat), 6)
            if deviation > min(0.15, beat / 4.0):
                off_beat_block.append(sid or "?")
            elif deviation > 1.0 / max(fps, 1):
                off_beat_warn.append(sid or "?")
        shot_rows.append({
            "id": sid,
            "label": str(item.get("label") or ""),
            "kind": kind, "source": source,
            "start_s": start, "end_s": end,
            "transition": str(item.get("transition")
                              or "cut").strip().lower(),
            "beat_deviation_s": deviation})
    shot_set = {r["id"] for r in shot_rows if r["id"]}

    layer_rows, bad_layers, layer_outside = [], [], []
    unknown_ref, alpha_bad, z_clash = [], [], []
    for item in layers or []:
        if not isinstance(item, dict):
            raise ValueError(
                "beatgrid layer must be a dict")
        lid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        start = round(_beatgrid_num(item.get("start_s"),
                                    "start_s"), 6)
        end = round(_beatgrid_num(item.get("end_s"),
                                  "end_s"), 6)
        z = item.get("z", 0)
        if not lid or kind not in BEATGRID_LAYER_KINDS \
                or end <= start \
                or not isinstance(z, int):
            bad_layers.append(lid or "?")
            z = z if isinstance(z, int) else 0
        shot_ref = str(item.get("shot") or "")
        if shot_ref and shot_ref not in shot_set:
            unknown_ref.append(lid or "?")
        if kind == "drawn_transparent" \
                and not item.get("alpha"):
            alpha_bad.append(lid or "?")
        if start < 0 or end > duration:
            layer_outside.append(lid or "?")
        layer_rows.append({
            "id": lid,
            "label": str(item.get("label") or ""),
            "kind": kind, "shot": shot_ref, "z": z,
            "alpha": bool(item.get("alpha")),
            "start_s": start, "end_s": end})
    for i, a in enumerate(layer_rows):
        for b in layer_rows[i + 1:]:
            if a["z"] == b["z"] \
                    and a["start_s"] < b["end_s"] \
                    and b["start_s"] < a["end_s"]:
                z_clash.append("%s/%s" % (a["id"],
                                          b["id"]))

    ordered = sorted(shot_rows,
                     key=lambda r: (r["start_s"],
                                    r["id"]))
    overlaps, gaps = [], []
    for a, b in zip(ordered, ordered[1:]):
        if b["start_s"] < a["end_s"]:
            overlaps.append("%s/%s" % (a["id"], b["id"]))
        elif b["start_s"] > a["end_s"]:
            gaps.append("%s/%s" % (a["id"], b["id"]))

    voice_rows, voice_outside = [], []
    for item in voice or []:
        if not isinstance(item, dict):
            raise ValueError(
                "beatgrid voice must be a dict")
        start = round(_beatgrid_num(item.get("start_s"),
                                    "voice start_s"), 6)
        end = round(_beatgrid_num(item.get("end_s"),
                                  "voice end_s"), 6)
        if end <= start:
            raise ValueError(
                "beatgrid voice needs start < end")
        if start < 0 or end > duration:
            voice_outside.append("%s-%s" % (start, end))
        voice_rows.append({
            "start_s": start, "end_s": end,
            "label": str(item.get("label") or "")})

    music_row, mix_bad, mix_warn = None, [], []
    if music is not None:
        if not isinstance(music, dict):
            raise ValueError(
                "beatgrid music must be a dict")
        gain = round(_beatgrid_num(music.get("gain"),
                                   "music gain"), 6)
        duck = round(_beatgrid_num(
            music.get("duck_gain"), "music duck_gain"), 6)
        music_row = {"gain": gain, "duck_gain": duck,
                     "label": str(music.get("label")
                                  or "")}
        if gain <= 0 or gain > 1 or duck < 0 \
                or duck >= gain:
            mix_bad.append("duck")
        elif duck < 0.05 * gain:
            mix_warn.append("duck-deep")
    elif voice_rows:
        mix_warn.append("no-music")

    cover = None if cover_s is None else round(
        _beatgrid_num(cover_s, "cover_s"), 6)
    cover_shot, cover_bad, cover_warn = None, [], []
    if cover is None:
        cover_warn.append("no-cover")
    elif cover < 0 or cover >= duration:
        cover_bad.append(str(cover))
    else:
        for row in ordered:
            if row["start_s"] <= cover < row["end_s"]:
                cover_shot = row["id"]
                if row["kind"] == "endcard":
                    cover_warn.append("cover-on-endcard")
        if cover_shot is None:
            cover_bad.append(str(cover))

    caption_rows, cspans, fast_captions = [], [], []
    key_bad, timeline_outside = [], []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _beatgrid_num(scene.get("start_s"),
                              "caption start_s")
        end = _beatgrid_num(scene.get("end_s"),
                            "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        words = text.split()
        key = str(scene.get("key_word") or "").strip()
        lowered = [w.strip(".,!?;:").lower()
                   for w in words]
        key_index = lowered.index(key.lower()) \
            if key and key.lower() in lowered else -1
        if key_index < 0:
            key_bad.append(text[:24] or "?")
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words": words, "key_word": key,
            "key_index": key_index})
        cspans.append((max(start, 0.0),
                       min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
            fast_captions.append(text[:24])

    out = {
        "title": str(title),
        "duration_s": round(duration, 6), "fps": fps,
        "frames": int(round(duration * fps)),
        "bpm": bpm, "beat_s": round(beat, 6),
        "beat_offset_s": offset, "aspect": aspect,
        "shots": shot_rows, "layers": layer_rows,
        "voice": voice_rows, "music": music_row,
        "cover_s": cover, "cover_shot": cover_shot,
        "probes": [], "captions": caption_rows,
        "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "beatgrid probe must be a dict")
        t_s = round(_beatgrid_num(probe.get("t_s"),
                                  "probe t_s"), 6)
        expect = str(probe.get("expect_shot") or "")
        row = {"t_s": t_s, "expect_shot": expect,
               "passed": False, "shot_id": None}
        if expect not in shot_set:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _beatgrid_state(out, t_s)
            row["shot_id"] = state["shot_id"]
            row["passed"] = state["shot_id"] == expect
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    out["probes"] = probe_rows

    covered = _union_seconds(
        [(r["start_s"], r["end_s"]) for r in shot_rows])
    voice_covered = _union_seconds(
        [(max(v["start_s"], 0.0),
          min(v["end_s"], duration))
         for v in voice_rows])
    out["stats"] = {
        "shots": len(shot_rows),
        "layers": len(layer_rows),
        "kind_mix": {k: sum(1 for r in shot_rows
                            if r["kind"] == k)
                     for k in BEATGRID_SHOT_KINDS},
        "coverage": round(covered / duration, 6),
        "cuts": max(len(shot_rows) - 1, 0),
        "cuts_on_grid": sum(
            1 for r in shot_rows if r["start_s"] > 0
            and r["beat_deviation_s"] is not None
            and r["beat_deviation_s"]
            <= 1.0 / max(fps, 1)),
        "max_deviation_s": max(
            [r["beat_deviation_s"] for r in shot_rows
             if r["beat_deviation_s"] is not None]
            or [0.0]),
        "voice_coverage": round(voice_covered / duration,
                                6),
        "duck_coverage": round(voice_covered / duration,
                               6) if music_row else 0.0,
        "cover_shot": cover_shot,
        "bad_format": bad_format,
        "bad_shots": sorted(set(bad_shots)),
        "bad_layers": sorted(set(bad_layers)),
        "outside": sorted(set(outside + layer_outside)),
        "nonlocal": sorted(set(nonlocal_src)),
        "off_beat_block": sorted(set(off_beat_block)),
        "off_beat_warn": sorted(set(off_beat_warn)),
        "overlaps": overlaps, "gaps": gaps,
        "unknown_ref": sorted(set(unknown_ref)),
        "alpha_bad": sorted(set(alpha_bad)),
        "z_clash": sorted(set(z_clash)),
        "voice_outside": voice_outside,
        "mix_bad": mix_bad, "mix_warn": mix_warn,
        "cover_bad": cover_bad, "cover_warn": cover_warn,
        "key_bad": sorted(set(key_bad)),
        "duplicate_shots": _duplicates(
            [r["id"] for r in shot_rows]),
        "duplicate_layers": _duplicates(
            [r["id"] for r in layer_rows]),
        "unlabelled": [r["id"]
                       for r in shot_rows + layer_rows
                       if not r["label"]],
        "no_endcard": not ordered
        or ordered[-1]["kind"] != "endcard",
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_outside": probe_outside,
        "timeline_outside": sorted(set(timeline_outside)),
        "caption_coverage": round(
            _union_seconds(cspans) / duration, 6),
        "fast_captions": fast_captions,
        "no_shots": not shot_rows,
        "ship_ready": bool(
            shot_rows and not bad_format
            and not bad_shots and not bad_layers
            and not outside and not layer_outside
            and not nonlocal_src and not off_beat_block
            and not overlaps and not unknown_ref
            and not alpha_bad and not z_clash
            and not voice_outside and not mix_bad
            and not cover_bad and not key_bad
            and not probe_mismatches
            and not probe_unknown and not probe_outside
            and not timeline_outside)}
    out["sha256"] = _digest(out)
    return out


def beatgrid_at(title, shots, layers, duration_s, t_s,
                **kwargs):
    """حالة الريل الحتمية عند t_s (لقطة، طبقات،
    نبضة، كلمة تعليق/مفتاح، كسب مخفّض)، مُجزّأة؛
    خارج المدى مرفوض."""
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    t_s = _beatgrid_num(t_s, "t_s")
    if t_s < 0 or t_s > req["duration_s"]:
        raise ValueError("beatgrid t_s outside duration")
    return _beatgrid_state(req, t_s)


def beatgrid_export_json_text(title, shots, layers,
                              duration_s, **kwargs):
    """عقد الريل المجمّع JSON حتميًا."""
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    return json.dumps(req, sort_keys=True, indent=2) \
        + "\n"


def beatgrid_export_csv_text(title, shots, layers,
                             duration_s, **kwargs):
    """سطر CSV لكل لقطة بانحراف نبضتها."""
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    lines = ["id,kind,source,start_s,end_s,transition,"
             "beat_deviation_s"]
    for r in req["shots"]:
        lines.append("%s,%s,%s,%.3f,%.3f,%s,%s" % (
            r["id"], r["kind"], r["source"],
            r["start_s"], r["end_s"], r["transition"],
            r["beat_deviation_s"]))
    return "\n".join(lines) + "\n"


def beatgrid_chapters_text(title, shots, layers,
                           duration_s, **kwargs):
    """سطور فصول عند بدء كل لقطة، بترتيب الزمن."""
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    lines = []
    for r in sorted(req["shots"],
                    key=lambda c: (c["start_s"],
                                   c["id"])):
        lines.append("%02d:%02d %s %s (%s, %s)" % (
            int(r["start_s"]) // 60,
            int(r["start_s"]) % 60, r["id"],
            r["label"] or r["kind"], r["kind"],
            r["transition"]))
    return "\n".join(lines) + "\n"


def beatgrid_manifest_text(title, shots, layers,
                           duration_s, **kwargs):
    """بيان: عنوان، شبكة، أعداد، غلاف، بصمة."""
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    st = req["stats"]
    return ("beatgrid %s\n"
            "duration %.3fs fps %s frames %d aspect %s\n"
            "bpm %s beat %.3fs cuts %d on-grid %d\n"
            "shots %d layers %d coverage %.0f%% "
            "duck %.0f%% cover %s captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["duration_s"],
               req["fps"], req["frames"], req["aspect"],
               req["bpm"], req["beat_s"], st["cuts"],
               st["cuts_on_grid"], st["shots"],
               st["layers"], 100 * st["coverage"],
               100 * st["duck_coverage"],
               st["cover_shot"],
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def beatgrid_png_bytes(title, shots, layers, duration_s,
                       **kwargs):
    """ورقة ريل: أشرطة لقطات على شبكة النبضة،
    ممرات طبقات، نوافذ صوت/تخفيض وحالة المنتصف."""
    from PIL import Image, ImageDraw
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "beatgrid %s: %d shots %d layers frames %d "
              "ship %s" % (req["title"], st["shots"],
                           st["layers"], req["frames"],
                           st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "bpm %s cuts %d on-grid %d duck %.0f%% "
              "cover %s captions %.0f%%"
              % (req["bpm"], st["cuts"],
                 st["cuts_on_grid"],
                 100 * st["duck_coverage"],
                 st["cover_shot"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    dur = max(req["duration_s"], 1e-9)
    beat = req["beat_s"]
    t = req["beat_offset_s"]
    while beat and t <= dur:
        x = 170 + 890 * t / dur
        draw.line([x, 84, x, 400], fill=(52, 58, 78),
                  width=1)
        t += beat
    colours = {"footage": (120, 170, 240),
               "photo": (233, 196, 106),
               "drawn": (53, 165, 140),
               "chart": (190, 140, 230),
               "wipe": (240, 150, 90),
               "endcard": (170, 170, 180)}
    draw.text((30, 96), "shots", fill=(200, 210, 230))
    for r in req["shots"]:
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        draw.rectangle([x1, 90, max(x2, x1 + 3), 126],
                       fill=colours.get(
                           r["kind"], (160, 160, 170)))
        draw.text((x1 + 4, 102), r["id"][:16],
                  fill=(20, 20, 28))
    for i, r in enumerate(req["layers"]):
        y = 150 + i * 34
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        draw.text((30, y + 4),
                  "z%d %s" % (r["z"], r["kind"][:9]),
                  fill=(200, 210, 230))
        draw.rectangle(
            [x1, y, max(x2, x1 + 3), y + 22],
            fill=(90, 200, 170)
            if r["kind"] == "drawn_transparent"
            else (120, 140, 200))
        draw.text((x1 + 4, y + 5), r["id"][:16],
                  fill=(20, 20, 28))
    y = 150 + max(len(req["layers"]), 1) * 34 + 16
    draw.text((30, y + 4), "voice", fill=(200, 210, 230))
    for v in req["voice"]:
        x1 = 170 + 890 * v["start_s"] / dur
        x2 = 170 + 890 * v["end_s"] / dur
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 22],
                       fill=(240, 150, 90))
    mid = req["duration_s"] / 2.0
    state = _beatgrid_state(req, mid)
    draw.text((30, 492),
              "t %.2fs shot %s beat %d phase %.2f "
              "ducked %s gain %s"
              % (mid, state["shot_id"],
                 state["beat_index"],
                 state["beat_phase"], state["ducked"],
                 state["music_gain"]),
              fill=(180, 240, 200))
    draw.text((30, 516), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def beatgrid_svg_text(title, shots, layers, duration_s,
                      **kwargs):
    """أشرطة لقطات وخطوط نبضة SVG."""
    req = beatgrid_compile(title, shots, layers,
                           duration_s, **kwargs)
    colours = {"footage": "#78aaf0", "photo": "#e9c46a",
               "drawn": "#35a58c", "chart": "#be8ce6",
               "wipe": "#f0965a", "endcard": "#aaaab4"}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    dur = max(req["duration_s"], 1e-9)
    beat = req["beat_s"]
    t = req["beat_offset_s"]
    while beat and t <= dur:
        x = 170 + 890 * t / dur
        out.append('<line x1="%.0f" y1="60" x2="%.0f" '
                   'y2="330" stroke="#343a4e"/>'
                   % (x, x))
        t += beat
    for r in req["shots"]:
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        out.append(
            '<rect id="shot-%s" x="%.0f" y="90" '
            'width="%.0f" height="36" fill="%s"/>'
            % (r["id"], x1, max(x2 - x1, 3),
               colours.get(r["kind"], "#a0a0aa")))
        out.append('<text x="%.0f" y="112" '
                   'fill="#14141c" font-size="12">'
                   '%s</text>' % (x1 + 4, r["id"]))
    for i, r in enumerate(req["layers"]):
        y = 160 + i * 34
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        out.append(
            '<rect id="layer-%s" x="%.0f" y="%d" '
            'width="%.0f" height="22" fill="#5ac8aa"/>'
            % (r["id"], x1, y, max(x2 - x1, 3)))
        out.append('<text x="%.0f" y="%d" '
                   'fill="#14141c" font-size="12">'
                   '%s</text>' % (x1 + 4, y + 15,
                                  r["id"]))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">beatgrid %s: %d shots, '
        '%d layers, frames %d</text>'
        % (req["title"], req["stats"]["shots"],
           req["stats"]["layers"], req["frames"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _beatgrid_kwargs(d):
    return {"fps": d.get("fps", 30),
            "bpm": d.get("bpm", 120),
            "beat_offset_s": d.get("beat_offset_s", 0),
            "aspect": d.get("aspect", "9:16"),
            "width": d.get("width"),
            "height": d.get("height"),
            "voice": d.get("voice"),
            "music": d.get("music"),
            "cover_s": d.get("cover_s"),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _beatgrid_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("beatgrid-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("beatgrid-licence", "error",
            "licence %r is not contract-only "
            "(Octonove/invokard-studio, MIT per "
            "listing, two-engine local reel contract; "
            "house pattern contract-only, host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = beatgrid_compile(
            d.get("title"), d.get("shots"),
            d.get("layers"), d.get("duration_s"),
            **_beatgrid_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("beatgrid-invalid-input", "error", str(exc),
            "declare a reel the compiler can hold",
            "shots")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shots": st["shots"],
                 "layers": st["layers"],
                 "frames": proof["frames"],
                 "cuts_on_grid": st["cuts_on_grid"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_shots"], "beatgrid-empty", "error",
             "shots must be declared",
             "declare the reel shots", "shots"),
            (st["bad_format"], "beatgrid-format",
             "error",
             "declared format %s is not sane"
             % (st["bad_format"],),
             "fps 24|25|30|60, bpm 40-240, "
             "aspect 9:16|16:9|1:1", "shots"),
            (st["duplicate_shots"]
             or st["duplicate_layers"],
             "beatgrid-duplicate-id", "error",
             "duplicate shot/layer %s %s"
             % (st["duplicate_shots"],
                st["duplicate_layers"]),
             "one id per row", "shots"),
            (st["bad_shots"] or st["bad_layers"],
             "beatgrid-bad-input", "error",
             "bad shot/layer %s %s"
             % (st["bad_shots"], st["bad_layers"]),
             "known kinds, start<end, integer z",
             "shots"),
            (st["outside"], "beatgrid-outside", "error",
             "shot/layer outside the %.3fs piece: %s"
             % (proof["duration_s"], st["outside"]),
             "keep rows inside the duration", "shots"),
            (st["nonlocal"], "beatgrid-nonlocal",
             "error",
             "shot(s) not local own/drawn/stock or "
             "uploading: %s" % (st["nonlocal"],),
             "local material only; nothing generated "
             "or uploaded", "shots"),
            (st["off_beat_block"], "beatgrid-off-beat",
             "error",
             "cut(s) off the %.3fs beat grid: %s"
             % (proof["beat_s"],
                st["off_beat_block"]),
             "cut on the beat", "beatgrid"),
            (st["overlaps"], "beatgrid-overlap",
             "error",
             "shots overlap: %s" % (st["overlaps"],),
             "one shot at a time", "shots"),
            (st["unknown_ref"], "beatgrid-unknown-ref",
             "error",
             "layer on unknown shot %s"
             % (st["unknown_ref"],),
             "bind layers to declared shots",
             "layers"),
            (st["alpha_bad"], "beatgrid-alpha", "error",
             "drawn transparent layer(s) without "
             "alpha: %s" % (st["alpha_bad"],),
             "declare alpha on drawn layers",
             "layers"),
            (st["z_clash"], "beatgrid-z-clash", "error",
             "overlapping layers share a z-level: %s"
             % (st["z_clash"],),
             "one layer per z-level at a time",
             "layers"),
            (st["voice_outside"],
             "beatgrid-voice-outside", "error",
             "voice window outside the piece: %s"
             % (st["voice_outside"],),
             "keep voice inside the duration", "mix"),
            (st["mix_bad"], "beatgrid-mix", "error",
             "music does not duck under voice",
             "0 <= duck_gain < gain <= 1", "mix"),
            (st["cover_bad"], "beatgrid-cover", "error",
             "cover time outside any shot: %s"
             % (st["cover_bad"],),
             "pick a cover frame inside a shot",
             "totals"),
            (st["key_bad"], "beatgrid-key-word",
             "error",
             "caption key word missing from its "
             "line: %s" % (st["key_bad"],),
             "highlight a word that is spoken",
             "captions"),
            (st["probe_unknown"] or st["probe_outside"],
             "beatgrid-unknown-probe", "error",
             "unknown or outside probe %s %s"
             % (st["probe_unknown"],
                st["probe_outside"]),
             "probe declared shots inside the "
             "duration", "beatgrid"),
            (st["probe_mismatches"],
             "beatgrid-probe-mismatch", "error",
             "probe shot not active at its time: %s"
             % (st["probe_mismatches"],),
             "fix shot windows or the probe; "
             "evaluation is deterministic",
             "beatgrid"),
            (st["timeline_outside"],
             "beatgrid-timeline-outside", "error",
             "caption outside the %.3fs piece: %s"
             % (proof["duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the duration",
             "captions"),
            (st["caption_coverage"] < 0.5,
             "beatgrid-caption-coverage", "error",
             "captions cover only %.0f%% of the reel"
             % (100 * st["caption_coverage"],),
             "caption at least half the reel",
             "captions"),
            (st["off_beat_warn"],
             "beatgrid-off-beat-warn", "warning",
             "cut(s) more than a frame off the "
             "grid: %s" % (st["off_beat_warn"],),
             "snap cuts to the beat", "beatgrid"),
            (st["gaps"], "beatgrid-gap", "warning",
             "gap(s) between shots %s"
             % (st["gaps"],),
             "tile the reel without holes", "shots"),
            (st["no_endcard"], "beatgrid-no-endcard",
             "warning",
             "reel does not close on an end card",
             "end on an endcard shot", "shots"),
            (st["mix_warn"], "beatgrid-mix-warn",
             "warning",
             "mix warning %s" % (st["mix_warn"],),
             "duck gently; declare music with voice",
             "mix"),
            (st["cover_warn"], "beatgrid-cover-warn",
             "warning",
             "cover warning %s" % (st["cover_warn"],),
             "declare a cover frame off the end card",
             "totals"),
            (st["unlabelled"], "beatgrid-unlabelled",
             "warning",
             "unlabelled row(s) %s"
             % (st["unlabelled"],),
             "label every shot and layer", "shots"),
            (st["fast_captions"],
             "beatgrid-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captions"),
        ]
        for fired, code, severity, message, hint, \
                guarantee in checks:
            if fired:
                add(code, severity, message, hint,
                    guarantee)
        if complete:
            if rendered != proof:
                add("beatgrid-rendered-mismatch",
                    "error",
                    "rendered beatgrid compile differs "
                    "from beatgrid_compile output",
                    "ship beatgrid_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BEATGRID_STATUSES:
        add("beatgrid-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("beatgrid-output-failed", "error",
            "beatgrid marked failed",
            "recompile the reel; do not ship",
            "declared")
    return findings, complete, verified, facts


def _beatgrid_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'beatgrid', raw, accepted, errors_first=True)


def _beatgrid_evaluate(d):
    return _gate_evaluate(_beatgrid_raw_findings,
                          _beatgrid_apply_accepted, d)


def _beatgrid_normalise(d):
    return _gate_normalise(
        d, 'beatgrid',
        ('board', 'licence', 'title', 'shots',
         'layers', 'duration_s'),
        _beatgrid_kwargs)


def beatgrid_plan(d):
    """Plan the beatgrid gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "shots", "layers", "duration_s", "fps", "bpm",
    "voice", "music", "cover_s", "probes",
    "captions", "rendered": <beatgrid_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("beatgrid", _beatgrid_normalise,
                      _beatgrid_evaluate, d)


def beatgrid_check(plan):
    """Validate a :func:`beatgrid_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("beatgrid", "a",
                       _beatgrid_evaluate,
                       beatgrid_coverage, plan)


def beatgrid_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(beatgrid_check, beatgrid_text,
                        plan)


def beatgrid_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("beatgrid", beatgrid_check, plan)


def beatgrid_coverage():
    """The seven beatgrid guarantees, all enforced,
    plus honest pipeline coverage: White Rose
    compiles and evaluates the declared two-engine
    local reel contract itself (beat-grid cuts,
    local sources, drawn alpha layers, voice
    ducking, key-word captions, cover frame); the
    Octonove/invokard-studio host (MIT per listing,
    contract only), its rendering and host file
    write stay outside."""
    return _gate_coverage(
        BEATGRID_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('shots', 'covered',
          'tiling, local sources, end card'),
         ('beatgrid', 'covered',
          'BPM grid deviation, probes, state'),
         ('layers', 'covered',
          'shot binding, z-levels, alpha'),
         ('mix', 'covered',
          'voice windows, duck gain'),
         ('captions', 'covered',
          'key word, coverage, speed'),
         ('totals', 'covered',
          'report, cover, sheet, renders')])


def _handler(payload):
    """حكم film.beatgrid على حزمة معلنة.

    بحمولة فيها title وshots وlayers وduration_s
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "beatgrid needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("shots") is None \
                or bundle.get("layers") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "beatgrid needs rendered, or "
                "title+shots+layers+duration_s")
        bundle["rendered"] = beatgrid_compile(
            bundle["title"], bundle["shots"],
            bundle["layers"], bundle["duration_s"],
            **_beatgrid_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = beatgrid_report(beatgrid_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة شبكة إيقاع ريل بمحركين: لقطات محلية "
        "المصدر فقط تُقطع على شبكة BPM معلنة "
        "بانحراف مقاس، وطبقات مربوطة بلقطات بلا "
        "تشارك مستوى z وطبقة مرسومة شفافة بألفا، "
        "وموسيقى مخفّضة تحت الصوت بتغطية مقاسة، "
        "وتعليقات كلمة-كلمة بكلمة مفتاحية تظهر "
        "فعلًا، وإطار غلاف ومجسّات لقطة نشطة عند "
        "زمن تُتحقق ضد المحسوب، وورقة ريل PNG "
        "وأشرطة SVG وفصول وبيان وتصدير JSON وCSV "
        "قبل الشحن (beatgrid two-engine local reel "
        "bpm grid cuts ducking key word cover "
        "alpha layers ship auditable)",
        "board{name}, licence, title, shots, "
        "layers, duration_s, fps?, bpm?, "
        "beat_offset_s?, aspect?, width?, height?, "
        "voice?, music?, cover_s?, probes?, "
        "captions?, rendered? | "
        "title+shots+layers+duration_s, accepted?"),
}
