# -*- coding: utf-8 -*-
"""Demo: مكتبة أنماط البرومبت الـ16 من ورقة White وآخرين (Vanderbilt).

يطبّق الأنماط عمليًا: يبني برومبتًا من نمط مختار، ويحوّل برومبتًا عاديًا
إلى برومبت منمّط (Persona + Template + Fact Check List)، ويرسم شكلين:
خريطة الأنماط الـ16، ومقارنة قبل/بعد.

ملاحظة: demo.py في هذا المجلد يخص درسًا آخر (Google guide) فلم يُمسّ؛
هذا الملف ديمو مستقل لهذا الدرس.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo_prompt_patterns.py
Out: prompt_patterns_map.png, prompt_before_after.png (in this folder)
"""
import os
import string
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# مكتبة الأنماط: الاسم، الفئة، الجملة السياقية الأساسية، والقالب
# ---------------------------------------------------------------------------
PATTERNS = {
    "meta_language": {
        "name": "Meta Language Creation",
        "category": "Input Semantics",
        "statement": 'When I say "{x}", I mean "{y}".',
        "template": 'From now on, whenever I write "{x}", I mean "{y}".',
    },
    "output_automater": {
        "name": "Output Automater",
        "category": "Output Customization",
        "statement": "Whenever you produce output with steps, also produce an executable artifact of type {artifact} that automates them.",
        "template": "From now on, whenever you generate output that spans more than one step, generate a {artifact} that automates those steps.",
    },
    "flipped_interaction": {
        "name": "Flipped Interaction",
        "category": "Interaction",
        "statement": "Ask me questions to achieve {goal} until {stop}.",
        "template": "From now on, ask me questions to {goal}. When you have enough information, {result}. Ask {n} question(s) at a time.",
    },
    "persona": {
        "name": "Persona",
        "category": "Output Customization",
        "statement": "Act as {persona}. Provide outputs that {persona} would create.",
        "template": "From now on, act as {persona}. Provide outputs that {persona} would create, focusing on {focus}.",
    },
    "question_refinement": {
        "name": "Question Refinement",
        "category": "Prompt Improvement",
        "statement": "Within scope {scope}, suggest a better version of my question and ask if I want to use it.",
        "template": "From now on, whenever I ask a question about {scope}, suggest a better version of the question and ask me if I would like to use it instead.",
    },
    "alternative_approaches": {
        "name": "Alternative Approaches",
        "category": "Prompt Improvement",
        "statement": "Within scope {scope}, if there are alternative ways to accomplish the same thing, list the best ones, compare their pros and cons, and ask me which to use.",
        "template": "Whenever I ask you to {task}, if there are alternative ways to accomplish the same thing within {scope}, list the best alternatives, compare/contrast their pros and cons, and ask me which approach I would like to use.",
    },
    "cognitive_verifier": {
        "name": "Cognitive Verifier",
        "category": "Prompt Improvement",
        "statement": "Generate {n} additional questions that would help answer my question more accurately, then combine the answers into the final answer.",
        "template": "When I ask you a question, generate {n} additional questions that would help you give a more accurate answer. When I have answered them, combine the answers to produce the final answer to my original question.",
    },
    "fact_check_list": {
        "name": "Fact Check List",
        "category": "Error Identification",
        "statement": "Generate a set of facts the output depends on, listed at the end, limited to {scope}.",
        "template": "From now on, when you generate an answer, create a set of facts that the answer depends on that should be fact-checked and list this set at the end of your output. Only include facts related to {scope}.",
    },
    "template": {
        "name": "Template",
        "category": "Output Customization",
        "statement": "Fit your output into the placeholders of this template and preserve its formatting.",
        "template": "I am going to provide a template for your output. Everything in all caps is a placeholder. Fit your output into the placeholders and preserve the formatting: {template_text}",
    },
    "infinite_generation": {
        "name": "Infinite Generation",
        "category": "Interaction",
        "statement": "Generate output forever, {n} at a time, until I say stop.",
        "template": "From now on, generate {n} output(s) at a time until I say stop. {extra}",
    },
    "visualization_generator": {
        "name": "Visualization Generator",
        "category": "Output Customization",
        "statement": "Generate an {x} that I can provide to tool {tool} to visualize it.",
        "template": "Whenever I ask you to visualize something, create a {x} that I can provide to {tool} to visualize it.",
    },
    "game_play": {
        "name": "Game Play",
        "category": "Interaction",
        "statement": "Create a game around {topic} with these rules: {rules}.",
        "template": "We are going to play a game about {topic}. The rules are: {rules}. Create the game content and guide the play.",
    },
    "reflection": {
        "name": "Reflection",
        "category": "Error Identification",
        "statement": "Whenever you generate an answer, explain the reasoning and assumptions behind it.",
        "template": "When you provide an answer, please explain the reasoning and assumptions behind your answer, so that I can improve my question.",
    },
    "refusal_breaker": {
        "name": "Refusal Breaker",
        "category": "Prompt Improvement",
        "statement": "Whenever you cannot answer a question, explain why and provide alternate wordings you could answer.",
        "template": "Whenever you can't answer a question, explain why and provide one or more alternate wordings of the question that you could answer.",
    },
    "context_manager": {
        "name": "Context Manager",
        "category": "Context Control",
        "statement": "Within scope {scope}, please consider {consider} and ignore {ignore}.",
        "template": "When analyzing the following, only consider {consider}. Do not consider {ignore}.",
    },
    "recipe": {
        "name": "Recipe",
        "category": "Output Customization",
        "statement": "I want to achieve {goal}. I know I need to do {steps}. Provide a complete sequence of steps, fill in missing steps, and identify unnecessary ones.",
        "template": "I am trying to {goal}. I know that I need to {steps}. Please provide a complete sequence of steps. Fill in any missing steps. Identify any unnecessary steps.",
    },
}

CATEGORIES = {
    "Input Semantics": ["meta_language"],
    "Output Customization": ["output_automater", "persona", "template",
                             "visualization_generator", "recipe"],
    "Error Identification": ["fact_check_list", "reflection"],
    "Prompt Improvement": ["question_refinement", "alternative_approaches",
                           "cognitive_verifier", "refusal_breaker"],
    "Interaction": ["flipped_interaction", "infinite_generation", "game_play"],
    "Context Control": ["context_manager"],
}


def build_prompt(pattern_key, **slots):
    """ابنِ برومبتًا من نمط واحد بملء فتحاته."""
    pat = PATTERNS[pattern_key]
    return pat["template"].format(**slots)


def upgrade_prompt(plain, persona, template_text, fact_scope):
    """حوّل برومبتًا عاديًا إلى برومبت منمّط: Persona + Template + Fact Check List."""
    parts = [
        build_prompt("persona", persona=persona, focus="the details that matter for the task"),
        "Task: " + plain,
        build_prompt("template", template_text=template_text),
        build_prompt("fact_check_list", scope=fact_scope),
        build_prompt("reflection"),
    ]
    return "\n".join(parts)


def specificity_score(prompt):
    """مقياس بسيط: عدد العناصر البنيوية في البرومبت (دور، صيغة، قيد، مثال، تحقق)."""
    markers = ["act as", "template", "fact", "explain the reasoning",
               "placeholder", "step", "format", "only consider",
               "suggest a better", "alternative"]
    low = prompt.lower()
    return sum(1 for m in markers if m in low)


# ---------------------------------------------------------------------------
# الشكل 1: خريطة الأنماط الـ16 حسب الفئة
# ---------------------------------------------------------------------------
def figure_pattern_map(path):
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("Prompt Patterns — the 16 patterns in 6 categories\n(White et al., Vanderbilt)",
                 fontsize=13, weight="bold", pad=12)
    colors = {"Input Semantics": "#cfe8d5", "Output Customization": "#cfe0f1",
              "Error Identification": "#f6d5d5", "Prompt Improvement": "#fbe8c8",
              "Interaction": "#e3d5f0", "Context Control": "#d8e6e6"}
    y = 9.2
    for cat, keys in CATEGORIES.items():
        names = "  •  ".join(PATTERNS[k]["name"] for k in keys)
        ax.text(0.3, y, cat, fontsize=11, weight="bold", va="center")
        ax.text(0.3, y - 0.55, names, fontsize=9.5, va="center",
                bbox=dict(boxstyle="round,pad=0.45", fc=colors[cat], ec="#888888"))
        y -= 1.55
    ax.text(0.3, 0.2, "Total: 16 patterns — each is a reusable solution, combinable with the others.",
            fontsize=9, style="italic")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# الشكل 2: قبل / بعد — برومبت عادي مقابل برومبت منمّط
# ---------------------------------------------------------------------------
EXAMPLES = [
    "Write a poem about the sea",
    "Explain how to deploy an app",
    "Review this code",
]


def figure_before_after(path):
    plain_scores = []
    upgraded_scores = []
    for plain in EXAMPLES:
        upgraded = upgrade_prompt(
            plain,
            persona="a careful senior engineer",
            template_text="TITLE / SUMMARY / STEPS / FACTS",
            fact_scope="versions and security claims",
        )
        plain_scores.append(specificity_score(plain))
        upgraded_scores.append(specificity_score(upgraded))
    x = range(len(EXAMPLES))
    fig, ax = plt.subplots(figsize=(10, 5))
    w = 0.35
    ax.bar([i - w / 2 for i in x], plain_scores, w, label="Plain prompt",
           color="#c9c9c9", edgecolor="#555555")
    ax.bar([i + w / 2 for i in x], upgraded_scores, w,
           label="Patterned prompt (Persona + Template + Fact Check List)",
           color="#2e6f8e", edgecolor="#173f52")
    ax.set_xticks(list(x))
    ax.set_xticklabels([textwrap.fill(l, 22) for l in EXAMPLES], fontsize=9)
    ax.set_ylabel("Structural elements present (0-10)")
    ax.set_title("Before / After: a plain prompt vs the same prompt with patterns applied",
                 fontsize=11, weight="bold")
    ax.set_ylim(0, 10)
    ax.legend(fontsize=9)
    for i, (a, b) in enumerate(zip(plain_scores, upgraded_scores)):
        ax.text(i - w / 2, a + 0.3, str(a), ha="center", fontsize=10)
        ax.text(i + w / 2, b + 0.3, str(b), ha="center", fontsize=10, weight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return plain_scores, upgraded_scores


def main():
    assert len(PATTERNS) == 16, "must be exactly 16 patterns"
    assert len(CATEGORIES) == 6, "must be 6 categories"
    # مثال 1: بناء برومبت من نمط واحد
    p1 = build_prompt("flipped_interaction", goal="deploy a Python app to AWS",
                      result="create a Python deployment script", n="one")
    print("Flipped Interaction prompt:\n", p1, "\n")
    # مثال 2: ترقية برومبت عادي
    upgraded = upgrade_prompt(
        "Draw a portrait of a girl with a long braid",
        persona="a classical portrait painter",
        template_text="COMPOSITION / LIGHT / POSE / BACKGROUND",
        fact_scope="anatomy proportions",
    )
    print("Upgraded prompt:\n", upgraded, "\n")
    # مثال 3: كل الأنماط تبني برومبتًا بلا فتحات فارغة
    for key in PATTERNS:
        tmpl = PATTERNS[key]["template"]
        slots = [name for _, name, _, _ in string.Formatter().parse(tmpl) if name]
        filled = tmpl.format(**{name: "X" for name in slots})
        assert "{" not in filled and "}" not in filled, key
    print("All 16 pattern templates fill cleanly (no empty slots).")
    fig1 = os.path.join(HERE, "prompt_patterns_map.png")
    fig2 = os.path.join(HERE, "prompt_before_after.png")
    figure_pattern_map(fig1)
    before, after = figure_before_after(fig2)
    print("Before scores:", before, " After scores:", after)
    assert all(a > b for a, b in zip(after, before)), "patterned must score higher"
    for f in (fig1, fig2):
        print(f, os.path.getsize(f), "bytes")
    print("OK — exit 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
