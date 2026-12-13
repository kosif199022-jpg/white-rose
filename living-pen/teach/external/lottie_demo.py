#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
lottie_demo.py — مشغّل رسوم متحركة JSON مصغّر، مكتوب من الصفر لهذا الدرس.

يعيد تنفيذ الأفكار الأساسية في lottie-web / تنسيق Bodymovin JSON، دون نسخ
أي سطر من كود lottie-web:
  * ملف JSON واحد يصف التركيبة (v, fr, ip, op, w, h, layers, assets)
  * خاصية إما ثابتة {"a": 0, "k": value} أو متحركة {"a": 1, "k": [keyframes]}
  * إطار مفتاحي: t (الإطار)، s (القيمة)، i/o (مقابض التخفيف bezier)، h (تثبيت)
  * طبقات: شكل (ty=4) ومستطيل/قطع ناقص مع تعبئة، وتحويل ks
    (نقطة ارتكاز a، موضع p، دوران r، مقياس s، عتمة o)
  * ترتيب الرسم: الطبقة الأولى في المصفوفة هي الأعلى (الأمام)
  * تحكم في التشغيل: play / pause / stop / setSpeed / setDirection /
    goToAndStop / goToAndPlay / playSegments / getDuration
  * أحداث: complete, loopComplete, enterFrame, segmentStart
  * عارض مصغّر يرسم الإطارات إلى صور PNG (Pillow)

التشغيل:
    python3 lottie_demo.py
يُخرج lottie-demo-frame-*.png ويطبع نتائج الفحوصات.
"""

import json
import math
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------
# 1) التخفيف بمنحنى بيزير المكعّب (مقابض i/o في الإطار المفتاحي)
# ---------------------------------------------------------------------------

def _cubic_bezier(t, p1, p2):
    """قيمة منحنى بيزير مكعّب من (0,0) إلى (1,1) بمقبضي p1 و p2."""
    u = 1.0 - t
    return 3 * u * u * t * p1 + 3 * u * t * t * p2 + t * t * t


def _bezier_x(t, x1, x2):
    return _cubic_bezier(t, x1, x2)


def _bezier_y(t, y1, y2):
    return _cubic_bezier(t, y1, y2)


def ease(u, ox, oy, ix, iy):
    """حوّل تقدّمًا خطيًا u في [0,1] إلى تقدّم مخفَّف عبر منحنى بيزير.

    مقابض Lottie: o = مقبض الخروج من الإطار الحالي، i = مقبض الدخول
    إلى الإطار التالي. نبحث ثنائيًا عن t حيث x(t) == u ثم نعيد y(t).
    """
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(24):
        mid = (lo + hi) / 2.0
        if _bezier_x(mid, ox, ix) < u:
            lo = mid
        else:
            hi = mid
    return _bezier_y((lo + hi) / 2.0, oy, iy)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_value(a, b, t):
    """استيفاء خطي بين قيمتين: عدد، أو قائمة أعداد (متجه/لون)."""
    if isinstance(a, (list, tuple)):
        return [lerp(x, y, t) for x, y in zip(a, b)]
    return lerp(a, b, t)


# ---------------------------------------------------------------------------
# 2) تقييم خاصية (ثابتة أو متحركة بإطارات مفتاحية)
# ---------------------------------------------------------------------------

def eval_property(prop, frame):
    """أعِد قيمة الخاصية عند الإطار frame.

    prop = {"a": 0, "k": value} ثابتة، أو
    prop = {"a": 1, "k": [ {"t":..,"s":..,"i":..,"o":..}, ... ]} متحركة.
    قواعد المواصفة: الإطارات مرتبة بتزايد t؛ قبل أول إطار تُمسك قيمته،
    وبعد آخر إطار تُمسك قيمته؛ h=1 يعني تثبيت القيمة حتى الإطار التالي.
    """
    if prop is None:
        return None
    if prop.get("a", 0) == 0:
        return prop["k"]
    keys = prop["k"]
    if not keys:
        return None
    if frame <= keys[0]["t"]:
        return keys[0]["s"]
    if frame >= keys[-1]["t"]:
        return keys[-1]["s"]
    for k0, k1 in zip(keys, keys[1:]):
        if k0["t"] <= frame < k1["t"]:
            if k0.get("h", 0) == 1:
                return k0["s"]
            span = k1["t"] - k0["t"]
            u = (frame - k0["t"]) / span if span else 0.0
            o = k0.get("o", {"x": 0.0, "y": 0.0})
            i = k1.get("i", {"x": 1.0, "y": 1.0})
            # المقابض قد تكون عددًا (خاصية قياسية) أو قائمة (متجه).
            ox = o["x"] if isinstance(o["x"], (int, float)) else o["x"][0]
            oy = o["y"] if isinstance(o["y"], (int, float)) else o["y"][0]
            ix = i["x"] if isinstance(i["x"], (int, float)) else i["x"][0]
            iy = i["y"] if isinstance(i["y"], (int, float)) else i["y"][0]
            return lerp_value(k0["s"], k1["s"], ease(u, ox, oy, ix, iy))
    return keys[-1]["s"]


# ---------------------------------------------------------------------------
# 3) تحويل الطبقة: ترتيب المواصفة: -a ثم مقياس ثم دوران ثم +p
# ---------------------------------------------------------------------------

def eval_transform(ks, frame):
    """أعِد قاموس تحويل محلولًا عند الإطار: a, p, r, s, o."""
    out = {}
    for key in ("a", "p", "r", "s", "o"):
        out[key] = eval_property(ks.get(key), frame) if ks.get(key) is not None else None
    out["a"] = out["a"] or [0.0, 0.0]
    out["p"] = out["p"] or [0.0, 0.0]
    out["r"] = out["r"] if out["r"] is not None else 0.0
    out["s"] = out["s"] or [100.0, 100.0]
    out["o"] = out["o"] if out["o"] is not None else 100.0
    # الخصائص القياسية (r, o) تُخزَّن في المواصفة بإطارات مفتاحية
    # متجهية بقيمة واحدة: [100] لا 100 — نفكّ الغلاف هنا.
    if isinstance(out["r"], (list, tuple)):
        out["r"] = out["r"][0]
    if isinstance(out["o"], (list, tuple)):
        out["o"] = out["o"][0]
    return out


def apply_transform(point, tr):
    """طبّق التحويل على نقطة (x, y): -a، مقياس، دوران (درجات، مع عقارب
    الساعة)، ثم +p — ترتيب المواصفة الرسمية."""
    x, y = point[0] - tr["a"][0], point[1] - tr["a"][1]
    x *= tr["s"][0] / 100.0
    y *= tr["s"][1] / 100.0
    rad = math.radians(-tr["r"])  # الدوران في Lottie مع عقارب الساعة
    xr = x * math.cos(rad) - y * math.sin(rad)
    yr = x * math.sin(rad) + y * math.cos(rad)
    return (xr + tr["p"][0], yr + tr["p"][1])


# ---------------------------------------------------------------------------
# 4) المشغّل المصغّر
# ---------------------------------------------------------------------------

class MiniLottiePlayer:
    """مشغّل JSON-animation مصغّر على غرار lottie.loadAnimation().

    loadAnimation(data) -> Player
      .play() .pause() .stop()
      .set_speed(speed) .set_direction(1 | -1)
      .go_to_and_stop(value, is_frame=False)
      .go_to_and_play(value, is_frame=False)
      .play_segments(segments, force_flag=False)
      .get_duration(in_frames=False)
      .add_event_listener(event, callback)
      .render_frame(frame) -> PIL.Image
    """

    def __init__(self, data):
        self.data = data
        self.fr = float(data.get("fr", 30))
        self.ip = float(data.get("ip", 0))
        self.op = float(data.get("op", 0))
        self.w = int(data.get("w", 512))
        self.h = int(data.get("h", 512))
        self.layers = data.get("layers", [])
        self.assets = {a["id"]: a for a in data.get("assets", [])}
        self.markers = data.get("markers", [])
        self.current_frame = self.ip
        self.speed = 1.0
        self.direction = 1
        self.playing = False
        self.loop = True
        self._listeners = {}
        self._segments = None  # قائمة [(first, last), ...] أو None
        self._segment_index = 0

    # -- تحميل ---------------------------------------------------------------
    @classmethod
    def load_animation(cls, data):
        """تحقّق بسيط من بنية الملف ثم أنشئ المشغّل."""
        assert isinstance(data, dict), "animation must be a JSON object"
        for field in ("v", "fr", "ip", "op", "w", "h", "layers"):
            assert field in data, "missing top-level field: %s" % field
        assert data["op"] > data["ip"], "op must be greater than ip"
        for layer in data["layers"]:
            for field in ("ty", "ip", "op", "ks"):
                assert field in layer, "layer missing field: %s" % field
        return cls(data)

    # -- أحداث ----------------------------------------------------------------
    def add_event_listener(self, event, callback):
        self._listeners.setdefault(event, []).append(callback)

    def _emit(self, event, **info):
        for cb in self._listeners.get(event, []):
            cb(event, self, **info)

    # -- تحكم في التشغيل -------------------------------------------------------
    def play(self):
        self.playing = True

    def pause(self):
        self.playing = False

    def stop(self):
        self.playing = False
        self.current_frame = self.ip
        self._segments = None

    def set_speed(self, speed):
        assert speed > 0, "speed must be positive"
        self.speed = float(speed)

    def set_direction(self, direction):
        assert direction in (1, -1), "direction must be 1 or -1"
        self.direction = direction

    def get_duration(self, in_frames=False):
        frames = self.op - self.ip
        return frames if in_frames else frames / self.fr

    def go_to_and_stop(self, value, is_frame=False):
        self.current_frame = self._to_frame(value, is_frame)
        self.playing = False
        self._emit("enterFrame", frame=self.current_frame)

    def go_to_and_play(self, value, is_frame=False):
        self.current_frame = self._to_frame(value, is_frame)
        self.playing = True

    def play_segments(self, segments, force_flag=False):
        """segments: [first, last] أو [[f1,l1],[f2,l2],...].

        إن كان force_flag False انتظر انتهاء المقطع الحالي أولًا (هنا:
        نبدأ المقطع الجديد فورًا فقط إن لم نكن نشغّل مقطعًا، وإلا نضعه
        في الطابور)؛ وإن كان True بدّل فورًا.
        """
        if segments and isinstance(segments[0], (int, float)):
            segments = [segments]
        if not force_flag and self._segments is not None:
            self._segments = self._segments + [tuple(s) for s in segments]
            return
        self._segments = [tuple(s) for s in segments]
        self._segment_index = 0
        first, _last = self._segments[0]
        self.current_frame = float(first)
        self.playing = True
        self._emit("segmentStart", segment=self._segments[0])

    def _to_frame(self, value, is_frame):
        frame = float(value) if is_frame else float(value) * self.fr
        return max(self.ip, min(self.op, frame))

    def _segment_bounds(self):
        if self._segments:
            return self._segments[self._segment_index]
        return (self.ip, self.op)

    def advance(self, dt_seconds):
        """قدّم التشغيل بمقدار dt ثانية (خطوة محاكاة واحدة)."""
        if not self.playing:
            return
        first, last = self._segment_bounds()
        step = dt_seconds * self.fr * self.speed * self.direction
        nxt = self.current_frame + step
        if self.direction == 1 and nxt >= last:
            if self._segments is not None:
                self._segment_index += 1
                if self._segment_index >= len(self._segments):
                    self._segments = None
                    self.current_frame = last
                    self.playing = False
                    self._emit("complete", frame=last)
                else:
                    self.current_frame = float(self._segments[self._segment_index][0])
                    self._emit("segmentStart",
                               segment=self._segments[self._segment_index])
            elif self.loop:
                self.current_frame = first + (nxt - last)
                self._emit("loopComplete", frame=self.current_frame)
            else:
                self.current_frame = last
                self.playing = False
                self._emit("complete", frame=last)
        elif self.direction == -1 and nxt <= first:
            if self.loop:
                self.current_frame = last - (first - nxt)
                self._emit("loopComplete", frame=self.current_frame)
            else:
                self.current_frame = first
                self.playing = False
                self._emit("complete", frame=first)
        else:
            self.current_frame = nxt
        self._emit("enterFrame", frame=self.current_frame)

    # -- رسم ------------------------------------------------------------------
    def _layer_visible(self, layer, frame):
        return (not layer.get("hd", False)
                and layer["ip"] <= frame < layer["op"])

    def render_frame(self, frame):
        """ارسم الإطار frame إلى صورة PIL (خلفية بيضاء، RGBA)."""
        img = Image.new("RGBA", (self.w, self.h), (255, 255, 255, 255))
        draw = ImageDraw.Draw(img)
        # الطبقة الأولى في المصفوفة هي الأعلى: نرسم من الأخيرة إلى الأولى
        # حتى تبقى الأولى فوق الجميع.
        for layer in reversed(self.layers):
            if not self._layer_visible(layer, frame):
                continue
            self._draw_layer(draw, layer, frame)
        return img

    def _draw_layer(self, draw, layer, frame):
        tr = eval_transform(layer["ks"], frame)
        opacity = max(0.0, min(1.0, tr["o"] / 100.0))
        if opacity <= 0.0:
            return
        if layer["ty"] == 4:  # طبقة أشكال
            for shape in layer.get("shapes", []):
                self._draw_shape(draw, shape, tr, opacity, frame)
        elif layer["ty"] == 1:  # طبقة مصمتة: مستطيل بلون واحد
            color = layer.get("sc", "#000000")
            w, h = layer.get("sw", 0), layer.get("sh", 0)
            x0, y0 = apply_transform((0, 0), tr)
            x1, y1 = apply_transform((w, h), tr)
            draw.rectangle([x0, y0, x1, y1],
                           fill=_with_alpha(_hex_to_rgb(color), opacity))

    def _draw_shape(self, draw, shape, tr, opacity, frame):
        ty = shape.get("ty")
        if ty == "gr":  # مجموعة: عناصرها ثم تحويلها الخاص (آخر عنصر tr)
            sub_tr = None
            for item in shape.get("it", []):
                if item.get("ty") == "tr":
                    sub_tr = eval_transform(item, frame)
            for item in shape.get("it", []):
                if item.get("ty") != "tr":
                    self._draw_shape(draw, item, _compose(tr, sub_tr),
                                     opacity, frame)
            return
        if ty == "el":  # قطع ناقص: s = [قطر x، قطر y]، p = المركز
            size = eval_property(shape.get("s"), frame) or [0, 0]
            pos = eval_property(shape.get("p"), frame) or [0, 0]
            cx, cy = apply_transform(pos, tr)
            rx = size[0] * tr["s"][0] / 200.0
            ry = size[1] * tr["s"][1] / 200.0
            fill = shape.get("_fill")
            if fill is not None:
                draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry],
                             fill=_with_alpha(fill, opacity))
            return
        if ty == "rc":  # مستطيل: s = [العرض، الارتفاع]، p = المركز
            size = eval_property(shape.get("s"), frame) or [0, 0]
            pos = eval_property(shape.get("p"), frame) or [0, 0]
            cx, cy = apply_transform(pos, tr)
            hw = size[0] * tr["s"][0] / 200.0
            hh = size[1] * tr["s"][1] / 200.0
            fill = shape.get("_fill")
            if fill is not None:
                draw.rectangle([cx - hw, cy - hh, cx + hw, cy + hh],
                               fill=_with_alpha(fill, opacity))
            return
        if ty == "fl":  # تعبئة: تُطبَّق على الأشكال السابقة في النطاق
            # في هذا العارض المصغّر تُمرَّر التعبئة عبر _fill؛ نعيدها
            # هنا كقيمة ليستخدمها الرسم (تُفسَّر في _draw_group_fills).
            return
        # أنماط أخرى (st, tm, rp, sr, sh...) غير منفذة في العارض المصغّر.

    # ملاحظة: التعبئة في Lottie أسلوب يسبق الأشكال في نطاق المجموعة؛
    # العارض المصغّر يبسّط ذلك بجمع (شكل، تعبئة) في _collect_pairs.


def _compose(outer, inner):
    """ركّب تحويل مجموعة داخلي فوق تحويل الطبقة (تقريبي: موضع + دوران
    + مقياس + عتمة مضروبة)."""
    if inner is None:
        return outer
    return {
        "a": outer["a"],
        "p": apply_transform(inner["p"], outer),
        "r": outer["r"] + inner["r"],
        "s": [outer["s"][0] * inner["s"][0] / 100.0,
              outer["s"][1] * inner["s"][1] / 100.0],
        "o": outer["o"] * inner["o"] / 100.0,
    }


def _hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _with_alpha(rgb, opacity):
    return (rgb[0], rgb[1], rgb[2], int(round(255 * opacity)))


# ---------------------------------------------------------------------------
# 5) مثال: كرة ترتدّ (ملف JSON بأسلوب Lottie، من تأليفنا)
# ---------------------------------------------------------------------------

SAMPLE_ANIMATION = {
    "v": "5.7.0",
    "fr": 30,
    "ip": 0,
    "op": 60,
    "w": 320,
    "h": 180,
    "nm": "Bouncing ball (own example)",
    "markers": [{"cm": "bounce", "tm": 30, "dr": 0}],
    "assets": [],
    "layers": [
        {   # الطبقة 0 = الأعلى: الكرة (قطع ناقص أحمر يتحرك يمينًا)
            "ty": 4, "nm": "Ball", "ind": 1, "ip": 0, "op": 60,
            "ks": {
                "a": {"a": 0, "k": [0, 0]},
                # الموضع: من اليسار إلى اليمين بتخفيف ease-in-out،
                # ثم قفزة سريعة للخلف بإطار تثبيت (h=1) عند الإطار 45.
                "p": {"a": 1, "k": [
                    {"t": 0, "s": [40, 90],
                     "o": {"x": 0.33, "y": 0}, "i": {"x": 0.67, "y": 1}},
                    {"t": 30, "s": [280, 60],
                     "o": {"x": 0.33, "y": 0}, "i": {"x": 0.67, "y": 1}},
                    {"t": 45, "s": [280, 60], "h": 1},
                    {"t": 46, "s": [40, 90]},
                    {"t": 60, "s": [40, 90]},
                ]},
                "r": {"a": 0, "k": 0},
                "s": {"a": 1, "k": [
                    {"t": 0, "s": [100, 100]},
                    {"t": 30, "s": [130, 70]},   # انضغاط عند الارتداد
                    {"t": 60, "s": [100, 100]},
                ]},
                "o": {"a": 1, "k": [
                    {"t": 0, "s": [100]},
                    {"t": 45, "s": [100]},
                    {"t": 60, "s": [40]},        # خفوت في النهاية
                ]},
            },
            "shapes": [
                {"ty": "el", "nm": "Ball shape",
                 "p": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [60, 60]},
                 "_fill": (200, 40, 40)},
            ],
        },
        {   # الطبقة 1 = الخلفية: مستطيل أرضية ثابت
            "ty": 1, "nm": "Ground", "ind": 2, "ip": 0, "op": 60,
            "sw": 320, "sh": 20, "sc": "#d8e6f0",
            "ks": {
                "a": {"a": 0, "k": [0, 0]},
                "p": {"a": 0, "k": [0, 160]},
                "r": {"a": 0, "k": 0},
                "s": {"a": 0, "k": [100, 100]},
                "o": {"a": 0, "k": 100},
            },
        },
    ],
}


# ---------------------------------------------------------------------------
# 6) الفحوصات (assertions) والتشغيل
# ---------------------------------------------------------------------------

def run_checks():
    player = MiniLottiePlayer.load_animation(SAMPLE_ANIMATION)
    print("loaded: %s  %dx%d  fr=%g  duration=%.2fs (%d frames)"
          % (SAMPLE_ANIMATION["nm"], player.w, player.h, player.fr,
             player.get_duration(), player.get_duration(in_frames=True)))

    # --- (1) الاستيفاء عند الإطارات المفتاحية يساوي قيمها تمامًا
    ball = player.layers[0]
    p0 = eval_property(ball["ks"]["p"], 0)
    p30 = eval_property(ball["ks"]["p"], 30)
    p60 = eval_property(ball["ks"]["p"], 60)
    assert p0 == [40, 90], p0
    assert p30 == [280, 60], p30
    assert p60 == [40, 90], p60
    print("keyframes exact: p(0)=%s p(30)=%s p(60)=%s" % (p0, p30, p60))

    # --- (2) التخفيف ease-in-out: عند ربع المسافة الزمنية تكون الكرة
    # أبطأ من الخطي (منحنى متماثل يمرّ بالمنتصف تمامًا عند u=0.5،
    # لذا نختبر عند u≈0.23 لا عند المنتصف)
    p7 = eval_property(ball["ks"]["p"], 7)
    linear_7 = [40 + (280 - 40) * 7 / 30.0, 90 + (60 - 90) * 7 / 30.0]
    assert p7[0] < linear_7[0], "ease-in should lag behind linear early"
    print("easing: p(7)=%s (linear would be %s)" % (p7, linear_7))

    # --- (3) إطار التثبيت h=1: القيمة ثابتة حتى الإطار التالي
    assert eval_property(ball["ks"]["p"], 45) == [280, 60]
    assert eval_property(ball["ks"]["p"], 45.9) == [280, 60]
    print("hold keyframe: p(45.9)=%s (held)" % (eval_property(ball["ks"]["p"], 45.9),))

    # --- (4) قبل أول إطار وبعد آخر إطار تُمسك القيمة الطرفية
    assert eval_property(ball["ks"]["p"], -5) == [40, 90]
    assert eval_property(ball["ks"]["p"], 999) == [40, 90]
    print("clamping outside range: ok")

    # --- (5) العتمة تنتقل من 100 إلى 40، والمقياس ينضغط عند 30
    assert eval_property(ball["ks"]["o"], 0) == [100]
    assert eval_property(ball["ks"]["o"], 60) == [40]
    assert eval_property(ball["ks"]["s"], 30) == [130, 70]
    print("opacity/scale keyframes: ok")

    # --- (6) التحويل: -a ثم مقياس ثم دوران ثم +p
    tr = {"a": [10, 10], "p": [100, 100], "r": 0, "s": [200, 200], "o": 100}
    assert apply_transform((10, 10), tr) == (100.0, 100.0)
    assert apply_transform((20, 10), tr) == (120.0, 100.0)
    print("transform order (-a, scale, rotate, +p): ok")

    # --- (7) التشغيل: السرعة والاتجاه والمقاطع والأحداث
    events = []
    player.add_event_listener("complete", lambda e, p, **kw: events.append(e))
    player.add_event_listener("segmentStart",
                              lambda e, p, **kw: events.append(e))
    player.add_event_listener("loopComplete",
                              lambda e, p, **kw: events.append(e))
    player.loop = False
    player.play()
    player.advance(1.0)  # ثانية واحدة بسرعة 1 = 30 إطارًا
    assert abs(player.current_frame - 30) < 1e-9, player.current_frame
    player.set_speed(2.0)
    player.advance(0.5)  # نصف ثانية بسرعة 2 = 30 إطارًا -> نهاية
    assert player.current_frame == 60 and not player.playing
    assert "complete" in events
    print("playback speed/complete: frame=%s events=%s"
          % (player.current_frame, events))

    # الاتجاه العكسي
    player.loop = True
    player.set_speed(1.0)
    player.set_direction(-1)
    player.go_to_and_play(60, is_frame=True)
    player.advance(1.0)
    assert abs(player.current_frame - 30) < 1e-9, player.current_frame
    print("reverse playback: frame=%s" % player.current_frame)

    # المقاطع: قفز إلى [10, 20] ثم [40, 50]، بلا تكرار
    player.loop = False
    player.set_direction(1)
    player.play_segments([[10, 20], [40, 50]], force_flag=True)
    assert player.current_frame == 10
    player.advance(10 / 30.0)   # 10 إطارات -> نهاية المقطع الأول
    assert player.current_frame == 40, player.current_frame
    player.advance(10 / 30.0)   # 10 إطارات -> نهاية المقطع الثاني
    assert player.current_frame == 50 and not player.playing
    assert events.count("segmentStart") >= 2
    print("segments [10,20]->[40,50]: ok, events=%s" % events)

    # goToAndStop بإطارات وبالثواني
    player.go_to_and_stop(15, is_frame=True)
    assert player.current_frame == 15 and not player.playing
    player.go_to_and_stop(1.0)  # ثانية واحدة = 30 إطارًا
    assert player.current_frame == 30
    print("goToAndStop (frames and seconds): ok")

    # --- (8) الرسم: إطارات فعلية، والكرة في مواضع مختلفة
    frames = {}
    for f in (0, 15, 30, 45, 59):
        img = player.render_frame(f)
        assert img.size == (320, 180)
        path = os.path.join(HERE, "lottie-demo-frame-%02d.png" % f)
        img.save(path)
        frames[f] = img
        print("rendered frame %d -> %s" % (f, os.path.basename(path)))
    # بكسل مركز الكرة في الإطار 0 أحمر، وفي الإطار 30 أحمر في موضع آخر
    assert frames[0].getpixel((40, 90))[:3] == (200, 40, 40)
    assert frames[30].getpixel((280, 60))[:3] == (200, 40, 40)
    assert frames[0].getpixel((280, 60))[:3] != (200, 40, 40)
    # الأرضية ظاهرة في أسفل كل إطار
    assert frames[0].getpixel((10, 170))[:3] == (216, 230, 240)
    print("pixels: ball red at (40,90)@f0 and (280,60)@f30; ground visible")

    # --- (9) المدة والعلامات
    assert player.get_duration() == 2.0
    assert player.get_duration(in_frames=True) == 60
    assert player.markers[0]["cm"] == "bounce"
    print("duration 2.0s / 60 frames; marker 'bounce' at 30: ok")

    print("checks passed")


if __name__ == "__main__":
    run_checks()
