"""Demo for the lesson "Master Advanced AI Prompt Engineering" (Mark Austin).

Applies the book's rules in executable code:
  * a C.R.E.A.T.E. prompt builder (Ch. 3) that assembles a prompt from its
    six slots and scores its completeness,
  * a meta-prompt generator (Ch. 7) that writes a full C.R.E.A.T.E. prompt
    from a one-line task description,
  * a sampling-config recommender (Ch. 6: temperature / top-p / max tokens),
  * a self-critique scorer (Ch. 7) that grades any prompt against the
    lesson checklist, and a vague-vs-rewritten comparison.

Run with the teach venv; exits 0 and writes fig1.png and fig2.png next
to this file.
"""

from __future__ import annotations

import json
import os
import re
import textwrap
from dataclasses import dataclass, field

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- C.R.E.A.T.E.
@dataclass
class CreatePrompt:
    """One prompt, built from the six C.R.E.A.T.E. slots (book Ch. 3)."""

    context: str = ""
    role: str = ""
    examples: list = field(default_factory=list)
    action: str = ""
    tone: str = ""
    experiment: str = ""

    def slots(self) -> dict:
        return {
            "Context": bool(self.context.strip()),
            "Role": bool(self.role.strip()),
            "Examples": bool(self.examples),
            "Action": bool(self.action.strip()),
            "Tone": bool(self.tone.strip()),
            "Experiment": bool(self.experiment.strip()),
        }

    def completeness(self) -> int:
        """0-100 score: each filled slot is worth its share; examples count
        double because the book stresses 'show, don't tell'."""
        s = self.slots()
        score = sum(s.values()) * 15 + (10 if s["Examples"] else 0)
        return min(score, 100)

    def build(self) -> str:
        parts = []
        if self.context:
            parts.append(f"Context: {self.context}")
        if self.role:
            parts.append(f"Role: act as {self.role}.")
        if self.examples:
            shown = "\n".join(f"  - {e}" for e in self.examples)
            parts.append(f"Examples to imitate:\n{shown}")
        if self.action:
            parts.append(f"Task: {self.action}")
        if self.tone:
            parts.append(f"Tone: {self.tone}.")
        if self.experiment:
            parts.append(f"Variation to try next: {self.experiment}")
        return "\n".join(parts)


# ------------------------------------------------------- meta-prompt generator
TASK_PRESETS = {
    "blog": dict(
        role="a witty tech journalist who explains things with food metaphors",
        action="write a 400-word blog post on {topic}",
        tone="playful but informative",
        examples=["A blog intro that opens with a kitchen analogy",
                   "A closing line that lands one clean joke"],
        experiment="rewrite it again 20% weirder",
    ),
    "code": dict(
        role="a senior Python engineer who reviews code like a kind teacher",
        action="write a Python function that {topic}, with a docstring and "
               "a small test",
        tone="precise, friendly, no jargon without explanation",
        examples=["def add(a, b): return a + b  # with a doctest",
                   "A function that raises ValueError on bad input"],
        experiment="ask for the same function in a functional style",
    ),
    "story": dict(
        role="a storyteller who writes in the style of a bedtime tale",
        action="write a 300-word story about {topic} with one twist ending",
        tone="warm, suspenseful, vivid",
        examples=["A story that opens in medias res",
                   "A twist that reframes the first sentence"],
        experiment="retell it from the villain's point of view",
    ),
}


def generate_meta_prompt(task_kind: str, topic: str) -> CreatePrompt:
    """Meta-prompting (Ch. 7): a prompt that writes a prompt. Given a task
    kind and a topic, return a complete C.R.E.A.T.E. prompt."""
    preset = TASK_PRESETS.get(task_kind, TASK_PRESETS["blog"])
    return CreatePrompt(
        context=f"The reader knows nothing about {topic} and has five "
                f"minutes to spare.",
        role=preset["role"],
        examples=list(preset["examples"]),
        action=preset["action"].format(topic=topic),
        tone=preset["tone"],
        experiment=preset["experiment"],
    )


# --------------------------------------------------- sampling config (Ch. 6)
SAMPLING = {
    "facts": dict(temperature=0.2, top_p=0.9, max_tokens=400,
                  why="low temperature: the librarian mode, facts first"),
    "summary": dict(temperature=0.3, top_p=0.9, max_tokens=300,
                    why="stays faithful to the source text"),
    "code": dict(temperature=0.2, top_p=0.95, max_tokens=800,
                 why="deterministic code, fewer surprise syntax errors"),
    "brainstorm": dict(temperature=0.8, top_p=0.95, max_tokens=600,
                       why="high temperature: espresso mode, wild ideas"),
    "poetry": dict(temperature=0.9, top_p=1.0, max_tokens=300,
                   why="maximum chaos dial for creative writing"),
}


def recommend_sampling(task_kind: str) -> dict:
    return SAMPLING.get(task_kind, SAMPLING["summary"])


# ------------------------------------------------------- self-critique (Ch. 7)
CHECKS = [
    ("role", re.compile(r"\b(act as|you are|you'?re a|pretend)\b", re.I),
     "names a role/persona"),
    ("action", re.compile(r"\b(write|generate|create|list|explain|fix|"
                          r"summarise|summarize|draft)\b", re.I),
     "states a concrete action verb"),
    ("format", re.compile(r"\b(json|bullet|table|list of \d|haiku|"
                          r"\d+ words?|\d+ sentences?|format)\b", re.I),
     "forces an output format or length"),
    ("tone", re.compile(r"\b(tone|style|voice|sarcastic|formal|playful|"
                        r"professional)\b", re.I),
     "sets a tone or style"),
    ("constraint", re.compile(r"\b(do not|don'?t|never|avoid|no emojis?|"
                              r"must not|only)\b", re.I),
     "adds a guardrail / negative prompt"),
    ("steps", re.compile(r"\b(step[- ]by[- ]step|first,|then,|finally|"
                         r"1\.|break (this|it) (down|into))\b", re.I),
     "asks for step-by-step reasoning"),
    ("examples", re.compile(r"\b(example|like this|for instance|e\.g\.)\b",
                            re.I),
     "shows an example to imitate"),
]


def critique_prompt(prompt: str) -> dict:
    """Score a prompt 0-100 against the lesson checklist and list fixes."""
    hits = [name for name, rx, _ in CHECKS if rx.search(prompt)]
    score = round(100 * len(hits) / len(CHECKS))
    missing = [desc for name, _, desc in CHECKS if name not in hits]
    return {"score": score, "passed": hits, "missing": missing}


# ------------------------------------------------------------------- figures
def fig_create_completeness(path: str) -> None:
    vague = CreatePrompt(action="Write something cool.")
    full = generate_meta_prompt("blog", "why prompt engineering matters")
    labels = ["Context", "Role", "Examples", "Action", "Tone", "Experiment"]
    v = [1 if vague.slots()[k] else 0 for k in labels]
    f = [1 if full.slots()[k] else 0 for k in labels]
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar([i - 0.2 for i in x], v, 0.4, label="vague prompt (score 15)",
           color="#c0392b")
    ax.bar([i + 0.2 for i in x], f, 0.4,
           label="C.R.E.A.T.E. prompt (score 100)", color="#27ae60")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.25)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["missing", "present"])
    ax.set_title("C.R.E.A.T.E. completeness: vague prompt vs. built prompt")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_temperature_zones(path: str) -> None:
    temps = [0.0, 0.2, 0.3, 0.5, 0.7, 0.8, 0.9, 1.0]
    labels = ["facts\n0.2", "code\n0.2", "summary\n0.3", "balanced\n0.5",
              "creative\n0.7", "brainstorm\n0.8", "poetry\n0.9", "chaos\n1.0"]
    creativity = [t * 100 for t in temps]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(temps, creativity, marker="o", color="#2c3e50")
    ax.fill_between([0, 0.35], 0, 100, color="#27ae60", alpha=0.12)
    ax.fill_between([0.35, 0.65], 0, 100, color="#f39c12", alpha=0.12)
    ax.fill_between([0.65, 1.0], 0, 100, color="#c0392b", alpha=0.12)
    ax.text(0.17, 88, "FACT ZONE", ha="center", fontsize=10, color="#1e8449")
    ax.text(0.5, 88, "BALANCED", ha="center", fontsize=10, color="#935116")
    ax.text(0.83, 88, "CHAOS ZONE", ha="center", fontsize=10, color="#922b21")
    ax.set_xticks(temps)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_xlabel("temperature (the 'chaos dial', book Ch. 6)")
    ax.set_ylabel("creativity / unpredictability (%)")
    ax.set_title("Temperature: one dial, three zones")
    ax.set_xlim(0, 1.0)
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------- main
def main() -> int:
    print("== C.R.E.A.T.E. builder ==")
    vague = CreatePrompt(action="Write something cool.")
    print(f"vague prompt completeness: {vague.completeness()}/100")
    full = generate_meta_prompt("blog", "why prompt engineering matters")
    print(f"C.R.E.A.T.E. prompt completeness: {full.completeness()}/100")
    print()
    print(textwrap.indent(full.build(), "  "))
    print()

    print("== meta-prompt generator (Ch. 7) ==")
    for kind, topic in [("code", "convert cat years to human years"),
                        ("story", "a sentient Roomba")]:
        p = generate_meta_prompt(kind, topic)
        assert p.completeness() == 100, kind
        print(f"[{kind}] completeness {p.completeness()}/100 — "
              f"first line: {p.build().splitlines()[0]}")
    print()

    print("== sampling configs (Ch. 6) ==")
    for kind in ["facts", "code", "brainstorm", "poetry"]:
        cfg = recommend_sampling(kind)
        print(f"{kind:11s} temp={cfg['temperature']} top_p={cfg['top_p']} "
              f"max_tokens={cfg['max_tokens']}  ({cfg['why']})")
    print()

    print("== self-critique scorer (Ch. 7) ==")
    before = "Write something about exercise."
    after = ("Act as a pirate personal trainer. Write a 5-bullet workout "
             "plan for looting treasure. Tone: playful and motivating. "
             "Do not use jargon. Example: '10 squats to dig for gold.' "
             "First, list the warm-up, then the exercises step-by-step.")
    for label, text in [("before", before), ("after", after)]:
        r = critique_prompt(text)
        print(f"{label}: score {r['score']}/100; "
              f"missing: {', '.join(r['missing']) or 'nothing'}")
    assert critique_prompt(after)["score"] > critique_prompt(before)["score"]
    print()

    print("== prompt surgery: vague -> C.R.E.A.T.E. ==")
    surgery = CreatePrompt(
        context="A fitness blog for beginners who hate gyms.",
        role="a pirate personal trainer",
        examples=["10 squats to dig for gold",
                  "5 plank minutes to walk the plank"],
        action="write a 200-word workout plan for looting treasure",
        tone="playful, motivating, pirate slang",
        experiment="rewrite it as a strict navy drill sergeant",
    )
    assert surgery.completeness() == 100
    print(json.dumps(surgery.slots(), indent=2))
    print()

    fig_create_completeness(os.path.join(HERE, "fig1.png"))
    fig_temperature_zones(os.path.join(HERE, "fig2.png"))
    print("figures written: fig1.png, fig2.png")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
