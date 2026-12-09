"""تجميع ريل كامل: خطة إنتاج واحدة تجمع اللقطات + الصوت + النص
+ الخلفية + الخاتمة.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
تجميع الريل في محرك Red Rose
(kosif199022-jpg/golden-dragon-alloy-private @ cf87f36f —
دراسة النموذج فقط، لا نسخ حرفي ولا استيراد):

* المدخل قاموس عادي (dict) — لا يُستورَد film_plan ولا أي وحدة
  وردة أخرى:
  - ``shots``: لقطات ``{"id", "duration", "description"}``؛
    المدة بالثواني (float) وأكبر من صفر، والـ id فريد.
  - ``audio``: ``{"path", "duration"}``؛ مسار ملف الصوت
    ومدته بالثواني.
  - ``text_lines``: أسطر نص ``{"text", "start", "end"}``
    بتوقيتات داخل مدة الريل.
  - ``backgrounds``: تعيينات خلفية ``{"shot_id": "background"}``
    أو قائمة ``{"shot_id", "background"}``.
  - ``outro`` (اختياري): ``{"duration", "text"}`` — شريحة
    خاتمة في نهاية الريل فقط.
* الخرج خطة إنتاج مرتبة (شرائح زمنية متتالية بلا فجوات ولا
  تداخل): اللقطات بالترتيب من t=0 ثم الخاتمة إن وُجدت.
  مجموع مدة الشرائح = مدة الصوت تمامًا.
* البوابات (``reel_assemble_check``): كل لقطة مغطاة بشريحة،
  لا إطار أول أسود (أول شريحة تبدأ عند 0)، الصوت موجود ومدته
  تطابق مجموع الخطة، كل سطر نص داخل توقيته (start ≥ 0 و
  end ≤ مدة الريل و end > start)، والخاتمة في النهاية فقط.
  لقطة بلا تعيين خلفية تحذير — لا تمنع التسليم.

المكتبة القياسية فقط. كل الأزمنة بالثواني (float)، والخطة
قاموس جاهز لـ JSON.
"""

REEL_ASSEMBLE_KIND = "white-rose-reel-assemble/1"

_TOL = 0.001  # تسامح مطابقة المدد بالثواني

_FINDING_CODES = ("shot-uncovered", "first-frame-black",
                  "audio-missing", "audio-duration-mismatch",
                  "text-out-of-time", "outro-not-last",
                  "background-missing", "timeline-gap",
                  "timeline-overlap", "zero-duration",
                  "empty-shots", "duplicate-shot-id")


def _num(value, what):
    """عدد موجب حقيقي؛ غير ذلك ValueError."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("reel_assemble: %s must be a number, got %r"
                         % (what, value))
    return float(value)


def _positive(value, what):
    value = _num(value, what)
    if value <= 0:
        raise ValueError("reel_assemble: %s must be > 0, got %r"
                         % (what, value))
    return round(value, 3)


def _norm_backgrounds(backgrounds):
    """وحّد تعيينات الخلفية إلى قاموس shot_id → background."""
    if backgrounds is None:
        return {}
    if isinstance(backgrounds, dict):
        out = {}
        for key, value in backgrounds.items():
            if not isinstance(key, str) or not key:
                raise ValueError("reel_assemble: background shot_id "
                                 "must be a non-empty string: %r" % key)
            if not isinstance(value, str) or not value.strip():
                raise ValueError("reel_assemble: background for shot "
                                 "%r must be a non-empty string"
                                 % key)
            out[key] = value
        return out
    if isinstance(backgrounds, list):
        out = {}
        for item in backgrounds:
            if (not isinstance(item, dict)
                    or "shot_id" not in item
                    or "background" not in item):
                raise ValueError("reel_assemble: background entries "
                                 "need {'shot_id', 'background'}: %r"
                                 % (item,))
            if item["shot_id"] in out:
                raise ValueError("reel_assemble: duplicate background "
                                 "for shot %r" % item["shot_id"])
            if (not isinstance(item["background"], str)
                    or not item["background"].strip()):
                raise ValueError("reel_assemble: background for shot "
                                 "%r must be a non-empty string"
                                 % item["shot_id"])
            out[item["shot_id"]] = item["background"]
        return out
    raise ValueError("reel_assemble: backgrounds must be a dict or a "
                     "list, got %r" % (backgrounds,))


def _norm_shots(shots):
    if not isinstance(shots, list) or not shots:
        raise ValueError("reel_assemble: shots must be a non-empty "
                         "list")
    seen = set()
    out = []
    for shot in shots:
        if not isinstance(shot, dict):
            raise ValueError("reel_assemble: each shot must be a "
                             "dict: %r" % (shot,))
        shot_id = shot.get("id")
        if not isinstance(shot_id, str) or not shot_id:
            raise ValueError("reel_assemble: each shot needs a "
                             "non-empty string id: %r" % (shot,))
        if shot_id in seen:
            raise ValueError("reel_assemble: duplicate shot id %r"
                             % shot_id)
        seen.add(shot_id)
        if "duration" not in shot:
            raise ValueError("reel_assemble: shot %r needs a duration"
                             % shot_id)
        out.append({"id": shot_id,
                    "duration": _positive(shot["duration"],
                                          "duration of shot %r"
                                          % shot_id),
                    "description": shot.get("description", "")})
    return out


def _norm_audio(audio):
    if not isinstance(audio, dict):
        raise ValueError("reel_assemble: audio must be a dict "
                         "{'path', 'duration'}")
    path = audio.get("path")
    if not isinstance(path, str) or not path.strip():
        raise ValueError("reel_assemble: audio needs a non-empty "
                         "path")
    if "duration" not in audio:
        raise ValueError("reel_assemble: audio needs a duration")
    return {"path": path,
            "duration": _positive(audio["duration"],
                                  "audio duration")}


def _norm_text_lines(text_lines, total):
    if text_lines is None:
        return []
    if not isinstance(text_lines, list):
        raise ValueError("reel_assemble: text_lines must be a list")
    out = []
    for line in text_lines:
        if not isinstance(line, dict):
            raise ValueError("reel_assemble: each text line must be "
                             "a dict: %r" % (line,))
        text = line.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("reel_assemble: each text line needs "
                             "non-empty text: %r" % (line,))
        if "start" not in line or "end" not in line:
            raise ValueError("reel_assemble: text line %r needs "
                             "start and end" % text)
        start = _num(line["start"], "text start of %r" % text)
        end = _num(line["end"], "text end of %r" % text)
        if start < 0 or end > total + _TOL or end <= start:
            raise ValueError("reel_assemble: text %r out of time "
                             "(%.3f–%.3f outside 0–%.3f)"
                             % (text, start, end, total))
        out.append({"text": text, "start": round(start, 3),
                    "end": round(end, 3)})
    return out


def _norm_outro(outro):
    if outro is None:
        return None
    if not isinstance(outro, dict):
        raise ValueError("reel_assemble: outro must be a dict "
                         "{'duration', 'text'?}")
    if "duration" not in outro:
        raise ValueError("reel_assemble: outro needs a duration")
    return {"duration": _positive(outro["duration"],
                                  "outro duration"),
            "text": outro.get("text", "")}


def reel_assemble_plan(payload):
    """ابنِ خطة إنتاج ريل من قاموس مدخل عادي.

    اللقطات بالترتيب من t=0 ثم الخاتمة إن وُجدت؛ مجموع الشرائح
    = مدة الصوت. مدخل ناقص أو مدة لا تطابق الصوت أو نص خارج
    توقيته أو خاتمة ليست في النهاية: ``ValueError`` — الخاتمة
    تُقبَل هنا في النهاية فقط بالتعريف، فأي خاتمة في غير
    النهاية لا تصل إلى خطة أصلًا ويكشفها ``reel_assemble_check``
    في الخطط المصنوعة يدويًا.
    """
    if not isinstance(payload, dict):
        raise ValueError("reel_assemble: payload must be a dict")
    shots = _norm_shots(payload.get("shots"))
    audio = _norm_audio(payload.get("audio"))
    outro = _norm_outro(payload.get("outro"))
    backgrounds = _norm_backgrounds(payload.get("backgrounds"))
    total = audio["duration"]
    shot_total = round(sum(s["duration"] for s in shots), 3)
    plan_total = shot_total + (outro["duration"] if outro else 0.0)
    if abs(plan_total - total) > _TOL:
        raise ValueError("reel_assemble: shots%s total %.3fs != audio "
                         "duration %.3fs"
                         % (" + outro" if outro else "",
                            plan_total, total))
    text_lines = _norm_text_lines(payload.get("text_lines"), total)
    segments = []
    cursor = 0.0
    for shot in shots:
        end = round(cursor + shot["duration"], 3)
        segments.append({"id": shot["id"], "kind": "shot",
                         "start": round(cursor, 3), "end": end,
                         "duration": shot["duration"],
                         "description": shot["description"],
                         "background": backgrounds.get(shot["id"])})
        cursor = end
    if outro:
        segments.append({"id": "outro", "kind": "outro",
                         "start": round(cursor, 3),
                         "end": round(cursor + outro["duration"], 3),
                         "duration": outro["duration"],
                         "description": outro["text"],
                         "background": None})
    return {"kind": REEL_ASSEMBLE_KIND,
            "duration_s": round(cursor + (outro["duration"] if outro
                                          else 0.0), 3),
            "audio": audio,
            "segments": segments,
            "text_lines": text_lines,
            "shot_ids": [s["id"] for s in shots],
            "outro": outro}


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != REEL_ASSEMBLE_KIND
            or "segments" not in plan or "audio" not in plan
            or "shot_ids" not in plan or "text_lines" not in plan):
        raise ValueError("not a reel_assemble_plan dict")


def reel_assemble_check(plan):
    """افحص خطة تجميع ريل؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    البوابات: كل لقطة مغطاة بشريحة، أول شريحة عند 0 (لا إطار
    أول أسود)، الصوت موجود ومدته تطابق مجموع الخطة، كل سطر نص
    داخل توقيته، والخاتمة — إن وُجدت — شريحة أخيرة وحدها في
    النهاية. لقطة بلا خلفية تحذير.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    segments = plan["segments"]
    audio = plan["audio"]
    total = plan.get("duration_s")
    if not segments:
        add("empty-shots", "error", "plan has no segments",
            "give at least one shot")
    covered = {s.get("id") for s in segments
               if s.get("kind") == "shot"}
    for shot_id in plan["shot_ids"]:
        if shot_id not in covered:
            add("shot-uncovered", "error",
                "shot %r has no segment in the timeline" % shot_id,
                "add the shot to the timeline or drop it from "
                "the shot list")
    if segments:
        if segments[0].get("start") not in (0, 0.0):
            add("first-frame-black", "error",
                "first segment starts at %.3f, not 0 — the first "
                "frame would be black"
                % float(segments[0].get("start") or 0),
                "start the first shot at 0")
        cursor = 0.0
        for seg in segments:
            start = seg.get("start")
            end = seg.get("end")
            if start is None or end is None:
                add("zero-duration", "error",
                    "segment %r has no start/end"
                    % seg.get("id"),
                    "give every segment a start and an end")
                continue
            if end <= start:
                add("zero-duration", "error",
                    "segment %r ends at %.3f, not after its start "
                    "%.3f" % (seg.get("id"), end, start),
                    "give the segment a positive duration")
            if abs(start - cursor) > _TOL:
                if start < cursor:
                    add("timeline-overlap", "error",
                        "segment %r starts at %.3f before the "
                        "previous segment ends at %.3f"
                        % (seg.get("id"), start, cursor),
                        "lay the segments back to back with no "
                        "overlap")
                else:
                    add("timeline-gap", "error",
                        "gap of %.3fs before segment %r (%.3f–%.3f)"
                        % (start - cursor, seg.get("id"), cursor,
                           start),
                        "lay the segments back to back with no gaps")
            cursor = max(cursor, end)
        if total is not None and abs(cursor - total) > _TOL:
            add("timeline-gap", "error",
                "segments end at %.3f but plan duration is %.3f"
                % (cursor, total),
                "make the segments cover the whole plan duration")
    if not isinstance(audio, dict) or not audio.get("path"):
        add("audio-missing", "error", "no audio file in the plan",
            "give the audio path and duration")
    elif total is not None:
        audio_dur = audio.get("duration")
        if audio_dur is None:
            add("audio-missing", "error",
                "audio has no duration",
                "give the audio duration in seconds")
        elif abs(float(audio_dur) - total) > _TOL:
            add("audio-duration-mismatch", "error",
                "audio lasts %.3fs but the plan lasts %.3fs"
                % (float(audio_dur), total),
                "re-time the shots/outro so their total equals "
                "the audio duration")
    if total is not None:
        for line in plan["text_lines"]:
            start = line.get("start")
            end = line.get("end")
            if (start is None or end is None or start < 0
                    or end > total + _TOL or end <= start):
                add("text-out-of-time", "error",
                    "text %r (%.3f–%.3f) is outside the reel "
                    "0–%.3f" % (line.get("text"), start or 0,
                                end or 0, total),
                    "keep every text line inside the reel duration "
                    "with end > start")
    outros = [s for s in segments if s.get("kind") == "outro"]
    for outro in outros:
        if segments and outro is not segments[-1]:
            add("outro-not-last", "error",
                "outro segment %r is not the last segment"
                % outro.get("id"),
                "move the outro to the very end of the timeline")
    if len(outros) > 1:
        add("outro-not-last", "error",
            "%d outro segments — only one outro, at the end"
            % len(outros),
            "keep a single outro segment as the last segment")
    for seg in segments:
        if seg.get("kind") == "shot" and not seg.get("background"):
            add("background-missing", "warning",
                "shot %r has no background assigned"
                % seg.get("id"),
                "assign a background to every shot")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def reel_assemble_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + شرائح ونص، جاهز لـ JSON."""
    _require_plan(plan)
    check = reel_assemble_check(plan)
    result = {"capability": "direct.reel_assemble",
              "kind": REEL_ASSEMBLE_KIND,
              "duration_s": plan["duration_s"],
              "audio_path": plan["audio"].get("path"),
              "audio_duration_s": plan["audio"].get("duration"),
              "shot_count": len(plan["shot_ids"]),
              "segment_count": len(plan["segments"]),
              "text_line_count": len(plan["text_lines"]),
              "has_outro": any(s.get("kind") == "outro"
                               for s in plan["segments"]),
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "segments": plan["segments"],
              "text_lines": plan["text_lines"]}
    result["text"] = reel_assemble_text(plan)
    return result


def reel_assemble_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = reel_assemble_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    outro = ("، خاتمة %.3fs" % plan["segments"][-1]["duration"]
             if plan["segments"]
             and plan["segments"][-1].get("kind") == "outro"
             else "")
    lines = ["تجميع ريل: %.3f ث، %d لقطة، %d سطر نص%s، %s"
             % (plan["duration_s"], len(plan["shot_ids"]),
                len(plan["text_lines"]), outro, status)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _reel_assemble_handler(payload):
    if not isinstance(payload, dict) or "shots" not in payload \
            or "audio" not in payload:
        raise ValueError("reel_assemble needs {'shots': [...], "
                         "'audio': {...}}")
    return reel_assemble_report(reel_assemble_plan(payload))


HANDLERS = {"direct.reel_assemble": _reel_assemble_handler}
INFO = {
    "direct.reel_assemble": ("جمّع ريلًا كاملًا: لقطات + صوت + نص "
                             "+ خلفية + خاتمة في خطة إنتاج واحدة",
                             "shots, audio, text_lines?, "
                             "backgrounds?, outro?"),
}
