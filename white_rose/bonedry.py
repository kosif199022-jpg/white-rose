"""بوابة الهيكل العظمي والتحريك الإجرائي
(film.bonedry).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``bonedry`` في القلم الحي (run138): هيكل
معلن (عظام بأب وطول وزاوية راحة وحدود مفصل،
سلاسل IK بهدف وتسامح، مقاطع إجرائية بمفاتيح
مخففة ومحركات sway/bob، نوافذ تماس قدم) يُجمَّع
هنا محليًا إلى مواضع مفاصل وأطراف لكل إطار
بحركية أمامية حتمية عند fps المعلن، مع قياس
انتهاك حدود المفاصل والسرعات الزاوية ووصول
سلاسل IK وخطأ الطرف المؤثر وانزلاق القدم
المثبتة وتغطية التعليقات. نموذج
wrong-nebula/bonedry مدروس منها (MIT حسب القائمة
فقط، رخصة غير موثقة كما دوّن القلم؛ المضيف نفسه
غير مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ،
ولا يُدّعى أن مضيف تجهيز (rigging) أو إكساء
(skinning) حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـbonedry في الوردة):
``film.vecavatar`` يحلّ محاور أجزاء أفاتار عبر
سلسلة آباء بلا أطوال عظام ولا حدود ولا IK؛
``film.spookygroup`` يجمّع تحويلات sway/bob
إجرائية لأجزاء سائبة بلا هيكل؛
``film.poseguide`` يقيس وضعية ثابتة واحدة؛
``rig.*`` يحلّ هياكل حركية في عزلة. لا شيء
قبلها جمّع هيكلًا معلنًا (أب/طول/راحة/حدود)
ومقاطع مفتاحية وإجرائية إلى مواضع مفاصل لكل
إطار مع فحوص حدود وIK وتماس قدم.

- :func:`bonedry_compile` تجميع الهيكل والحركية.
- :func:`bonedry_at` الوضعية المستوفاة عند زمن.
- :func:`bonedry_png_bytes` ورقة هيكل PNG.
- :func:`bonedry_svg_text` وضعيات هيكل SVG.
- :func:`bonedry_chapters_text` فصول المقاطع.
- :func:`bonedry_manifest_text` بيان التجميع.
- البوابة ``bonedry_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, bones, chains, clips, duration_s,
  captions, fps, root, contacts, ground_y,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف wrong-nebula/bonedry (MIT حسب
القائمة فقط، رخصة غير موثقة، عقد فقط) والإكساء
والتصيير وكتابة ملفات المضيف يبقون خارجًا؛
البوابة تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.bonedry"

BONEDRY_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(wrong-nebula/bonedry MIT per listing only, "
     "licence unverified; host stays outside, no code "
     "copied)"),
    ("skeleton", "every bone has one id, a label, a "
     "known parent (or root), positive length, a rest "
     "angle and sane joint limits; no parent cycles"),
    ("clips", "every procedural clip keys known bones "
     "with eased keyframes and sway/bob drivers inside "
     "the timeline; no two clips fight over one bone"),
    ("kinematics", "forward kinematics compiles "
     "deterministic per-frame joint and tip positions "
     "at the declared fps; joint-limit violations and "
     "angular speeds are measured"),
    ("chains", "every IK chain is a parent-linked bone "
     "sequence whose target stays within reach; "
     "end-effector error is measured per frame"),
    ("contacts", "declared contact windows measure "
     "foot-tip slide; a planted foot that slides "
     "blocks, a floating contact warns"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half block; "
     "sheet, SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
BONEDRY_STATUSES = ("completed", "failed")
BONEDRY_MAX_ITEMS = 65536
BONEDRY_EASES = ("linear", "smooth", "in", "out", "step")
BONEDRY_DRIVERS = ("sway", "bob")
BONEDRY_FAST_DEG_S = 360.0
BONEDRY_SLIDE_MPS = 0.08
BONEDRY_IK_TOL = 0.05

_PALETTE_RGB = [(176, 48, 64), (62, 155, 79),
                (242, 194, 48), (150, 110, 200),
                (135, 206, 235), (244, 234, 216),
                (240, 140, 60), (120, 220, 180)]
_PALETTE_HEX = ["#b03040", "#3e9b4f", "#f2c230",
                "#966ec8", "#87ceeb", "#f4ead8",
                "#f08c3c", "#78dcb4"]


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


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > BONEDRY_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _vec2(value, what, message):
    if not isinstance(value, (list, tuple)) \
            or len(value) != 2:
        raise ValueError(message)
    return [round(_num(value[0], what + " x"), 6),
            round(_num(value[1], what + " y"), 6)]


def _label(item):
    return str(item.get("label") or "").strip()


def _bone_rows(bones):
    rows = []
    for index, item in enumerate(bones or []):
        if not isinstance(item, dict):
            raise ValueError("bone must be a dict")
        bid = str(item.get("id") or "").strip()
        if not bid:
            raise ValueError("bone needs id")
        limits = item.get("limits")
        if limits is None:
            lo, hi = -180.0, 180.0
        elif isinstance(limits, (list, tuple)) \
                and len(limits) == 2:
            lo = _num(limits[0], "limit min")
            hi = _num(limits[1], "limit max")
        else:
            raise ValueError("limits must be [min, max]")
        rows.append({
            "index": index, "id": bid,
            "label": _label(item),
            "parent": (str(item.get("parent")).strip()
                       if item.get("parent") else None),
            "length": round(_num(
                item.get("length"), "bone length"), 6),
            "rest_angle": round(_num(
                item.get("rest_angle", 0.0),
                "rest_angle"), 6),
            "limits": [round(lo, 6), round(hi, 6)]})
    return rows


def _skeleton_shape(rows):
    """First row per id, unknown parents, bad bones,
    roots, parent cycles and parent-first order."""
    by_id = {}
    for row in rows:
        by_id.setdefault(row["id"], row)
    unknown = sorted(
        {r["parent"] for r in rows
         if r["parent"] and r["parent"] not in by_id})
    bad = [r["id"] for r in rows
           if r["length"] <= 0
           or r["limits"][0] > r["limits"][1]]
    roots = [r["id"] for r in rows if not r["parent"]]
    cyclic = []
    depth_of = {}
    for row in rows:
        seen, cur, depth = set(), row["id"], 0
        while cur and cur in by_id and cur not in seen:
            seen.add(cur)
            cur = by_id[cur]["parent"]
            depth += 1
        if cur and cur in seen:
            cyclic.append(row["id"])
        depth_of[row["id"]] = depth
    order = sorted(by_id,
                   key=lambda b: (depth_of.get(b, 0),
                                  by_id[b]["index"]))
    return by_id, unknown, bad, roots, cyclic, order


def _chain_rows(chains, by_id):
    rows, unknown_refs, bad, chained = [], [], [], set()
    for index, item in enumerate(chains or []):
        if not isinstance(item, dict):
            raise ValueError("chain must be a dict")
        cid = str(item.get("id") or "").strip()
        if not cid:
            raise ValueError("chain needs id")
        members = [str(m or "").strip()
                   for m in item.get("bones") or []]
        target = _vec2(item.get("target"), "target",
                       "chain target must be [x, y]")
        tol = round(_num(item.get("tolerance",
                                  BONEDRY_IK_TOL),
                         "tolerance"), 6)
        for member in members:
            chained.add(member)
            if member not in by_id:
                unknown_refs.append(
                    "%s:bone:%s" % (cid, member))
        linked = bool(members) and all(
            m in by_id for m in members) and all(
            by_id[members[i]]["parent"] == members[i - 1]
            for i in range(1, len(members)))
        if not linked or tol < 0:
            bad.append(cid)
        rows.append({
            "index": index, "id": cid,
            "label": _label(item),
            "bones": members, "target": target,
            "tolerance": tol,
            "reach": round(sum(
                by_id[m]["length"]
                for m in members if m in by_id), 6)})
    return rows, unknown_refs, bad, chained


def _key_row(key):
    if isinstance(key, dict):
        kt = key.get("t", key.get("time_s"))
        angle = key.get("angle")
        ease = str(key.get("ease")
                   or "linear").strip().lower()
    elif isinstance(key, (list, tuple)) and len(key) >= 2:
        kt, angle = key[0], key[1]
        ease = str(key[2] if len(key) > 2
                   else "linear").strip().lower()
    else:
        raise ValueError("key must be dict/list")
    return kt, angle, ease


def _clip_rows(clips, by_id, unknown_refs):
    rows, keyed, driven = [], set(), set()
    invalid, conflicts = [], []
    spans_by_bone = {}
    for index, item in enumerate(clips or []):
        if not isinstance(item, dict):
            raise ValueError("clip must be a dict")
        cid = str(item.get("id") or "").strip()
        if not cid:
            raise ValueError("clip needs id")
        start = round(_num(
            item.get("start_s", item.get("start")),
            "clip start_s"), 6)
        end = round(_num(
            item.get("end_s", item.get("end")),
            "clip end_s"), 6)
        keys = {}
        raw_keys = item.get("keys") or {}
        if not isinstance(raw_keys, dict):
            raise ValueError("keys must be a dict")
        for bid in sorted(raw_keys):
            if bid not in by_id:
                unknown_refs.append(
                    "%s:key-bone:%s" % (cid, bid))
            else:
                keyed.add(bid)
            key_rows = []
            for key in raw_keys[bid] or []:
                kt, angle, ease = _key_row(key)
                if ease not in BONEDRY_EASES:
                    invalid.append(cid)
                    ease = "linear"
                key_rows.append({
                    "t": round(_num(kt, "key t"), 6),
                    "angle": round(_num(
                        angle, "key angle"), 6),
                    "ease": ease})
            key_rows.sort(key=lambda r: r["t"])
            if any(r["t"] < start - 1e-9
                   or r["t"] > end + 1e-9
                   for r in key_rows):
                invalid.append(cid)
            keys[bid] = key_rows
            for prev in spans_by_bone.get(bid, []):
                if start < prev[1] - 1e-9 \
                        and prev[0] < end - 1e-9:
                    conflicts.append(
                        "%s:%s+%s" % (bid, prev[2], cid))
            spans_by_bone.setdefault(bid, []).append(
                (start, end, cid))
        drivers = []
        for drv in item.get("drivers") or []:
            if not isinstance(drv, dict):
                raise ValueError("driver must be a dict")
            bid = str(drv.get("bone") or "").strip()
            kind = str(drv.get("kind")
                       or "sway").strip().lower()
            if bid not in by_id:
                unknown_refs.append(
                    "%s:driver-bone:%s" % (cid, bid))
            else:
                driven.add(bid)
            if kind not in BONEDRY_DRIVERS:
                invalid.append(cid)
            period = _num(drv.get("period_s", 1.0),
                          "period_s")
            if period <= 0:
                invalid.append(cid)
                period = 1.0
            drivers.append({
                "bone": bid, "kind": kind,
                "amplitude": round(_num(
                    drv.get("amplitude", 0.0),
                    "amplitude"), 6),
                "period_s": round(period, 6),
                "phase": round(_num(
                    drv.get("phase", 0.0), "phase"), 6)})
        if start < 0 or end <= start \
                or (not keys and not drivers):
            invalid.append(cid)
        rows.append({
            "index": index, "id": cid,
            "label": _label(item),
            "start_s": start, "end_s": end,
            "keys": keys, "drivers": drivers})
    rows.sort(key=lambda r: (r["start_s"], r["index"]))
    return rows, keyed, driven, invalid, conflicts


def _contact_rows(contacts, by_id, duration,
                  unknown_refs):
    rows, invalid = [], []
    for index, item in enumerate(contacts or []):
        if not isinstance(item, dict):
            raise ValueError("contact must be a dict")
        bid = str(item.get("bone") or "").strip()
        if bid not in by_id:
            unknown_refs.append("contact:bone:%s" % bid)
        start = round(_num(
            item.get("start_s", item.get("start")),
            "contact start_s"), 6)
        end = round(_num(
            item.get("end_s", item.get("end")),
            "contact end_s"), 6)
        if start < 0 or end <= start \
                or end > duration + 1e-9:
            invalid.append(bid or str(index))
        rows.append({
            "index": index, "bone": bid,
            "label": _label(item),
            "start_s": start, "end_s": end})
    return rows, invalid


def _ease(kind, u):
    if kind == "smooth":
        return u * u * (3.0 - 2.0 * u)
    if kind == "in":
        return u * u
    if kind == "out":
        return 1.0 - (1.0 - u) * (1.0 - u)
    if kind == "step":
        return 0.0 if u < 1.0 else 1.0
    return u


def _keyed_angle(rows, t):
    if t <= rows[0]["t"]:
        return rows[0]["angle"]
    if t >= rows[-1]["t"]:
        return rows[-1]["angle"]
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        if a["t"] <= t <= b["t"]:
            span = b["t"] - a["t"]
            u = (t - a["t"]) / span if span else 0.0
            return a["angle"] + _ease(a["ease"], u) * (
                b["angle"] - a["angle"])
    return 0.0


def _pose_angle(clip_rows, bid, t):
    """Keyed angle (later clips override at a shared
    boundary) plus sway/bob driver contributions."""
    angle = 0.0
    for clip in clip_rows:
        if not clip["start_s"] - 1e-9 <= t \
                <= clip["end_s"] + 1e-9:
            continue
        rows = clip["keys"].get(bid)
        if rows:
            angle = _keyed_angle(rows, t)
        for drv in clip["drivers"]:
            if drv["bone"] != bid:
                continue
            wave = 2.0 * math.pi * (
                (t - clip["start_s"]) / drv["period_s"]
                + drv["phase"])
            if drv["kind"] == "sway":
                angle += drv["amplitude"] * math.sin(wave)
            else:
                angle += drv["amplitude"] * (
                    0.5 - 0.5 * math.cos(wave))
    return angle


def _frames(by_id, order, clip_rows, duration, fps,
            root_pos):
    frames, violations, fast = [], [], []
    angle_range, prev_angles = {}, None
    for frame in range(int(round(duration * fps)) + 1):
        t = min(duration, frame / fps)
        angles, joints, tips, world = {}, {}, {}, {}
        for bid in order:
            row = by_id[bid]
            relative = row["rest_angle"] + _pose_angle(
                clip_rows, bid, t)
            angles[bid] = round(relative, 6)
            lo, hi = row["limits"]
            if relative < lo - 1e-9 \
                    or relative > hi + 1e-9:
                violations.append("%s@%.3f" % (bid, t))
            span = angle_range.setdefault(
                bid, [relative, relative])
            span[0] = min(span[0], relative)
            span[1] = max(span[1], relative)
            parent = row["parent"]
            if parent and parent in tips:
                joint, base = tips[parent], world[parent]
            else:
                joint, base = list(root_pos), 0.0
            world_angle = base + relative
            world[bid] = world_angle
            rad = math.radians(world_angle)
            tip = [joint[0] + row["length"] * math.cos(rad),
                   joint[1] + row["length"] * math.sin(rad)]
            joints[bid] = [round(v, 6) for v in joint]
            tips[bid] = [round(v, 6) for v in tip]
        if prev_angles is not None and fps:
            for bid in angles:
                speed = abs(angles[bid]
                            - prev_angles[bid]) * fps
                if speed > BONEDRY_FAST_DEG_S:
                    fast.append(bid)
        prev_angles = dict(angles)
        frames.append({
            "frame": frame, "t": round(t, 6),
            "angles": angles, "joints": joints,
            "tips": tips,
            "world_angles": {k: round(v, 6)
                             for k, v in world.items()}})
    return frames, violations, fast, angle_range


def _chain_stats(chain_rows, by_id, frames):
    stats, unreachable, ik_error = [], [], []
    for chain in chain_rows:
        members = [m for m in chain["bones"]
                   if m in by_id]
        if not members:
            continue
        errors, dists = [], []
        for fr in frames:
            root_joint = fr["joints"][members[0]]
            end_tip = fr["tips"][members[-1]]
            dists.append(math.hypot(
                chain["target"][0] - root_joint[0],
                chain["target"][1] - root_joint[1]))
            errors.append(math.hypot(
                chain["target"][0] - end_tip[0],
                chain["target"][1] - end_tip[1]))
        max_dist = max(dists) if dists else 0.0
        max_err = max(errors) if errors else 0.0
        if max_dist > chain["reach"] + 1e-9:
            unreachable.append(chain["id"])
        if max_err > chain["tolerance"]:
            ik_error.append(chain["id"])
        stats.append({
            "id": chain["id"], "reach": chain["reach"],
            "max_target_distance": round(max_dist, 6),
            "max_end_error": round(max_err, 6),
            "min_end_error": round(
                min(errors) if errors else 0.0, 6)})
    return stats, unreachable, ik_error


def _contact_stats(contact_rows, by_id, frames, ground):
    stats, slides, floating = [], [], []
    for contact in contact_rows:
        bid = contact["bone"]
        if bid not in by_id:
            continue
        window = [fr for fr in frames
                  if contact["start_s"] - 1e-9 <= fr["t"]
                  <= contact["end_s"] + 1e-9]
        speeds, heights = [], []
        for i, fr in enumerate(window):
            heights.append(fr["tips"][bid][1] - ground)
            if i:
                dt = fr["t"] - window[i - 1]["t"]
                if dt > 0:
                    speeds.append(math.hypot(
                        fr["tips"][bid][0]
                        - window[i - 1]["tips"][bid][0],
                        fr["tips"][bid][1]
                        - window[i - 1]["tips"][bid][1])
                        / dt)
        max_speed = max(speeds) if speeds else 0.0
        min_height = min(heights) if heights else 0.0
        if max_speed > BONEDRY_SLIDE_MPS:
            slides.append("%s@%.3f" % (
                bid, contact["start_s"]))
        if min_height > 0.05:
            floating.append(bid)
        stats.append({
            "bone": bid,
            "start_s": contact["start_s"],
            "end_s": contact["end_s"],
            "max_slide_mps": round(max_speed, 6),
            "min_height": round(min_height, 6)})
    return stats, slides, floating


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start), min(duration, end)))
        if wps > 4.0:
            fast.append(text[:24])
    return rows, spans, fast


def _covered(spans):
    """Total length of the union of (start, end) spans."""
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
    return covered


def bonedry_compile(title, bones, chains, clips,
                    duration_s, captions=None, fps=12,
                    root=None, contacts=None,
                    ground_y=0.0):
    """Compile a declared rigging/procedural contract:
    skeleton (parent/length/rest/limits) plus keyframed
    and sway/bob clips into per-frame forward-kinematics
    joint positions, with joint-limit, IK chain
    reach/end-effector and foot-contact measurement.
    Structural problems raise; contract violations are
    measured in stats."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("bonedry title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s out of range")
    fps = _num(fps, "fps")
    if fps <= 0 or fps > 240:
        raise ValueError("fps must be in (0, 240]")
    if duration * fps > 200000:
        raise ValueError("frame count too large")
    ground = _num(ground_y, "ground_y")
    root_pos = [0.0, 0.0] if root is None else _vec2(
        root, "root", "root must be [x, y]")
    for name, value in (("bones", bones),
                        ("chains", chains),
                        ("clips", clips),
                        ("captions", captions),
                        ("contacts", contacts)):
        _check_list(name, value)

    bone_rows = _bone_rows(bones)
    by_id, unknown_parents, bad_bones, roots, cyclic, \
        order = _skeleton_shape(bone_rows)
    chain_rows, unknown_refs, bad_chains, chained = \
        _chain_rows(chains, by_id)
    clip_rows, keyed, driven, invalid_clips, conflicts \
        = _clip_rows(clips, by_id, unknown_refs)
    contact_rows, invalid_contacts = _contact_rows(
        contacts, by_id, duration, unknown_refs)
    frames, limit_violations, fast_bones, angle_range \
        = _frames(by_id, order, clip_rows, duration, fps,
                  root_pos)
    chain_stats, unreachable, ik_error = _chain_stats(
        chain_rows, by_id, frames)
    contact_stats, slides, floating = _contact_stats(
        contact_rows, by_id, frames, ground)
    caption_rows, cspans, fast_captions = _caption_rows(
        captions, duration)
    clip_covered = _covered(
        [(max(0.0, c["start_s"]),
          min(duration, c["end_s"])) for c in clip_rows])

    labels = {}
    for row in bone_rows + chain_rows + clip_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    animated = keyed | driven
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": round(fps, 6),
        "root": root_pos, "ground_y": round(ground, 6),
        "bones": bone_rows, "chains": chain_rows,
        "clips": clip_rows, "contacts": contact_rows,
        "frames": frames, "chain_stats": chain_stats,
        "contact_stats": contact_stats,
        "captions": caption_rows,
        "stats": {
            "bones": len(bone_rows),
            "chains": len(chain_rows),
            "clips": len(clip_rows),
            "contacts": len(contact_rows),
            "frames": len(frames),
            "roots": roots,
            "keyframes": sum(
                len(rows) for clip in clip_rows
                for rows in clip["keys"].values()),
            "drivers": sum(len(c["drivers"])
                           for c in clip_rows),
            "bad_bones": bad_bones,
            "unknown_parents": unknown_parents,
            "cyclic": sorted(set(cyclic)),
            "duplicate_bones": _duplicates(bone_rows),
            "duplicate_chains": _duplicates(chain_rows),
            "duplicate_clips": _duplicates(clip_rows),
            "unknown_refs": sorted(set(unknown_refs)),
            "bad_chains": sorted(set(bad_chains)),
            "invalid_clips": sorted(set(invalid_clips)),
            "conflicts": sorted(set(conflicts)),
            "invalid_contacts": invalid_contacts,
            "limit_violations": sorted(
                set(limit_violations)),
            "unreachable": unreachable,
            "ik_error": ik_error,
            "slides": slides,
            "floating_contacts": sorted(set(floating)),
            "timeline_outside": any(
                c["end_s"] > duration + 1e-9
                for c in clip_rows),
            "clip_coverage": round(
                clip_covered / duration, 6),
            "angle_range": {
                k: [round(v[0], 6), round(v[1], 6)]
                for k, v in sorted(angle_range.items())},
            "static_bones": sorted(
                b for b in by_id if b not in animated),
            "unused_bones": sorted(
                b for b in by_id
                if b not in animated and b not in chained),
            "fast_bones": sorted(set(fast_bones)),
            "unlabelled": [r["id"] for r in
                           bone_rows + chain_rows
                           + clip_rows if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                _covered(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_bones": not bone_rows,
            "no_chains": not chain_rows,
            "no_clips": not clip_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def bonedry_at(title, bones, chains, clips, duration_s,
               time_s, **kwargs):
    """Interpolated pose (angles, joints, tips) at one
    time; out-of-range refused."""
    req = bonedry_compile(title, bones, chains, clips,
                          duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    frames = req["frames"]
    if t >= frames[-1]["t"]:
        fr = frames[-1]
        return {"t": round(t, 6), "frame": fr["frame"],
                "angles": dict(fr["angles"]),
                "joints": dict(fr["joints"]),
                "tips": dict(fr["tips"])}
    for i in range(len(frames) - 1):
        a, b = frames[i], frames[i + 1]
        if a["t"] <= t < b["t"]:
            span = b["t"] - a["t"]
            u = (t - a["t"]) / span if span else 0.0

            def _lerp_map(ma, mb):
                return {k: [round(ma[k][j] + u
                                  * (mb[k][j] - ma[k][j]), 6)
                            for j in range(2)]
                        for k in ma}
            return {"t": round(t, 6), "frame": a["frame"],
                    "progress": round(u, 6),
                    "angles": {
                        k: round(a["angles"][k] + u
                                 * (b["angles"][k]
                                    - a["angles"][k]), 6)
                        for k in a["angles"]},
                    "joints": _lerp_map(a["joints"],
                                        b["joints"]),
                    "tips": _lerp_map(a["tips"],
                                      b["tips"])}
    raise ValueError("time %ss outside frames" % t)


def bonedry_chapters_text(title, bones, chains, clips,
                          duration_s, **kwargs):
    """One chapter line per clip + chain/contact rows."""
    req = bonedry_compile(title, bones, chains, clips,
                          duration_s, **kwargs)
    rows = []
    for clip in req["clips"]:
        rows.append(
            "clip %s %.3f..%.3fs keys %s drivers %s %s"
            % (clip["id"], clip["start_s"], clip["end_s"],
               ",".join(sorted(clip["keys"])) or "none",
               ",".join("%s:%s" % (d["bone"], d["kind"])
                        for d in clip["drivers"]) or "none",
               clip["label"]))
    for stat in req["chain_stats"]:
        rows.append(
            "chain %s reach %.3f target-dist %.3f "
            "end-error %.3f..%.3f"
            % (stat["id"], stat["reach"],
               stat["max_target_distance"],
               stat["min_end_error"],
               stat["max_end_error"]))
    for stat in req["contact_stats"]:
        rows.append(
            "contact %s %.3f..%.3fs slide %.3fm/s "
            "min-height %.3f"
            % (stat["bone"], stat["start_s"],
               stat["end_s"], stat["max_slide_mps"],
               stat["min_height"]))
    return "\n".join(rows) + "\n"


def bonedry_manifest_text(title, bones, chains, clips,
                          duration_s, **kwargs):
    """Rig manifest with skeleton/kinematics counts."""
    req = bonedry_compile(title, bones, chains, clips,
                          duration_s, **kwargs)
    st = req["stats"]
    rows = ["# bonedry %s %.3fs %d bones %d chains "
            "%d clips %d frames @%gfps captions %.0f%% "
            "sha %s"
            % (req["title"], req["duration_s"],
               st["bones"], st["chains"], st["clips"],
               st["frames"], req["fps"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["bones"]:
        rows.append(
            "bone %s parent %s length %.2f rest %.1f "
            "limits %s range %s %s"
            % (row["id"], row["parent"] or "root",
               row["length"], row["rest_angle"],
               row["limits"],
               st["angle_range"].get(row["id"]),
               row["label"]))
    for row in req["chains"]:
        rows.append(
            "chain %s bones %s target %s reach %.2f %s"
            % (row["id"], ">".join(row["bones"]),
               row["target"], row["reach"], row["label"]))
    for clip in req["clips"]:
        rows.append(
            "clip %s %.3f..%.3fs %d keys %d drivers %s"
            % (clip["id"], clip["start_s"], clip["end_s"],
               sum(len(v) for v in clip["keys"].values()),
               len(clip["drivers"]), clip["label"]))
    rows.append(
        "limit-violations %s unreachable %s slides %s"
        % (st["limit_violations"] or "none",
           st["unreachable"] or "none",
           st["slides"] or "none"))
    return "\n".join(rows) + "\n"


def _bounds(req):
    points = []
    for fr in req["frames"]:
        points += list(fr["joints"].values())
        points += list(fr["tips"].values())
    xs = [p[0] for p in points] or [0.0]
    ys = [p[1] for p in points] or [0.0]
    return xs, ys


def _panel_px(ox, xs, ys):
    span_x = max(max(xs) - min(xs), 0.5)
    span_y = max(max(ys) - min(ys), 0.5)
    scale = min(280.0 / span_x, 330.0 / span_y)

    def px(pos):
        return (ox + 20 + (pos[0] - min(xs)) * scale,
                430 - (pos[1] - min(ys)) * scale)
    return px


def _picks(req):
    return [0, len(req["frames"]) // 2,
            len(req["frames"]) - 1]


def bonedry_png_bytes(title, bones, chains, clips,
                      duration_s, **kwargs):
    """Skeleton sheet: poses at start/mid/end + timeline."""
    from PIL import Image, ImageDraw
    req = bonedry_compile(title, bones, chains, clips,
                          duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "bonedry %s: %d bones %d chains %d clips "
              "%d frames @%gfps"
              % (req["title"], st["bones"], st["chains"],
                 st["clips"], st["frames"], req["fps"]),
              fill=(240, 240, 245))
    xs, ys = _bounds(req)
    for panel, fi in enumerate(_picks(req)):
        fr = req["frames"][fi]
        ox = 40 + panel * 350
        draw.rectangle([ox, 60, ox + 320, 450],
                       outline=(200, 200, 215), width=2)
        draw.text((ox + 10, 68),
                  "t=%.2fs frame %d" % (fr["t"], fi),
                  fill=(230, 230, 238))
        px = _panel_px(ox, xs, ys)
        gy = px([min(xs), req["ground_y"]])[1]
        if 60 <= gy <= 450:
            draw.line([ox + 5, gy, ox + 315, gy],
                      fill=(120, 120, 140), width=1)
        for i, row in enumerate(req["bones"][:24]):
            colour = _PALETTE_RGB[i % len(_PALETTE_RGB)]
            x0, y0 = px(fr["joints"][row["id"]])
            x1, y1 = px(fr["tips"][row["id"]])
            draw.line([x0, y0, x1, y1], fill=colour,
                      width=4)
            draw.ellipse([x0 - 4, y0 - 4, x0 + 4, y0 + 4],
                         fill=(240, 240, 245))
            draw.text((x1 + 4, y1 - 5), row["id"][:10],
                      fill=colour)
        for chain in req["chains"][:4]:
            tx, ty = px(chain["target"])
            draw.line([tx - 6, ty, tx + 6, ty],
                      fill=(255, 90, 90), width=2)
            draw.line([tx, ty - 6, tx, ty + 6],
                      fill=(255, 90, 90), width=2)
    total = max(req["duration_s"], 0.001)
    draw.rectangle([30, 470, 1070, 520],
                   fill=(40, 40, 52))
    for i, clip in enumerate(req["clips"]):
        tx0 = 30 + 1040 * clip["start_s"] / total
        tx1 = 30 + 1040 * clip["end_s"] / total
        if tx1 - tx0 < 2:
            continue
        draw.rectangle(
            [tx0, 474, max(tx1 - 2, tx0 + 2), 516],
            fill=_PALETTE_RGB[i % len(_PALETTE_RGB)])
        if tx1 - tx0 > 52:
            draw.text((tx0 + 4, 488), clip["id"][:12],
                      fill=(20, 20, 28))
    notes = [
        "chains %s" % " | ".join(
            "%s err %.3f" % (s["id"], s["max_end_error"])
            for s in req["chain_stats"])[:74],
        "limit-violations %s unreachable %s slides %s "
        "captions %.0f%%"
        % (st["limit_violations"] or "none",
           st["unreachable"] or "none",
           st["slides"] or "none",
           100 * st["caption_coverage"]),
        "bonedry sha %s" % req["sha256"][:16]]
    y = 540
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def bonedry_svg_text(title, bones, chains, clips,
                     duration_s, **kwargs):
    """Skeleton poses + clips as SVG."""
    req = bonedry_compile(title, bones, chains, clips,
                          duration_s, **kwargs)
    st = req["stats"]
    xs, ys = _bounds(req)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="520">',
           '<rect width="1100" height="520" '
           'fill="#181820"/>']
    for panel, fi in enumerate(_picks(req)):
        fr = req["frames"][fi]
        ox = 40 + panel * 350
        px = _panel_px(ox, xs, ys)
        out.append(
            '<rect id="panel-%d" x="%d" y="40" '
            'width="320" height="410" fill="none" '
            'stroke="#c8c8d7"/>' % (panel, ox))
        for i, row in enumerate(req["bones"][:24]):
            x0, y0 = px(fr["joints"][row["id"]])
            x1, y1 = px(fr["tips"][row["id"]])
            out.append(
                '<line id="bone-%s-%d" x1="%.1f" '
                'y1="%.1f" x2="%.1f" y2="%.1f" '
                'stroke="%s" stroke-width="4"/>'
                % (row["id"], panel, x0, y0, x1, y1,
                   _PALETTE_HEX[i % len(_PALETTE_HEX)]))
            out.append(
                '<text x="%.1f" y="%.1f" fill="#e6e6ee" '
                'font-size="11">%s</text>'
                % (x1 + 4, y1 + 4, row["id"]))
    out.append(
        '<text x="30" y="490" fill="#b4f0c8" '
        'font-size="13">bonedry %s: %d bones, %d '
        'chains, %d clips, %d frames</text>'
        % (req["title"], st["bones"], st["chains"],
           st["clips"], st["frames"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "fps": d.get("fps", 12),
            "root": d.get("root"),
            "contacts": d.get("contacts"),
            "ground_y": d.get("ground_y", 0.0)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("bonedry-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("bonedry-licence", "error",
            "licence %r is not contract-only "
            "(wrong-nebula/bonedry MIT per listing only, "
            "licence unverified; host outside, no code "
            "copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = bonedry_compile(
            d.get("title"), d.get("bones"),
            d.get("chains"), d.get("clips"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("bonedry-invalid-input", "error", str(exc),
            "declare a rig the compiler can hold",
            "skeleton")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"bones": st["bones"],
                 "chains": st["chains"],
                 "clips": st["clips"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_bones"] or st["no_chains"] \
                or st["no_clips"]:
            add("bonedry-empty-rig", "error",
                "bones %d chains %d clips %d declared"
                % (st["bones"], st["chains"],
                   st["clips"]),
                "declare bones, chains and clips",
                "skeleton")
        if st["duplicate_bones"] \
                or st["duplicate_chains"] \
                or st["duplicate_clips"]:
            add("bonedry-duplicate-id", "error",
                "duplicate bone(s) %s chain(s) %s "
                "clip(s) %s"
                % (st["duplicate_bones"],
                   st["duplicate_chains"],
                   st["duplicate_clips"]),
                "one id per rig item", "skeleton")
        if st["bad_bones"]:
            add("bonedry-bad-bone", "error",
                "bone(s) with non-positive length or "
                "inverted limits: %s" % (st["bad_bones"],),
                "positive lengths, sane limits",
                "skeleton")
        if st["unknown_parents"]:
            add("bonedry-unknown-parent", "error",
                "parent(s) not declared: %s"
                % (st["unknown_parents"],),
                "parent every bone on a declared bone",
                "skeleton")
        if st["cyclic"]:
            add("bonedry-parent-cycle", "error",
                "parent cycle through %s" % (st["cyclic"],),
                "break the parent cycle", "skeleton")
        if st["unknown_refs"]:
            add("bonedry-unknown-ref", "error",
                "reference(s) to undeclared bones: %s"
                % (st["unknown_refs"],),
                "point chains/keys/drivers/contacts at "
                "declared bones", "clips")
        if st["bad_chains"]:
            add("bonedry-bad-chain", "error",
                "chain(s) not a parent-linked sequence "
                "or bad tolerance: %s"
                % (st["bad_chains"],),
                "chain bones parent-to-child in order",
                "chains")
        if st["invalid_clips"] or st["conflicts"]:
            add("bonedry-invalid-clip", "error",
                "clip(s) invalid %s bone conflicts %s"
                % (st["invalid_clips"], st["conflicts"]),
                "clips need keys/drivers inside their "
                "window, one clip per bone at a time",
                "clips")
        if st["invalid_contacts"]:
            add("bonedry-invalid-contact", "error",
                "contact window(s) invalid: %s"
                % (st["invalid_contacts"],),
                "contacts inside the duration",
                "contacts")
        if st["limit_violations"]:
            add("bonedry-limit-violation", "error",
                "joint limit violated at %s"
                % (st["limit_violations"][:8],),
                "keep relative angles inside limits",
                "kinematics")
        if st["unreachable"]:
            add("bonedry-unreachable", "error",
                "IK target beyond chain reach: %s"
                % (st["unreachable"],),
                "move the target inside reach", "chains")
        if st["slides"]:
            add("bonedry-foot-slide", "error",
                "planted foot slides in %s"
                % (st["slides"],),
                "pin the contact foot or shorten the "
                "contact window", "contacts")
        if st["timeline_outside"]:
            add("bonedry-timeline-outside", "error",
                "clips run outside the %.3fs piece"
                % (proof["duration_s"],),
                "keep clips inside the duration", "clips")
        if st["caption_coverage"] < 0.5:
            add("bonedry-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("bonedry-unlabelled", "warning",
                "unlabelled id(s) %s" % (st["unlabelled"],),
                "label every rig item", "skeleton")
        if st["static_bones"]:
            add("bonedry-static-bone", "warning",
                "bone(s) never keyed or driven: %s"
                % (st["static_bones"],),
                "animate or accept stillness", "clips")
        if st["unused_bones"]:
            add("bonedry-unused", "warning",
                "bone(s) in no chain and unanimated: %s"
                % (st["unused_bones"],),
                "use or drop declared bones", "skeleton")
        if st["fast_bones"]:
            add("bonedry-fast-motion", "warning",
                "bone(s) over 360 deg/s: %s"
                % (st["fast_bones"],),
                "slow the keys or raise fps",
                "kinematics")
        if st["ik_error"]:
            add("bonedry-ik-error", "warning",
                "end effector misses target tolerance "
                "in %s" % (st["ik_error"],),
                "pose the chain onto its target",
                "chains")
        if st["floating_contacts"]:
            add("bonedry-floating-contact", "warning",
                "contact foot never reaches ground: %s"
                % (st["floating_contacts"],),
                "plant the foot or drop the contact",
                "contacts")
        if st["duplicate_labels"]:
            add("bonedry-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per rig item", "skeleton")
        if st["clips"] and not st["timeline_outside"] \
                and st["clip_coverage"] < 0.99:
            add("bonedry-clip-gap", "warning",
                "clips cover only %.0f%% of the piece"
                % (100 * st["clip_coverage"]),
                "fill the duration or accept stillness",
                "clips")
        if st["fast_captions"]:
            add("bonedry-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("bonedry-rendered-mismatch", "error",
                    "rendered bonedry compile "
                    "differs from bonedry_compile "
                    "output",
                    "ship bonedry_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BONEDRY_STATUSES:
        add("bonedry-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("bonedry-output-failed", "error",
            "bonedry marked failed",
            "recompile the rig; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "bonedry", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "bonedry",
        ("board", "licence", "title", "bones",
         "chains", "clips", "duration_s"),
        _compile_kwargs)


def bonedry_plan(d):
    """Plan the bonedry gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "bones", "chains", "clips", "duration_s",
    "captions", "fps", "root", "contacts",
    "ground_y", "rendered": <bonedry_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("bonedry", _normalise,
                      _evaluate, d)


def bonedry_check(plan):
    """Validate a :func:`bonedry_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("bonedry", "a",
                       _evaluate,
                       bonedry_coverage, plan)


def bonedry_report(plan):
    """Gate result + per-code counts for one rig."""
    return _gate_report(bonedry_check,
                        bonedry_text, plan)


def bonedry_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("bonedry",
                      bonedry_check, plan)


def bonedry_coverage():
    """The seven bonedry guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared skeleton itself (eased keys, sway/bob
    drivers, per-frame forward kinematics, joint
    limits, IK reach/end-error, foot-contact slide,
    caption coverage); the rigging host
    (wrong-nebula/bonedry MIT per listing only,
    licence unverified, contract only), skinning,
    rendering and host file write stay outside."""
    return _gate_coverage(
        BONEDRY_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("skeleton", "covered",
             "parents, lengths, rest, limits, cycles"),
            ("clips", "covered",
             "eased keys, sway/bob drivers, conflicts"),
            ("kinematics", "covered",
             "per-frame FK joints, limit violations"),
            ("chains", "covered",
             "parent-linked IK reach, end error"),
            ("contacts", "covered",
             "planted-foot slide, floating contact"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, bones,
    chains, clips, duration_s} فيُجمَّع الهيكل هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "bonedry needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("bones") is None \
                or bundle.get("chains") is None \
                or bundle.get("clips") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "bonedry needs rendered, or "
                "title+bones+chains+clips+duration_s")
        bundle["rendered"] = bonedry_compile(
            bundle["title"], bundle["bones"],
            bundle["chains"], bundle["clips"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = bonedry_report(bonedry_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الهيكل العظمي والتحريك الإجرائي: "
        "عظام معلنة بأب وطول وزاوية راحة وحدود "
        "مفصل وسلاسل IK بهدف وتسامح ومقاطع "
        "بمفاتيح مخففة ومحركات sway/bob ونوافذ "
        "تماس قدم تُجمَّع إلى مواضع مفاصل وأطراف "
        "لكل إطار بحركية أمامية، وانتهاك حدود "
        "المفصل وهدف IK خارج الوصول وانزلاق "
        "القدم المثبتة والدوري والمجهول وخارج "
        "الخط يحظرون، وورقة هيكل PNG ومخطط SVG "
        "وفصول وبيان قبل الشحن (bonedry skeleton "
        "bone joint IK chain forward kinematics "
        "rigging procedural clip sway bob foot "
        "contact slide limit)",
        "board{name}, licence, title, bones, "
        "chains, clips, duration_s, captions?, "
        "fps?, root?, contacts?, ground_y?, "
        "rendered? | title+bones+chains+clips"
        "+duration_s, accepted?"),
}
