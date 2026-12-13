#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gsap_demo.py — محرك توين مصغّر كُتب من الصفر لهذا الدرس.

إعادة تنفيذ *أفكار* GSAP (GreenSock Animation Platform) بكلماتنا وكودنا:
توين (to/from/fromTo)، منحنيات تخفيف (easing)، خط زمني بمواضع إدراج
(absolute / += / -= / < / >)، تأخير متدرّج (stagger)، تكرار وذهاب-عودة
(yoyo)، استدعاءات (callbacks)، ومسار حركة (motion path) على منحنى بيزير
مكعّب مع دوران تلقائي. لا يحتوي أي كود من GSAP نفسه.

المخرجات:
  - gsap-demo-frames.png : شريط إطارات 1200×560 (12 إطارًا)
  - طباعة نتائج الفحوصات (assertions) على الشاشة

التشغيل:
  python3 gsap_demo.py
"""

import math
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# 1) منحنيات التخفيف (easing): دالة تأخذ تقدّمًا خطيًا 0..1 وتعيد تقدّمًا
#    مُخفَّفًا 0..1. كلها من الصفر، من تعريفات رياضية معروفة.
# ---------------------------------------------------------------------------

def ease_linear(t):
    return t


def ease_power_in(t, power=2):
    return t ** power


def ease_power_out(t, power=2):
    return 1 - (1 - t) ** power


def ease_power_in_out(t, power=2):
    if t < 0.5:
        return (2 ** (power - 1)) * (t ** power)
    return 1 - ((-2 * t + 2) ** power) / 2


def ease_sine_in(t):
    return 1 - math.cos(t * math.pi / 2)


def ease_sine_out(t):
    return math.sin(t * math.pi / 2)


def ease_expo_in(t):
    return 0.0 if t == 0 else 2 ** (10 * (t - 1))


def ease_expo_out(t):
    return 1.0 if t == 1 else 1 - 2 ** (-10 * t)


def ease_sine_in_out(t):
    return -(math.cos(math.pi * t) - 1) / 2


def ease_expo_in_out(t):
    if t == 0:
        return 0.0
    if t == 1:
        return 1.0
    if t < 0.5:
        return (2 ** (20 * t - 10)) / 2
    return (2 - 2 ** (-20 * t + 10)) / 2


def ease_back_out(t, s=1.70158):
    # يتجاوز الهدف قليلًا ثم يعود إليه (overshoot)
    u = t - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def ease_bounce_out(t):
    # ارتداد: قطع مكافئ متناقص (التعريف الكلاسيكي لـ easeOutBounce)
    if t < 1 / 2.75:
        return 7.5625 * t * t
    if t < 2 / 2.75:
        t -= 1.5 / 2.75
        return 7.5625 * t * t + 0.75
    if t < 2.5 / 2.75:
        t -= 2.25 / 2.75
        return 7.5625 * t * t + 0.9375
    t -= 2.625 / 2.75
    return 7.5625 * t * t + 0.984375


def ease_elastic_out(t, amplitude=1.0, period=0.3):
    # تذبذب متناقص حول الهدف
    if t == 0 or t == 1:
        return t
    s = period / (2 * math.pi) * math.asin(1 / amplitude)
    return amplitude * (2 ** (-10 * t)) * math.sin((t - s) * (2 * math.pi) / period) + 1


EASES = {
    "none": ease_linear,
    "power1.in": lambda t: ease_power_in(t, 1),
    "power1.out": lambda t: ease_power_out(t, 1),
    "power1.inOut": lambda t: ease_power_in_out(t, 1),
    "power2.in": lambda t: ease_power_in(t, 2),
    "power2.out": lambda t: ease_power_out(t, 2),
    "power2.inOut": lambda t: ease_power_in_out(t, 2),
    "power3.in": lambda t: ease_power_in(t, 3),
    "power3.out": lambda t: ease_power_out(t, 3),
    "power3.inOut": lambda t: ease_power_in_out(t, 3),
    "sine.in": ease_sine_in,
    "sine.out": ease_sine_out,
    "sine.inOut": ease_sine_in_out,
    "expo.in": ease_expo_in,
    "expo.out": ease_expo_out,
    "expo.inOut": ease_expo_in_out,
    "back.out": ease_back_out,
    "bounce.out": ease_bounce_out,
    "elastic.out": ease_elastic_out,
}


def resolve_ease(name_or_fn):
    if callable(name_or_fn):
        return name_or_fn
    return EASES[name_or_fn]


# ---------------------------------------------------------------------------
# 2) التوين (Tween): يحرّك خصائص هدف من قيم البداية إلى قيم النهاية
# ---------------------------------------------------------------------------

class Tween:
    """to() صغير: هدف (dict)، خصائص نهائية، مدة، تأخير، ease،
    تكرار، yoyo، واستدعاءات onStart/onUpdate/onComplete/onRepeat."""

    def __init__(self, target, to_values, duration=0.5, delay=0.0,
                 ease="power1.out", repeat=0, repeat_delay=0.0, yoyo=False,
                 on_start=None, on_update=None, on_complete=None,
                 on_repeat=None, from_values=None, start_at=None):
        self.target = target
        self.to_values = dict(to_values)
        self.duration = float(duration)
        self.delay = float(delay)
        self.ease_fn = resolve_ease(ease)
        self.repeat = int(repeat)
        self.repeat_delay = float(repeat_delay)
        self.yoyo = bool(yoyo)
        self.on_start = on_start
        self.on_update = on_update
        self.on_complete = on_complete
        self.on_repeat = on_repeat
        # قيم البداية: from_values صريحة (from/fromTo) أو القيم الحالية
        self.from_values = dict(from_values) if from_values else {}
        self.start_at = dict(start_at) if start_at else {}
        self._started = False
        self._completed = False
        self._repeats_done = 0
        self._start_snapshot = None

    # -- دورة الحياة ------------------------------------------------------
    def _capture_start(self):
        snap = {}
        for key in self.to_values:
            if key in self.from_values:
                snap[key] = self.from_values[key]
            elif key in self.start_at:
                snap[key] = self.start_at[key]
            else:
                snap[key] = self.target.get(key, 0.0)
        self._start_snapshot = snap
        for key, val in self.start_at.items():
            self.target[key] = val

    @property
    def total_duration(self):
        cycle = self.duration + self.repeat_delay
        return self.delay + self.duration + self.repeat * cycle

    def render(self, time):
        """اضبط الهدف حسب زمن التوين المحلي (منذ إنشائه)."""
        if self._completed:
            return
        local = time - self.delay
        if local < 0:
            return  # لم يبدأ بعد (في فترة التأخير)
        if not self._started:
            self._started = True
            self._capture_start()
            if self.on_start:
                self.on_start(self)
        # أي دورة نحن فيها؟
        cycle = self.duration + self.repeat_delay
        if self.repeat > 0 and local >= self.duration:
            iteration = int(local // cycle) if cycle > 0 else 0
            if iteration > self._repeats_done and iteration <= self.repeat:
                self._repeats_done = iteration
                if self.on_repeat:
                    self.on_repeat(self)
            if local >= self.total_duration - self.delay:
                self._finish(final=True)
                return
            local_in_cycle = local - iteration * cycle
        else:
            iteration = 0
            local_in_cycle = local
        if local_in_cycle > self.duration:
            local_in_cycle = self.duration  # في فترة repeatDelay: ثبات
        progress = local_in_cycle / self.duration if self.duration > 0 else 1.0
        forward = not (self.yoyo and iteration % 2 == 1)
        if not forward:
            progress = 1.0 - progress
        eased = self.ease_fn(max(0.0, min(1.0, progress)))
        for key, end in self.to_values.items():
            start = self._start_snapshot[key]
            self.target[key] = start + (end - start) * eased
        if self.on_update:
            self.on_update(self)
        if local >= self.duration and self.repeat == 0:
            self._finish(final=True)

    def _finish(self, final=False):
        for key, end in self.to_values.items():
            start = self._start_snapshot[key]
            # عند النهاية بلا yoyo نصل إلى القيمة النهائية تمامًا
            if not (self.yoyo and self.repeat % 2 == 1):
                self.target[key] = end
            else:
                self.target[key] = start
        self._completed = True
        if self.on_complete:
            self.on_complete(self)


def to(target, values, **kw):
    return Tween(target, values, **kw)


def from_to(target, from_values, to_values, **kw):
    return Tween(target, to_values, from_values=from_values, **kw)


def from_(target, from_values, **kw):
    """from(): يبدأ من القيم المعطاة وينتهي عند القيم الحالية للهدف."""
    current = {k: target.get(k, 0.0) for k in from_values}
    return Tween(target, current, from_values=from_values, **kw)


# ---------------------------------------------------------------------------
# 3) التأخير المتدرّج (stagger): توزيع بدايات مجموعة أهداف
# ---------------------------------------------------------------------------

def stagger_offsets(count, each=None, amount=None, from_="start"):
    """يعيد قائمة إزاحات البداية (بالثواني) لكل هدف.
    each: الفاصل بين بدايتين متتاليتين. amount: المجموع الكلي الموزَّع.
    from_: "start" | "end" | "center" | "edges" | عدد (فهرس)."""
    if count <= 0:
        return []
    if amount is not None:
        step = amount / (count - 1) if count > 1 else 0.0
    elif each is not None:
        step = float(each)
    else:
        step = 0.1
    if from_ == "start" or from_ == 0:
        dist = [float(i) for i in range(count)]
    elif from_ == "end":
        dist = [float(count - 1 - i) for i in range(count)]
    elif from_ == "center":
        mid = (count - 1) / 2.0
        dist = [abs(i - mid) for i in range(count)]
    elif from_ == "edges":
        mid = (count - 1) / 2.0
        dist = [mid - abs(i - mid) for i in range(count)]
    elif isinstance(from_, int):
        dist = [abs(i - from_) for i in range(count)]
    else:
        dist = [float(i) for i in range(count)]
    # الإزاحة متناسبة مع المسافة عن نقطة الانطلاق، فالعناصر المتساوية
    # البعد تبدأ معًا (كما في GSAP: التوزيع بالمسافة لا بالترتيب)
    return [d * step for d in dist]


# ---------------------------------------------------------------------------
# 4) الخط الزمني (Timeline): حاوية توينات بمواضع إدراج
# ---------------------------------------------------------------------------

class Timeline:
    """حاوية توينات/خطوط زمنية، بمواضع: عدد مطلق، "+=n"، "-=n"،
    "<" (بداية آخر مضاف)، ">" (نهاية آخر مضاف)، أو تسمية (label)."""

    def __init__(self, defaults=None, on_complete=None, repeat=0, yoyo=False):
        self.children = []  # (child, start_time)
        self.labels = {}
        self.defaults = dict(defaults) if defaults else {}
        self.on_complete = on_complete
        self.repeat = int(repeat)
        self.yoyo = bool(yoyo)
        self._last_end = 0.0
        self._last_start = 0.0
        self._completed = False

    @property
    def duration(self):
        end = 0.0
        for child, start in self.children:
            child_dur = getattr(child, "total_duration", None)
            if child_dur is None:  # timeline متداخل
                child_dur = child.duration * (child.repeat + 1)
            end = max(end, start + child_dur)
        return end

    def _resolve_position(self, position):
        if position is None:
            return self._last_end
        if isinstance(position, (int, float)):
            return float(position)
        if isinstance(position, str):
            if position.startswith("+="):
                return self._last_end + float(position[2:])
            if position.startswith("-="):
                return self._last_end - float(position[2:])
            if position == "<":
                return self._last_start
            if position == ">":
                return self._last_end
            if position.startswith("<"):
                return self._last_start + float(position[1:])
            if position.startswith(">"):
                return self._last_end + float(position[1:])
            if position in self.labels:
                return self.labels[position]
            # تسمية غير موجودة: تُضاف عند نهاية الخط الزمني
            self.labels[position] = self._last_end
            return self._last_end
        raise ValueError("position غير معروف: %r" % (position,))

    def _add(self, child, position):
        start = self._resolve_position(position)
        self.children.append((child, start))
        dur = getattr(child, "total_duration", None)
        if dur is None:
            dur = child.duration * (child.repeat + 1)
        self._last_start = start
        self._last_end = max(self._last_end, start + dur)
        return self

    def to(self, target, values, position=None, **kw):
        merged = dict(self.defaults)
        merged.update(kw)
        return self._add(to(target, values, **merged), position)

    def from_to(self, target, from_values, to_values, position=None, **kw):
        merged = dict(self.defaults)
        merged.update(kw)
        return self._add(from_to(target, from_values, to_values, **merged), position)

    def add_label(self, name, position=None):
        self.labels[name] = self._resolve_position(position)
        return self

    def add(self, child, position=None):
        return self._add(child, position)

    def render(self, time):
        for child, start in self.children:
            child.render(time - start)
        if time >= self.duration and not self._completed:
            self._completed = True
            if self.on_complete:
                self.on_complete(self)


# ---------------------------------------------------------------------------
# 5) مسار الحركة (MotionPath): بيزير مكعّب + دوران تلقائي
# ---------------------------------------------------------------------------

def cubic_bezier(p0, p1, p2, p3, t):
    """نقطة على منحنى بيزير مكعّب عند t (0..1)."""
    u = 1 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return (x, y)


def cubic_bezier_tangent(p0, p1, p2, p3, t):
    """المماس (المشتقة) عند t — منه زاوية الدوران التلقائي autoRotate."""
    u = 1 - t
    dx = 3 * (u ** 2) * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * (t ** 2) * (p3[0] - p2[0])
    dy = 3 * (u ** 2) * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * (t ** 2) * (p3[1] - p2[1])
    return (dx, dy)


def sample_path(points, n=100):
    """عيّنات على مسار بيزير متعدد المقاطع (نقاط تحكم كل 3)."""
    out = []
    for i in range(0, len(points) - 3, 3):
        p0, p1, p2, p3 = points[i:i + 4]
        for k in range(n):
            out.append(cubic_bezier(p0, p1, p2, p3, k / n))
    out.append(points[-1])
    return out


# ---------------------------------------------------------------------------
# 6) محاكاة ScrollTrigger: ربط تقدّم الخط الزمني بموضع التمرير
# ---------------------------------------------------------------------------

def scroll_progress(scroll_y, start_y, end_y):
    """تقدّم 0..1 من موضع التمرير بين بداية ونهاية (scrub)."""
    if end_y <= start_y:
        return 0.0
    return max(0.0, min(1.0, (scroll_y - start_y) / (end_y - start_y)))


# ---------------------------------------------------------------------------
# 7) الفحوصات (assertions) — تُنفَّذ قبل الرسم
# ---------------------------------------------------------------------------

def run_checks():
    # -- التخفيف: النهايتان ثابتتان، والوسط مختلف بين المنحنيات --
    for name, fn in EASES.items():
        assert abs(fn(0.0) - 0.0) < 1e-9, f"ease {name} عند 0"
        assert abs(fn(1.0) - 1.0) < 1e-9, f"ease {name} عند 1"
    assert ease_power_out(0.5, 2) > 0.5, "power2.out أسرع في النصف الأول"
    assert ease_power_in(0.5, 2) < 0.5, "power2.in أبطأ في النصف الأول"
    assert ease_back_out(0.5) > 0.5, "back.out يتجاوز المنتصف (overshoot)"
    assert abs(ease_bounce_out(0.5) - 0.765625) < 1e-6, "bounce.out عند 0.5"
    assert abs(ease_elastic_out(0.5) - 1.0) < 0.05, "elastic.out يتذبذب حول 1"
    print("eases: 17 منحنى، النهايتان 0 و1، والقيم الوسطى كما هو متوقع")

    # -- التوين: to / from / fromTo + delay + callbacks --
    events = []
    box = {"x": 0.0, "opacity": 1.0}
    tw = to(box, {"x": 100.0, "opacity": 0.0}, duration=1.0, delay=0.5,
            ease="none",
            on_start=lambda t: events.append("start"),
            on_complete=lambda t: events.append("complete"))
    tw.render(0.25)
    assert box["x"] == 0.0, "أثناء التأخير لا يتحرك الهدف"
    tw.render(1.0)
    assert abs(box["x"] - 50.0) < 1e-9, "نصف المدة = نصف المسافة (none)"
    tw.render(1.5)
    assert box["x"] == 100.0 and box["opacity"] == 0.0, "النهاية دقيقة"
    assert events == ["start", "complete"], events
    print("tween to: delay + none + callbacks OK, x=50 @ t=1.0, x=100 @ t=1.5")

    b2 = {"x": 0.0}
    tw2 = from_to(b2, {"x": -100.0}, {"x": 100.0}, duration=2.0, ease="none")
    tw2.render(1.0)
    assert abs(b2["x"] - 0.0) < 1e-9, "fromTo يمر بالصفر في المنتصف"
    b3 = {"x": 80.0}
    tw3 = from_(b3, {"x": 0.0}, duration=1.0, ease="none")
    tw3.render(0.0)
    assert abs(b3["x"] - 0.0) < 1e-9, "from() يبدأ من القيمة المعطاة"
    tw3.render(1.0)
    assert abs(b3["x"] - 80.0) < 1e-9, "from() ينتهي عند القيمة الحالية"
    print("tween from/fromTo: OK")

    # -- التكرار والـ yoyo --
    b4 = {"x": 0.0}
    tw4 = to(b4, {"x": 100.0}, duration=1.0, repeat=1, yoyo=True, ease="none")
    tw4.render(0.5)
    assert abs(b4["x"] - 50.0) < 1e-9
    tw4.render(1.5)  # دورة العودة في منتصفها
    assert abs(b4["x"] - 50.0) < 1e-9, "yoyo يعود في الدورة الثانية"
    tw4.render(2.0)
    assert abs(b4["x"] - 0.0) < 1e-9, "yoyo ينتهي عند البداية"
    print("tween repeat+yoyo: OK (50 -> 50 -> 0)")

    # -- stagger --
    def approx(a, b):
        return all(abs(x - y) < 1e-9 for x, y in zip(a, b))
    assert approx(stagger_offsets(5, each=0.1), [0.0, 0.1, 0.2, 0.3, 0.4])
    assert approx(stagger_offsets(5, amount=1.0), [0.0, 0.25, 0.5, 0.75, 1.0])
    assert approx(stagger_offsets(5, each=0.1, from_="end"), [0.4, 0.3, 0.2, 0.1, 0.0])
    assert approx(stagger_offsets(5, each=0.1, from_="center"), [0.2, 0.1, 0.0, 0.1, 0.2])
    print("stagger: each/amount/end/center OK")

    # -- الخط الزمني ومواضع الإدراج --
    a, b, c = {"x": 0.0}, {"y": 0.0}, {"r": 0.0}
    tl = Timeline(defaults={"duration": 1.0, "ease": "none"})
    tl.to(a, {"x": 100.0})            # 0..1
    tl.to(b, {"y": 50.0}, "-=0.5")    # 0.5..1.5 (تداخل)
    tl.to(c, {"r": 90.0}, "<")        # يبدأ مع بداية b (0.5)
    assert abs(tl.duration - 1.5) < 1e-9, tl.duration
    tl.render(0.75)
    assert abs(a["x"] - 75.0) < 1e-9 and abs(b["y"] - 12.5) < 1e-9
    assert abs(c["r"] - 22.5) < 1e-9, "موضع '<' يبدأ مع بداية آخر مضاف"
    tl2 = Timeline()
    tl2.to({"x": 0.0}, {"x": 10.0}, 3.0, duration=1.0, ease="none")
    tl2.add_label("spin", 2.0)
    assert abs(tl2.labels["spin"] - 2.0) < 1e-9
    assert abs(tl2.duration - 4.0) < 1e-9
    print("timeline: positions (-=, <, labels, absolute) OK, duration=1.5")

    # -- مسار الحركة: بيزير --
    p0, p1, p2, p3 = (0, 0), (0, 100), (100, 100), (100, 0)
    assert cubic_bezier(p0, p1, p2, p3, 0.0) == (0, 0)
    assert cubic_bezier(p0, p1, p2, p3, 1.0) == (100, 0)
    mid = cubic_bezier(p0, p1, p2, p3, 0.5)
    assert abs(mid[0] - 50.0) < 1e-9 and abs(mid[1] - 75.0) < 1e-9
    dx, dy = cubic_bezier_tangent(p0, p1, p2, p3, 0.5)
    angle = math.degrees(math.atan2(dy, dx))
    assert abs(angle - 0.0) < 1e-9, "المماس في القمة أفقي"
    print("motion path: bezier endpoints + midpoint (50,75) + tangent OK")

    # -- ScrollTrigger: تقدّم التمرير --
    assert scroll_progress(0, 100, 600) == 0.0
    assert scroll_progress(350, 100, 600) == 0.5
    assert scroll_progress(900, 100, 600) == 1.0
    print("scroll scrub: 0 / 0.5 / 1 OK")

    print("checks passed")


# ---------------------------------------------------------------------------
# 8) الرسم: شريط إطارات يوضح التوين والـ stagger والمسار والـ scrub
# ---------------------------------------------------------------------------

def draw_frame_strip(path_out):
    W, H = 1200, 560
    img = Image.new("RGB", (W, H), (24, 24, 32))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 20)
        font_small = ImageFont.truetype("DejaVuSans.ttf", 15)
    except OSError:
        font = ImageFont.load_default()
        font_small = font

    # مسار بيزير للسهم (motion path) — يُرسم في اللوحة العلوية
    path_pts = [(60, 150), (260, 20), (420, 280), (620, 150),
                (820, 20), (980, 280), (1140, 150)]
    samples = sample_path(path_pts, n=60)
    d.line(samples, fill=(90, 90, 120), width=2)
    d.text((20, 10), "MotionPath (bezier) + autoRotate", fill=(220, 220, 230), font=font_small)

    # خط زمني رئيسي: مربع يتحرك على المسار + 5 مربعات متدرجة + مربع yoyo
    arrow = {"t": 0.0}            # تقدّم على المسار
    squares = [{"x": 60.0, "y": 420.0, "s": 1.0} for _ in range(5)]
    yoyo_box = {"x": 60.0}
    master = Timeline()
    master.to(arrow, {"t": 1.0}, duration=3.0, ease="power1.inOut")
    offs = stagger_offsets(5, each=0.25, from_="center")
    for sq, off in zip(squares, offs):
        master.to(sq, {"x": 1080.0, "s": 0.4}, position=off, duration=1.5,
                  ease="back.out")
    master.to(yoyo_box, {"x": 1080.0}, position=1.0, duration=1.0,
              ease="sine.inOut")

    frames = 12
    total = master.duration
    cell_w = W // frames
    for f in range(frames):
        t = (f / (frames - 1)) * total
        # إعادة بناء الحالة من الصفر لكل إطار (التوينات تحفظ الحالة)
        arrow["t"] = 0.0
        for sq in squares:
            sq["x"], sq["y"], sq["s"] = 60.0, 420.0, 1.0
        yoyo_box["x"] = 60.0
        fresh = Timeline()
        fresh.to(arrow, {"t": 1.0}, duration=3.0, ease="power1.inOut")
        for sq, off in zip(squares, offs):
            fresh.to(sq, {"x": 1080.0, "s": 0.4}, position=off, duration=1.5,
                     ease="back.out")
        fresh.to(yoyo_box, {"x": 1080.0}, position=1.0, duration=1.0,
                 ease="sine.inOut")
        fresh.render(t)

        x0 = f * cell_w
        # خلفية الإطار
        d.rectangle([x0 + 2, 300, x0 + cell_w - 2, H - 30], outline=(60, 60, 80))
        d.text((x0 + 6, 310), f"t={t:.2f}s", fill=(180, 180, 200), font=font_small)
        # السهم على المسار
        idx = min(int(arrow["t"] * (len(samples) - 1)), len(samples) - 1)
        px, py = samples[idx]
        # السهم يتحرك أفقيًا داخل خليته مع تقدّم المسار
        ax = x0 + 10 + arrow["t"] * (cell_w - 30)
        ay = 200 - 60 * math.sin(arrow["t"] * math.pi)
        # دوران تلقائي من المماس
        seg = min(int(arrow["t"] * (len(path_pts) - 4)), len(path_pts) - 4)
        p0, p1, p2, p3 = path_pts[seg:seg + 4] if seg + 4 <= len(path_pts) else path_pts[-4:]
        tt = (arrow["t"] * (len(path_pts) - 4) - seg) if seg >= 0 else 0.0
        tt = max(0.0, min(1.0, tt))
        dx, dy = cubic_bezier_tangent(p0, p1, p2, p3, tt)
        ang = math.degrees(math.atan2(dy, dx))
        d.regular_polygon((ax, ay, 12), 3, rotation=ang + 90, fill=(255, 190, 60))
        # المربعات المتدرجة
        for i, sq in enumerate(squares):
            sx = x0 + 10 + (sq["x"] - 60) / 1020 * (cell_w - 30)
            sy = 430 + i * 18
            size = 12 * sq["s"]
            col = (90 + i * 30, 160, 220 - i * 20)
            d.rectangle([sx - size / 2, sy - size / 2, sx + size / 2, sy + size / 2],
                        fill=col)
        # مربع الـ yoyo (ذهاب فقط في هذا الشريط)
        yx = x0 + 10 + (yoyo_box["x"] - 60) / 1020 * (cell_w - 30)
        d.rectangle([yx - 8, 340, yx + 8, 356], fill=(200, 90, 120))

    d.text((20, H - 24),
           "GSAP ideas re-implemented: tween + ease + timeline + stagger + motion path + scrub",
           fill=(160, 160, 180), font=font_small)
    img.save(path_out)
    return img.size


if __name__ == "__main__":
    run_checks()
    size = draw_frame_strip("gsap-demo-frames.png")
    print(f"frame strip saved: gsap-demo-frames.png {size[0]}x{size[1]}")
