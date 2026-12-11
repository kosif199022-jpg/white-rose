"""بوابة خط المحور وقاعدة 180 درجة (film.axisline).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``axisline`` في القلم الحي (run157): حجب
مسرحي معلن بالمتر — أشخاص بمواضع، ومحاور تصل
أزواجًا، ولقطات بترتيب ونافذة ومحور وموضع كاميرا
وبعد بؤري ونوع — يُجمَّع إلى استمرارية اتجاه
الشاشة: جانب الكاميرا من كل محور بإشارة حاصل
الضرب الاتجاهي، وأول لقطة تؤسس الجانب، والعبور
للجانب الآخر بلا لقطة محايدة أو إعادة تأسيس أو
على المحور بينهما يحظر، وكاميرا على المحور تحظر
إلا إن كانت اللقطة محايدة، وترتيب الشاشة المعلن
لا ينقلب ضد المؤسس بلا إعادة تأسيس، وخطوط النظر
تطابق جانب الشريك، والعدسة بمجال رؤية من البعد
البؤري على حساس 36مم يجب أن تحوي طرفي المحور.
نموذج AI Movie Studio 2 مدروس منها (AGPL-3.0
حسب قائمة comfyui-wiki 2026-09-07 كما دوّن القلم؛
copyleft فعقد فقط، المضيف خارجًا) — لا مضيف ولا
كود ولا نص مضمّن، ولا يُدّعى أن حجبًا ثلاثي
الأبعاد أو رندرًا أو ملف مضيف شُغّلوا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث axisline لم يجد مكافئًا، و``axis line`` في
blockout مجرد رسالة تحذير): ``film.blockout``
يحجب مسرحًا بعلامات وضربات وجانب محور حركة،
و``film.blockingroom`` يجهّز ممثلين وكاميرات
بطابور لقطات، و``film.camdirector`` يحرّك كاميرا
بأقنعة تأطير، و``film.lensblock`` يحرّر رسم
بريفيز؛ لا شيء قبلها جمّع مواضع كاميرا معلنة
إلى قاعدة 180 درجة بعبور وانقلاب شاشة وخط نظر
ومجال عدسة في حزمة واحدة قابلة للتدقيق.

- :func:`axisline_compile` تجميع استمرارية المحور.
- :func:`axisline_at` لقطة ومحورها أو خلاصة.
- :func:`axisline_export_json_text` تصدير JSON.
- :func:`axisline_export_csv_text` تصدير CSV.
- :func:`axisline_png_bytes` ورقة لقطات PNG.
- :func:`axisline_svg_text` كتل لقطات SVG.
- :func:`axisline_chapters_text` سكة الفصول.
- :func:`axisline_manifest_text` بيان المحاور.
- البوابة ``axisline_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, subjects, axes, shots, duration_s,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف AI Movie Studio 2 (AGPL-3.0 حسب
القائمة، عقد فقط) والحجب ثلاثي الأبعاد والرندر
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
وتقيس وتحكم هنا محليًا.
"""

import csv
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

CAPABILITY = "film.axisline"

AXISLINE_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (AI Movie Studio 2, AGPL-3.0 "
     "per comfyui-wiki listing 2026-09-07; "
     "copyleft, so contract-only, host outside, "
     "no code or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("axis", "stage blocking is declared in "
     "metres: subjects with positions, axes "
     "joining subject pairs, and shots with "
     "order, window, axis, camera position, "
     "focal length and kind; duplicate ids or "
     "orders and unknown subject or axis "
     "references block"),
    ("crossing", "the 180-degree rule is "
     "compiled from geometry: the camera side "
     "of each axis is the sign of the cross "
     "product, the first shot establishes the "
     "side, and crossing to the other side "
     "without a neutral, reset or on-axis shot "
     "in between blocks; camera on the axis "
     "blocks unless the shot is neutral"),
    ("screen", "screen direction is held: the "
     "declared screen order of the axis pair "
     "must not flip against the established "
     "order unless a neutral, reset or on-axis "
     "shot re-establishes it"),
    ("eyeline", "eyelines match the screen: a "
     "subject looking at a partner on its left "
     "must face left, on its right must face "
     "right; a mismatch blocks"),
    ("lens", "the lens must hold the pair: "
     "field of view from focal length on a "
     "36mm sensor, each axis subject's bearing "
     "against the heading to the axis midpoint; "
     "a subject outside the frame blocks, a "
     "focal jump over 2x or a camera within "
     "half a metre of the axis warns"),
    ("captioned", "timeline bounds and gaps "
     "and caption coverage and reading speed "
     "are measured; captions under half block; "
     "sheet, SVG, chapters, manifest and "
     "export JSON/CSV are compiled "
     "deterministically and hashed"),
)
AXISLINE_STATUSES = ("completed", "failed")
AXISLINE_MAX_ITEMS = 65536
AXISLINE_KINDS = ("coverage", "neutral",
                  "reset", "insert")
AXISLINE_FACINGS = ("left", "right", "neutral")
AXISLINE_SENSOR_MM = 36.0
AXISLINE_ON_AXIS_M = 0.05
AXISLINE_NEAR_AXIS_M = 0.5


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


def axisline_compile(title, subjects, axes, shots,
                     duration_s, captions=None):
    """Compile 180-degree axis continuity.

    Searched first: blockingroom stages actors
    and camdirector moves cameras, but nothing
    compiles declared stage blocking plus camera
    positions into screen-direction continuity:
    camera side of each axis from the cross
    product, unreset crossings, screen-order
    flips, eyeline facing, and whether the lens
    field of view holds both axis subjects.
    Structural problems raise; contract
    violations are measured. Crossings, on-axis
    cameras, flips, eyeline mismatches and
    out-of-frame subjects block; focal jumps
    and near-axis cameras warn."""
    import hashlib as _hashlib
    import math as _math
    if not isinstance(title, str) or not title.strip():
        raise ValueError("axisline title required")
    duration = _num(duration_s,
                             "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("subjects", subjects),
                        ("axes", axes),
                        ("shots", shots),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > AXISLINE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    subject_rows, bad_subjects = [], []
    for item in subjects or []:
        if not isinstance(item, dict):
            raise ValueError("subject must be a dict")
        sid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        x = _num(item.get("x"), "subject x")
        y = _num(item.get("y"), "subject y")
        if not sid:
            bad_subjects.append(sid or "?")
        subject_rows.append({
            "id": sid, "label": label,
            "x": round(x, 6), "y": round(y, 6)})
    subject_by_id = {}
    for row in subject_rows:
        if row["id"] and row["id"] not in subject_by_id:
            subject_by_id[row["id"]] = row

    axis_rows, bad_axes = [], []
    unknown_subjects = []
    for item in axes or []:
        if not isinstance(item, dict):
            raise ValueError("axis must be a dict")
        aid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        a = str(item.get("a") or "").strip()
        b = str(item.get("b") or "").strip()
        bad = bool(not aid or not a or not b or a == b)
        pa, pb = subject_by_id.get(a), \
            subject_by_id.get(b)
        if a and pa is None:
            unknown_subjects.append(a)
        if b and pb is None:
            unknown_subjects.append(b)
        length = None
        if pa is not None and pb is not None:
            length = round(_math.hypot(
                pb["x"] - pa["x"],
                pb["y"] - pa["y"]), 6)
            if length <= 1e-9:
                bad = True
        if bad:
            bad_axes.append(aid or "?")
        axis_rows.append({
            "id": aid, "label": label, "a": a, "b": b,
            "length_m": length, "shots": 0,
            "established_side": None,
            "established_order": None})
    axis_by_id = {}
    for row in axis_rows:
        if row["id"] and row["id"] not in axis_by_id:
            axis_by_id[row["id"]] = row

    shot_rows, bad_shots, bad_screen = [], [], []
    unknown_axes = []
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("shot must be a dict")
        sid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        order = _num(item.get("order"),
                              "shot order")
        start = _num(item.get("start_s"),
                              "shot start_s")
        end = _num(item.get("end_s"),
                            "shot end_s")
        axis_id = str(item.get("axis") or "").strip()
        kind = str(item.get("kind") or "").strip() \
            .lower()
        focal = _num(item.get("focal_mm"),
                              "shot focal_mm")
        camera = item.get("camera")
        cam_x = cam_y = None
        if isinstance(camera, dict):
            cam_x = _num(camera.get("x"),
                                  "camera x")
            cam_y = _num(camera.get("y"),
                                  "camera y")
        screen_in = item.get("screen") or []
        if not isinstance(screen_in, (list, tuple)):
            raise ValueError("screen must be a list")
        screen_rows = []
        for entry in screen_in:
            if not isinstance(entry, dict):
                raise ValueError(
                    "screen entry must be a dict")
            who = str(entry.get("subject")
                      or "").strip()
            screen_x = _num(
                entry.get("screen_x"), "screen_x")
            facing = str(entry.get("facing")
                         or "").strip().lower()
            eyeline = entry.get("eyeline_to")
            eyeline = str(eyeline).strip() \
                if eyeline else None
            bad_entry = bool(
                not who or facing
                not in AXISLINE_FACINGS
                or screen_x < -1.0 or screen_x > 1.0
                or eyeline == who)
            if who and who not in subject_by_id:
                unknown_subjects.append(who)
            if eyeline and eyeline \
                    not in subject_by_id:
                unknown_subjects.append(eyeline)
            if bad_entry:
                bad_screen.append(
                    "%s:%s" % (sid or "?", who or "?"))
            screen_rows.append({
                "subject": who,
                "screen_x": round(screen_x, 6),
                "facing": facing,
                "eyeline_to": eyeline})
        bad = bool(not sid or kind not in AXISLINE_KINDS
                   or end <= start or start < 0
                   or focal <= 0 or cam_x is None
                   or not axis_id)
        if axis_id and axis_id not in axis_by_id:
            unknown_axes.append(axis_id)
        if bad:
            bad_shots.append(sid or "?")
        fov = None
        if focal > 0:
            fov = round(2.0 * _math.degrees(
                _math.atan(AXISLINE_SENSOR_MM
                           / 2.0 / focal)), 6)
        shot_rows.append({
            "id": sid, "label": label, "order": order,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "axis": axis_id, "kind": kind,
            "camera": {"x": round(cam_x, 6)
                       if cam_x is not None else None,
                       "y": round(cam_y, 6)
                       if cam_y is not None else None},
            "focal_mm": round(focal, 6),
            "fov_deg": fov, "screen": screen_rows,
            "side": None, "axis_distance_m": None,
            "screen_order": None,
            "out_of_frame": []})
    ordered = sorted(shot_rows,
                     key=lambda r: (r["order"],
                                    r["start_s"],
                                    r["id"]))

    crossings, on_axis_blocks, screen_flips = [], [], []
    eyeline_mismatch, out_of_frame = [], []
    near_axis, resets, neutral_shots = [], [], []
    established = {}
    for row in ordered:
        axis = axis_by_id.get(row["axis"])
        if axis is not None:
            axis["shots"] += 1
        screen_by_subject = {
            e["subject"]: e for e in row["screen"]}
        for entry in row["screen"]:
            target = screen_by_subject.get(
                entry["eyeline_to"] or "")
            if target is None:
                continue
            if target["screen_x"] \
                    < entry["screen_x"] - 1e-9:
                wanted = "left"
            elif target["screen_x"] \
                    > entry["screen_x"] + 1e-9:
                wanted = "right"
            else:
                wanted = "neutral"
            if entry["facing"] != wanted:
                eyeline_mismatch.append(
                    "%s:%s faces %s, partner %s"
                    % (row["id"], entry["subject"],
                       entry["facing"], wanted))
        if axis is None or row["camera"]["x"] is None:
            continue
        pa = subject_by_id.get(axis["a"])
        pb = subject_by_id.get(axis["b"])
        if pa is None or pb is None \
                or not axis["length_m"]:
            continue
        vx, vy = pb["x"] - pa["x"], pb["y"] - pa["y"]
        cx = row["camera"]["x"] - pa["x"]
        cy = row["camera"]["y"] - pa["y"]
        cross = vx * cy - vy * cx
        distance = abs(cross) / axis["length_m"]
        row["axis_distance_m"] = round(distance, 6)
        on_axis = distance < AXISLINE_ON_AXIS_M
        side = 0 if on_axis else (1 if cross > 0
                                  else -1)
        row["side"] = side
        ea = screen_by_subject.get(axis["a"])
        eb = screen_by_subject.get(axis["b"])
        order_now = None
        if ea is not None and eb is not None:
            if ea["screen_x"] < eb["screen_x"] - 1e-9:
                order_now = "a-left"
            elif ea["screen_x"] \
                    > eb["screen_x"] + 1e-9:
                order_now = "b-left"
            else:
                order_now = "same"
        row["screen_order"] = order_now
        state = established.setdefault(
            axis["id"], {"side": None, "order": None})
        if row["kind"] == "neutral":
            neutral_shots.append(row["id"])
            state["side"] = None
            state["order"] = None
        elif row["kind"] == "reset":
            resets.append(row["id"])
            state["side"] = side or None
            state["order"] = order_now \
                if order_now != "same" else None
        elif on_axis:
            on_axis_blocks.append(row["id"])
            state["side"] = None
            state["order"] = None
        else:
            if state["side"] is not None \
                    and side != state["side"]:
                crossings.append(
                    "%s:%s side %+d, established %+d"
                    % (row["id"], axis["id"], side,
                       state["side"]))
            elif state["side"] is None:
                state["side"] = side
            if order_now in ("a-left", "b-left"):
                if state["order"] is not None \
                        and order_now != state["order"]:
                    screen_flips.append(
                        "%s:%s %s, established %s"
                        % (row["id"], axis["id"],
                           order_now, state["order"]))
                elif state["order"] is None:
                    state["order"] = order_now
        if not on_axis and distance \
                < AXISLINE_NEAR_AXIS_M:
            near_axis.append(
                "%s:%.2fm" % (row["id"], distance))
        mid_x = (pa["x"] + pb["x"]) / 2.0
        mid_y = (pa["y"] + pb["y"]) / 2.0
        hx = mid_x - row["camera"]["x"]
        hy = mid_y - row["camera"]["y"]
        if row["fov_deg"] is not None and (
                hx or hy):
            heading = _math.atan2(hy, hx)
            for who, point in ((axis["a"], pa),
                               (axis["b"], pb)):
                bearing = _math.atan2(
                    point["y"] - row["camera"]["y"],
                    point["x"] - row["camera"]["x"])
                diff = abs((bearing - heading
                            + _math.pi)
                           % (2.0 * _math.pi)
                           - _math.pi)
                if _math.degrees(diff) \
                        > row["fov_deg"] / 2.0 + 1e-9:
                    row["out_of_frame"].append(who)
                    out_of_frame.append(
                        "%s:%s %.1fdeg of %.1fdeg half-fov"
                        % (row["id"], who,
                           _math.degrees(diff),
                           row["fov_deg"] / 2.0))
    for axis in axis_rows:
        state = established.get(axis["id"]) or {}
        axis["established_side"] = state.get("side")
        axis["established_order"] = state.get("order")

    focal_jumps = []
    for prev, cur in zip(ordered, ordered[1:]):
        if prev["focal_mm"] > 0 \
                and cur["focal_mm"] > 0:
            ratio = max(prev["focal_mm"],
                        cur["focal_mm"]) / min(
                            prev["focal_mm"],
                            cur["focal_mm"])
            if ratio > 2.0:
                focal_jumps.append(
                    "%s>%s %.0fmm>%.0fmm"
                    % (prev["id"], cur["id"],
                       prev["focal_mm"],
                       cur["focal_mm"]))
    gaps, overlaps = [], []
    by_time = sorted(shot_rows,
                     key=lambda r: (r["start_s"],
                                    r["id"]))
    for prev, cur in zip(by_time, by_time[1:]):
        if cur["start_s"] > prev["end_s"] + 1e-9:
            gaps.append("%s>%s" % (prev["id"],
                                   cur["id"]))
        if cur["start_s"] < prev["end_s"] - 1e-9:
            overlaps.append("%s>%s" % (prev["id"],
                                       cur["id"]))

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                              "caption start_s")
        end = _num(item.get("end_s"),
                            "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(item.get("text") or "").strip()
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((start, end))
        if wps > 4.0:
            fast_captions.append(text[:24])
    for row in shot_rows:
        if row["start_s"] < 0 or row["end_s"] \
                > duration + 1e-9:
            timeline_outside.append(row["id"] or "?")

    def _union(spans):
        covered, cur = 0.0, None
        for start, end in sorted(spans):
            start = max(0.0, start)
            end = min(duration, end)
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
        return covered

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items()
                      if v > 1)

    def _mix(rows, key):
        out = {}
        for row in rows:
            if row[key]:
                out[row[key]] = out.get(row[key], 0) + 1
        return dict(sorted(out.items()))

    labels_by_text = {}
    for row in shot_rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    timeline_coverage = round(_union(
        [(r["start_s"], r["end_s"])
         for r in shot_rows]) / duration, 6)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "subjects": subject_rows,
        "axes": axis_rows,
        "shots": shot_rows,
        "captions": caption_rows,
        "stats": {
            "subjects": len(subject_rows),
            "axes": len(axis_rows),
            "shots": len(shot_rows),
            "kind_mix": _mix(shot_rows, "kind"),
            "crossings": crossings,
            "crossing_count": len(crossings),
            "on_axis_blocks": on_axis_blocks,
            "screen_flips": screen_flips,
            "eyeline_mismatch": eyeline_mismatch,
            "out_of_frame": out_of_frame,
            "near_axis": near_axis,
            "focal_jumps": focal_jumps,
            "resets": resets,
            "neutral_shots": neutral_shots,
            "established": {
                k: dict(v) for k, v in sorted(
                    established.items())},
            "timeline_coverage": timeline_coverage,
            "gaps": gaps,
            "overlaps": overlaps,
            "ship_ready": bool(
                shot_rows and not crossings
                and not on_axis_blocks
                and not screen_flips
                and not eyeline_mismatch
                and not out_of_frame
                and not unknown_subjects
                and not unknown_axes
                and not bad_subjects and not bad_axes
                and not bad_shots and not bad_screen
                and not timeline_outside),
            "unknown_subjects": sorted(
                set(unknown_subjects)),
            "unknown_axes": sorted(set(unknown_axes)),
            "bad_subjects": sorted(set(bad_subjects)),
            "bad_axes": sorted(set(bad_axes)),
            "bad_shots": sorted(set(bad_shots)),
            "bad_screen": sorted(set(bad_screen)),
            "duplicate_subjects": _dups(
                [r["id"] for r in subject_rows]),
            "duplicate_axes": _dups(
                [r["id"] for r in axis_rows]),
            "duplicate_shots": _dups(
                [r["id"] for r in shot_rows]),
            "duplicate_orders": _dups(
                [str(r["order"]) for r in shot_rows]),
            "shots_without_screen": [
                r["id"] for r in shot_rows
                if not r["screen"]],
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": (
                [r["id"] for r in subject_rows
                 if not r["label"]]
                + [r["id"] for r in axis_rows
                   if not r["label"]]
                + [r["id"] for r in shot_rows
                   if not r["label"]]),
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_subjects": not subject_rows,
            "no_axes": not axis_rows,
            "no_shots": not shot_rows}}
    import json as _json
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def axisline_at(title, subjects, axes, shots,
                duration_s, shot_id, **kwargs):
    """Shot row + its axis and subjects (or the
    continuity summary); unknown shot refused."""
    req = axisline_compile(
        title, subjects, axes, shots, duration_s,
        **kwargs)
    wanted = str(shot_id or "").strip()
    if wanted.lower() == "summary":
        st = req["stats"]
        return {"summary": {
            "established": st["established"],
            "crossings": st["crossings"],
            "screen_flips": st["screen_flips"],
            "eyeline_mismatch":
                st["eyeline_mismatch"],
            "out_of_frame": st["out_of_frame"],
            "resets": st["resets"],
            "neutral_shots": st["neutral_shots"],
            "ship_ready": st["ship_ready"]},
            "shot_count": st["shots"],
            "axis_count": st["axes"]}
    for row in req["shots"]:
        if row["id"] == wanted:
            axis = next(
                (dict(a) for a in req["axes"]
                 if a["id"] == row["axis"]), None)
            return {"shot": dict(row), "axis": axis,
                    "subjects": [
                        dict(s)
                        for s in req["subjects"]]}
    raise ValueError("unknown shot %r" % (shot_id,))


def axisline_export_json_text(
        title, subjects, axes, shots, duration_s,
        **kwargs):
    """Axis continuity export as JSON text, one
    row per shot plus established sides."""
    import json as _json
    req = axisline_compile(
        title, subjects, axes, shots, duration_s,
        **kwargs)
    st = req["stats"]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "subjects": st["subjects"],
               "axes": st["axes"],
               "shots": st["shots"],
               "crossings": st["crossing_count"],
               "screen_flips": len(st["screen_flips"]),
               "eyeline_mismatch":
                   len(st["eyeline_mismatch"]),
               "out_of_frame": len(st["out_of_frame"]),
               "resets": len(st["resets"]),
               "neutral_shots":
                   len(st["neutral_shots"]),
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "established": st["established"],
               "axis_rows": req["axes"],
               "shot_rows": req["shots"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def axisline_export_csv_text(
        title, subjects, axes, shots, duration_s,
        **kwargs):
    """One row per shot as CSV, plus a totals
    row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(axisline_export_json_text(
        title, subjects, axes, shots, duration_s,
        **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["shot", "kind", "axis", "side",
                     "screen_order", "focal_mm",
                     "fov_deg", "axis_distance_m"])
    for row in payload["shot_rows"]:
        writer.writerow(
            [row["id"], row["kind"], row["axis"],
             row["side"], row["screen_order"],
             row["focal_mm"], row["fov_deg"],
             row["axis_distance_m"]])
    writer.writerow(
        ["total", payload["shots"],
         payload["axes"], payload["crossings"],
         payload["screen_flips"],
         payload["eyeline_mismatch"],
         payload["out_of_frame"],
         payload["ship_ready"]])
    return buffer.getvalue()


def axisline_chapters_text(
        title, subjects, axes, shots, duration_s,
        **kwargs):
    """Shot lines in board order with side and
    screen order, plus a totals line."""
    req = axisline_compile(
        title, subjects, axes, shots, duration_s,
        **kwargs)
    rows = []
    for row in sorted(req["shots"],
                      key=lambda r: r["order"]):
        rows.append(
            "shot %.3f %s %s axis %s side %s "
            "order %s focal %.0fmm %s"
            % (row["start_s"], row["id"],
               row["kind"], row["axis"],
               row["side"], row["screen_order"],
               row["focal_mm"], row["label"]))
    st = req["stats"]
    rows.append(
        "shots %d axes %d crossings %d flips %d "
        "eyeline %d out-of-frame %d captions %.0f%%"
        % (st["shots"], st["axes"],
           st["crossing_count"],
           len(st["screen_flips"]),
           len(st["eyeline_mismatch"]),
           len(st["out_of_frame"]),
           100 * st["caption_coverage"]))
    return "\n".join(rows) + "\n"


def axisline_manifest_text(
        title, subjects, axes, shots, duration_s,
        **kwargs):
    """Axis manifest with established side per
    axis and every shot's geometry."""
    req = axisline_compile(
        title, subjects, axes, shots, duration_s,
        **kwargs)
    st = req["stats"]
    rows = ["# axisline %s %.3fs %d shots %d axes "
            "crossings %d ship %s captions %.0f%% "
            "sha %s"
            % (req["title"], req["duration_s"],
               st["shots"], st["axes"],
               st["crossing_count"], st["ship_ready"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for axis in req["axes"]:
        rows.append(
            "axis %s %s>%s length %sm shots %d "
            "side %s order %s %s"
            % (axis["id"], axis["a"], axis["b"],
               axis["length_m"], axis["shots"],
               axis["established_side"],
               axis["established_order"],
               axis["label"]))
    for row in req["shots"]:
        rows.append(
            "shot %s order %s %.3f-%.3f %s axis %s "
            "camera %.2f,%.2f focal %.0fmm side %s "
            "screen %s distance %sm %s"
            % (row["id"], row["order"],
               row["start_s"], row["end_s"],
               row["kind"], row["axis"],
               row["camera"]["x"] or 0.0,
               row["camera"]["y"] or 0.0,
               row["focal_mm"], row["side"],
               row["screen_order"],
               row["axis_distance_m"], row["label"]))
    rows.append(
        "crossings %s flips %s eyeline %s "
        "out-of-frame %s resets %s neutral %s"
        % (st["crossings"] or "none",
           st["screen_flips"] or "none",
           st["eyeline_mismatch"] or "none",
           st["out_of_frame"] or "none",
           st["resets"] or "none",
           st["neutral_shots"] or "none"))
    return "\n".join(rows) + "\n"


def axisline_png_bytes(
        title, subjects, axes, shots, duration_s,
        **kwargs):
    """Top-down stage plan: subjects, axes and
    numbered camera positions per shot."""
    import io as _io
    from PIL import Image, ImageDraw
    req = axisline_compile(
        title, subjects, axes, shots, duration_s,
        **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "axisline %s: %d shots %d axes "
              "crossings %d ship %s"
              % (req["title"], st["shots"],
                 st["axes"], st["crossing_count"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    points = [(s["x"], s["y"])
              for s in req["subjects"]]
    points += [(r["camera"]["x"], r["camera"]["y"])
               for r in req["shots"]
               if r["camera"]["x"] is not None]
    if points:
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        span_x = max(max(xs) - min(xs), 1.0)
        span_y = max(max(ys) - min(ys), 1.0)
        scale = min(460.0 / span_x, 380.0 / span_y)

        def _map(x, y):
            return (60 + (x - min(xs)) * scale,
                    470 - (y - min(ys)) * scale)

        by_id = {s["id"]: s for s in req["subjects"]}
        for axis in req["axes"]:
            pa, pb = by_id.get(axis["a"]), \
                by_id.get(axis["b"])
            if pa and pb:
                draw.line([_map(pa["x"], pa["y"]),
                           _map(pb["x"], pb["y"])],
                          fill=(233, 196, 106), width=3)
        for subj in req["subjects"]:
            x, y = _map(subj["x"], subj["y"])
            draw.ellipse([x - 12, y - 12, x + 12,
                          y + 12],
                         fill=(53, 165, 140))
            draw.text((x - 12, y - 30),
                      subj["id"][:14],
                      fill=(240, 240, 245))
        palette = {"coverage": (120, 170, 240),
                   "neutral": (233, 196, 106),
                   "reset": (180, 240, 200),
                   "insert": (200, 160, 240)}
        seen_cams = {}
        for index, row in enumerate(
                sorted(req["shots"],
                       key=lambda r: r["order"])[:9]):
            if row["camera"]["x"] is None:
                continue
            key = (row["camera"]["x"],
                   row["camera"]["y"])
            dup = seen_cams.get(key, 0)
            seen_cams[key] = dup + 1
            x, y = _map(row["camera"]["x"],
                        row["camera"]["y"])
            x += dup * 22
            fill = palette.get(row["kind"],
                               (160, 160, 175))
            draw.rectangle([x - 9, y - 9, x + 9,
                            y + 9], fill=fill)
            draw.text((x - 4, y - 6), str(index + 1),
                      fill=(24, 24, 32))
    y = 70
    for row in sorted(req["shots"],
                      key=lambda r: r["order"])[:9]:
        draw.text((580, y),
                  "%s %s side %s %s %.0fmm"
                  % (row["id"][:18], row["kind"],
                     row["side"],
                     row["screen_order"],
                     row["focal_mm"]),
                  fill=(220, 220, 232))
        y += 34
    notes = [
        "flips %d eyeline %d out-of-frame %d "
        "captions %.0f%%"
        % (len(st["screen_flips"]),
           len(st["eyeline_mismatch"]),
           len(st["out_of_frame"]),
           100 * st["caption_coverage"]),
        "axisline sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def axisline_svg_text(
        title, subjects, axes, shots, duration_s,
        **kwargs):
    """Shot blocks with camera side as SVG."""
    req = axisline_compile(
        title, subjects, axes, shots, duration_s,
        **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    rows = sorted(req["shots"],
                  key=lambda r: r["order"])[:7]
    col_w = 1000 // max(1, len(rows))
    fills = {"coverage": "#78aaf0",
             "neutral": "#e9c46a",
             "reset": "#b4f0c8",
             "insert": "#c8a0f0"}
    for index, row in enumerate(rows):
        x = 50 + index * col_w
        out.append(
            '<rect id="shot-%s" x="%d" y="80" '
            'width="%d" height="140" fill="%s"/>'
            % (row["id"], x, col_w - 12,
               fills.get(row["kind"], "#5a5a69")))
        out.append(
            '<text x="%d" y="244" fill="#f0f0f5" '
            'font-size="12">%s side %s</text>'
            % (x + 4, row["id"], row["side"]))
        out.append(
            '<text x="%d" y="262" fill="#a0a0af" '
            'font-size="11">%s %s</text>'
            % (x + 4, row["kind"],
               row["screen_order"]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">axisline %s: %d shots, '
        '%d axes, crossings %d</text>'
        % (req["title"], req["stats"]["shots"],
           req["stats"]["axes"],
           req["stats"]["crossing_count"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("axisline-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("axisline-licence", "error",
            "licence %r is not contract-only "
            "(AI Movie Studio 2, AGPL-3.0 per "
            "comfyui-wiki listing 2026-09-07; "
            "copyleft, contract-only, host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = axisline_compile(
            d.get("title"), d.get("subjects"),
            d.get("axes"), d.get("shots"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("axisline-invalid-input", "error",
            str(exc),
            "declare subjects/axes/shots the "
            "compiler can hold",
            "shots")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"shots": st["shots"],
                 "axes": st["axes"],
                 "crossings": st["crossing_count"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_subjects"] or st["no_axes"] \
                or st["no_shots"]:
            add("axisline-empty", "error",
                "no subjects, axes or shots declared",
                "declare the blocking and its shots",
                "shots")
        if st["duplicate_subjects"] \
                or st["duplicate_axes"] \
                or st["duplicate_shots"] \
                or st["duplicate_orders"]:
            add("axisline-duplicate-id", "error",
                "duplicate subject/axis/shot/order "
                "%s %s %s %s"
                % (st["duplicate_subjects"],
                   st["duplicate_axes"],
                   st["duplicate_shots"],
                   st["duplicate_orders"]),
                "one id and order per subject, "
                "axis and shot",
                "shots")
        if st["bad_subjects"] or st["bad_axes"] \
                or st["bad_shots"] \
                or st["bad_screen"]:
            add("axisline-bad-input", "error",
                "bad subject/axis/shot/screen "
                "%s %s %s %s"
                % (st["bad_subjects"], st["bad_axes"],
                   st["bad_shots"], st["bad_screen"]),
                "kinds, cameras, focals and screen "
                "entries inside their ranges",
                "shots")
        if st["unknown_subjects"] \
                or st["unknown_axes"]:
            add("axisline-unknown-ref", "error",
                "unknown subject(s) %s axis(es) %s"
                % (st["unknown_subjects"],
                   st["unknown_axes"]),
                "reference declared subjects and "
                "axes only",
                "axis")
        if st["crossings"]:
            add("axisline-crossing", "error",
                "camera crossed the axis without "
                "a neutral or reset shot: %s"
                % (st["crossings"],),
                "stay on the established side, or "
                "re-establish with a neutral or "
                "reset shot",
                "crossing")
        if st["on_axis_blocks"]:
            add("axisline-on-axis", "error",
                "camera on the axis in non-neutral "
                "shot(s) %s" % (st["on_axis_blocks"],),
                "move off the axis or declare the "
                "shot neutral",
                "crossing")
        if st["screen_flips"]:
            add("axisline-screen-flip", "error",
                "screen order flipped: %s"
                % (st["screen_flips"],),
                "hold the established screen "
                "order, or re-establish it",
                "screen")
        if st["eyeline_mismatch"]:
            add("axisline-eyeline", "error",
                "eyeline facing mismatch: %s"
                % (st["eyeline_mismatch"],),
                "face toward the partner's screen "
                "side",
                "eyeline")
        if st["out_of_frame"]:
            add("axisline-out-of-frame", "error",
                "axis subject outside the lens "
                "field of view: %s"
                % (st["out_of_frame"],),
                "widen the lens or move the camera "
                "so both subjects fit",
                "lens")
        if st["timeline_outside"]:
            add("axisline-timeline-outside",
                "error",
                "shot/caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the shots inside the duration",
                "captioned")
        if st["caption_coverage"] < 0.5:
            add("axisline-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("axisline-unlabelled", "warning",
                "unlabelled subject/axis/shot(s) %s"
                % (st["unlabelled"],),
                "label every subject, axis and shot",
                "shots")
        if st["focal_jumps"]:
            add("axisline-focal-jump", "warning",
                "focal jump over 2x: %s"
                % (st["focal_jumps"],),
                "step the lens instead of jumping",
                "lens")
        if st["near_axis"]:
            add("axisline-near-axis", "warning",
                "camera within 0.5m of the axis: %s"
                % (st["near_axis"],),
                "give the axis clear clearance",
                "crossing")
        if st["gaps"] or st["overlaps"]:
            add("axisline-timeline-gap", "warning",
                "shot gaps %s overlaps %s"
                % (st["gaps"], st["overlaps"]),
                "tile the shots or declare the gap",
                "captioned")
        if st["shots_without_screen"]:
            add("axisline-no-screen", "warning",
                "shot(s) without screen entries %s"
                % (st["shots_without_screen"],),
                "declare where each subject sits "
                "on screen",
                "screen")
        if st["duplicate_label_text"]:
            add("axisline-duplicate-label",
                "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per shot", "shots")
        if st["fast_captions"]:
            add("axisline-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("axisline-rendered-mismatch",
                    "error",
                    "rendered axisline compile "
                    "differs from axisline_compile "
                    "output",
                    "ship axisline_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in AXISLINE_STATUSES:
        add("axisline-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("axisline-output-failed", "error",
            "axisline marked failed",
            "recompile the blocking; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'axisline', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'axisline',
        ('board', 'licence', 'title', 'subjects',
         'axes', 'shots', 'duration_s'),
        _compile_kwargs)


def axisline_plan(d):
    """Plan the axisline gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "subjects",
    "axes", "shots", "duration_s", "captions",
    "rendered": <axisline_compile output>,
    "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND
    verification."""
    return _gate_plan("axisline",
                      _normalise,
                      _evaluate, d)


def axisline_check(plan):
    """Validate a :func:`axisline_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("axisline", "a",
                       _evaluate,
                       axisline_coverage, plan)


def axisline_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(axisline_check,
                        axisline_text, plan)


def axisline_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("axisline",
                      axisline_check, plan)


def axisline_coverage():
    """The seven axisline guarantees, all
    enforced, plus honest pipeline coverage: the
    Pen compiles the declared blocking itself
    (camera side per axis, unreset crossings,
    screen-order flips, eyeline facing, lens
    field of view against subject bearings,
    caption coverage); the AI Movie Studio 2
    host (AGPL-3.0 per listing, contract only),
    3D staging, rendering and host file write
    stay outside."""
    return _gate_coverage(
        AXISLINE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('axis', 'covered',
          'subjects, axes, shots in metres'),
         ('crossing', 'covered',
          'side sign, unreset crossing blocks'),
         ('screen', 'covered',
          'screen order held or re-established'),
         ('eyeline', 'covered',
          'facing matches partner screen side'),
         ('lens', 'covered',
          'fov holds both axis subjects'),
         ('captioned', 'covered',
          'coverage, reading speed, renders')])

def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    subjects, axes, shots, duration_s} فيُجمَّع
    هنا (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "axisline needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("subjects") is None \
                or bundle.get("axes") is None \
                or bundle.get("shots") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "axisline needs rendered, or "
                "title+subjects+axes+shots+"
                "duration_s")
        bundle["rendered"] = axisline_compile(
            bundle["title"], bundle["subjects"],
            bundle["axes"], bundle["shots"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = axisline_report(axisline_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة خط المحور وقاعدة 180 درجة: حجب "
        "معلن بالمتر بأشخاص ومحاور ولقطات بموضع "
        "كاميرا وبعد بؤري يُجمَّع إلى جانب كاميرا "
        "بإشارة حاصل الضرب الاتجاهي وعبور بلا "
        "محايدة أو إعادة تأسيس يحظر وكاميرا على "
        "المحور تحظر وترتيب شاشة لا ينقلب وخطوط "
        "نظر تطابق الشريك وعدسة تحوي طرفي المحور، "
        "وورقة لقطات PNG ومخطط SVG وفصول وبيان "
        "وتصدير JSON وCSV قبل الشحن "
        "(axisline 180 degree rule axis crossing "
        "screen direction eyeline neutral reset "
        "on-axis camera side focal field of view "
        "blocking continuity auditable)",
        "board{name}, licence, title, subjects, "
        "axes, shots, duration_s, captions?, "
        "rendered? | title+subjects+axes+shots+"
        "duration_s, accepted?"),
}
