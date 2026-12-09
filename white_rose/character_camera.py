"""ترتيب أجزاء الشخصية + حركة كاميرا حتمية لكل إطار + مشهد قابل للتحرير.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذجين
(لا نسخ حرفي ولا استيراد):

* ترتيب رسم أجزاء الشخصية: كل جزء له عمق — الأبعد يُرسم أولًا
  والأقرب يُرسم فوقه — فالترتيب من الخلف إلى الأمام: خلفية،
  ثم جسم، ثم وجه، ثم تفاصيل أمامية. الجزء الناقص يُبلَّغ
  في الخطة ولا يُخترع.
* مشهد قابل للتحرير: طبقات مسماة (خلفية/شخصية/مقدمة) مع
  مفاتيح زمنية (إطار، هدف، خاصية، قيمة)، قابلة للحفظ
  كـ JSON وإعادة فتحها في مكان آخر دون فقدان الأجزاء.
* حركات كاميرا: وصفات حتمية لكل إطار — pan و tilt و dolly
  و zoom — كل حركة لها نافذة إطارات وتخفيف (linear أو
  smoothstep)، ونفس الإطار يعطي دائمًا نفس القيم.

الشخصيتان الوحيدتان المسموح بهما هما شخصيتا العمل
(بنت بضفيرة طويلة ومعطف خمري وحذاء أحمر؛ ولد بشعر مجعد
ونظارة سوداء ووشاح خمري ومعطف رمادي) — لا شخصيات أخرى
ولا أسماء مخترعة. المكتبة القياسية فقط؛ تخطيط ورياضيات
حركة فقط، لا رسم ولا توليد صور.
"""

import json
import math

# ---------------------------------------------------------------------------
# الشخصيتان: الأجزاء بعمقها ومرساها (كسور من أبعاد اللوحة).
# العمق الأكبر = أقرب إلى المشاهد = يُرسم فوق ما قبله.
# المجموعات: back (خلفية) ثم body (جسم) ثم face (وجه) ثم detail.
# ---------------------------------------------------------------------------

CHARACTERS = {
    "girl": {
        "parts": {
            "back_braid": {"depth": 0.10, "group": "back",
                           "anchor": (0.42, 0.30)},
            "coat_back": {"depth": 0.25, "group": "back",
                          "anchor": (0.50, 0.55)},
            "body": {"depth": 0.40, "group": "body",
                     "anchor": (0.50, 0.55)},
            "boots": {"depth": 0.45, "group": "body",
                      "anchor": (0.50, 0.92)},
            "coat": {"depth": 0.55, "group": "body",
                     "anchor": (0.50, 0.55)},
            "head": {"depth": 0.70, "group": "face",
                     "anchor": (0.50, 0.22)},
            "face": {"depth": 0.80, "group": "face",
                     "anchor": (0.50, 0.24)},
            "front_braid": {"depth": 0.90, "group": "detail",
                            "anchor": (0.58, 0.32)},
        },
        "required": ("body", "coat", "head", "face", "boots",
                     "back_braid", "front_braid"),
    },
    "boy": {
        "parts": {
            "back_hair": {"depth": 0.10, "group": "back",
                          "anchor": (0.50, 0.16)},
            "coat_back": {"depth": 0.25, "group": "back",
                          "anchor": (0.50, 0.55)},
            "body": {"depth": 0.40, "group": "body",
                     "anchor": (0.50, 0.55)},
            "shoes": {"depth": 0.45, "group": "body",
                      "anchor": (0.50, 0.92)},
            "coat": {"depth": 0.55, "group": "body",
                     "anchor": (0.50, 0.55)},
            "scarf": {"depth": 0.62, "group": "detail",
                      "anchor": (0.50, 0.38)},
            "head": {"depth": 0.70, "group": "face",
                     "anchor": (0.50, 0.22)},
            "glasses": {"depth": 0.78, "group": "face",
                        "anchor": (0.50, 0.21)},
            "face": {"depth": 0.80, "group": "face",
                     "anchor": (0.50, 0.24)},
            "front_hair": {"depth": 0.90, "group": "detail",
                           "anchor": (0.50, 0.15)},
        },
        "required": ("body", "coat", "head", "face", "scarf",
                     "glasses", "back_hair", "front_hair"),
    },
}

GROUPS = ("back", "body", "face", "detail")

# حركات الكاميرا: الوصفة تحدد نافذة إطارات وقيم بداية/نهاية.
# pan: إزاحة أفقية/رأسية ككسر من عرض/ارتفاع الإطار.
# tilt: إزاحة رأسية فقط. dolly: تقريب مع انزياح طبقات حسب العمق
# (الأقرب يتحرك أكثر). zoom: تكبير حول نقطة تركيز.
# static: لا حركة.
CAMERA_KINDS = ("static", "pan", "tilt", "dolly", "zoom")
EASINGS = ("linear", "smoothstep")
_MOVE_PARAMS = {
    "static": (),
    "pan": ("dx", "dy"),
    "tilt": ("dy",),
    "dolly": ("scale",),
    "zoom": ("scale",),
}
# أطول ثبات مسموح به قبل التنبيه (ثانيتان).
MAX_STATIC_S = 2.0
# انزياح الطبقات في الـ dolly: بكسل لكل وحدة تكبير عند العمق 1.
DOLLY_SHIFT_PX = 120.0

_SCENE_KINDS = ("background", "character", "foreground")
_SCENE_PROPS = ("x", "y", "scale", "opacity", "rotation")


def _clamp01(x):
    return min(1.0, max(0.0, float(x)))


def _ease(name, phase):
    p = _clamp01(phase)
    if name == "linear":
        return p
    return p * p * (3.0 - 2.0 * p)  # smoothstep


def _lerp(a, b, t):
    return float(a) + (float(b) - float(a)) * t


def _round(value):
    return round(float(value), 4)


def character_parts_plan(character, parts=None, canvas=(1080, 1920)):
    """رتّب أجزاء شخصية من الخلف إلى الأمام.

    ``parts`` اختياري: قاموس جزئي يبدّل مراسي الأجزاء
    (``{"face": {"anchor": (0.5, 0.24)}}``) أو يحذف أجزاءً
    بتمرير قاموس ناقص. الجزء المطلوب الناقص لا يوقف الخطة:
    يُسجَّل في ``missing`` وتكون ``ok`` خطأ — يُبلَّغ لا يُخترع.
    شخصية مجهولة أو جزء مجهول أو مرساة خارج اللوحة خطأ.
    """
    if character not in CHARACTERS:
        raise ValueError(
            "character_camera: unknown character %r -- use one of %s"
            % (character, sorted(CHARACTERS)))
    spec = CHARACTERS[character]
    if parts is not None and not isinstance(parts, dict):
        raise ValueError("character_camera: parts must be a dict")
    unknown = sorted(set(parts or ()) - set(spec["parts"]))
    if unknown:
        raise ValueError("character_camera: unknown parts for %s: %s"
                         % (character, unknown))
    width, height = canvas
    if width <= 0 or height <= 0:
        raise ValueError("character_camera: canvas must be positive")
    chosen = dict(parts) if parts is not None else None
    ordered = sorted(spec["parts"].items(),
                     key=lambda item: (item[1]["depth"], item[0]))
    rows, missing = [], []
    for name, base in ordered:
        if chosen is not None and name not in chosen:
            missing.append(name)
            continue
        override = (chosen or {}).get(name) or {}
        anchor = override.get("anchor", base["anchor"])
        if not (0 <= anchor[0] <= 1 and 0 <= anchor[1] <= 1):
            raise ValueError("character_camera: part %s anchor outside "
                             "canvas" % name)
        rows.append({"part": name, "group": base["group"],
                     "depth": base["depth"],
                     "anchor": (round(float(anchor[0]), 4),
                                round(float(anchor[1]), 4)),
                     "anchor_px": (round(float(anchor[0]) * width, 2),
                                   round(float(anchor[1]) * height, 2))})
    required_missing = [p for p in spec["required"] if p in missing]
    return {"character": character,
            "draw_order": [r["part"] for r in rows],
            "parts": rows, "canvas": (int(width), int(height)),
            "missing": missing, "required_missing": required_missing,
            "ok": not required_missing}


def _normalise_move(move, frames):
    """تحقق من وصفة حركة واحدة وطبّعها."""
    if not isinstance(move, dict):
        raise ValueError("character_camera: camera move must be a dict")
    kind = move.get("kind")
    if kind not in CAMERA_KINDS:
        raise ValueError(
            "character_camera: unknown camera kind %r -- use one of %s"
            % (kind, list(CAMERA_KINDS)))
    try:
        start = int(move.get("start_frame", 0))
        end = int(move.get("end_frame", frames - 1))
    except (TypeError, ValueError):
        raise ValueError("character_camera: move frames must be integers")
    if not (0 <= start < end <= frames - 1):
        raise ValueError(
            "character_camera: move %s window %d..%d outside frames "
            "0..%d" % (kind, start, end, frames - 1))
    easing = move.get("easing", "smoothstep")
    if easing not in EASINGS:
        raise ValueError("character_camera: easing %r -- use one of %s"
                         % (easing, list(EASINGS)))
    frm = move.get("from") or {}
    to = move.get("to") or {}
    if not isinstance(frm, dict) or not isinstance(to, dict):
        raise ValueError("character_camera: move from/to must be dicts")
    params = {}
    for key in _MOVE_PARAMS[kind]:
        if key not in frm or key not in to:
            raise ValueError(
                "character_camera: move %s needs from/to %r"
                % (kind, key))
        try:
            params[key] = (float(frm[key]), float(to[key]))
        except (TypeError, ValueError):
            raise ValueError(
                "character_camera: move %s %s must be numeric"
                % (kind, key))
    if kind in ("dolly", "zoom"):
        for value in params["scale"]:
            if value <= 0:
                raise ValueError(
                    "character_camera: move %s scale must be positive"
                    % kind)
    focus = move.get("focus", (0.5, 0.5))
    if kind == "zoom":
        if not (0 <= focus[0] <= 1 and 0 <= focus[1] <= 1):
            raise ValueError("character_camera: zoom focus outside frame")
    return {"kind": kind, "start_frame": start, "end_frame": end,
            "easing": easing, "params": params,
            "focus": (float(focus[0]), float(focus[1]))}


def camera_moves_plan(moves, frames):
    """طبّع وصفات الكاميرا؛ نوافذ متداخلة خطأ."""
    if not isinstance(moves, list):
        raise ValueError("character_camera: camera moves must be a list")
    plan = [_normalise_move(m, frames) for m in moves]
    plan.sort(key=lambda m: (m["start_frame"], m["end_frame"]))
    for a, b in zip(plan, plan[1:]):
        if b["start_frame"] <= a["end_frame"]:
            raise ValueError(
                "character_camera: overlapping camera moves %s (%d..%d) "
                "and %s (%d..%d)"
                % (a["kind"], a["start_frame"], a["end_frame"],
                   b["kind"], b["start_frame"], b["end_frame"]))
    return plan


def editable_scene_plan(scene):
    """تحقق من مشهد قابل للتحرير وطبّعه.

    ``scene``: ``{"frames", "fps"?, "layers": [...], "keyframes": [...]}``.
    الطبقة: ``{"name", "kind", "character"?}`` — طبقة الشخصية
    تحتفظ بترتيب رسم أجزاء شخصيتها كاملًا داخل المشهد، فإعادة
    فتح المشهد لا تفقد الأجزاء. المفتاح الزمني:
    ``{"frame", "target", "property", "value"}`` — إطاره داخل
    المدة، خاصيته معروفة، ولا تكرار لنفس (إطار، هدف، خاصية).
    المشهد كله يجب أن يكون JSON صالحًا للحفظ والنقل.
    """
    if not isinstance(scene, dict):
        raise ValueError("character_camera: scene must be a dict")
    frames = scene.get("frames")
    if not isinstance(frames, int) or frames <= 0:
        raise ValueError("character_camera: scene frames must be a "
                         "positive int")
    fps = scene.get("fps", 30)
    if float(fps) <= 0:
        raise ValueError("character_camera: scene fps must be positive")
    layers = scene.get("layers") or []
    names = [layer.get("name") for layer in layers]
    if not layers or None in names or len(set(names)) != len(names):
        raise ValueError("character_camera: layer names must be present "
                         "and unique")
    out_layers = []
    for layer in layers:
        kind = layer.get("kind")
        if kind not in _SCENE_KINDS:
            raise ValueError("character_camera: layer %s kind %r -- use "
                             "one of %s" % (layer.get("name"), kind,
                                            list(_SCENE_KINDS)))
        row = {"name": layer["name"], "kind": kind,
               "x": float(layer.get("x", 0.5)),
               "y": float(layer.get("y", 0.5)),
               "scale": float(layer.get("scale", 1.0)),
               "opacity": float(layer.get("opacity", 1.0)),
               "motion": str(layer.get("motion", "static"))}
        if not (0 <= row["x"] <= 1 and 0 <= row["y"] <= 1):
            raise ValueError("character_camera: layer %s position "
                             "outside frame" % row["name"])
        if row["scale"] <= 0 or not 0 <= row["opacity"] <= 1:
            raise ValueError("character_camera: layer %s bad "
                             "scale/opacity" % row["name"])
        if kind == "character":
            who = layer.get("character")
            if who not in CHARACTERS:
                raise ValueError(
                    "character_camera: layer %s needs a known character"
                    % row["name"])
            row["character"] = who
            row["parts"] = character_parts_plan(who)["draw_order"]
        out_layers.append(row)
    if not any(layer["kind"] == "character" for layer in out_layers):
        raise ValueError("character_camera: scene needs at least one "
                         "character layer")
    seen, out_keys = set(), []
    for key in scene.get("keyframes") or []:
        frame = key.get("frame")
        target, prop = key.get("target"), key.get("property")
        if not isinstance(frame, int) or not 0 <= frame < frames:
            raise ValueError("character_camera: keyframe frame %r "
                             "outside 0..%d" % (frame, frames - 1))
        if target not in names:
            raise ValueError("character_camera: keyframe target %r "
                             "is not a layer" % (target,))
        if prop not in _SCENE_PROPS:
            raise ValueError("character_camera: keyframe property %r "
                             "-- use one of %s"
                             % (prop, list(_SCENE_PROPS)))
        if (frame, target, prop) in seen:
            raise ValueError("character_camera: duplicate keyframe "
                             "%d/%s/%s" % (frame, target, prop))
        seen.add((frame, target, prop))
        out_keys.append({"frame": frame, "target": target,
                         "property": prop, "value": key.get("value")})
    out_keys.sort(key=lambda k: (k["frame"], k["target"], k["property"]))
    plan = {"frames": frames, "fps": float(fps),
            "duration_s": round(frames / float(fps), 3),
            "layers": out_layers, "keyframes": out_keys,
            "layer_count": len(out_layers),
            "keyframe_count": len(out_keys)}
    try:
        json.dumps(plan)
    except (TypeError, ValueError) as exc:
        raise ValueError("character_camera: scene is not portable JSON: "
                         "%s" % exc) from exc
    return plan


def character_camera_plan(character, camera, frames, fps=30,
                          canvas=(1080, 1920), parts=None, scene=None):
    """خطة شخصية + كاميرا: ترتيب الأجزاء وحركات الكاميرا والمشهد.

    ``camera`` قاموس ``{"moves": [...]}`` بوصفات من
    :data:`CAMERA_KINDS`. الجزء المطلوب الناقص يُبلَّغ في
    ``missing`` وتكون ``ok`` خطأ دون إيقاف الخطة؛ أخطاء
    النوافذ والتداخل والأنواع ترفع ``ValueError``.
    """
    if not isinstance(frames, int) or frames <= 0:
        raise ValueError("character_camera: frames must be a positive int")
    if float(fps) <= 0:
        raise ValueError("character_camera: fps must be positive")
    if not isinstance(camera, dict):
        raise ValueError("character_camera: camera must be a dict")
    parts_plan = character_parts_plan(character, parts, canvas)
    moves = camera_moves_plan(camera.get("moves") or [], frames)
    scene_plan = (editable_scene_plan(scene) if scene is not None
                  else None)
    if scene_plan is not None and scene_plan["frames"] != frames:
        raise ValueError("character_camera: scene frames %d != plan "
                         "frames %d" % (scene_plan["frames"], frames))
    return {"character": character, "canvas": (int(canvas[0]),
                                               int(canvas[1])),
            "fps": float(fps), "frames": frames,
            "duration_s": round(frames / float(fps), 3),
            "parts": parts_plan, "moves": moves, "scene": scene_plan,
            "missing": parts_plan["missing"],
            "required_missing": parts_plan["required_missing"],
            "ok": parts_plan["ok"]}


def _move_at(plan, frame):
    """الحركة النشطة في الإطار، أو None خارجه."""
    for move in plan["moves"]:
        if move["start_frame"] <= frame <= move["end_frame"]:
            return move
    return None


def character_camera_frame(plan, frame):
    """قيم الكاميرا الحتمية في إطار واحد.

    الإزاحة بالبكسل، والتكبير حول نقطة التركيز، وانزياح
    كل جزء في الـ dolly حسب عمقه (الأقرب يتحرك أكثر).
    نفس الإطار يعطي دائمًا نفس القيم.
    """
    if not isinstance(frame, int) or not 0 <= frame < plan["frames"]:
        raise ValueError("character_camera: frame %r outside 0..%d"
                         % (frame, plan["frames"] - 1))
    width, height = plan["canvas"]
    move = _move_at(plan, frame)
    view = {"frame": frame, "t": round(frame / plan["fps"], 3),
            "kind": "static", "offset_x_px": 0.0, "offset_y_px": 0.0,
            "scale": 1.0, "focus_x": 0.5, "focus_y": 0.5,
            "layer_shifts": []}
    if move is None:
        return view
    span = move["end_frame"] - move["start_frame"]
    progress = _ease(move["easing"],
                     (frame - move["start_frame"]) / span)
    kind = move["kind"]
    view["kind"] = kind
    params = move["params"]
    if kind == "pan":
        view["offset_x_px"] = _round(
            _lerp(params["dx"][0], params["dx"][1], progress) * width)
        view["offset_y_px"] = _round(
            _lerp(params["dy"][0], params["dy"][1], progress) * height)
    elif kind == "tilt":
        view["offset_y_px"] = _round(
            _lerp(params["dy"][0], params["dy"][1], progress) * height)
    elif kind == "dolly":
        scale = _lerp(params["scale"][0], params["scale"][1], progress)
        view["scale"] = _round(scale)
        view["layer_shifts"] = [
            {"part": row["part"],
             "shift_px": _round((scale - 1.0) * DOLLY_SHIFT_PX
                                * row["depth"])}
            for row in plan["parts"]["parts"]]
    elif kind == "zoom":
        view["scale"] = _round(
            _lerp(params["scale"][0], params["scale"][1], progress))
        view["focus_x"], view["focus_y"] = move["focus"]
    return view


def character_camera_check(plan):
    """افحص خطة شخصية + كاميرا؛ الأخطاء تمنع التسليم."""
    findings = []
    for part in plan["required_missing"]:
        findings.append({"code": "missing-part", "severity": "error",
                         "part": part,
                         "message": "الجزء المطلوب %s غائب من خطة "
                                    "الشخصية" % part})
    for move in plan["moves"]:
        if not (0 <= move["start_frame"] < move["end_frame"]
                < plan["frames"]):
            findings.append({"code": "move-out-of-range",
                             "severity": "error", "part": move["kind"],
                             "message": "حركة %s خارج إطارات الخطة"
                                        % move["kind"]})
    if not plan["moves"] or all(m["kind"] == "static"
                                for m in plan["moves"]):
        findings.append({"code": "no-camera-move", "severity": "warning",
                         "part": plan["character"],
                         "message": "لا حركة كاميرا في الخطة؛ المشهد ثابت"})
    for move in plan["moves"]:
        if move["kind"] == "static":
            hold_s = ((move["end_frame"] - move["start_frame"] + 1)
                      / plan["fps"])
            if hold_s > MAX_STATIC_S:
                findings.append({"code": "static-hold-long",
                                 "severity": "warning",
                                 "part": move["kind"],
                                 "message": "ثبات %.1f ثانية أطول من "
                                            "%.1f؛ الكاميرا تموت"
                                            % (hold_s, MAX_STATIC_S)})
    if plan["scene"] is not None:
        for layer in plan["scene"]["layers"]:
            if layer["kind"] == "character":
                kept = layer["parts"]
                want = character_parts_plan(layer["character"])[
                    "draw_order"]
                if kept != want:
                    findings.append({"code": "scene-parts-lost",
                                     "severity": "error",
                                     "part": layer["name"],
                                     "message": "طبقة %s فقدت أجزاء "
                                                "الشخصية" % layer["name"]})
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings,
            "moves": len(plan["moves"]),
            "parts": len(plan["parts"]["parts"])}


def character_camera_report(plan):
    """تقرير كامل: فحص + نص."""
    check = character_camera_check(plan)
    result = {"capability": "direct.character_camera",
              "character": plan["character"],
              "frames": plan["frames"],
              "duration_s": plan["duration_s"],
              "parts": check["parts"],
              "moves": check["moves"],
              "missing": plan["required_missing"],
              "scene_layers": (plan["scene"]["layer_count"]
                               if plan["scene"] else 0),
              "scene_keyframes": (plan["scene"]["keyframe_count"]
                                  if plan["scene"] else 0),
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"],
              "ok": check["ok"] and plan["ok"]}
    result["text"] = character_camera_text(plan)
    return result


def character_camera_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    check = character_camera_check(plan)
    lines = ["شخصية + كاميرا: %s، %d جزء / %d حركة / %d إطار، "
             "%d خطأ — %s"
             % (plan["character"], check["parts"], check["moves"],
                plan["frames"], check["errors"],
                "تُسلَّم" if check["ok"] and plan["ok"]
                else "ممنوعة التسليم")]
    for f in check["findings"]:
        lines.append("[%s] %s: %s" % (f["code"], f["part"], f["message"]))
    lines.append("ترتيب الرسم: %s"
                 % " ← ".join(plan["parts"]["draw_order"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _character_camera_handler(payload):
    if not isinstance(payload, dict) or "character" not in payload:
        raise ValueError("character_camera needs "
                         "{'character': ..., 'camera': ..., 'frames': ...}")
    if "camera" not in payload or "frames" not in payload:
        raise ValueError("character_camera needs 'camera' and 'frames'")
    canvas = payload.get("canvas", (1080, 1920))
    return character_camera_report(character_camera_plan(
        payload["character"], payload["camera"], payload["frames"],
        payload.get("fps", 30), canvas, payload.get("parts"),
        payload.get("scene")))


HANDLERS = {"direct.character_camera": _character_camera_handler}
INFO = {
    "direct.character_camera": ("رتّب أجزاء الشخصية وحرّك الكاميرا "
                                "على الإطارات",
                                "character, camera, frames"),
}
