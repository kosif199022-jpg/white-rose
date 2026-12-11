"""بوابة جسر الهيكل العظمي (film.rigbridge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``rigbridge`` في القلم الحي (run164): عقد
تبادل هيكل عظمي معلن — عظام بهرمية أب واحد
وجذر وحيد وعمق محسوب، وفتحات slots بترتيب
رسم فريد، وأغلفة skins مرفقاتها تسمي فتحات
معلنة، وحركات بمفاتيح (عظمة/وقت أو إطار/
دوران/x/y) تُستوفى حتميًا إلى وضعية، وصيغة
تصدير spine_json/spine_binary/dragonbones/
gif/png_seq مع أطلس معلن، ومجسّات معلنة
{animation, time/frame, expect_bones} تُتحقق
ضد الوضعية المقيّمة فعليًا، وتغطية تعليقات
مقاسة. نموذج iamgatz/Bone-2D مدروس منها
(MIT، محرر هيكل عظمي ثنائي الأبعاد في
المتصفح: تصدير Spine يُفحص ضد وقت التشغيل،
واستيراد DragonBones، وقشر بصل وتجهيز
تلقائي كما دوّن القلم؛ عقد فقط، المضيف
خارجًا) — لا مضيف ولا كود ولا نص مضمّن، ولا
يُدّعى أن محرر المضيف أو تجهيزه التلقائي أو
كتابة ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث rigbridge وBone-2D وiamgatz في
white_rose لم يجد شيئًا): ``film.poseguide``
أدلة وضعيات، و``film.frameeval`` تقييم إطار
نقي لوثيقة طبقات، وrig.solve_sequence حل
هيكل؛ لا شيء قبلها عقد تبادل عظام/فتحات/
أغلفة/حركات بصيغة تصدير وأطلس ومجسّات
وضعية متحققة.

- :func:`rigbridge_compile` تجميع العقد.
- :func:`rigbridge_at` وضعية مقيّمة عند زمن.
- :func:`rigbridge_export_json_text` تصدير JSON.
- :func:`rigbridge_export_csv_text` تصدير CSV.
- :func:`rigbridge_png_bytes` ورقة هيكل PNG.
- :func:`rigbridge_svg_text` كتل عظام SVG.
- :func:`rigbridge_chapters_text` تقرير عظام
  markdown مجمع بالعمق.
- :func:`rigbridge_manifest_text` بيان الهيكل.
- البوابة ``rigbridge_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, bones, slots, skins, animations,
  duration_s, format, project_format, atlas,
  probes, captions, fps, width, height,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Bone-2D (MIT، عقد فقط)
ومحرره وتجهيزه التلقائي وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا
محليًا.
"""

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

CAPABILITY = "film.rigbridge"

RIGBRIDGE_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (iamgatz/Bone-2D, MIT, "
     "browser 2D skeletal editor model: Spine "
     "export checked against the runtime, "
     "DragonBones import, onion skins and "
     "auto-rig; house pattern contract-only, "
     "host outside, no code or text copied, "
     "and a claimed non-contract licence "
     "blocks)"),
    ("bones", "every bone is declared with "
     "id, label, parent, length and rotation; "
     "exactly one root, every parent reference "
     "known, no parent cycles, depth computed "
     "from the root, duplicate bone ids and "
     "malformed bones block, unlabelled bones "
     "and leaf bones carrying no slot warn"),
    ("slots", "every slot is declared with "
     "id, label, bone, attachment and a "
     "unique draw order; slots naming unknown "
     "bones, duplicate slot ids and duplicate "
     "draw orders block, so the declared draw "
     "order is a total order the exporter can "
     "reproduce exactly"),
    ("skins", "every skin is declared with "
     "id, label and attachments naming "
     "declared slots; attachments naming "
     "unknown slots and duplicate skin ids "
     "block, skins no animation uses warn, "
     "and the first skin is the default skin"),
    ("animations", "every animation is "
     "declared with id, label, duration and "
     "keys carrying bone, time or frame, "
     "rotation, x and y; keys naming unknown "
     "bones, duplicate keys, keys or "
     "animations outside their duration and "
     "duplicate animation ids block, and the "
     "pose at any time is interpolated "
     "deterministically between keys"),
    ("interchange", "the export format is "
     "spine_json, spine_binary, dragonbones, "
     "gif or png_seq against the declared "
     "project format, with the texture atlas "
     "declared; unknown formats and a missing "
     "atlas block, and declared probes "
     "{animation, time or frame, expect_bones} "
     "are verified against the actually "
     "evaluated pose, any mismatch blocks"),
    ("exports", "totals are measured, not "
     "asserted: bones, slots, skins, "
     "animations, keys, leaves, max depth, "
     "attachments, probes passed and failed, "
     "fps, width, height and total frames, "
     "with caption coverage and reading speed "
     "measured and captions under half "
     "blocking; the bone report grouped by "
     "depth, sheet, SVG, manifest and export "
     "JSON/CSV are compiled deterministically "
     "and hashed"),
)
RIGBRIDGE_STATUSES = ("completed", "failed")
RIGBRIDGE_MAX_ITEMS = 65536
RIGBRIDGE_FORMATS = ("spine_json", "spine_binary",
                     "dragonbones", "gif",
                     "png_seq")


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


def _state(bones, slots, skins, animations,
           animation, time_s, skin=None):
    """Deterministic evaluated pose at one time."""
    import hashlib as _hashlib
    import json as _json
    anim = None
    for row in animations:
        if row["id"] == animation:
            anim = row
            break
    if anim is None:
        raise ValueError("unknown animation %r"
                         % (animation,))
    keys_by_bone = {}
    for key in anim["keys"]:
        keys_by_bone.setdefault(
            key["bone"], []).append(key)
    for keys in keys_by_bone.values():
        keys.sort(key=lambda k: k["time_s"])
    local = {}
    for bone in bones:
        keys = keys_by_bone.get(bone["id"], [])
        cur = {"rotation": bone["rotation"],
               "x": bone["x"], "y": bone["y"]}
        if keys:
            if time_s <= keys[0]["time_s"]:
                picked = keys[0]
                cur = {"rotation": picked["rotation"],
                       "x": picked["x"],
                       "y": picked["y"]}
            elif time_s >= keys[-1]["time_s"]:
                picked = keys[-1]
                cur = {"rotation": picked["rotation"],
                       "x": picked["x"],
                       "y": picked["y"]}
            else:
                for first, second in zip(
                        keys, keys[1:]):
                    if first["time_s"] <= time_s \
                            < second["time_s"]:
                        span = second["time_s"] \
                            - first["time_s"]
                        t = (time_s
                             - first["time_s"]) / span
                        cur = {
                            field: round(
                                first[field]
                                + (second[field]
                                   - first[field]) * t,
                                6)
                            for field in ("rotation",
                                          "x", "y")}
                        break
        local[bone["id"]] = {
            field: round(cur[field], 6)
            for field in ("rotation", "x", "y")}
    by_id = {b["id"]: b for b in bones if b["id"]}

    def _world(bone_id, seen):
        if bone_id in seen or bone_id not in by_id:
            return 0.0
        bone = by_id[bone_id]
        total = local[bone_id]["rotation"]
        if bone["parent"]:
            total += _world(bone["parent"],
                            seen | {bone_id})
        return round(total, 6)

    pose = []
    for bone in bones:
        entry = {"id": bone["id"],
                 "label": bone["label"],
                 "parent": bone["parent"],
                 "depth": bone["depth"],
                 "length": bone["length"]}
        entry.update(local[bone["id"]])
        entry["world_rotation"] = _world(
            bone["id"], set())
        pose.append(entry)
    skin_row = None
    wanted = skin or anim.get("skin") or (
        skins[0]["id"] if skins else None)
    for row in skins:
        if row["id"] == wanted:
            skin_row = row
            break
    attachments = skin_row["attachments"] \
        if skin_row else {}
    slot_rows = []
    for slot in sorted(slots,
                       key=lambda s: s["draw_order"]):
        slot_rows.append({
            "id": slot["id"], "bone": slot["bone"],
            "draw_order": slot["draw_order"],
            "attachment": attachments.get(
                slot["id"], slot["attachment"])})
    state = {"animation": animation,
             "time_s": round(time_s, 6),
             "skin": wanted,
             "bones": pose,
             "bone_ids": [b["id"] for b in pose],
             "slots": slot_rows}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def rigbridge_compile(title, bones, slots, skins,
                      animations, duration_s,
                      format="spine_json",
                      project_format="bone-2d",
                      atlas=None, probes=None,
                      captions=None, fps=30,
                      width=1080, height=1920):
    """Compile a declared skeletal rig contract.

    Searched first: poseguide holds pose
    guides, frameeval holds pure frame
    evaluation and rig.solve_sequence holds
    rig solving, but nothing held a skeletal
    interchange contract: a declared bone
    hierarchy with exactly one root and
    computed depth, slots with a unique draw
    order, skins whose attachments name
    declared slots, animations whose keys
    interpolate into a deterministic pose, a
    declared Spine / DragonBones / gif /
    png-sequence export format with its
    texture atlas, and probes verified
    against the evaluated pose. Structural
    problems raise; contract violations are
    measured. Duplicate ids, unknown
    references, parent cycles, a root count
    other than one, duplicate draw orders or
    keys, keys/probes/animations outside
    their duration, unknown formats, a
    missing atlas and probe mismatches block;
    unlabelled items, leaf bones with no
    slot and unused skins warn."""
    import hashlib as _hashlib
    if not isinstance(title, str) or not title.strip():
        raise ValueError("rigbridge title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("bones", bones),
                        ("slots", slots),
                        ("skins", skins),
                        ("animations", animations),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > RIGBRIDGE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)
    fmt = str(format or "").strip().lower() \
        .replace("-", "_").replace(" ", "_")
    project = str(project_format or "").strip()
    atlas_name = str(atlas or "").strip()
    bad_format = [] if fmt in RIGBRIDGE_FORMATS \
        else [fmt or "?"]
    if not project:
        bad_format.append("project:?")
    if not atlas_name:
        bad_format.append("atlas:?")
    fps_n = _num(fps, "fps")
    width_n = _num(width, "width")
    height_n = _num(height, "height")
    if fps_n < 1 or fps_n > 240 \
            or fps_n != int(fps_n):
        bad_format.append("fps:%s" % (fps,))
    if width_n < 16 or width_n > 16384 \
            or width_n != int(width_n):
        bad_format.append("width:%s" % (width,))
    if height_n < 16 or height_n > 16384 \
            or height_n != int(height_n):
        bad_format.append("height:%s" % (height,))
    total_frames = int(round(duration * fps_n)) \
        if fps_n == int(fps_n) and fps_n >= 1 else 0

    bone_rows, bad_bones = [], []
    for bone in bones or []:
        if not isinstance(bone, dict):
            raise ValueError("bone must be a dict")
        iid = str(bone.get("id") or "").strip()
        label = str(bone.get("label")
                    or bone.get("title") or "").strip()
        parent = str(bone.get("parent") or "").strip() \
            or None
        length = round(_num(
            bone.get("length", 0), "bone length"), 6)
        rotation = round(_num(
            bone.get("rotation", 0),
            "bone rotation"), 6)
        x = round(_num(bone.get("x", 0), "bone x"), 6)
        y = round(_num(bone.get("y", 0), "bone y"), 6)
        bad = bool(not iid or length < 0
                   or (parent and length <= 0)
                   or parent == iid)
        if bad:
            bad_bones.append(iid or "?")
        bone_rows.append({
            "id": iid, "label": label,
            "parent": parent, "length": length,
            "rotation": rotation, "x": x, "y": y,
            "depth": -1})
    bone_ids = {r["id"] for r in bone_rows if r["id"]}
    by_id = {}
    for row in bone_rows:
        by_id.setdefault(row["id"], row)
    unknown_refs = []
    for row in bone_rows:
        if row["parent"] \
                and row["parent"] not in bone_ids:
            unknown_refs.append(
                "bone:%s->%s" % (row["id"],
                                 row["parent"]))
    roots = [r["id"] for r in bone_rows
             if not r["parent"]]
    cycles = []
    for row in bone_rows:
        seen, cur, depth = set(), row, 0
        while cur is not None and cur["parent"]:
            if cur["id"] in seen:
                cycles.append(row["id"])
                depth = -1
                break
            seen.add(cur["id"])
            cur = by_id.get(cur["parent"])
            if cur is None:
                depth = -1
                break
            depth += 1
        row["depth"] = depth
    children = {r["id"]: 0 for r in bone_rows}
    for row in bone_rows:
        if row["parent"] in children:
            children[row["parent"]] += 1
    leaves = [r["id"] for r in bone_rows
              if children.get(r["id"], 0) == 0]

    slot_rows, bad_slots = [], []
    for slot in slots or []:
        if not isinstance(slot, dict):
            raise ValueError("slot must be a dict")
        iid = str(slot.get("id") or "").strip()
        label = str(slot.get("label")
                    or slot.get("title") or "").strip()
        bone_ref = str(slot.get("bone") or "").strip()
        attachment = str(
            slot.get("attachment") or "").strip()
        order_n = _num(
            slot.get("draw_order"), "slot draw_order")
        bad = bool(not iid or not bone_ref
                   or not attachment
                   or order_n != int(order_n)
                   or order_n < 0)
        if bad:
            bad_slots.append(iid or "?")
        if bone_ref and bone_ref not in bone_ids:
            unknown_refs.append(
                "slot:%s->%s" % (iid or "?", bone_ref))
        slot_rows.append({
            "id": iid, "label": label,
            "bone": bone_ref,
            "attachment": attachment,
            "draw_order": int(order_n)
            if order_n == int(order_n) else order_n})
    slot_ids = {r["id"] for r in slot_rows if r["id"]}

    skin_rows, bad_skins = [], []
    for skin in skins or []:
        if not isinstance(skin, dict):
            raise ValueError("skin must be a dict")
        iid = str(skin.get("id") or "").strip()
        label = str(skin.get("label")
                    or skin.get("title") or "").strip()
        raw = skin.get("attachments") or {}
        attachments = {}
        if isinstance(raw, dict):
            items = sorted(raw.items())
        elif isinstance(raw, (list, tuple)):
            items = []
            for entry in raw:
                if isinstance(entry, dict):
                    items.append((
                        entry.get("slot"),
                        entry.get("attachment")))
                else:
                    items.append((entry, entry))
        else:
            raise ValueError(
                "skin attachments must be a dict "
                "or list")
        for slot_ref, attach in items:
            slot_ref = str(slot_ref or "").strip()
            attach = str(attach or "").strip()
            attachments[slot_ref] = attach
            if slot_ref not in slot_ids:
                unknown_refs.append(
                    "skin:%s->%s" % (iid or "?",
                                     slot_ref))
        bad = bool(not iid or not attachments
                   or not all(attachments.values()))
        if bad:
            bad_skins.append(iid or "?")
        skin_rows.append({
            "id": iid, "label": label,
            "attachments": dict(sorted(
                attachments.items()))})
    skin_ids = {r["id"] for r in skin_rows if r["id"]}

    anim_rows, bad_animations = [], []
    duplicate_keys, keys_outside = [], []
    animations_outside = []
    for anim in animations or []:
        if not isinstance(anim, dict):
            raise ValueError("animation must be a dict")
        iid = str(anim.get("id") or "").strip()
        label = str(anim.get("label")
                    or anim.get("title") or "").strip()
        anim_dur = round(_num(
            anim.get("duration_s"),
            "animation duration_s"), 6)
        skin_ref = str(anim.get("skin") or "").strip() \
            or None
        if skin_ref and skin_ref not in skin_ids:
            unknown_refs.append(
                "animation:%s->skin:%s"
                % (iid or "?", skin_ref))
        raw_keys = anim.get("keys") or []
        if not isinstance(raw_keys, (list, tuple)):
            raise ValueError("keys must be a list")
        keys, seen_keys = [], {}
        bad = bool(not iid or anim_dur <= 0
                   or not raw_keys)
        for key in raw_keys:
            if not isinstance(key, dict):
                raise ValueError("key must be a dict")
            bone_ref = str(key.get("bone")
                           or "").strip()
            if key.get("time_s") is not None:
                time_s = _num(
                    key.get("time_s"), "key time_s")
            elif key.get("frame") is not None:
                frame_n = _num(
                    key.get("frame"), "key frame")
                time_s = frame_n / fps_n \
                    if fps_n else -1.0
            else:
                raise ValueError(
                    "key needs time_s or frame")
            rest = by_id.get(bone_ref, {})
            entry = {
                "bone": bone_ref,
                "time_s": round(time_s, 6),
                "rotation": round(_num(
                    key.get("rotation",
                            rest.get("rotation", 0)),
                    "key rotation"), 6),
                "x": round(_num(
                    key.get("x", rest.get("x", 0)),
                    "key x"), 6),
                "y": round(_num(
                    key.get("y", rest.get("y", 0)),
                    "key y"), 6)}
            if not bone_ref:
                bad = True
            elif bone_ref not in bone_ids:
                unknown_refs.append(
                    "key:%s->%s" % (iid or "?",
                                    bone_ref))
            marker = (bone_ref, entry["time_s"])
            seen_keys[marker] = \
                seen_keys.get(marker, 0) + 1
            if not 0 <= time_s <= anim_dur + 1e-9:
                keys_outside.append(
                    "%s:%s@%s" % (iid or "?",
                                  bone_ref, time_s))
            keys.append(entry)
        for (bone_ref, time_s), count in sorted(
                seen_keys.items()):
            if count > 1:
                duplicate_keys.append(
                    "%s:%s@%s" % (iid or "?",
                                  bone_ref, time_s))
        keys.sort(key=lambda k: (k["time_s"],
                                 k["bone"]))
        if anim_dur > duration + 1e-9:
            animations_outside.append(iid or "?")
        if bad:
            bad_animations.append(iid or "?")
        anim_rows.append({
            "id": iid, "label": label,
            "duration_s": anim_dur,
            "skin": skin_ref, "keys": keys})
    anim_ids = {r["id"] for r in anim_rows if r["id"]}

    probe_rows, probe_unknown = [], []
    probe_mismatches, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("probe must be a dict")
        anim_ref = str(probe.get("animation")
                       or "").strip()
        if probe.get("time_s") is not None:
            time_s = _num(
                probe.get("time_s"), "probe time_s")
        elif probe.get("frame") is not None:
            frame_n = _num(
                probe.get("frame"), "probe frame")
            time_s = frame_n / fps_n if fps_n else -1.0
        else:
            raise ValueError(
                "probe needs time_s or frame")
        expect = probe.get("expect_bones") or {}
        if not isinstance(expect, (dict, list, tuple)):
            raise ValueError(
                "expect_bones must be a dict or list")
        if anim_ref not in anim_ids:
            probe_unknown.append(
                "animation:%s" % (anim_ref or "?"))
        expect_ids = list(expect) if isinstance(
            expect, dict) else [str(v or "").strip()
                                for v in expect]
        for ref in expect_ids:
            if ref not in bone_ids:
                probe_unknown.append(ref or "?")
        anim = next((r for r in anim_rows
                     if r["id"] == anim_ref), None)
        inside = bool(anim is not None
                      and 0 <= time_s
                      <= anim["duration_s"] + 1e-9)
        if not inside:
            probe_outside.append(
                "%s@%s" % (anim_ref or "?", time_s))
        passed = False
        actual = {}
        if inside:
            state = _state(
                bone_rows, slot_rows, skin_rows,
                anim_rows, anim_ref, time_s)
            pose = {b["id"]: b
                    for b in state["bones"]}
            if isinstance(expect, dict):
                passed = True
                for ref, fields in expect.items():
                    if ref not in pose \
                            or not isinstance(
                                fields, dict):
                        passed = False
                        continue
                    actual[ref] = {
                        f: pose[ref].get(f)
                        for f in fields}
                    for field, want in fields.items():
                        want_n = _num(
                            want, "probe expect")
                        if field not in pose[ref] \
                                or abs(pose[ref][field]
                                       - want_n) > 1e-6:
                            passed = False
            else:
                passed = all(ref in pose
                             for ref in expect_ids)
                actual = {"bones": sorted(
                    ref for ref in expect_ids
                    if ref in pose)}
            if not passed:
                probe_mismatches.append(
                    "%s@%s" % (anim_ref,
                               round(time_s, 6)))
        probe_rows.append({
            "animation": anim_ref,
            "time_s": round(time_s, 6),
            "expect_bones": expect,
            "actual": actual,
            "passed": passed})

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _num(scene.get("start_s"),
                     "caption start_s")
        end = _num(scene.get("end_s"),
                   "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "").strip()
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
            if value or value == 0:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items()
                      if v > 1)

    depth_rollup = {}
    for row in bone_rows:
        mine = depth_rollup.setdefault(
            str(row["depth"]),
            {"bones": 0, "leaves": 0, "slots": 0})
        mine["bones"] += 1
        if row["id"] in leaves:
            mine["leaves"] += 1
    slot_bones = {r["bone"] for r in slot_rows}
    for row in slot_rows:
        bone = by_id.get(row["bone"])
        if bone is not None:
            depth_rollup[str(bone["depth"])]["slots"] \
                += 1
    labels_by_text = {}
    for kind, rows in (("bone", bone_rows),
                       ("slot", slot_rows),
                       ("skin", skin_rows),
                       ("animation", anim_rows)):
        for row in rows:
            if row["label"]:
                labels_by_text.setdefault(
                    row["label"].lower(), []).append(
                        "%s:%s" % (kind, row["id"]))
    used_skins = {r["skin"] for r in anim_rows
                  if r["skin"]}
    if skin_rows:
        used_skins.add(skin_rows[0]["id"])
    duplicate_bones = _dups([r["id"]
                             for r in bone_rows])
    duplicate_slots = _dups([r["id"]
                             for r in slot_rows])
    duplicate_skins = _dups([r["id"]
                             for r in skin_rows])
    duplicate_animations = _dups(
        [r["id"] for r in anim_rows])
    duplicate_draw_order = _dups(
        [r["draw_order"] for r in slot_rows])
    probes_passed = sum(
        1 for r in probe_rows if r["passed"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "format": fmt,
        "project_format": project,
        "atlas": atlas_name,
        "fps": int(fps_n),
        "width": int(width_n),
        "height": int(height_n),
        "total_frames": total_frames,
        "bones": bone_rows,
        "slots": slot_rows,
        "skins": skin_rows,
        "animations": anim_rows,
        "probes": probe_rows,
        "captions": caption_rows,
        "stats": {
            "bones": len(bone_rows),
            "slots": len(slot_rows),
            "skins": len(skin_rows),
            "animations": len(anim_rows),
            "keys": sum(len(r["keys"])
                        for r in anim_rows),
            "leaves": len(leaves),
            "roots": roots,
            "root": roots[0] if len(roots) == 1
            else None,
            "max_depth": max(
                [r["depth"] for r in bone_rows],
                default=-1),
            "attachments": sum(
                len(r["attachments"])
                for r in skin_rows),
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows)
                - probes_passed,
            "total_frames": total_frames,
            "expected_frames": total_frames,
            "depth_rollup": depth_rollup,
            "bad_format": bad_format,
            "bad_bones": sorted(set(bad_bones)),
            "bad_slots": sorted(set(bad_slots)),
            "bad_skins": sorted(set(bad_skins)),
            "bad_animations": sorted(
                set(bad_animations)),
            "duplicate_bones": duplicate_bones,
            "duplicate_slots": duplicate_slots,
            "duplicate_skins": duplicate_skins,
            "duplicate_animations":
                duplicate_animations,
            "duplicate_draw_order":
                duplicate_draw_order,
            "duplicate_keys": duplicate_keys,
            "unknown_refs": sorted(
                set(unknown_refs)),
            "cycles": sorted(set(cycles)),
            "keys_outside": keys_outside,
            "animations_outside":
                animations_outside,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(
                set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [
                "%s:%s" % (kind, r["id"])
                for kind, rows in (
                    ("bone", bone_rows),
                    ("slot", slot_rows),
                    ("skin", skin_rows),
                    ("animation", anim_rows))
                for r in rows if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "leaf_no_slot": [
                leaf for leaf in leaves
                if leaf not in slot_bones],
            "unused_skins": [
                r["id"] for r in skin_rows
                if r["id"] not in used_skins],
            "fps": int(fps_n),
            "width": int(width_n),
            "height": int(height_n),
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_bones": not bone_rows,
            "ship_ready": bool(
                bone_rows and slot_rows
                and skin_rows and anim_rows
                and len(roots) == 1
                and not bad_format
                and not bad_bones and not bad_slots
                and not bad_skins
                and not bad_animations
                and not duplicate_bones
                and not duplicate_slots
                and not duplicate_skins
                and not duplicate_animations
                and not duplicate_draw_order
                and not duplicate_keys
                and not unknown_refs
                and not cycles
                and not keys_outside
                and not animations_outside
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    import json as _json
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def rigbridge_at(title, bones, slots, skins,
                 animations, duration_s,
                 animation, time_s, **kwargs):
    """Evaluated pose at one animation time:
    every bone's interpolated local rotation,
    x and y, its depth and world rotation, and
    the slots in draw order with the active
    skin's attachments, hashed; times outside
    the animation are refused. Evaluating the
    same time twice, or after other times,
    returns the identical pose."""
    skin = kwargs.pop("skin", None)
    req = rigbridge_compile(
        title, bones, slots, skins, animations,
        duration_s, **kwargs)
    time_n = _num(time_s, "time_s")
    anim = next((r for r in req["animations"]
                 if r["id"] == animation), None)
    if anim is None:
        raise ValueError("unknown animation %r"
                         % (animation,))
    if not 0 <= time_n <= anim["duration_s"] + 1e-9:
        raise ValueError(
            "time %r outside [0, %s] for %s"
            % (time_s, anim["duration_s"], animation))
    state = _state(
        req["bones"], req["slots"], req["skins"],
        req["animations"], animation, time_n,
        skin=skin)
    state["title"] = req["title"]
    state["format"] = req["format"]
    state["atlas"] = req["atlas"]
    state["summary"] = {
        "bones": req["stats"]["bones"],
        "slots": req["stats"]["slots"],
        "skins": req["stats"]["skins"],
        "animations": req["stats"]["animations"],
        "keys": req["stats"]["keys"],
        "max_depth": req["stats"]["max_depth"],
        "probes_passed":
            req["stats"]["probes_passed"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def rigbridge_export_json_text(
        title, bones, slots, skins, animations,
        duration_s, **kwargs):
    """Skeletal interchange export as JSON
    text, bones grouped by depth plus every
    bone, slot, skin, animation and probe
    row."""
    import json as _json
    req = rigbridge_compile(
        title, bones, slots, skins, animations,
        duration_s, **kwargs)
    st = req["stats"]
    grouped = {}
    for depth in sorted(st["depth_rollup"],
                        key=lambda d: int(d)):
        grouped[depth] = [
            dict(r) for r in req["bones"]
            if str(r["depth"]) == depth]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "format": req["format"],
               "project_format":
                   req["project_format"],
               "atlas": req["atlas"],
               "bones": st["bones"],
               "slots": st["slots"],
               "skins": st["skins"],
               "animations": st["animations"],
               "keys": st["keys"],
               "leaves": st["leaves"],
               "max_depth": st["max_depth"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "total_frames": st["total_frames"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_depth": grouped,
               "bone_rows": req["bones"],
               "slot_rows": req["slots"],
               "skin_rows": req["skins"],
               "animation_rows": req["animations"],
               "probe_rows": req["probes"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def rigbridge_export_csv_text(
        title, bones, slots, skins, animations,
        duration_s, **kwargs):
    """One row per bone as CSV, plus a totals
    row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(rigbridge_export_json_text(
        title, bones, slots, skins, animations,
        duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["bone", "label", "parent",
                     "depth", "length", "rotation",
                     "slots", "keys"])
    slot_count = {}
    for row in payload["slot_rows"]:
        slot_count[row["bone"]] = \
            slot_count.get(row["bone"], 0) + 1
    key_count = {}
    for anim in payload["animation_rows"]:
        for key in anim["keys"]:
            key_count[key["bone"]] = \
                key_count.get(key["bone"], 0) + 1
    for row in payload["bone_rows"]:
        writer.writerow(
            [row["id"], row["label"],
             row["parent"] or "", row["depth"],
             row["length"], row["rotation"],
             slot_count.get(row["id"], 0),
             key_count.get(row["id"], 0)])
    writer.writerow(
        ["total", payload["format"],
         payload["project_format"], payload["bones"],
         payload["slots"], payload["skins"],
         payload["animations"], payload["keys"]])
    return buffer.getvalue()


def rigbridge_chapters_text(
        title, bones, slots, skins, animations,
        duration_s, **kwargs):
    """Bone report markdown grouped by depth:
    one heading per depth, one line per bone
    naming its parent, length and rotation,
    then slots, skins, animations and every
    probe verdict."""
    req = rigbridge_compile(
        title, bones, slots, skins, animations,
        duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# rigbridge bones %s %s"
                % (req["title"], req["format"])]
    for depth in sorted(st["depth_rollup"],
                        key=lambda d: int(d)):
        roll = st["depth_rollup"][depth]
        out_rows.append(
            "## depth %s (%d bones, %d leaves, "
            "%d slots)"
            % (depth, roll["bones"],
               roll["leaves"], roll["slots"]))
        mine = [r for r in req["bones"]
                if str(r["depth"]) == depth]
        for row in mine:
            out_rows.append(
                "- %s %s parent %s length %s "
                "rotation %s"
                % (row["id"], row["label"],
                   row["parent"] or "-",
                   row["length"], row["rotation"]))
    for slot in sorted(req["slots"],
                       key=lambda s: s["draw_order"]):
        out_rows.append(
            "slot %d %s %s bone %s attachment %s"
            % (slot["draw_order"], slot["id"],
               slot["label"], slot["bone"],
               slot["attachment"]))
    for skin in req["skins"]:
        out_rows.append(
            "skin %s %s attachments %d"
            % (skin["id"], skin["label"],
               len(skin["attachments"])))
    for anim in req["animations"]:
        out_rows.append(
            "animation %s %s %.3fs keys %d skin %s"
            % (anim["id"], anim["label"],
               anim["duration_s"], len(anim["keys"]),
               anim["skin"] or "default"))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%s expect %s passed %s"
            % (probe["animation"], probe["time_s"],
               probe["expect_bones"],
               probe["passed"]))
    out_rows.append(
        "bones %d slots %d skins %d animations "
        "%d keys %d max_depth %d probes %d/%d "
        "captions %.0f%%"
        % (st["bones"], st["slots"], st["skins"],
           st["animations"], st["keys"],
           st["max_depth"], st["probes_passed"],
           st["probes"],
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def rigbridge_manifest_text(
        title, bones, slots, skins, animations,
        duration_s, **kwargs):
    """Rig manifest with every bone, slot,
    skin, animation and probe row."""
    req = rigbridge_compile(
        title, bones, slots, skins, animations,
        duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# rigbridge %s %.3fs %s project "
                "%s atlas %s %d bones slots %d "
                "skins %d animations %d keys %d "
                "max_depth %d probes %d/%d ship "
                "%s captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["format"],
                   req["project_format"],
                   req["atlas"], st["bones"],
                   st["slots"], st["skins"],
                   st["animations"], st["keys"],
                   st["max_depth"],
                   st["probes_passed"],
                   st["probes"], st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for depth in sorted(st["depth_rollup"]):
        roll = st["depth_rollup"][depth]
        out_rows.append(
            "depth %s bones %d leaves %d slots %d"
            % (depth, roll["bones"],
               roll["leaves"], roll["slots"]))
    for row in req["bones"]:
        out_rows.append(
            "bone %s %s parent %s depth %d "
            "length %s rotation %s"
            % (row["id"], row["label"],
               row["parent"] or "-", row["depth"],
               row["length"], row["rotation"]))
    for slot in sorted(req["slots"],
                       key=lambda s: s["draw_order"]):
        out_rows.append(
            "slot %s %s bone %s attachment %s "
            "draw %d"
            % (slot["id"], slot["label"],
               slot["bone"], slot["attachment"],
               slot["draw_order"]))
    for anim in req["animations"]:
        out_rows.append(
            "animation %s %s %.3fs keys %d"
            % (anim["id"], anim["label"],
               anim["duration_s"],
               len(anim["keys"])))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%s passed %s"
            % (probe["animation"], probe["time_s"],
               probe["passed"]))
    out_rows.append(
        "roots %s cycles %s unknown %s "
        "duplicate-draw %s probe-mismatch %s"
        % (st["roots"] or "none",
           st["cycles"] or "none",
           st["unknown_refs"] or "none",
           st["duplicate_draw_order"] or "none",
           st["probe_mismatches"] or "none"))
    return "\n".join(out_rows) + "\n"


def rigbridge_png_bytes(
        title, bones, slots, skins, animations,
        duration_s, **kwargs):
    """Rig sheet: one block per depth, bone
    ticks under it, and the evaluated pose at
    the middle of the first animation."""
    import io as _io
    from PIL import Image, ImageDraw
    req = rigbridge_compile(
        title, bones, slots, skins, animations,
        duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "rigbridge %s: %s project %s atlas "
              "%s %d bones ship %s"
              % (req["title"], req["format"],
                 req["project_format"],
                 req["atlas"], st["bones"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "slots %d skins %d animations %d "
              "keys %d max_depth %d probes %d/%d"
              % (st["slots"], st["skins"],
                 st["animations"], st["keys"],
                 st["max_depth"],
                 st["probes_passed"], st["probes"]),
              fill=(200, 210, 230))
    depths = sorted(st["depth_rollup"],
                    key=lambda d: int(d))[:8]
    width = 128.0
    x = 30.0
    palette = [(53, 165, 140), (233, 196, 106),
               (120, 130, 160), (154, 134, 200),
               (42, 157, 143), (231, 111, 81),
               (90, 100, 128), (180, 180, 195)]
    for index, depth in enumerate(depths):
        roll = st["depth_rollup"][depth]
        fill = palette[index % len(palette)]
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), "depth %s" % depth,
                  fill=(24, 24, 32))
        draw.text((x + 6, 128),
                  "bones %d" % roll["bones"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  "leaves %d" % roll["leaves"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  "slots %d" % roll["slots"],
                  fill=(24, 24, 32))
        mine = [r for r in req["bones"]
                if str(r["depth"]) == depth]
        for tick, row in enumerate(mine[:4]):
            tx = x + 6 + tick * 22
            draw.rectangle(
                [tx, 226, tx + 16, 240],
                fill=(24, 24, 32))
        x += width
    y = 290
    if req["animations"]:
        first = req["animations"][0]
        pose = _state(
            req["bones"], req["slots"],
            req["skins"], req["animations"],
            first["id"], first["duration_s"] / 2.0)
        for row in pose["bones"][:8]:
            draw.text((30, y),
                      "%s %s depth %d rot %.1f "
                      "world %.1f x %.1f y %.1f"
                      % (row["id"][:12],
                         row["label"][:24],
                         row["depth"],
                         row["rotation"],
                         row["world_rotation"],
                         row["x"], row["y"]),
                      fill=(220, 220, 232))
            y += 22
        note = ("pose %s@%.2fs skin %s slots %s "
                "captions %.0f%%"
                % (first["id"],
                   first["duration_s"] / 2.0,
                   pose["skin"],
                   ",".join(s["id"]
                            for s in pose["slots"]),
                   100 * st["caption_coverage"]))
    else:
        note = "no animations declared"
    notes = [note,
             "rigbridge sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def rigbridge_svg_text(
        title, bones, slots, skins, animations,
        duration_s, **kwargs):
    """Bone blocks coloured by depth as SVG."""
    req = rigbridge_compile(
        title, bones, slots, skins, animations,
        duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    palette = ["#35a58c", "#e9c46a", "#7882a0",
               "#9a86c8", "#2a9d8f", "#e76f51",
               "#5a6480", "#b4b4c3"]
    x = 50.0
    for row in req["bones"][:10]:
        width = 104.0
        fill = palette[max(row["depth"], 0)
                       % len(palette)]
        out.append(
            '<rect id="bone-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12, fill))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s d%d</text>'
            % (x + 4, row["id"][:12],
               row["depth"]))
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">len %s rot %s</text>'
            % (x + 4, row["length"],
               row["rotation"]))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">rigbridge %s: %s, %d '
        'bones, probes %d/%d</text>'
        % (req["title"], req["format"],
           req["stats"]["bones"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"format": d.get("format", "spine_json"),
            "project_format": d.get(
                "project_format", "bone-2d"),
            "atlas": d.get("atlas"),
            "probes": d.get("probes"),
            "captions": d.get("captions"),
            "fps": d.get("fps", 30),
            "width": d.get("width", 1080),
            "height": d.get("height", 1920)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("rigbridge-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("rigbridge-licence", "error",
            "licence %r is not contract-only "
            "(iamgatz/Bone-2D, MIT, browser 2D "
            "skeletal editor model; house "
            "pattern contract-only, host "
            "outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = rigbridge_compile(
            d.get("title"), d.get("bones"),
            d.get("slots"), d.get("skins"),
            d.get("animations"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("rigbridge-invalid-input", "error",
            str(exc),
            "declare a rig the compiler can hold",
            "bones")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"bones": st["bones"],
                 "slots": st["slots"],
                 "skins": st["skins"],
                 "animations": st["animations"],
                 "keys": st["keys"],
                 "max_depth": st["max_depth"],
                 "probes_passed":
                     st["probes_passed"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_bones"] or not st["slots"] \
                or not st["skins"] \
                or not st["animations"]:
            add("rigbridge-empty", "error",
                "bones, slots, skins and "
                "animations must all be declared",
                "declare the whole rig",
                "bones")
        if st["bad_format"]:
            add("rigbridge-format", "error",
                "declared format/project/atlas/"
                "fps/size %s is not spine_json/"
                "spine_binary/dragonbones/gif/"
                "png_seq with a project format, "
                "a declared atlas and sane fps "
                "and frame size"
                % (st["bad_format"],),
                "declare an export format, the "
                "project format, the atlas, fps, "
                "width and height honestly",
                "interchange")
        duplicates = (
            st["duplicate_bones"]
            + st["duplicate_slots"]
            + st["duplicate_skins"]
            + st["duplicate_animations"])
        if duplicates:
            add("rigbridge-duplicate-id", "error",
                "duplicate id %s" % (duplicates,),
                "one id per bone, slot, skin "
                "and animation",
                "bones")
        if st["duplicate_draw_order"]:
            add("rigbridge-duplicate-draw-order",
                "error",
                "duplicate draw order(s) %s"
                % (st["duplicate_draw_order"],),
                "one slot per draw order",
                "slots")
        if st["duplicate_keys"]:
            add("rigbridge-duplicate-key",
                "error",
                "duplicate key(s) %s"
                % (st["duplicate_keys"],),
                "one key per bone per time",
                "animations")
        if len(st["roots"]) != 1 or st["cycles"]:
            add("rigbridge-hierarchy", "error",
                "roots %s cycles %s: exactly one "
                "root and no parent cycles"
                % (st["roots"], st["cycles"]),
                "give every bone but the root a "
                "parent chain ending at the root",
                "bones")
        if st["unknown_refs"] \
                or st["probe_unknown"]:
            add("rigbridge-unknown-ref", "error",
                "unknown reference %s %s"
                % (st["unknown_refs"],
                   st["probe_unknown"]),
                "reference declared bones, "
                "slots, skins and animations "
                "only",
                "interchange")
        bad = (st["bad_bones"] + st["bad_slots"]
               + st["bad_skins"]
               + st["bad_animations"])
        if bad:
            add("rigbridge-bad-input", "error",
                "bad rig item %s" % (bad,),
                "lengths, attachments, draw "
                "orders and durations inside "
                "their ranges",
                "bones")
        if st["keys_outside"] \
                or st["animations_outside"] \
                or st["probe_outside"]:
            add("rigbridge-key-outside",
                "error",
                "key/animation/probe outside "
                "its duration: %s %s %s"
                % (st["keys_outside"],
                   st["animations_outside"],
                   st["probe_outside"]),
                "keep every key, animation and "
                "probe inside its duration",
                "animations")
        if st["probe_mismatches"]:
            add("rigbridge-probe-mismatch",
                "error",
                "probe(s) whose evaluated pose "
                "differs from the declared "
                "expectation: %s"
                % (st["probe_mismatches"],),
                "fix the rig or the probe "
                "expectation; evaluation is "
                "deterministic",
                "interchange")
        if st["timeline_outside"]:
            add("rigbridge-timeline-outside",
                "error",
                "caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("rigbridge-caption-coverage",
                "error",
                "captions cover only %.0f%% of "
                "the timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the "
                "timeline",
                "exports")
        if st["unlabelled"]:
            add("rigbridge-unlabelled", "warning",
                "unlabelled item(s) %s"
                % (st["unlabelled"],),
                "label every bone, slot, skin "
                "and animation",
                "bones")
        if st["duplicate_label_text"]:
            add("rigbridge-duplicate-label",
                "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per item", "bones")
        if st["leaf_no_slot"]:
            add("rigbridge-leaf-no-slot",
                "warning",
                "leaf bone(s) carrying no slot "
                "%s" % (st["leaf_no_slot"],),
                "attach a slot or remove the "
                "leaf",
                "slots")
        if st["unused_skins"]:
            add("rigbridge-unused-skin",
                "warning",
                "skin(s) no animation uses %s"
                % (st["unused_skins"],),
                "use it in an animation or "
                "remove it",
                "skins")
        if st["fast_captions"]:
            add("rigbridge-fast-caption",
                "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "exports")
        if complete:
            if rendered != proof:
                add("rigbridge-rendered-mismatch",
                    "error",
                    "rendered rigbridge compile "
                    "differs from "
                    "rigbridge_compile output",
                    "ship rigbridge_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in RIGBRIDGE_STATUSES:
        add("rigbridge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("rigbridge-output-failed", "error",
            "rigbridge marked failed",
            "recompile the rig; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'rigbridge', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'rigbridge',
        ('board', 'licence', 'title', 'bones',
         'slots', 'skins', 'animations',
         'duration_s'),
        _compile_kwargs)


def rigbridge_plan(d):
    """Plan the rigbridge gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "bones", "slots",
    "skins", "animations", "duration_s",
    "format", "project_format", "atlas",
    "probes", "captions",
    "rendered": <rigbridge_compile output>,
    "status", "accepted": [...]}.
    Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("rigbridge",
                      _normalise,
                      _evaluate, d)


def rigbridge_check(plan):
    """Validate a :func:`rigbridge_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("rigbridge", "a",
                       _evaluate,
                       rigbridge_coverage, plan)


def rigbridge_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(rigbridge_check,
                        rigbridge_text, plan)


def rigbridge_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("rigbridge",
                      rigbridge_check, plan)


def rigbridge_coverage():
    """The seven rigbridge guarantees, all
    enforced, plus honest pipeline coverage:
    the Pen compiles and evaluates the
    declared skeletal rig itself (bone
    hierarchy and depth, slot draw order,
    skin attachments, animation keys and
    poses, export format and atlas, probes,
    caption coverage); the Bone-2D host
    (MIT, contract only), its editor,
    auto-rig and host file write stay
    outside."""
    return _gate_coverage(
        RIGBRIDGE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('bones', 'covered',
          'one root, parents known, depth'),
         ('slots', 'covered',
          'unique draw order, bone refs'),
         ('skins', 'covered',
          'attachments name declared slots'),
         ('animations', 'covered',
          'keys interpolate to a pose'),
         ('interchange', 'covered',
          'format, atlas, probes verified'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    bones, slots, skins, animations,
    duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "rigbridge needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("bones") is None \
                or bundle.get("slots") is None \
                or bundle.get("skins") is None \
                or bundle.get("animations") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "rigbridge needs rendered, or "
                "title+bones+slots+skins+"
                "animations+duration_s")
        bundle["rendered"] = rigbridge_compile(
            bundle["title"], bundle["bones"],
            bundle["slots"], bundle["skins"],
            bundle["animations"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = rigbridge_report(rigbridge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة جسر الهيكل العظمي: عقد تبادل "
        "معلن بعظام هرمية جذرها وحيد وعمقها "
        "محسوب وفتحات بترتيب رسم فريد وأغلفة "
        "مرفقاتها تسمي فتحات معلنة وحركات "
        "بمفاتيح تُستوفى حتميًا إلى وضعية "
        "وصيغة تصدير spine_json وspine_binary "
        "وdragonbones وgif وpng_seq مع أطلس "
        "معلن ومجسّات وضعية تُتحقق ضد التقييم "
        "الفعلي، وورقة هيكل PNG ومخطط SVG "
        "وتقرير عظام وبيان وتصدير JSON وCSV "
        "قبل الشحن (rigbridge skeletal rig "
        "bone slot skin animation spine "
        "dragonbones atlas draw order pose "
        "probe interchange storyboard ship "
        "auditable)",
        "board{name}, licence, title, bones, "
        "slots, skins, animations, duration_s, "
        "format?, project_format?, atlas?, "
        "probes?, captions?, fps?, width?, "
        "height?, rendered? | "
        "title+bones+slots+skins+animations+"
        "duration_s, accepted?"),
}
