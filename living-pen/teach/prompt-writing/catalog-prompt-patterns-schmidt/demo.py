# -*- coding: utf-8 -*-
"""Demo: الجزء المميز من ورقة Schmidt وآخرين (Vanderbilt)
"Catalog of Prompt Patterns for LLMs" (Scribd doc 709240369).

يطبّق ما هو جديد عن ورقة White (doc 753537702) فقط:
  1) Requirements Elicitation Facilitator — بناء برومبت استنباط متطلبات
     بشرط توقف صريح، وتوليد المتطلب بصيغة محددة بعد كل إجابة.
  2) Unambiguous Requirements Interpreter — كشف أزواج متطلبات متناقضة
     لفظيًا وشرح سبب التناقض المحتمل.
  3) اشتقاق الأنماط (Pattern derivation): Flipped Interaction نمط أب
     (super pattern) يشتق منه نمطان متخصصان — مثل الوراثة في OOP.
  4) التصنيف الرباعي للورقة + سمات الجودة المطبقة على البرومبتات.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Out: derivation_tree.png, elicitation_loop.png (in this folder), exit 0
"""
import os
import re
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# 1) Requirements Elicitation Facilitator: بناء برومبت الاستنباط
# ---------------------------------------------------------------------------

def build_elicitation_prompt(system, req_format, aspect=None, stop_condition=None):
    """يبني برومبت ميسّر استنباط المتطلبات حسب بنية الورقة (§3.2.3).

    القواعد المطبقة من الدرس: شرط توقف صريح، توليد المتطلب بصيغة محددة
    بعد كل إجابة، ثم سؤال تالٍ واحد — وملخص المتطلبات لتجنب التكرار.
    """
    if stop_condition is None:
        stop_condition = "I tell you to stop"
    lines = [
        "I am creating the requirements for a software system: %s" % system,
    ]
    if aspect:
        lines.append("I am working on requirements for this aspect: %s" % aspect)
    lines.append("using requirement format: %s." % req_format)
    lines.append(
        "Ask me questions to help generate requirements for the system. "
        "After each question, 1) based on my answer, generate the "
        "requirement in format %s and then 2) ask me the next question." % req_format
    )
    lines.append("Keep asking me questions until %s." % stop_condition)
    lines.append("Ask me the first question.")
    return "\n".join(lines)


def build_interpreter_prompt(requirements, req_format="user stories"):
    """يبني برومبت مفسّر المتطلبات الغامضة (§3.3.3): قائمة المتطلبات،
    ثم اطلب زوجين متناقضين محتملين وشرح التناقض، ثم أسئلة حتى الصياغة المنقحة."""
    body = "\n".join("- %s" % r for r in requirements)
    return (
        "A subset of the requirements for my system, each phrased as %s, is below.\n"
        "----\n%s\n----\n"
        "First, list two requirements that are potentially contradictory based on "
        "their current wording and list them. Next, explain why these two "
        "requirements might be contradictory based on the current wording. Then, "
        "ask me about the intent of the two requirements until you have enough "
        "information to propose a refined version of each requirement that "
        "eliminates potential ambiguity and conflict." % (req_format, body)
    )


# ---------------------------------------------------------------------------
# 2) Unambiguous Requirements Interpreter: كشف التناقضات محليًا
# ---------------------------------------------------------------------------

# أزواج كلمات متضادة (قاموس صغير للعرض التعليمي — ليس محللًا دلاليًا كاملًا)
CONFLICT_PAIRS = [
    (("public", "open to everyone"), ("private", "restricted", "only admins")),
    (("offline", "no internet"), ("online", "cloud", "requires internet")),
    (("fast", "instant", "real"), ("thorough", "exhaustive", "slow batch")),
    (("free", "no cost"), ("paid", "subscription", "premium")),
    (("anonymous", "no login"), ("authenticated", "login required", "identified")),
]


def _norm(text):
    return " " + re.sub(r"[^a-z0-9 ]+", " ", text.lower()) + " "


def find_contradictions(requirements):
    """يعيد قائمة أزواج (i, j, السبب) لمتطلبات متناقضة لفظيًا محتملة.

    يحاكي خطوة الورقة: "اعرض متطلبين قد يتناقضان حسب صياغتهما الحالية
    واشرح السبب" — الكشف هنا لفظي تعليمي، والنموذج هو من يفصل في النية.
    """
    hits = []
    for i in range(len(requirements)):
        for j in range(i + 1, len(requirements)):
            a, b = _norm(requirements[i]), _norm(requirements[j])
            for side_a, side_b in CONFLICT_PAIRS:
                if any(" %s " % w in a for w in side_a) and any(
                    " %s " % w in b for w in side_b
                ):
                    hits.append(
                        (
                            i,
                            j,
                            "requirement %d leans '%s' while requirement %d leans '%s'"
                            % (i + 1, side_a[0], j + 1, side_b[0]),
                        )
                    )
                elif any(" %s " % w in b for w in side_a) and any(
                    " %s " % w in a for w in side_b
                ):
                    hits.append(
                        (
                            i,
                            j,
                            "requirement %d leans '%s' while requirement %d leans '%s'"
                            % (j + 1, side_a[0], i + 1, side_b[0]),
                        )
                    )
    return hits


# ---------------------------------------------------------------------------
# 3) اشتقاق الأنماط: شجرة الوراثة من Flipped Interaction
# ---------------------------------------------------------------------------

DERIVATION_TREE = {
    "Flipped Interaction (super pattern)": {
        "adds": "ask questions until a goal is met",
        "children": {
            "Requirements Elicitation Facilitator": {
                "adds": "goal = refine system requirements; emit each requirement in format Z after each answer"
            },
            "Unambiguous Requirements Interpreter": {
                "adds": "goal = remove ambiguity; list contradictory pairs and ask about intent until refined"
            },
        },
    }
}


def render_derivation_tree(tree):
    """يطبع الشجرة نصيًا (للتحقق في الاختبار الذاتي)."""
    out = []
    for parent, info in tree.items():
        out.append("PARENT: %s  [+ %s]" % (parent, info["adds"]))
        for child, cinfo in info["children"].items():
            out.append("  └─ DERIVED: %s  [+ %s]" % (child, cinfo["adds"]))
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 4) الأشكال
# ---------------------------------------------------------------------------

def _box(ax, x, y, w, h, text, face, edge="#333333", fontsize=10, bold=False):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=face, edgecolor=edge, linewidth=1.2,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fontsize,
        weight="bold" if bold else "normal", wrap=True,
    )


def _arrow(ax, x1, y1, x2, y2, label=""):
    ax.add_patch(FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle="-|>",
        mutation_scale=14, linewidth=1.4, color="#333333",
    ))
    if label:
        ax.text((x1 + x2) / 2 + 0.02, (y1 + y2) / 2, label,
                fontsize=8, style="italic", va="center")


def fig_derivation_tree(path):
    """شجرة الاشتقاق: Flipped Interaction نمط أب يشتق منه نمطان متخصصان."""
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    ax.set_title(
        "Pattern derivation (Schmidt et al. \u00a73.1):\n"
        "Flipped Interaction as a super pattern — like a superclass in OOP",
        fontsize=12, weight="bold", pad=12,
    )
    _box(ax, 3.1, 3.9, 3.8, 0.8,
         "Flipped Interaction\n(super pattern)", "#dbeafe", bold=True, fontsize=11)
    _box(ax, 0.3, 1.5, 4.2, 1.1,
         "Requirements Elicitation\nFacilitator\n+ goal: refine requirements\n+ emit each requirement in format Z",
         "#dcfce7", fontsize=9)
    _box(ax, 5.5, 1.5, 4.2, 1.1,
         "Unambiguous Requirements\nInterpreter\n+ goal: remove ambiguity\n+ list contradictory pairs, ask intent",
         "#fef3c7", fontsize=9)
    _arrow(ax, 4.2, 3.9, 2.4, 2.6, "specialize")
    _arrow(ax, 5.8, 3.9, 7.6, 2.6, "specialize")
    ax.text(5, 0.9,
            "New attributes are added at each derivation — the parent structure\n"
            "(ask questions until a stop condition) is inherited, never rewritten.",
            ha="center", fontsize=9, style="italic")
    ax.text(5, 0.15,
            "Source: Schmidt et al., \u00a73.1\u2013\u00a73.3 — the two derived patterns are NEW vs. White et al.",
            ha="center", fontsize=8, color="#555555")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_elicitation_loop(path):
    """حلقة الاستنباط + التصنيف الرباعي للورقة وسمات الجودة."""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    # اليسار: حلقة الاستنباط
    ax = axes[0]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("Elicitation loop (§3.2) — one question at a time",
                 fontsize=11, weight="bold")
    steps = [
        (3.0, 7.6, "1. LLM asks\none question", "#dbeafe"),
        (3.0, 5.0, "2. User answers\n(implicit need)", "#dcfce7"),
        (3.0, 2.4, "3. LLM emits the\nrequirement in format Z", "#fef3c7"),
        (3.0, 0.0, "4. Stop? No → next Q\nYes → summary (no dupes)", "#fde68a"),
    ]
    for x, y, text, face in steps:
        _box(ax, x, y, 4.0, 1.7, text, face, fontsize=9)
    for (_, y1, _, _), (_, y2, _, _) in zip(steps, steps[1:]):
        _arrow(ax, 5.0, y1, 5.0, y2 + 1.7)
    # السهم الراجع: من الخطوة 4 إلى الخطوة 1
    ax.annotate("", xy=(8.6, 8.4), xytext=(8.6, 0.85),
                arrowprops=dict(arrowstyle="-|>", color="#b91c1c",
                                linewidth=1.4, linestyle="--"))
    ax.text(9.0, 4.6, "loop until\nstop condition", fontsize=8,
            color="#b91c1c", va="center")
    # اليمين: التصنيف الرباعي
    ax = axes[1]
    categories = ["Software\nRequirements", "Interaction",
                  "Prompt\nImprovement", "Error\nIdentification"]
    counts = [2, 1, 1, 1]  # عدد الأنماط المفصلة في الورقة لكل فئة (من Table 1)
    labels = ["Elicitation Facilitator\n+ Unambiguous\nInterpreter",
              "Game Play", "Question Refinement", "Reflection"]
    bars = ax.bar(categories, counts, color=["#2563eb", "#059669", "#d97706", "#dc2626"])
    ax.set_ylabel("Patterns detailed in the paper")
    ax.set_title("The paper's 4 categories (Table 1)\n— 5 patterns detailed, 1 summarized",
                 fontsize=11, weight="bold")
    ax.set_ylim(0, 2.8)
    for bar, lab in zip(bars, labels):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.12,
                lab, ha="center", fontsize=8)
    ax.tick_params(axis="x", labelsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 5) التشغيل الذاتي
# ---------------------------------------------------------------------------

def main():
    system = "a web application that lets users share ChatGPT prompts"
    prompt = build_elicitation_prompt(
        system, "user stories",
        aspect="sharing and discovery",
        stop_condition="you have enough information to generate a skeleton of the application in Python with Django",
    )
    print("=== Requirements Elicitation Facilitator prompt ===")
    print(prompt)
    assert "Ask me questions" in prompt
    assert "user stories" in prompt
    assert "Keep asking me questions until" in prompt

    requirements = [
        "As a user, I want the prompt library to be public so anyone can browse it.",
        "As an admin, I want prompt collections to be private and restricted to team members only.",
        "As a user, I want search results instantly, in real time.",
        "As a curator, I want search to be thorough and exhaustive across all archives.",
    ]
    interp = build_interpreter_prompt(requirements)
    print("\n=== Unambiguous Requirements Interpreter prompt (first 400 chars) ===")
    print(interp[:400] + "...")
    assert "potentially contradictory" in interp

    hits = find_contradictions(requirements)
    print("\n=== Contradiction candidates found: %d ===" % len(hits))
    for i, j, why in hits:
        print("  R%d <-> R%d : %s" % (i + 1, j + 1, why))
    assert len(hits) == 2, "expected the public/private and fast/thorough pairs"

    print("\n=== Derivation tree ===")
    print(render_derivation_tree(DERIVATION_TREE))
    assert "Requirements Elicitation Facilitator" in render_derivation_tree(DERIVATION_TREE)

    fig_derivation_tree(os.path.join(HERE, "derivation_tree.png"))
    fig_elicitation_loop(os.path.join(HERE, "elicitation_loop.png"))
    for name in ("derivation_tree.png", "elicitation_loop.png"):
        p = os.path.join(HERE, name)
        assert os.path.isfile(p) and os.path.getsize(p) > 0, name
        print("wrote %s (%d bytes)" % (p, os.path.getsize(p)))

    print("\nOK: elicitation prompt built, %d contradiction pairs found, "
          "2 figures written." % len(hits))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
