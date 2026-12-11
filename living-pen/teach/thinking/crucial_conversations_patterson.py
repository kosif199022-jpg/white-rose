#!/usr/bin/env python3
"""Crucial Conversations — executable demo for the Living Pen lesson.

Builds 5 figures (conversation-model diagrams) from the book's models:
  1. The three conditions of a crucial conversation (Venn).
  2. The Pool of Shared Meaning: dialogue vs silence/violence.
  3. The Path to Action: see/hear -> story -> feel -> act.
  4. STATE my path (5 steps) + the safety loop.
  5. Move to action: 4 decision methods + the assignment checklist.

Run:  python3 crucial_conversations_patterson.py
Output: 5 PNG files in the same directory. Exit 0 on success.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
plt.rcParams.update({"font.size": 11, "axes.unicode_minus": False})

NAVY = "#1f3864"
TEAL = "#2e7d6b"
AMBER = "#b7791f"
RED = "#a83232"
GREY = "#5a5a5a"
LIGHT = "#eaf0f7"


def save(fig, name):
    path = os.path.join(HERE, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {name}  ({os.path.getsize(path)} bytes)")
    return path


def box(ax, x, y, w, h, text, fc, ec=NAVY, fs=11, bold=False, tc="black"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=fc, edgecolor=ec, linewidth=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, weight="bold" if bold else "normal", color=tc, wrap=True)


def arrow(ax, x1, y1, x2, y2, color=NAVY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=16, linewidth=1.6, color=color))


# ---------------------------------------------------------------- fig 1: definition
fig, ax = plt.subplots(figsize=(7.2, 5.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
ax.set_title("Crucial Conversation = 3 conditions at once", fontsize=13, weight="bold", color=NAVY)
for (cx, cy, col, label, dy) in [(4.0, 4.6, "#f4b183", "Opinions\nvary", 1.15),
                             (6.0, 4.6, "#9dc3e6", "Stakes\nare high", 1.15),
                             (5.0, 3.0, "#c5e0b4", "Emotions\nrun strong", -1.15)]:
    ax.add_patch(Circle((cx, cy), 1.9, facecolor=col, edgecolor=NAVY, alpha=0.75, linewidth=1.4))
    ax.text(cx, cy + dy, label, ha="center", va="center", fontsize=11, weight="bold")
ax.text(5.0, 4.15, "CRUCIAL", ha="center", va="center", fontsize=12, weight="bold", color=RED)
ax.text(5.0, 3.55, "conversation", ha="center", va="center", fontsize=11, color=RED)
ax.text(5.0, 0.75, "Miss one condition -> routine talk, not crucial.\n"
        "When all three meet, we are at our worst — unless we use dialogue.",
        ha="center", va="center", fontsize=10, color=GREY)
ax.text(5.0, 7.5, "What makes a conversation crucial?", ha="center", fontsize=11, color=GREY)
save(fig, "crucial_conversations_fig1_definition.png")

# ------------------------------------------------- fig 2: pool of shared meaning
fig, ax = plt.subplots(figsize=(8.0, 5.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
ax.set_title("The Pool of Shared Meaning — dialogue fills it, silence & violence drain it",
             fontsize=12, weight="bold", color=NAVY)
box(ax, 0.3, 4.6, 2.4, 1.4, "My pool\n(opinions, feelings,\ntheories, history)", "#fde9d9")
box(ax, 7.3, 4.6, 2.4, 1.4, "Your pool\n(opinions, feelings,\ntheories, history)", "#daeef3")
arrow(ax, 2.7, 5.3, 3.6, 5.3, TEAL)
arrow(ax, 7.3, 5.3, 6.4, 5.3, TEAL)
ax.add_patch(FancyBboxPatch((3.6, 3.4), 2.8, 2.4, boxstyle="round,pad=0.02,rounding_size=0.12",
                            facecolor="#d9ead3", edgecolor=TEAL, linewidth=1.8))
ax.text(5.0, 5.15, "SHARED POOL", ha="center", fontsize=12, weight="bold", color=TEAL)
ax.text(5.0, 4.45, "of meaning", ha="center", fontsize=11, color=TEAL)
ax.text(5.0, 3.75, "bigger pool = smarter\ndecisions + stronger\ncommitment", ha="center", fontsize=9.5, color=GREY)
box(ax, 0.3, 1.0, 4.3, 1.5, "SILENCE — withhold meaning\nmasking / avoiding / withdrawing", "#f2d7d5", ec=RED)
box(ax, 5.4, 1.0, 4.3, 1.5, "VIOLENCE — force meaning in\ncontrolling / labelling / attacking", "#f2d7d5", ec=RED)
ax.text(5.0, 0.55, "Both are driven by fear. Safety is what lets meaning flow.",
        ha="center", fontsize=10, color=GREY)
save(fig, "crucial_conversations_fig2_shared_pool.png")

# ------------------------------------------------- fig 3: path to action
fig, ax = plt.subplots(figsize=(8.8, 4.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis("off")
ax.set_title("The Path to Action — where feelings really come from", fontsize=13,
             weight="bold", color=NAVY)
steps = [("1. SEE / HEAR", "observable facts\n(what anyone\nwould see or hear)", "#daeef3"),
         ("2. TELL STORY", "motive + judgement\nwhy did they do it?\ngood or bad?", "#fff2cc"),
         ("3. FEEL", "emotion follows\nthe story, not\nthe facts", "#fde9d9"),
         ("4. ACT", "silence or violence\n— or dialogue,\nif you retrace", "#d9ead3")]
x = 0.15
for title, body, col in steps:
    box(ax, x, 2.2, 2.25, 2.2, body, col, fs=9, bold=False)
    ax.text(x + 1.125, 4.05, title, ha="center", fontsize=10.5, weight="bold", color=NAVY)
    if x < 7.0:
        arrow(ax, x + 2.28, 3.3, x + 2.40, 3.3)
    x += 2.42
ax.text(5.0, 1.55, "Retrace it backwards to regain control:  ACT -> FEEL -> STORY -> FACTS",
        ha="center", fontsize=11, weight="bold", color=TEAL)
ax.text(5.0, 0.95, "Clever stories justify bad behaviour:  VICTIM (not my fault)  •  "
        "VILLAIN (all your fault)  •  HELPLESS (nothing I can do)",
        ha="center", fontsize=9.5, color=GREY)
ax.text(5.0, 0.45, "Tell the rest of the story: my role? why would a decent person do that? what do I really want?",
        ha="center", fontsize=9.5, color=GREY)
save(fig, "crucial_conversations_fig3_path_to_action.png")

# ------------------------------------------------- fig 4: STATE + safety loop
fig, ax = plt.subplots(figsize=(8.0, 6.0))
ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off")
ax.set_title("STATE My Path — speak persuasively, not abrasively", fontsize=13,
             weight="bold", color=NAVY)
ax.text(5.0, 7.35, "First: Start with Heart + Learn to Look + Make It Safe", ha="center",
        fontsize=10.5, color=GREY)
rows = [("S", "Share your FACTS", "least controversial, most persuasive — start here", "#daeef3"),
        ("T", "Tell your STORY", "your conclusion, as a story — not as fact", "#fff2cc"),
        ("A", "Ask for others' PATHS", "invite their facts and stories — and mean it", "#d9ead3"),
        ("T", "Talk TENTATIVELY", "'in my opinion' — not 'the fact is'", "#fde9d9"),
        ("E", "Encourage TESTING", "invite disagreement: 'what am I missing?'", "#e2d9f3")]
y = 6.3
for letter, head, body, col in rows:
    ax.add_patch(Circle((1.0, y), 0.42, facecolor=NAVY, edgecolor=NAVY))
    ax.text(1.0, y, letter, ha="center", va="center", fontsize=13, weight="bold", color="white")
    box(ax, 1.7, y - 0.42, 8.0, 0.84, f"{head}\n{body}", col, fs=9.5)
    y -= 1.08
ax.add_patch(FancyBboxPatch((0.5, 0.35), 9.0, 0.75, boxstyle="round,pad=0.02,rounding_size=0.1",
                            facecolor="#f2d7d5", edgecolor=RED, linewidth=1.4))
ax.text(5.0, 0.72, "SAFETY LOOP:  if safety drops — step OUT, restore safety, step back IN.",
        ha="center", fontsize=9.5, weight="bold", color=RED)
save(fig, "crucial_conversations_fig4_state.png")

# ------------------------------------------------- fig 5: move to action
fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.8))
ax = axes[0]
methods = ["Command", "Consult", "Vote", "Consensus"]
involvement = [1, 2, 3, 4]
efficiency = [4, 3, 2, 1]
ax.barh(methods, involvement, color=TEAL, edgecolor=NAVY, height=0.55)
ax.set_xlabel("involvement / commitment  →")
ax.set_title("Decide how to decide\n(4 methods)", fontsize=11, weight="bold", color=NAVY)
ax.set_xlim(0, 4.6)
for i, v in enumerate(involvement):
    ax.text(v + 0.08, i, ["lowest", "low", "higher", "highest"][i], va="center", fontsize=9)
ax.invert_yaxis()
ax2 = axes[1]
ax2.axis("off")
ax2.set_title("Finish clearly — every decision needs:", fontsize=11, weight="bold", color=NAVY)
items = [("WHO?", "one named person per task — no 'we'", 1),
         ("DOES WHAT?", "exact deliverable, spelled out up front", 1),
         ("BY WHEN?", "a real deadline — 'goals without deadlines\nare only directions'", 2),
         ("FOLLOW-UP?", "how + when you check — then document", 1)]
y = 0.95
for head, body, nlines in items:
    ax2.text(0.02, y, head, fontsize=11, weight="bold", color=NAVY,
             transform=ax2.transAxes, va="top")
    ax2.text(0.06, y - 0.065, body, fontsize=10, color=GREY,
             transform=ax2.transAxes, va="top", linespacing=1.4)
    y -= 0.065 + 0.052 * nlines + 0.055
fig.suptitle("Move to Action — dialogue is not decision making", fontsize=13,
             weight="bold", color=NAVY)
fig.tight_layout(rect=[0, 0, 1, 0.92])
save(fig, "crucial_conversations_fig5_move_to_action.png")

print("All 5 figures written.")
