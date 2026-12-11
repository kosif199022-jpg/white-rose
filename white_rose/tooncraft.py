"""بوابة رموز وعظام السيل (film.tooncraft).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tooncraft`` في القلم الحي (run 118،
893da82..ac152a9): رموز قابلة لإعادة الاستخدام
معلنة (معرّف وعنوان وحجم ونقطة ارتكاز) مربوطة
بشجرة عظام (معرّف وأب وطول وزاوية راحة ورمز
وحدّا مفصل أدنى/أقصى)، ووضعيات مفتاحية بزوايا
محلية لكل عظمة تُستكمل خطيًا لكل إطار وتُحلّ
بحركية أمامية (forward kinematics: زاوية العالم
= زاوية الأب + المحلية، والنهاية = المفصل +
الطول على اتجاه العالم، وy لأسفل). الجذور وعمق
السلسلة والمؤثرات الطرفية وإعادة استخدام الرموز
ومدى زوايا كل عظمة تُقاس، والآباء اليتامى
والدورات والمراجع المجهولة (رمز أو عظمة وضعية)
وانتهاكات حدود المفاصل في كل إطار تُسمّى
وتحظر، وتغطية التعليقات وسرعة القراءة تُقاس،
وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع
حتميًا وتُهشَّم. نموذج tooncraft مدروس منها
(Apache-2.0 حسب الإدراج كما دوّنه القلم؛ المضيف
نفسه غير مضمّن) — عقد فقط، لا مضيف ولا كود
منسوخ، ولا يُدّعى أن شيئًا كُتب في ملف مضيف.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـtooncraft في الوردة):
``film.cosprite`` سجل كتابة تعاونية لمشروع
سبرايت طبقات/إطارات، و``rig_motion`` مسارات
أطراف مؤلّفة وتشخيصها، و``walk_cycle`` مشية
إجرائية وموازنة جذع، و``film.poseguide`` قياس
وضعية ثابتة بوحدات الرأس وتناظرها؛ لا شيء
قبلها ربط رموزًا معلنة قابلة لإعادة الاستخدام
بشجرة عظام وحلّ وضعيات مفتاحية بحركية أمامية
لكل إطار مع حظر اليتيم والدورة والمرجع
المجهول وانتهاك حد المفصل.

- :func:`tooncraft_compile` تجميع الرموز
  والعظام والوضعيات وحلّها لكل إطار وقياسها.
- :func:`tooncraft_at` الهيكل المحلول عند زمن.
- :func:`tooncraft_png_bytes` ورقة اتصال PNG.
- :func:`tooncraft_svg_text` خريطة الهيكل SVG.
- :func:`tooncraft_chapters_text` فصول الوضعيات.
- :func:`tooncraft_manifest_text` بيان الهيكل.
- البوابة ``tooncraft_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, symbols, bones, poses, duration_s, fps,
  width, height, root_x, root_y, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف tooncraft (Apache-2.0 حسب
الإدراج، عقد فقط) وأي كتابة في ملف مضيف يبقون
خارجًا؛ البوابة تجمّع وتربط وتحكم هنا محليًا.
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

CAPABILITY = "film.tooncraft"

TOONCRAFT_GUARANTEES = (
    ("declared", "board named and licence "
     "Apache-2.0 (tooncraft per listing; host "
     "stays outside, no code copied)"),
    ("tracked", "symbols carry id, label, size and "
     "pivot; bones carry id, parent, length, rest "
     "angle and symbol; duplicates and unlabelled "
     "entries named"),
    ("rigged", "bone tree resolved: roots, chain "
     "depth and end effectors measured; orphan "
     "parents, cycles and unknown symbol or bone "
     "references block"),
    ("posed", "keyframe poses interpolated per "
     "frame and solved by forward kinematics; "
     "joint and end-effector positions compiled, "
     "unposed bones named"),
    ("limited", "declared joint min/max checked "
     "every frame; violations and per-bone angle "
     "ranges measured, violations block"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG rig map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
TOONCRAFT_STATUSES = ("completed", "failed")
TOONCRAFT_MAX_BONES = 65536

_RGB = [(95, 209, 201), (150, 190, 255),
        (232, 179, 75), (200, 120, 220),
        (120, 220, 140), (240, 140, 140)]
_HEX = ["#5fd1c9", "#96beff", "#e8b34b",
        "#c878dc", "#78dc8c", "#f08c8c"]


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
    if value is None:
        return []
    if not isinstance(value, (list, tuple)) \
            or len(value) > TOONCRAFT_MAX_BONES:
        raise ValueError("%s must be a list" % name)
    return value


def _parse_symbols(symbols):
    parsed, seen, duplicates = [], set(), []
    for raw in symbols:
        if not isinstance(raw, dict):
            raise ValueError("symbol must be a dict")
        sid = str(raw.get("id") or "").strip()
        if not sid:
            raise ValueError("symbol id required")
        if sid in seen and sid not in duplicates:
            duplicates.append(sid)
        seen.add(sid)
        width = _num(raw.get("width"), "width")
        height = _num(raw.get("height"), "height")
        pivot_x = _num(raw.get("pivot_x", 0.5),
                       "pivot_x")
        pivot_y = _num(raw.get("pivot_y", 0.5),
                       "pivot_y")
        if width <= 0 or height <= 0 \
                or not 0.0 <= pivot_x <= 1.0 \
                or not 0.0 <= pivot_y <= 1.0:
            raise ValueError(
                "symbol size > 0, pivot in 0..1")
        parsed.append({
            "id": sid,
            "label": str(raw.get("label")
                         or "").strip(),
            "width": round(width, 6),
            "height": round(height, 6),
            "pivot_x": round(pivot_x, 6),
            "pivot_y": round(pivot_y, 6)})
    return parsed, duplicates


def _parse_bones(bones):
    parsed, seen, duplicates = [], set(), []
    for raw in bones:
        if not isinstance(raw, dict):
            raise ValueError("bone must be a dict")
        bid = str(raw.get("id") or "").strip()
        if not bid:
            raise ValueError("bone id required")
        if bid in seen and bid not in duplicates:
            duplicates.append(bid)
        seen.add(bid)
        length = _num(raw.get("length"), "length")
        rest = _num(raw.get("rest_angle_deg", 0.0),
                    "rest_angle_deg")
        lo = raw.get("min_deg")
        hi = raw.get("max_deg")
        lo = None if lo is None else _num(lo, "min_deg")
        hi = None if hi is None else _num(hi, "max_deg")
        if length <= 0 or (lo is not None
                           and hi is not None
                           and lo > hi):
            raise ValueError(
                "bone length > 0, min_deg <= max_deg")
        parsed.append({
            "id": bid,
            "label": str(raw.get("label")
                         or "").strip(),
            "parent": str(raw.get("parent")
                          or "").strip() or None,
            "length": round(length, 6),
            "rest_angle_deg": round(rest, 6),
            "symbol": str(raw.get("symbol")
                          or "").strip() or None,
            "min_deg": None if lo is None
            else round(lo, 6),
            "max_deg": None if hi is None
            else round(hi, 6)})
    return parsed, duplicates


def _resolve_tree(bones, symbol_ids):
    """Depths, roots, ends and broken references of
    the declared bone tree; a bone whose ancestor
    chain cycles or leaves the tree stays
    unresolved (depth None) rather than dropped."""
    by_id = {}
    for bone in bones:
        by_id.setdefault(bone["id"], bone)
    unknown_symbols = sorted(
        b["id"] for b in bones
        if b["symbol"] is not None
        and b["symbol"] not in symbol_ids)
    orphans = sorted(
        b["id"] for b in bones
        if b["parent"] is not None
        and b["parent"] not in by_id)
    depths, cycles = {}, []
    for bone in bones:
        chain, node = [], bone["id"]
        while node is not None and node in by_id \
                and node not in chain:
            chain.append(node)
            node = by_id[node]["parent"]
        if node is not None and node in chain:
            for member in chain[chain.index(node):]:
                if member not in cycles:
                    cycles.append(member)
            depths[bone["id"]] = None
        elif node is not None:
            depths[bone["id"]] = None
        else:
            depths[bone["id"]] = len(chain) - 1
    cycles.sort()
    children = {b["id"]: [] for b in bones}
    for bone in bones:
        if bone["parent"] in children:
            children[bone["parent"]].append(bone["id"])
    return {
        "by_id": by_id,
        "unknown_symbols": unknown_symbols,
        "orphans": orphans, "depths": depths,
        "cycles": cycles,
        "unresolved": sorted(
            bid for bid, depth in depths.items()
            if depth is None),
        "roots": [b["id"] for b in bones
                  if b["parent"] is None],
        "end_effectors": sorted(
            bid for bid, kids in children.items()
            if not kids and depths.get(bid)
            is not None)}


def _parse_poses(poses, duration, bone_ids):
    parsed, unknown, posed = [], [], set()
    for raw in poses:
        if not isinstance(raw, dict):
            raise ValueError("pose must be a dict")
        t = _num(raw.get("t", raw.get("time_s")),
                 "pose t")
        angles = raw.get("angles") or {}
        if not isinstance(angles, dict):
            raise ValueError(
                "pose angles must be a dict")
        clean = {}
        for bid, value in angles.items():
            bid = str(bid).strip()
            clean[bid] = round(
                _num(value, "pose angle"), 6)
            posed.add(bid)
            if bid not in bone_ids \
                    and bid not in unknown:
                unknown.append(bid)
        parsed.append({
            "t": round(t, 6),
            "label": str(raw.get("label")
                         or "").strip(),
            "angles": clean,
            "outside": t < 0 or t > duration})
    return parsed, sorted(unknown), posed


def _local_angle(bone, ordered_poses, t):
    """One bone's local angle at *t*: linear between
    its own keyframes, held outside them, rest
    angle when never posed."""
    keys = [(p["t"], p["angles"][bone["id"]])
            for p in ordered_poses
            if bone["id"] in p["angles"]]
    if not keys:
        return bone["rest_angle_deg"]
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    for (t0, a0), (t1, a1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            if t1 - t0 <= 1e-9:
                return a1
            return a0 + (a1 - a0) * (t - t0) / (t1 - t0)
    return keys[-1][1]


def _solve_frames(bones, tree, poses, duration, fps,
                  root_x, root_y):
    frame_count = int(round(duration * fps))
    if frame_count < 1 or frame_count > 10000000:
        raise ValueError("frame count out of range")
    depths = tree["depths"]
    resolved = sorted(
        (b for b in bones
         if depths.get(b["id"]) is not None),
        key=lambda b: (depths[b["id"]], b["id"]))
    ordered = sorted(poses, key=lambda p: p["t"])
    frames, violations, ranges = [], [], {}
    for index in range(frame_count):
        t = index / fps
        solved = {}
        for bone in resolved:
            local = _local_angle(bone, ordered, t)
            lo_seen, hi_seen = ranges.get(
                bone["id"], (local, local))
            ranges[bone["id"]] = (
                min(lo_seen, local),
                max(hi_seen, local))
            if (bone["min_deg"] is not None
                    and local < bone["min_deg"] - 1e-9) \
                    or (bone["max_deg"] is not None
                        and local
                        > bone["max_deg"] + 1e-9):
                violations.append({
                    "bone": bone["id"],
                    "frame": index,
                    "t": round(t, 6),
                    "angle_deg": round(local, 6),
                    "min_deg": bone["min_deg"],
                    "max_deg": bone["max_deg"]})
            if bone["parent"] is None:
                jx, jy, world = root_x, root_y, local
            else:
                parent = solved[bone["parent"]]
                jx, jy = parent["end_x"], parent["end_y"]
                world = parent["world_angle_deg"] + local
            rad = math.radians(world)
            solved[bone["id"]] = {
                "x": round(jx, 6), "y": round(jy, 6),
                "end_x": round(
                    jx + bone["length"] * math.cos(rad),
                    6),
                "end_y": round(
                    jy + bone["length"] * math.sin(rad),
                    6),
                "local_angle_deg": round(local, 6),
                "world_angle_deg": round(world, 6),
                "symbol": bone["symbol"],
                "depth": depths[bone["id"]]}
        frames.append({
            "frame": index, "t": round(t, 6),
            "bones": solved,
            "end_effectors": {
                bid: [solved[bid]["end_x"],
                      solved[bid]["end_y"]]
                for bid in tree["end_effectors"]
                if bid in solved}})
    return frames, frame_count, violations, ranges


def _parse_captions(captions, duration):
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "cap start")
        end = _num(raw.get("end_s"), "cap end")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text")
                        or "").strip()})
    cursor_t = covered = 0.0
    for cap_item in sorted(spans,
                           key=lambda c: c["start_s"]):
        if cap_item["end_s"] > cursor_t:
            covered += cap_item["end_s"] - max(
                cursor_t, cap_item["start_s"])
            cursor_t = cap_item["end_s"]
    fast = [c["text"][:24] for c in spans
            if c["text"] and len(c["text"].split())
            / max(c["end_s"] - c["start_s"], 1e-9) > 4.0]
    return spans, covered, fast


def tooncraft_compile(title, symbols, bones, poses,
                      duration_s, fps=24, width=1920,
                      height=1080, root_x=None,
                      root_y=None, captions=None):
    """Compile declared symbols bound to a bone tree
    plus keyframe poses: local joint angles are
    interpolated per frame and solved by forward
    kinematics down each parent chain. Orphan
    parents, cycles and unknown symbol/bone
    references are recorded for the gate to block,
    never silently dropped. Structural problems
    raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("tooncraft title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    rx = width / 2.0 if root_x is None \
        else _num(root_x, "root_x")
    ry = height / 2.0 if root_y is None \
        else _num(root_y, "root_y")
    if min(duration, fps, width, height) <= 0:
        raise ValueError("duration/fps/frame > 0")
    symbols = _check_list("symbols", symbols)
    bones = _check_list("bones", bones)
    poses = _check_list("poses", poses)
    parsed_symbols, duplicate_symbols = \
        _parse_symbols(symbols)
    parsed_bones, duplicate_bones = _parse_bones(bones)
    tree = _resolve_tree(
        parsed_bones,
        {s["id"] for s in parsed_symbols})
    reuse = {s["id"]: 0 for s in parsed_symbols}
    for bone in parsed_bones:
        if bone["symbol"] in reuse:
            reuse[bone["symbol"]] += 1
    parsed_poses, unknown_pose_bones, posed = \
        _parse_poses(poses, duration, tree["by_id"])
    starts = [p["t"] for p in parsed_poses]
    frames, frame_count, violations, ranges = \
        _solve_frames(parsed_bones, tree, parsed_poses,
                      duration, fps, rx, ry)
    caption_spans, covered, fast_captions = \
        _parse_captions(captions, duration)
    depths = tree["depths"]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "root_x": round(rx, 6), "root_y": round(ry, 6),
        "symbols": parsed_symbols,
        "bones": parsed_bones, "poses": parsed_poses,
        "frames": frames, "captions": caption_spans,
        "stats": {
            "symbols": len(parsed_symbols),
            "bones": len(parsed_bones),
            "poses": len(parsed_poses),
            "frames": frame_count,
            "roots": tree["roots"],
            "max_depth": max(
                [d for d in depths.values()
                 if d is not None] or [0]),
            "depths": depths,
            "end_effectors": tree["end_effectors"],
            "symbol_reuse": reuse,
            "unused_symbols": sorted(
                sid for sid, count in reuse.items()
                if count == 0),
            "unposed_bones": sorted(
                b["id"] for b in parsed_bones
                if b["id"] not in posed),
            "unknown_symbols": tree["unknown_symbols"],
            "unknown_pose_bones": unknown_pose_bones,
            "orphans": tree["orphans"],
            "cycles": tree["cycles"],
            "unresolved": tree["unresolved"],
            "joint_violations": violations[:64],
            "joint_violation_count": len(violations),
            "angle_ranges": {
                bid: [round(lo, 6), round(hi, 6)]
                for bid, (lo, hi)
                in sorted(ranges.items())},
            "final_end_effectors": frames[-1][
                "end_effectors"] if frames else {},
            "captions": len(caption_spans),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "unlabelled_symbols": [
                s["id"] for s in parsed_symbols
                if not s["label"]],
            "unlabelled_poses": [
                p["t"] for p in parsed_poses
                if not p["label"]],
            "outside_poses": [
                p["t"] for p in parsed_poses
                if p["outside"]],
            "duplicate_symbols": duplicate_symbols,
            "duplicate_bones": duplicate_bones,
            "duplicate_pose_times":
                len(starts) - len(set(starts)),
            "out_of_order": sum(
                1 for a, b in zip(starts, starts[1:])
                if b < a),
            "no_symbols": not parsed_symbols,
            "no_bones": not parsed_bones,
            "no_poses": not parsed_poses}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def tooncraft_at(title, symbols, bones, poses,
                 duration_s, time_s, **kwargs):
    """Solved rig at one time; out-of-range times
    are refused."""
    req = tooncraft_compile(title, symbols, bones,
                            poses, duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    index = min(int(t * req["fps"]),
                len(req["frames"]) - 1)
    frame = req["frames"][index]
    return {"t": round(t, 6), "frame": frame["frame"],
            "bones": frame["bones"],
            "end_effectors": frame["end_effectors"]}


def tooncraft_chapters_text(title, symbols, bones,
                            poses, duration_s, **kwargs):
    """One chapter line per keyframe pose."""
    req = tooncraft_compile(title, symbols, bones,
                            poses, duration_s, **kwargs)
    lines = [
        "pose %.3f %s angles %s"
        % (p["t"], p["label"],
           ",".join("%s=%.1f" % item for item in
                    sorted(p["angles"].items())))
        for p in req["poses"]]
    return "\n".join(lines) + ("\n" if lines else "")


def tooncraft_manifest_text(title, symbols, bones,
                            poses, duration_s, **kwargs):
    """Symbol/bone rig compile manifest."""
    req = tooncraft_compile(title, symbols, bones,
                            poses, duration_s, **kwargs)
    st = req["stats"]
    lines = ["# tooncraft %s %.3fs %d symbols %d bones "
             "%d poses %d frames depth %d ends %s "
             "violations %d captions %.0f%% sha %s"
             % (req["title"], req["duration_s"],
                st["symbols"], st["bones"], st["poses"],
                st["frames"], st["max_depth"],
                ",".join(st["end_effectors"]),
                st["joint_violation_count"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for sym in req["symbols"]:
        lines.append(
            "symbol %s %.0fx%.0f pivot %.2f,%.2f "
            "reuse %d %s"
            % (sym["id"], sym["width"], sym["height"],
               sym["pivot_x"], sym["pivot_y"],
               st["symbol_reuse"].get(sym["id"], 0),
               sym["label"]))
    for bone in req["bones"]:
        lines.append(
            "bone %s parent %s length %.1f rest %.1f "
            "symbol %s limits %s..%s range %s"
            % (bone["id"], bone["parent"],
               bone["length"], bone["rest_angle_deg"],
               bone["symbol"], bone["min_deg"],
               bone["max_deg"],
               st["angle_ranges"].get(bone["id"])))
    for pose in req["poses"]:
        lines.append(
            "pose %.3f %s angles %s"
            % (pose["t"], pose["label"],
               sorted(pose["angles"].items())))
    for cap_item in req["captions"]:
        lines.append("caption %.3f..%.3f %s"
                     % (cap_item["start_s"],
                        cap_item["end_s"],
                        cap_item["text"]))
    lines.append(
        "orphans %s cycles %s unknown-symbols %s "
        "unknown-pose-bones %s unposed %s"
        % (st["orphans"], st["cycles"],
           st["unknown_symbols"],
           st["unknown_pose_bones"],
           st["unposed_bones"]))
    return "\n".join(lines) + "\n"


def _rig_bounds(req):
    pts = [(v["x"], v["y"]) for f in req["frames"]
           for v in f["bones"].values()] + [
        (v["end_x"], v["end_y"]) for f in req["frames"]
        for v in f["bones"].values()]
    min_x = min([q[0] for q in pts] or [0.0])
    min_y = min([q[1] for q in pts] or [0.0])
    span_x = max([q[0] for q in pts] or [1.0]) - min_x
    span_y = max([q[1] for q in pts] or [1.0]) - min_y
    return min_x, min_y, span_x, span_y


def tooncraft_png_bytes(title, symbols, bones, poses,
                        duration_s, **kwargs):
    """Contact sheet: solved rig at sampled frames."""
    from PIL import Image, ImageDraw
    req = tooncraft_compile(title, symbols, bones,
                            poses, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "tooncraft %s: %d symbols %d bones %d "
              "poses %d frames depth %d violations %d"
              % (req["title"], st["symbols"],
                 st["bones"], st["poses"], st["frames"],
                 st["max_depth"],
                 st["joint_violation_count"]),
              fill=(240, 240, 245))
    frames = req["frames"]
    picks = [frames[int(i * (len(frames) - 1) / 3)]
             for i in range(4)] if frames else []
    min_x, min_y, span_x, span_y = _rig_bounds(req)
    scale = min(200.0 / max(span_x, 1.0),
                330.0 / max(span_y, 1.0))
    for pi, frame in enumerate(picks):
        ox = 30 + pi * 270
        oy = 70
        draw.rectangle([ox, oy, ox + 250, oy + 400],
                       fill=(38, 44, 66),
                       outline=(90, 100, 130))
        draw.text((ox + 8, oy + 6),
                  "t=%.2fs frame %d"
                  % (frame["t"], frame["frame"]),
                  fill=(180, 180, 195))
        for bi, (bid, solved) in enumerate(
                sorted(frame["bones"].items())):
            colour = _RGB[bi % len(_RGB)]
            x0 = ox + 20 + (solved["x"] - min_x) * scale
            y0 = oy + 40 + (solved["y"] - min_y) * scale
            x1 = ox + 20 + (solved["end_x"]
                            - min_x) * scale
            y1 = oy + 40 + (solved["end_y"]
                            - min_y) * scale
            draw.line([x0, y0, x1, y1], fill=colour,
                      width=4)
            draw.ellipse([x0 - 4, y0 - 4, x0 + 4,
                          y0 + 4], fill=colour)
            draw.text((x1 + 4, y1 - 6), bid[:8],
                      fill=(220, 220, 230))
            if solved["symbol"]:
                draw.rectangle(
                    [x0 - 12, y0 - 12, x0 + 12, y0 + 12],
                    outline=colour, width=1)
    cap_y = 490
    total = max(req["duration_s"], 1e-9)
    for cap_item in req["captions"]:
        x0 = 110 + cap_item["start_s"] / total * 920
        x1 = 110 + cap_item["end_s"] / total * 920
        draw.rectangle([x0, cap_y, x1, cap_y + 20],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, cap_y + 4),
                  cap_item["text"][:18],
                  fill=(180, 210, 255))
    lines = [
        "roots %s ends %s unposed %s"
        % (",".join(st["roots"]),
           ",".join(st["end_effectors"]),
           ",".join(st["unposed_bones"]) or "none"),
        "reuse %s captions %.0f%%"
        % (st["symbol_reuse"],
           100 * st["caption_coverage"]),
        "panels = solved rig, box = bound symbol, "
        "dot = joint",
        "tooncraft sha %s" % req["sha256"][:16]]
    y = 530
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def tooncraft_svg_text(title, symbols, bones, poses,
                       duration_s, **kwargs):
    """Solved rig map as SVG (first/mid/last)."""
    req = tooncraft_compile(title, symbols, bones,
                            poses, duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    frames = req["frames"]
    picks = [frames[0], frames[len(frames) // 2],
             frames[-1]] if frames else []
    min_x, min_y, span_x, span_y = _rig_bounds(req)
    scale = min(260.0 / max(span_x, 1.0),
                320.0 / max(span_y, 1.0))
    for pi, frame in enumerate(picks):
        ox = 20 + pi * 315
        parts.append(
            '<text x="%d" y="24" fill="#b4b4c3" '
            'font-size="12">t=%.2fs</text>'
            % (ox + 8, frame["t"]))
        for bi, (bid, solved) in enumerate(
                sorted(frame["bones"].items())):
            colour = _HEX[bi % len(_HEX)]
            x0 = ox + 20 + (solved["x"] - min_x) * scale
            y0 = 40 + (solved["y"] - min_y) * scale
            x1 = ox + 20 + (solved["end_x"]
                            - min_x) * scale
            y1 = 40 + (solved["end_y"]
                            - min_y) * scale
            parts.append(
                '<line x1="%.1f" y1="%.1f" x2="%.1f" '
                'y2="%.1f" stroke="%s" '
                'stroke-width="4"/><circle cx="%.1f" '
                'cy="%.1f" r="4" fill="%s"/><text '
                'x="%.1f" y="%.1f" fill="#dcdce6" '
                'font-size="11">%s %s</text>'
                % (x0, y0, x1, y1, colour, x0, y0,
                   colour, x1 + 4, y1, bid,
                   solved["symbol"] or ""))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">tooncraft %s: %d symbols, %d '
        'bones, %d poses, %d frames, depth %d, '
        'violations %d, captions %.0f%%</text>'
        % (req["title"], st["symbols"], st["bones"],
           st["poses"], st["frames"], st["max_depth"],
           st["joint_violation_count"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "root_x": d.get("root_x"),
            "root_y": d.get("root_y"),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("tooncraft-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "apache-2.0":
        add("tooncraft-licence", "error",
            "licence %r is not Apache-2.0 (tooncraft "
            "per listing; contract only, host "
            "outside)" % (d.get("licence"),),
            "declare Apache-2.0; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = tooncraft_compile(
            d.get("title"), d.get("symbols"),
            d.get("bones"), d.get("poses"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("tooncraft-invalid-input", "error", str(exc),
            "declare a rig the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"symbols": st["symbols"],
                 "bones": st["bones"],
                 "poses": st["poses"],
                 "frames": st["frames"],
                 "max_depth": st["max_depth"],
                 "sha256": proof["sha256"]}
        if st["no_symbols"] or st["no_bones"]:
            add("tooncraft-no-rig", "error",
                "no symbols or no bones declared",
                "declare the symbol/bone rig",
                "tracked")
        if st["no_poses"]:
            add("tooncraft-no-poses", "error",
                "no keyframe poses declared",
                "declare at least one pose", "posed")
        if st["duplicate_symbols"] \
                or st["duplicate_bones"]:
            add("tooncraft-duplicate-id", "error",
                "duplicate symbol/bone id(s) %s %s"
                % (st["duplicate_symbols"],
                   st["duplicate_bones"]),
                "one id per symbol and bone", "tracked")
        if st["orphans"]:
            add("tooncraft-orphan", "error",
                "bone(s) %s parent an unknown bone"
                % (st["orphans"],),
                "parent every bone to a declared bone "
                "or a root", "rigged")
        if st["cycles"]:
            add("tooncraft-cycle", "error",
                "bone parent cycle: %s"
                % (st["cycles"],),
                "break the parent cycle", "rigged")
        if st["unknown_symbols"]:
            add("tooncraft-unknown-symbol", "error",
                "bone(s) %s bind an unknown symbol"
                % (st["unknown_symbols"],),
                "bind only declared symbols", "rigged")
        if st["unknown_pose_bones"]:
            add("tooncraft-unknown-pose-bone", "error",
                "pose(s) angle unknown bone(s) %s"
                % (st["unknown_pose_bones"],),
                "angle only declared bones", "posed")
        if st["joint_violation_count"]:
            add("tooncraft-joint-limit", "error",
                "%d frame(s) break declared joint "
                "limits, first %s"
                % (st["joint_violation_count"],
                   st["joint_violations"][:1]),
                "keep poses inside min_deg..max_deg",
                "limited")
        if st["outside_poses"]:
            add("tooncraft-pose-outside", "error",
                "pose(s) at %s outside the timeline"
                % (st["outside_poses"],),
                "keep poses inside the duration",
                "posed")
        if st["caption_coverage"] < 0.5:
            add("tooncraft-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled_symbols"] \
                or st["unlabelled_poses"]:
            add("tooncraft-unlabelled", "warning",
                "unlabelled symbol(s) %s pose(s) %s"
                % (st["unlabelled_symbols"],
                   st["unlabelled_poses"]),
                "label every symbol and pose",
                "tracked")
        if st["unused_symbols"]:
            add("tooncraft-unused-symbol", "warning",
                "symbol(s) %s bound to no bone"
                % (st["unused_symbols"],),
                "bind or drop unused symbols", "rigged")
        if st["unposed_bones"]:
            add("tooncraft-unposed", "warning",
                "bone(s) %s never posed (rest angle "
                "held)" % (st["unposed_bones"],),
                "pose every bone or accept the hold",
                "posed")
        if len(st["roots"]) > 1:
            add("tooncraft-multi-root", "warning",
                "%d root bones %s"
                % (len(st["roots"]), st["roots"]),
                "one rig root, or accept separate "
                "rigs", "rigged")
        if st["max_depth"] > 8:
            add("tooncraft-deep-chain", "warning",
                "bone chain depth %d" % st["max_depth"],
                "flatten deep chains", "rigged")
        if st["fast_captions"]:
            add("tooncraft-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("tooncraft-out-of-order", "warning",
                "%d pose(s) out of time order"
                % st["out_of_order"],
                "sort the pose list", "posed")
        if st["duplicate_pose_times"]:
            add("tooncraft-duplicate-pose-time",
                "warning",
                "%d duplicate pose time(s)"
                % st["duplicate_pose_times"],
                "one pose per time", "posed")
        if complete:
            if rendered != proof:
                add("tooncraft-rendered-mismatch",
                    "error",
                    "rendered rig compile differs from "
                    "tooncraft_compile output",
                    "ship tooncraft_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TOONCRAFT_STATUSES:
        add("tooncraft-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("tooncraft-output-failed", "error",
            "tooncraft marked failed",
            "recompile the rig; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "tooncraft", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "tooncraft",
        ("board", "licence", "title", "symbols",
         "bones", "poses", "duration_s"),
        _compile_kwargs)


def tooncraft_plan(d):
    """Plan the tooncraft gate. ``d`` is {"board":
    {"name"}, "licence": "Apache-2.0", "title",
    "symbols", "bones", "poses", "duration_s",
    "fps", "width", "height", "root_x", "root_y",
    "captions", "rendered": <tooncraft_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("tooncraft", _normalise,
                      _evaluate, d)


def tooncraft_check(plan):
    """Validate a :func:`tooncraft_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("tooncraft", "a", _evaluate,
                       tooncraft_coverage, plan)


def tooncraft_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(tooncraft_check,
                        tooncraft_text, plan)


def tooncraft_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("tooncraft", tooncraft_check,
                      plan)


def tooncraft_coverage():
    """The seven tooncraft guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles declared symbols/bones/poses to
    per-frame forward kinematics, joint-limit
    checks and rig proofs itself; the tooncraft
    host (Apache-2.0 per listing, contract only)
    and any host file write stay outside."""
    return _gate_coverage(TOONCRAFT_GUARANTEES, [
        ("declared", "covered",
         "board, Apache-2.0 licence"),
        ("tracked", "covered",
         "symbols/bones declared"),
        ("rigged", "covered",
         "roots, depth, orphan/cycle/unknown"),
        ("posed", "covered",
         "pose interpolation, forward kinematics"),
        ("limited", "covered",
         "joint limits, angle ranges"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    symbols, bones, poses, duration_s} فيُجمَّع
    البناء هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "tooncraft needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("symbols") is None \
                or bundle.get("bones") is None \
                or bundle.get("poses") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "tooncraft needs rendered, or "
                "title+symbols+bones+poses+duration_s")
        bundle["rendered"] = tooncraft_compile(
            bundle["title"], bundle["symbols"],
            bundle["bones"], bundle["poses"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tooncraft_report(
        tooncraft_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة رموز وعظام السيل: رموز معلنة قابلة "
        "لإعادة الاستخدام (حجم ونقطة ارتكاز) "
        "مربوطة بشجرة عظام، ووضعيات مفتاحية "
        "بزوايا محلية تُستكمل لكل إطار وتُحلّ "
        "بحركية أمامية، والجذور وعمق السلسلة "
        "والمؤثرات الطرفية وإعادة استخدام الرموز "
        "ومدى الزوايا تُقاس، واليتيم والدورة "
        "والمرجع المجهول وانتهاك حد المفصل "
        "يحظرون، وتغطية التعليقات تُقاس، وورقة "
        "PNG وخريطة SVG وفصول وبيان قبل الشحن "
        "(tooncraft symbol bone rig pose forward "
        "kinematics joint limit end effector)",
        "board{name}, licence, title, symbols, "
        "bones, poses, duration_s, fps?, width?, "
        "height?, root_x?, root_y?, captions?, "
        "rendered? | title+symbols+bones+poses+"
        "duration_s, accepted?"),
}
