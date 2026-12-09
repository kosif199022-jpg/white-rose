"""خطة فيلم من 9 مراحل + موجز يتحول إلى خطة مع بوابة ادعاءات.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
القلم الحي (دراسة فقط — لا نسخ حرفي ولا استيراد):

* ترتيب المراحل التسع في القلم: storyboard ثم animatic ثم
  حركة الشخصيات والمشاهد ثم الإضاءة ثم الرسم ثم التجميع
  ثم تصميم الصوت ثم تدرج الألوان ثم التصدير. كل مرحلة
  تقرأ مخرجات سابقتها وتترك أثرًا قابلًا للفحص.
* الموجز يتحول إلى direction (فكرة، جمهور، رسالة، مزاج،
  لوحة ألوان، لقطات) + خطة مراحل، وكل مرحلة لها مُدخل
  معلن ومُخرج معلن وتعتمد على سابقتها.
* بوابة الادعاءات: كل ادعاء معتمد يجب أن يُقال في
  الرسالة أو في لقطة، وكل لقطة يجب أن تقول شيئًا من
  الادعاءات المعتمدة أو تُعلَّم بصرية/انتقالية — فلا
  يصل إلى الخطة ادعاء خارج المعتمد.

المكتبة القياسية فقط. تخطيط وفحص فقط: لا رندر فعلي،
لا شبكة، لا خدمات مدفوعة، لا توليد فيديو.
"""

# المراحل التسع بالترتيب: (الاسم، القصد بالعربي، الأثر، المُخرج،
# المدخلات المطلوبة). الأسماء الإنجليزية هي أسماء المراحل
# في النموذج المدروس؛ الوصف والبنية من تنفيذ الوردة.
STAGES = (
    ("storyboard",
     "قائمة اللقطات: ماذا يحدث وبأي ترتيب ولمدة كم",
     "storyboard.json", "storyboard.json",
     ("shots", "message", "audience")),
    ("animatic",
     "توقيت الستوريبورد: عدد الإطارات لكل لقطة والانتقالات",
     "animatic.json", "animatic.json",
     ("shots", "fps", "duration_s")),
    ("animation",
     "حركة الشخصيات والمشاهد على اللقطات",
     "animation.json", "animation.json",
     ("shots", "characters")),
    ("lighting",
     "إضاءة النهار والغروب والليل والتوهج",
     "lighting.json", "lighting.json",
     ("shots", "palette", "mood")),
    ("rendering",
     "رسم الإطارات — تخطيط فقط، لا رندر فعلي في هذه الوحدة",
     "frames/", "frames/",
     ("shots", "fps", "outputs")),
    ("compositing",
     "ترتيب الطبقات بالعمق والمفاتيح والمسحات",
     "composite.json", "composite.json",
     ("shots", "layers")),
    ("sound",
     "تصميم الصوت: شبكة النبضات والموسيقى والمؤثرات والمزج",
     "audio_mix.wav", "audio_mix.wav",
     ("audio", "duration_s")),
    ("grade",
     "تدرج الألوان",
     "grade.json", "grade.json",
     ("shots", "palette")),
    ("export",
     "تصدير الإطارات والصوت إلى MP4 والتحقق منه",
     "out.mp4", "out.mp4",
     ("outputs", "fps", "duration_s")),
)

STAGE_ORDER = tuple(name for name, _p, _a, _o, _i in STAGES)
STAGE_INPUTS = {name: inputs for name, _p, _a, _o, inputs in STAGES}

# أوضاع الموجز في الوردة: صامت، أو مسرود (دعاء/سرد بصوت)، أو ترويجي.
BRIEF_MODES = ("silent-demo", "narrated", "promo")
DEFAULT_OUTPUT = {"name": "master", "width": 1080, "height": 1920,
                  "fps": 30}
DEFAULT_PALETTE = ["#0f172a", "#14b8a6", "#f8fafc"]
DEFAULT_MOOD = {"silent-demo": "عرض هادئ واضح",
                "narrated": "سرد ودود مطمئن",
                "promo": "إطلاق جريء حيوي"}
MIN_DURATION_S = 2
MAX_DURATION_S = 600


def _text(value):
    return str(value or "").strip()


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _content_words(text):
    """كلمات المحتوى العربية: بلا تشكيل ولا تطويل ولا سوابق.

    تُحذف الشدّة والتنوين والتطويل، وتُجرَّد سوابق «ال» و«و» و«ف»
    و«ب» حين يبقى بعدها 3 أحرف فأكثر، وتُحفظ الكلمات من 3 أحرف
    فأكثر — فالكلمة العربية أقصر من الإنجليزية، وعتبة 3 أحرف
    هنا تقابل عتبة النموذج المدروس في لغته.
    """
    words = []
    for raw in str(text or "").split():
        w = "".join(ch for ch in raw.strip(".,;:!?()\"'«»،؛؟")
                    if not ("\u064b" <= ch <= "\u0652" or ch == "\u0640"))
        if not w:
            continue
        for prefix in ("ال", "و", "ف", "ب"):
            if w.startswith(prefix) and len(w) - len(prefix) >= 3:
                w = w[len(prefix):]
                break
        if len(w) >= 3:
            words.append(w)
    return words


def brief_claims_check(brief):
    """بوابة ادعاءات الموجز: المعتمد يُقال، وغير المعتمد يُرفض.

    يعيد ``{"ok", "findings", "covered_claims", "uncovered_claims",
    "uncovered_beats"}``. الادعاء مغطى حين تشترك الرسالة أو
    عناوين اللقطات معه في كلمتي محتوى على الأقل (كلمة واحدة
    حين لا يملك الادعاء إلا كلمة محتوى واحدة)؛ اسم العلامة
    لا يُحسب أبدًا، وكلمة العلامة وحدها لا تكفي. اللقطة مغطاة
    حين تشترك مع ادعاء واحد معتمد في العدد نفسه من الكلمات،
    أو حين يكون نوعها ``visual`` أو ``transition`` — فهي
    لا تقول شيئًا أصلًا. لقطة تقول ما ليس في المعتمد تُرفض
    هنا، قبل أن تصل إلى الخطة.
    """
    brief = brief if isinstance(brief, dict) else {}
    claims = [_text(c) for c in (brief.get("approved_claims") or ())
              if _text(c)]
    message = _text(brief.get("message"))
    beats = list(brief.get("beats") or ())
    brand = brief.get("brand") or {}
    brand_name = brand.get("name") if isinstance(brand, dict) else ""
    brand_words = set(_content_words(brand_name))
    findings = []
    stated = _content_words(message)
    for beat in beats:
        if isinstance(beat, dict):
            stated += _content_words(beat.get("label", ""))
    stated_set = {w for w in stated if w not in brand_words}
    covered, uncovered = [], []
    claim_word_sets = []
    for claim in claims:
        words = [w for w in _content_words(claim) if w not in brand_words]
        claim_word_sets.append(words)
        need = 2 if len(words) >= 2 else len(words)
        if not words or sum(1 for w in words if w in stated_set) >= need:
            covered.append(claim)
        else:
            uncovered.append(claim)
            findings.append("ادعاء معتمد لم يُقَل: %r" % claim)
    uncovered_beats = []
    for beat in beats:
        if not isinstance(beat, dict):
            continue
        kind = _text(beat.get("kind")).casefold()
        if kind in ("visual", "transition"):
            continue
        label = _text(beat.get("label"))
        words = {w for w in _content_words(label) if w not in brand_words}
        hit = False
        for claim_words in claim_word_sets:
            need = 2 if len(claim_words) >= 2 else len(claim_words)
            if claim_words and len(words & set(claim_words)) >= need:
                hit = True
                break
        if words and not hit:
            uncovered_beats.append(label)
            findings.append(
                "لقطة %r تقول ما ليس في الادعاءات المعتمدة — "
                "اعتمد الادعاء أو علّم اللقطة بصرية" % label)
    return {"ok": not findings, "findings": findings,
            "covered_claims": covered, "uncovered_claims": uncovered,
            "uncovered_beats": uncovered_beats}


def film_plan(shots, fps=30, duration_s=None, inputs=None):
    """ابنِ خطة المراحل التسع من لقطات.

    ``shots`` قائمة ``{"label", "start_s"?, "duration_s"?}``؛
    اللقطة بلا مدة صريحة تأخذ ما بقي حتى اللقطة التالية أو
    حتى نهاية المدة. ``inputs`` قاموس المدخلات المتوفرة
    (``shots`` و``message`` و``audio`` ...) — كل مرحلة
    تسجّل ما توفر لها من مدخلاتها وما ينقصها، فالناقص
    يُبلَّغ في :func:`stage_check` ولا يُخترع. الأخطاء
    البنيوية (لا لقطات، مدة غير موجبة، ترتيب زمني مكسور)
    ترفع ``ValueError`` وتسمّي البديل.
    """
    if not isinstance(shots, list) or not shots:
        raise ValueError("film_plan: at least one shot is required")
    if not _number(fps) or int(fps) <= 0:
        raise ValueError("film_plan: fps must be positive")
    fps = int(fps)
    if duration_s is not None and (not _number(duration_s)
                                   or float(duration_s) <= 0):
        raise ValueError("film_plan: duration_s must be positive")
    rows = []
    cursor = 0.0
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("film_plan: shot %d must be a dict" % i)
        label = _text(shot.get("label") or shot.get("description"))
        if not label:
            raise ValueError("film_plan: shot %d needs a label" % i)
        start = shot.get("start_s")
        if start is None:
            start = cursor
        if not _number(start) or float(start) < 0:
            raise ValueError(
                "film_plan: shot %r needs start_s >= 0" % label)
        start = float(start)
        if start < cursor - 0.001:
            raise ValueError(
                "film_plan: shot %r starts at %.3f before %.3f"
                % (label, start, cursor))
        dur = shot.get("duration_s")
        if dur is not None and (not _number(dur) or float(dur) <= 0):
            raise ValueError(
                "film_plan: shot %r needs duration_s > 0" % label)
        rows.append({"shot": "s%02d" % (i + 1), "label": label,
                     "start_s": round(start, 3),
                     "duration_s": (round(float(dur), 3)
                                    if dur is not None else None),
                     "kind": _text(shot.get("kind")) or "claim"})
        cursor = start + (float(dur) if dur is not None else 0.0)
    if duration_s is None:
        if rows[-1]["duration_s"] is None:
            raise ValueError(
                "film_plan: last shot needs duration_s or a duration_s")
        duration_s = rows[-1]["start_s"] + rows[-1]["duration_s"]
    duration_s = float(duration_s)
    for i, row in enumerate(rows):
        if row["duration_s"] is None:
            nxt = (rows[i + 1]["start_s"] if i + 1 < len(rows)
                   else duration_s)
            row["duration_s"] = round(nxt - row["start_s"], 3)
        if row["duration_s"] <= 0:
            raise ValueError(
                "film_plan: shot %r has no time on the timeline"
                % row["label"])
        row["end_s"] = round(row["start_s"] + row["duration_s"], 3)
        row["frames"] = int(round(row["duration_s"] * fps))
        if row["frames"] <= 0:
            raise ValueError(
                "film_plan: shot %r is shorter than one frame" % row["label"])
    total_frames = sum(r["frames"] for r in rows)
    have = inputs if isinstance(inputs, dict) else {}
    stages = []
    for order, (name, purpose, artifact, produces, needs) in enumerate(
            STAGES):
        provided = [n for n in needs if n in have and have[n] is not None]
        missing = [n for n in needs if n not in provided]
        stages.append({"stage": name, "order": order,
                       "purpose_ar": purpose, "artifact": artifact,
                       "produces": produces, "inputs": list(needs),
                       "inputs_provided": provided,
                       "missing_inputs": missing,
                       "depends_on": [STAGE_ORDER[order - 1]]
                       if order else [],
                       "status": "planned"})
    return {"fps": fps, "duration_s": round(duration_s, 3),
            "total_frames": total_frames, "shots": rows,
            "stages": stages,
            "missing_inputs": {s["stage"]: s["missing_inputs"]
                               for s in stages if s["missing_inputs"]}}


# اسم قصير للباني نفسه.
plan = film_plan


def stage_check(plan_result):
    """افحص خطة فيلم: الترتيب، والمدخلات، وزمن اللقطات.

    الناقص يُبلَّغ هنا ولا يُخترع: كل مرحلة بلا مدخلات
    معلنة أو ينقصها مدخل مطلوب تظهر في ``findings``
    بخطأ ``stage-inputs-missing`` يسمّي المرحلة والناقص.
    يعيد ``{"ok", "errors", "warnings", "findings", "stages",
    "missing"}``.
    """
    findings = []
    stages = []
    if isinstance(plan_result, dict):
        stages = plan_result.get("stages") or []
    if len(stages) != len(STAGE_ORDER):
        findings.append({"code": "stage-count", "severity": "error",
                         "stage": "",
                         "message": "الخطة فيها %d مراحل؛ المطلوب %d"
                         % (len(stages), len(STAGE_ORDER))})
    names = [s.get("stage") if isinstance(s, dict) else None
             for s in stages]
    if names and names != list(STAGE_ORDER):
        findings.append({"code": "stage-order", "severity": "error",
                         "stage": "",
                         "message": "ترتيب المراحل مكسور: %s"
                         % " > ".join(str(n) for n in names)})
    missing = {}
    for stage in stages:
        if not isinstance(stage, dict):
            continue
        name = stage.get("stage") or ""
        needs = stage.get("inputs") or []
        if not needs:
            findings.append({"code": "stage-inputs-missing",
                             "severity": "error", "stage": name,
                             "message": "مرحلة %s بلا مدخلات معلنة"
                             % name})
            missing[name] = list(STAGE_INPUTS.get(name, ()))
            continue
        lacks = stage.get("missing_inputs")
        if lacks is None:
            lacks = [n for n in needs
                     if n not in (stage.get("inputs_provided") or ())]
        if lacks:
            missing[name] = list(lacks)
            findings.append({"code": "stage-inputs-missing",
                             "severity": "error", "stage": name,
                             "message": "مرحلة %s ينقصها: %s"
                             % (name, ", ".join(lacks))})
        for key in ("artifact", "produces"):
            if not stage.get(key):
                findings.append({"code": "stage-no-artifact",
                                 "severity": "error", "stage": name,
                                 "message": "مرحلة %s بلا %s"
                                 % (name, key)})
    shots = plan_result.get("shots") or [] if isinstance(plan_result, dict) \
        else []
    duration = plan_result.get("duration_s") if isinstance(
        plan_result, dict) else None
    if shots and _number(duration):
        covered = sum(float(s.get("duration_s") or 0) for s in shots)
        if abs(covered - float(duration)) > 0.01:
            findings.append({"code": "shots-duration-mismatch",
                             "severity": "error", "stage": "",
                             "message": "زمن اللقطات %.3f ث لا يساوي "
                             "مدة الفيلم %.3f ث" % (covered, duration)})
    errors = sum(1 for f in findings if f["severity"] == "error")
    return {"ok": errors == 0, "errors": errors,
            "warnings": len(findings) - errors, "findings": findings,
            "stages": len(stages), "missing": missing}


def film_report(plan_result):
    """تقرير كامل: فحص المراحل + بوابة الادعاءات إن وُجدت + نص."""
    check = stage_check(plan_result)
    claims = plan_result.get("claims") if isinstance(plan_result, dict) \
        else None
    claims_ok = True if claims is None else bool(claims.get("ok"))
    result = {"capability": "direct.film_plan",
              "stages": check["stages"],
              "duration_s": plan_result.get("duration_s")
              if isinstance(plan_result, dict) else None,
              "total_frames": plan_result.get("total_frames")
              if isinstance(plan_result, dict) else None,
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"], "missing": check["missing"],
              "claims": claims, "claims_ok": claims_ok,
              "ok": check["ok"] and claims_ok}
    result["text"] = film_text(plan_result)
    return result


def film_text(plan_result):
    """سطر ملخص + سطر لكل ملاحظة وكل ادعاء غير مغطى."""
    check = stage_check(plan_result)
    claims = plan_result.get("claims") if isinstance(plan_result, dict) \
        else None
    ok = check["ok"] and (claims is None or claims.get("ok"))
    lines = ["خطة فيلم: %d مراحل / %s ث / %s إطار، %d خطأ — %s"
             % (check["stages"],
                plan_result.get("duration_s")
                if isinstance(plan_result, dict) else "?",
                plan_result.get("total_frames")
                if isinstance(plan_result, dict) else "?",
                check["errors"],
                "جاهزة" if ok else "ممنوعة التنفيذ")]
    for f in check["findings"]:
        lines.append("[%s] %s: %s" % (f["code"], f["stage"] or "الخطة",
                                      f["message"]))
    if claims is not None:
        for c in claims.get("uncovered_claims", []):
            lines.append("[claim] ادعاء معتمد لم يُقَل: %s" % c)
        for b in claims.get("uncovered_beats", []):
            lines.append("[claim] لقطة خارج المعتمد: %s" % b)
    return "\n".join(lines)


def brief_manifest_plan(brief, fps=30):
    """حوّل موجزًا إلى direction + خطة فيلم 9 مراحل.

    ``brief``: ``id`` و``mode`` (واحد من :data:`BRIEF_MODES`) و
    ``audience`` و``message`` و``duration_target_seconds`` (2..600)
    و``brand.name`` و``beats`` (``[{"label", "at_seconds", "kind"}]``
    بزمن متزايد داخل المدة) و``approved_claims`` و``outputs``
    (افتراضي master ‏1080×1920) و``audio`` (السرد مطلوب
    لوضع ``narrated``، و``cta`` مطلوب لوضع ``promo``).
    اللقطات تصبح shots: كل لقطة من زمن لقطتها حتى اللقطة
    التالية (والأخيرة حتى نهاية المدة). يعيد ``{"ok", "errors",
    "direction", "stages", "claims", ...}``؛ عند أي خطأ
    بنيوي تكون ``direction`` و``stages`` فارغتين وتسمّي
    ``errors`` ما يجب إصلاحه. لا يرسم ولا يصدّر شيئًا.
    """
    errors = []
    result = {"ok": False, "errors": errors, "direction": {},
              "stages": [], "claims": {}, "local_only": True,
              "paid_routes": False}
    brief = brief if isinstance(brief, dict) else {}
    brief_id = _text(brief.get("id"))
    if not brief_id:
        errors.append("id must be a non-empty string")
    mode = _text(brief.get("mode"))
    if mode not in BRIEF_MODES:
        errors.append("mode must be one of %s" % ", ".join(BRIEF_MODES))
    audience = _text(brief.get("audience"))
    if not audience:
        errors.append("audience must be a non-empty string")
    message = _text(brief.get("message"))
    if not message:
        errors.append("message must be a non-empty string")
    target = brief.get("duration_target_seconds")
    if not _number(target) or not MIN_DURATION_S <= float(target) \
            <= MAX_DURATION_S:
        errors.append("duration_target_seconds must be %d..%d"
                      % (MIN_DURATION_S, MAX_DURATION_S))
        target = None
    brand = brief.get("brand") or {}
    brand_name = _text(brand.get("name")) if isinstance(brand, dict) else ""
    if not brand_name:
        errors.append("brand.name must be a non-empty string")
    beats = brief.get("beats") or []
    if not isinstance(beats, list) or not beats:
        errors.append("beats must be a non-empty list")
        beats = []
    rows = []
    prev = -1.0
    for beat in beats:
        if not isinstance(beat, dict):
            errors.append("each beat must be a dict")
            continue
        label = _text(beat.get("label"))
        if not label:
            errors.append("each beat needs a non-empty label")
        at = beat.get("at_seconds")
        if not _number(at) or float(at) < 0:
            errors.append("beat %r needs at_seconds >= 0" % label)
            continue
        at = float(at)
        if at <= prev:
            errors.append("beat %r at_seconds must increase "
                          "(got %s, previous %s)" % (label, at, prev))
        if target is not None and at >= float(target):
            errors.append("beat %r at_seconds %s must be inside "
                          "duration_target_seconds %s"
                          % (label, at, target))
        prev = at
        rows.append({"label": label, "at_seconds": at,
                     "kind": _text(beat.get("kind")) or "claim"})
    cta = brief.get("cta") or {}
    cta_title = _text(cta.get("title")) if isinstance(cta, dict) else ""
    cta_url = _text(cta.get("url")) if isinstance(cta, dict) else ""
    if mode == "promo" and (not cta_title or not cta_url):
        errors.append("promo mode needs cta.title and cta.url")
    audio = brief.get("audio") or {}
    if not isinstance(audio, dict):
        errors.append("audio must be a dict")
        audio = {}
    if mode == "narrated" and not _text(audio.get("narration")):
        errors.append("narrated mode needs audio.narration")
    outputs = brief.get("outputs") or [dict(DEFAULT_OUTPUT)]
    if not isinstance(outputs, list) or not outputs:
        errors.append("outputs must be a non-empty list")
        outputs = [dict(DEFAULT_OUTPUT)]
    out_rows = []
    for out in outputs:
        if not isinstance(out, dict) or not _text(out.get("name")):
            errors.append("each output needs a name")
            continue
        w, h, f = out.get("width"), out.get("height"), out.get("fps")
        if not all(_number(v) and int(v) > 0 for v in (w, h, f)):
            errors.append("output %r needs width/height/fps > 0"
                          % out.get("name"))
            continue
        out_rows.append({"name": _text(out["name"]), "width": int(w),
                         "height": int(h), "fps": int(f)})
    if errors:
        return result
    if not _number(fps) or int(fps) <= 0:
        errors.append("fps must be positive")
        return result
    fps = int(fps)
    shots = []
    for i, row in enumerate(rows):
        start = row["at_seconds"]
        end = rows[i + 1]["at_seconds"] if i + 1 < len(rows) \
            else float(target)
        shots.append({"label": row["label"], "start_s": start,
                      "duration_s": round(end - start, 3),
                      "kind": row["kind"]})
    tokens = brand.get("tokens") or {} if isinstance(brand, dict) else {}
    palette = []
    for key in ("primary", "accent", "paper"):
        value = _text(tokens.get(key)) if isinstance(tokens, dict) else ""
        if value:
            palette.append(value)
    if len(palette) < 3:
        palette = (palette + DEFAULT_PALETTE)[:3]
    mood = _text(brief.get("mood")) or DEFAULT_MOOD[mode]
    style = _text(brief.get("style")) or "drawn"
    characters = brief.get("characters")
    if characters is None:
        characters = []
    layers = brief.get("layers") or ["text", "background"]
    claims = brief_claims_check(brief)
    direction = {"id": brief_id, "mode": mode, "audience": audience,
                 "message": message, "idea": message, "mood": mood,
                 "palette": palette, "style": style,
                 "cta": {"title": cta_title, "url": cta_url}
                 if cta_title or cta_url else None,
                 "duration_target_seconds": float(target),
                 "brand": {"name": brand_name,
                           "tokens": dict(tokens)
                           if isinstance(tokens, dict) else {}},
                 "beats": [{"label": r["label"],
                            "at_seconds": r["at_seconds"],
                            "kind": r["kind"]} for r in rows],
                 "shots": shots,
                 "approved_claims": claims["covered_claims"]
                 + claims["uncovered_claims"],
                 "outputs": out_rows,
                 "audio": {"music": _text(audio.get("music")),
                           "narration": _text(audio.get("narration")),
                           "subtitles": [_text(s) for s in
                                         audio.get("subtitles") or []]},
                 "characters": list(characters),
                 "layers": list(layers)}
    stage_inputs = {"shots": shots, "message": message,
                    "audience": audience, "fps": fps,
                    "duration_s": float(target),
                    "characters": list(characters),
                    "palette": palette, "mood": mood,
                    "outputs": out_rows, "layers": list(layers),
                    "audio": direction["audio"]}
    built = film_plan(shots, fps=fps, duration_s=float(target),
                      inputs=stage_inputs)
    result["direction"] = direction
    result["stages"] = built["stages"]
    result["shots"] = shots
    result["duration_s"] = built["duration_s"]
    result["total_frames"] = built["total_frames"]
    result["fps"] = fps
    result["claims"] = claims
    result["ok"] = claims["ok"]
    if not claims["ok"]:
        errors.extend(claims["findings"])
    return result


# ---------------------------------------------------------- ربط السجل

def _film_plan_handler(payload):
    if not isinstance(payload, dict) or "brief" not in payload:
        raise ValueError("film_plan needs {'brief': {...}}")
    return film_report(brief_manifest_plan(payload["brief"],
                                           payload.get("fps", 30)))


HANDLERS = {"direct.film_plan": _film_plan_handler}
INFO = {
    "direct.film_plan": ("حوّل موجزًا إلى خطة فيلم 9 مراحل مع بوابة "
                         "ادعاءات", "brief, fps?"),
}
