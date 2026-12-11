"""بوابة مجموعات التحريك الإجرائية (film.spookygroup).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``spookygroup`` في القلم الحي (run 134،
579c6b2..04726e7): أجزاء معلنة (معرّف/عنوان/أب/
محور) ومجموعات إجرائية (sway/bob/drift/spin/
pulse بسعة وفترة وطور ونافذة وتخفيف) تُجمَّع هنا
محليًا إلى تحويلات دقيقة لكل إطار، محلية وعالمية
عبر سلسلة الآباء، مع قياس التعارضات على نفس
الجزء+الخاصية في نوافذ متداخلة، والذروات،
والأجزاء الساكنة، وتغطية النوافذ والتعليقات.
نموذج SpookyGhost2D/SpookyGhost مدروس منها
(MIT حسب القائمة فقط، رخصة غير موثقة كما دوّن
القلم؛ المضيف نفسه غير مضمّن) — عقد فقط، لا
مضيف ولا كود منسوخ، ولا يُدّعى أن رسم سبرايت أو
كتابة ملفات مضيف حقيقية نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـspookygroup في الوردة):
``film.vecavatar`` إيماءات أفاتار بإطارات
مفتاحية؛ ``film.layerforge`` تقسيم رسمة لطبقات
هيكل؛ ``film.cosprite`` سبرايتات متزامنة؛ لا شيء
قبلها جمّع مجموعات إجرائية على أجزاء معلنة إلى
تحويلات لكل إطار مع كشف تعارض خاصية.

- :func:`spookygroup_compile` تجميع التحويلات.
- :func:`spookygroup_at` تحويلات مستوفاة عند زمن.
- :func:`spookygroup_png_bytes` ورقة التحويلات PNG.
- :func:`spookygroup_svg_text` مسارات الدوران SVG.
- :func:`spookygroup_chapters_text` فصول المجموعات.
- :func:`spookygroup_manifest_text` بيان التجميع.
- البوابة ``spookygroup_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, parts, groups, duration_s, captions, fps,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف SpookyGhost2D/SpookyGhost (MIT
حسب القائمة فقط، غير موثقة، عقد فقط) ورسم
السبرايت وكتابة ملفات المضيف يبقون خارجًا؛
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

CAPABILITY = "film.spookygroup"

SPOOKYGROUP_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(SpookyGhost2D/SpookyGhost MIT per listing only, "
     "licence unverified; host stays outside, no code "
     "copied)"),
    ("parts", "every declared part has one id, a label, "
     "a pivot and a known acyclic parent; roots, depth "
     "and static parts measured"),
    ("groups", "procedural groups declare a known kind "
     "and easing, known target parts, amplitude, period "
     "and phase; unknown targets and unused groups "
     "measured"),
    ("compiled", "groups compile deterministically into "
     "exact per-frame local and world transforms at the "
     "declared fps; same part+property conflicts in "
     "overlapping windows measured"),
    ("timed", "group windows stay inside the timeline "
     "and their union coverage is measured"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half block"),
    ("rendered", "transform sheet, SVG traces, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
SPOOKYGROUP_STATUSES = ("completed", "failed")
SPOOKYGROUP_MAX_ITEMS = 65536
SPOOKYGROUP_KINDS = ("sway", "bob", "drift", "spin",
                     "pulse")
SPOOKYGROUP_EASINGS = ("linear", "smoothstep", "sine")
SPOOKYGROUP_PROPERTY = {"sway": "rotation_deg",
                        "spin": "rotation_deg",
                        "bob": "dy", "drift": "dx",
                        "pulse": "scale"}
SPOOKYGROUP_DEFAULT_AMPLITUDE = {"sway": 6.0, "bob": 12.0,
                                 "drift": 12.0,
                                 "spin": 360.0,
                                 "pulse": 0.08}
SPOOKYGROUP_LARGE_AMPLITUDE = {"sway": 30.0, "bob": 80.0,
                               "drift": 80.0,
                               "spin": 720.0,
                               "pulse": 0.35}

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
            or len(value) > SPOOKYGROUP_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _union_seconds(spans, duration):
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


def _part_rows(parts):
    rows = []
    for index, item in enumerate(parts or []):
        if not isinstance(item, dict):
            raise ValueError("part must be a dict")
        pid = str(item.get("id") or "").strip()
        if not pid:
            raise ValueError("part needs id")
        parent = str(item.get("parent") or "").strip() \
            or None
        pivot = item.get("pivot") or [0, 0]
        if isinstance(pivot, dict):
            px, py = pivot.get("x", 0), pivot.get("y", 0)
        elif isinstance(pivot, (list, tuple)) \
                and len(pivot) == 2:
            px, py = pivot
        else:
            raise ValueError("part pivot must be [x, y]")
        rows.append({
            "index": index, "id": pid,
            "label": str(item.get("label")
                         or "").strip(),
            "parent": parent,
            "pivot": [round(_num(px, "pivot x"), 3),
                      round(_num(py, "pivot y"), 3)]})
    return rows


def _hierarchy(part_rows, by_id, order_in):
    unknown_parents = sorted({
        row["parent"] for row in part_rows
        if row["parent"] and row["parent"] not in by_id})
    children = {pid: [] for pid in order_in}
    for pid in order_in:
        parent = by_id[pid]["parent"]
        if parent in by_id and parent != pid:
            children[parent].append(pid)
    depth, in_cycle = {}, []
    for pid in order_in:
        seen, node, steps = set(), pid, 0
        while node in by_id \
                and by_id[node]["parent"] in by_id:
            if node in seen:
                in_cycle.append(pid)
                break
            seen.add(node)
            node = by_id[node]["parent"]
            steps += 1
        depth[pid] = steps
    roots = [pid for pid in order_in
             if not by_id[pid]["parent"]
             or by_id[pid]["parent"] not in by_id]
    compile_order = sorted(
        order_in,
        key=lambda p: (depth[p], order_in.index(p)))
    return (unknown_parents, children, depth,
            sorted(set(in_cycle)), roots, compile_order)


def _group_rows(groups, by_id, duration):
    rows = []
    unknown_kinds, unknown_easings = set(), set()
    unknown_parts, duplicate_targets = [], []
    for index, item in enumerate(groups or []):
        if not isinstance(item, dict):
            raise ValueError("group must be a dict")
        gid = str(item.get("id") or "").strip()
        if not gid:
            raise ValueError("group needs id")
        kind = str(item.get("kind") or "sway") \
            .strip().lower()
        if kind not in SPOOKYGROUP_KINDS:
            unknown_kinds.add(kind or "(empty)")
        easing = str(item.get("easing") or "linear") \
            .strip().lower()
        if easing not in SPOOKYGROUP_EASINGS:
            unknown_easings.add(easing or "(empty)")
        targets = item.get("targets")
        if targets is None and item.get("target"):
            targets = [item.get("target")]
        if targets is None:
            targets = []
        if not isinstance(targets, (list, tuple)):
            raise ValueError(
                "group targets must be a list")
        targets = [str(t or "").strip() for t in targets]
        seen_t = set()
        for target in targets:
            if target in seen_t:
                duplicate_targets.append(
                    "%s:%s" % (gid, target))
            seen_t.add(target)
            if target not in by_id:
                unknown_parts.append(
                    "%s:%s" % (gid, target or "?"))
        known_targets = []
        for target in targets:
            if target in by_id \
                    and target not in known_targets:
                known_targets.append(target)
        amplitude = _num(
            item.get("amplitude",
                     SPOOKYGROUP_DEFAULT_AMPLITUDE.get(
                         kind, 1.0)), "amplitude")
        period = _num(item.get("period_s", 2.0),
                      "period_s")
        if period <= 0:
            raise ValueError("period_s must be positive")
        phase = _num(item.get("phase", 0.0), "phase")
        start = _num(item.get("start_s", 0.0), "start_s")
        end = _num(item.get("end_s", duration), "end_s")
        if end <= start:
            raise ValueError(
                "group window needs start < end")
        rows.append({
            "index": index, "id": gid,
            "label": str(item.get("label")
                         or "").strip(),
            "kind": kind, "easing": easing,
            "property": SPOOKYGROUP_PROPERTY.get(kind),
            "targets": targets,
            "known_targets": known_targets,
            "amplitude": round(amplitude, 6),
            "period_s": round(period, 6),
            "phase": round(phase, 6),
            "phase_norm": round(phase % 1.0, 6),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "cycles": round((end - start) / period, 6)})
    return (rows, unknown_kinds, unknown_easings,
            unknown_parts, duplicate_targets)


def _conflicts(group_rows):
    found = []
    for i, a in enumerate(group_rows):
        for b in group_rows[i + 1:]:
            if not a["property"] \
                    or a["property"] != b["property"]:
                continue
            overlap = min(a["end_s"], b["end_s"]) \
                - max(a["start_s"], b["start_s"])
            if overlap <= 0:
                continue
            for target in sorted(
                    set(a["known_targets"])
                    & set(b["known_targets"])):
                found.append({
                    "part": target,
                    "property": a["property"],
                    "groups": [a["id"], b["id"]],
                    "overlap_s": round(overlap, 6)})
    return found


def _ease(name, u):
    if name == "smoothstep":
        return u * u * (3.0 - 2.0 * u)
    if name == "sine":
        return 0.5 - 0.5 * math.cos(math.pi * u)
    return u


def _group_value(group, t):
    cycles = (t - group["start_s"]) \
        / group["period_s"] + group["phase_norm"]
    whole = math.floor(cycles)
    eased = _ease(group["easing"], cycles - whole)
    if group["kind"] == "spin":
        return group["amplitude"] * (whole + eased)
    wave = math.sin(2.0 * math.pi * eased)
    if group["kind"] == "pulse":
        return 1.0 + group["amplitude"] * wave
    return group["amplitude"] * wave


def _frames(group_rows, by_id, order_in, compile_order,
            in_cycle, duration, fps):
    frame_count = int(round(duration * fps)) + 1
    frames = []
    peaks = {pid: {"rotation_deg": 0.0, "dx": 0.0,
                   "dy": 0.0, "scale_deviation": 0.0}
             for pid in order_in}
    for frame in range(frame_count):
        t = min(frame / fps, duration)
        local = {pid: {"rotation_deg": 0.0, "dx": 0.0,
                       "dy": 0.0, "scale": 1.0,
                       "groups": []}
                 for pid in order_in}
        for group in group_rows:
            if group["kind"] not in SPOOKYGROUP_KINDS \
                    or group["easing"] \
                    not in SPOOKYGROUP_EASINGS:
                continue
            if not group["start_s"] <= t \
                    <= group["end_s"]:
                continue
            value = _group_value(group, t)
            for target in group["known_targets"]:
                local[target][group["property"]] = value
                local[target]["groups"].append(group["id"])
        transforms = {}
        for pid in compile_order:
            row = local[pid]
            parent = by_id[pid]["parent"]
            if parent in transforms \
                    and pid not in in_cycle:
                prow = transforms[parent]
                world = {
                    "world_rotation_deg": round(
                        prow["world_rotation_deg"]
                        + row["rotation_deg"], 6),
                    "world_dx": round(
                        prow["world_dx"] + row["dx"], 6),
                    "world_dy": round(
                        prow["world_dy"] + row["dy"], 6),
                    "world_scale": round(
                        prow["world_scale"]
                        * row["scale"], 6)}
            else:
                world = {
                    "world_rotation_deg": round(
                        row["rotation_deg"], 6),
                    "world_dx": round(row["dx"], 6),
                    "world_dy": round(row["dy"], 6),
                    "world_scale": round(row["scale"], 6)}
            transforms[pid] = {
                "rotation_deg": round(
                    row["rotation_deg"], 6),
                "dx": round(row["dx"], 6),
                "dy": round(row["dy"], 6),
                "scale": round(row["scale"], 6),
                "groups": list(row["groups"])}
            transforms[pid].update(world)
            peak = peaks[pid]
            peak["rotation_deg"] = max(
                peak["rotation_deg"],
                abs(row["rotation_deg"]))
            peak["dx"] = max(peak["dx"], abs(row["dx"]))
            peak["dy"] = max(peak["dy"], abs(row["dy"]))
            peak["scale_deviation"] = max(
                peak["scale_deviation"],
                abs(row["scale"] - 1.0))
        frames.append({"frame": frame, "t": round(t, 6),
                       "transforms": transforms})
    for peak in peaks.values():
        for key in peak:
            peak[key] = round(peak[key], 6)
    return frame_count, frames, peaks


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
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6),
                     "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    return rows, _union_seconds(spans, duration), fast


def spookygroup_compile(title, parts, groups,
                        duration_s, captions=None,
                        fps=30):
    """Compile a procedural-animation-group contract:
    declared parts (id/label/parent/pivot) plus
    procedural groups (kind sway/bob/drift/spin/pulse
    over target parts, amplitude, period, phase,
    window, easing) become exact per-frame local and
    parent-composed world transforms at the declared
    fps, measuring unknown parts/kinds, parent cycles,
    same part+property conflicts in overlapping
    windows, amplitude/period sanity, phase
    normalisation, animated/static coverage, per-part
    peaks and caption coverage. Structural problems
    raise; contract violations are measured in stats
    for the gate."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("spookygroup title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s out of range")
    fps = _num(fps, "fps")
    if fps <= 0 or fps > 240:
        raise ValueError("fps must be in (0, 240]")
    if duration * fps > 200000:
        raise ValueError("frame budget exceeded")
    for name, value in (("parts", parts),
                        ("groups", groups),
                        ("captions", captions)):
        _check_list(name, value)

    part_rows = _part_rows(parts)
    by_id = {}
    for row in part_rows:
        by_id.setdefault(row["id"], row)
    order_in = [row["id"] for row in part_rows
                if by_id[row["id"]] is row]
    (unknown_parents, children, depth, in_cycle,
     roots, compile_order) = _hierarchy(
         part_rows, by_id, order_in)
    (group_rows, unknown_kinds, unknown_easings,
     unknown_parts, duplicate_targets) = _group_rows(
         groups, by_id, duration)
    conflicts = _conflicts(group_rows)
    frame_count, frames, peaks = _frames(
        group_rows, by_id, order_in, compile_order,
        in_cycle, duration, fps)

    animated = sorted({
        target for group in group_rows
        if group["kind"] in SPOOKYGROUP_KINDS
        for target in group["known_targets"]})
    static_parts = [pid for pid in order_in
                    if pid not in animated]
    window_covered = _union_seconds(
        [(g["start_s"], g["end_s"]) for g in group_rows],
        duration)
    caption_rows, covered, fast = _caption_rows(
        captions, duration)
    labels = {}
    for row in [by_id[p] for p in order_in] + group_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": round(fps, 6),
        "parts": part_rows, "groups": group_rows,
        "frames": frames, "captions": caption_rows,
        "stats": {
            "parts": len(part_rows),
            "groups": len(group_rows),
            "frames": frame_count,
            "roots": roots, "depth": depth,
            "max_depth": max(depth.values())
            if depth else 0,
            "children": children,
            "animated_parts": animated,
            "static_parts": static_parts,
            "part_coverage": round(
                len(animated) / len(order_in), 6)
            if order_in else 0.0,
            "unused_groups": [
                g["id"] for g in group_rows
                if not g["known_targets"]],
            "conflicts": conflicts,
            "conflict_count": len(conflicts),
            "peaks": peaks,
            "window_coverage": round(
                window_covered / duration, 6),
            "timeline_outside": any(
                g["start_s"] < 0
                or g["end_s"] > duration
                for g in group_rows),
            "duplicate_parts": _duplicates(part_rows),
            "duplicate_groups": _duplicates(group_rows),
            "duplicate_targets": sorted(
                set(duplicate_targets)),
            "unknown_kinds": sorted(unknown_kinds),
            "unknown_easings": sorted(unknown_easings),
            "unknown_parts": sorted(set(unknown_parts)),
            "unknown_parents": unknown_parents,
            "parent_cycle": in_cycle,
            "invalid_amplitudes": [
                g["id"] for g in group_rows
                if g["amplitude"] < 0],
            "large_amplitudes": [
                g["id"] for g in group_rows
                if g["kind"]
                in SPOOKYGROUP_LARGE_AMPLITUDE
                and abs(g["amplitude"])
                > SPOOKYGROUP_LARGE_AMPLITUDE[g["kind"]]],
            "fast_periods": [
                g["id"] for g in group_rows
                if g["period_s"] < 0.25],
            "aliasing_periods": [
                g["id"] for g in group_rows
                if g["period_s"] < 2.0 / fps],
            "slow_periods": [
                g["id"] for g in group_rows
                if g["period_s"] > duration],
            "phase_wraps": [
                g["id"] for g in group_rows
                if not 0.0 <= g["phase"] < 1.0],
            "unlabelled": [
                r["id"] for r in
                [by_id[p] for p in order_in] + group_rows
                if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast,
            "no_parts": not part_rows,
            "no_groups": not group_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def spookygroup_at(title, parts, groups, duration_s,
                   time_s, **kwargs):
    """Interpolated transforms + active groups at one
    time; out-of-range refused."""
    req = spookygroup_compile(title, parts, groups,
                              duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    frames = req["frames"]
    pos = t * req["fps"]
    lo = min(int(pos), len(frames) - 1)
    hi = min(lo + 1, len(frames) - 1)
    span = frames[hi]["t"] - frames[lo]["t"]
    frac = (t - frames[lo]["t"]) / span if span else 0.0
    transforms = {}
    for pid, row in frames[lo]["transforms"].items():
        other = frames[hi]["transforms"][pid]
        transforms[pid] = {
            key: round(row[key]
                       + (other[key] - row[key]) * frac,
                       6)
            for key in ("rotation_deg", "dx", "dy",
                        "scale", "world_rotation_deg",
                        "world_dx", "world_dy",
                        "world_scale")}
    active = [g["id"] for g in req["groups"]
              if g["start_s"] <= t <= g["end_s"]
              and g["kind"] in SPOOKYGROUP_KINDS]
    return {"t": round(t, 6), "frame": lo,
            "frame_frac": round(frac, 6),
            "active_groups": active,
            "transforms": transforms}


def spookygroup_chapters_text(title, parts, groups,
                              duration_s, **kwargs):
    """One chapter line per group window + part peaks."""
    req = spookygroup_compile(title, parts, groups,
                              duration_s, **kwargs)
    st = req["stats"]
    rows = []
    for group in req["groups"]:
        rows.append(
            "group %s %.3f..%.3fs %s %s amp %g period "
            "%.3fs phase %.3f %s targets %s"
            % (group["id"], group["start_s"],
               group["end_s"], group["kind"],
               group["label"], group["amplitude"],
               group["period_s"], group["phase_norm"],
               group["easing"],
               ",".join(group["known_targets"])))
    for part in req["parts"]:
        peak = st["peaks"].get(part["id"], {})
        rows.append(
            "  part %s parent %s peak rot %.3f dx %.3f "
            "dy %.3f scale-dev %.3f"
            % (part["id"], part["parent"] or "root",
               peak.get("rotation_deg", 0.0),
               peak.get("dx", 0.0), peak.get("dy", 0.0),
               peak.get("scale_deviation", 0.0)))
    return "\n".join(rows) + ("\n" if rows else "")


def spookygroup_manifest_text(title, parts, groups,
                              duration_s, **kwargs):
    """Part/group manifest with compile accounting."""
    req = spookygroup_compile(title, parts, groups,
                              duration_s, **kwargs)
    st = req["stats"]
    rows = ["# spookygroup %s %.3fs @%g %d parts %d "
            "groups %d frames animated %d/%d conflicts "
            "%d captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               req["fps"], st["parts"], st["groups"],
               st["frames"], len(st["animated_parts"]),
               st["parts"], st["conflict_count"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for part in req["parts"]:
        rows.append(
            "part %s parent %s pivot %g,%g %s"
            % (part["id"], part["parent"] or "root",
               part["pivot"][0], part["pivot"][1],
               part["label"]))
    for group in req["groups"]:
        rows.append(
            "group %s %s amp %g period %.3fs phase %.3f "
            "%.3f..%.3fs %s -> %s %s"
            % (group["id"], group["kind"],
               group["amplitude"], group["period_s"],
               group["phase_norm"], group["start_s"],
               group["end_s"], group["easing"],
               ",".join(group["known_targets"]),
               group["label"]))
    rows.append(
        "static %s unused %s conflicts %d window %.0f%%"
        % (st["static_parts"] or "none",
           st["unused_groups"] or "none",
           st["conflict_count"],
           100 * st["window_coverage"]))
    return "\n".join(rows) + "\n"


def spookygroup_png_bytes(title, parts, groups,
                          duration_s, **kwargs):
    """Transform sheet: group windows, rotation traces."""
    from PIL import Image, ImageDraw
    req = spookygroup_compile(title, parts, groups,
                              duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "spookygroup %s: %d parts %d groups %d "
              "frames @%g conflicts %d"
              % (req["title"], st["parts"],
                 st["groups"], st["frames"],
                 req["fps"], st["conflict_count"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 0.001)
    y = 56
    for i, group in enumerate(req["groups"][:8]):
        x0 = 30 + 1040 * max(group["start_s"], 0) / total
        x1 = 30 + 1040 * min(group["end_s"], total) \
            / total
        draw.rectangle(
            [x0, y, max(x1, x0 + 4), y + 18],
            fill=_PALETTE_RGB[i % len(_PALETTE_RGB)])
        draw.text((x0 + 4, y + 3),
                  "%s %s" % (group["id"], group["kind"]),
                  fill=(20, 20, 28))
        y += 24
    part_ids = [p["id"] for p in req["parts"]][:8]
    row_h = max(36, min(56,
                        300 // max(len(part_ids), 1)))
    top = y + 16
    for i, pid in enumerate(part_ids):
        cy = top + i * row_h + row_h // 2
        draw.line([(30, cy), (1070, cy)],
                  fill=(60, 60, 76), width=1)
        peak = max(st["peaks"][pid]["rotation_deg"], 1.0)
        points = []
        for frame in req["frames"]:
            value = frame["transforms"][pid][
                "rotation_deg"]
            points.append((
                30 + 1040 * frame["t"] / total,
                cy - (row_h / 2.0 - 4) * value / peak))
        if len(points) > 1:
            draw.line(
                points,
                fill=_PALETTE_RGB[i % len(_PALETTE_RGB)],
                width=2)
        draw.text((34, cy - row_h // 2 + 2),
                  "%s peak rot %.1f dx %.1f dy %.1f"
                  % (pid,
                     st["peaks"][pid]["rotation_deg"],
                     st["peaks"][pid]["dx"],
                     st["peaks"][pid]["dy"]),
                  fill=(230, 230, 238))
    notes = [
        "animated %s static %s"
        % (",".join(st["animated_parts"])[:44],
           st["static_parts"] or "none"),
        "window coverage %.0f%% captions %.0f%% "
        "conflicts %d"
        % (100 * st["window_coverage"],
           100 * st["caption_coverage"],
           st["conflict_count"]),
        "spookygroup sha %s" % req["sha256"][:16]]
    y = 540
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def spookygroup_svg_text(title, parts, groups,
                         duration_s, **kwargs):
    """Group windows + per-part rotation traces as SVG."""
    req = spookygroup_compile(title, parts, groups,
                              duration_s, **kwargs)
    st = req["stats"]
    total = max(req["duration_s"], 0.001)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="520">',
           '<rect width="1100" height="520" '
           'fill="#181820"/>']
    y = 16
    for i, group in enumerate(req["groups"][:8]):
        x0 = 30 + 1040 * max(group["start_s"], 0) / total
        x1 = 30 + 1040 * min(group["end_s"], total) \
            / total
        out.append(
            '<rect id="group-%s" x="%.1f" y="%d" '
            'width="%.1f" height="18" fill="%s"/>'
            % (group["id"], x0, y, max(x1 - x0, 4),
               _PALETTE_HEX[i % len(_PALETTE_HEX)]))
        out.append(
            '<text x="%.1f" y="%d" fill="#14141c" '
            'font-size="11">%s %s</text>'
            % (x0 + 4, y + 13, group["id"],
               group["kind"]))
        y += 24
    part_ids = [p["id"] for p in req["parts"]][:8]
    row_h = max(30, min(48,
                        260 // max(len(part_ids), 1)))
    top = y + 18
    for i, pid in enumerate(part_ids):
        cy = top + i * row_h + row_h // 2
        peak = max(st["peaks"][pid]["rotation_deg"], 1.0)
        points = " ".join(
            "%.1f,%.1f"
            % (30 + 1040 * frame["t"] / total,
               cy - (row_h / 2.0 - 4)
               * frame["transforms"][pid]["rotation_deg"]
               / peak)
            for frame in req["frames"][::max(
                1, len(req["frames"]) // 240)])
        out.append(
            '<polyline id="part-%s-rotation" points="%s" '
            'fill="none" stroke="%s"/>'
            % (pid, points,
               _PALETTE_HEX[i % len(_PALETTE_HEX)]))
        out.append(
            '<text x="34" y="%d" fill="#e6e6ee" '
            'font-size="11">%s peak %.1f</text>'
            % (cy - row_h // 2 + 11, pid,
               st["peaks"][pid]["rotation_deg"]))
    out.append(
        '<text x="30" y="490" fill="#b4f0c8" '
        'font-size="13">spookygroup %s: %d parts, %d '
        'groups, %d frames, conflicts %d</text>'
        % (req["title"], st["parts"], st["groups"],
           st["frames"], st["conflict_count"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "fps": d.get("fps", 30)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("spookygroup-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("spookygroup-licence", "error",
            "licence %r is not contract-only "
            "(SpookyGhost2D/SpookyGhost MIT per listing "
            "only, licence unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = spookygroup_compile(
            d.get("title"), d.get("parts"),
            d.get("groups"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("spookygroup-invalid-input", "error",
            str(exc),
            "declare parts/groups the compiler can hold",
            "parts")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"parts": st["parts"],
                 "groups": st["groups"],
                 "frames": st["frames"],
                 "animated_parts":
                     st["animated_parts"],
                 "conflict_count": st["conflict_count"],
                 "sha256": proof["sha256"]}
        if st["no_parts"]:
            add("spookygroup-no-parts", "error",
                "no parts declared",
                "declare the animated parts", "parts")
        if st["no_groups"]:
            add("spookygroup-no-groups", "error",
                "no procedural groups declared",
                "declare sway/bob/drift/spin/pulse "
                "groups", "groups")
        if st["duplicate_parts"] \
                or st["duplicate_groups"]:
            add("spookygroup-duplicate-id", "error",
                "duplicate part(s) %s group(s) %s"
                % (st["duplicate_parts"],
                   st["duplicate_groups"]),
                "one id per part and group", "parts")
        if st["unknown_kinds"] or st["unknown_easings"]:
            add("spookygroup-unknown-kind", "error",
                "unknown kind(s) %s easing(s) %s"
                % (st["unknown_kinds"],
                   st["unknown_easings"]),
                "use declared kinds and easings",
                "groups")
        if st["unknown_parts"]:
            add("spookygroup-unknown-part", "error",
                "group(s) target undeclared part(s): %s"
                % (st["unknown_parts"],),
                "target only declared parts", "groups")
        if st["unknown_parents"]:
            add("spookygroup-unknown-parent", "error",
                "part(s) parented to undeclared "
                "part(s): %s" % (st["unknown_parents"],),
                "parent only declared parts", "parts")
        if st["parent_cycle"]:
            add("spookygroup-parent-cycle", "error",
                "part(s) in a parent cycle: %s"
                % (st["parent_cycle"],),
                "break the parent cycle", "parts")
        if st["conflicts"]:
            add("spookygroup-property-conflict", "error",
                "%d same part+property conflict(s) in "
                "overlapping windows: %s"
                % (st["conflict_count"],
                   st["conflicts"][:4]),
                "one group per part+property at a time",
                "compiled")
        if st["invalid_amplitudes"]:
            add("spookygroup-invalid-amplitude", "error",
                "negative amplitude in group(s): %s"
                % (st["invalid_amplitudes"],),
                "amplitude is a magnitude; use phase to "
                "flip", "groups")
        if st["aliasing_periods"]:
            add("spookygroup-period-aliasing", "error",
                "period under two frames in group(s): %s"
                % (st["aliasing_periods"],),
                "slow the period or raise fps", "groups")
        if st["timeline_outside"]:
            add("spookygroup-timeline-outside", "error",
                "group window(s) outside the %.3fs piece"
                % proof["duration_s"],
                "keep windows inside the duration",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("spookygroup-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("spookygroup-unlabelled", "warning",
                "unlabelled part/group id(s) %s"
                % (st["unlabelled"],),
                "label every part and group", "parts")
        if st["static_parts"]:
            add("spookygroup-static-part", "warning",
                "part(s) no group animates: %s"
                % (st["static_parts"],),
                "animate or drop static parts", "parts")
        if st["unused_groups"]:
            add("spookygroup-unused-group", "warning",
                "group(s) targeting no known part: %s"
                % (st["unused_groups"],),
                "target a declared part or drop the "
                "group", "groups")
        if st["large_amplitudes"]:
            add("spookygroup-large-amplitude", "warning",
                "amplitude past the calm limit in "
                "group(s): %s" % (st["large_amplitudes"],),
                "calm the amplitude", "groups")
        if st["fast_periods"]:
            add("spookygroup-fast-period", "warning",
                "period under 0.25s in group(s): %s"
                % (st["fast_periods"],),
                "slow the oscillation", "groups")
        if st["slow_periods"]:
            add("spookygroup-slow-period", "warning",
                "period longer than the piece in "
                "group(s): %s" % (st["slow_periods"],),
                "shorten the period to complete a cycle",
                "groups")
        if st["phase_wraps"]:
            add("spookygroup-phase-wrap", "warning",
                "phase outside [0, 1) normalised in "
                "group(s): %s" % (st["phase_wraps"],),
                "declare phase as a cycle fraction",
                "groups")
        if st["duplicate_targets"]:
            add("spookygroup-duplicate-target", "warning",
                "part targeted twice by one group: %s"
                % (st["duplicate_targets"],),
                "list each target once", "groups")
        if st["duplicate_labels"]:
            add("spookygroup-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per part and group", "parts")
        if st["groups"] and st["window_coverage"] < 0.99:
            add("spookygroup-window-gap", "warning",
                "group windows cover only %.0f%% of the "
                "piece" % (100 * st["window_coverage"]),
                "cover the whole duration or accept "
                "stillness", "timed")
        if st["fast_captions"]:
            add("spookygroup-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("spookygroup-rendered-mismatch",
                    "error",
                    "rendered spookygroup compile "
                    "differs from spookygroup_compile "
                    "output",
                    "ship spookygroup_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SPOOKYGROUP_STATUSES:
        add("spookygroup-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("spookygroup-output-failed", "error",
            "spookygroup marked failed",
            "recompile the groups; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "spookygroup", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "spookygroup",
        ("board", "licence", "title", "parts",
         "groups", "duration_s"),
        _compile_kwargs)


def spookygroup_plan(d):
    """Plan the spookygroup gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "parts", "groups", "duration_s", "captions",
    "fps", "rendered": <spookygroup_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("spookygroup", _normalise,
                      _evaluate, d)


def spookygroup_check(plan):
    """Validate a :func:`spookygroup_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("spookygroup", "a",
                       _evaluate,
                       spookygroup_coverage, plan)


def spookygroup_report(plan):
    """Gate result + per-code counts for one rig."""
    return _gate_report(spookygroup_check,
                        spookygroup_text, plan)


def spookygroup_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("spookygroup",
                      spookygroup_check, plan)


def spookygroup_coverage():
    """The seven spookygroup guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared parts/groups itself (per-frame local
    and world transforms, conflicts, peaks, caption
    coverage); the procedural-animation host
    (SpookyGhost2D/SpookyGhost MIT per listing only,
    licence unverified, contract only), sprite drawing
    and host file write stay outside."""
    return _gate_coverage(
        SPOOKYGROUP_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("parts", "covered",
             "parents, pivots, static parts"),
            ("groups", "covered",
             "kinds, easings, targets, periods"),
            ("compiled", "covered",
             "per-frame transforms, conflicts, peaks"),
            ("timed", "covered",
             "windows inside, union coverage"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    parts, groups, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "spookygroup needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("parts") is None \
                or bundle.get("groups") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "spookygroup needs rendered, or "
                "title+parts+groups+duration_s")
        bundle["rendered"] = spookygroup_compile(
            bundle["title"], bundle["parts"],
            bundle["groups"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = spookygroup_report(
        spookygroup_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مجموعات التحريك الإجرائية: أجزاء "
        "معلنة بمحاور وآباء ومجموعات sway/bob/"
        "drift/spin/pulse بسعة وفترة وطور ونافذة "
        "وتخفيف تُجمَّع إلى تحويلات دقيقة لكل إطار "
        "محلية وعالمية عبر سلسلة الآباء، وتعارض "
        "نفس الجزء+الخاصية في نوافذ متداخلة "
        "والدوري والمجهول وخارج الخط يحظرون، "
        "والذروات والأجزاء الساكنة وتغطية النوافذ "
        "والتعليقات تُقاس، وورقة PNG ومسارات SVG "
        "وفصول وبيان قبل الشحن (spookygroup "
        "procedural animation group sway bob drift "
        "spin pulse part pivot transform conflict)",
        "board{name}, licence, title, parts, "
        "groups, duration_s, captions?, fps?, "
        "rendered? | title+parts+groups+duration_s, "
        "accepted?"),
}
