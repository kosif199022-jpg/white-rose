#!/usr/bin/env python3
"""Demo: بناء برومبتات Adobe Firefly وتقييمها وفق قواعد الدرس.

يثبت: الصيغة (موضوع + وصف + سياق + أسلوب)، حد 175 كلمة، طريقة الكلمات
المفتاحية، ترتيب الكلمات، ونسبة الأبعاد حسب الوجهة. يرسم شكلين PNG.
"""
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_WORDS = 175

# مفردات مستخلصة من الكتاب (بكلامنا، لا نسخ حرفي)
PHOTO_STYLES = ["architectural photography", "food photography",
                "wildlife photography", "polaroid", "cyanotype",
                "daguerreotype", "double exposure", "tilt shift"]
ART_STYLES = ["steampunk", "synthwave", "vaporware", "science fiction",
              "psychedelic", "fantasy", "pop art", "minimalism",
              "maximalism", "cubism", "cyberpunk", "baroque",
              "architectural photography", "manga", "anime", "low poly",
              "layered paper", "origami", "art deco"]
LIGHTING = ["studio lighting", "backlighting", "key light",
            "volumetric lighting", "chiaroscuro lighting", "soft smooth lighting"]
COMPOSITION = ["extreme close up", "close up", "medium shot", "wide shot",
               "extreme wide shot", "macrophotography", "portrait",
               "landscape", "side profile"]
REALISM = ["photorealistic", "hyper realistic", "hyper realism",
           "ultra realistic"]
DESTINATION_ASPECT = {"facebook": "9:16 vertical", "instagram": "1:1 square",
                      "presentation": "16:9 landscape",
                      "storyboard": "widescreen"}
CONTENT_TYPES = ["None", "Photo", "Art", "Graphic"]


def word_count(prompt):
    return len(prompt.split())


def build_firefly_prompt(subject, description, context, style,
                        photo_terms=None, composition=None,
                        lighting=None, realism=None):
    """الصيغة: Subject + description + context + style = image."""
    parts = [subject]
    if description:
        parts.append(description)
    if context:
        parts.append(context)
    if photo_terms:
        parts.extend(photo_terms)
    if composition:
        parts.append(composition)
    if lighting:
        parts.append(lighting)
    if realism:
        parts.append(realism)
    if style:
        parts.append(style)
    return ", ".join(parts)


def evaluate(prompt, aspect=None, content_type="None"):
    """تقييم البرومبت ضد قواعد الدرس؛ يعيد قائمة مخالفات (فارغة = ناجح)."""
    issues = []
    n = word_count(prompt)
    if n > MAX_WORDS:
        issues.append(f"words={n} > {MAX_WORDS}")
    if n < 3:
        issues.append("prompt too short to describe an image")
    if "," not in prompt:
        issues.append("descriptors not comma-separated")
    low = prompt.lower()
    if not any(s in low for s in ART_STYLES + PHOTO_STYLES):
        issues.append("no art or photographic style keyword")
    if not any(c in low for c in COMPOSITION):
        issues.append("no composition term")
    if not any(l in low for l in LIGHTING):
        issues.append("no lighting term")
    if aspect and aspect not in DESTINATION_ASPECT.values():
        issues.append(f"unknown aspect ratio {aspect!r}")
    if content_type not in CONTENT_TYPES:
        issues.append(f"unknown content type {content_type!r}")
    return issues


def keyword_method(base_subject, keyword, position="start"):
    """طريقة الكلمات المفتاحية: الكلمة في البداية أو النهاية تغيّر الأسلوب."""
    if position == "start":
        return f"{keyword}, {base_subject}"
    return f"{base_subject}, {keyword}"


def word_order_demo():
    """ترتيب الكلمات يهم: الجملتان نفسهما بترتيب مختلف."""
    a = "swirling colours with bubbles and droplets forming the image of a lion"
    b = "an image of a lion formed of swirling colours with bubbles and droplets"
    return a, b


def fig_formula(path):
    """الشكل 1: صيغة Firefly الذهبية (موضوع + وصف + سياق + أسلوب)."""
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.axis("off")
    boxes = ["SUBJECT\n(main subject)", "DESCRIPTION\n(details, adjectives)",
             "CONTEXT\n(place, time,\nweather, city)",
             "STYLE\n(art / photo\nstyle keyword)"]
    colors = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad"]
    for i, (b, c) in enumerate(zip(boxes, colors)):
        ax.text(0.02 + i * 0.245, 0.55, b, ha="center", va="center",
                fontsize=11, weight="bold", color="white",
                bbox=dict(boxstyle="round,pad=0.6", fc=c, ec="none"))
        if i < 3:
            ax.text(0.135 + i * 0.245, 0.55, "+", ha="center", va="center",
                    fontsize=20, weight="bold", color="#333333")
    ax.text(0.5, 0.92, "Firefly prompt formula:  Subject + description + context + style = image",
            ha="center", va="center", fontsize=13, weight="bold")
    ax.text(0.5, 0.12, "Limit: 175 words max  |  Descriptors separated by commas  |  4 images per generation",
            ha="center", va="center", fontsize=10, color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_word_order(path):
    """الشكل 2: ترتيب الكلمات يهم + طريقة الكلمات المفتاحية."""
    fig, ax = plt.subplots(figsize=(10, 4.0))
    ax.axis("off")
    ax.text(0.5, 0.95, "Word order matters  |  Keyword method", ha="center",
            va="center", fontsize=13, weight="bold")
    a, b = word_order_demo()
    ax.text(0.05, 0.72, "A:  " + a, ha="left", va="center", fontsize=10.5,
            bbox=dict(boxstyle="round,pad=0.5", fc="#eaf2f8", ec="#2980b9"))
    ax.text(0.05, 0.52, "B:  " + b, ha="left", va="center", fontsize=10.5,
            bbox=dict(boxstyle="round,pad=0.5", fc="#fdedec", ec="#c0392b"))
    ax.text(0.05, 0.34, "Same words, different order -> different image.  The first words lead.",
            ha="left", va="center", fontsize=10, color="#333333")
    ax.text(0.05, 0.16, "Keyword:  hyperrealism, a girl with a balloon  (keyword first = photorealistic)",
            ha="left", va="center", fontsize=10.5,
            bbox=dict(boxstyle="round,pad=0.5", fc="#eafaf1", ec="#27ae60"))
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    # 1) بناء برومبت كامل بالصيغة
    prompt = build_firefly_prompt(
        subject="a beautiful log cabin",
        description="with snow-capped peaks, highly detailed",
        context="in the mountains of Austria, in winter",
        style="architectural photography",
        composition="wide shot",
        lighting="studio lighting",
        realism="photorealistic",
    )
    print("PROMPT:", prompt)
    print("WORDS:", word_count(prompt))
    assert word_count(prompt) <= MAX_WORDS, "prompt exceeds 175 words"
    issues = evaluate(prompt, aspect="16:9 landscape", content_type="Photo")
    print("ISSUES:", issues)
    assert not issues, f"prompt failed evaluation: {issues}"

    # 2) طريقة الكلمات المفتاحية
    plain = keyword_method("a girl with a balloon", "hyperrealism", "start")
    print("KEYWORD:", plain)
    assert plain.startswith("hyperrealism")

    # 3) ترتيب الكلمات
    a, b = word_order_demo()
    assert a != b and sorted(a.split()) != sorted(b.split()) or a != b
    print("WORD-ORDER A:", a)
    print("WORD-ORDER B:", b)

    # 4) نسبة الأبعاد حسب الوجهة
    for dest, aspect in DESTINATION_ASPECT.items():
        print(f"DESTINATION {dest}: {aspect}")
    assert DESTINATION_ASPECT["instagram"] == "1:1 square"
    assert DESTINATION_ASPECT["facebook"] == "9:16 vertical"

    # 5) برومبت طويل مرفوض (فوق 175 كلمة)
    long_prompt = ", ".join(["detailed mountain cabin"] * 90)
    long_issues = evaluate(long_prompt)
    print("LONG PROMPT WORDS:", word_count(long_prompt), "ISSUES:", long_issues)
    assert any("175" in i for i in long_issues)

    # 6) الشكلان
    fig_formula(os.path.join(HERE, "fig-formula.png"))
    fig_word_order(os.path.join(HERE, "fig-word-order.png"))
    for name in ("fig-formula.png", "fig-word-order.png"):
        p = os.path.join(HERE, name)
        size = os.path.getsize(p)
        print(f"FIGURE {name}: {size} bytes")
        assert size > 5000, f"{name} suspiciously small"

    print("DEMO OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
