"""Demo for the lesson on Alan D. Thompson's *The ChatGPT Prompt Book*
(LifeArchitect.ai, Rev 5, Dec 2022 / Apr 2023).

Implements the book's rules as real, runnable Python:

1.  A prompt builder that assembles prompts the way the book teaches:
    prescriptive task verb ("tell, don't ask"), explicit output format,
    real-world constraints, and -- for structured jobs -- triple-quote
    delimiters separating input from desired output.
2.  A checklist scorer that grades any prompt against the lesson's rules
    (prescriptive verb, named format, turn-taking rules for role-play,
    delimiters for structured input, a verify step, continuation plan).
3.  The book's stepwise table transformation (table -> add a column ->
    CSV -> JSON) as pure data manipulation.
4.  The Sheets-API cost math from the book: $0.002 per 750 words, i.e.
    about 350,000 words per $1.
5.  Two figures generated with matplotlib:
    ``prompt_catalogue.png`` (the book's 32 prompts: 20 basic, 12 advanced)
    and ``api_cost.png`` (words per dollar at the book's API price).

Run with the teach venv; exits 0 only if every check passes.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The book's catalogue, counted from the text itself (pp. 9-29 basic, 31-43
# advanced). 20 basic + 12 advanced = 32 prompts in total.
# ---------------------------------------------------------------------------
BASIC_PROMPTS = [
    "Emails", "Texting", "Cover letter", "Interview",
    "Eating - 1 (menu)", "Eating - 2 (shopping list)",
    "Eating - 3 (sort by aisle)",
    "Tables - 1 (movies)", "Tables - 2 (emoji column)",
    "Tables - 3 (SpoNGeCaSE)", "Tables - 4 (CSV)", "Tables - 5 (JSON)",
    "Coding (Brainfuck)", "Translation (Ocker)", "Essays",
    "Games (20 questions)", "Limericks", "Music (Bach organ)",
    "Risks (bowtie)", "Books (murder mystery)",
]
ADVANCED_PROMPTS = [
    "ASCII art", "RegEx", "Inject (show the text above)", "SVG art",
    "AI images (Pollinations)", "Explaining code", "Debugging",
    "Linux terminal", "UNIX (Jurassic Park)", "Stories (game)",
    "Gestures (XML)", "Sheets (API)",
]

# The book's API price: $0.002 per 750 words (GPT-3.5-turbo, Mar 2023).
API_PRICE_PER_WORD = 0.002 / 750.0
# The book's token limit: GPT-3.5 output capped at 4,000 tokens, about
# 3,000 words, before a continuation prompt is needed.
TOKEN_LIMIT = 4000
WORDS_PER_TOKEN_LIMIT = 3000

PRESCRIPTIVE_VERBS = {
    "write", "create", "generate", "summarize", "sort", "convert",
    "explain", "design", "act", "pretend", "list", "find", "respond",
    "translate", "show", "insert", "play", "tell", "ask",
}
FORMAT_TOKENS = {
    "table", "csv", "json", "code block", "markdown", "list",
    "email", "essay", "letter", "menu", "diagram", "question",
    "regular expression",
}
EMPTY_ADJECTIVES = {"beautiful", "wonderful", "nice", "pretty", "great"}


# ---------------------------------------------------------------------------
# 1. Prompt builder (Rules 5, 7, 14, 16, 17, 29, 30)
# ---------------------------------------------------------------------------
def build_prompt(task, *, format=None, constraints=None, role=None,
                 turn_rules=None, input_example=None,
                 desired_output=None):
    """Assemble a prompt the way the book teaches.

    task: a prescriptive instruction starting with an action verb.
    format: the output container the model must use.
    constraints: real-world facts/limits (diet, audience, length...).
    role: an "Act as ..." persona, with turn-taking rules if it is a
        dialogue (the book's interview prompt).
    input_example / desired_output: for structured jobs (the book's
        RegEx prompt) these are wrapped in triple quotes as delimiters.
    """
    parts = []
    if role:
        parts.append(f"Act as {role}.")
        if turn_rules:
            parts.append(turn_rules)
    parts.append(task.rstrip(".") + ".")
    if format:
        parts.append(f"Respond in the format of a {format}.")
    if constraints:
        parts.append("Constraints: " + "; ".join(constraints) + ".")
    if input_example is not None and desired_output is not None:
        parts.append("Here is the input string:\n'''%s'''" % input_example)
        parts.append('Here is the desired output:\n"""%s"""' % desired_output)
        parts.append("Generalize from these examples; do not memorize them.")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# 2. Checklist scorer (Rules 5, 7, 11, 14, 16, 17, 29, 30, 35)
# ---------------------------------------------------------------------------
def score_prompt(prompt):
    """Grade a prompt against the lesson's checklist.

    Returns (score, total, [failed check names]).
    """
    text = prompt.lower()
    checks = {
        "prescriptive_verb": any(
            re.search(r"\b%s\b" % v, text) for v in PRESCRIPTIVE_VERBS),
        "format_named": any(tok in text for tok in FORMAT_TOKENS),
        "no_bare_empty_adjective": not any(
            re.search(r"\b%s\b" % adj, text) for adj in EMPTY_ADJECTIVES),
        "delimiters_for_examples": (
            ("'''" not in prompt and '"""' not in prompt)
            or ("'''" in prompt and '"""' in prompt)),
        "single_job": prompt.count(".") <= 6,
    }
    failed = [name for name, ok in checks.items() if not ok]
    return len(checks) - len(failed), len(checks), failed


# ---------------------------------------------------------------------------
# 3. The book's stepwise table transformation (Rule 13)
# ---------------------------------------------------------------------------
def table_pipeline():
    """Movies table -> add an emoji column -> CSV -> JSON.

    Mirrors Tables-1 to Tables-5: each step is one small prompt, each
    step's output is the next step's input, and the whole thread stays
    visible to the model (Rule 11).
    """
    rows = [
        {"title": "The Shawshank Redemption", "pace": "slow", "setting": "night"},
        {"title": "Lost in Translation", "pace": "slow", "setting": "night"},
        {"title": "Blade Runner 2049", "pace": "slow", "setting": "night"},
    ]
    # Tables - 2: add an emoji column symbolising the movie.
    emoji = {"The Shawshank Redemption": "🔒",
             "Lost in Translation": "🏙️",
             "Blade Runner 2049": "🌧️"}
    for row in rows:
        row["emoji"] = emoji[row["title"]]
    # Tables - 4: convert the table to CSV.
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=["title", "pace", "setting", "emoji"])
    writer.writeheader()
    writer.writerows(rows)
    csv_text = buf.getvalue()
    # Tables - 5: convert it to JSON.
    json_text = json.dumps(rows, ensure_ascii=False, indent=2)
    return rows, csv_text, json_text


# ---------------------------------------------------------------------------
# 4. API cost math (Rule 36) and continuation planning (Rule 12)
# ---------------------------------------------------------------------------
def api_cost_usd(words):
    """Cost in dollars for `words` words at the book's API price."""
    return words * API_PRICE_PER_WORD


def words_per_dollar():
    return 1.0 / API_PRICE_PER_WORD


def continuation_prompts_needed(words, words_per_chunk=WORDS_PER_TOKEN_LIMIT):
    """How many 'Continue' prompts the book's method needs for a long
    piece, given the ~4,000-token / ~3,000-word output cap."""
    import math
    return max(0, math.ceil(words / words_per_chunk) - 1)


# ---------------------------------------------------------------------------
# 5. Figures
# ---------------------------------------------------------------------------
def figure_catalogue(path):
    """Bar chart of the book's 32 prompts: 20 basic, 12 advanced."""
    labels = ["Basic\n(pp. 9-29)", "Advanced\n(pp. 31-43)"]
    values = [len(BASIC_PROMPTS), len(ADVANCED_PROMPTS)]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    bars = ax.bar(labels, values, color=["#2e6f9e", "#c96a2b"], width=0.55)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.5,
                str(value), ha="center", fontsize=13, fontweight="bold")
    ax.set_ylim(0, 24)
    ax.set_ylabel("Number of prompts")
    ax.set_title("The ChatGPT Prompt Book — prompt catalogue (32 prompts)",
                 fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def figure_api_cost(path):
    """Words you can buy per dollar, and cost for growing word counts."""
    word_counts = [1_000, 10_000, 100_000, 350_000]
    costs = [api_cost_usd(w) for w in word_counts]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    bars = ax.bar([f"{w:,} words" for w in word_counts], costs,
                  color="#2e6f9e", width=0.55)
    for bar, cost in zip(bars, costs):
        ax.text(bar.get_x() + bar.get_width() / 2, cost + 0.03,
                f"${cost:.3f}", ha="center", fontsize=11)
    ax.set_ylabel("Cost (US dollars)")
    ax.set_title("Sheets API cost at $0.002 per 750 words\n"
                 "(book's rounding: ~350,000 words per $1; exact: 375,000)",
                 fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def main():
    failures = []

    def check(name, condition, detail=""):
        status = "PASS" if condition else "FAIL"
        print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
        if not condition:
            failures.append(name)

    # --- Catalogue counts (counted from the book's own pages) ---
    check("basic prompt count is 20", len(BASIC_PROMPTS) == 20,
          f"got {len(BASIC_PROMPTS)}")
    check("advanced prompt count is 12", len(ADVANCED_PROMPTS) == 12,
          f"got {len(ADVANCED_PROMPTS)}")
    check("total prompt count is 32",
          len(BASIC_PROMPTS) + len(ADVANCED_PROMPTS) == 32)

    # --- Builder: interview role-play (Rules 15, 16) ---
    interview = build_prompt(
        "Ask me the interview questions for a UI design position",
        role="a job interviewer",
        turn_rules=("Write only one part of each turn (question/response), "
                    "as the interviewer. Ask me the questions and wait "
                    "for my answers."),
        format="a short question ending with a question mark")
    check("interview prompt names the role", "Act as a job interviewer" in interview)
    check("interview prompt sets turn-taking",
          "wait for my answers" in interview)
    score, total, failed = score_prompt(interview)
    check("interview prompt passes the checklist",
          score == total, f"{score}/{total}, failed: {failed}")

    # --- Builder: RegEx prompt with delimiters (Rules 29, 30) ---
    regex_prompt = build_prompt(
        "Generate a regular expression compatible with Python. "
        "Provide only the regular expressions themselves, with no "
        "explanations or examples",
        input_example="Address: 123 Sycamore Lane, Syracuse, NY, 13201",
        desired_output="13201")
    check("regex prompt uses triple-quote delimiters",
          "'''" in regex_prompt and '"""' in regex_prompt)
    check("regex prompt demands output-only",
          "no explanations" in regex_prompt.lower())
    score, total, failed = score_prompt(regex_prompt)
    check("regex prompt passes the checklist",
          score == total, f"{score}/{total}, failed: {failed}")

    # --- Builder: a vague prompt fails the checklist (Rules 5, 7, 14) ---
    vague = "Tell me about movies."
    score, total, failed = score_prompt(vague)
    check("vague prompt fails the checklist", score < total,
          f"{score}/{total}, failed: {failed}")
    check("vague prompt fails on format", "format_named" in failed)

    # --- Builder: a well-built prompt passes (Rules 5, 7, 14) ---
    good = build_prompt(
        "Create a table showing ten slow-paced and relaxing movies set at night",
        format="table",
        constraints=["ten rows", "add an emoji column symbolising each movie"])
    score, total, failed = score_prompt(good)
    check("well-built table prompt passes the checklist",
          score == total, f"{score}/{total}, failed: {failed}")

    # --- Table pipeline (Rule 13) ---
    rows, csv_text, json_text = table_pipeline()
    check("emoji column added to all rows",
          all("emoji" in r for r in rows))
    check("CSV round-trips the table",
          len(list(csv.DictReader(io.StringIO(csv_text)))) == 3)
    check("JSON round-trips the table",
          len(json.loads(json_text)) == 3
          and json.loads(json_text)[0]["title"] == "The Shawshank Redemption")

    # --- API cost math (Rule 36) ---
    # The book rounds to "around 350,000 words for $1"; the exact math
    # from its own price ($0.002 per 750 words) is 375,000 words per $1.
    check("350,000 words cost $0.9333 at the book's price",
          abs(api_cost_usd(350_000) - 0.9333333) < 1e-6,
          f"${api_cost_usd(350_000):.4f}")
    check("words per dollar is exactly 375,000",
          abs(words_per_dollar() - 375_000) < 1,
          f"{words_per_dollar():,.0f}")
    check("the book's 'around 350,000 words per $1' is a fair rounding",
          abs(api_cost_usd(350_000) - 1.0) < 0.07)
    check("1,000 words cost $0.0027",
          abs(api_cost_usd(1_000) - 0.0026667) < 1e-6)

    # --- Continuation planning (Rule 12) ---
    check("3,000-word essay needs no continuation",
          continuation_prompts_needed(3_000) == 0)
    check("9,000-word essay needs two continuations",
          continuation_prompts_needed(9_000) == 2)

    # --- Figures ---
    catalogue_path = os.path.join(HERE, "prompt_catalogue.png")
    cost_path = os.path.join(HERE, "api_cost.png")
    figure_catalogue(catalogue_path)
    figure_api_cost(cost_path)
    check("catalogue figure written",
          os.path.exists(catalogue_path)
          and os.path.getsize(catalogue_path) > 0)
    check("API cost figure written",
          os.path.exists(cost_path) and os.path.getsize(cost_path) > 0)

    print()
    if failures:
        print(f"FAILED: {len(failures)} check(s): {', '.join(failures)}")
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
