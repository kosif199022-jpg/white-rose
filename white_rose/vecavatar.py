"""بوابة الأفاتار المتجهي (film.vecavatar).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``vecavatar`` في القلم الحي (run 125،
4a5182e..1e4b8e2): هيكل أفاتار معلن (أجزاء/طبقات
بمحاور وآباء، مجموعة فيزيمات، مكتبة إيماءات
بإطارات مفتاحية) وخط إشارات كلام/إيماء معلن
يُجمَّعان هنا محليًا إلى حالة أفاتار لكل إطار:
وضعيات إيماء مخففة التدرج، اختيار فيزيم باندماج
تجاور صوتي وأوزان فتح/عرض الفم، جدول رمشات،
تمايل رأس واهتزازه، تحويلات أجزاء محلولة عبر
سلسلة الآباء، ومحاذاة قمة الإيماءة للمقطع
المشدّد الأقرب تُقاس، وتغطية التعليقات تُقاس،
وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع حتميًا
وتُهشَّم. نموذج grmchn/vector-avatar مدروس منها
(رخصته Other/NOASSERTION حسب القائمة، غير
موثقة كما دوّن القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
تقسيم عمل فني أو توليف صوت حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـvecavatar في الوردة):
``film.tooncraft`` رموز وعظام سيل بوضعيات
مفتاحية، و``poseguide`` إرشاد وضعيات،
و``rig_motion`` حركة هيكل؛ لا شيء قبلها جمّع
هيكل أفاتار معلنًا مع إشارات كلام/إيماء إلى
فيزيمات مندمجة ورمشات وقمم إيماء محاذاة
للمقاطع المشدّدة لكل إطار.

- :func:`vecavatar_compile` تجميع الهيكل
  والإشارات وحالة كل إطار وقياسها.
- :func:`vecavatar_at` حالة الأفاتار عند زمن.
- :func:`vecavatar_png_bytes` ورقة اتصال PNG.
- :func:`vecavatar_svg_text` خريطة الأفاتار SVG.
- :func:`vecavatar_chapters_text` فصول الإشارات.
- :func:`vecavatar_manifest_text` بيان التجميع.
- البوابة ``vecavatar_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, rig, cues, duration_s, captions, fps,
  blink_period_s, max_blink_gap_s,
  apex_tolerance_ms, coarticulation_s, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات
  بكود دقيق + سبب.

حد صريح: مضيف vector-avatar (رخصة غير موثقة،
عقد فقط) وتقسيم العمل الفني وأي TTS أو تصيير
صوت أو حرق تعليقات يبقون خارجًا؛ البوابة
تجمّع وتقيس وتحكم هنا محليًا.
"""

import hashlib
import io
import json
import math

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

CAPABILITY = "film.vecavatar"

VECAVATAR_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(grmchn/vector-avatar licence Other/NOASSERTION "
     "per listing, unverified; host stays outside, "
     "no code copied)"),
    ("rigged", "avatar rig declared: parts/layers with "
     "pivots and parents, viseme set, gesture library "
     "with keyframes; duplicates and unknown "
     "references named"),
    ("voiced", "speech cues compiled to per-frame "
     "viseme selection with coarticulation blend "
     "weights and mouth open/width measured"),
    ("gestured", "gesture cues interpolated between "
     "keyframes with easing; gesture apex aligned "
     "against the nearest stressed syllable"),
    ("alive", "blink schedule, head bob/sway and part "
     "transforms resolved down the parent chain "
     "for every frame"),
    ("captioned", "caption coverage of the timeline "
     "and reading speed measured; captions under "
     "half the timeline block"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
VECAVATAR_STATUSES = ("completed", "failed")
VECAVATAR_MAX_ITEMS = 65536
VECAVATAR_EASES = ("linear", "smooth", "in", "out")


def _num(value, what):
    """A finite JSON number as float; bool/str refuse."""
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def vecavatar_compile(title, rig, cues, duration_s,
                      captions=None, fps=30,
                      blink_period_s=2.8,
                      max_blink_gap_s=5.0,
                      apex_tolerance_ms=250.0,
                      coarticulation_s=0.08):
    """Compile a vector-avatar gesture/lip-sync contract.

    Unlike lip_sync (mouth segments vs silence),
    viseme_track (sparse viseme-channel keyframes),
    avatar_package (asset package checks) and gesture
    (gesture primitives), this gate takes a declared
    avatar rig (parts/layers with pivots and parents,
    a viseme set, a gesture library with keyframes)
    plus a declared speech/gesture cue timeline and
    compiles per-frame avatar state: eased gesture
    poses, viseme selection with coarticulation
    blending, blink schedule, head bob/sway, part
    transforms resolved down the parent chain and
    gesture-apex vs stressed-syllable alignment.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("vecavatar title required")
    duration = _num(duration_s, "duration_s")
    blink_period = _num(blink_period_s,
                                  "blink_period_s")
    max_blink_gap = _num(max_blink_gap_s,
                                   "max_blink_gap_s")
    apex_tol = _num(apex_tolerance_ms,
                              "apex_tolerance_ms")
    coart = _num(coarticulation_s,
                           "coarticulation_s")
    if duration <= 0 or blink_period <= 0 \
            or max_blink_gap <= 0 or apex_tol < 0 \
            or coart < 0:
        raise ValueError("duration/blink caps > 0")
    if not isinstance(fps, int) or isinstance(fps, bool) \
            or not 1 <= fps <= 240:
        raise ValueError("fps 1..240")
    if duration * fps > 200000:
        raise ValueError("frame count too large")
    if rig is not None and not isinstance(rig, dict):
        raise ValueError("rig must be a dict")
    rig = rig or {}
    for name, value in (("parts", rig.get("parts")),
                        ("visemes", rig.get("visemes")),
                        ("gestures", rig.get("gestures")),
                        ("cues", cues),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > VECAVATAR_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    def _id(item, kind):
        if not isinstance(item, dict):
            raise ValueError("%s must be a dict" % kind)
        wid = str(item.get("id") or "").strip()
        if not wid:
            raise ValueError("%s needs id" % kind)
        return wid

    def _dups(rows):
        seen = {}
        for row in rows:
            seen[row["id"]] = seen.get(row["id"], 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    part_rows = []
    for item in rig.get("parts") or []:
        pid = _id(item, "part")
        pivot = item.get("pivot") or [0.0, 0.0]
        if not isinstance(pivot, (list, tuple)) \
                or len(pivot) != 2:
            raise ValueError("part pivot must be [x, y]")
        layer = item.get("layer", 0)
        if not isinstance(layer, int) \
                or isinstance(layer, bool):
            raise ValueError("part layer must be int")
        part_rows.append({
            "id": pid,
            "label": str(item.get("label") or "").strip(),
            "parent": (str(item.get("parent")).strip()
                       if item.get("parent") else None),
            "pivot": [round(_num(pivot[0],
                                           "pivot x"), 6),
                      round(_num(pivot[1],
                                           "pivot y"), 6)],
            "layer": layer,
            "rest_angle": round(_num(
                item.get("rest_angle", 0.0),
                "rest_angle"), 6)})
    part_ids = {r["id"] for r in part_rows}
    unknown_parents = sorted(
        {r["parent"] for r in part_rows
         if r["parent"] and r["parent"] not in part_ids})
    # Cycle check down each parent chain.
    parent_of = {}
    for row in part_rows:
        parent_of.setdefault(row["id"], row["parent"])
    cyclic = []
    for row in part_rows:
        seen, cur = set(), row["id"]
        while cur and cur in parent_of:
            if cur in seen:
                cyclic.append(row["id"])
                break
            seen.add(cur)
            cur = parent_of.get(cur)
    viseme_rows = []
    for item in rig.get("visemes") or []:
        vid = _id(item, "viseme")
        mouth_open = _num(
            item.get("mouth_open", 0.0), "mouth_open")
        mouth_width = _num(
            item.get("mouth_width", 0.0), "mouth_width")
        if not 0.0 <= mouth_open <= 1.0 \
                or not 0.0 <= mouth_width <= 1.0:
            raise ValueError("mouth open/width 0..1")
        viseme_rows.append({
            "id": vid,
            "label": str(item.get("label") or "").strip(),
            "mouth_open": round(mouth_open, 6),
            "mouth_width": round(mouth_width, 6)})
    viseme_by_id = {}
    for row in viseme_rows:
        viseme_by_id.setdefault(row["id"], row)
    gesture_rows = []
    unknown_parts = set()
    for item in rig.get("gestures") or []:
        gid = _id(item, "gesture")
        keys = item.get("keyframes")
        if not isinstance(keys, (list, tuple)) or not keys:
            raise ValueError("gesture needs keyframes")
        key_rows = []
        for key in keys:
            if not isinstance(key, dict):
                raise ValueError("keyframe must be a dict")
            at = _num(key.get("at"), "keyframe at")
            if not 0.0 <= at <= 1.0:
                raise ValueError("keyframe at 0..1")
            ease = str(key.get("ease") or "smooth").strip()
            if ease not in VECAVATAR_EASES:
                raise ValueError("ease must be one of %s"
                                 % (VECAVATAR_EASES,))
            angles = key.get("angles") or {}
            if not isinstance(angles, dict):
                raise ValueError("angles must be a dict")
            clean = {}
            for pid, deg in angles.items():
                pid = str(pid).strip()
                if pid not in part_ids:
                    unknown_parts.add(pid)
                clean[pid] = round(_num(
                    deg, "angle"), 6)
            key_rows.append({"at": round(at, 6),
                             "ease": ease,
                             "angles": clean})
        key_rows.sort(key=lambda r: r["at"])
        gesture_rows.append({
            "id": gid,
            "label": str(item.get("label") or "").strip(),
            "keyframes": key_rows})
    gesture_by_id = {}
    for row in gesture_rows:
        gesture_by_id.setdefault(row["id"], row)
    cue_rows = []
    for item in cues or []:
        cid = _id(item, "cue")
        kind = str(item.get("kind") or "").strip()
        if kind not in ("speech", "gesture"):
            raise ValueError("cue kind speech|gesture")
        start = _num(item.get("start_s"),
                               "cue start_s")
        end = _num(item.get("end_s"), "cue end_s")
        if start < 0 or end <= start:
            raise ValueError("cue needs 0 <= start < end")
        cue_rows.append({
            "id": cid,
            "label": str(item.get("label") or "").strip(),
            "kind": kind,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "viseme": (str(item.get("viseme")).strip()
                       if item.get("viseme") else None),
            "phoneme": str(item.get("phoneme")
                           or "").strip(),
            "stressed": bool(item.get("stressed")),
            "gesture": (str(item.get("gesture")).strip()
                        if item.get("gesture") else None),
            "outside": bool(start >= duration
                            or end > duration)})
    speech = [r for r in cue_rows if r["kind"] == "speech"]
    gest_cues = [r for r in cue_rows
                 if r["kind"] == "gesture"]
    unknown_visemes = sorted(
        {r["viseme"] for r in speech
         if r["viseme"] not in viseme_by_id})
    unknown_gestures = sorted(
        {r["gesture"] for r in gest_cues
         if r["gesture"] not in gesture_by_id})
    used_visemes = {r["viseme"] for r in speech}
    used_gestures = {r["gesture"] for r in gest_cues}

    def _ease(name, u):
        if name == "linear":
            return u
        if name == "in":
            return u * u
        if name == "out":
            return 1.0 - (1.0 - u) ** 2
        return u * u * (3.0 - 2.0 * u)

    def _gesture_angles(gesture, progress):
        keys = gesture["keyframes"]
        if progress <= keys[0]["at"]:
            return dict(keys[0]["angles"])
        if progress >= keys[-1]["at"]:
            return dict(keys[-1]["angles"])
        for a, b in zip(keys, keys[1:]):
            if a["at"] <= progress <= b["at"]:
                span = b["at"] - a["at"]
                u = 0.0 if span <= 0 else \
                    (progress - a["at"]) / span
                w = _ease(a["ease"], u)
                out = {}
                for pid in set(a["angles"]) | set(b["angles"]):
                    va = a["angles"].get(pid, 0.0)
                    vb = b["angles"].get(pid, 0.0)
                    out[pid] = va + (vb - va) * w
                return out
        return {}

    def _apex(gesture):
        best_at, best_val = 0.0, -1.0
        for key in gesture["keyframes"]:
            val = sum(abs(v) for v in key["angles"].values())
            if val > best_val:
                best_at, best_val = key["at"], val
        return best_at

    stressed_starts = sorted(r["start_s"] for r in speech
                             if r["stressed"])
    apex_rows = []
    for cue in gest_cues:
        gesture = gesture_by_id.get(cue["gesture"])
        if gesture is None:
            continue
        apex_s = cue["start_s"] + _apex(gesture) * (
            cue["end_s"] - cue["start_s"])
        nearest = min(stressed_starts,
                      key=lambda s: abs(s - apex_s),
                      default=None)
        offset_ms = None if nearest is None else \
            (apex_s - nearest) * 1000.0
        apex_rows.append({
            "cue_id": cue["id"],
            "gesture": cue["gesture"],
            "apex_s": round(apex_s, 6),
            "nearest_stressed_s": nearest,
            "offset_ms": None if offset_ms is None
            else round(offset_ms, 6),
            "misaligned": bool(offset_ms is None
                               or abs(offset_ms) > apex_tol)})
    # Blink schedule: first blink at half a period,
    # then every period; 0.12 s triangular closure.
    blinks = []
    t_blink = blink_period / 2.0
    while t_blink < duration:
        blinks.append(round(t_blink, 6))
        t_blink += blink_period
    blink_edges = [0.0] + blinks + [duration]
    blink_gaps = [b - a for a, b in zip(blink_edges,
                                        blink_edges[1:])]

    def _blink_at(t):
        for centre in blinks:
            dist = abs(t - centre)
            if dist < 0.06:
                return 1.0 - dist / 0.06
        return 0.0

    speech_sorted = sorted(speech,
                           key=lambda r: (r["start_s"],
                                          r["id"]))
    total_frames = int(math.ceil(duration * fps))
    frames = []
    for frame in range(total_frames):
        t = frame / fps
        active = None
        for idx, cue in enumerate(speech_sorted):
            if cue["start_s"] <= t < cue["end_s"]:
                active = (idx, cue)
                break
        blend = {}
        if active is not None:
            idx, cue = active
            blend[cue["viseme"]] = 1.0
            if coart > 0:
                into = t - cue["start_s"]
                left = cue["end_s"] - t
                if into < coart and idx > 0:
                    prev = speech_sorted[idx - 1]
                    if abs(prev["end_s"]
                           - cue["start_s"]) < 1e-9:
                        w = 0.5 * (1.0 - into / coart)
                        blend[prev["viseme"]] = \
                            blend.get(prev["viseme"], 0.0) + w
                        blend[cue["viseme"]] -= w
                if left < coart \
                        and idx + 1 < len(speech_sorted):
                    nxt = speech_sorted[idx + 1]
                    if abs(nxt["start_s"]
                           - cue["end_s"]) < 1e-9:
                        w = 0.5 * (1.0 - left / coart)
                        blend[nxt["viseme"]] = \
                            blend.get(nxt["viseme"], 0.0) + w
                        blend[cue["viseme"]] -= w
            blend = {k: round(v, 6) for k, v in
                     sorted(blend.items()) if v > 1e-9}
        mouth_open = sum(
            w * viseme_by_id[v]["mouth_open"]
            for v, w in blend.items() if v in viseme_by_id)
        mouth_width = sum(
            w * viseme_by_id[v]["mouth_width"]
            for v, w in blend.items() if v in viseme_by_id)
        angles = {r["id"]: r["rest_angle"]
                  for r in part_rows}
        active_gesture = None
        for cue in gest_cues:
            if cue["start_s"] <= t < cue["end_s"] \
                    and cue["gesture"] in gesture_by_id:
                if active_gesture is None or cue["start_s"] \
                        >= active_gesture["start_s"]:
                    active_gesture = cue
        if active_gesture is not None:
            progress = (t - active_gesture["start_s"]) / (
                active_gesture["end_s"]
                - active_gesture["start_s"])
            for pid, deg in _gesture_angles(
                    gesture_by_id[active_gesture["gesture"]],
                    progress).items():
                if pid in angles:
                    angles[pid] = deg
        speaking = active is not None
        bob = (2.0 if speaking else 1.0) * math.sin(
            2.0 * math.pi * 0.5 * t)
        sway = 1.5 * math.sin(2.0 * math.pi * 0.25 * t)
        if "head" in angles:
            angles["head"] = angles["head"] + sway
        # Resolve part transforms down the parent chain:
        # world pivot = parent pivot + rotated offset,
        # world angle = sum of local angles.
        transforms = {}
        by_id = {}
        for row in part_rows:
            by_id.setdefault(row["id"], row)

        def _resolve(pid, seen):
            if pid in transforms:
                return transforms[pid]
            row = by_id[pid]
            local = angles.get(pid, 0.0)
            parent = row["parent"]
            if parent and parent in by_id \
                    and parent not in seen:
                px, py, pangle = _resolve(
                    parent, seen | {pid})
                rad = math.radians(pangle)
                ox, oy = row["pivot"]
                wx = px + ox * math.cos(rad) \
                    - oy * math.sin(rad)
                wy = py + ox * math.sin(rad) \
                    + oy * math.cos(rad)
                world = pangle + local
            else:
                wx, wy = row["pivot"]
                world = local
            transforms[pid] = (round(wx, 6), round(wy, 6),
                               round(world, 6))
            return transforms[pid]

        for row in part_rows:
            _resolve(row["id"], set())
        frames.append({
            "frame": frame, "t": round(t, 6),
            "viseme": None if active is None
            else active[1]["viseme"],
            "blend": blend,
            "mouth_open": round(mouth_open, 6),
            "mouth_width": round(mouth_width, 6),
            "gesture": None if active_gesture is None
            else active_gesture["gesture"],
            "angles": {k: round(v, 6) for k, v in
                       sorted(angles.items())},
            "transforms": {k: list(v) for k, v in
                           sorted(transforms.items())},
            "blink": round(_blink_at(t), 6),
            "head_bob_px": round(bob, 6),
            "head_sway_deg": round(sway, 6)})
    caption_rows, spans, fast_captions = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                               "caption start_s")
        end = _num(item.get("end_s"),
                             "caption end_s")
        if end <= start or start < 0:
            raise ValueError("caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start), min(duration, end)))
        if wps > 4.0:
            fast_captions.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]

    def _overlaps(rows):
        return [[a["id"], b["id"]]
                for i, a in enumerate(rows)
                for b in rows[i + 1:]
                if a["start_s"] < b["end_s"]
                and b["start_s"] < a["end_s"]]

    starts = [r["start_s"] for r in speech] \
        + [r["start_s"] for r in gest_cues]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps,
        "blink_period_s": round(blink_period, 6),
        "max_blink_gap_s": round(max_blink_gap, 6),
        "apex_tolerance_ms": round(apex_tol, 6),
        "coarticulation_s": round(coart, 6),
        "parts": part_rows, "visemes": viseme_rows,
        "gestures": gesture_rows, "cues": cue_rows,
        "captions": caption_rows, "frames": frames,
        "blinks": blinks, "apex": apex_rows,
        "stats": {
            "parts": len(part_rows),
            "visemes": len(viseme_rows),
            "gestures": len(gesture_rows),
            "cues": len(cue_rows),
            "speech_cues": len(speech),
            "gesture_cues": len(gest_cues),
            "total_frames": total_frames,
            "speaking_frames": sum(
                1 for f in frames if f["viseme"]),
            "gesturing_frames": sum(
                1 for f in frames if f["gesture"]),
            "blink_count": len(blinks),
            "max_blink_gap_s": round(
                max(blink_gaps) if blink_gaps else duration,
                6),
            "blink_gap_over": bool(
                blink_gaps
                and max(blink_gaps) > max_blink_gap),
            "apex_misaligned": [r["cue_id"] for r in apex_rows
                                if r["misaligned"]],
            "max_apex_offset_ms": (
                round(max(abs(r["offset_ms"])
                          for r in apex_rows
                          if r["offset_ms"] is not None), 6)
                if any(r["offset_ms"] is not None
                       for r in apex_rows) else None),
            "mean_mouth_open": round(
                sum(f["mouth_open"] for f in frames)
                / total_frames, 6) if total_frames else None,
            "max_head_bob_px": round(
                max((abs(f["head_bob_px"]) for f in frames),
                    default=0.0), 6),
            "duplicate_parts": _dups(part_rows),
            "duplicate_visemes": _dups(viseme_rows),
            "duplicate_gestures": _dups(gesture_rows),
            "duplicate_cues": _dups(cue_rows),
            "unknown_visemes": unknown_visemes,
            "unknown_gestures": unknown_gestures,
            "unknown_parts": sorted(unknown_parts),
            "unknown_parents": unknown_parents,
            "cyclic_parts": sorted(set(cyclic)),
            "unused_visemes": sorted(
                {r["id"] for r in viseme_rows}
                - used_visemes),
            "unused_gestures": sorted(
                {r["id"] for r in gesture_rows}
                - used_gestures),
            "outside": [r["id"] for r in cue_rows
                        if r["outside"]],
            "unlabelled": [r["id"] for r in
                           part_rows + viseme_rows
                           + gesture_rows + cue_rows
                           if not r["label"]],
            "caption_coverage": round(covered / duration, 6),
            "fast_captions": fast_captions,
            "overlaps": _overlaps(speech)
            + _overlaps(gest_cues),
            "out_of_order": sum(
                1 for rows in (speech, gest_cues)
                for a, b in zip(rows, rows[1:])
                if b["start_s"] < a["start_s"]),
            "duplicate_starts": sum(
                len(rows) - len({r["start_s"]
                                 for r in rows})
                for rows in (speech, gest_cues)),
            "no_parts": not part_rows,
            "no_visemes": not viseme_rows,
            "no_gestures": not gesture_rows,
            "no_cues": not cue_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def vecavatar_at(title, rig, cues, duration_s,
                 time_s, **kwargs):
    """Avatar state at one time; out-of-range refused."""
    req = vecavatar_compile(title, rig, cues,
                            duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    frame = min(int(t * req["fps"]),
                len(req["frames"]) - 1)
    state = dict(req["frames"][frame])
    state["t"] = round(t, 6)
    return state


def vecavatar_chapters_text(title, rig, cues,
                            duration_s, **kwargs):
    """One chapter line per declared cue."""
    req = vecavatar_compile(title, rig, cues,
                            duration_s, **kwargs)
    rows = []
    for cue in req["cues"]:
        detail = cue["viseme"] if cue["kind"] == "speech" \
            else cue["gesture"]
        rows.append(
            "cue %.3f..%.3f %s %s %s%s"
            % (cue["start_s"], cue["end_s"], cue["id"],
               cue["kind"], detail,
               " stressed" if cue["stressed"] else ""))
    rows += ["blink %.3f" % b for b in req["blinks"]]
    return "\n".join(rows) + ("\n" if rows else "")


def vecavatar_manifest_text(title, rig, cues,
                            duration_s, **kwargs):
    """Vector-avatar rig/cue/frame manifest."""
    req = vecavatar_compile(title, rig, cues,
                            duration_s, **kwargs)
    st = req["stats"]
    rows = ["# vecavatar %s %.3fs %d parts %d visemes "
            "%d gestures %d cues %d frames blinks %d "
            "apex-max %sms captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["parts"], st["visemes"], st["gestures"],
               st["cues"], st["total_frames"],
               st["blink_count"], st["max_apex_offset_ms"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for part in req["parts"]:
        rows.append(
            "part %s parent %s pivot %s layer %d rest %s"
            % (part["id"], part["parent"], part["pivot"],
               part["layer"], part["rest_angle"]))
    for viseme in req["visemes"]:
        rows.append(
            "viseme %s open %s width %s"
            % (viseme["id"], viseme["mouth_open"],
               viseme["mouth_width"]))
    for gesture in req["gestures"]:
        rows.append(
            "gesture %s keyframes %s"
            % (gesture["id"],
               [(k["at"], k["angles"])
                for k in gesture["keyframes"]]))
    for cue in req["cues"]:
        rows.append(
            "cue %s %s %.3f..%.3f viseme %s gesture %s "
            "stressed %s"
            % (cue["id"], cue["kind"], cue["start_s"],
               cue["end_s"], cue["viseme"], cue["gesture"],
               cue["stressed"]))
    for apex in req["apex"]:
        rows.append(
            "apex %s %s at %.3fs offset %sms misaligned %s"
            % (apex["cue_id"], apex["gesture"],
               apex["apex_s"], apex["offset_ms"],
               apex["misaligned"]))
    rows.append("blinks %s unused-visemes %s "
                "unused-gestures %s"
                % (req["blinks"], st["unused_visemes"],
                   st["unused_gestures"]))
    return "\n".join(rows) + "\n"


def vecavatar_png_bytes(title, rig, cues,
                        duration_s, **kwargs):
    """Contact sheet: speech/gesture/mouth/blink rows."""
    from PIL import Image, ImageDraw
    req = vecavatar_compile(title, rig, cues,
                            duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "vecavatar %s: %d parts %d visemes "
              "%d gestures %d cues %d frames"
              % (req["title"], st["parts"], st["visemes"],
                 st["gestures"], st["cues"],
                 st["total_frames"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 130 + t / total * 920

    for name, y in (("speech", 70), ("gesture", 170),
                    ("mouth", 270), ("blink", 370)):
        draw.text((30, y + 8), name, fill=(180, 180, 195))
        draw.line([130, y + 18, 1050, y + 18],
                  fill=(70, 76, 96))
    for cue in req["cues"]:
        if cue["kind"] != "speech":
            continue
        draw.rectangle([x_of(cue["start_s"]), 70,
                        x_of(min(cue["end_s"], total)), 116],
                       outline=(95, 209, 201), width=2)
        draw.text((x_of(cue["start_s"]) + 4, 74),
                  "%s %s" % (cue["id"], cue["viseme"]),
                  fill=(180, 240, 230))
        draw.text((x_of(cue["start_s"]) + 4, 90),
                  "%.2fs%s" % (cue["start_s"],
                               " stressed"
                               if cue["stressed"] else ""),
                  fill=(160, 220, 210))
    for cue in req["cues"]:
        if cue["kind"] != "gesture":
            continue
        draw.rectangle([x_of(cue["start_s"]), 170,
                        x_of(min(cue["end_s"], total)), 216],
                       outline=(150, 190, 255), width=2)
        draw.text((x_of(cue["start_s"]) + 4, 174),
                  "%s %s" % (cue["id"], cue["gesture"]),
                  fill=(190, 215, 255))
    for apex in req["apex"]:
        colour = (240, 140, 140) if apex["misaligned"] \
            else (120, 220, 140)
        draw.line([x_of(apex["apex_s"]), 164,
                   x_of(apex["apex_s"]), 222],
                  fill=colour, width=3)
        draw.text((x_of(apex["apex_s"]) + 4, 196),
                  "apex %sms" % (apex["offset_ms"],),
                  fill=(200, 245, 210))
    for frame in req["frames"]:
        x = x_of(frame["t"])
        draw.line([x, 316 - frame["mouth_open"] * 46,
                   x, 316], fill=(200, 120, 220))
    draw.text((140, 256),
              "mouth open per frame (coarticulated)",
              fill=(225, 190, 245))
    for blink in req["blinks"]:
        draw.rectangle([x_of(blink) - 3, 370,
                        x_of(blink) + 3, 400],
                       outline=(240, 200, 120), width=2)
        draw.text((x_of(blink) + 6, 378),
                  "blink %.1fs" % blink,
                  fill=(245, 225, 180))
    notes = [
        "speaking %d/%d frames gesturing %d blinks %d "
        "max blink gap %ss"
        % (st["speaking_frames"], st["total_frames"],
           st["gesturing_frames"], st["blink_count"],
           st["max_blink_gap_s"]),
        "apex max offset %sms misaligned %s "
        "mean mouth open %s"
        % (st["max_apex_offset_ms"],
           st["apex_misaligned"] or "none",
           st["mean_mouth_open"]),
        "unused visemes %s gestures %s captions %.0f%%"
        % (st["unused_visemes"] or "none",
           st["unused_gestures"] or "none",
           100 * st["caption_coverage"]),
        "rows = speech / gesture+apex / mouth / blink; "
        "red apex = misaligned",
        "vecavatar sha %s" % req["sha256"][:16]]
    y = 450
    for note in notes:
        draw.text((90, y), note, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def vecavatar_svg_text(title, rig, cues,
                       duration_s, **kwargs):
    """Vector-avatar timeline as SVG."""
    req = vecavatar_compile(title, rig, cues,
                            duration_s, **kwargs)
    st = req["stats"]
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 40 + t / total * 1020

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="420">',
             '<rect width="1100" height="420" '
             'fill="#181820"/>',
             '<text x="40" y="30" fill="#f0f0f5" '
             'font-size="16">vecavatar %s: %d parts, '
             '%d visemes, %d gestures</text>'
             % (req["title"], st["parts"], st["visemes"],
                st["gestures"])]
    for cue in req["cues"]:
        if cue["kind"] != "speech":
            continue
        parts.append(
            '<rect x="%.1f" y="60" width="%.1f" '
            'height="44" fill="none" stroke="#5fd1c9"/>'
            '<text x="%.1f" y="86" fill="#b4f0e6" '
            'font-size="11">%s %s</text>'
            % (x_of(cue["start_s"]),
               x_of(min(cue["end_s"], total))
               - x_of(cue["start_s"]),
               x_of(cue["start_s"]) + 4, cue["id"],
               cue["viseme"]))
    for cue in req["cues"]:
        if cue["kind"] != "gesture":
            continue
        parts.append(
            '<rect x="%.1f" y="140" width="%.1f" '
            'height="44" fill="none" stroke="#96beff"/>'
            '<text x="%.1f" y="166" fill="#c3d9ff" '
            'font-size="11">%s %s</text>'
            % (x_of(cue["start_s"]),
               x_of(min(cue["end_s"], total))
               - x_of(cue["start_s"]),
               x_of(cue["start_s"]) + 4, cue["id"],
               cue["gesture"]))
    for apex in req["apex"]:
        parts.append(
            '<line x1="%.1f" y1="134" x2="%.1f" y2="190" '
            'stroke="#78dc8c" stroke-width="3"/>'
            '<text x="%.1f" y="206" fill="#c8f5d2" '
            'font-size="11">apex %sms</text>'
            % (x_of(apex["apex_s"]), x_of(apex["apex_s"]),
               x_of(apex["apex_s"]) + 4,
               apex["offset_ms"]))
    for blink in req["blinks"]:
        parts.append(
            '<rect x="%.1f" y="240" width="6" height="28" '
            'fill="#f0c878"/><text x="%.1f" y="258" '
            'fill="#142018" font-size="11">blink</text>'
            % (x_of(blink), x_of(blink) + 8))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">vecavatar %s: %d frames, '
        'blinks %d, apex max %sms, captions %.0f%%</text>'
        % (req["title"], st["total_frames"],
           st["blink_count"], st["max_apex_offset_ms"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "fps": d.get("fps", 30),
            "blink_period_s": d.get("blink_period_s", 2.8),
            "max_blink_gap_s": d.get("max_blink_gap_s", 5.0),
            "apex_tolerance_ms": d.get(
                "apex_tolerance_ms", 250.0),
            "coarticulation_s": d.get(
                "coarticulation_s", 0.08)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("vecavatar-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("vecavatar-licence", "error",
            "licence %r is not contract-only "
            "(grmchn/vector-avatar licence "
            "Other/NOASSERTION per listing, unverified; "
            "host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = vecavatar_compile(
            d.get("title"), d.get("rig"), d.get("cues"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("vecavatar-invalid-input", "error", str(exc),
            "declare rig/cues the compiler can hold",
            "rigged")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"parts": st["parts"],
                 "visemes": st["visemes"],
                 "gestures": st["gestures"],
                 "cues": st["cues"],
                 "total_frames": st["total_frames"],
                 "blink_count": st["blink_count"],
                 "max_apex_offset_ms":
                 st["max_apex_offset_ms"],
                 "sha256": proof["sha256"]}
        if st["no_parts"] or st["no_visemes"] \
                or st["no_gestures"]:
            add("vecavatar-no-rig", "error",
                "rig incomplete: parts %d visemes %d "
                "gestures %d" % (st["parts"], st["visemes"],
                                 st["gestures"]),
                "declare parts, visemes and gestures",
                "rigged")
        if st["no_cues"]:
            add("vecavatar-no-cues", "error",
                "no speech/gesture cues declared",
                "declare the cue timeline", "rigged")
        dups = (st["duplicate_parts"]
                + st["duplicate_visemes"]
                + st["duplicate_gestures"]
                + st["duplicate_cues"])
        if dups:
            add("vecavatar-duplicate-id", "error",
                "duplicate id(s) %s" % (sorted(set(dups)),),
                "one id per part/viseme/gesture/cue",
                "rigged")
        if st["unknown_visemes"]:
            add("vecavatar-unknown-viseme", "error",
                "speech cue(s) use undeclared viseme(s) %s"
                % (st["unknown_visemes"],),
                "declare every viseme used", "voiced")
        if st["unknown_gestures"]:
            add("vecavatar-unknown-gesture", "error",
                "gesture cue(s) use undeclared "
                "gesture(s) %s" % (st["unknown_gestures"],),
                "declare every gesture used", "gestured")
        if st["unknown_parts"] or st["unknown_parents"] \
                or st["cyclic_parts"]:
            add("vecavatar-unknown-part", "error",
                "unknown part(s) %s parent(s) %s "
                "cyclic %s" % (st["unknown_parts"],
                               st["unknown_parents"],
                               st["cyclic_parts"]),
                "wire parts to declared parents, no cycles",
                "rigged")
        if st["outside"]:
            add("vecavatar-outside", "error",
                "cue(s) %s outside the timeline"
                % (st["outside"],),
                "keep cues inside the duration", "rigged")
        if st["caption_coverage"] < 0.5:
            add("vecavatar-caption-coverage", "error",
                "captions cover only %.0f%% of the timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("vecavatar-unlabelled", "warning",
                "unlabelled item(s) %s" % (st["unlabelled"],),
                "label every part/viseme/gesture/cue",
                "rigged")
        if st["unused_visemes"]:
            add("vecavatar-unused-viseme", "warning",
                "viseme(s) %s never cued"
                % (st["unused_visemes"],),
                "use or drop unused visemes", "voiced")
        if st["unused_gestures"]:
            add("vecavatar-unused-gesture", "warning",
                "gesture(s) %s never cued"
                % (st["unused_gestures"],),
                "use or drop unused gestures", "gestured")
        if st["apex_misaligned"]:
            add("vecavatar-apex-misaligned", "warning",
                "gesture cue(s) %s apex off the stressed "
                "syllable past %.0fms"
                % (st["apex_misaligned"],
                   proof["apex_tolerance_ms"]),
                "land gesture apex on the stressed syllable",
                "gestured")
        if st["blink_gap_over"]:
            add("vecavatar-blink-gap", "warning",
                "blink gap %ss past %.1fs"
                % (st["max_blink_gap_s"],
                   proof["max_blink_gap_s"]),
                "blink more often; eyes must stay alive",
                "alive")
        if st["overlaps"]:
            add("vecavatar-overlap", "warning",
                "overlapping cue pair(s) %s"
                % (st["overlaps"],),
                "separate overlapping cues", "rigged")
        if st["fast_captions"]:
            add("vecavatar-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed", "captioned")
        if st["out_of_order"]:
            add("vecavatar-out-of-order", "warning",
                "%d cue(s) out of time order"
                % st["out_of_order"],
                "sort the cue list", "rigged")
        if st["duplicate_starts"]:
            add("vecavatar-duplicate-start", "warning",
                "%d duplicate cue start(s)"
                % st["duplicate_starts"],
                "one cue per start", "rigged")
        if complete:
            if rendered != proof:
                add("vecavatar-rendered-mismatch", "error",
                    "rendered vecavatar compile differs "
                    "from vecavatar_compile output",
                    "ship vecavatar_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in VECAVATAR_STATUSES:
        add("vecavatar-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("vecavatar-output-failed", "error",
            "vecavatar marked failed",
            "recompile the avatar; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "vecavatar", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "vecavatar",
        ("board", "licence", "title", "rig", "cues",
         "duration_s"),
        _compile_kwargs)


def vecavatar_plan(d):
    """Plan the vecavatar gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "rig", "cues", "duration_s", "captions", "fps",
    "blink_period_s", "max_blink_gap_s",
    "apex_tolerance_ms", "coarticulation_s",
    "rendered": <vecavatar_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("vecavatar", _normalise,
                      _evaluate, d)


def vecavatar_check(plan):
    """Validate a :func:`vecavatar_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("vecavatar", "a",
                       _evaluate,
                       vecavatar_coverage, plan)


def vecavatar_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(vecavatar_check, vecavatar_text,
                        plan)


def vecavatar_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("vecavatar", vecavatar_check, plan)


def vecavatar_coverage():
    """The seven vecavatar guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared rig and cue timeline into per-frame
    avatar state (eased gestures, coarticulated
    visemes, blinks, head motion, parent-chain
    transforms, apex alignment) itself; the
    vector-avatar host (licence Other/NOASSERTION
    per listing, unverified, contract only), artwork
    splitting, TTS, audio rendering, caption burn-in
    and host file write stay outside."""
    return _gate_coverage(VECAVATAR_GUARANTEES, [
        ("declared", "covered",
          "board, contract-only licence"),
         ("rigged", "covered",
          "parts/pivots, visemes, gesture keyframes"),
         ("voiced", "covered",
          "per-frame viseme + coarticulation blend"),
         ("gestured", "covered",
          "eased poses, apex vs stressed syllable"),
         ("alive", "covered",
          "blinks, head bob/sway, transforms"),
         ("captioned", "covered",
          "coverage, reading speed"),
         ("rendered", "covered",
          "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, rig,
    cues, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "vecavatar needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("rig") is None \
                or bundle.get("cues") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "vecavatar needs rendered, or title+"
                "rig+cues+duration_s")
        bundle["rendered"] = vecavatar_compile(
            bundle["title"], bundle["rig"],
            bundle["cues"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = vecavatar_report(vecavatar_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الأفاتار المتجهي: هيكل أفاتار معلن "
        "بأجزاء ومحاور وآباء وفيزيمات وإيماءات "
        "بإطارات مفتاحية وخط إشارات كلام وإيماء "
        "يُجمَّعان إلى حالة لكل إطار بوضعيات "
        "مخففة وفيزيم مندمج تجاوريًا وفتح وعرض "
        "فم ورمشات وتمايل رأس وتحويلات عبر سلسلة "
        "الآباء، وقمة الإيماءة تُحاذى للمقطع "
        "المشدّد، والمجهول والدوري وخارج الخط "
        "يحظرون، وتغطية التعليقات تُقاس، وورقة "
        "PNG وخريطة SVG وفصول وبيان قبل الشحن "
        "(vecavatar vector avatar rig viseme "
        "gesture blink apex lip sync)",
        "board{name}, licence, title, rig, cues, "
        "duration_s, captions?, fps?, "
        "blink_period_s?, max_blink_gap_s?, "
        "apex_tolerance_ms?, coarticulation_s?, "
        "rendered? | title+rig+cues+duration_s, "
        "accepted?"),
}
