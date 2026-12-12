"""فحص جودة الفيلم فنيًا بقواعد السينما قبل الرندر.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة
نموذج القلم الحي ``film_check.py`` (دراسة فقط — لا نسخ
حرفي ولا استيراد): إطار فحص لقطات، وقواعد بيت
سينمائية عشر، وناقد مستقل بثمانية معايير وحدّ شحن.
كل الصياغة والأرقام هنا من فهم القواعد لا من نقلها؛
الكود مكتوب من الصفر.

القواعد العشر (بيانات في :data:`HOUSE_RULES`)،
كلها فحص على الخطة قبل أي رندر:

* المدة ضمن نطاق نوع اللقطة (أداة 3 ث، سينمائية 4–6 ث،
  كشف بطيء 8 ث).
* الكاميرا تتحرك دائمًا ببطء؛ والدوران يمسح 10–40 درجة.
* عمقان مختلفان على الأقل، وإلا فلا اختلاف يفصل
  المقدمة عن الخلفية.
* النص داخل الإطار في البداية والوسط والنهاية معًا.
* فكرة واحدة في اللقطة؛ والعناصر تظهر متدرجة لا دفعة
  واحدة.
* ضوء رئيسي يحدد اتجاه الضوء، مع حافة أو ملء للتشكيل.
* ضباب خفيف يجلس فيه الموضوع.
* حبيبات قليلة جدًا (≤ 0.05).
* التوهج حافة رفيعة ساطعة لا توهج مسطح موحّد.
* التسميات التوضيحية مربعة للكاميرا أثناء الدوران.

وفوقها فحصان على مستوى التسلسل كله (لا اللقطة وحدها):

* اتصال القطع: بداية كل لقطة هي نهاية سابقتها، بلا
  قفزة زمنية.
* النص المعتمد: لا نص على الشاشة خارج قائمة معتمدة
  يقدّمها المتصل (بلا قائمة لا يُفحص النص).

والناقد المستقل يقيّم ثمانية معايير من 10؛ الفيلم
يُشحن فقط عندما يسجّل كل معيار 8 فأكثر، وأسوأ ثلاثة
معايير هي ما يصلحه جولة الإصلاح التالية.

هذا الفحص فني/سينمائي، فوق ``edit.delivery_check``
الذي يفحص الملف تقنيًا بعد الرندر (أبعاد وصوت
و loudness)؛ فحص الجودة هنا يمنع رندر لقطة مخالفة
أصلًا. المكتبة القياسية فقط.
"""

from .gate_report import gate_forward as _gate_forward


CAMERA_KINDS = ("push-in", "push_in", "drift", "orbit", "pan",
                "tilt", "zoom", "dolly", "tracking")
REVEAL_ACTIONS = ("reveal", "appear", "pop-in", "pop_in",
                  "fade-in", "fade_in", "slide-in", "slide_in",
                  "rise", "unfold", "draw-on", "draw_on")
DURATION_RANGES = {"widget": (2.5, 3.5),
                   "cinematic": (4.0, 6.0),
                   "slow_reveal": (7.0, 9.0)}
ORBIT_MIN_DEG = 10.0
ORBIT_MAX_DEG = 40.0
GRAIN_MAX = 0.05
FLAT_BLOOM_MODES = ("flat", "uniform")
CUT_TOLERANCE_S = 0.001

# القاعدة -> (العنوان بالعربي، ماذا تفحص، الخطورة الافتراضية، التلميح)
HOUSE_RULES = {
    "duration": ("مدة اللقطة", "مدة اللقطة ضمن نطاق نوعها",
                 "warning", "قصّر اللقطة أو طوّلها إلى نطاق نوعها، "
                 "أو أعد تسمية نوعها."),
    "camera_move": ("حركة الكاميرا", "الكاميرا تتحرك دائمًا ببطء؛ "
                    "والدوران يمسح 10–40 درجة",
                    "error", "أضف حركة كاميرا بطيئة: اقتراب أو انجراف "
                    "أو دوران 10–40 درجة."),
    "parallax": ("اختلاف العمق", "طبقتا عمق مختلفتان على الأقل "
                 "ليفصل تحرك الكاميرا بينهما",
                 "warning", "أعطِ المقدمة والخلفية عمقين مختلفين "
                 "(مثل 0.3 و 1.0)."),
    "text_in_frame": ("النص داخل الإطار", "النص ثابت ومقروء وداخل "
                      "الإطار طوال حركة الكاميرا",
                      "error", "أبقِ النص داخل الإطار في البداية "
                      "والوسط والنهاية."),
    "one_idea": ("فكرة واحدة", "فكرة واحدة في اللقطة؛ والعناصر "
                 "تظهر واحدًا بعد الآخر",
                 "warning", "أخّر كل العناصر إلا واحدًا؛ أظهر الباقي "
                 "متدرجًا في الزمن."),
    "light": ("الضوء الرئيسي", "ضوء رئيسي يحدد الاتجاه، مع حافة "
              "أو ملء للتشكيل",
              "error", "سمِّ الضوء الرئيسي واتجاهه في الموجز، وأضف "
              "حافة أو ملئًا."),
    "haze": ("الضباب", "ضباب خفيف يجلس فيه الموضوع وتُقرأ فيه "
            "حزم الضوء",
            "warning", "أضف قليلًا من الضباب (0.1–0.3) ليجلس "
            "الموضوع في شيء."),
    "grain": ("الحبيبات", "حبيبات قليلة جدًا في التشطيب",
              "warning", "أبقِ الحبيبات منخفضة جدًا ودَع المُنقّي "
              "يقوم بعمله."),
    "bloom": ("التوهج", "التوهج حافة رفيعة ساطعة لا توهج مسطح "
              "موحّد",
              "warning", "استخدم حافة ساطعة رفيعة مع ضباب متدرج "
              "بدل التوهج المسطح."),
    "label_square": ("التسمية مربعة للكاميرا", "التسميات التوضيحية "
                     "تبقى مربعة للكاميرا أثناء الدوران",
                     "warning", "أبقِ التسميات التوضيحية مربعة "
                     "للكاميرا طوال الدوران لتبقى مقروءة."),
}

SEQUENCE_RULES = {
    "cut_time_jump": ("اتصال القطع", "بداية كل لقطة هي نهاية "
                      "سابقتها بلا قفزة زمنية",
                      "error", "ألصق اللقطات زمنيًا: بداية كل لقطة "
                      "تساوي نهاية سابقتها."),
    "unapproved_text": ("النص المعتمد", "لا نص على الشاشة خارج "
                        "القائمة المعتمدة",
                        "error", "اعتمد النص أولًا أو احذفه من اللقطة."),
}

# المعيار -> (العنوان بالعربي، ماذا ينظر إليه الناقد)
CRITIC_CRITERIA = (
    ("readability", "كل عنصر يُقرأ",
     "كل عنصر على الشاشة يُقرأ من نظرة واحدة"),
    ("collision", "لا تصادم",
     "لا عنصر يصطدم بعنصر آخر"),
    ("label_alignment", "محاذاة التسميات",
     "كل تسمية محاذية للعنصر الذي تسمّيه"),
    ("text_contrast", "تباين النص",
     "النص على الشاشة تباينه كافٍ للقراءة"),
    ("safe_zones", "المناطق الآمنة",
     "كل شيء داخل المناطق الآمنة 9:16 على إطار هاتف"),
    ("edge_cuts", "لا قص عند الحافة",
     "لا شيء مقصوص عند حافة الإطار"),
    ("seam_continuity", "وصلات نظيفة",
     "الوصلات عبر القطع متصلة بلا قفزة"),
    ("motion_alive", "الحركة حية",
     "لا امتداد يتوقف فيه الإطار عن التغير"),
)
_CRITIC_KEYS = tuple(k for k, _, _ in CRITIC_CRITERIA)
_CRITIC_TITLES = {k: t for k, t, _ in CRITIC_CRITERIA}
CRITIC_SHIP_SCORE = 8.0
CRITIC_MAX_SCORE = 10.0
CRITIC_FIX_COUNT = 3


def _num(value, what):
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("film_qa: %s must be a number, got %r"
                         % (what, value))
    if out != out:
        raise ValueError("film_qa: %s must not be NaN" % what)
    return out


def _check_moves(moves, duration, name):
    """تحقق بنيوي من حركات لقطة؛ مشاكل الجودة للفحص لا للرفض."""
    if not isinstance(moves, list) or not moves:
        raise ValueError("film_qa: shot %r needs at least one move"
                         % name)
    clean = []
    for i, move in enumerate(moves):
        if not isinstance(move, dict):
            raise ValueError("film_qa: shot %r move %d must be a dict"
                             % (name, i))
        element = move.get("element")
        action = move.get("action")
        if not isinstance(element, str) or not element.strip():
            raise ValueError("film_qa: shot %r move %d needs 'element'"
                             % (name, i))
        if not isinstance(action, str) or not action.strip():
            raise ValueError("film_qa: shot %r move %d needs 'action'"
                             % (name, i))
        start = _num(move.get("start_s", 0.0), "move start_s")
        end = _num(move.get("end_s", duration), "move end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError(
                "film_qa: shot %r move %d times must satisfy "
                "0 <= start < end <= %s (got %s-%s)"
                % (name, i, duration, start, end))
        if element == "camera" and action not in CAMERA_KINDS:
            raise ValueError(
                "film_qa: shot %r move %d unknown camera kind %r "
                "(expected one of %s)"
                % (name, i, action, sorted(CAMERA_KINDS)))
        if "angle_deg" in move:
            angle = _num(move["angle_deg"], "angle_deg")
            if angle <= 0 or angle > 180:
                raise ValueError(
                    "film_qa: shot %r move %d angle_deg must be in "
                    "(0, 180] (got %s)" % (name, i, angle))
        clean.append(dict(move, element=element, action=action,
                          start_s=start, end_s=end))
    return clean


def _check_labels(labels, name):
    if not isinstance(labels, list):
        raise ValueError("film_qa: shot %r labels must be a list"
                         % name)
    clean = []
    for i, label in enumerate(labels):
        if not isinstance(label, dict):
            raise ValueError("film_qa: shot %r label %d must be a dict"
                             % (name, i))
        box = {}
        for key in ("x", "y", "w", "h"):
            if key not in label:
                raise ValueError("film_qa: shot %r label %d needs %r"
                                 % (name, i, key))
            box[key] = _num(label[key], "label " + key)
        if box["w"] <= 0 or box["h"] <= 0:
            raise ValueError("film_qa: shot %r label %d w and h must "
                             "be positive" % (name, i))
        for key in ("x_end", "y_end"):
            if key in label:
                box[key] = _num(label[key], "label " + key)
        box["text"] = str(label.get("text", ""))
        box["role"] = str(label.get("role", "label"))
        box["face_camera"] = bool(label.get("face_camera", True))
        box["layer_id"] = str(label.get("layer_id", "label-%d" % i))
        clean.append(box)
    return clean


def film_qa_plan(shots, approved_texts=None, width=1080, height=1920,
                 fps=30):
    """ابنِ خطة فحص من قائمة لقطات.

    كل لقطة قاموس فيه ``name`` و``duration_s`` و``moves``،
    واختياريًا ``kind`` (widget/cinematic/slow_reveal) و``start_s``
    و``lighting`` و``finish`` و``labels`` و``depths``. اللقطة بلا
    ``start_s`` تُلصق بعد سابقتها مباشرة. ``approved_texts``
    قائمة النصوص المعتمدة على الشاشة؛ بلا قائمة لا يُفحص
    النص. الأخطاء البنيوية ترفع ``ValueError``؛ مشاكل
    الجودة نتائج في :func:`film_qa_check`.
    """
    if not isinstance(shots, list) or not shots:
        raise ValueError("film_qa: at least one shot is required")
    width = _num(width, "width")
    height = _num(height, "height")
    if width <= 0 or height <= 0:
        raise ValueError("film_qa: width and height must be positive")
    fps_i = int(fps)
    if fps_i <= 0 or float(fps) != float(fps_i):
        raise ValueError("film_qa: fps must be a positive integer")
    approved = None
    if approved_texts is not None:
        if not isinstance(approved_texts, list):
            raise ValueError("film_qa: approved_texts must be a list")
        approved = [str(t) for t in approved_texts]
    plan_shots, cursor = [], 0.0
    for i, shot in enumerate(shots):
        if not isinstance(shot, dict):
            raise ValueError("film_qa: shot %d must be a dict" % i)
        name = shot.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("film_qa: shot %d needs a non-empty name"
                             % i)
        kind = str(shot.get("kind", "cinematic"))
        if kind not in DURATION_RANGES:
            raise ValueError("film_qa: shot %r unknown kind %r "
                             "(expected one of %s)"
                             % (name, kind, sorted(DURATION_RANGES)))
        duration = _num(shot.get("duration_s", 0),
                        "shot %r duration_s" % name)
        if duration <= 0:
            raise ValueError("film_qa: shot %r duration_s must be "
                             "positive" % name)
        moves = _check_moves(shot.get("moves", []), duration, name)
        labels = _check_labels(shot.get("labels", []), name)
        light = shot.get("lighting") or {}
        if not isinstance(light, dict):
            raise ValueError("film_qa: shot %r lighting must be a dict"
                             % name)
        light = dict(light)
        if "haze" in light:
            haze = _num(light["haze"], "lighting haze")
            if haze < 0 or haze > 1:
                raise ValueError("film_qa: shot %r lighting haze must "
                                 "be in [0, 1]" % name)
            light["haze"] = haze
        finish = shot.get("finish") or {}
        if not isinstance(finish, dict):
            raise ValueError("film_qa: shot %r finish must be a dict"
                             % name)
        finish = dict(finish)
        for key, default in (("grain", 0.0), ("vignette", 0.35)):
            value = _num(finish.get(key, default), "finish " + key)
            if value < 0 or value > 1:
                raise ValueError("film_qa: shot %r finish %s must be "
                                 "in [0, 1]" % (name, key))
            finish[key] = value
        finish["bloom"] = str(finish.get("bloom", "edge"))
        finish["grade"] = str(finish.get("grade", ""))
        depths = [_num(d, "depth") for d in (shot.get("depths") or ())]
        if "start_s" in shot and shot["start_s"] is not None:
            start = _num(shot["start_s"], "shot %r start_s" % name)
            if start < 0:
                raise ValueError("film_qa: shot %r start_s must not "
                                 "be negative" % name)
        else:
            start = cursor
        plan_shots.append({
            "name": str(name).strip(), "kind": kind,
            "duration_s": duration, "start_s": start,
            "end_s": start + duration,
            "frames": int(round(duration * fps_i)),
            "moves": moves, "lighting": light, "finish": finish,
            "labels": labels, "depths": depths,
            "design": str(shot.get("design", "")),
            "output": str(shot.get("output", "")),
        })
        cursor = start + duration
    return {"width": width, "height": height, "fps": fps_i,
            "approved_texts": approved, "shots": plan_shots,
            "duration_s": round(cursor, 3)}


def _box_at(box, duration, probe):
    """موضع صندوق نص في لحظة معينة (انجراف خطي بداية -> نهاية)."""
    x0, y0 = float(box["x"]), float(box["y"])
    x1 = float(box.get("x_end", x0))
    y1 = float(box.get("y_end", y0))
    f = 0.0 if duration <= 0 else min(1.0, max(0.0, probe / duration))
    return (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f,
            float(box["w"]), float(box["h"]))


def cinema_house_check(plan):
    """افحص كل لقطة في الخطة بالقواعد العشر.

    ترجع قائمة ملاحظات مرتبة (وقت البدء، القاعدة، اللقطة)؛
    كل ملاحظة ``{"code", "severity", "shot", "message", "hint"}``.
    خطة تمر من كل القواعد جاهزة لإطار اختبار واحد قبل
    الرندر الكامل.
    """
    width = float(plan.get("width", 0) or 0)
    height = float(plan.get("height", 0) or 0)
    findings = []

    def add(code, start, end, shot, message):
        title, _what, severity, hint = HOUSE_RULES[code]
        findings.append({"code": code, "severity": severity,
                         "shot": shot, "rule": title,
                         "start_s": round(float(start), 3),
                         "end_s": round(float(end), 3),
                         "message": message, "hint": hint})

    for shot in plan.get("shots", []):
        name = shot.get("name", "shot")
        duration = float(shot.get("duration_s", 0) or 0)
        moves = list(shot.get("moves", []) or [])
        light = dict(shot.get("lighting", {}) or {})
        fin = dict(shot.get("finish", {}) or {})
        kind = str(shot.get("kind", "cinematic"))

        # 1 — المدة ضمن نطاق نوع اللقطة.
        if kind in DURATION_RANGES:
            lo, hi = DURATION_RANGES[kind]
            if duration < lo or duration > hi:
                add("duration", 0.0, duration, name,
                    "لقطة %s مدتها %.1f ث خارج نطاق نوعها %s "
                    "(%.1f–%.1f ث)" % (kind, duration, name, lo, hi))

        # 2 — الكاميرا تتحرك دائمًا ببطء؛ والدوران 10–40 درجة.
        camera = [m for m in moves
                  if isinstance(m, dict) and m.get("element") == "camera"]
        if not camera:
            add("camera_move", 0.0, duration, name,
                "لا حركة كاميرا: كاميرا ثابتة تُقرأ كعرض شرائح")
        for m in camera:
            action = str(m.get("action", ""))
            start = float(m.get("start_s", 0) or 0)
            end = float(m.get("end_s", duration) or duration)
            if action not in CAMERA_KINDS:
                add("camera_move", start, end, name,
                    "نوع حركة كاميرا غير معروف: %r" % action)
            if action == "orbit" and "angle_deg" in m:
                angle = float(m["angle_deg"])
                if angle < ORBIT_MIN_DEG or angle > ORBIT_MAX_DEG:
                    add("camera_move", start, end, name,
                        "الدوران يمسح %.0f درجة خارج نطاق 10–40 درجة"
                        % angle)

        # 3 — طبقتا عمق مختلفتان على الأقل.
        depths = []
        for m in camera:
            depths.extend(float(d)
                          for d in (m.get("parallax_depths") or ()))
        depths.extend(float(d) for d in (shot.get("depths") or ()))
        if camera and len(set(depths)) < 2:
            add("parallax", 0.0, duration, name,
                "أقل من طبقتين عمق: لا شيء يتحرك مقابل شيء، "
                "فحركة الكاميرا بلا اختلاف عمق")

        # 4 — النص داخل الإطار في البداية والوسط والنهاية.
        for label in shot.get("labels", []):
            node = label.get("layer_id", "label")
            for probe in (0.0, duration / 2.0, duration):
                bx, by, bw, bh = _box_at(label, duration, probe)
                if (bx < 0 or by < 0 or bx + bw > width
                        or by + bh > height):
                    add("text_in_frame", probe, probe, name,
                        "صندوق النص %s (%.0f,%.0f %.0fx%.0f) يخرج من "
                        "إطار %.0fx%.0f عند t=%.1f ث"
                        % (node, bx, by, bw, bh, width, height, probe))
                    break

        # 5 — فكرة واحدة؛ والظهور متدرج لا دفعة واحدة.
        reveals = [m for m in moves
                   if isinstance(m, dict)
                   and str(m.get("action", "")) in REVEAL_ACTIONS
                   and m.get("element") != "camera"]
        if len(reveals) >= 2:
            starts = [float(m.get("start_s", 0) or 0) for m in reveals]
            if len(set(starts)) == 1:
                add("one_idea", starts[0], starts[0], name,
                    "%d عناصر تظهر في اللحظة نفسها (t=%.1f ث)"
                    % (len(reveals), starts[0]))
            elif sum(1 for s in starts if s == 0.0) > 1:
                add("one_idea", 0.0, 0.0, name,
                    "أكثر من عنصر يظهر عند t=0")

        # 6 — ضوء رئيسي + حافة أو ملء.
        if not light.get("key"):
            add("light", 0.0, duration, name,
                "لا ضوء رئيسي: اللقطة بلا اتجاه ضوء واضح")
        elif not light.get("rim") and not light.get("fill"):
            add("light", 0.0, duration, name,
                "ضوء رئيسي وحده: لا حافة ولا ملء يشكّلان الموضوع")

        # 7 — ضباب خفيف.
        haze = light.get("haze")
        if haze is None or float(haze) <= 0:
            add("haze", 0.0, duration, name,
                "لا ضباب: الموضوع يطفو على لا شيء")

        # 8 — حبيبات قليلة جدًا.
        grain = float(fin.get("grain", 0.0) or 0.0)
        if grain > GRAIN_MAX:
            add("grain", 0.0, duration, name,
                "الحبيبات %.2f فوق الحد %.2f" % (grain, GRAIN_MAX))

        # 9 — التوهج حافة رفيعة لا مسطح موحّد.
        if str(fin.get("bloom", "edge")) in FLAT_BLOOM_MODES:
            add("bloom", 0.0, duration, name,
                "وضع التوهج %r توهج مسطح موحّد" % fin.get("bloom"))

        # 10 — التسميات التوضيحية مربعة للكاميرا.
        for label in shot.get("labels", []):
            callout = (str(label.get("role", "")) == "callout"
                       or bool(label.get("callout", False)))
            if callout and label.get("face_camera", True) is False:
                add("label_square", 0.0, duration, name,
                    "تسمية توضيحية %s ليست مربعة للكاميرا"
                    % label.get("layer_id", "label"))

    findings.sort(key=lambda f: (f["start_s"], f["code"], f["shot"]))
    return findings


def _sequence_check(plan):
    """فحصا التسلسل: اتصال القطع والنص المعتمد."""
    findings = []
    shots = list(plan.get("shots", []))
    for i in range(1, len(shots)):
        prev, cur = shots[i - 1], shots[i]
        gap = float(cur.get("start_s", 0)) - float(prev.get("end_s", 0))
        if abs(gap) > CUT_TOLERANCE_S:
            title, _what, severity, hint = SEQUENCE_RULES["cut_time_jump"]
            findings.append({
                "code": "cut_time_jump", "severity": severity,
                "shot": cur.get("name", "shot"), "rule": title,
                "start_s": round(float(cur.get("start_s", 0)), 3),
                "end_s": round(float(cur.get("start_s", 0)), 3),
                "message": "القطع بين %s و%s يقفز زمنيًا %.3f ث "
                           "(بداية %.3f بعد نهاية %.3f)"
                           % (prev.get("name"), cur.get("name"), gap,
                              cur.get("start_s", 0), prev.get("end_s", 0)),
                "hint": hint})
    approved = plan.get("approved_texts")
    if approved is not None:
        allowed = set(approved)
        for shot in shots:
            for label in shot.get("labels", []):
                text = str(label.get("text", ""))
                if text and text not in allowed:
                    title, _what, severity, hint = \
                        SEQUENCE_RULES["unapproved_text"]
                    findings.append({
                        "code": "unapproved_text", "severity": severity,
                        "shot": shot.get("name", "shot"), "rule": title,
                        "start_s": round(float(shot.get("start_s", 0)), 3),
                        "end_s": round(float(shot.get("end_s", 0)), 3),
                        "message": "نص غير معتمد على الشاشة في %s: %r"
                                   % (shot.get("name"), text),
                        "hint": hint})
    return findings


def film_qa_check(plan):
    """افحص الخطة كلها: القواعد العشر + فحصا التسلسل."""
    findings = cinema_house_check(plan) + _sequence_check(plan)
    findings.sort(key=lambda f: (f["start_s"], f["code"], f["shot"]))
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "shots": len(plan.get("shots", [])),
            "rules_checked": sorted(set(HOUSE_RULES)
                                    | set(SEQUENCE_RULES))}


def critic_plan(scores, evidence=None, round_no=1):
    """خطط جولة ناقد مستقل: 8 درجات + دليل.

    كل معيار من :data:`CRITIC_CRITERIA` يحتاج درجة 0–10؛
    ناقص أو مجهول أو خارج النطاق يرفع ``ValueError`` —
    جولة الناقد لا معنى لها إلا بكل المعايير مسجّلة.
    """
    if not isinstance(scores, dict):
        raise ValueError("critic scores must be a dict")
    missing = [k for k in _CRITIC_KEYS if k not in scores]
    if missing:
        raise ValueError("critic scores missing: %s" % ", ".join(missing))
    unknown = [k for k in scores if k not in _CRITIC_KEYS]
    if unknown:
        raise ValueError("critic scores unknown: %s" % ", ".join(unknown))
    clean = {}
    for key in _CRITIC_KEYS:
        value = scores[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("critic score %r must be a number" % key)
        value = float(value)
        if value != value or not (0.0 <= value <= CRITIC_MAX_SCORE):
            raise ValueError("critic score %r must be 0..10" % key)
        clean[key] = round(value, 1)
    ev = {}
    if evidence is not None:
        if not isinstance(evidence, dict):
            raise ValueError("critic evidence must be a dict")
        for key, text in evidence.items():
            if key not in _CRITIC_KEYS:
                raise ValueError("critic evidence unknown: %r" % key)
            ev[key] = str(text)
    if (not isinstance(round_no, int) or isinstance(round_no, bool)
            or round_no < 1):
        raise ValueError("critic round_no must be a positive integer")
    return {"kind": "critic", "scores": clean,
            "evidence": {k: ev.get(k, "") for k in _CRITIC_KEYS},
            "round_no": round_no}


def critic_check(plan):
    """افحص جولة ناقد؛ الفيلم يُشحن فقط عندما يسجّل كل معيار 8+.

    كل معيار تحت حد الشحن خطأ. ترجع ``worst3`` — أسوأ
    ثلاثة معايير، الأسوأ أولًا — وهي ما تأخذه جولة
    الإصلاح التالية أولًا.
    """
    if not isinstance(plan, dict) or plan.get("kind") != "critic":
        raise ValueError("not a critic_plan dict")
    findings = []
    for i, key in enumerate(_CRITIC_KEYS, 1):
        score = float(plan["scores"][key])
        if score < CRITIC_SHIP_SCORE:
            findings.append({
                "code": "critic-below-ship", "severity": "error",
                "shot": "", "rule": _CRITIC_TITLES[key],
                "start_s": float(i), "end_s": float(i),
                "message": "الناقد: %s سجّل %.1f/10 (أقل من %d "
                           "للشحن): %s"
                           % (_CRITIC_TITLES[key], score,
                              CRITIC_SHIP_SCORE,
                              plan["evidence"].get(key)
                              or "لا دليل مسجّل"),
                "hint": "أصلح %s إلى %d/10 على الأقل قبل الشحن"
                        % (_CRITIC_TITLES[key], CRITIC_SHIP_SCORE)})
    ranked = sorted(_CRITIC_KEYS,
                    key=lambda k: (float(plan["scores"][k]),
                                   _CRITIC_KEYS.index(k)))
    errors = len(findings)
    return {"ok": errors == 0, "errors": errors, "warnings": 0,
            "findings": findings, "worst3": ranked[:CRITIC_FIX_COUNT],
            "min_score": min(float(plan["scores"][k])
                             for k in _CRITIC_KEYS),
            "ship": errors == 0, "round_no": plan["round_no"]}


def critic_text(plan):
    """فقرة بشرية تلخّص جولة ناقد."""
    result = critic_check(plan)
    worst = ", ".join("%s %.1f/10" % (_CRITIC_TITLES[k],
                                      float(plan["scores"][k]))
                      for k in result["worst3"])
    verdict = "يُشحَن" if result["ship"] else "لا يُشحَن"
    return ("الناقد جولة %d: 8 معايير، أسوأ 3 هي %s؛ الأدنى %.1f/10 — %s"
            % (plan["round_no"], worst, result["min_score"], verdict))


def _film_check_report(plan, critic=None):
    """تقرير كامل: فحص اللقطات + الناقد + نص."""
    check = film_qa_check(plan)
    result = {"capability": "edit.film_qa",
              "duration_s": plan["duration_s"],
              "shots": check["shots"],
              "errors": check["errors"], "warnings": check["warnings"],
              "findings": check["findings"],
              "rules_checked": check["rules_checked"],
              "ok": check["ok"]}
    if critic is not None:
        ccheck = critic_check(critic)
        result["critic"] = {"ok": ccheck["ok"],
                            "ship": ccheck["ship"],
                            "errors": ccheck["errors"],
                            "worst3": ccheck["worst3"],
                            "min_score": ccheck["min_score"],
                            "round_no": ccheck["round_no"],
                            "scores": dict(critic["scores"]),
                            "findings": ccheck["findings"],
                            "text": critic_text(critic)}
        result["ok"] = check["ok"] and ccheck["ok"]
    result["text"] = film_check_text(plan, critic)
    return result


# Public report bound to the body's own parameter
# list via gate_forward (audit run 174 fold): a new
# report kwarg is declared once on the body and
# reaches callers automatically, with the
# signature copied and native TypeError wording preserved.
film_check_report = _gate_forward(
    _film_check_report, _film_check_report,
    name="film_check_report")
film_check_report.__name__ = "film_check_report"
film_check_report.__qualname__ = "film_check_report"


def film_check_text(plan, critic=None):
    """سطر ملخص + سطر لكل ملاحظة + سطر الناقد."""
    check = film_qa_check(plan)
    lines = ["فحص جودة الفيلم: %d لقطة / %.1f ث، %d خطأ و%d تحذير — %s"
             % (check["shots"], plan["duration_s"], check["errors"],
                check["warnings"],
                "جاهز للرندر" if check["ok"] else "ممنوع الرندر")]
    for f in check["findings"]:
        lines.append("[%s] %s: %s" % (f["code"], f["shot"], f["message"]))
    if critic is not None:
        lines.append(critic_text(critic))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _film_qa_handler(payload):
    if not isinstance(payload, dict) or "shots" not in payload:
        raise ValueError("film_qa needs {'shots': [...]}")
    if not isinstance(payload["shots"], list):
        raise ValueError("shots must be a list")
    plan = film_qa_plan(payload["shots"], payload.get("approved_texts"),
                        payload.get("width", 1080),
                        payload.get("height", 1920),
                        payload.get("fps", 30))
    critic = None
    if payload.get("critic") is not None:
        c = payload["critic"]
        if not isinstance(c, dict) or "scores" not in c:
            raise ValueError("critic needs {'scores': {...}}")
        critic = critic_plan(c["scores"], c.get("evidence"),
                             c.get("round_no", 1))
    return film_check_report(plan, critic)


HANDLERS = {"edit.film_qa": _film_qa_handler}
INFO = {
    "edit.film_qa": ("افحص جودة الفيلم فنيًا بقواعد السينما قبل الرندر",
                     "shots[], approved_texts?, critic?"),
}
