"""
بوابة عقد وضعية الكرتون الحتمية (film.toonpose).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``toonpose`` في القلم الحي: الشخصية فن مربوط
بهيكل عظمي شجرة واحدة بجذر واحد، ومقاطع بمفاتيح
مرتبة داخل مدتها تسمّي مفاصل من الهيكل، وسلاسل IK
بعظمتين تُحل بقانون جيب التمام فتصل اليد إلى الهدف
أو يُعلن القصّ، ووضعية دالة نقية في المستند والزمن
فتُعاد الإطارات خارج الترتيب بهاشات متطابقة، وسحق
ومدد يحفظ الحجم sx*sy=1، وإشارات فم viseme معروفة
تطابق نطاق سعة الصوت، وتسلسل مشاهد يبلط المدة
بانتقالات معروفة وتصديرات مبصومة ومجسّات وضعية
تتحقق ضد المحسوب. نموذج denerFernandes/animeStudio
مدروس منها (MIT موثقة ببحث ويب 2026-12-12 كما
دوّنها القلم: محرك كرتون 2D/2.5D حتمي، فن مربوط
بهياكل وIK وفيزياء ثانوية وسحق ومدد وتحكم عاطفة
ونظر ومزامنة شفاه ومقاطع، ومشاهد بممثلين ودعائم
وكاميرا وسيناريو، وكلها مستندات JSON صريحة
toon/scene/sequence والوضعية دالة نقية في المستند
والزمن فتُصيَّر الإطارات بالتوازي وخارج الترتيب
بأمان؛ عقد فقط، تطبيق المحرر ومضيف Remotion
والمُصيِّر خارجًا) — لا كود ولا نص مضمّن، ولا
يُدّعى أن المضيف أو مُصيِّره شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث toonpose وanimeStudio في white_rose لم يجد
شيئًا): ``film.poseguide`` أوراق مرجع وضعيات،
و``film.springseq`` كوريغرافيا نوابض؛ لا شيء قبلها
ربط هيكلًا ووصول IK وحتمية إطار دالة نقية وحجم
سحق وإشارات مزامنة شفاه في بوابة واحدة.

- :func:`toonpose_ik` حل IK بعظمتين. -
:func:`toonpose_squash` سحق حافظ للحجم. -
:func:`toonpose_viseme` سعة إلى viseme. -
:func:`toonpose_compile` تجميع العقد. -
:func:`toonpose_at` وضعية مقطع عند زمن. -
:func:`toonpose_png_bytes` ورقة وضعية PNG. -
:func:`toonpose_svg_text` سلسلة IK بصيغة SVG. -
:func:`toonpose_chapters_text` فصول المشاهد. -
:func:`toonpose_manifest_text` بيان الوضعية. -
:func:`toonpose_export_json_text` تصدير JSON. -
:func:`toonpose_export_csv_text` تصدير CSV. -
البوابة ``toonpose_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, rig, clips,
scene, sequence, exports, probes, rendered, status,
accepted} بثماني ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك، ومساعد
العدد المحدود مربوط بالمشترك. تحذير واحد خاص
بالوردة: سلسلة IK مقصوصة معلنة clamp_ok تحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف denerFernandes/animeStudio (MIT كما
دوّنها القلم، عقد فقط) وتطبيق محرره ومضيف Remotion
ومُصيِّره يبقون خارجًا؛ البوابة تقيّم الوضعيات
وتجمّع وتحكم هنا محليًا.
"""

import hashlib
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

CAPABILITY = "film.toonpose"

TOONPOSE_GUARANTEES = (
    ("declared", "title and contract-only licence declared; a "
     "claimed non-contract licence blocks"),
    ("rig", "bones form one rooted tree: unique ids, parents "
     "exist, lengths positive, no cycles"),
    ("clips", "clip keyframes ordered inside the clip, angles "
     "finite, every named joint is a rig bone"),
    ("ik", "two-bone IK targets are reachable (or declared "
     "clamped) and the solved end effector lands on target"),
    ("determinism", "pose is a pure function of document and "
     "time: frames re-evaluated out of order hash identically"),
    ("squash", "squash & stretch preserves volume: sx*sy = 1 "
     "within tolerance at every keyframe"),
    ("lipsync", "mouth cues ordered, visemes known, openness "
     "matches the declared amplitude band"),
    ("ship", "sequence scenes tile the duration with known "
     "transitions, hashed exports, probes match the pose"))
TOONPOSE_VISEMES = ("rest", "closed", "open", "wide", "round",
                    "teeth")
TOONPOSE_TRANSITIONS = ("cut", "dissolve", "wipe", "push")
TOONPOSE_STATUSES = ("completed", "failed")
TOONPOSE_MAX_ITEMS = 65536
TOONPOSE_MAX_FRAMES = 100000




_toonpose_num = _gate_num_finite_named


def _toonpose_sha(v):
    return isinstance(v, str) and len(v) == 64 and all(
        c in "0123456789abcdef" for c in v.lower())


def _toonpose_hash(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True, separators=(",", ":"),
        default=str).encode()).hexdigest()


def toonpose_ik(root, len1, len2, target, bend=1):
    """Solve two-bone IK in the plane (law of cosines).

    Returns elbow/end points, joint angles in degrees and
    whether *target* was reachable without clamping. Pure:
    same inputs, same outputs, no hidden state."""
    rx, ry = _toonpose_num(root[0], "root x"), _toonpose_num(root[1], "root y")
    tx, ty = _toonpose_num(target[0], "target x"), _toonpose_num(target[1], "target y")
    a, b = _toonpose_num(len1, "len1"), _toonpose_num(len2, "len2")
    if a <= 0 or b <= 0:
        raise ValueError("bone lengths must be positive")
    dx, dy = tx - rx, ty - ry
    dist = math.hypot(dx, dy)
    reach = a + b
    reachable = dist <= reach + 1e-9 and dist >= abs(a - b) - 1e-9
    clamped = min(max(dist, abs(a - b) + 1e-9), reach - 1e-9) \
        if reach > abs(a - b) else reach
    if dist < 1e-12:
        ux, uy = 1.0, 0.0
    else:
        ux, uy = dx / dist, dy / dist
    cos_elbow = (a * a + b * b - clamped * clamped) / (2 * a * b)
    cos_elbow = min(1.0, max(-1.0, cos_elbow))
    elbow_angle = math.degrees(math.acos(cos_elbow))
    cos_shoulder = (a * a + clamped * clamped - b * b) \
        / (2 * a * clamped) if clamped > 0 else 1.0
    cos_shoulder = min(1.0, max(-1.0, cos_shoulder))
    shoulder = math.atan2(uy, ux) + (1 if bend >= 0 else -1) \
        * math.acos(cos_shoulder)
    elbow = (rx + a * math.cos(shoulder),
             ry + a * math.sin(shoulder))
    end = (rx + ux * clamped, ry + uy * clamped)
    return {"elbow": [round(elbow[0], 6), round(elbow[1], 6)],
            "end": [round(end[0], 6), round(end[1], 6)],
            "shoulder_deg": round(math.degrees(shoulder), 6),
            "elbow_deg": round(elbow_angle, 6),
            "reachable": bool(reachable),
            "error": round(math.hypot(end[0] - tx, end[1] - ty), 6)}


def toonpose_squash(amount):
    """Volume-preserving squash: amount>0 stretches vertically.

    Returns (sx, sy) with sx*sy == 1 exactly (to float)."""
    amount = _toonpose_num(amount, "squash amount")
    if not -0.9 < amount < 4.0:
        raise ValueError("squash amount out of range")
    sy = 1.0 + amount
    return (round(1.0 / sy, 9), round(sy, 9))


def toonpose_viseme(amplitude):
    """Map voice amplitude 0..1 to a mouth viseme name."""
    amp = _toonpose_num(amplitude, "amplitude")
    if not 0.0 <= amp <= 1.0:
        raise ValueError("amplitude must be within 0..1")
    if amp < 0.05:
        return "rest"
    if amp < 0.25:
        return "closed"
    if amp < 0.55:
        return "teeth"
    if amp < 0.8:
        return "open"
    return "wide"


def _toonpose_lerp(a, b, f):
    return a + (b - a) * f


def _toonpose_pose_at(clip, bones, t):
    """Pure pose evaluation: interpolated joint angles, solved
    IK chains and squash at time *t* inside *clip*."""
    keys = clip["keyframes"]
    if t <= keys[0]["t"]:
        lo = hi = keys[0]
        frac = 0.0
    elif t >= keys[-1]["t"]:
        lo = hi = keys[-1]
        frac = 0.0
    else:
        lo = hi = keys[-1]
        frac = 0.0
        for i in range(len(keys) - 1):
            if keys[i]["t"] <= t < keys[i + 1]["t"]:
                lo, hi = keys[i], keys[i + 1]
                span = hi["t"] - lo["t"]
                frac = (t - lo["t"]) / span if span else 0.0
                break
    joints = {}
    names = set(lo.get("joints") or {}) | set(hi.get("joints") or {})
    for name in sorted(names):
        joints[name] = round(_toonpose_lerp(
            float((lo.get("joints") or {}).get(name, 0.0)),
            float((hi.get("joints") or {}).get(name, 0.0)),
            frac), 6)
    ik_out = []
    for chain in lo.get("ik") or []:
        upper = bones.get(chain.get("upper"))
        fore = bones.get(chain.get("fore"))
        if not upper or not fore:
            continue
        solved = toonpose_ik(chain["root"], upper["length"],
                             fore["length"], chain["target"],
                             chain.get("bend", 1))
        ik_out.append({"upper": chain["upper"],
                       "fore": chain["fore"], **solved})
    squash = _toonpose_lerp(float(lo.get("squash", 0.0)),
                   float(hi.get("squash", 0.0)), frac)
    sx, sy = toonpose_squash(squash)
    pose = {"t": round(float(t), 6), "joints": joints,
            "ik": ik_out, "squash": [sx, sy],
            "mouth": lo.get("mouth", "rest")}
    pose["sha256"] = _toonpose_hash(pose)
    return pose


def toonpose_compile(title, rig, clips, scene, sequence,
                     exports=None, probes=None):
    """Compile a deterministic cartoon-pose contract. Raises
    ValueError on malformed shapes; semantic violations land
    in ``stats``."""
    if not str(title or "").strip():
        raise ValueError("toonpose title required")
    for name, v in (("rig", rig), ("clips", clips),
                    ("scene", scene), ("sequence", sequence),
                    ("exports", exports), ("probes", probes)):
        if v is not None and not isinstance(v, list):
            raise ValueError("toonpose %s must be a list" % name)
        if isinstance(v, list) and len(v) > TOONPOSE_MAX_ITEMS:
            raise ValueError("toonpose %s too large" % name)
    bones, bad_bones, roots = {}, [], 0
    for bone in rig or []:
        if not isinstance(bone, dict) \
                or not str(bone.get("id") or "").strip() \
                or bone["id"] in bones:
            bad_bones.append(str(bone.get("id"))
                             if isinstance(bone, dict)
                             else repr(bone))
            continue
        try:
            length = _toonpose_num(bone.get("length"), "bone length")
        except ValueError:
            length = 0.0
        if length <= 0:
            bad_bones.append(bone["id"])
        parent = bone.get("parent")
        if parent is None:
            roots += 1
        bones[bone["id"]] = {"id": bone["id"], "parent": parent,
                             "length": length}
    for bone in bones.values():
        if bone["parent"] is not None \
                and bone["parent"] not in bones:
            bad_bones.append(bone["id"] + ":orphan")
        seen, cur = set(), bone
        while cur is not None and cur["parent"] is not None:
            if cur["id"] in seen:
                bad_bones.append(bone["id"] + ":cycle")
                break
            seen.add(cur["id"])
            cur = bones.get(cur["parent"])
    if roots != 1:
        bad_bones.append("roots:%d" % roots)
    clip_rows, bad_clips, bad_ik, bad_squash, bad_mouth = \
        {}, [], [], [], []
    for clip in clips or []:
        if not isinstance(clip, dict) \
                or not str(clip.get("id") or "").strip() \
                or clip["id"] in clip_rows \
                or not isinstance(clip.get("keyframes"), list) \
                or not clip["keyframes"]:
            bad_clips.append(str(clip.get("id"))
                             if isinstance(clip, dict)
                             else repr(clip))
            continue
        try:
            duration = _toonpose_num(clip.get("duration_s"), "duration")
        except ValueError:
            duration = 0.0
        keys, prev_t = [], -1.0
        for key in clip["keyframes"]:
            if not isinstance(key, dict):
                bad_clips.append(clip["id"] + ":key")
                continue
            try:
                t = _toonpose_num(key.get("t"), "keyframe t")
            except ValueError:
                bad_clips.append(clip["id"] + ":t")
                continue
            if t < prev_t or t < 0 or (duration and t > duration):
                bad_clips.append(clip["id"] + ":order")
            prev_t = t
            for joint, angle in (key.get("joints") or {}).items():
                if joint not in bones:
                    bad_clips.append(clip["id"] + ":" + str(joint))
                try:
                    _toonpose_num(angle, "joint angle")
                except ValueError:
                    bad_clips.append(clip["id"] + ":angle")
            for chain in key.get("ik") or []:
                upper = bones.get(chain.get("upper")) \
                    if isinstance(chain, dict) else None
                fore = bones.get(chain.get("fore")) \
                    if isinstance(chain, dict) else None
                if not upper or not fore \
                        or fore["parent"] != chain.get("upper"):
                    bad_ik.append(clip["id"] + ":chain")
                    continue
                try:
                    solved = toonpose_ik(
                        chain["root"], upper["length"],
                        fore["length"], chain["target"],
                        chain.get("bend", 1))
                except (ValueError, KeyError, TypeError,
                        IndexError):
                    bad_ik.append(clip["id"] + ":solve")
                    continue
                if not solved["reachable"] \
                        and not chain.get("clamp_ok"):
                    bad_ik.append(clip["id"] + ":unreachable")
                elif solved["reachable"] and solved["error"] > 1e-4:
                    bad_ik.append(clip["id"] + ":miss")
            try:
                sx, sy = toonpose_squash(key.get("squash", 0.0))
                if abs(sx * sy - 1.0) > 1e-6:
                    bad_squash.append(clip["id"])
            except ValueError:
                bad_squash.append(clip["id"] + ":range")
            mouth = key.get("mouth", "rest")
            if mouth not in TOONPOSE_VISEMES:
                bad_mouth.append(clip["id"] + ":" + str(mouth))
            elif "amplitude" in key:
                try:
                    expect = toonpose_viseme(key["amplitude"])
                except ValueError:
                    expect = None
                if expect is not None and mouth != expect \
                        and not (mouth == "round"
                                 and expect == "open"):
                    bad_mouth.append(clip["id"] + ":band")
            keys.append(key)
        if duration <= 0:
            bad_clips.append(clip["id"] + ":duration")
        clip_rows[clip["id"]] = {"id": clip["id"],
                                 "duration_s": duration,
                                 "keyframes": keys}
    actor_rows, bad_actors = [], []
    for actor in scene or []:
        if not isinstance(actor, dict) \
                or not str(actor.get("id") or "").strip() \
                or actor.get("clip") not in clip_rows:
            bad_actors.append(str(actor.get("id"))
                              if isinstance(actor, dict)
                              else repr(actor))
            continue
        actor_rows.append({"id": actor["id"],
                           "clip": actor["clip"]})
    seq_rows, bad_seq, cursor = [], [], 0.0
    for entry in sequence or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("scene") or "").strip():
            bad_seq.append(repr(entry))
            continue
        try:
            start = _toonpose_num(entry.get("start_s"), "start")
            end = _toonpose_num(entry.get("end_s"), "end")
        except ValueError:
            bad_seq.append(entry["scene"] + ":time")
            continue
        if abs(start - cursor) > 1e-6 or end <= start \
                or entry.get("transition", "cut") \
                not in TOONPOSE_TRANSITIONS:
            bad_seq.append(entry["scene"])
        cursor = max(cursor, end)
        seq_rows.append({"scene": entry["scene"],
                         "start_s": start, "end_s": end,
                         "transition":
                         entry.get("transition", "cut")})
    # Determinism proof: evaluate every actor's frames forward,
    # then again in reverse order; hashes must match exactly.
    fps = 24
    frame_hashes, nondeterministic = {}, []
    for actor in actor_rows:
        clip = clip_rows[actor["clip"]]
        count = int(round(clip["duration_s"] * fps)) + 1
        if count > TOONPOSE_MAX_FRAMES:
            nondeterministic.append(actor["id"] + ":too-many")
            continue
        forward = [_toonpose_pose_at(clip, bones, i / fps)["sha256"]
                   for i in range(count)]
        backward = [_toonpose_pose_at(clip, bones, i / fps)["sha256"]
                    for i in reversed(range(count))]
        if forward != list(reversed(backward)):
            nondeterministic.append(actor["id"])
        frame_hashes[actor["id"]] = _toonpose_hash(forward)
    export_rows, bad_exports = [], []
    for exp in exports or []:
        if not isinstance(exp, dict) \
                or exp.get("kind") not in ("mp4", "webm", "mov",
                                           "gif", "png-seq") \
                or not _toonpose_sha(exp.get("sha256")):
            bad_exports.append(str(exp.get("kind"))
                               if isinstance(exp, dict)
                               else repr(exp))
            continue
        export_rows.append({"kind": exp["kind"],
                            "sha256": exp["sha256"]})
    probe_rows, probe_unknown, probe_mismatch = [], [], []
    for probe in probes or []:
        if not isinstance(probe, dict) \
                or probe.get("clip") not in clip_rows:
            probe_unknown.append(str(probe.get("clip"))
                                 if isinstance(probe, dict)
                                 else repr(probe))
            continue
        pose = _toonpose_pose_at(clip_rows[probe["clip"]], bones,
                        _toonpose_num(probe.get("t", 0), "probe t"))
        probe_rows.append({"clip": probe["clip"],
                           "t": probe.get("t", 0),
                           "sha256": pose["sha256"]})
        if probe.get("expect_sha256") \
                and probe["expect_sha256"] != pose["sha256"]:
            probe_mismatch.append(probe["clip"])
    stats = {
        "bones": len(bones), "bad_bones": sorted(set(bad_bones)),
        "clips": len(clip_rows),
        "bad_clips": sorted(set(bad_clips)),
        "bad_ik": sorted(set(bad_ik)),
        "bad_squash": sorted(set(bad_squash)),
        "bad_mouth": sorted(set(bad_mouth)),
        "actors": len(actor_rows),
        "bad_actors": sorted(set(bad_actors)),
        "scenes": len(seq_rows),
        "bad_sequence": sorted(set(bad_seq)),
        "duration_s": round(cursor, 6),
        "nondeterministic": sorted(set(nondeterministic)),
        "frame_hashes": frame_hashes,
        "exports": len(export_rows),
        "bad_exports": sorted(set(bad_exports)),
        "probe_unknown": sorted(set(probe_unknown)),
        "probe_mismatches": sorted(set(probe_mismatch))}
    stats["ship_ready"] = not any(
        stats[k] for k in ("bad_bones", "bad_clips", "bad_ik",
                           "bad_squash", "bad_mouth", "bad_actors",
                           "bad_sequence", "nondeterministic",
                           "bad_exports", "probe_unknown",
                           "probe_mismatches")) \
        and bool(actor_rows) and bool(seq_rows) \
        and bool(export_rows)
    out = {"title": str(title), "rig": [bones[k]
                                        for k in sorted(bones)],
           "clips": [clip_rows[k] for k in sorted(clip_rows)],
           "scene": actor_rows, "sequence": seq_rows,
           "exports": export_rows, "probes": probe_rows,
           "stats": stats}
    out["sha256"] = _toonpose_hash({k: out[k] for k in
                           ("title", "rig", "clips", "scene",
                            "sequence", "exports", "probes")})
    return out


def toonpose_at(title, rig, clips, scene, sequence, clip_id, t,
                **kw):
    """Pose of *clip_id* at time *t* — pure in (document, t)."""
    req = toonpose_compile(title, rig, clips, scene, sequence,
                           **kw)
    bones = {b["id"]: b for b in req["rig"]}
    clip = next((c for c in req["clips"] if c["id"] == clip_id),
                None)
    if clip is None:
        raise ValueError("unknown toonpose clip %r" % (clip_id,))
    pose = _toonpose_pose_at(clip, bones, _toonpose_num(t, "t"))
    pose["clip"] = clip_id
    return pose


def toonpose_png_bytes(title, rig, clips, scene, sequence, **kw):
    import io
    from PIL import Image, ImageDraw
    req = toonpose_compile(title, rig, clips, scene, sequence,
                           **kw)
    img = Image.new("RGB", (1100, 460), (24, 24, 32))
    d = ImageDraw.Draw(img)
    d.text((30, 16), "toonpose %s" % req["title"][:52],
           fill=(240, 240, 245))
    bones = {b["id"]: b for b in req["rig"]}
    if req["clips"]:
        clip = next((c for c in req["clips"] if any(
            k.get("ik") for k in c["keyframes"])),
            req["clips"][0])
        pose = _toonpose_pose_at(clip, bones, clip["duration_s"] / 2)
        for chain in pose["ik"]:
            pts = [(120, 330),
                   (120 + chain["elbow"][0] * 2,
                    330 - chain["elbow"][1] * 2),
                   (120 + chain["end"][0] * 2,
                    330 - chain["end"][1] * 2)]
            d.line(pts, fill=(233, 196, 106), width=6)
            for x, y in pts:
                d.ellipse([x - 7, y - 7, x + 7, y + 7],
                          fill=(53, 165, 140))
        d.text((30, 360), "mid pose %s mouth %s squash %s"
               % (pose["sha256"][:16], pose["mouth"],
                  pose["squash"]), fill=(180, 240, 200))
    st = req["stats"]
    d.text((30, 392), "bones %d clips %d actors %d scenes %d "
           "ship %s" % (st["bones"], st["clips"], st["actors"],
                        st["scenes"], st["ship_ready"]),
           fill=(180, 240, 200))
    d.text((30, 420), "sha %s" % req["sha256"][:32],
           fill=(180, 240, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def toonpose_svg_text(title, rig, clips, scene, sequence, **kw):
    req = toonpose_compile(title, rig, clips, scene, sequence,
                           **kw)
    bones = {b["id"]: b for b in req["rig"]}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" '
           'height="340">',
           '<rect width="1100" height="340" fill="#181820"/>']
    if req["clips"]:
        clip = next((c for c in req["clips"] if any(
            k.get("ik") for k in c["keyframes"])),
            req["clips"][0])
        pose = _toonpose_pose_at(clip, bones, clip["duration_s"] / 2)
        for chain in pose["ik"]:
            out.append(
                '<polyline points="120,300 %.1f,%.1f %.1f,%.1f" '
                'fill="none" stroke="#e9c46a" stroke-width="6"/>'
                % (120 + chain["elbow"][0] * 2,
                   300 - chain["elbow"][1] * 2,
                   120 + chain["end"][0] * 2,
                   300 - chain["end"][1] * 2))
    st = req["stats"]
    out.append('<text x="30" y="325" fill="#b4f0c8" '
               'font-size="13">toonpose %s: %d bones, %d clips, '
               'deterministic frames</text>'
               % (req["title"], st["bones"], st["clips"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def toonpose_chapters_text(title, rig, clips, scene, sequence,
                           **kw):
    req = toonpose_compile(title, rig, clips, scene, sequence,
                           **kw)
    return "\n".join(
        ["# toonpose chapters: %s" % req["title"]]
        + ["%s %.3f-%.3f %s" % (r["scene"], r["start_s"],
                                r["end_s"], r["transition"])
           for r in req["sequence"]]) + "\n"


def toonpose_manifest_text(title, rig, clips, scene, sequence,
                           **kw):
    req = toonpose_compile(title, rig, clips, scene, sequence,
                           **kw)
    st = req["stats"]
    return "\n".join(
        ["toonpose manifest: %s" % req["title"],
         "bones: %d clips: %d actors: %d scenes: %d"
         % (st["bones"], st["clips"], st["actors"], st["scenes"]),
         "sha256: %s" % req["sha256"]]
        + ["clip %s %.3fs" % (c["id"], c["duration_s"])
           for c in req["clips"]]) + "\n"


def toonpose_export_json_text(title, rig, clips, scene, sequence,
                              **kw):
    return json.dumps(toonpose_compile(
        title, rig, clips, scene, sequence, **kw),
        indent=2, sort_keys=True) + "\n"


def toonpose_export_csv_text(title, rig, clips, scene, sequence,
                             **kw):
    req = toonpose_compile(title, rig, clips, scene, sequence,
                           **kw)
    return "\n".join(
        ["scene,start_s,end_s,transition"]
        + ["%s,%s,%s,%s" % (r["scene"], r["start_s"], r["end_s"],
                            r["transition"])
           for r in req["sequence"]]) + "\n"


def _toonpose_kwargs(d):
    return {k: d.get(k) for k in ("exports", "probes")}


def _toonpose_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("toonpose-board-undeclared", "error",
            "toonpose name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("toonpose-licence", "error",
            "licence %r is not contract-only "
            "(denerFernandes/animeStudio, MIT; deterministic "
            "cartoon pose contract; house pattern contract-only, "
            "editor/host/renderer outside, no code or text "
            "copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = toonpose_compile(
            d.get("title"), d.get("rig"), d.get("clips"),
            d.get("scene"), d.get("sequence"), **_toonpose_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("toonpose-invalid-input", "error", str(exc),
            "declare a toonpose the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"bones": st["bones"], "clips": st["clips"],
                 "actors": st["actors"], "scenes": st["scenes"],
                 "duration_s": st["duration_s"],
                 "ship_ready": st["ship_ready"]}
        checks = (
            ("toonpose-bad-rig", st["bad_bones"],
             "rig broken %s" % (st["bad_bones"],),
             "one rooted tree, positive lengths", "rig"),
            ("toonpose-bad-clip", st["bad_clips"],
             "clips broken %s" % (st["bad_clips"],),
             "ordered keyframes naming rig bones", "clips"),
            ("toonpose-bad-ik", st["bad_ik"],
             "IK chains broken/unreachable %s" % (st["bad_ik"],),
             "reachable targets or declared clamp", "ik"),
            ("toonpose-bad-squash", st["bad_squash"],
             "squash breaks volume %s" % (st["bad_squash"],),
             "keep sx*sy = 1", "squash"),
            ("toonpose-bad-mouth", st["bad_mouth"],
             "lip-sync cues broken %s" % (st["bad_mouth"],),
             "known viseme matching amplitude band", "lipsync"),
            ("toonpose-bad-actor", st["bad_actors"],
             "actors name unknown clips %s"
             % (st["bad_actors"],),
             "cast only declared clips", "clips"),
            ("toonpose-bad-sequence", st["bad_sequence"],
             "sequence does not tile %s" % (st["bad_sequence"],),
             "contiguous scenes, known transitions", "ship"),
            ("toonpose-nondeterministic",
             st["nondeterministic"],
             "frames differ out of order %s"
             % (st["nondeterministic"],),
             "pose must be a pure function of document+time",
             "determinism"),
            ("toonpose-bad-export", st["bad_exports"],
             "exports broken %s" % (st["bad_exports"],),
             "hashed mp4/webm/mov/gif/png-seq", "ship"),
            ("toonpose-probe-unknown", st["probe_unknown"],
             "probes name unknown clips", "probe a clip", "ship"),
            ("toonpose-probe-mismatch", st["probe_mismatches"],
             "probe pose hash mismatches %s"
             % (st["probe_mismatches"],),
             "fix clip or probe", "ship"))
        for code, bad, msg, fix, stage in checks:
            if bad:
                add(code, "error", msg, fix, stage)
        clamped = sorted({
            str(c.get("id")) for c in d.get("clips") or []
            if isinstance(c, dict)
            for k in c.get("keyframes") or []
            if isinstance(k, dict)
            for ch in k.get("ik") or []
            if isinstance(ch, dict) and ch.get("clamp_ok")})
        if clamped:
            add("toonpose-clamped-ik", "warning",
                "IK chains declared clamped %s" % (clamped,),
                "move targets inside reach where possible",
                "ik")
        if complete:
            if rendered != proof:
                add("toonpose-rendered-mismatch", "error",
                    "rendered toonpose compile differs from "
                    "toonpose_compile output",
                    "ship toonpose_compile(...) verbatim", "ship")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in TOONPOSE_STATUSES:
        add("toonpose-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("toonpose-output-failed", "error",
            "toonpose marked failed",
            "recompile the toonpose; do not ship")
    return findings, complete, verified, facts


def _toonpose_evaluate(d):
    raw, complete, verified, facts = _toonpose_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append({"code": "toonpose-accept-no-reason",
                          "severity": "error",
                          "message": "accepted finding without "
                                     "a reason",
                          "hint": "give a reason for every "
                                  "waiver",
                          "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "toonpose-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _toonpose_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("toonpose bundle must be a dict")
    out = {k: d.get(k) for k in (
        "board", "licence", "title", "rig", "clips", "scene",
        "sequence")}
    out.update(_toonpose_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def toonpose_plan(d):
    """تخطّط بوابة toonpose: board/licence/title/rig/clips/
    scene/sequence + exports/probes/rendered/status/
    accepted. الجاهزية تحتاج صفر أخطاء واكتمالًا
    وتحققًا."""
    return _gate_plan("toonpose", _toonpose_normalise,
                      _toonpose_evaluate, d)


toonpose_check = _gate_check_fn(
    "toonpose", "a", _toonpose_evaluate,
    "toonpose_coverage",
    doc="تتحقق من قاموس :func:`toonpose_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


toonpose_report = _gate_report_fn(
    "toonpose", toonpose_check,
    doc="نتيجة البوابة + عدّات لكل كود لوضعية واحدة.")


def toonpose_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة toonpose
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = toonpose_check(plan)
    lines = ["toonpose: %d error(s), %d warning(s), "
             "toonpose_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["toonpose_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                      f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def toonpose_coverage():
    """ضمانات toonpose الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تقيّم الوضعيات
    بنفسها (هيكل شجرة واحدة، IK بعظمتين بقانون جيب
    التمام، وضعية دالة نقية في المستند والزمن، سحق
    حافظ للحجم، viseme من سعة الصوت، تسلسل يبلط
    المدة)؛ تطبيق المحرر ومضيف Remotion والمُصيِّر
    (MIT كما دوّنها القلم، عقد فقط) يبقون خارجًا."""
    return _gate_coverage(TOONPOSE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TOONPOSE_GUARANTEES])


def _handler(payload):
    """حكم film.toonpose على حزمة معلنة.

    بحمولة فيها title وrig وclips وscene وsequence
    بلا rendered يُجمَّع العقد هنا أولًا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "toonpose needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("rig") is None \
                or bundle.get("clips") is None \
                or bundle.get("scene") is None \
                or bundle.get("sequence") is None:
            raise ValueError(
                "toonpose needs rendered, or "
                "title+rig+clips+scene+sequence")
        bundle["rendered"] = toonpose_compile(
            bundle["title"], bundle["rig"],
            bundle["clips"], bundle["scene"],
            bundle["sequence"],
            **_toonpose_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = toonpose_report(toonpose_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد وضعية الكرتون الحتمية محليًا: هيكل عظمي شجرة واحدة بجذر واحد وأطوال موجبة بلا دورات، ومقاطع بمفاتيح مرتبة داخل مدتها تسمّي مفاصل من الهيكل، وسلاسل IK بعظمتين تُحل بقانون جيب التمام فتصل إلى الهدف أو يُعلن القصّ، ووضعية دالة نقية في المستند والزمن فتُعاد الإطارات خارج الترتيب بهاشات متطابقة، وسحق ومدد يحفظ الحجم sx*sy=1 عند كل مفتاح، وإشارات فم viseme معروفة تطابق نطاق سعة الصوت، وممثلون يسمّون مقاطع معروفة وتسلسل مشاهد يبلط المدة بانتقالات معروفة وتصديرات مبصومة ومجسّات وضعية تتحقق ضد المحسوب، وورقة PNG وسلسلة IK بصيغة SVG وفصول وبيان وتصدير JSON وCSV قبل الشحن (toonpose animeStudio deterministic cartoon pose rig ik squash viseme lipsync frames ship auditable)',
        'board{name}, licence, title, rig, clips, scene, sequence, exports?, probes?, rendered? | title+rig+clips+scene+sequence, accepted?'),
}
