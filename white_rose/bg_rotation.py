"""تدوير خلفيات الريل بلا إعادة استخدام داخل الريل الواحد.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
محرك Red Rose في kosif199022-jpg/golden-dragon-alloy-private
@ cf87f36f (نموذج فقط — دراسة، لا نسخ حرفي ولا استيراد):

* المدخل: قائمة خلفيات (``id`` و``duration`` ووسوم مزاج) +
  لقطات تحتاج خلفية (``id`` و``duration`` ومزاج) + قائمة
  الخلفيات المستخدمة قبلًا (ids، وقد يتكرر الـ id فيها بعدد
  مرات استخدامه السابق).
* الخرج: تعيين خلفية لكل لقطة — بلا تكرار داخل الريل الواحد
  ما دام في خلفيات جديدة، وعند نفاد الجديد تُعاد الخلفية
  الأقل استخدامًا قبلًا؛ وسوم المزاج تُحترَم قدر الإمكان؛
  والتقرير يسجّل الخلفيات غير المستخدمة وأي تكرار اضطراري.

قواعد الاختيار (حتمية، بترتيب الأولوية لكل لقطة):
1. لم تُستخدَم بعد داخل هذا الريل — وعند نفاد الجديد، الأقل
   تكرارًا داخل الريل نفسه.
2. مطابقة المزاج: خلفية تشارك اللقطة وسم مزاج واحدًا على الأقل
   (لقطة بلا وسوم مزاج تقبل أي خلفية).
3. الأقل استخدامًا قبلًا (عدد مرات ظهور الـ id في قائمة
   المستخدمة قبلًا).
4. ملاءمة المدة: الأقصر بين الخلفيات التي تغطي مدة اللقطة؛
   وإن لم تغطِّ أي خلفية المدة فالأطول المتاح.
5. ترتيب الإدخال لكسر أي تعادل — لا عشوائية أبدًا.

القيود: المكتبة القياسية فقط. الـ ids نصوص فريدة داخل كل
قائمة؛ المدد أرقام موجبة بالثواني؛ وسوم المزاج نصوص. لقطات
بلا خلفيات متاحة خطأ صريح (لا يُخمَّن تعيين). التكرار
الاضطراري لا يُخفى: يُسجَّل في التعيين نفسه وفي التقرير.

طريقة القبول: ``python3 -m unittest tests.test_bg_rotation``
— لا تكرار داخل الريل، واحترام قائمة المستخدمة قبلًا،
ومطابقة المزاج، وحالة نفاد الخلفيات الجديدة، وحالة فارغة.
"""

BG_ROTATION_KIND = "white-rose-bg-rotation/1"

_FINDING_CODES = ("no-backgrounds", "forced-repeat",
                  "mood-mismatch", "unused-backgrounds",
                  "empty-shots", "duplicate-id", "bad-duration",
                  "bad-mood")


def _require_id(value, what):
    if not isinstance(value, str) or not value:
        raise ValueError("bg_rotation: %s id must be a non-empty "
                         "string, got %r" % (what, value))
    return value


def _require_duration(value, what):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("bg_rotation: %s duration must be a number, "
                         "got %r" % (what, value))
    if value <= 0:
        raise ValueError("bg_rotation: %s duration must be positive, "
                         "got %r" % (what, value))
    return float(value)


def _require_moods(value, what):
    if value is None:
        return []
    if not isinstance(value, (list, tuple)):
        raise ValueError("bg_rotation: %s moods must be a list of "
                         "strings, got %r" % (what, value))
    out = []
    for tag in value:
        if not isinstance(tag, str) or not tag:
            raise ValueError("bg_rotation: %s moods must be "
                             "non-empty strings, got %r" % (what, tag))
        out.append(tag)
    return out


def _normalise_backgrounds(backgrounds):
    if not isinstance(backgrounds, (list, tuple)):
        raise ValueError("bg_rotation: backgrounds must be a list")
    seen = set()
    out = []
    for i, bg in enumerate(backgrounds):
        if not isinstance(bg, dict):
            raise ValueError("bg_rotation: background %d must be a "
                             "dict, got %r" % (i, bg))
        bg_id = _require_id(bg.get("id"), "background %d" % i)
        if bg_id in seen:
            raise ValueError("bg_rotation: duplicate background id "
                             "%r" % bg_id)
        seen.add(bg_id)
        out.append({"id": bg_id,
                    "duration": _require_duration(
                        bg.get("duration"), "background %r" % bg_id),
                    "moods": _require_moods(bg.get("moods"),
                                            "background %r" % bg_id),
                    "index": i})
    return out


def _normalise_shots(shots):
    if not isinstance(shots, (list, tuple)):
        raise ValueError("bg_rotation: shots must be a list")
    seen = set()
    out = []
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("bg_rotation: shot %d must be a dict, "
                             "got %r" % (i, shot))
        shot_id = _require_id(shot.get("id"), "shot %d" % i)
        if shot_id in seen:
            raise ValueError("bg_rotation: duplicate shot id %r"
                             % shot_id)
        seen.add(shot_id)
        out.append({"id": shot_id,
                    "duration": _require_duration(
                        shot.get("duration"), "shot %r" % shot_id),
                    "moods": _require_moods(shot.get("moods"),
                                            "shot %r" % shot_id)})
    return out


def _normalise_used_before(used_before):
    if used_before is None:
        return {}
    if not isinstance(used_before, (list, tuple)):
        raise ValueError("bg_rotation: used_before must be a list of "
                         "background ids")
    counts = {}
    for entry in used_before:
        bg_id = _require_id(entry, "used_before entry")
        counts[bg_id] = counts.get(bg_id, 0) + 1
    return counts


def _mood_matches(bg_moods, shot_moods):
    """لقطة بلا وسوم تقبل أي خلفية؛ غير ذلك يلزم وسم مشترك."""
    if not shot_moods:
        return True
    return bool(set(bg_moods) & set(shot_moods))


def _pick(backgrounds, shot, used_in_reel, prior_counts):
    """اختر خلفية للقطة حسب قواعد الأولوية الخمس في الوحدة."""
    def key(bg):
        matched = _mood_matches(bg["moods"], shot["moods"])
        in_reel = used_in_reel.get(bg["id"], 0)
        prior = prior_counts.get(bg["id"], 0)
        covers = bg["duration"] >= shot["duration"]
        # الأقصر بين المغطّية؛ وإن لم تغطِّ أي خلفية فالأطول.
        fit = (-bg["duration"] if not covers else
               bg["duration"])
        return (in_reel,
                0 if matched else 1,
                prior,
                0 if covers else 1,
                fit,
                bg["index"])

    return min(backgrounds, key=key)


def bg_rotation_plan(backgrounds, shots, used_before=None):
    """عيّن خلفية لكل لقطة بلا تكرار داخل الريل ما أمكن.

    ``assignments`` قواميس ``{shot_id, background_id,
    matched_mood, reused, forced_repeat}``؛ ``reused`` تعني أن
    الخلفية ظهرت في قائمة المستخدمة قبلًا، و``forced_repeat``
    تعني أنها تكررت داخل هذا الريل لأن الخلفيات الجديدة نفدت.
    """
    bgs = _normalise_backgrounds(backgrounds)
    shots_n = _normalise_shots(shots)
    prior = _normalise_used_before(used_before)
    if shots_n and not bgs:
        raise ValueError("bg_rotation: %d shot(s) need backgrounds "
                         "but no backgrounds were given"
                         % len(shots_n))
    assignments = []
    used_in_reel = {}
    for shot in shots_n:
        bg = _pick(bgs, shot, used_in_reel, prior)
        forced = bg["id"] in used_in_reel
        assignments.append({
            "shot_id": shot["id"],
            "background_id": bg["id"],
            "matched_mood": _mood_matches(bg["moods"],
                                          shot["moods"]),
            "reused": bg["id"] in prior,
            "forced_repeat": forced})
        used_in_reel[bg["id"]] = used_in_reel.get(bg["id"], 0) + 1
    unused = [bg["id"] for bg in bgs if bg["id"] not in used_in_reel]
    return {"kind": BG_ROTATION_KIND,
            "assignments": assignments,
            "unused_backgrounds": unused,
            "forced_repeats": sum(1 for a in assignments
                                  if a["forced_repeat"]),
            "mood_mismatches": sum(1 for a in assignments
                                   if not a["matched_mood"]),
            "shot_count": len(shots_n),
            "background_count": len(bgs)}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != BG_ROTATION_KIND
            or "assignments" not in plan
            or "unused_backgrounds" not in plan):
        raise ValueError("not a bg_rotation_plan dict")


def bg_rotation_check(plan):
    """افحص خطة التدوير؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    تكرار داخل الريل بلا علامة اضطرار خطأ؛ التكرار الاضطراري
    وعدم مطابقة المزاج تحذيران (مسجَّلان لا مخفيّان)؛ الخلفيات
    غير المستخدمة واللقطات الفارغة ملاحظات.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    seen = set()
    for a in plan["assignments"]:
        if a["background_id"] in seen and not a["forced_repeat"]:
            add("forced-repeat", "error",
                "background %r repeats in the reel without a "
                "forced_repeat flag (shot %r)"
                % (a["background_id"], a["shot_id"]),
                "mark forced repeats or fix the plan")
        seen.add(a["background_id"])
        if a["forced_repeat"]:
            add("forced-repeat", "warning",
                "shot %r reuses background %r: no fresh background "
                "was left" % (a["shot_id"], a["background_id"]),
                "add more backgrounds or shorten the reel")
        if not a["matched_mood"]:
            add("mood-mismatch", "warning",
                "shot %r got background %r with no shared mood tag"
                % (a["shot_id"], a["background_id"]),
                "add a background with the shot's mood or relax "
                "the shot's mood tags")
    if plan["shot_count"] == 0:
        add("empty-shots", "warning",
            "no shots were given — nothing was assigned",
            "give at least one shot to rotate backgrounds for")
    if plan["unused_backgrounds"]:
        add("unused-backgrounds", "warning",
            "%d background(s) unused: %s"
            % (len(plan["unused_backgrounds"]),
               ", ".join(plan["unused_backgrounds"])),
            "unused backgrounds stay available for the next reel")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def bg_rotation_report(plan):
    """تقرير الخطة: تعيينات + غير مستخدمة + تكرار اضطراري، جاهز لـ JSON."""
    _require_plan(plan)
    check = bg_rotation_check(plan)
    result = {"capability": "direct.bg_rotation",
              "kind": BG_ROTATION_KIND,
              "shot_count": plan["shot_count"],
              "background_count": plan["background_count"],
              "forced_repeats": plan["forced_repeats"],
              "mood_mismatches": plan["mood_mismatches"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "assignments": plan["assignments"],
              "unused_backgrounds": plan["unused_backgrounds"]}
    result["text"] = bg_rotation_text(plan)
    return result


def bg_rotation_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = bg_rotation_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["تدوير خلفيات: %d لقطة على %d خلفية، %d تكرار اضطراري، "
             "%d عدم مطابقة مزاج، %d خلفية غير مستخدمة — %s"
             % (plan["shot_count"], plan["background_count"],
                plan["forced_repeats"], plan["mood_mismatches"],
                len(plan["unused_backgrounds"]), status)]
    for a in plan["assignments"]:
        note = ""
        if a["forced_repeat"]:
            note = " (تكرار اضطراري)"
        elif a["reused"]:
            note = " (مستخدمة قبلًا)"
        mood = "مزاج مطابق" if a["matched_mood"] else "مزاج غير مطابق"
        lines.append("%s ← %s [%s]%s"
                     % (a["shot_id"], a["background_id"], mood, note))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _bg_rotation_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("bg_rotation needs a dict payload")
    for field in ("backgrounds", "shots"):
        if field not in payload:
            raise ValueError("bg_rotation needs {'backgrounds': ..., "
                             "'shots': ...}")
    return bg_rotation_report(bg_rotation_plan(
        payload["backgrounds"], payload["shots"],
        payload.get("used_before")))


HANDLERS = {"direct.bg_rotation": _bg_rotation_handler}
INFO = {
    "direct.bg_rotation": ("دوّر خلفيات الريل بلا إعادة استخدام "
                           "داخل الريل الواحد، مع احترام وسوم "
                           "المزاج", "backgrounds, shots, used_before"),
}
