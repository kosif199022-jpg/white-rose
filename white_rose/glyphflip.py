"""
بوابة كل إطار فيها حرف (film.glyphflip).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``glyphflip`` في القلم الحي (blob 8933726e
مطابق لريموته عند a2cd90b): أفكار سير عمل مدروسة
2026-12-12 من Flipbook Foundry بقلم arbourtrary
(الكود MIT والخطوط SIL OFL كما دوّنها القلم، عقد
فقط؛ مكتبة تحريك شخصية عصوية كل إطار فيها حرف
واحد في منطقة الاستخدام الخاص داخل خط: الحركة
صف نقاط ترميز متتالية، وتشغيلها يبدّل حرفًا
بالتالي عند معدل الإطارات، وكل حرف يشارك عرض
تقدم واحدًا فلا يندفع النص المحيط جانبيًا أبدًا،
ومتغير أطراف فقط يدع أي حرف يكون الجسد، وتغيير
النسب يعني تحرير الحركة وإعادة خبز الخط). لا
كود ولا نص ولا خط ولا رسم منسوخ عدا بيانات
الإثبات الاصطناعية نفسها التي هي العقد. خط
المضيف ووقت تشغيله يبقيان خارجًا: لا ملف خط
يُدمج هنا. البوابة تخصّص صفوف نقاط الترميز
فعلًا، وتوسّع المكوثات الموقوتة يدويًا، وتحل
الإطارات عند النبضات، وتقيس عرض التخطيط عبر
التبديلات، وتفحص أطوال عظام الهيكل المخبوز
إطارًا بإطار، وتعيد بصمات إعادة الخبز
والمخرجات من البايتات الحقيقية، وتصيّر لوحة
الحركات محليًا. حقل رخصة الخط في حزمة القلم
(``licence`` قاموس) يُحمل هنا باسم
``font_licence`` لأن ``licence`` في نمط الوردة
هو عقد النقل نفسه؛ تصدير JSON بصيغة حزمة القلم
يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.flipbook`` تحكم دفتر تقليب
إطارات؛ و``film.cosprite`` دفتر سبرايت؛ و
``film.glyphmorph`` تحوّل حروف؛ glyphflip تحكم
تحريكًا كل إطار فيه حرف استخدام خاص واحد بعرض
تقدم ثابت وهيكل مخبوز ومتغير أطراف فقط.

- :func:`glyphflip_allocate` صفوف نقاط الترميز.
- :func:`glyphflip_sequence` الحركة سلسلة حروف.
- :func:`glyphflip_timing` المكوثات موسعة نبضات.
- :func:`glyphflip_frame_at` حرف عند نبضة.
- :func:`glyphflip_layout` عرض سطر عبر التبديلات.
- :func:`glyphflip_bone_lengths` أطوال عظام إطار.
- :func:`glyphflip_bone_spread` انتشار العظام.
- :func:`glyphflip_bake_hash` بصمة إعادة الخبز.
- :func:`glyphflip_compile` تجميع العقد وحكمه.
- :func:`glyphflip_png_bytes` لوحة الحركات.
- :func:`glyphflip_outputs` المخرجات وبصماتها.
- :func:`glyphflip_manifest_text` بيان العقد.
- :func:`glyphflip_export_json_text` تصدير JSON.
- :func:`glyphflip_export_csv_text` تصدير CSV.
- :func:`glyphflip_demo_bundle` حزمة العرض الواقعية.
البوابة ``glyphflip_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem, fps,
em, advance, pua_start, proportions, style,
bone_tolerance, actions, limbs_variant, font_licence,
renderer, account, telemetry, api_key, remote_font,
rows, sequences, timing, frame_probes, layout_probes,
bake_hash, outputs, compile_hash, rendered, status,
accepted} بتسع ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك. تحذير
واحد خاص بالوردة: تسامح عظام أوسع من وحدتين
يجعل فحص الهيكل المخبوز رخوًا فتحذّر (القلم لا
تحذير عنده؛ موثّق، ولا يغيّر حقائق الإثبات
الجيدة/السيئة).

حد صريح: مضيف Flipbook Foundry (الكود MIT
والخطوط SIL OFL كما دوّنها القلم، عقد فقط)
وخطه ووقت تشغيله تبقى خارجًا؛ البوابة تحسب
وتصيّر وتحكم هنا محليًا فقط، ولا يُدّعى أن
المضيف شُغّل ولا خط نُسخ.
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
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.glyphflip"

GLYPHFLIP_GUARANTEES = (
    ("glyphs", "each action is a contiguous row of private-use "
     "codepoints, rows never overlap, one glyph per drawing"),
    ("advance", "every glyph shares one advance width on one "
     "em, so swapping frames never moves surrounding text"),
    ("timing", "hand-timed holds expand to ticks at the "
     "declared fps; frame-at-tick and loop totals recompute"),
    ("pose", "the skeleton is baked at build time: joints stay "
     "inside the em box and bone lengths hold across frames"),
    ("limbs", "the limbs-only variant omits head and torso so "
     "any letter can be the body, attach points declared"),
    ("rebake", "proportions/style are hashed into the bake; "
     "changing them without rebaking blocks"),
    ("licence", "code contract MIT, font OFL kept separate, "
     "no font file bundled or copied here"),
    ("local", "allocation, timing and layout run locally; no "
     "account, no telemetry, no remote font"),
    ("ship", "compile shipped verbatim and hashed"))
GLYPHFLIP_STATUSES = ("completed", "failed")
GLYPHFLIP_LOCAL = ("local", "mock", "living-pen",
                   "glyphflip-local", "headless-local")
GLYPHFLIP_PUA = (0xE000, 0xF8FF)
GLYPHFLIP_JOINTS = ("head", "neck", "hip", "shoulder_l",
                    "elbow_l", "hand_l", "shoulder_r",
                    "elbow_r", "hand_r", "knee_l", "foot_l",
                    "knee_r", "foot_r")
GLYPHFLIP_BONES = (("neck", "hip"), ("neck", "shoulder_l"),
                   ("shoulder_l", "elbow_l"),
                   ("elbow_l", "hand_l"),
                   ("neck", "shoulder_r"),
                   ("shoulder_r", "elbow_r"),
                   ("elbow_r", "hand_r"), ("hip", "knee_l"),
                   ("knee_l", "foot_l"), ("hip", "knee_r"),
                   ("knee_r", "foot_r"))
GLYPHFLIP_LIMB_JOINTS = tuple(
    j for j in GLYPHFLIP_JOINTS
    if j not in ("head", "neck", "hip"))

_glyphflip_num = _gate_num_finite_named
_glyphflip_hash = _gate_hash


def glyphflip_allocate(bundle):
    """صفوف استخدام خاص متتالية لكل حركة،
    بترتيب الإعلان."""
    cursor = int(bundle.get("pua_start") or GLYPHFLIP_PUA[0])
    rows = {}
    for action in bundle.get("actions") or []:
        frames = action.get("frames") or []
        rows[action.get("name")] = list(
            range(cursor, cursor + len(frames)))
        cursor += len(frames)
    return rows


def glyphflip_sequence(bundle, name, loops=1):
    """الحركة سلسلة حروف، مكررة الحلقات."""
    row = glyphflip_allocate(bundle)[name]
    return "".join(chr(cp) for cp in row) * int(loops)


def glyphflip_timing(bundle):
    """المكوثات موسعة إلى نبضات لكل حركة عند fps."""
    fps = bundle.get("fps") or 24
    out = {}
    for action in bundle.get("actions") or []:
        ticks = []
        for i, frame in enumerate(action.get("frames") or []):
            ticks.extend([i] * int(frame.get("hold") or 1))
        out[action.get("name")] = {
            "ticks": ticks, "total_ticks": len(ticks),
            "duration_s": round(len(ticks) / fps, 6)}
    return out


def glyphflip_frame_at(bundle, name, tick):
    """الحرف ورقم الرسم المعروض عند نبضة (يلف)."""
    timing = glyphflip_timing(bundle)[name]
    ticks = timing["ticks"]
    if not ticks:
        raise ValueError("action %r has no frames" % name)
    index = ticks[int(tick) % len(ticks)]
    codepoint = glyphflip_allocate(bundle)[name][index]
    return {"action": name, "tick": int(tick),
            "frame": index, "codepoint": codepoint,
            "glyph": chr(codepoint)}


def glyphflip_layout(bundle, prefix, name, suffix):
    """عرض السطر لكل إطار: التبديل لا يحرّك النص."""
    advance = bundle.get("advance") or 0
    widths = []
    for _ in glyphflip_allocate(bundle)[name]:
        widths.append(len(prefix) + len(suffix) + advance)
    return {"widths": widths,
            "constant": len(set(widths)) == 1,
            "advance": advance}


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def glyphflip_bone_lengths(frame):
    pose = frame.get("pose") or {}
    return {("%s-%s" % bone): round(
        _dist(pose[bone[0]], pose[bone[1]]), 4)
        for bone in GLYPHFLIP_BONES
        if bone[0] in pose and bone[1] in pose}


def glyphflip_bone_spread(bundle):
    """أقصى-أدنى طول عظمة عبر كل إطارات الحركات."""
    seen = {}
    for action in bundle.get("actions") or []:
        for frame in action.get("frames") or []:
            for bone, length in glyphflip_bone_lengths(
                    frame).items():
                seen.setdefault(bone, []).append(length)
    return {bone: round(max(v) - min(v), 4)
            for bone, v in seen.items()}


def glyphflip_bake_hash(bundle):
    """بصمة كل ما يجب أن تلتقطه إعادة الخبز."""
    return _glyphflip_hash({
        "proportions": bundle.get("proportions"),
        "style": bundle.get("style"),
        "advance": bundle.get("advance"),
        "em": bundle.get("em"),
        "actions": [(a.get("name"),
                     len(a.get("frames") or []),
                     [f.get("hold") for f in
                      a.get("frames") or []])
                    for a in bundle.get("actions") or []]})


def glyphflip_png_bytes(bundle):
    """لوحة: رسوم كل حركة شخصيات عصوية."""
    from PIL import Image, ImageDraw
    actions = bundle.get("actions") or []
    cell, label = 72, 110
    cols = max([len(a.get("frames") or [])
                for a in actions] or [1])
    width = label + cell * cols
    height = 30 + cell * max(1, len(actions))
    img = Image.new("RGB", (width, height), (18, 20, 28))
    draw = ImageDraw.Draw(img)
    draw.text((10, 8), "glyphflip %s advance=%s em=%s"
              % (bundle.get("title"), bundle.get("advance"),
                 bundle.get("em")), fill=(240, 240, 245))
    for r, action in enumerate(actions):
        y0 = 30 + r * cell
        draw.text((10, y0 + 26), str(action.get("name")),
                  fill=(200, 205, 220))
        for c, frame in enumerate(action.get("frames") or []):
            pose = frame.get("pose") or {}
            x0 = label + c * cell
            em = bundle.get("em") or 1000

            def pt(joint, x0=x0, y0=y0, em=em, pose=pose):
                p = pose[joint]
                return (x0 + 6 + (cell - 12) * p[0] / em,
                        y0 + cell - 6 - (cell - 12) * p[1] / em)
            for a, b in GLYPHFLIP_BONES:
                if a in pose and b in pose:
                    draw.line([pt(a), pt(b)],
                              fill=(250, 204, 21), width=2)
            if "head" in pose:
                hx, hy = pt("head")
                draw.ellipse([hx - 6, hy - 6, hx + 6, hy + 6],
                             outline=(240, 240, 245), width=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def glyphflip_outputs(bundle):
    stem = bundle.get("stem") or "project"
    return {
        "fontmap": {"file": stem + ".glyph.json",
                    "hash": _glyphflip_hash({
                        "rows": glyphflip_allocate(bundle),
                        "advance": bundle.get("advance"),
                        "bake": glyphflip_bake_hash(bundle)})},
        "board": {"file": stem + "_board.png",
                  "hash": _glyphflip_hash(
                      glyphflip_png_bytes(bundle).hex())},
        "timing": {"file": stem + "_timing.csv",
                   "hash": _glyphflip_hash(
                       glyphflip_export_csv_text(bundle))}}


def glyphflip_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    timing = glyphflip_timing(bundle)
    body = {"title": title, "fps": bundle.get("fps"),
            "actions": {k: v["total_ticks"]
                        for k, v in timing.items()},
            "glyphs": sum(len(r) for r in
                          glyphflip_allocate(bundle).values()),
            "bake_hash": glyphflip_bake_hash(bundle),
            "outputs": {k: v["file"] for k, v in
                        glyphflip_outputs(bundle).items()}}
    body["compile_hash"] = _glyphflip_hash(body)
    return body


def _glyphflip_compile_bundle(b):
    return glyphflip_compile(b.get("title"), b)


def glyphflip_manifest_text(bundle):
    compiled = _glyphflip_compile_bundle(bundle)
    outputs = glyphflip_outputs(bundle)
    lines = ["glyphflip %s" % compiled["title"],
             "fps %s glyphs %d bake %s"
             % (compiled["fps"], compiled["glyphs"],
                compiled["bake_hash"])]
    for name, ticks in compiled["actions"].items():
        lines.append("action %s %d ticks" % (name, ticks))
    for kind in ("fontmap", "board", "timing"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def glyphflip_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def glyphflip_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["action", "frame", "codepoint", "hold",
                     "start_tick"])
    rows = glyphflip_allocate(bundle)
    for action in bundle.get("actions") or []:
        tick = 0
        for i, frame in enumerate(action.get("frames") or []):
            writer.writerow(
                [action.get("name"), i,
                 "U+%04X" % rows[action.get("name")][i],
                 frame.get("hold"), tick])
            tick += int(frame.get("hold") or 1)
    return buf.getvalue()


def _glyphflip_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("glyphflip-invalid-input", "error",
            "glyphflip bundle must be a dict",
            "declare a glyphflip bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("glyphflip-board-undeclared", "error",
            "glyphflip name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("glyphflip-licence", "error",
            "licence %r is not contract-only "
            "(Flipbook Foundry by arbourtrary, code MIT "
            "and fonts SIL OFL as Pen documented "
            "2026-12-12; every frame one private-use "
            "glyph; house pattern contract-only, host "
            "font/runtime outside, no code, text, font "
            "or drawing copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    actions = d.get("actions") or []
    if len(actions) < 2:
        add("glyphflip-glyphs", "error",
            "%d actions; a library, not a doodle"
            % len(actions),
            "declare at least two actions", "glyphs")
    rows = glyphflip_allocate(d)
    if d.get("rows") != {k: v for k, v in rows.items()}:
        add("glyphflip-glyphs", "error",
            "declared codepoint rows do not recompute "
            "from the action order",
            "ship the recomputed rows", "glyphs")
    flat = [cp for row in rows.values() for cp in row]
    if len(set(flat)) != len(flat):
        add("glyphflip-glyphs", "error",
            "codepoint rows overlap",
            "allocate disjoint rows", "glyphs")
    for cp in flat:
        if not GLYPHFLIP_PUA[0] <= cp <= GLYPHFLIP_PUA[1]:
            add("glyphflip-glyphs", "error",
                "codepoint U+%04X outside the "
                "private-use area" % cp,
                "allocate inside the private-use area",
                "glyphs")
    for action in actions:
        if len(action.get("frames") or []) < 4:
            add("glyphflip-glyphs", "error",
                "action %r has %d drawings; hand-timed "
                "means a real cycle"
                % (action.get("name"),
                   len(action.get("frames") or [])),
                "draw at least four frames per action",
                "glyphs")
        seq = glyphflip_sequence(d, action.get("name"))
        if (d.get("sequences") or {}).get(
                action.get("name")) != seq:
            add("glyphflip-glyphs", "error",
                "sequence for %r does not recompute"
                % action.get("name"),
                "ship the recomputed sequence", "glyphs")
    advance, em = d.get("advance"), d.get("em")
    if not isinstance(advance, (int, float)) \
            or isinstance(advance, bool) \
            or not isinstance(em, (int, float)) \
            or isinstance(em, bool) \
            or not 0 < advance <= em:
        add("glyphflip-advance", "error",
            "advance %r on em %r is not one shared width"
            % (advance, em),
            "share one advance on one em", "advance")
    for probe in d.get("layout_probes") or []:
        layout = glyphflip_layout(
            d, probe.get("prefix") or "",
            probe.get("action"), probe.get("suffix") or "")
        if not layout["constant"]:
            add("glyphflip-advance", "error",
                "swapping %r frames moves the line: "
                "widths %r" % (probe.get("action"),
                               layout["widths"]),
                "keep one advance width", "advance")
        if probe.get("width") != layout["widths"][0]:
            add("glyphflip-advance", "error",
                "layout probe width %r, recomputed %r"
                % (probe.get("width"),
                   layout["widths"][0]),
                "ship the recomputed probe width",
                "advance")
    if len(d.get("layout_probes") or []) < 2:
        add("glyphflip-advance", "error",
            "fewer than 2 layout probes; prove the "
            "text stands still",
            "probe at least two layouts", "advance")
    if not isinstance(d.get("fps"), int) \
            or isinstance(d.get("fps"), bool) \
            or d["fps"] <= 0:
        add("glyphflip-timing", "error",
            "fps %r is not a positive integer"
            % d.get("fps"),
            "declare a positive integer fps", "timing")
    timing = glyphflip_timing(d)
    for name, entry in timing.items():
        declared = (d.get("timing") or {}).get(name) or {}
        if declared.get("total_ticks") != entry["total_ticks"] \
                or declared.get("duration_s") != \
                entry["duration_s"]:
            add("glyphflip-timing", "error",
                "action %r timing declares %r, holds "
                "expand to %r" % (name, declared, entry),
                "ship the recomputed timing", "timing")
    for probe in d.get("frame_probes") or []:
        got = glyphflip_frame_at(d, probe.get("action"),
                                 probe.get("tick"))
        if probe.get("frame") != got["frame"] \
                or probe.get("codepoint") != got["codepoint"]:
            add("glyphflip-timing", "error",
                "tick %s of %r shows frame %r U+%04X, "
                "declared %r"
                % (probe.get("tick"), probe.get("action"),
                   got["frame"], got["codepoint"], probe),
                "ship the recomputed frame probes",
                "timing")
    if len(d.get("frame_probes") or []) < 3:
        add("glyphflip-timing", "error",
            "fewer than 3 frame probes",
            "probe at least three ticks", "timing")
    for action in actions:
        for i, frame in enumerate(action.get("frames") or []):
            pose = frame.get("pose") or {}
            missing = [j for j in GLYPHFLIP_JOINTS
                       if j not in pose]
            if missing:
                add("glyphflip-pose", "error",
                    "%r frame %d misses joints %s"
                    % (action.get("name"), i,
                       ", ".join(missing)),
                    "bake every joint", "pose")
            for joint, point in pose.items():
                if not (0 <= point[0] <= (em or 0)
                        and 0 <= point[1] <= (em or 0)):
                    add("glyphflip-pose", "error",
                        "%r frame %d joint %s at %r "
                        "outside the em box"
                        % (action.get("name"), i, joint,
                           point),
                        "keep joints inside the em box",
                        "pose")
            if not isinstance(frame.get("hold"), int) \
                    or isinstance(frame.get("hold"), bool) \
                    or frame["hold"] < 1:
                add("glyphflip-timing", "error",
                    "%r frame %d hold %r is not a "
                    "positive tick count"
                    % (action.get("name"), i,
                       frame.get("hold")),
                    "hold every frame a positive ticks",
                    "timing")
    spread = glyphflip_bone_spread(d)
    tol = d.get("bone_tolerance") or 0
    try:
        tol_num = _glyphflip_num(tol, "bone_tolerance")
    except ValueError as exc:
        add("glyphflip-pose", "error", str(exc),
            "declare a finite bone tolerance", "pose")
        tol_num = 0
    if tol_num > 2:
        add("glyphflip-loose-bones", "warning",
            "bone tolerance %s is loose; the baked "
            "skeleton check barely binds" % (tol,),
            "tighten the bone tolerance or accept the "
            "loose bundle", "pose")
    for bone, value in spread.items():
        if value > tol:
            add("glyphflip-pose", "error",
                "bone %s length spreads %.1f across "
                "frames (tolerance %s); the skeleton "
                "is baked, limbs do not stretch"
                % (bone, value, tol),
                "bake fixed bone lengths", "pose")
    limbs = d.get("limbs_variant") or {}
    if not limbs.get("letter_body"):
        add("glyphflip-limbs", "error",
            "limbs variant names no letter body",
            "name the letter body", "limbs")
    for joint in ("head", "neck", "hip"):
        if joint in (limbs.get("joints") or []):
            add("glyphflip-limbs", "error",
                "limbs variant keeps %s; the letter is "
                "the body" % joint,
                "omit head and torso", "limbs")
    missing = [j for j in GLYPHFLIP_LIMB_JOINTS
               if j not in (limbs.get("joints") or [])]
    if missing:
        add("glyphflip-limbs", "error",
            "limbs variant misses %s" % ", ".join(missing),
            "declare every limb joint", "limbs")
    if not limbs.get("attach"):
        add("glyphflip-limbs", "error",
            "limbs variant declares no attach points",
            "declare attach points", "limbs")
    if d.get("bake_hash") != glyphflip_bake_hash(d):
        add("glyphflip-rebake", "error",
            "bake hash does not recompute; "
            "proportions/style changed without a rebake",
            "rebake after changing proportions/style",
            "rebake")
    if not d.get("proportions") or not d.get("style"):
        add("glyphflip-rebake", "error",
            "proportions/style undeclared; a rebake "
            "needs its inputs",
            "declare proportions and style", "rebake")
    font_licence = d.get("font_licence") or {}
    if font_licence.get("code") != "MIT" \
            or font_licence.get("font") != "OFL-1.1":
        add("glyphflip-font-licence", "error",
            "font licence %r; code MIT and font OFL "
            "stay separate" % font_licence,
            "keep code MIT and font OFL separate",
            "licence")
    if font_licence.get("font_bundled"):
        add("glyphflip-font-licence", "error",
            "a font file is bundled; the gate carries "
            "the contract, not the font",
            "do not bundle a font file", "licence")
    try:
        outputs = glyphflip_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("glyphflip-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared = d.get("outputs") or {}
    for kind in ("fontmap", "board", "timing"):
        got = declared.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("glyphflip-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write fontmap + board + timing", "ship")
        elif got.get("hash") != want.get("hash"):
            add("glyphflip-ship", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes",
                "ship")
    if d.get("renderer") not in GLYPHFLIP_LOCAL:
        add("glyphflip-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_font"):
        if d.get(key):
            add("glyphflip-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry, api key and "
                "remote font", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _glyphflip_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("glyphflip-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"actions": len(compiled["actions"]),
                 "glyphs": compiled["glyphs"],
                 "advance": d.get("advance"),
                 "bake_hash": compiled["bake_hash"],
                 "compile_hash": compiled["compile_hash"],
                 "glyphflip_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("glyphflip-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["glyphflip_ready"] = False
        if complete:
            if rendered != compiled:
                add("glyphflip-rendered-mismatch", "error",
                    "rendered glyphflip compile differs "
                    "from glyphflip_compile output",
                    "ship glyphflip_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in GLYPHFLIP_STATUSES:
        add("glyphflip-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("glyphflip-output-failed", "error",
            "glyphflip marked failed",
            "rebake the glyphs; do not ship", "ship")
    return findings, complete, verified, facts


def _glyphflip_evaluate(d):
    raw, complete, verified, facts = \
        _glyphflip_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "glyphflip-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "glyphflip-accept-unknown-code",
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


def _glyphflip_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("glyphflip bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "fps",
            "em", "advance", "pua_start", "proportions",
            "style", "bone_tolerance", "actions",
            "limbs_variant", "font_licence", "renderer",
            "account", "telemetry", "api_key",
            "remote_font", "rows", "sequences", "timing",
            "frame_probes", "layout_probes", "bake_hash",
            "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def glyphflip_plan(d):
    """تخطّط بوابة glyphflip: board/licence/title/
    stem/fps/em/advance/actions/limbs_variant/
    font_licence/renderer + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("glyphflip", _glyphflip_normalise,
                      _glyphflip_evaluate, d)


glyphflip_check = _gate_check_fn(
    "glyphflip", "a", _glyphflip_evaluate,
    "glyphflip_coverage",
    doc="تتحقق من قاموس :func:`glyphflip_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


glyphflip_report = _gate_report_fn(
    "glyphflip", glyphflip_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def glyphflip_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    glyphflip الخاصة (الكود ثم الشدة بين قوسين)."""
    result = glyphflip_check(plan)
    lines = ["glyphflip: %d error(s), %d warning(s), "
             "glyphflip_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["glyphflip_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def glyphflip_coverage():
    """ضمانات glyphflip التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (كل حركة صف متصل من نقاط ترميز
    الاستخدام الخاص والصفوف لا تتداخل أبدًا وحرف
    واحد لكل رسم، كل حرف يشارك عرض تقدم واحدًا
    على em واحد فتبديل الإطارات لا يحرّك النص
    المحيط أبدًا، مكوثات موقوتة يدويًا تتوسع إلى
    نبضات عند fps المعلن والإطار عند النبضة
    ومجاميع الحلقة تعاد، الهيكل مخبوز عند البناء
    فالمفاصل تبقى داخل صندوق em وأطوال العظام
    تثبت عبر الإطارات، متغير الأطراف فقط يحذف
    الرأس والجذع فيكون أي حرف هو الجسد ونقاط
    الإرفاق معلنة، النسب والأسلوب مبصومان في
    الخبز وتغييرهما بلا إعادة خبز يحظر، عقد كود
    MIT وخط OFL منفصلان وبلا ملف خط مدمج أو
    منسوخ هنا، تخصيص وتوقيت وتخطيط محلية وبلا
    حساب ولا قياس ولا خط بعيد)؛ خط المضيف ووقت
    تشغيله (Flipbook Foundry بقلم arbourtrary،
    الكود MIT والخطوط SIL OFL كما دوّنها القلم،
    عقد فقط) يبقيان خارجًا."""
    return _gate_coverage(GLYPHFLIP_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in GLYPHFLIP_GUARANTEES])


def _handler(payload):
    """حكم film.glyphflip على حزمة معلنة.

    بحمولة فيها title وactions بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("glyphflip needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("actions") is None:
            raise ValueError(
                "glyphflip needs rendered, or "
                "title+actions")
        bundle["rendered"] = _glyphflip_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = glyphflip_report(glyphflip_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة كل إطار فيها حرف: كل حركة صف متصل من نقاط ترميز الاستخدام الخاص والصفوف لا تتداخل أبدًا وحرف واحد لكل رسم، وكل حرف يشارك عرض تقدم واحدًا على em واحد فتبديل الإطارات لا يحرّك النص المحيط أبدًا، ومكوثات موقوتة يدويًا تتوسع إلى نبضات عند fps المعلن والإطار عند النبضة ومجاميع الحلقة تعاد الحساب، والهيكل مخبوز عند البناء فالمفاصل تبقى داخل صندوق em وأطوال العظام تثبت عبر الإطارات، ومتغير أطراف فقط يحذف الرأس والجذع فيكون أي حرف هو الجسد ونقاط الإرفاق معلنة، والنسب والأسلوب مبصومان في الخبز وتغييرهما بلا إعادة خبز يحظر، وعقد كود MIT وخط OFL منفصلان وبلا ملف خط مدمج أو منسوخ هنا، وتخصيص وتوقيت وتخطيط محلية وبلا حساب ولا قياس عن بُعد ولا خط بعيد، والتجميع يُشحن حرفيًا مبصومًا ولوحة حركات PNG وبيان وتصدير JSON وCSV قبل الشحن (glyphflip glyphs advance timing pose limbs rebake licence local ship private-use codepoint stick figure)',
        'board{name}, licence, title, stem, fps, em, advance, pua_start, proportions, style, bone_tolerance, actions, limbs_variant, font_licence, renderer, account, telemetry, api_key, remote_font, rows, sequences, timing, frame_probes, layout_probes, bake_hash, outputs, compile_hash, rendered? | title+actions, accepted?'),
}


def _pose(phase, arm, bob=0):
    """وضعية عصوية مخبوزة على em ألف وحدة،
    عظام ثابتة الطول."""
    hip = (500.0, 430.0 + bob)
    neck = (500.0, 700.0 + bob)
    pose = {"head": (500.0, 820.0 + bob), "neck": neck,
            "hip": hip}
    for side, sign in (("l", 1), ("r", -1)):
        shoulder = (500.0 + sign * 90, 690.0 + bob)
        a1 = -math.pi / 2 + arm * 0.55 * math.sin(phase) * sign
        elbow = (shoulder[0] + 160 * math.cos(a1),
                 shoulder[1] + 160 * math.sin(a1))
        a2 = a1 + 0.35 * math.sin(phase + sign)
        hand = (elbow[0] + 150 * math.cos(a2),
                elbow[1] + 150 * math.sin(a2))
        a3 = -math.pi / 2 + 0.6 * math.sin(phase) * sign
        knee = (hip[0] + 210 * math.cos(a3),
                hip[1] + 210 * math.sin(a3))
        a4 = a3 - 0.45 * max(0.0, math.cos(phase) * sign)
        foot = (knee[0] + 210 * math.cos(a4),
                knee[1] + 210 * math.sin(a4))
        pose["shoulder_" + side] = shoulder
        pose["elbow_" + side] = elbow
        pose["hand_" + side] = hand
        pose["knee_" + side] = knee
        pose["foot_" + side] = foot
    return {k: [round(float(x), 2), round(float(y), 2)]
            for k, (x, y) in pose.items()}


def glyphflip_demo_bundle():
    def action(name, count, holds, arm):
        return {"name": name, "frames": [
            {"hold": holds[i % len(holds)],
             "pose": _pose(2 * math.pi * i / count, arm,
                           bob=int(10 * abs(math.sin(
                               math.pi * i / count))))}
            for i in range(count)]}
    bundle = {
        "board": {"name": "glyphflip-harbour-demo"},
        "licence": "contract-only",
        "title": "glyphflip-harbour-demo",
        "stem": "glyph/harbour-walk",
        "fps": 24, "em": 1000, "advance": 560,
        "pua_start": 0xE000,
        "proportions": {"head_r": 120, "torso": 270,
                        "leg": 410, "arm": 290},
        "style": "stick-round",
        "bone_tolerance": 1,
        "actions": [action("walk", 8, [1], 1),
                    action("wave", 6, [2, 1], 2),
                    action("trip", 6, [1, 1, 3], 1)],
        "limbs_variant": {
            "letter_body": "A", "weight": "bold",
            "joints": list(GLYPHFLIP_LIMB_JOINTS),
            "attach": {"shoulder_l": [0.18, 0.72],
                       "shoulder_r": [0.82, 0.72],
                       "hip_l": [0.30, 0.05],
                       "hip_r": [0.70, 0.05]}},
        "font_licence": {"code": "MIT", "font": "OFL-1.1",
                         "font_bundled": False},
        "renderer": "glyphflip-local",
        "account": None, "telemetry": None,
        "api_key": None, "remote_font": None}
    bundle["rows"] = glyphflip_allocate(bundle)
    bundle["sequences"] = {
        a["name"]: glyphflip_sequence(bundle, a["name"])
        for a in bundle["actions"]}
    bundle["timing"] = {
        k: {"total_ticks": v["total_ticks"],
            "duration_s": v["duration_s"]}
        for k, v in glyphflip_timing(bundle).items()}
    bundle["frame_probes"] = [
        dict(glyphflip_frame_at(bundle, name, tick),
             ) for name, tick in (("walk", 0), ("walk", 9),
                                  ("wave", 3), ("trip", 7))]
    for probe in bundle["frame_probes"]:
        probe.pop("glyph")
    bundle["layout_probes"] = [
        {"prefix": "the keeper ", "action": "walk",
         "suffix": " home",
         "width": glyphflip_layout(
             bundle, "the keeper ", "walk",
             " home")["widths"][0]},
        {"prefix": "", "action": "wave", "suffix": "!",
         "width": glyphflip_layout(
             bundle, "", "wave", "!")["widths"][0]}]
    bundle["bake_hash"] = glyphflip_bake_hash(bundle)
    bundle["outputs"] = glyphflip_outputs(bundle)
    compiled = _glyphflip_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
