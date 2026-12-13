# -*- coding: utf-8 -*-
"""أشكال درس بوليغرافيس: إعادة بناء برمجية لإجراءات الكتاب، لا نسخ لصوره.

الأشكال الستة:
  1 قانون الرؤوس الثمانية
  2 أثلاث الوجه ومسافة العين
  3 الظل المفرد والمزدوج والمثلث
  4 المنظور: الأفق والنقطة البصرية
  5 المنظور الجوي في المنظر الطبيعي
  6 التربيع لتكبير الرسم

التشغيل: python3 salmon-polygraphice.py
"""

import hashlib
import os

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

FONT_PATHS = [
    "/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf",
    "/home/hatch/.local/share/fonts/NotoNaskhArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
]


def ar(text):
    """تشكيل النص العربي وعكسه للعرض الصحيح."""
    return get_display(arabic_reshaper.reshape(text))


def load_font(size, bold=False):
    """جرّب قائمة الخطوط حتى يعمل واحد منها."""
    paths = FONT_PATHS[1:2] + FONT_PATHS[0:1] + FONT_PATHS[2:] if bold else FONT_PATHS
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


TITLE_FONT = load_font(34, bold=True)
LABEL_FONT = load_font(26)
SMALL_FONT = load_font(22)

INK = (30, 30, 30)
GREY = (120, 120, 120)
LIGHT_GREY = (200, 200, 200)
RED = (190, 40, 40)
GREEN = (30, 130, 60)
BLUE = (40, 90, 180)
PAPER = (255, 253, 245)


def new_canvas(w=900, h=1000):
    img = Image.new("RGB", (w, h), PAPER)
    return img, ImageDraw.Draw(img)


def title(draw, text, w=900):
    draw.text((w // 2, 20), ar(text), font=TITLE_FONT, fill=INK, anchor="mt")


def save(img, name):
    path = os.path.join(HERE, name)
    img.save(path, format="PNG")
    return path


def luminance(rgb):
    r, g, b = rgb
    return 0.299 * r + 0.587 * g + 0.114 * b


# ---------------------------------------------------------------- الشكل 1
def fig1_canon():
    w, h = 900, 1000
    img, d = new_canvas(w, h)
    title(d, "قانون الرؤوس الثمانية", w)
    top, bottom = 110, 950
    head = (bottom - top) // 8
    assert head * 8 == bottom - top, "ارتفاع الجسم يجب أن يساوي ثمانية رؤوس تمامًا"
    cx = 450
    # خطوط التقسيم الثمانية
    marks = ["الرأس", "الذقن", "الصدر", "السرة", "العانة",
             "منتصف الفخذ", "الركبة", "بطة الساق", "الكعب"]
    assert len(marks) == 9, "تسع علامات لثمانية أقسام"
    for i in range(9):
        y = top + i * head
        d.line([(120, y), (640, y)], fill=LIGHT_GREY, width=1)
        d.text((660, y - 14), ar(marks[i]), font=LABEL_FONT, fill=INK, anchor="lm")
        d.text((100, y - 14), ar(str(i)), font=LABEL_FONT, fill=GREY, anchor="rm")
    # الرأس: بيضاوي بارتفاع رأس واحد
    d.ellipse([cx - head // 2, top, cx + head // 2, top + head], outline=INK, width=3)
    # الجذع
    d.line([(cx, top + head), (cx, top + 4 * head)], fill=INK, width=3)
    # الذراعان ممدودتان من الكتفين: الامتداد يساوي طول الجسم
    span = bottom - top
    d.line([(cx - span // 2, top + head + 55), (cx + span // 2, top + head + 55)],
           fill=INK, width=3)
    assert span // 2 == 4 * head, "نصف الامتداد يساوي أربعة رؤوس"
    assert cx - span // 2 >= 0 and cx + span // 2 <= w, "الذراعان داخل اللوحة"
    # الساقان
    d.line([(cx, top + 4 * head), (cx - 35, bottom)], fill=INK, width=3)
    d.line([(cx, top + 4 * head), (cx + 35, bottom)], fill=INK, width=3)
    # الكتفان: رأسان عرضًا
    shoulder = 2 * head
    assert shoulder == 210, "عرض الكتفين رأسان"
    d.text((450, 40), ar(""), font=SMALL_FONT, fill=INK)
    d.text((w // 2, 985), ar("الكتفان رأسان عرضًا، والذراعان بطول الجسم"),
           font=SMALL_FONT, fill=GREY, anchor="mb")
    return save(img, "salmon-polygraphice-fig1-canon.png")


# ---------------------------------------------------------------- الشكل 2
def fig2_face():
    w, h = 900, 1000
    img, d = new_canvas(w, h)
    title(d, "أثلاث الوجه ومسافة العين", w)
    cx, top, bottom = 450, 130, 850
    face_w = 300
    # بيضة الوجه
    d.ellipse([cx - face_w // 2, top, cx + face_w // 2, bottom],
              outline=INK, width=3)
    third = (bottom - top) // 3
    assert third * 3 == bottom - top, "أثلاث الوجه متساوية"
    labels = ["منبت الشعر", "الحاجبان", "أسفل الأنف", "الذقن"]
    for i in range(4):
        y = top + i * third
        d.line([(cx - face_w // 2 - 60, y), (cx + face_w // 2 + 60, y)],
               fill=LIGHT_GREY, width=1)
        d.text((cx + face_w // 2 + 75, y - 14), ar(labels[i]),
               font=LABEL_FONT, fill=INK, anchor="lm")
    # العينان: المسافة بينهما عين واحدة؛ عرض الوجه خمسة أعين
    eye_w = face_w // 5
    eye_y = top + third
    left_eye = cx - eye_w - eye_w // 2
    right_eye = cx + eye_w // 2
    for ex in (left_eye, right_eye):
        d.ellipse([ex, eye_y - 14, ex + eye_w, eye_y + 14], outline=INK, width=2)
        d.ellipse([ex + eye_w // 2 - 5, eye_y - 5, ex + eye_w // 2 + 5, eye_y + 5],
                  fill=INK)
    assert right_eye - (left_eye + eye_w) == eye_w, "بين العينين مسافة عين واحدة"
    assert 5 * eye_w == face_w, "عرض الوجه خمسة أعين"
    # الحاجبان والأنف والفم
    d.line([(left_eye, eye_y - 45), (left_eye + eye_w, eye_y - 45)], fill=INK, width=3)
    d.line([(right_eye, eye_y - 45), (right_eye + eye_w, eye_y - 45)], fill=INK, width=3)
    d.line([(cx, eye_y + 20), (cx - 12, top + 2 * third)], fill=INK, width=2)
    d.line([(cx - 12, top + 2 * third), (cx + 12, top + 2 * third)], fill=INK, width=2)
    mouth_y = top + 2 * third + (bottom - (top + 2 * third)) // 2
    d.line([(cx - 45, mouth_y), (cx + 45, mouth_y)], fill=INK, width=3)
    d.text((w // 2, 985), ar("الوجه ثلاثة أثلاث متساوية، وبين العينين عين واحدة"),
           font=SMALL_FONT, fill=GREY, anchor="mb")
    return save(img, "salmon-polygraphice-fig2-face.png")


# ---------------------------------------------------------------- الشكل 3
def fig3_shadow():
    w, h = 900, 1000
    img, d = new_canvas(w, h)
    title(d, "الظل المفرد والمزدوج والمثلث", w)
    # سهم النور من جهة واحدة
    d.line([(60, 130), (180, 130)], fill=INK, width=3)
    d.polygon([(180, 130), (160, 120), (160, 140)], fill=INK)
    d.text((60, 150), ar("النور"), font=LABEL_FONT, fill=INK, anchor="la")
    cols = [
        ("مفرد", 1, (150, 150, 150)),
        ("مزدوج", 2, (110, 110, 110)),
        ("مثلث", 3, (60, 60, 60)),
    ]
    x0, col_w, gap = 120, 180, 60
    top, bot = 250, 800
    for i, (name, bands, dark) in enumerate(cols):
        x = x0 + i * (col_w + gap)
        # شرائط الظل أولًا: الأبعد عن النور أغمق
        band_w = col_w // (bands + 1)
        prev = 0
        for b in range(bands):
            shade = 200 - (bands - 1 - b) * 70
            assert shade > prev, "كل طبقة ظل أقرب إلى النور أفتح من سابقتها"
            prev = shade
            bx = x + col_w - (b + 1) * band_w
            d.rectangle([bx, top, bx + band_w, bot], fill=(shade, shade, shade))
        # العمود: إطار فوق الشرائط حتى لا تخفيه
        d.rectangle([x, top, x + col_w, bot], outline=INK, width=3)
        d.text((x + col_w // 2, bot + 40), ar(name), font=LABEL_FONT, fill=INK,
               anchor="ma")
    assert cols[2][1] == 3 and cols[1][1] == 2 and cols[0][1] == 1
    d.text((w // 2, 985), ar("الظل في اتجاه واحد، ويزداد عمقًا من المفرد إلى المثلث"),
           font=SMALL_FONT, fill=GREY, anchor="mb")
    return save(img, "salmon-polygraphice-fig3-shadow.png")


# ---------------------------------------------------------------- الشكل 4
def fig4_perspective():
    w, h = 900, 1000
    img, d = new_canvas(w, h)
    title(d, "المنظور: الأفق والنقطة البصرية", w)
    horizon_y = 380
    vp = (450, horizon_y)
    # خط الأفق
    d.line([(40, horizon_y), (860, horizon_y)], fill=INK, width=2)
    d.text((60, horizon_y - 40), ar("خط الأفق"), font=LABEL_FONT, fill=INK, anchor="la")
    d.ellipse([vp[0] - 7, vp[1] - 7, vp[0] + 7, vp[1] + 7], fill=RED)
    d.text((vp[0] + 16, vp[1] - 14), ar("النقطة البصرية"),
           font=LABEL_FONT, fill=RED, anchor="lm")
    # مربعات الأرض: تكبر كلما اقتربت
    widths = []
    y = 920
    for row in range(5):
        step = 60 + row * 45
        widths.append(step)
        d.line([(40, y), (860, y)], fill=GREY, width=1)
        y -= step
    assert widths == sorted(widths), "مربعات الأرض تكبر نحو المشاهد"
    assert widths[-1] > widths[0], "أقرب مربع أكبر من أبعد مربع"
    # خطوط بصرية سوداء تلتقي في النقطة
    for bx in (120, 300, 600, 780):
        d.line([(bx, 920), vp], fill=INK, width=2)
    # خطوط قطرية حمراء
    d.line([(120, 920), (780, 620)], fill=RED, width=2)
    d.line([(780, 920), (120, 620)], fill=RED, width=2)
    # عمود شاقولي أخضر وعمودان
    for px, ph in ((220, 300), (680, 300)):
        d.line([(px, 920), (px, 920 - ph)], fill=GREEN, width=4)
        d.line([(px - 40, 920 - ph), (px + 40, 920 - ph)], fill=GREEN, width=4)
    # الزجاج: خط قريب من النقطة يصغّر الصورة
    d.line([(700, 300), (700, 460)], fill=BLUE, width=3)
    d.text((720, 330), ar("الزجاج"), font=LABEL_FONT, fill=BLUE, anchor="la")
    d.text((w // 2, 985), ar("القطرية حمراء، والبصرية سوداء، والشاقولية خضراء"),
           font=SMALL_FONT, fill=GREY, anchor="mb")
    return save(img, "salmon-polygraphice-fig4-perspective.png")


# ---------------------------------------------------------------- الشكل 5
def fig5_landscape():
    w, h = 900, 1000
    img, d = new_canvas(w, h)
    title(d, "المنظور الجوي في المنظر الطبيعي", w)
    # السماء
    d.rectangle([40, 100, 860, 300], fill=(175, 205, 235))
    # الشمس خلف التل
    d.ellipse([640, 180, 720, 260], fill=(250, 220, 90), outline=(220, 180, 40), width=2)
    # مستويات البعد: كلما بعد اللون ازداد زرقة وبهتانًا
    bands = [
        (300, 420, (120, 150, 200), "جبال بعيدة تضيع في الهواء"),
        (420, 560, (90, 140, 110), "تلال وسطى خضراء مزرقة"),
        (560, 720, (60, 120, 70), "أرض قريبة خضراء داكنة"),
        (720, 920, (70, 90, 50), "مقدمة الصورة"),
    ]
    lums = []
    for y0, y1, color, label in bands:
        d.rectangle([40, y0, 860, y1], fill=color)
        lums.append(luminance(color))
        d.text((860 - 20, (y0 + y1) // 2), ar(label), font=SMALL_FONT,
               fill=(255, 255, 255), anchor="rm")
    assert lums[0] > lums[1] > lums[2], "الأبعد أبهت وأفتح من الأقرب"
    # تلال بعيدة
    d.polygon([(40, 300), (300, 210), (560, 300)], fill=(120, 150, 200))
    d.polygon([(300, 300), (600, 220), (860, 300)], fill=(120, 150, 200))
    # أشجار قريبة
    for tx, th in ((120, 90), (220, 120), (540, 100)):
        d.line([(tx, 720), (tx, 720 - th)], fill=(50, 70, 40), width=5)
        d.ellipse([tx - 35, 720 - th - 50, tx + 35, 720 - th + 10],
                  fill=(40, 100, 55))
    # نهر يعكس النور
    d.polygon([(380, 720), (480, 720), (560, 920), (300, 920)], fill=(140, 180, 210))
    d.text((w // 2, 985), ar("البعيد يزرقّ ويبهت، والقريب أغمق وأوضح"),
           font=SMALL_FONT, fill=GREY, anchor="mb")
    return save(img, "salmon-polygraphice-fig5-landscape.png")


# ---------------------------------------------------------------- الشكل 6
def fig6_squaring():
    w, h = 900, 1000
    img, d = new_canvas(w, h)
    title(d, "التربيع لتكبير الرسم", w)
    n = 4
    # المربع الصغير
    sx, sy, s = 60, 180, 260
    cell = s // n
    assert cell * n == s, "المربع الصغير مقسم أربعة في أربعة"
    # المربع الكبير: ضعف الحجم
    bx, by, bs = 360, 180, 520
    bcell = bs // n
    assert bcell == 2 * cell, "خلية المربع الكبير ضعف خلية الصغير"
    assert bs == 2 * s, "المربع الكبير ضعف الصغير"
    assert bx + bs <= w, "المربع الكبير داخل اللوحة"
    for gx, gy, gs, gc in ((sx, sy, s, cell), (bx, by, bs, bcell)):
        d.rectangle([gx, gy, gx + gs, gy + gs], outline=INK, width=3)
        for i in range(1, n):
            d.line([(gx + i * gc, gy), (gx + i * gc, gy + gs)], fill=LIGHT_GREY, width=1)
            d.line([(gx, gy + i * gc), (gx + gs, gy + i * gc)], fill=LIGHT_GREY, width=1)
    # زهرة بسيطة داخل الشبكة الصغيرة: ساق ووريقات
    def flower(ox, oy, k):
        cx = ox + 2 * k
        d.line([(cx, oy + 4 * k), (cx, oy + 2 * k)], fill=GREEN, width=3)
        d.ellipse([cx - k // 2, oy + k // 2, cx + k // 2, oy + 3 * k // 2],
                  outline=RED, width=3)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            d.ellipse([cx + dx * k // 2 - k // 4, oy + k + dy * k // 2 - k // 4,
                       cx + dx * k // 2 + k // 4, oy + k + dy * k // 2 + k // 4],
                      outline=RED, width=2)
        d.ellipse([cx - 8, oy + k - 8, cx + 8, oy + k + 8], fill=(250, 220, 90))
    flower(sx, sy, cell)
    flower(bx, by, bcell)
    d.text((sx + s // 2, sy + s + 30), ar("الأصل"), font=LABEL_FONT, fill=INK, anchor="ma")
    d.text((bx + bs // 2, by + bs + 30), ar("المكبَّر ضعفين"), font=LABEL_FONT,
           fill=INK, anchor="ma")
    d.text((w // 2, 985), ar("انقل الرسم مربعًا مربعًا فيحفظ النسب"),
           font=SMALL_FONT, fill=GREY, anchor="mb")
    return save(img, "salmon-polygraphice-fig6-squaring.png")


def main():
    makers = [fig1_canon, fig2_face, fig3_shadow,
              fig4_perspective, fig5_landscape, fig6_squaring]
    assert len(makers) == 6, "ستة أشكال لا غير"
    for make in makers:
        path = make()
        size = os.path.getsize(path)
        assert size > 10000, "الشكل %s صغير جدًا: %d بايت" % (path, size)
        print("%s %d bytes" % (os.path.basename(path), size))
    print("OK: 6 figures")


if __name__ == "__main__":
    main()
