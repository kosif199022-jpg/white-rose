"""Demo for the lesson on Sergio Pereira's
*ChatGPT for Software Developers* (O'Reilly live training, 2023).

Applies the book's rules in executable form:
  * build_dev_prompt() - builds a developer prompt from one of the
                         book's 16 use-case templates, filling the
                         slots the book's exercise templates name
                         (task, options/requirements, stack, format,
                         code snippet).
  * scan_for_secrets() - the book's data-security rule: refuses a
                         prompt that carries credentials, API keys,
                         client data, internal process/business-logic
                         details or other confidential company info.
  * score_dev_prompt() - grades a developer prompt against a checklist
                         drawn from the lesson (isolated function only,
                         desired behaviour stated, stack and versions
                         named, output format and code block requested,
                         follow-up questions allowed).
  * pick_use_case()    - maps a developer's job ("I need to ...") to
                         the right one of the 16 use cases and its
                         situation group (5 groups).
  * review_loop()      - simulates the book's review discipline: treat
                         the model's output like a colleague's PR and
                         ask follow-up questions.

Also generates the two lesson figures:
  * use_case_map.png   - the 16 use cases across the 5 situations
  * risk_table.png     - the 3 risks and how to guard against each

Run:  ~/workspace/living-pen-build/teach/.venv-demos/bin/python demo.py
Exit 0 on success (all internal assertions pass).
"""

from __future__ import annotations

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# The 16 use cases, grouped in the book's 5 situations
# ---------------------------------------------------------------------------

SITUATIONS = {
    "starting a new project": [1, 2, 3],
    "picking up code from someone else": [4, 5, 6],
    "pair programming on daily work": [7, 8, 9],
    "offloading tedious work": [10, 11, 12, 13, 14],
    "interviewing for a new job": [15, 16],
}

USE_CASES = {
    1: ("Brainstorm implementation ideas",
        "Ask for options, then the trade-offs of each, then boilerplate."),
    2: ("Generate test cases for requirements",
        "Outline the test plan before coding, to understand the requirements."),
    3: ("Generate boilerplate code",
        "Scaffold a new app with named languages, frameworks and versions."),
    4: ("Explain code",
        "Explain an undocumented function line by line and overall."),
    5: ("Find bugs in code",
        "State the desired behaviour, then ask for the bug."),
    6: ("Refactor code",
        "Rewrite code in another language or a newer framework version."),
    7: ("Code review",
        "First reviewer before opening a PR; points at improvements and offers a better version."),
    8: ("Comment code",
        "Write clear comments following a named commenting standard."),
    9: ("Write test cases",
        "Unit tests for named cases, in a named language and framework."),
    10: ("Pick names for variables and functions",
        "Suggest names, then rewrite the whole snippet using them."),
    11: ("Generate regexes and other hard syntax",
        "Describe in plain words what the pattern must match."),
    12: ("Generate test data",
        "SQL inserts for named tables, a named row count, named data rules."),
    13: ("Convert file formats",
        "Convert a file from one format to another, answer in a code block."),
    14: ("Generate documentation",
        "Document code following a named list of documentation guidelines."),
    15: ("Take-home interview challenges",
        "Get implementation ideas and code for a challenge you can defend later."),
    16: ("Mock interview",
        "Impersonate an interviewer from a named company and ask questions from a job description."),
}

# The book's exercise prompt templates, paraphrased as fill-in builders.
TEMPLATES = {
    1: ("I need to build {task}. Should I {options}? "
        "Explain the trade-offs of each option."),
    2: ("Generate a test plan for the requirements listed below. "
        "Your tests should follow {test_format}.\nRequirements: {requirements}"),
    3: ("Generate boilerplate code for an app that {purpose}. "
        "Please use {stack}."),
    4: ("Explain the code below. Include explanations for each line, "
        "each function, and the overall code snippet.\n{code}"),
    5: ("Please find the bug in the code below. This is what it should "
        "be doing: {desired}\nCode:\n{code}"),
    6: ("Rewrite the following code using {target}.\n{code}"),
    7: ("I'm opening a Pull Request with the code below. Write a code "
        "review for it, focusing on {focus}.\n{code}"),
    8: ("Comment the code below. Make sure your comments are clear and "
        "follow {standard}. Your response should be displayed inside a "
        "code block.\n{code}"),
    9: ("Write unit tests for {cases} on the code below. Follow "
        "{guidelines}. Your tests should be written in {stack}.\n{code}"),
    10: ("Please suggest relevant names for my variables and functions "
        "in the code below, and rewrite the whole code snippet using "
        "your suggestions. The response should be enclosed in a code "
        "block.\n{code}"),
    11: ("Generate a {syntax_item} to match {description}."),
    12: ("Generate SQL insert statements to populate the following "
        "tables with {count} entries of dummy data that {data_rules}.\n"
        "{schema}"),
    13: ("Convert the following {from_format} file into {to_format} "
        "format. The response should be enclosed in a code block.\n"
        "{content}"),
    14: ("Generate documentation for the code below. You should "
        "{guidelines}.\n{code}"),
    15: ("Generate code in {language} to solve the following "
        "challenge:\n{challenge}"),
    16: ("I'm a {job_title} interviewing for a new job. You'll be my "
        "technical interviewer. Please impersonate a {interviewer_role} "
        "from {company}, and ask me {n} interview questions based on "
        "the following job description, responsibilities and skills.\n"
        "{job_description}"),
}


def build_dev_prompt(use_case, **slots):
    """Build a developer prompt from one of the 16 templates."""
    if use_case not in TEMPLATES:
        raise ValueError(f"unknown use case {use_case}; valid: 1-16")
    template = TEMPLATES[use_case]
    missing = [f for f in re.findall(r"\{(\w+)\}", template) if f not in slots]
    if missing:
        raise ValueError(f"use case {use_case} needs slots: {missing}")
    return template.format(**slots)


def pick_use_case(job):
    """Map a developer's job description to the right use case number."""
    job = job.lower()
    keywords = {
        1: ("brainstorm", "which database", "which framework", "options",
            "trade-off", "tradeoff", "choose between"),
        2: ("test plan", "test cases for the requirements", "outline the tests"),
        3: ("boilerplate", "scaffold", "new project", "proof of concept"),
        4: ("explain", "understand this code", "what does this do"),
        5: ("bug", "not working", "fails", "wrong output"),
        6: ("refactor", "rewrite", "migrate", "convert this code to"),
        7: ("review", "pull request", "pr review"),
        8: ("comment", "comments"),
        9: ("unit test", "write tests for"),
        10: ("name", "rename", "variable name"),
        11: ("regex", "cron expression", "regular expression"),
        12: ("dummy data", "test data", "seed data"),
        13: ("convert", "xml to json", "file format"),
        14: ("documentation", "document this"),
        15: ("interview challenge", "take-home", "take home"),
        16: ("mock interview", "practice interview", "interview me"),
    }
    for number, words in keywords.items():
        if any(w in job for w in words):
            return number, USE_CASES[number][0]
    return None, "no matching use case - describe the job more concretely"


# ---------------------------------------------------------------------------
# The book's data-security rule (Risk 1), as a scanner
# ---------------------------------------------------------------------------

FORBIDDEN = [
    (r"(?i)\b(api[_-]?key|api[_-]?secret|access[_-]?token)\b\s*[:=]\s*\S+",
     "API key / token"),
    (r"(?i)\b(password|passwd|pwd)\b\s*[:=]\s*\S+", "password"),
    (r"(?i)\b(client|user|customer)\s+(name|email|ssn|card|data)\b", "client data"),
    (r"(?i)\b(internal|proprietary|confidential)\b", "confidential/internal info"),
    (r"(?i)\b(bearer\s+[A-Za-z0-9._-]+|sk-[A-Za-z0-9]{8,})", "credential token"),
    (r"(?i)-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
]


def scan_for_secrets(prompt):
    """Return the list of forbidden content types found in a prompt.

    The book's rule of thumb: never put credentials, API keys, client
    data, internal-process or business-logic details, or any confidential
    company information into a prompt - treat it as public, like a
    StackOverflow post.
    """
    found = []
    for pattern, label in FORBIDDEN:
        if re.search(pattern, prompt):
            found.append(label)
    return found


# ---------------------------------------------------------------------------
# Checklist scorer for a developer prompt (lesson rules)
# ---------------------------------------------------------------------------

CHECKLIST = [
    ("isolated_function", "pastes one isolated function, not a whole repo",
     lambda p: len(p) < 4000 and "def " in p or "function" in p.lower()),
    ("desired_behaviour", "states what the code should do",
     lambda p: any(w in p.lower() for w in
                   ("should", "must", "expected", "doing:", "requirements"))),
    ("stack_named", "names language / framework / versions",
     lambda p: any(w in p.lower() for w in
                   ("python", "javascript", "typescript", "java", "go ",
                    "react", "django", "flask", "node", "version", "pytest",
                    "junit", "sql"))),
    ("output_format", "asks for a code block or a named output format",
     lambda p: "code block" in p.lower() or "```" in p),
    ("follow_up", "invites follow-up questions or a review step",
     lambda p: any(w in p.lower() for w in
                   ("follow", "review", "explain", "why", "suggest"))),
]


def score_dev_prompt(prompt):
    """Score a developer prompt 0-5 against the lesson checklist."""
    results = {name: check(prompt) for name, _note, check in CHECKLIST}
    notes = {name: note for name, note, _c in CHECKLIST}
    return {"score": sum(results.values()), "max": len(CHECKLIST),
            "passed": [n for n, ok in results.items() if ok],
            "failed": [(n, notes[n]) for n, ok in results.items() if not ok]}


def review_loop(prompt, model_output_ok):
    """The book's review discipline: treat output like a colleague's PR.

    Returns the next step: accept, ask a follow-up question, or revise
    the prompt. Never accept blindly - the model is confidently wrong
    sometimes (Risk 3).
    """
    secrets = scan_for_secrets(prompt)
    if secrets:
        return "BLOCKED: prompt carries forbidden content: " + ", ".join(secrets)
    if not model_output_ok:
        return "Ask a follow-up question and re-check the output like a PR review"
    return "Accept - after you reviewed it with the same diligence as a colleague's PR"


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------

def make_figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Figure 1: the 16 use cases across the 5 situations.
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_axis_off()
    ax.set_title("ChatGPT for Software Developers — 16 use cases, 5 situations",
                 fontsize=13, fontweight="bold")
    y = 0.92
    for situation, numbers in SITUATIONS.items():
        ax.text(0.02, y, situation.title(), fontsize=11, fontweight="bold",
                transform=ax.transAxes)
        y -= 0.05
        for n in numbers:
            ax.text(0.06, y, f"{n}. {USE_CASES[n][0]}", fontsize=10,
                    transform=ax.transAxes)
            y -= 0.045
        y -= 0.02
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "use_case_map.png"), dpi=120)
    plt.close(fig)

    # Figure 2: the 3 risks and the guard for each.
    risks = ["1. Data security\n(never paste secrets)",
             "2. Outdated data\n(knowledge cut-off Sep 2021)",
             "3. Wrong / incomplete\nanswers (confidently wrong)"]
    guards = ["Treat prompts as public;\npaste isolated functions only",
              "Fine for greenfield / old stacks;\nverify recent frameworks",
              "Review like a colleague's PR;\nask follow-up questions"]
    severity = [3, 2, 3]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.barh(risks, severity, color=["#b3392e", "#c98a1b", "#b3392e"])
    ax.set_xlim(0, 3.6)
    ax.set_xlabel("Severity (1 = caution, 3 = always guard)")
    ax.set_title("The 3 risks of using ChatGPT for code — and the guard for each",
                 fontsize=12, fontweight="bold")
    for bar, guard in zip(bars, guards):
        ax.text(bar.get_width() + 0.08, bar.get_y() + bar.get_height() / 2,
                guard, va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "risk_table.png"), dpi=120)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Self-tests (all must pass; exit 0)
# ---------------------------------------------------------------------------

def main():
    # 1. All 16 templates build.
    samples = {
        1: dict(task="a task-management API", options="PostgreSQL or MongoDB"),
        2: dict(test_format="Gherkin", requirements="login, logout, reset password"),
        3: dict(purpose="sync orders with Plaid", stack="Python 3.11, FastAPI"),
        4: dict(code="def total(xs):\n    return sum(xs)"),
        5: dict(desired="return the sum of the list",
                code="def total(xs):\n    return 0"),
        6: dict(target="Python 3.11", code="const x = 1;"),
        7: dict(focus="readability and error handling",
                code="def total(xs):\n    return sum(xs)"),
        8: dict(standard="Google Python style",
                code="def total(xs):\n    return sum(xs)"),
        9: dict(cases="empty list and negative numbers",
                guidelines="AAA pattern", stack="Python, pytest",
                code="def total(xs):\n    return sum(xs)"),
        10: dict(code="def f(a, b):\n    return a + b"),
        11: dict(syntax_item="regular expression",
                 description="a valid email address"),
        12: dict(count="50", data_rules="realistic Arabic names",
                schema="CREATE TABLE users (id INT, name TEXT);"),
        13: dict(from_format="XML", to_format="JSON",
                 content="<user><id>1</id></user>"),
        14: dict(guidelines="include parameters, return value and an example",
                code="def total(xs):\n    return sum(xs)"),
        15: dict(language="Python", challenge="reverse a linked list"),
        16: dict(job_title="Backend Developer",
                 interviewer_role="Staff Engineer", company="a fintech startup",
                 n="5", job_description="Python, FastAPI, PostgreSQL"),
    }
    for number, slots in samples.items():
        prompt = build_dev_prompt(number, **slots)
        assert prompt.strip(), f"use case {number} built an empty prompt"
        assert not scan_for_secrets(prompt), f"use case {number} flagged clean"
    print(f"16/16 use-case templates build cleanly")

    # 2. The secret scanner catches the book's forbidden items.
    bad = ("Here is my code, api_key = 'sk-live-abc123', "
           "password: hunter2, and our client email list.")
    found = scan_for_secrets(bad)
    assert "API key / token" in found and "password" in found, found
    assert "client data" in found, found
    clean = build_dev_prompt(4, code="def total(xs):\n    return sum(xs)")
    assert scan_for_secrets(clean) == [], "clean prompt flagged"
    print(f"secret scanner: caught {found} in bad prompt; clean prompt passes")

    # 3. Prompt routing picks the right use case.
    assert pick_use_case("help me find the bug, it returns 0")[0] == 5
    assert pick_use_case("write unit tests for this function")[0] == 9
    assert pick_use_case("I need a regex for emails")[0] == 11
    assert pick_use_case("review my pull request")[0] == 7
    print("use-case routing: bug->5, unit tests->9, regex->11, review->7")

    # 4. Checklist scoring: a complete prompt scores 5/5, a bare one low.
    good = build_dev_prompt(
        9, cases="empty list", guidelines="AAA pattern",
        stack="Python, pytest",
        code="def total(xs):\n    return sum(xs)  # should return the sum\n"
             "Please put the response in a code block and explain your choices.")
    good_score = score_dev_prompt(good)
    assert good_score["score"] >= 4, good_score
    bare = "fix this"
    assert score_dev_prompt(bare)["score"] <= 1, score_dev_prompt(bare)
    print(f"checklist: complete prompt {good_score['score']}/5, "
          f"bare prompt {score_dev_prompt(bare)['score']}/5")

    # 5. Review loop: blocked on secrets, follow-up on bad output.
    assert review_loop(bad, True).startswith("BLOCKED")
    assert "follow-up" in review_loop(clean, False)
    assert review_loop(clean, True).startswith("Accept")
    print("review loop: blocked / follow-up / accept all behave")

    make_figures()
    for name in ("use_case_map.png", "risk_table.png"):
        path = os.path.join(HERE, name)
        assert os.path.getsize(path) > 1000, f"{name} too small"
    print("figures written: use_case_map.png, risk_table.png")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
