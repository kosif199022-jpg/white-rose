"""
بوابة مكتبة وضعيات مسماة للهيكل العظمي
(film.poselib).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``poselib`` في القلم الحي: أفكار سير عمل
مدروسة 2026-12-10 من iamgatz/Bone-2D (MIT موثّقة
كما دوّنها القلم، 97 نجمة — محرر هيكل ثنائي الأبعاد
في المتصفح أدواته تشمل مكتبة وضعيات: احفظ الوضعية
مرة وأعد تطبيقها على التجهيز لاحقًا؛ المحرر وتصدير
Spine وأوقات التشغيل تبقى خارجًا، عقد فقط). لا كود
ولا مواصفة ولا رسم منسوخ عدا بيانات الإثبات
الاصطناعية نفسها التي هي العقد. البوابة توضع هيكلًا
معلنًا فعلًا: حركية أمامية على تسلسل العظام، ووضعية
تُطبق بأي مزج واختياريًا مقنّعة لمجموعة عظام جزئية،
ووضعيتان تُدمجان بوزن، ووضعية تُعكس يسارًا-يمينًا
عبر أزواج عظام معلنة بدلالات معكوسة الإشارة. المزج
صفر يعيد وضعية الإعداد بالضبط والمزج واحد الوضعية
المحفوظة، والتطبيق المقنّع يترك غير المقنّع بلا
مساس، ومفاصل المعكوسة تعكس الأصلية عبر المحور
العمودي — كلها مقاسة على مواضع المفاصل الحقيقية ثم
مرسومة ورقة شخصية عصوية للمعاينة. حقل رخصة الكود
في حزمة القلم (``licence`` قاموس) يُحمل هنا باسم
``poselib_licence`` لأن ``licence`` في نمط الوردة
هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة القلم
يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق من
capabilities.json: لا مكافئ مسجّل):
``film.partpose`` يقص رسمة معتمدة إلى أجزاء ويضعها،
و``film.capsuleclaim`` يطالب بالبكسلات ويجهّز
وضعيات من نقاط، ودفاتر الحركة والسبرايت بيانات؛
poselib مكتبة وضعيات مسماة بدلالات دوران فوق
وضعية الإعداد تُطبق بمزج وقناع وتُدمج وتُعكس
وتُقاس بالحركية الأمامية.

- :func:`poselib_apply` دورانات تطبيق وضعية بمزج.
- :func:`poselib_blend` دورانات دمج وضعيتين بوزن.
- :func:`poselib_mirror` دورانات وضعية معكوسة.
- :func:`poselib_joints` مقاطع العظام بالحركية.
- :func:`poselib_shot_pixels` بكسلات لقطة واحدة.
- :func:`poselib_sheet_pixels` بكسلات الورقة كلها.
- :func:`poselib_sheet_bytes` ورقة PNG الحقيقية.
- :func:`poselib_spec_text` مواصفة JSON القانونية.
- :func:`poselib_measure` قياسات الوضع والانعكاس.
- :func:`poselib_outputs` المخرجات وبصماتها.
- :func:`poselib_compile` تجميع العقد وحكمه.
- :func:`poselib_manifest_text` بيان العقد.
- :func:`poselib_export_json_text` تصدير JSON.
- :func:`poselib_export_csv_text` تصدير CSV.
- :func:`poselib_demo_bundle` حزمة العرض الواقعية.
البوابة ``poselib_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
bones, pairs, poses, shots, canvas, bg, ink,
constraints, renderer, poselib_licence, account,
telemetry, api_key, remote_asset, measures,
outputs, compile_hash, rendered, status, accepted}
باثنتي عشرة ضمانة. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعد البصمة مربوط بالمشترك. تحذير واحد خاص
بالوردة: سقف خطأ انعكاس معلن أكبر من نصف بكسل
(50 بوحدة x100) يسمح بعدم تناظر مرئي فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف iamgatz/Bone-2D (MIT كما دوّنها
القلم، عقد فقط) ومحرره وتصديره وعيناته ورسمه
تبقى خارجًا؛ البوابة توضع وتقيس وتحكم هنا محليًا
فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.poselib"

POSELIB_GUARANTEES = (
    ("library", "named poses store per-bone rotation deltas "
     "over the setup pose; unknown bones and duplicate pose "
     "names block"),
    ("apply", "applying a pose at mix m sets each bone to "
     "setup + m*delta; mix 0 is the setup pose exactly and "
     "mix 1 is the stored pose exactly"),
    ("mask", "a masked apply touches only the masked bones; "
     "every other bone keeps its setup rotation, measured"),
    ("blend", "blending two poses at weight t interpolates "
     "every delta linearly; t=0 and t=1 return the two "
     "poses exactly"),
    ("mirror", "mirroring swaps declared left/right pairs "
     "and sign-flips every delta, so mirrored joints are "
     "the mirror image of the original joints"),
    ("fk", "joint positions come from real forward "
     "kinematics over the bone hierarchy, parents before "
     "children, cycles block"),
    ("measure", "joint reach, pose spread and per-shot ink "
     "are measured from the real posed skeletons and the "
     "rendered sheet, not declared"),
    ("limits", "declared limits are measured: poses and "
     "shots at or above their floors, mirror error at or "
     "under its ceiling"),
    ("deterministic", "posing the same bundle twice gives "
     "byte-identical sheet and spec outputs"),
    ("licence", "contract MIT; no code or art bundled or "
     "copied"),
    ("local", "posing and checks run locally; no account, "
     "telemetry or hosted editor"),
    ("ship", "sheet and spec shipped verbatim and hashed; "
     "hashes recompute from the real bytes"))
POSELIB_STATUSES = ("completed", "failed")
POSELIB_LOCAL = ("local", "mock", "living-pen",
                 "poselib-local", "browser-local")

_poselib_hash = _gate_hash


def _colour(value, what):
    if (not isinstance(value, (list, tuple)) or len(value) != 4
            or any(isinstance(c, bool) or not isinstance(c, int)
                   or c < 0 or c > 255 for c in value)):
        raise ValueError("%s %r; RGBA ints 0-255 only"
                         % (what, value))
    return tuple(value)


def _num(value, what, lo, hi):
    if (isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not lo <= value <= hi):
        raise ValueError("%s %r; number %s-%s only"
                         % (what, value, lo, hi))
    return float(value)


def _spec(bundle):
    """تحليل الحزمة والتحقق منها: عظام وأزواج ووضعيات
    ولقطات ولوحة وألوان. الآباء قبل الأبناء دائمًا،
    فلا دورات ممكنة في التسلسل."""
    bones = bundle.get("bones") or []
    if not 3 <= len(bones) <= 64:
        raise ValueError("bones %d; 3-64 only" % len(bones))
    parsed, seen = [], set()
    for bone in bones:
        name = bone.get("name")
        if not str(name or "").strip() or name in seen:
            raise ValueError("bone name %r missing/duplicated"
                             % (name,))
        seen.add(name)
        parent = bone.get("parent")
        if parent is not None and parent not in seen:
            raise ValueError("bone %s parent %r must be "
                             "declared before it"
                             % (name, parent))
        parsed.append({
            "name": name, "parent": parent,
            "length": _num(bone.get("length"), "length",
                           0, 200),
            "angle": _num(bone.get("angle"), "angle",
                          -360, 360)})
    roots = [b for b in parsed if b["parent"] is None]
    if len(roots) != 1:
        raise ValueError("exactly one root bone, got %d"
                         % len(roots))
    if any(b["length"] <= 0 for b in parsed
           if b["parent"] is not None):
        raise ValueError("non-root bones need length > 0")
    pairs, paired = [], set()
    for pair in bundle.get("pairs") or []:
        if (not isinstance(pair, (list, tuple))
                or len(pair) != 2
                or pair[0] not in seen or pair[1] not in seen
                or pair[0] == pair[1]
                or pair[0] in paired or pair[1] in paired):
            raise ValueError("mirror pair %r invalid" % (pair,))
        paired.update(pair)
        pairs.append((pair[0], pair[1]))
    if not pairs:
        raise ValueError("at least one mirror pair required")
    poses = bundle.get("poses") or []
    if not poses:
        raise ValueError("at least one pose required")
    parsed_poses, pose_names = [], set()
    for pose in poses:
        name = pose.get("name")
        if not str(name or "").strip() or name in pose_names:
            raise ValueError("pose name %r missing/duplicated"
                             % (name,))
        pose_names.add(name)
        deltas = {}
        for bone, delta in (pose.get("deltas") or {}).items():
            if bone not in seen:
                raise ValueError("pose %s delta for unknown "
                                 "bone %r" % (name, bone))
            deltas[bone] = _num(delta, "delta", -360, 360)
        if not any(deltas.values()):
            raise ValueError("pose %s moves nothing" % name)
        parsed_poses.append({"name": name, "deltas": deltas})
    shots = bundle.get("shots") or []
    if not shots:
        raise ValueError("at least one shot required")
    parsed_shots, shot_names = [], set()
    for shot in shots:
        name = shot.get("name")
        if not str(name or "").strip() or name in shot_names:
            raise ValueError("shot name %r missing/duplicated"
                             % (name,))
        shot_names.add(name)
        kinds = [k for k in ("pose", "blend", "mirror")
                 if shot.get(k) is not None]
        if len(kinds) != 1:
            raise ValueError("shot %s needs exactly one of "
                             "pose/blend/mirror" % name)
        entry = {"name": name, "kind": kinds[0]}
        if kinds[0] == "pose":
            if shot["pose"] not in pose_names:
                raise ValueError("shot %s pose %r unknown"
                                 % (name, shot["pose"]))
            entry["pose"] = shot["pose"]
            entry["mix"] = _num(shot.get("mix", 1), "mix",
                                0, 1)
            mask = shot.get("mask")
            if mask is not None:
                if (not mask or any(m not in seen
                                    for m in mask)):
                    raise ValueError("shot %s mask %r invalid"
                                     % (name, mask))
                entry["mask"] = list(mask)
        elif kinds[0] == "blend":
            pair = shot["blend"]
            if (not isinstance(pair, (list, tuple))
                    or len(pair) != 2
                    or any(p not in pose_names for p in pair)):
                raise ValueError("shot %s blend %r invalid"
                                 % (name, pair))
            entry["blend"] = list(pair)
            entry["t"] = _num(shot.get("t"), "blend t", 0, 1)
        else:
            if shot["mirror"] not in pose_names:
                raise ValueError("shot %s mirror %r unknown"
                                 % (name, shot["mirror"]))
            entry["mirror"] = shot["mirror"]
        parsed_shots.append(entry)
    canvas = bundle.get("canvas") or {}
    w, h = canvas.get("w"), canvas.get("h")
    for label, v in (("canvas.w", w), ("canvas.h", h)):
        if isinstance(v, bool) or not isinstance(v, int) \
                or not 32 <= v <= 512:
            raise ValueError("%s %r; int 32-512 only"
                             % (label, v))
    bg = _colour(bundle.get("bg"), "bg")
    ink = _colour(bundle.get("ink"), "ink")
    return (parsed, pairs, parsed_poses, parsed_shots,
            w, h, bg, ink)


def _setup(spec):
    return {b["name"]: b["angle"] for b in spec[0]}


def _pose(spec, name):
    for pose in spec[2]:
        if pose["name"] == name:
            return pose
    raise ValueError("pose %r unknown" % (name,))


def _applied(spec, pose, mix=1.0, mask=None):
    rotations = _setup(spec)
    for bone, delta in pose["deltas"].items():
        if mask is None or bone in mask:
            rotations[bone] += mix * delta
    return rotations


def poselib_apply(bundle, pose_name, mix=1.0, mask=None):
    """دورانات بعد تطبيق وضعية مكتبة بمزج وقناع اختياري."""
    spec = _spec(bundle)
    return _applied(spec, _pose(spec, pose_name),
                    _num(mix, "mix", 0, 1), mask)


def _blended(spec, a, b, t):
    rotations = _setup(spec)
    for bone in rotations:
        da = a["deltas"].get(bone, 0.0)
        db = b["deltas"].get(bone, 0.0)
        rotations[bone] += (1 - t) * da + t * db
    return rotations


def poselib_blend(bundle, a, b, t):
    """دورانات دمج الوضعية a في b بوزن t."""
    spec = _spec(bundle)
    return _blended(spec, _pose(spec, a), _pose(spec, b),
                    _num(t, "blend t", 0, 1))


def _swap(spec):
    swap = {}
    for left, right in spec[1]:
        swap[left], swap[right] = right, left
    return swap


def _mirrored(spec, pose):
    swap = _swap(spec)
    rotations = _setup(spec)
    for bone, delta in pose["deltas"].items():
        rotations[swap.get(bone, bone)] -= delta
    return rotations


def poselib_mirror(bundle, pose_name):
    """دورانات وضعية معكوسة يسارًا-يمينًا."""
    spec = _spec(bundle)
    return _mirrored(spec, _pose(spec, pose_name))


def _joints(spec, rotations):
    """عظمة -> (بداية، نهاية، زاوية عالمية) بالحركية
    الأمامية، الآباء قبل الأبناء بترتيب الإعلان."""
    points = {}
    for bone in spec[0]:
        if bone["parent"] is None:
            start, parent_world = (0.0, 0.0), 0.0
        else:
            start = points[bone["parent"]][1]
            parent_world = points[bone["parent"]][2]
        world = parent_world + rotations[bone["name"]]
        rad = math.radians(world)
        end = (start[0] + bone["length"] * math.cos(rad),
               start[1] + bone["length"] * math.sin(rad))
        points[bone["name"]] = (start, end, world)
    return points


def poselib_joints(bundle, rotations):
    """عظمة -> ((x1, y1), (x2, y2)) مقطع لكل عظمة."""
    spec = _spec(bundle)
    return {name: (seg[0], seg[1]) for name, seg
            in _joints(spec, rotations).items()}


def _shot_rotations(spec, shot):
    if shot["kind"] == "pose":
        return _applied(spec, _pose(spec, shot["pose"]),
                        shot["mix"], shot.get("mask"))
    if shot["kind"] == "blend":
        return _blended(spec, _pose(spec, shot["blend"][0]),
                        _pose(spec, shot["blend"][1]),
                        shot["t"])
    return _mirrored(spec, _pose(spec, shot["mirror"]))


def _draw_tile(spec, rotations):
    _bones, _pairs, _poses, _shots, w, h, bg, ink = spec
    pixels = [[bg] * w for _ in range(h)]
    ox, oy = w / 2.0, h * 0.52

    def plot(x, y, colour, r=1):
        for py in range(int(round(y)) - r,
                        int(round(y)) + r + 1):
            for px in range(int(round(x)) - r,
                            int(round(x)) + r + 1):
                if 0 <= px < w and 0 <= py < h:
                    pixels[py][px] = colour

    for start, end, _world in _joints(spec,
                                      rotations).values():
        steps = max(1, int(math.hypot(end[0] - start[0],
                                      end[1] - start[1])
                           * 2))
        for i in range(steps + 1):
            f = i / steps
            plot(ox + start[0] + (end[0] - start[0]) * f,
                 oy + start[1] + (end[1] - start[1]) * f,
                 ink, 1)
        plot(ox + end[0], oy + end[1], ink, 2)
    return pixels


def poselib_shot_pixels(bundle, shot_name):
    """بكسلات بلاطة لقطة واحدة مرسومة فعلًا."""
    spec = _spec(bundle)
    for shot in spec[3]:
        if shot["name"] == shot_name:
            return _draw_tile(spec,
                              _shot_rotations(spec, shot))
    raise ValueError("shot %r unknown" % (shot_name,))


def poselib_sheet_pixels(bundle):
    """الورقة كلها: بلاطات اللقطات جنبًا إلى جنب
    بفجوة 4 بكسلات فوق الخلفية."""
    spec = _spec(bundle)
    w, h, bg = spec[4], spec[5], spec[6]
    shots = spec[3]
    gap = 4
    width = len(shots) * w + (len(shots) - 1) * gap
    pixels = [[bg] * width for _ in range(h)]
    for i, shot in enumerate(shots):
        tile = _draw_tile(spec, _shot_rotations(spec, shot))
        ox = i * (w + gap)
        for y in range(h):
            pixels[y][ox:ox + w] = tile[y]
    return pixels


def _png(pixels):
    from PIL import Image
    img = Image.new("RGBA", (len(pixels[0]), len(pixels)))
    img.putdata([px for row in pixels for px in row])
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def poselib_sheet_bytes(bundle):
    """ورقة PNG الحقيقية."""
    return _png(poselib_sheet_pixels(bundle))


def poselib_spec_text(bundle):
    """مواصفة JSON القانونية: عظام وأزواج ووضعيات
    ولقطات ولوحة وألوان وحدود."""
    body = {key: bundle.get(key) for key in (
        "title", "bones", "pairs", "poses", "shots",
        "canvas", "bg", "ink", "constraints")}
    return json.dumps(body, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def poselib_measure(bundle):
    """قياسات معادة من الهياكل الموضوعة والورقة
    المرسومة فعلًا: هوية المزج وطرفا الدمج والقناع
    وخطأ الانعكاس والانتشار والمدى وحبر كل لقطة."""
    spec = _spec(bundle)
    bones, pairs, poses, shots, w, h, bg, _ink = spec
    setup = _setup(spec)
    setup_joints = _joints(spec, setup)
    identity_ok = blend_ok = mask_ok = 1
    mirror_err = 0.0
    spread = 0.0
    swap = _swap(spec)
    for pose in poses:
        if _applied(spec, pose, 0.0) != setup:
            identity_ok = 0
        full = _joints(spec, _applied(spec, pose, 1.0))
        for name, seg in full.items():
            spread = max(spread, math.hypot(
                seg[1][0] - setup_joints[name][1][0],
                seg[1][1] - setup_joints[name][1][1]))
        mirrored = _joints(spec, _mirrored(spec, pose))
        for name, seg in full.items():
            other = mirrored[swap.get(name, name)]
            mirror_err = max(
                mirror_err,
                abs(other[1][0] + seg[1][0]),
                abs(other[1][1] - seg[1][1]))
    if len(poses) >= 2:
        a, b = poses[0], poses[1]
        if _blended(spec, a, b, 0.0) != _applied(spec, a) \
                or _blended(spec, a, b, 1.0) \
                != _applied(spec, b):
            blend_ok = 0
    for shot in shots:
        if shot["kind"] == "pose" and shot.get("mask"):
            rotations = _shot_rotations(spec, shot)
            for bone in setup:
                if bone not in shot["mask"] \
                        and rotations[bone] != setup[bone]:
                    mask_ok = 0
    reach = 0.0
    ink_counts = []
    for shot in shots:
        rotations = _shot_rotations(spec, shot)
        for seg in _joints(spec, rotations).values():
            reach = max(reach, math.hypot(*seg[1]))
        tile = _draw_tile(spec, rotations)
        ink_counts.append(sum(1 for row in tile for px in row
                              if px != bg))
    return {
        "bones": len(bones), "pairs": len(pairs),
        "poses": len(poses), "shots": len(shots),
        "deltas_total": sum(len(p["deltas"]) for p in poses),
        "identity_ok": identity_ok,
        "blend_ok": blend_ok, "mask_ok": mask_ok,
        "mirror_err_x100": int(round(mirror_err * 100)),
        "spread_max_x100": int(round(spread * 100)),
        "reach_max_x100": int(round(reach * 100)),
        "ink_min": min(ink_counts), "ink_max": max(ink_counts),
        "canvas_w": w, "canvas_h": h,
        "img_w": len(shots) * w + (len(shots) - 1) * 4,
        "img_h": h}


def poselib_outputs(bundle):
    """ورقة ومواصفة، بصمات معادة من البايتات
    والنصوص الحقيقية."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _poselib_hash(
                      poselib_sheet_bytes(bundle).hex())},
        "spec": {"file": stem + "_spec.json",
                 "hash": _poselib_hash(
                     poselib_spec_text(bundle))}}


def poselib_compile(title, bundle):
    """تجميع العقد: وضعيات ولقطات وخطأ انعكاس."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = poselib_measure(bundle)
    body = {"title": title, "poses": m["poses"],
            "shots": m["shots"],
            "mirror_err_x100": m["mirror_err_x100"],
            "outputs": {k: v["file"] for k, v in
                        poselib_outputs(bundle).items()}}
    body["compile_hash"] = _poselib_hash(body)
    return body


def _poselib_compile_bundle(b):
    return poselib_compile(b.get("title"), b)


def poselib_manifest_text(bundle):
    """بيان العقد: وضعيات ولقطات وخطأ انعكاس ومخرجات."""
    compiled = _poselib_compile_bundle(bundle)
    outputs = poselib_outputs(bundle)
    lines = ["poselib %s" % compiled["title"],
             "poses %d shots %d mirror_err_x100 %d"
             % (compiled["poses"], compiled["shots"],
                compiled["mirror_err_x100"])]
    for name in sorted(outputs):
        lines.append("%s %s %s" % (name, outputs[name]["file"],
                                   outputs[name]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def poselib_export_json_text(bundle):
    """تصدير JSON للحزمة كما أُعطيت."""
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def poselib_export_csv_text(bundle):
    """تصدير CSV للقياسات المعادة."""
    m = poselib_measure(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["measure", "value"])
    for key in sorted(m):
        writer.writerow([key, m[key]])
    return buf.getvalue()


def _poselib_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("poselib-invalid-input", "error",
            "poselib bundle must be a dict",
            "declare a poselib bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("poselib-board-undeclared", "error",
            "poselib name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("poselib-licence", "error",
            "licence %r is not contract-only "
            "(iamgatz/Bone-2D, MIT as Pen documented "
            "2026-12-10; pose library for a 2D skeleton; "
            "house pattern contract-only, host editor/"
            "export outside, no code or art copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = poselib_measure(d)
        spec = _spec(d)
    except (ValueError, TypeError, IndexError,
            KeyError, AttributeError) as exc:
        add("poselib-library", "error",
            "poses do not apply: %s" % exc,
            "declare a library the skeleton can hold",
            "library")
        return findings, isinstance(d.get("rendered"), dict), \
            False, {}
    declared = d.get("measures") or {}
    for key in sorted(m):
        if declared.get(key) != m[key]:
            add("poselib-measure", "error",
                "measures declare %s=%r, poses measure %r"
                % (key, declared.get(key), m[key]),
                "ship the recomputed measures", "measure")
    if not m["identity_ok"]:
        add("poselib-apply", "error",
            "mix 0 differs from the setup pose; applying "
            "at mix m must set setup + m*delta exactly",
            "make mix 0 the setup pose and mix 1 the "
            "stored pose", "apply")
    if not m["blend_ok"]:
        add("poselib-blend", "error",
            "blend endpoints are not the two poses; "
            "t=0 and t=1 must return them exactly",
            "interpolate every delta linearly", "blend")
    if not m["mask_ok"]:
        add("poselib-mask", "error",
            "a masked apply moved an unmasked bone; "
            "only masked bones may leave setup",
            "touch only the masked bones", "mask")
    if not m["spread_max_x100"]:
        add("poselib-library", "error",
            "no pose moves any joint; the library "
            "is decorative",
            "store deltas that move joints", "library")
    # حركية أمامية مقاسة: كل مقطع بطول عظمته وكل
    # ابن يبدأ من نهاية أبيه والجذر من الأصل.
    try:
        setup_rot = poselib_apply(
            d, spec[2][0]["name"], 0.0)
        joints = poselib_joints(d, setup_rot)
        fk_ok = True
        for bone in spec[0]:
            start, end = joints[bone["name"]]
            if abs(math.hypot(end[0] - start[0],
                              end[1] - start[1])
                   - bone["length"]) > 1e-6:
                fk_ok = False
            if bone["parent"] is None:
                if start != (0.0, 0.0):
                    fk_ok = False
            elif start != joints[bone["parent"]][1]:
                fk_ok = False
    except (ValueError, TypeError, KeyError) as exc:
        fk_ok = False
        add("poselib-fk", "error",
            "forward kinematics fails: %s" % exc,
            "pose parents before children", "fk")
    if not fk_ok and not any(
            f["code"] == "poselib-fk" for f in findings):
        add("poselib-fk", "error",
            "joint segments do not follow the bone "
            "hierarchy: lengths, parent ends or the "
            "root origin are off",
            "derive joints by forward kinematics over "
            "the hierarchy", "fk")
    limits = d.get("constraints") or {}
    floor = limits.get("min_poses")
    if floor is None or m["poses"] < int(floor):
        add("poselib-limits", "error",
            "poses %d, floor %r; the library is thin"
            % (m["poses"], floor),
            "store more named poses", "limits")
    floor = limits.get("min_shots")
    if floor is None or m["shots"] < int(floor):
        add("poselib-limits", "error",
            "shots %d, floor %r; poses go unshown"
            % (m["shots"], floor),
            "show the poses in more shots", "limits")
    cap = limits.get("max_mirror_err_x100")
    if cap is None or m["mirror_err_x100"] > int(cap):
        add("poselib-mirror", "error",
            "mirror error %d, ceiling %r; the skeleton "
            "or pairs are not symmetric"
            % (m["mirror_err_x100"], cap),
            "declare symmetric pairs and a symmetric "
            "setup", "mirror")
    elif int(cap) > 50:
        add("poselib-loose-mirror", "warning",
            "mirror ceiling %s (x100) allows over half "
            "a pixel of asymmetry (%d measured); a "
            "tight ceiling keeps the mirror exact"
            % (cap, m["mirror_err_x100"]),
            "declare a mirror ceiling at or under 50 "
            "or accept the slack", "limits")
    try:
        if poselib_sheet_bytes(d) != poselib_sheet_bytes(d) \
                or poselib_spec_text(d) \
                != poselib_spec_text(d):
            add("poselib-deterministic", "error",
                "re-posing differs; same bundle must "
                "give same bytes",
                "make posing and rendering deterministic",
                "deterministic")
    except (ValueError, TypeError, IndexError,
            KeyError) as exc:
        add("poselib-deterministic", "error",
            "bundle does not re-pose: %s" % exc,
            "pose and render locally", "deterministic")
    poselib_licence = d.get("poselib_licence") or {}
    if poselib_licence.get("code") != "MIT":
        add("poselib-licence", "error",
            "poselib licence %r; contract is MIT"
            % (poselib_licence,),
            "declare the MIT contract", "licence")
    if poselib_licence.get("assets_bundled"):
        add("poselib-licence", "error",
            "code/art assets bundled; the gate carries "
            "the contract, not the art",
            "bundle no code or art", "licence")
    try:
        outputs = poselib_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("poselib-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("sheet", "spec"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("poselib-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet and spec", "ship")
        elif got.get("hash") != want.get("hash"):
            add("poselib-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in POSELIB_LOCAL:
        add("poselib-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "pose and check locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("poselib-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and remote assets",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _poselib_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("poselib-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"poses": compiled["poses"],
                 "shots": compiled["shots"],
                 "mirror_err_x100":
                     compiled["mirror_err_x100"],
                 "compile_hash": compiled["compile_hash"],
                 "poselib_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("poselib-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["poselib_ready"] = False
        if complete:
            if rendered != compiled:
                add("poselib-rendered-mismatch", "error",
                    "rendered poselib compile differs from "
                    "poselib_compile output",
                    "ship poselib_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in POSELIB_STATUSES:
        add("poselib-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("poselib-output-failed", "error",
            "poselib marked failed",
            "re-pose the sheet; do not ship", "ship")
    return findings, complete, verified, facts


def _poselib_evaluate(d):
    raw, complete, verified, facts = \
        _poselib_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "poselib-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "poselib-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _poselib_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("poselib bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "bones",
            "pairs", "poses", "shots", "canvas", "bg",
            "ink", "constraints", "renderer",
            "poselib_licence", "account", "telemetry",
            "api_key", "remote_asset", "measures",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def poselib_plan(d):
    """تخطّط بوابة poselib: board/licence/title/stem/
    bones/pairs/poses/shots/canvas/bg/ink/
    constraints/renderer/poselib_licence +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("poselib", _poselib_normalise,
                      _poselib_evaluate, d)


poselib_check = _gate_check_fn(
    "poselib", "a", _poselib_evaluate,
    "poselib_coverage",
    doc="تتحقق من قاموس :func:`poselib_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


poselib_report = _gate_report_fn(
    "poselib", poselib_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def poselib_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    poselib الخاصة (الكود ثم الشدة بين قوسين)."""
    result = poselib_check(plan)
    lines = ["poselib: %d error(s), %d warning(s), "
             "poselib_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["poselib_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def poselib_coverage():
    """ضمانات poselib الاثنتا عشرة، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (الوضعيات المسماة تخزن دلالات دوران لكل
    عظمة فوق وضعية الإعداد والعظام المجهولة وأسماء
    الوضعيات المكررة تحظر، تطبيق وضعية بمزج m يضع
    كل عظمة عند الإعداد + m×الدلالة والمزج صفر هو
    الإعداد بالضبط والمزج واحد هو المحفوظة بالضبط،
    التطبيق المقنّع يمس العظام المقنّعة فقط وكل
    عظمة أخرى تبقى عند دوران إعدادها مقاسة، دمج
    وضعيتين بوزن t يستكمل كل دلالة خطيًا وt=0 وt=1
    يعيدان الوضعيتين بالضبط، الانعكاس يبدل أزواج
    اليسار واليمين المعلنة ويعكس إشارة كل دلالة
    فمفاصل المعكوسة صورة مرآة للأصلية، مواضع
    المفاصل من حركية أمامية حقيقية على تسلسل
    العظام والآباء قبل الأبناء والدورات تحظر، مدى
    المفاصل وانتشار الوضعية وحبر كل لقطة مقاسة من
    الهياكل الموضوعة الحقيقية والورقة المرسومة لا
    معلنة، الحدود المعلنة مقاسة والوضعيات واللقطات
    عند أرضيتيهما أو فوقهما وخطأ الانعكاس عند سقفه
    أو تحته، وضع الحزمة نفسها مرتين يعطي ورقة
    ومواصفة مطابقة بايتًا، عقد MIT ولا كود ولا رسم
    مدمج أو منسوخ، الوضع والفحوص محليًا وبلا حساب
    ولا قياس ولا محرر مستضاف، الورقة والمواصفة
    تُشحنان حرفيًا مبصومتين والبصمات تعاد من
    البايتات الحقيقية)؛ محرر المضيف وتصديره ورسمه
    (iamgatz/Bone-2D، MIT كما دوّنها القلم، عقد
    فقط) تبقى خارجًا."""
    return _gate_coverage(POSELIB_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in POSELIB_GUARANTEES])


def _handler(payload):
    """حكم film.poselib على حزمة معلنة.

    بحمولة فيها title وbones بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("poselib needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("bones") is None:
            raise ValueError(
                "poselib needs rendered, or title+bones")
        bundle["rendered"] = _poselib_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = poselib_report(poselib_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مكتبة وضعيات مسماة لهيكل عظمي ثنائي الأبعاد: الوضعيات المسماة تخزن دلالات دوران لكل عظمة فوق وضعية الإعداد والعظام المجهولة وأسماء الوضعيات المكررة تحظر، وتطبيق وضعية بمزج m يضع كل عظمة عند الإعداد زائد m في الدلالة والمزج صفر هو الإعداد بالضبط والمزج واحد هو المحفوظة بالضبط، والتطبيق المقنّع يمس العظام المقنّعة فقط وكل عظمة أخرى تبقى عند دوران إعدادها مقاسة، ودمج وضعيتين بوزن t يستكمل كل دلالة خطيًا وطرفا الدمج يعيدان الوضعيتين بالضبط، والانعكاس يبدل أزواج اليسار واليمين المعلنة ويعكس إشارة كل دلالة فمفاصل المعكوسة صورة مرآة للأصلية، ومواضع المفاصل من حركية أمامية حقيقية على تسلسل العظام والآباء قبل الأبناء والدورات تحظر، ومدى المفاصل وانتشار الوضعية وحبر كل لقطة مقاسة من الهياكل الموضوعة الحقيقية والورقة المرسومة لا معلنة، والحدود المعلنة مقاسة والوضعيات واللقطات عند أرضيتيهما أو فوقهما وخطأ الانعكاس عند سقفه أو تحته، ووضع الحزمة نفسها مرتين يعطي ورقة ومواصفة مطابقة بايتًا، وعقد MIT ولا كود ولا رسم مدمج أو منسوخ، والوضع والفحوص محليًا وبلا حساب ولا قياس عن بُعد ولا محرر مستضاف، والورقة والمواصفة تُشحنان حرفيًا مبصومتين والبصمات تعاد من البايتات الحقيقية وبيان وتصدير JSON وCSV قبل الشحن (poselib pose library named poses skeleton bones deltas mix mask blend mirror forward kinematics joints reach spread ink sheet)',
        'board{name}, licence, title, stem, bones, pairs, poses, shots, canvas, bg, ink, constraints, renderer, poselib_licence, account, telemetry, api_key, remote_asset, measures, outputs, compile_hash, rendered? | title+bones, accepted?'),
}


def poselib_demo_bundle():
    # شخصية عصوية: 12 عظمة و4 أزواج انعكاس و4
    # وضعيات (تلويح وانحناء وركل وقرفصاء) و7 لقطات
    # تشمل معكوسة ومدموجة ومقنّعة نصف مزج.
    bundle = {
        "board": {"name": "poselib-figure-demo"},
        "licence": "contract-only",
        "title": "poselib-figure-demo",
        "stem": "poselib/figure",
        "bones": [
            {"name": "hips", "parent": None, "length": 6,
             "angle": -90},
            {"name": "spine", "parent": "hips", "length": 24,
             "angle": 0},
            {"name": "chest", "parent": "spine", "length": 16,
             "angle": 0},
            {"name": "head", "parent": "chest", "length": 15,
             "angle": 0},
            {"name": "upperarm_l", "parent": "chest",
             "length": 22, "angle": -110},
            {"name": "forearm_l", "parent": "upperarm_l",
             "length": 20, "angle": 15},
            {"name": "upperarm_r", "parent": "chest",
             "length": 22, "angle": 110},
            {"name": "forearm_r", "parent": "upperarm_r",
             "length": 20, "angle": -15},
            {"name": "thigh_l", "parent": "hips",
             "length": 26, "angle": -170},
            {"name": "shin_l", "parent": "thigh_l",
             "length": 24, "angle": -10},
            {"name": "thigh_r", "parent": "hips",
             "length": 26, "angle": 170},
            {"name": "shin_r", "parent": "thigh_r",
             "length": 24, "angle": 10}],
        "pairs": [["upperarm_l", "upperarm_r"],
                  ["forearm_l", "forearm_r"],
                  ["thigh_l", "thigh_r"],
                  ["shin_l", "shin_r"]],
        "poses": [
            {"name": "wave", "deltas": {
                "upperarm_r": -135, "forearm_r": -25,
                "head": 8, "chest": -4}},
            {"name": "bow", "deltas": {
                "spine": 32, "chest": 18, "head": -12,
                "upperarm_l": -18, "upperarm_r": 18}},
            {"name": "kick", "deltas": {
                "thigh_r": -72, "shin_r": 38, "thigh_l": 8,
                "spine": -9, "upperarm_l": -30,
                "upperarm_r": 24}},
            {"name": "crouch", "deltas": {
                "thigh_l": 48, "thigh_r": -48, "shin_l": -72,
                "shin_r": 72, "spine": 26, "head": -14}}],
        "shots": [
            {"name": "wave", "pose": "wave", "mix": 1},
            {"name": "bow", "pose": "bow", "mix": 1},
            {"name": "kick", "pose": "kick", "mix": 1},
            {"name": "crouch", "pose": "crouch", "mix": 1},
            {"name": "wave-mirror", "mirror": "wave"},
            {"name": "wave-bow", "blend": ["wave", "bow"],
             "t": 0.5},
            {"name": "wave-arm-half", "pose": "wave",
             "mix": 0.5,
             "mask": ["upperarm_r", "forearm_r"]}],
        "canvas": {"w": 140, "h": 150},
        "bg": [24, 28, 40, 255], "ink": [240, 220, 180, 255],
        "constraints": {"min_poses": 4, "min_shots": 7,
                        "max_mirror_err_x100": 50},
        "renderer": "poselib-local",
        "poselib_licence": {"code": "MIT",
                            "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = poselib_measure(bundle)
    bundle["outputs"] = poselib_outputs(bundle)
    compiled = _poselib_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
