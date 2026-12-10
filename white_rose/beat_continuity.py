"""المخرج: ورقة إيقاع بالفريم (هوك ≤ 1.5 ث، مقاسات لقطة ماتتكررش ورا بعض،
كاميرا دايمًا بتتحرك)، وفحص الاستمرارية للقطات المكتوبة قبل أي رندر.

إعادة تنفيذ مستقلة؛ قواعد الاستمرارية مدروسة من ``rose_continuity_v69.py``
(sha256 17ebd17d7ea515af2611e09aec14bff3447b179c9b945c46d9bb1530796ec8e9)
وورقة الإخراج من ``rose_direct_v71.py``
(sha256 f3966f0c2d90cf6e2f9753bc44fd365d7c66ba34ee39a57da864f765a0373e11)
للوردة الحمراء، من غير نسخ أو استيراد.

الحدود: فحص للخطة المكتوبة بس، مش للفريمات المرندرة.
"""
import math

SHOT_TYPES = frozenset(("wide", "establishing", "medium", "close", "extreme-close", "macro", "low-angle",
                        "high-angle", "over-the-shoulder", "pov", "insert", "two-shot", "aerial", "dynamic"))
_STATIC = frozenset(("", "static", "locked", "locked-off", "none", "still"))
_CUTS = frozenset(("motion", "match", "hard", "dissolve", "whip"))
_ROLES = {
    "hook": "خطّاف: أقوى صورة أو سؤال في أول ثانية ونص.",
    "setup": "المكان ومين وعايز إيه.",
    "build": "التصعيد: عقبة أو معلومة جديدة.",
    "turn": "القلبة: حاجة بتغيّر اتجاه اللي قبلها.",
    "peak": "الذروة البصرية.",
    "payoff": "النتيجة ورد الفعل، ومساحة للنص الختامي.",
}
_SIZES = ("close", "wide", "medium", "extreme-close", "low-angle", "over-the-shoulder")
_MOVES = ("push-in", "track", "orbit", "crane", "whip-pan", "pull-out")


def beat_sheet(payload):
    seconds = payload.get("seconds")
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or not 3 <= seconds <= 600:
        raise ValueError("seconds must be from 3 to 600")
    fps = payload.get("fps", 30)
    if type(fps) is not int or not 12 <= fps <= 120:
        raise ValueError("fps must be an integer 12-120")
    total = round(seconds * fps)
    if seconds <= 12:
        roles = ["hook", "build", "payoff"]
    elif seconds <= 30:
        roles = ["hook", "setup", "build", "peak", "payoff"]
    else:
        middle = max(0, round((seconds - 30) / 10))
        roles = ["hook", "setup", "build"] + ["build"] * min(middle, 40) + ["turn", "peak", "payoff"]
    hook = min(int(1.5 * fps), max(1, total // 4))
    weights = {"setup": 1.0, "build": 1.4, "turn": 1.0, "peak": 1.2, "payoff": 1.0}
    rest = roles[1:]
    share = sum(weights[r] for r in rest)
    shots, cursor, done = [], hook, 0.0
    ends = [hook]
    for role in rest:
        done += weights[role]
        ends.append(hook + round((total - hook) * done / share))
    ends[-1] = total
    start = 0
    for n, (role, end) in enumerate(zip(roles, ends)):
        shots.append({"id": f"S{n + 1}", "role": role, "direction": _ROLES[role],
                      "start_frame": start, "end_frame": end, "seconds": round((end - start) / fps, 3),
                      "shot_type": _SIZES[n % len(_SIZES)], "camera_move": _MOVES[n % len(_MOVES)],
                      "cut_in": "motion" if n % 2 else "match", "subject_motion": ""})
        start = end
    return {"type": "beat_sheet", "fps": fps, "duration_frames": total, "shots": shots,
            "next": "اكتب subject_motion لكل لقطة، وبعدين شغّل direct.continuity_check.",
            "limits": "اقتراح إيقاع ثابت؛ المخرج يغيّره حسب الأغنية أو الكلام."}


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def continuity_check(payload):
    fps = payload.get("fps", 30)
    if type(fps) is not int or not 1 <= fps <= 240:
        raise ValueError("fps must be an integer 1-240")
    shots = payload.get("shots")
    if not isinstance(shots, list) or not 1 <= len(shots) <= 400:
        raise ValueError("shots must be a list of 1-400 items")
    allow_static = payload.get("allow_static") is True
    issues, changes_log, seen = [], [], set()

    def issue(severity, shot, code, message):
        issues.append({"severity": severity, "shot": shot, "code": code, "message": message})

    cursor, previous, state = 0, None, {}
    for n, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("each shot must be an object")
        sid = str(shot.get("id", n + 1))[:40]
        if sid in seen:
            raise ValueError(f"duplicate shot id {sid}")
        seen.add(sid)
        a, b = shot.get("start_frame"), shot.get("end_frame")
        if type(a) is not int or type(b) is not int or not 0 <= a <= 10**8 or not 0 <= b <= 10**8:
            raise ValueError(f"shot {sid}: start_frame/end_frame must be whole frames")
        if b <= a:
            issue("error", sid, "empty_shot", "اللقطة فاضية أو بالعكس.")
        elif b - a < fps // 2:
            issue("warning", sid, "very_short_beat", f"{b - a} فريم بس (أقل من نص ثانية).")
        if a != cursor:
            issue("error", sid, "timeline_gap" if a > cursor else "timeline_overlap",
                  f"بتبدأ عند {a} واللي قبلها خلص عند {cursor}.")
        cursor = max(cursor, b)
        kind = _text(shot.get("shot_type")).lower()
        if kind not in SHOT_TYPES:
            issue("error", sid, "unknown_shot_type", f"نوع لقطة غير معروف: {kind or 'فاضي'}")
        if previous and kind and kind == previous["kind"]:
            issue("error", sid, "repeated_shot_type", f"نفس مقاس اللقطة اللي قبلها ({kind}).")
        if _text(shot.get("camera_move")).lower() in _STATIC and not allow_static:
            issue("error", sid, "static_camera", "الكاميرا ثابتة طول اللقطة (خطر شكل العرض بالشرايح).")
        if not _text(shot.get("subject_motion")) and not allow_static:
            issue("error", sid, "no_subject_motion", "مفيش حركة مكتوبة جوه الكادر.")
        cut = _text(shot.get("cut_in", "motion")).lower()
        if previous:
            if cut not in _CUTS:
                issue("error", sid, "unknown_cut", f"انتقال غير معروف: {cut}")
            elif cut == "hard" and not _text(shot.get("hard_cut_reason")):
                issue("error", sid, "unjustified_hard_cut", "قطع حاد من غير سبب مكتوب.")
        new_state, reasons = shot.get("state", {}), shot.get("changes", {})
        if not isinstance(new_state, dict) or not isinstance(reasons, dict) or len(new_state) > 50:
            raise ValueError(f"shot {sid}: state and changes must be small objects")
        for key, value in new_state.items():
            if not (value is None or isinstance(value, (str, bool, int))
                    or (isinstance(value, float) and math.isfinite(value))):
                raise ValueError(f"shot {sid}: state values must be text, numbers or booleans")
            # (النوع، القيمة): 1 غير true.
            if previous and key in state and (type(state[key]), state[key]) != (type(value), value):
                reason = _text(reasons.get(key))
                if reason:
                    changes_log.append({"shot": sid, "key": key, "from": state[key], "to": value, "reason": reason})
                else:
                    issue("error", sid, "continuity_drift", f"«{key}» اتغيّر من {state[key]!r} لـ {value!r} من غير سبب.")
        state.update(new_state)
        if previous and previous["action"] and not _text(shot.get("action_result")):
            issue("error", sid, "dangling_action", f"الفعل «{previous['action']}» مالوش نتيجة في اللقطة دي.")
        previous = {"kind": kind, "action": _text(shot.get("action_start")), "id": sid}
    expected = payload.get("duration_frames")
    if expected is not None:
        if type(expected) is not int:
            raise ValueError("duration_frames must be an integer")
        if cursor != expected:
            issue("error", "timeline", "duration_mismatch", f"اللقطات بتخلص عند {cursor} والمطلوب {expected}.")
    if previous and previous["action"] and payload.get("final_action_resolved") is not True:
        issue("warning", previous["id"], "dangling_action", "آخر لقطة بتبدأ فعل مابيخلصش.")
    errors = sum(i["severity"] == "error" for i in issues)
    return {"type": "continuity_check", "pass": errors == 0, "errors": errors,
            "warnings": len(issues) - errors, "issues": issues, "frames": cursor,
            "seconds": round(cursor / fps, 3), "justified_changes": changes_log,
            "limits": "فحص الخطة المكتوبة بس؛ راجع الفيديو المرندر لوحده."}


HANDLERS = {"direct.beat_sheet": beat_sheet, "direct.continuity_check": continuity_check}
INFO = {
    "direct.beat_sheet": ("ورقة إيقاع بالفريم: هوك قصير ومقاسات وحركات متنوعة", "seconds, fps?"),
    "direct.continuity_check": ("فحص استمرارية قايمة اللقطات قبل الرندر", "shots[{id,start_frame,end_frame,shot_type,camera_move,subject_motion,...}], fps?, duration_frames?"),
}
