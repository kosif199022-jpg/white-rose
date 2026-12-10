"""بوابة بطاقات وصفات اللقطات (film.shotcraft).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
Vincentwei1021/video-shotcraft (بطاقات وصفات
لقطات + خط برومو Remotion؛ كود ووثائق المشروع
Apache-2.0، وRemotion نفسه برخصة منفصلة: مجاني
للأفراد والفرق حتى 3 وغير الربحي، والشركات
الأكبر قد تحتاج رخصة شركة — متحقق 2026-12-10
عند الالتزام 24243ef): لقطة البرومو وصفة معلنة
(هدف/حركة كاميرا/إضاءة/نص على الشاشة/انتقال)
تُركَّب في ستوري بورد موقّت تُقطع حدوده على
ضربات مقيسة. البطاقات هنا أصلية عامة؛ لا بطاقة
ولا كود ولا أصول من المشروع، وRemotion خارجي
اختياري فقط لا يُضمَّن ولا يُدّعى تشغيله.

الفرق عن القدرات القريبة: ``film.cinema_shot``
يخطط لقطة سينمائية، و``film.shot_sheet`` يجدول
إطارات؛ هذه وحدها تركّب وصفات لقطات برومو في
ستوري بورد وتثبّت القطعات على شبكة ضربات.

- :func:`shotcraft_compile` تركيب الستوري بورد.
- البوابة ``shotcraft_plan/check/report/text/
  coverage`` بست ضمانات.

حد صريح: التخطيط والقياس هنا؛ الرندر (Remotion
أو غيره) خارجي، وجودة البرومو تُحكم بعد رندر
فعلي ومعاينة إنسان.
"""

import hashlib
import json

CAPABILITY = "film.shotcraft"

SHOTCRAFT_GUARANTEES = (
    ("declared", "film, licence and source link "
     "declared; Apache-2.0 source model only, "
     "Remotion separate-licence external"),
    ("cards-valid", "recipe cards are original "
     "generic fields, bounded, uniquely named, "
     "with declared camera/light/text/transition"),
    ("board-timed", "storyboard shots laid end to "
     "end with measured start/end and total "
     "against a declared target duration"),
    ("beat-snapped", "cut boundaries snapped to "
     "the nearest supplied beat inside a declared "
     "tolerance; unsnapped cuts listed"),
    ("text-budget", "on-screen text per shot "
     "counted against reading time; overloaded "
     "shots warned, never silently trimmed"),
    ("honest-external", "renderer stays external "
     "and permission-gated; no render claimed"),
)
SHOTCRAFT_STATUSES = ("completed", "failed")
_CAMERAS = ("static", "push-in", "pull-out", "pan",
            "tilt", "orbit", "handheld", "top-down")
_TRANSITIONS = ("cut", "fade", "wipe", "zoom",
                "match", "whip")


def _text(value, where, lo=1, hi=300):
    if not isinstance(value, str) \
            or not lo <= len(value.strip()) <= hi:
        raise ValueError("%s must be text %d-%d chars"
                         % (where, lo, hi))
    return value.strip()


def _num(value, where, lo, hi):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)) \
            or not lo <= float(value) <= hi:
        raise ValueError("%s must be a number %s-%s"
                         % (where, lo, hi))
    return float(value)


def shotcraft_compile(cards, target_seconds=None,
                      beat_times=(), snap_tolerance=0.12):
    """Compose recipe cards into a timed storyboard."""
    if not isinstance(cards, (list, tuple)) \
            or not 1 <= len(cards) <= 64:
        raise ValueError("cards needs 1-64 items")
    beats = []
    for beat in beat_times or ():
        beats.append(_num(beat, "beat_times[]",
                          0.0, 3600.0))
    beats = sorted(set(beats))
    tolerance = _num(snap_tolerance,
                     "snap_tolerance", 0.0, 1.0)
    shots = []
    names = set()
    clock = 0.0
    for card in cards:
        if not isinstance(card, dict):
            raise ValueError("card must be a dict")
        if "code" in card or "remotion" in card:
            raise ValueError(
                "renderer code fields refused")
        name = _text(card.get("name"), "card.name",
                     1, 80)
        if name in names:
            raise ValueError("duplicate card " + name)
        names.add(name)
        camera = card.get("camera", "static")
        if camera not in _CAMERAS:
            raise ValueError("card.camera must be one of "
                             + "/".join(_CAMERAS))
        transition = card.get("transition", "cut")
        if transition not in _TRANSITIONS:
            raise ValueError(
                "card.transition must be one of "
                + "/".join(_TRANSITIONS))
        duration = _num(card.get("duration"),
                        "card.duration", 0.2, 60.0)
        text = card.get("on_screen_text", "")
        if text:
            text = _text(text, "card.on_screen_text",
                         1, 200)
        shots.append({
            "name": name,
            "goal": _text(card.get("goal"),
                          "card.goal", 3, 300),
            "camera": camera,
            "light": _text(card.get("light", "soft"),
                           "card.light", 1, 120),
            "transition": transition,
            "on_screen_text": text,
            "duration": duration,
            "start": round(clock, 6),
            "end": round(clock + duration, 6),
        })
        clock += duration
    # Snap interior cut boundaries to nearby beats by
    # shifting the boundary (durations re-measured).
    snapped = []
    unsnapped = []
    for i in range(len(shots) - 1):
        boundary = shots[i]["end"]
        nearest = min(beats,
                      key=lambda b: abs(b - boundary),
                      default=None)
        if nearest is not None \
                and abs(nearest - boundary) <= tolerance \
                and shots[i]["start"] + 0.2 <= nearest \
                <= shots[i + 1]["end"] - 0.2:
            delta = nearest - boundary
            shots[i]["end"] = round(nearest, 6)
            shots[i]["duration"] = round(
                shots[i]["end"] - shots[i]["start"], 6)
            shots[i + 1]["start"] = round(nearest, 6)
            shots[i + 1]["duration"] = round(
                shots[i + 1]["end"]
                - shots[i + 1]["start"], 6)
            snapped.append({"after": shots[i]["name"],
                            "from": boundary,
                            "to": round(nearest, 6),
                            "delta": round(delta, 6)})
        elif beats:
            unsnapped.append(shots[i]["name"])
    overloaded = []
    for shot in shots:
        chars = len(shot["on_screen_text"])
        # ~14 chars/second comfortable reading.
        if chars > shot["duration"] * 14:
            overloaded.append({
                "name": shot["name"], "chars": chars,
                "seconds": shot["duration"]})
    total = round(clock, 6)
    result = {
        "shots": shots,
        "total_seconds": total,
        "target_seconds": target_seconds,
        "target_delta": round(total - target_seconds, 6)
        if target_seconds is not None else None,
        "beat_times": beats,
        "snapped_cuts": snapped,
        "unsnapped_cuts": unsnapped,
        "text_overloaded": overloaded,
        "external": {
            "renderer": "remotion (optional)",
            "licence": "separate; free for "
                       "individuals/teams<=3/"
                       "non-profits, company licence "
                       "may apply above that",
            "available": False,
            "note": "not embedded, not run here"},
    }
    result["sha256"] = hashlib.sha256(json.dumps(
        {k: v for k, v in result.items()
         if k != "external"},
        sort_keys=True,
        ensure_ascii=False).encode("utf-8")).hexdigest()
    return result


def shotcraft_plan(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("shotcraft needs a dict bundle")
    return dict(bundle)


def shotcraft_check(plan):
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
    if plan.get("status") not in SHOTCRAFT_STATUSES:
        err("status", "status must be completed/failed")
    rendered = plan.get("rendered")
    if not isinstance(rendered, dict):
        err("not-rendered",
            "rendered shotcraft_compile output required")
    else:
        if not rendered.get("sha256"):
            err("unpinned", "rendered sha256 missing")
        delta = rendered.get("target_delta")
        if delta is not None and abs(delta) > 0.5:
            warn("target-missed",
                 "board total differs from target by "
                 "%.3fs" % delta)
        for item in rendered.get("text_overloaded", []):
            warn("text-overloaded",
                 "%s: %d chars in %.2fs"
                 % (item["name"], item["chars"],
                    item["seconds"]))
        if rendered.get("unsnapped_cuts"):
            warn("cuts-off-beat",
                 "cuts not on a beat: "
                 + ", ".join(rendered["unsnapped_cuts"]))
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
            "shotcraft_ready": errors == 0}


def shotcraft_report(plan):
    result = shotcraft_check(plan)
    result["text"] = shotcraft_text(plan)
    return result


def shotcraft_text(plan):
    result = shotcraft_check(plan)
    lines = ["shotcraft: %d error(s), %d warning(s), "
             "shotcraft_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["shotcraft_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"],
                                  f["message"]))
    return "\n".join(lines)


def shotcraft_coverage():
    return {"total": len(SHOTCRAFT_GUARANTEES),
            "enforced": len(SHOTCRAFT_GUARANTEES),
            "guarantees": [g[0] for g
                           in SHOTCRAFT_GUARANTEES],
            "pipeline": [
                {"stage": g[0], "status": "covered",
                 "note": g[1]}
                for g in SHOTCRAFT_GUARANTEES]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("shotcraft needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("cards"):
            raise ValueError(
                "shotcraft needs rendered, or cards")
        bundle["rendered"] = shotcraft_compile(
            bundle["cards"],
            target_seconds=bundle.get("target_seconds"),
            beat_times=bundle.get("beat_times", ()),
            snap_tolerance=bundle.get(
                "snap_tolerance", 0.12))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = shotcraft_report(shotcraft_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة وصفات اللقطات: بطاقات برومو أصلية "
        "(هدف/كاميرا/إضاءة/نص/انتقال) تُركَّب في "
        "ستوري بورد موقّت وتُثبَّت قطعاته على ضربات "
        "مقيسة مع ميزانية قراءة للنص؛ الرندر "
        "الخارجي اختياري برخصته المنفصلة",
        "film, licence, source{link_mode}, "
        "cards[], target_seconds?, beat_times[] "
        "or rendered, status, accepted[]"),
}
