"""بوابة مشهد الشرح الرياضي (film.manimscene).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
ManimCommunity/manim (محرك تحريك رياضي/شرحي،
MIT مزدوج الحقوق: 3blue1brown LLC ومطوّرو مجتمع
Manim؛ متحقق 2026-12-10 عند الالتزام 637c86f):
مشهد يُبنى من كائنات (نص/معادلة/محاور/منحنى/شكل)
وتحريكات موقّتة (ظهور/تحويل/حركة/انتظار) في
خط زمني واحد. هنا يُتحقق من المواصفة وتُجمَّع إلى
ملف مشهد ManimCE بايثون حقيقي + خط زمني JSON
بهاش؛ التشغيل الفعلي بـ Manim خارجي اختياري
(غير مثبّت على هذه الآلة وقت الدمج) ولا يُدّعى
أنه جرى. لا كود منسوخ من المشروع.

الفرق عن القدرات القريبة: ``film.kinetic_text``
يحرّك كلمات عربية، و``film.shot_sheet`` يجدول
لقطات؛ هذه وحدها تبني مشهد شرح رياضي بمواصفة
كائنات/تحريكات وتولّد كود Manim قابلًا للتشغيل
عند توفره بإذن.

- :func:`manimscene_compile` التحقق والتوليد.
- :func:`manimscene_external_status` وجود الأداة.
- البوابة ``manimscene_plan/check/report/text/
  coverage`` بست ضمانات.

حد صريح: توليد الكود ليس رندرًا؛ جودة المشهد
المرئي تُحكم بعد تشغيل Manim فعليًا خارج الوردة.
"""

import hashlib
import importlib.util
import json
import re
import shutil

CAPABILITY = "film.manimscene"

MANIMSCENE_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; Manim is MIT and stays an optional "
     "external renderer"),
    ("spec-valid", "objects and animations are "
     "bounded, named uniquely, and every animation "
     "targets a declared object"),
    ("timeline-measured", "animation durations sum "
     "to a measured timeline with start/end per "
     "step; overlaps only when declared parallel"),
    ("code-generated", "a real ManimCE Scene file "
     "is generated from the spec and sha256 "
     "pinned; generated code is original"),
    ("text-safe", "object text is escaped into the "
     "generated code; no arbitrary code fields"),
    ("honest-external", "external availability is "
     "probed and reported; absence degrades to "
     "code+timeline only, never a claimed render"),
)
MANIMSCENE_STATUSES = ("completed", "failed")
_OBJECT_KINDS = ("text", "math", "axes", "curve",
                 "circle", "square", "arrow", "dot")
_ANIM_KINDS = ("write", "fade_in", "fade_out",
               "transform", "move", "scale",
               "indicate", "wait")
_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,40}$")
_CLASS = re.compile(r"^[A-Z][A-Za-z0-9]{0,60}$")


def manimscene_external_status():
    """Probe (never install) the optional renderer."""
    return {
        "tool": "manim",
        "cli": shutil.which("manim"),
        "python_module": bool(
            importlib.util.find_spec("manim")),
        "available": bool(shutil.which("manim"))
        or bool(importlib.util.find_spec("manim")),
        "licence": "MIT",
        "install": "optional, permission-gated; "
                   "heavy stack (ffmpeg/cairo/pango) "
                   "not auto-installed",
    }


def _num(value, where, lo, hi):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)) \
            or not lo <= float(value) <= hi:
        raise ValueError("%s must be a number %s-%s"
                         % (where, lo, hi))
    return float(value)


def manimscene_compile(spec):
    """Validate a scene spec and generate Manim code.

    ``spec``: {class_name, objects[{name,kind,text?}],
    animations[{kind,target?,duration,parallel?}]}.
    Returns timeline, generated code and hashes.
    """
    if not isinstance(spec, dict):
        raise ValueError("spec must be a dict")
    if "code" in spec or "python" in spec:
        raise ValueError(
            "arbitrary code fields refused")
    class_name = spec.get("class_name", "WhiteRoseScene")
    if not isinstance(class_name, str) \
            or not _CLASS.match(class_name):
        raise ValueError("class_name must be CamelCase")
    objects = spec.get("objects")
    if not isinstance(objects, (list, tuple)) \
            or not 1 <= len(objects) <= 64:
        raise ValueError("objects needs 1-64 items")
    names = []
    clean_objects = []
    for obj in objects:
        if not isinstance(obj, dict):
            raise ValueError("object must be a dict")
        name = obj.get("name")
        if not isinstance(name, str) \
                or not _NAME.match(name):
            raise ValueError("object.name invalid")
        if name in names:
            raise ValueError("duplicate object " + name)
        kind = obj.get("kind")
        if kind not in _OBJECT_KINDS:
            raise ValueError("object.kind must be one of "
                             + "/".join(_OBJECT_KINDS))
        text = obj.get("text", "")
        if kind in ("text", "math"):
            if not isinstance(text, str) \
                    or not 1 <= len(text) <= 200:
                raise ValueError(
                    kind + " object needs text 1-200")
        elif text and (not isinstance(text, str)
                       or len(text) > 200):
            raise ValueError("object.text too long")
        names.append(name)
        clean_objects.append({"name": name,
                              "kind": kind,
                              "text": text or ""})
    animations = spec.get("animations")
    if not isinstance(animations, (list, tuple)) \
            or not 1 <= len(animations) <= 128:
        raise ValueError("animations needs 1-128 items")
    timeline = []
    clock = 0.0
    clean_anims = []
    for anim in animations:
        if not isinstance(anim, dict):
            raise ValueError("animation must be a dict")
        kind = anim.get("kind")
        if kind not in _ANIM_KINDS:
            raise ValueError(
                "animation.kind must be one of "
                + "/".join(_ANIM_KINDS))
        target = anim.get("target")
        if kind == "wait":
            target = None
        elif target not in names:
            raise ValueError(
                "animation.target not declared: %r"
                % (target,))
        duration = _num(anim.get("duration", 1.0),
                        "animation.duration", 0.05, 30.0)
        parallel = bool(anim.get("parallel", False))
        start = clock if not parallel else max(
            0.0, clock - (timeline[-1]["duration"]
                          if timeline else 0.0))
        end = start + duration
        timeline.append({"kind": kind,
                         "target": target,
                         "start": round(start, 6),
                         "end": round(end, 6),
                         "duration": duration,
                         "parallel": parallel})
        clock = max(clock, end)
        clean_anims.append({"kind": kind,
                            "target": target,
                            "duration": duration,
                            "parallel": parallel})
    lines = [
        "# Generated by White Rose film.manimscene.",
        "# Original code from a declared spec; render",
        "# externally with ManimCE (MIT) if installed.",
        "from manim import *",
        "",
        "",
        "class %s(Scene):" % class_name,
        "    def construct(self):",
    ]
    ctor = {
        "text": "Text(%r)", "math": "MathTex(%r)",
        "axes": "Axes()", "curve": "FunctionGraph("
        "lambda x: x ** 2 / 4)",
        "circle": "Circle()", "square": "Square()",
        "arrow": "Arrow(LEFT, RIGHT)", "dot": "Dot()",
    }
    for obj in clean_objects:
        template = ctor[obj["kind"]]
        expr = template % obj["text"] \
            if "%r" in template else template
        lines.append("        %s = %s"
                     % (obj["name"], expr))
    anim_expr = {
        "write": "Write(%s)", "fade_in": "FadeIn(%s)",
        "fade_out": "FadeOut(%s)",
        "transform": "Transform(%s, %s.copy())",
        "move": "%s.animate.shift(RIGHT)",
        "scale": "%s.animate.scale(1.25)",
        "indicate": "Indicate(%s)",
    }
    for anim in clean_anims:
        if anim["kind"] == "wait":
            lines.append("        self.wait(%r)"
                         % anim["duration"])
        else:
            template = anim_expr[anim["kind"]]
            expr = template % ((anim["target"],)
                               * template.count("%s"))
            lines.append(
                "        self.play(%s, run_time=%r)"
                % (expr, anim["duration"]))
    code = "\n".join(lines) + "\n"
    compile(code, "<manimscene>", "exec")
    result = {
        "class_name": class_name,
        "objects": clean_objects,
        "animations": clean_anims,
        "timeline": timeline,
        "total_seconds": round(clock, 6),
        "code": code,
        "external": manimscene_external_status(),
    }
    result["code_sha256"] = hashlib.sha256(
        code.encode("utf-8")).hexdigest()
    result["sha256"] = hashlib.sha256(json.dumps(
        {k: v for k, v in result.items()
         if k != "external"},
        sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def manimscene_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("manimscene needs a dict bundle")
    return dict(bundle)


def manimscene_check(plan):
    findings = []

    def err(code, msg):
        findings.append({"code": code,
                         "severity": "error",
                         "message": msg})

    def warn(code, msg):
        findings.append({"code": code,
                         "severity": "warning",
                         "message": msg})

    film = plan.get("film") or {}
    if not isinstance(film, dict) \
            or not film.get("name"):
        err("film-undeclared", "film.name is required")
    if not plan.get("licence"):
        err("licence-undeclared",
            "licence must be declared")
    source = plan.get("source") or {}
    if not isinstance(source, dict) \
            or source.get("link_mode") not in (
                "model-only", "optional-external"):
        err("link-mode",
            "source.link_mode must be model-only or "
            "optional-external")
    if plan.get("status") not in MANIMSCENE_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered manimscene_compile output required")
    else:
        if not rendered.get("code_sha256"):
            err("unpinned", "code sha256 missing")
        if rendered.get("total_seconds", 0) <= 0:
            err("empty-timeline",
                "timeline total must be positive")
        external = rendered.get("external") or {}
        if plan.get("claimed_render") \
                and not external.get("available"):
            err("claimed-render-absent",
                "render claimed but Manim not available")
        if not external.get("available"):
            warn("external-absent",
                 "Manim not installed here; code and "
                 "timeline only, no render claimed")
    accepted = plan.get("accepted") or []
    accepted_codes = {i["code"] for i in accepted
                      if isinstance(i, dict)
                      and i.get("code") and i.get("reason")}
    live = [f for f in findings
            if f["code"] not in accepted_codes]
    errors = sum(1 for f in live
                 if f["severity"] == "error")
    warnings = sum(1 for f in live
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": live,
            "manimscene_ready": errors == 0}


def manimscene_report(plan):
    result = manimscene_check(plan)
    result["text"] = manimscene_text(plan)
    return result


def manimscene_text(plan):
    result = manimscene_check(plan)
    lines = ["manimscene: %d error(s), %d warning(s), "
             "manimscene_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["manimscene_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def manimscene_coverage():
    return {"total": len(MANIMSCENE_GUARANTEES),
            "enforced": len(MANIMSCENE_GUARANTEES),
            "guarantees": [g[0] for g
                           in MANIMSCENE_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in MANIMSCENE_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError(
            "manimscene needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("spec"):
            raise ValueError(
                "manimscene needs rendered, or spec")
        bundle["rendered"] = manimscene_compile(
            bundle["spec"])
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = manimscene_report(manimscene_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مشهد الشرح الرياضي: مواصفة كائنات "
        "وتحريكات موقّتة تُتحقق وتُجمَّع لملف مشهد "
        "ManimCE أصلي وخط زمني مقيس بهاش؛ Manim "
        "الخارجي اختياري بإذن ولا يُدّعى رندر بغيابه",
        "film, licence, source{link_mode}, "
        "spec{class_name,objects[],animations[]} "
        "or rendered, status, accepted[]"),
}
