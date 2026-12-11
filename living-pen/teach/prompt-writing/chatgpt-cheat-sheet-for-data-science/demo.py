"""Demo for the lesson on DataCamp's "ChatGPT Cheat Sheet for Data Science".

Implements the lesson's rules as real, runnable Python:

* builds data-science prompts from the cheat sheet's template families
  (debugging, explanation, optimisation, NL->SQL, visualisation,
  machine learning, time series, NLP, conceptual/career);
* scores any prompt against the sheet's five-tip "Guide for Great
  Prompts" checklist, plus the fact-check rule from its Limitations
  section;
* generates the lesson's two figures with matplotlib.

Every check in main() must pass; the script exits 0 only then.

Run: ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
"""

from __future__ import annotations

import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The sheet's template families, counted from the rendered text (see the
# lesson's Honesty Note: the sheet itself claims "60 prompts"; counting
# every rendered template, Python and R variants included, gives 66).
# ---------------------------------------------------------------------------
TEMPLATE_COUNTS = {
    "General coding": 17,       # debug/explain/optimise/simplify x3 langs,
                                 # translate x2, compare speeds, unit tests x2
    "Data analysis": 20,        # SQL 5, Python 7, R 8
    "Data visualisation": 8,    # ggplot2 4, matplotlib 4
    "Machine learning": 7,      # feature eng, train, tune, SHAP x2 langs
    "Time series": 6,           # frequency, forecast, Dickey-Fuller x2 langs
    "NLP": 4,                   # sentiment, regex, dataset gen, translation
    "Conceptual / career": 4,   # explain concept, summarise paper,
                                 # portfolio, tutorials
}


def build_debug_prompt(language, code, error, problem):
    """Rule 7: role + code + error + problem statement."""
    return (
        f"I want you to be a {language} programmer, here is a piece of "
        f"{language} code containing {problem} - {code} - I am getting "
        f"the following error {error}. What is the reason for the bug?"
    )


def build_explain_prompt(language, function_code):
    """Rule 8: role as explainer + function + explanation AND example."""
    return (
        f"I want you to act as a code explainer in {language}. I don't "
        f"understand this function. Can you please explain what it does, "
        f"and provide an example? {function_code}"
    )


def build_optimise_prompt(language, code, quality):
    """Rule 9: name the quality goal (one of the sheet's words)."""
    allowed = {"more Pythonic", "cleaner", "more efficient",
               "run faster", "more readable"}
    assert quality in allowed, f"unknown quality goal: {quality!r}"
    return (
        f"I want you to act as a code optimizer in {language}. Can you "
        f"make the code {quality}? {code}"
    )


def build_nl2sql_prompt(db_version, tables, columns, requirement):
    """Rule 15: database version + tables + columns, then the requirement."""
    return (
        f"I want you to act as a data scientist. I am running {db_version}. "
        f"I have the tables {tables} which are {columns}. Can you please "
        f"write a query that finds {requirement}?"
    )


def build_viz_prompt(language, library, dataframe, columns, chart, variables):
    """Rule 20: dataframe + columns + chart type + relationship."""
    return (
        f"I want you to act as a data scientist coding in {language}. "
        f"Given a dataframe {dataframe} containing the columns {columns}, "
        f"use {library} to plot a {chart} the relationship between "
        f"{variables}."
    )


def build_ml_train_prompt(language, dataframe, columns, output):
    """Rule 25: dataset + columns + output variable, language named."""
    return (
        f"I want you to act as a data scientist programming in {language}. "
        f"Given a dataset of {dataframe} that contains the {columns}, "
        f"write code to predict {output}."
    )


def build_sentiment_prompt(text_origin, text):
    """Rule 31: the label set is stated up front, plus the text origin."""
    return (
        f"I want you to act as a sentiment classifier. Classify the "
        f"following text which came from {text_origin} as \"positive\", "
        f"\"negative\", \"neutral\" or \"unsure\": {text}"
    )


def build_translate_prompt(phrase, origin, target):
    """Rule 34: phrase + origin language + target language."""
    return (
        f"I want you to act as a translator. Please translate {phrase} "
        f"from {origin} to {target}."
    )


# ---------------------------------------------------------------------------
# The five-tip "Guide for Great Prompts" checklist (Rules 1-5) plus the
# fact-check rule from the Limitations section (Rule 6).
# ---------------------------------------------------------------------------
ROLE_MARKERS = ("you are a", "you are an", "act as a", "act as an",
                "i want you to be a", "i want you to be an")
CONTEXT_MARKERS = ("given", "i have", "i am running", "for a",
                   "containing the columns", "which came from")
PRECISION_MARKERS = ("7-day", "7 day", "columns", "version", "predict",
                     "count", "sum", "average", "14", "8", "3.4")


def score_prompt(prompt):
    """Score a prompt 0/1 on each of the six checklist items.

    1 role-first, 2 common task (a recognisable workflow verb is present),
    3 context given, 4 precise (input + outcome named), 5 retry-ready
    (the prompt is specific enough that a second try can vary one slot),
    6 fact-checkable (it asks for code/an answer that can be verified).
    """
    low = prompt.lower()
    checks = {
        "role_first": low.startswith(("i want you to", "you are"))
        or any(m in low[:80] for m in ROLE_MARKERS),
        "common_task": any(v in low for v in (
            "debug", "explain", "optim", "simplif", "translate", "write",
            "plot", "predict", "classify", "generate", "clean", "merge",
            "test", "tune", "summar", "compare")),
        "context": any(m in low for m in CONTEXT_MARKERS),
        "precise": any(m in low for m in PRECISION_MARKERS)
        or ("{" not in prompt and len(prompt.split()) > 25),
        "retry_ready": ("{" in prompt and "}" in prompt)
        or len(prompt.split()) > 25,
        "fact_checkable": any(v in low for v in (
            "code", "query", "plot", "predict", "classify", "translate",
            "test", "explain")),
    }
    return checks


def check(name, condition, failures):
    print(f"  [{'PASS' if condition else 'FAIL'}] {name}")
    if not condition:
        failures.append(name)


def make_figures(vague_scores, rewritten_scores):
    """Figure 1: template counts per workflow family.
    Figure 2: checklist scores, vague prompt vs rewritten prompt."""
    # Figure 1
    families = list(TEMPLATE_COUNTS)
    counts = [TEMPLATE_COUNTS[f] for f in families]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(families, counts, color="#2e6f9e")
    ax.set_title("Prompt templates in the cheat sheet, by workflow family")
    ax.set_ylabel("Templates counted in the rendered text")
    ax.set_ylim(0, max(counts) + 2)
    for bar, value in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.4,
                str(value), ha="center", fontsize=10)
    plt.xticks(rotation=18, ha="right")
    plt.tight_layout()
    fig.savefig(os.path.join(HERE, "templates_by_family.png"), dpi=150)
    plt.close(fig)

    # Figure 2
    labels = ["role", "common task", "context",
              "precise", "retry-ready", "fact-checkable"]
    vague = [int(vague_scores[k]) for k in
             ("role_first", "common_task", "context", "precise",
              "retry_ready", "fact_checkable")]
    rewritten = [int(rewritten_scores[k]) for k in
                 ("role_first", "common_task", "context", "precise",
                  "retry_ready", "fact_checkable")]
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar([i - 0.2 for i in x], vague, 0.4, label="vague prompt",
           color="#c0392b")
    ax.bar([i + 0.2 for i in x], rewritten, 0.4, label="rewritten prompt",
           color="#27ae60")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=15, ha="right")
    ax.set_ylabel("Checklist items passed (0 or 1)")
    ax.set_ylim(0, 1.4)
    ax.set_title("Guide-for-Great-Prompts checklist: vague vs rewritten")
    ax.legend()
    plt.tight_layout()
    fig.savefig(os.path.join(HERE, "checklist_vague_vs_rewritten.png"),
                dpi=150)
    plt.close(fig)


def main():
    failures = []

    print("== Building prompts from the sheet's template families ==")
    debug = build_debug_prompt(
        "Python", "df.groupby('x').sum()", "KeyError: 'x'",
        "a grouping error")
    explain = build_explain_prompt("Python", "def clean(df): ...")
    optimise = build_optimise_prompt("Python", "for i in range(len(xs)): ...",
                                     "more efficient")
    nl2sql = build_nl2sql_prompt(
        "PostgreSQL 14", "sales", "order_id, amount, order_date",
        "the 7-day running average of amount")
    viz = build_viz_prompt("Python", "matplotlib", "sales_df",
                           "month, revenue", "line chart", "month and revenue")
    ml = build_ml_train_prompt("Python", "churn_df",
                               "tenure, monthly_charges", "churn")
    sentiment = build_sentiment_prompt("customer reviews",
                                       "The delivery was late again.")
    translate = build_translate_prompt("'good morning'", "English", "Arabic")

    prompts = {"debug": debug, "explain": explain, "optimise": optimise,
               "nl2sql": nl2sql, "viz": viz, "ml_train": ml,
               "sentiment": sentiment, "translate": translate}
    for name, prompt in prompts.items():
        print(f"  [{name}] {prompt[:100]}...")
        checks = score_prompt(prompt)
        check(f"{name}: role present", checks["role_first"], failures)
        check(f"{name}: fact-checkable output", checks["fact_checkable"],
              failures)

    print("== Checklist: vague prompt vs rewritten prompt ==")
    vague = "Tell me about my data."
    rewritten = (
        "I want you to act as a data scientist programming in Python. "
        "Given a dataframe sales_df containing the columns month, revenue "
        "for our Riyadh store in 2026, write code to find the 7-day running "
        "average of revenue and plot it with matplotlib."
    )
    vague_scores = score_prompt(vague)
    rewritten_scores = score_prompt(rewritten)
    print(f"  vague:     {sum(vague_scores.values())}/6 checks passed")
    print(f"  rewritten: {sum(rewritten_scores.values())}/6 checks passed")
    check("vague prompt fails most checks",
          sum(vague_scores.values()) <= 2, failures)
    check("rewritten prompt passes all 6 checks",
          all(rewritten_scores.values()), failures)

    print("== Template inventory ==")
    total = sum(TEMPLATE_COUNTS.values())
    print(f"  templates counted: {total} across "
          f"{len(TEMPLATE_COUNTS)} families")
    check("template count is 66 (sheet claims 60; see Honesty Note)",
          total == 66, failures)
    check("every family has at least 4 templates",
          all(v >= 4 for v in TEMPLATE_COUNTS.values()), failures)

    print("== Figures ==")
    make_figures(vague_scores, rewritten_scores)
    for fname in ("templates_by_family.png",
                  "checklist_vague_vs_rewritten.png"):
        path = os.path.join(HERE, fname)
        ok = os.path.exists(path) and os.path.getsize(path) > 0
        check(f"figure written: {fname}", ok, failures)

    if failures:
        print(f"\nFAILED: {len(failures)} check(s): {failures}")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
