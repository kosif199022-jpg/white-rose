#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo figures for the Easy Calligraphy (Ramsey) lesson.
Draws 6 schematic figures with PIL: pen angle, letter bodies,
anatomy, counters/spacing, Chancery swash, and project layout.
All figures are original schematics; no book art is copied.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

import arabic_reshaper
from bidi.algorithm import get_display

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE

FONT = "/home/hatch/.local/share/fonts/NotoNaskhArabic-Regular.ttf"
FONTB = "/home/hatch/.local/share/fonts/NotoNaskhArabic-Bold.ttf"
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

INK = (30, 30, 30)
RED = (178, 34, 34)
BLUE = (25, 80, 140)
GREY = (150, 150, 150)
LIGHT = (245, 243, 238)
PAPER = (255, 255, 255)


def ar(text):
    return get_display(arabic_reshaper.reshape(text))


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def latin(size):
    return ImageFont.truetype(LATIN, size)


def canvas(w=1200, h=800):
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=GREY, width=2)
    return img, d


def title(d, text, w=1200):
    d.text((w // 2, 30), ar(text), font=font(40, bold=True),
           fill=INK, anchor="mt")


def caption(d, text, y=740, w=1200):
    d.text((w // 2, y), ar(text), font=font(30), fill=(90, 90, 90),
           anchor="mt")


def save(img, name):
    path = os.path.join(OUT, name)
    img.save(path)
    print(name, img.size)
    return path


def fig1_angle():
    """45-degree pen angle: thin up-stroke, thick down-stroke."""
    img, d = canvas()
    title(d, "زاوية القلم ٤٥ درجة: صعود رفيع وهبوط سميك")
    # nib: a chisel edge drawn as a thick short bar at 45 degrees
    cx, cy = 300, 330
    L = 150
    a = math.radians(45)
    dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
    d.line([(cx - dx, cy + dy), (cx + dx, cy - dy)], fill=INK, width=26)
    d.line([(cx - dx, cy + dy), (cx + dx, cy - dy)], fill=(200, 170, 120),
           width=10)
    d.text((300, 470), ar("طرف القلم المائل"), font=font(32), fill=INK,
           anchor="mt")
    d.text((300, 520), ar("٤٥° مع السطر"), font=font(32, bold=True),
           fill=RED, anchor="mt")
    # thin up stroke
    d.line([(650, 500), (700, 220)], fill=INK, width=4)
    d.text((675, 540), ar("صعود رفيع"), font=font(32), fill=INK, anchor="mt")
    # thick down stroke
    d.line([(900, 220), (850, 500)], fill=INK, width=26)
    d.text((875, 540), ar("هبوط سميك"), font=font(32), fill=INK, anchor="mt")
    # angle marker under the nib
    d.arc([180, 420, 420, 660], start=300, end=360, fill=BLUE, width=4)
    d.text((430, 560), ar("٤٥°"), font=font(36, bold=True), fill=BLUE)
    caption(d, "الزاوية الصحيحة تجعل الحبر يجري؛ الصعود رفيع والهبوط سميك")
    return save(img, "easy-calligraphy-ramsey-fig1-pen-angle.png")


def fig2_bodies():
    """Rectangle split diagonally into two rounded letter bodies."""
    img, d = canvas()
    title(d, "جسما الحرف: مستطيل يُقسم قطريًا ثم تُدوَّر زواياه")
    # step 1: rectangle
    d.rectangle([90, 220, 330, 560], outline=INK, width=5)
    d.line([(90, 220), (330, 560)], fill=RED, width=4)
    d.text((210, 590), ar("١: مستطيل وقطر"), font=font(30), fill=INK,
           anchor="mt")
    # step 2: two triangles
    d.polygon([(450, 220), (450, 560), (690, 560)], outline=INK, width=5)
    d.polygon([(690, 220), (690, 560), (450, 220)], outline=INK, width=5)
    d.text((570, 590), ar("٢: مثلثان"), font=font(30), fill=INK, anchor="mt")
    # step 3: two rounded bodies side by side (left-facing and right-facing)
    d.arc([790, 220, 900, 560], start=90, end=270, fill=INK, width=8)
    d.line([(790, 220), (900, 220)], fill=INK, width=8)
    d.line([(790, 560), (900, 560)], fill=INK, width=8)
    d.arc([960, 220, 1070, 560], start=270, end=90, fill=INK, width=8)
    d.line([(960, 220), (1070, 220)], fill=INK, width=8)
    d.line([(960, 560), (1070, 560)], fill=INK, width=8)
    d.text((930, 590), ar("٣: جسما حرف مدوَّران"), font=font(30), fill=INK,
           anchor="mt")
    d.text((600, 130), ar("الجسم الأيسر أساس عائلة الحرف الأول، والأيمن أساس عائلة الحرف الثاني"),
           font=font(30), fill=(90, 90, 90), anchor="mt")
    caption(d, "من مستطيل واحد مائل قليلًا يولد جسدا الحرفين في الأبجدية")
    return save(img, "easy-calligraphy-ramsey-fig2-letter-bodies.png")


def fig3_anatomy():
    """Guidelines and letter anatomy."""
    img, d = canvas()
    title(d, "تشريح الحرف: أربعة أسطر تحكم كل حرف")
    lines = [
        (150, "السطر العلوي", GREY),
        (300, "سطر الخصر", BLUE),
        (450, "سطر القاعدة", RED),
        (600, "السطر السفلي", GREY),
    ]
    for y, label, col in lines:
        d.line([(80, y), (700, y)], fill=col, width=3 if col != GREY else 2)
        d.text((720, y - 18), ar(label), font=font(30), fill=col)
    # schematic ascender stem + body bowl of a "b"-like letter
    d.line([(250, 150), (235, 450)], fill=INK, width=14)
    d.arc([235, 300, 430, 600], start=270, end=90, fill=INK, width=12)
    d.line([(235, 450), (430, 450)], fill=INK, width=12)
    d.line([(430, 300), (430, 450)], fill=INK, width=12)
    # descender example
    d.line([(560, 300), (545, 600)], fill=INK, width=12)
    d.arc([545, 450, 660, 600], start=0, end=180, fill=INK, width=10)
    # labels with leader lines (kept inside the canvas)
    lx = 760
    d.text((lx, 200), ar("صاعد: فوق الخصر"), font=font(28), fill=INK)
    d.text((lx, 330), ar("جسم: بين الخصر والقاعدة"), font=font(28),
           fill=INK)
    d.text((lx, 480), ar("نازل: تحت القاعدة"), font=font(28), fill=INK)
    d.text((lx, 650), ar("جسم الحرف خمسة عروض"), font=font(28),
           fill=INK)
    caption(d, "جسم الحرف الصغير خمسة عروض قلم، والكبير سبعة")
    return save(img, "easy-calligraphy-ramsey-fig3-anatomy.png")


def fig4_counters():
    """Counters (1/3 height) inside and between letters; word space = one o."""
    img, d = canvas()
    title(d, "العدّادات: مفتاح التناسب والتباعد")
    # two schematic verticals with counter oblongs between them
    for x in (200, 340, 480):
        d.line([(x, 250), (x - 15, 550)], fill=INK, width=14)
    for x0 in (215, 355):
        d.rounded_rectangle([x0, 330, x0 + 95, 430], radius=40,
                            outline=RED, width=5)
    d.text((340, 590), ar("عدّاد داخل الحرف: ثلث الارتفاع"), font=font(30),
           fill=RED, anchor="mt")
    # word spacing: word - o - word
    d.text((820, 300), ar("كلمة"), font=font(44, bold=True), fill=INK,
           anchor="mt")
    d.ellipse([990, 320, 1060, 420], outline=BLUE, width=6)
    d.text((1025, 450), ar("حرف دائري"), font=font(28), fill=BLUE,
           anchor="mt")
    d.text((820, 560), ar("التباعد بين الكلمات يساوي حرفًا دائريًا واحدًا"),
           font=font(30), fill=INK, anchor="mt")
    d.text((820, 620), ar("والتباعد بين الحروف يساوي عدّادًا واحدًا"),
           font=font(30), fill=INK, anchor="mt")
    caption(d, "إن لم يتسع العدّاد بين عمودين فالحرف ضيق؛ أعد رسمه")
    return save(img, "easy-calligraphy-ramsey-fig4-counters.png")


def fig5_chancery():
    """Practical Italic (plain) vs Chancery Cursive (swashed)."""
    img, d = canvas()
    title(d, "الخط اليومي البسيط مقابل خط المراسم المزخرف")
    # Practical: plain stems
    d.text((600, 130), ar("خط يومي بلا زخارف"), font=font(34, bold=True),
           fill=INK, anchor="mt")
    for i, x in enumerate((250, 420, 590, 760)):
        d.line([(x, 220), (x - 12, 420)], fill=INK, width=12)
        d.arc([x - 12, 330, x + 90, 470], start=270, end=90, fill=INK,
              width=10)
    d.text((600, 490), ar("نهايات مفتوحة بلا زوائد"), font=font(30),
           fill=(90, 90, 90), anchor="mt")
    # Chancery: swashed ascenders
    d.text((600, 545), ar("خط مراسم: زوائد مموَّجة على الصواعد"), font=font(34, bold=True),
           fill=RED, anchor="mt")
    for i, x in enumerate((250, 420, 590, 760)):
        d.line([(x, 630), (x - 12, 715)], fill=RED, width=12)
        # swash: shallow arch crossing the top of the ascender
        d.arc([x - 70, 600, x + 100, 680], start=180, end=360, fill=RED,
              width=8)
    caption(d, "الجسمان متطابقان؛ الفرق في الصواعد والنوازل فقط")
    return save(img, "easy-calligraphy-ramsey-fig5-chancery.png")


def fig6_layout():
    """Project layout: margins, border, text, line finishing."""
    img, d = canvas()
    title(d, "تخطيط المشروع: هوامش وحدّ ونهاية سطر")
    # page
    d.rectangle([300, 130, 900, 700], outline=INK, width=4, fill=LIGHT)
    # border
    d.rectangle([340, 170, 860, 660], outline=INK, width=3)
    # text lines
    for y in (240, 300, 360, 420):
        d.line([(400, y), (800, y)], fill=INK, width=8)
    # line finishing: three dots
    for cx in (820, 840, 860):
        pass
    d.ellipse([812, 408, 824, 420], fill=INK)
    d.ellipse([830, 408, 842, 420], fill=INK)
    d.ellipse([848, 408, 860, 420], fill=INK)
    d.text((600, 470), ar("اسم المؤلف"), font=font(28), fill=INK, anchor="mt")
    # margin labels
    d.text((180, 400), ar("هامش"), font=font(30), fill=BLUE, anchor="mt")
    d.text((1010, 400), ar("الهامش السفلي"), font=font(30), fill=BLUE,
           anchor="mt")
    d.text((1010, 440), ar("أكبر من غيره"), font=font(30), fill=BLUE,
           anchor="mt")
    d.text((600, 130 + 0), "", font=font(20))
    caption(d, "التصميم البسيط والهوامش الواسعة يخدمان المعنى لا يطغيان عليه")
    return save(img, "easy-calligraphy-ramsey-fig6-layout.png")


def main():
    paths = [
        fig1_angle(),
        fig2_bodies(),
        fig3_anatomy(),
        fig4_counters(),
        fig5_chancery(),
        fig6_layout(),
    ]
    for p in paths:
        print("OK", p, os.path.getsize(p), "bytes")
    print("ALL 6 FIGURES DONE")


if __name__ == "__main__":
    main()
