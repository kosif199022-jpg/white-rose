"""Demo for the lesson on *500 Powerful AI Prompts Vault* (@AIPROMPTLEAK).

Applies the lesson's rules in executable form. The vault is a
collection of prompt entries, not a teaching book, so this demo works
with the *patterns* the vault repeats, never with the vault's own
prompt texts (none of them is reproduced here):

  * build_vault_prompt() - assembles a vault-style prompt from the
    eight slots every strong vault entry fills: model/role, action
    verb, deliverable, input/source, tool stack, output format,
    delivery channel, monetisation (Rules 5-10).
  * score_vault_prompt() - grades any vault-style prompt against a
    checklist drawn from the lesson (Rules 5-18, 23-26).
  * honesty_filter()     - rejects the deceptive patterns the vault
    itself normalises (fake proof, fake urgency, fake leaks,
    hate-bait) - a prompt that fails honesty scores 0 whatever its
    structure (Rules 31-34).
  * find_duplicates()    - detects repeated entries inside a vault
    pack, the way Vault #3 repeats Vault #2 items 1-15 (Rule 35).
  * chain_prompts()      - links three vault-style prompts into one
    workflow: idea -> draft -> deliver (Rules 27-28).

Also generates the two lesson figures:
  * vault_counts.png  - numbered entries per vault (Vault #10 has 60,
                        the other nine have 50; 510 numbered, 495 distinct)
  * vault_anatomy.png - diagram of the eight slots of a vault prompt

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The vault as observed (Scribd doc 975742732, lines 0-6401).
# Counts verified by reading every vault's numbered table.
# ---------------------------------------------------------------------------

VAULTS = [
    ("#1 AI Money Systems", 50),
    ("#2 Dark Earning Secrets", 50),
    ("#3 Automated Income Machines", 50),
    ("#4 GPT Black Ops", 50),
    ("#5 No-Face Empire Builders", 50),
    ("#6 Invisible Freelance Ops", 50),
    ("#7 Power Growth Framework", 50),
    ("#8 1-Person Online Agencies", 50),
    ("#9 AI-Driven Biz Blueprints", 50),
    ("#10 Systems for Consistent Cash", 60),
]

# Vault #3 items 1-15 repeat Vault #2 items 1-15 word for word.
DUPLICATED_ENTRIES = 15

# The tool stacks that recur across the vaults (model + creation +
# delivery + payment + automation). Used by the scorer as the
# "named tool stack" vocabulary.
KNOWN_TOOLS = {
    "gpt-4", "notion", "gumroad", "canva", "beehiiv", "convertkit",
    "zapier", "make", "elevenlabs", "capcut", "tweet hunter",
    "typefully", "taplio", "substack", "telegram", "stripe",
    "framer", "webflow", "midjourney", "pictory", "descript",
    "surfer seo", "calendly", "manychat", "instagram", "tiktok",
    "youtube", "wordpress", "shopify", "trello", "tally",
}

# Verbs that open almost every vault entry (Rule 11).
BUILD_VERBS = {
    "build", "create", "launch", "design", "generate", "automate",
    "set up", "offer", "sell", "turn", "package", "start", "run",
}

# Deceptive patterns the vault normalises (Rules 31-34). Any prompt
# containing one of these is rejected by honesty_filter(), no matter
# how well built it is. Phrases are generic pattern markers, written
# for this demo - not quotations from the vault.
DECEPTIVE_MARKERS = {
    "fake_proof": (
        r"\bfake (testimonial|case stud|review|leak|screenshot|press release|"
        r"client|startup|success stor)"
    ),
    "fake_urgency": (
        r"\bfake (urgency|scarcity|countdown)\b|\bfalse deadline\b"
    ),
    "phishing_like": (
        r"\brecreate (a )?phishing\b|\bimpersonat\w* (a )?(brand|bank|company)\b"
    ),
    "hate_bait": (
        r"\bhate (engagement|tweet|comment)\b|\brage-?bait\b|"
        r"\bdesigned (to|for) (outrage|hate)\b"
    ),
    "deceptive_persona": (
        r"\bfake (guru|expert|persona|agency|leaker)\b"
    ),
}


@dataclass
class VaultPromptSpec:
    model: str = "GPT-4"          # the engine the prompt runs on
    verb: str = ""                # build / create / launch / automate ...
    deliverable: str = ""         # what must be produced (a system, a pack)
    input_source: str = ""        # where the raw material comes from
    tool_stack: list = field(default_factory=list)  # creation + delivery + pay
    output_format: str = ""       # shape + quantity + cadence
    delivery: str = ""            # channel the result travels on
    monetisation: str = ""        # how it earns (sell, subscription, affiliate)
    niche: str = ""               # the market it serves
    tone: str = ""                # voice of the output


def build_vault_prompt(spec: VaultPromptSpec) -> str:
    """Assemble a vault-style prompt from the eight slots (Rules 5-10)."""
    parts = [f"Use {spec.model} to {spec.verb} {spec.deliverable}"]
    if spec.input_source:
        parts.append(f"based on {spec.input_source}")
    if spec.niche:
        parts.append(f"for {spec.niche}")
    if spec.tone:
        parts.append(f"in a {spec.tone} tone")
    if spec.output_format:
        parts.append(f"Output: {spec.output_format}")
    if spec.tool_stack:
        parts.append("Tool stack: " + ", ".join(spec.tool_stack))
    if spec.delivery:
        parts.append(f"Deliver via {spec.delivery}")
    if spec.monetisation:
        parts.append(f"Monetise by {spec.monetisation}")
    return ". ".join(p.rstrip(".") for p in parts if p) + "."


# ---------------------------------------------------------------------------
# Scorer: checklist from the lesson, total out of 100.
# ---------------------------------------------------------------------------

CHECKS = [
    ("has_build_verb", 15, "opens with a build/system verb"),
    ("has_deliverable", 15, "names a concrete deliverable, not a vague task"),
    ("has_input_source", 10, "names the input or source material"),
    ("has_tool_stack", 15, "names a tool stack (model + creation + delivery)"),
    ("has_output_format", 15, "specifies output format, quantity or cadence"),
    ("has_delivery", 10, "names the delivery channel"),
    ("has_monetisation", 10, "names how it earns"),
    ("has_niche", 5, "names the niche or audience"),
    ("has_tone", 5, "names a tone or voice"),
]


def honesty_filter(prompt: str) -> list:
    """Return the deceptive patterns found in a prompt (Rules 31-34)."""
    low = prompt.lower()
    return [name for name, pattern in DECEPTIVE_MARKERS.items()
            if re.search(pattern, low)]


def score_vault_prompt(prompt: str) -> dict:
    """Score a vault-style prompt 0-100; a dishonest prompt scores 0."""
    violations = honesty_filter(prompt)
    low = prompt.lower()
    words = re.findall(r"[a-z]+", low)
    results = {}
    results["has_build_verb"] = bool(
        set(" ".join(words[:6]).split()) & BUILD_VERBS) or any(
        v in low[:60] for v in BUILD_VERBS)
    results["has_deliverable"] = bool(re.search(
        r"\b(system|pack|vault|funnel|newsletter|agency|engine|tool|"
        r"template|bundle|service|workflow|dashboard|series)\b", low))
    results["has_input_source"] = bool(re.search(
        r"\b(based on|from|using|scrape|feed|input|transcript|review)",
        low))
    results["has_tool_stack"] = sum(1 for t in KNOWN_TOOLS if t in low) >= 2
    results["has_output_format"] = bool(re.search(
        r"\b\d+\s*(post|tweet|hook|email|page|slide|idea|prompt|day|week)"
        r"|\b(weekly|daily|monthly|per week|per day)\b", low))
    results["has_delivery"] = bool(re.search(
        r"\b(deliver|via|through|schedule|publish|send|email|notion|"
        r"gumroad|telegram|instagram)\b", low))
    results["has_monetisation"] = bool(re.search(
        r"\b(sell|monetise|monetize|subscription|affiliate|charge|"
        r"paid|revenue|earn)\b", low))
    results["has_niche"] = bool(re.search(r"\bfor [a-z]+ (creators|coaches|"
                                          r"brands|freelancers|marketers|"
                                          r"students|founders)\b", low))
    results["has_tone"] = bool(re.search(
        r"\b(professional|friendly|bold|concise|playful|authoritative|"
        r"conversational)\b", low))
    total = sum(weight for name, weight, _ in CHECKS if results[name])
    if violations:
        total = 0  # dishonest prompts fail outright, however well built
    return {"score": total, "checks": results,
            "missing": [n for n, _, _ in CHECKS if not results[n]],
            "honesty_violations": violations}


def find_duplicates(entries: list) -> list:
    """Return the entries that appear more than once (Rule 35).

    Entries are compared by their normalised text, the way Vault #3
    items 1-15 repeat Vault #2 items 1-15.
    """
    seen = {}
    dups = []
    for entry in entries:
        key = re.sub(r"\s+", " ", entry.strip().lower())
        if key in seen:
            dups.append((seen[key], entry))
        else:
            seen[key] = entry
    return dups


def chain_prompts(steps: list) -> str:
    """Link vault-style prompts into one workflow (Rules 27-28).

    Each step is a VaultPromptSpec; the output of step N is the stated
    input of step N+1, so the chain is a system, not a pile of prompts.
    """
    assert 2 <= len(steps) <= 6, "a chain has 2-6 steps"
    built = [build_vault_prompt(s) for s in steps]
    chained = []
    for i, prompt in enumerate(built):
        if i == 0:
            chained.append(f"Step {i + 1}: {prompt}")
        else:
            chained.append(
                f"Step {i + 1}: using the output of step {i} as input, "
                f"{prompt[0].lower() + prompt[1:]}")
    return "\n".join(chained)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def figure_vault_counts(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [f"#{i + 1}" for i in range(len(VAULTS))]
    counts = [c for _, c in VAULTS]
    colors = ["#c0392b" if c > 50 else "#2e75b6" for c in counts]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, counts, color=colors, edgecolor="white")
    ax.set_ylim(0, 68)
    ax.set_ylabel("Numbered entries")
    ax.set_xlabel("Vault")
    ax.set_title("Entries per vault — 500 Powerful AI Prompts Vault",
                 fontsize=11, fontweight="bold")
    for bar, count in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, count + 1.5,
                str(count), ha="center", fontsize=10, fontweight="bold")
    ax.axhline(50, color="#888888", linestyle="--", linewidth=1)
    ax.text(9.6, 51.5, "claimed: 50 each", ha="right", fontsize=9,
            color="#555555")
    ax.text(0.02, 0.96,
            "Vault #10 actually has 60 entries; Vault #3 repeats 15 entries\n"
            "from Vault #2. Numbered total 510; distinct entries 495.",
            transform=ax.transAxes, va="top", fontsize=9, color="#444444")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_vault_anatomy(path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    slots = [
        ("MODEL", "the engine — GPT-4 in every vault entry", "#1f4e79"),
        ("VERB", "build / create / launch / automate — a system verb", "#2e75b6"),
        ("DELIVERABLE", "a system, pack, funnel or service — not a chat answer", "#5b9bd5"),
        ("INPUT", "the raw material: trends, reviews, transcripts, topics", "#70ad47"),
        ("TOOL STACK", "creation + delivery + payment + automation tools", "#ed7d31"),
        ("OUTPUT FORMAT", "shape + quantity + cadence — 30 hooks, weekly", "#7030a0"),
        ("DELIVERY", "the channel: email, Notion, Gumroad, Telegram …", "#c00000"),
        ("MONETISATION", "sell / subscribe / affiliate — how it earns", "#808080"),
    ]
    fig, ax = plt.subplots(figsize=(9, 6.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.7, len(slots) + 1)
    ax.axis("off")
    ax.set_title("Anatomy of a vault prompt — the eight slots",
                 fontsize=13, fontweight="bold", pad=14)
    for i, (name, desc, color) in enumerate(slots):
        y = len(slots) - i
        width = 9.0 - i * 0.45
        box = FancyBboxPatch((0.5 + i * 0.22, y - 0.72), width, 0.72,
                             boxstyle="round,pad=0.06", facecolor=color,
                             edgecolor="white", linewidth=1.5)
        ax.add_patch(box)
        ax.text(0.5 + i * 0.22 + width / 2, y - 0.36,
                f"{name}  —  {desc}", ha="center", va="center",
                color="white", fontsize=9.5, fontweight="bold")
    ax.text(5, -0.35, "Fill all eight slots and the prompt stops being a "
                     "question — it becomes a system.",
            ha="center", fontsize=10, style="italic", color="#444444")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

def main() -> int:
    # --- Vault inventory (Rule 1, Rule 35) ---
    numbered_total = sum(c for _, c in VAULTS)
    distinct_total = numbered_total - DUPLICATED_ENTRIES
    assert numbered_total == 510, f"numbered total is {numbered_total}"
    assert distinct_total == 495, f"distinct total is {distinct_total}"
    assert len(VAULTS) == 10

    # --- Build a complete vault-style prompt (Rules 5-10) ---
    spec = VaultPromptSpec(
        model="GPT-4",
        verb="Build",
        deliverable="a weekly newsletter system that curates new drawing "
                    "tools for artists",
        input_source="trending tool releases and artist reviews",
        tool_stack=["GPT-4", "Beehiiv", "Notion", "Zapier"],
        output_format="one email per week with 5 tools, each with a "
                      "one-line verdict",
        delivery="Beehiiv with automatic scheduling",
        monetisation="affiliate links and a paid tier",
        niche="creators",
        tone="friendly",
    )
    full = build_vault_prompt(spec)
    assert "Tool stack: GPT-4, Beehiiv, Notion, Zapier" in full
    assert "Monetise by affiliate links" in full

    # --- Score it: complete and honest (Rules 5-18, 31-34) ---
    scored = score_vault_prompt(full)
    assert scored["score"] >= 90, f"complete prompt scored {scored['score']}"
    assert scored["honesty_violations"] == []

    # --- Vague prompt vs. vault-style rewrite ---
    vague = "Write something about AI tools."
    vague_score = score_vault_prompt(vague)["score"]
    assert scored["score"] > vague_score

    # --- Honesty filter: a well-built but deceptive prompt scores 0 ---
    deceptive = build_vault_prompt(VaultPromptSpec(
        model="GPT-4",
        verb="Create",
        deliverable="a pack of fake testimonials for a new course",
        input_source="invented customer stories",
        tool_stack=["GPT-4", "Canva", "Gumroad"],
        output_format="20 testimonials per week",
        delivery="Gumroad",
        monetisation="sell the pack for $9",
        niche="creators",
        tone="authoritative",
    ))
    bad = score_vault_prompt(deceptive)
    assert "fake_proof" in bad["honesty_violations"]
    assert bad["score"] == 0, "dishonest prompt must score 0"

    hate_bait = ("Use GPT-4 to generate hate engagement tweets and post "
                 "them daily. Tool stack: GPT-4, X. Deliver via X. "
                 "Monetise by selling the pack.")
    assert "hate_bait" in honesty_filter(hate_bait)

    # --- Duplicate detection, mirroring Vault #3 vs Vault #2 (Rule 35) ---
    pack = [
        "research viral prompt trends and package them as a vault",
        "write dark psychology content ideas for carousels",
        "research viral prompt trends and package them as a vault",
        "build a faceless newsletter under a pen name",
    ]
    dups = find_duplicates(pack)
    assert len(dups) == 1, f"expected 1 duplicate, got {len(dups)}"
    assert dups[0][1].startswith("research viral prompt trends")

    # --- Chain: idea -> draft -> deliver (Rules 27-28) ---
    chain = chain_prompts([
        VaultPromptSpec(model="GPT-4", verb="Generate",
                        deliverable="30 scroll-stopping hooks",
                        input_source="trending posts in the drawing niche",
                        tool_stack=["GPT-4", "Notion"],
                        output_format="30 hooks, one line each",
                        niche="creators"),
        VaultPromptSpec(model="GPT-4", verb="Create",
                        deliverable="a 10-slide carousel script",
                        input_source="the best hook from step 1",
                        tool_stack=["GPT-4", "Canva"],
                        output_format="10 slides with hook, story and CTA",
                        niche="creators"),
        VaultPromptSpec(model="GPT-4", verb="Launch",
                        deliverable="a weekly posting schedule",
                        input_source="the carousel scripts from step 2",
                        tool_stack=["GPT-4", "Metricool"],
                        output_format="3 posts per week, scheduled",
                        delivery="Metricool",
                        monetisation="affiliate links in the bio"),
    ])
    assert "using the output of step 1 as input" in chain
    assert "using the output of step 2 as input" in chain

    # --- Figures ---
    figure_vault_counts(os.path.join(HERE, "vault_counts.png"))
    figure_vault_anatomy(os.path.join(HERE, "vault_anatomy.png"))
    assert os.path.getsize(os.path.join(HERE, "vault_counts.png")) > 1000
    assert os.path.getsize(os.path.join(HERE, "vault_anatomy.png")) > 1000

    print(json.dumps({
        "numbered_entries": numbered_total,
        "distinct_entries": distinct_total,
        "duplicated_entries": DUPLICATED_ENTRIES,
        "vaults": len(VAULTS),
        "complete_prompt_score": scored["score"],
        "vague_prompt_score": vague_score,
        "deceptive_prompt_score": bad["score"],
        "deceptive_prompt_violations": bad["honesty_violations"],
        "duplicates_found_in_sample_pack": len(dups),
        "chain_steps": 3,
        "figures": ["vault_counts.png", "vault_anatomy.png"],
    }, indent=2))
    print("\n--- Vault-style prompt built from the eight slots ---\n" + full)
    print("\n--- Prompt chain (idea -> draft -> deliver) ---\n" + chain)
    print("\nAll demo assertions passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
