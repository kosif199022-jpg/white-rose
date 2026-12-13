"""Factored Chain-of-Verification (CoVe) loop for Living Pen plans.

Method: Dhuliawala et al., Meta 2023 (factored variant). A plan or draft is
never trusted in one pass:

    draft -> generate verification questions
          -> answer each question WITHOUT seeing the draft
          -> revise the draft against the answers

The factoring is the point: verification that can see the draft just agrees
with it, so the answer step is deliberately blind — it receives only the
question, never the draft.

This module is model-agnostic: the caller supplies the question generator,
the answerer and the reviser as plain callables, so the loop is testable
without any model. Built-in helpers cover the common case of checking a
draft's checkable claims (numbers, names, dates) against a fact table.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Verification:
    """One verification question, its blind answer, and the verdict."""

    question: str
    answer: str
    consistent: bool


@dataclass
class CoVeResult:
    """Outcome of one CoVe pass over a draft."""

    draft: str
    revised: str
    verifications: list = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return self.revised != self.draft

    @property
    def inconsistent(self) -> list:
        return [v for v in self.verifications if not v.consistent]


def run_cove(draft, make_questions, answer, revise):
    """Run one factored CoVe pass.

    *make_questions(draft)* -> list of question strings.
    *answer(question)* -> answer string. It is called with the question
    ONLY — the draft is never passed to it, by construction.
    *revise(draft, verifications)* -> revised draft string.

    Returns a :class:`CoVeResult`.
    """
    questions = make_questions(draft)
    verifications = []
    for question in questions:
        blind_answer = answer(question)
        consistent = _answer_supports(blind_answer, draft, question)
        verifications.append(Verification(question, blind_answer, consistent))
    revised = revise(draft, verifications)
    return CoVeResult(draft=draft, revised=revised,
                      verifications=verifications)


def _answer_supports(answer_text, draft, question):
    """Cheap consistency check: does the blind answer agree with the draft?

    Every distinctive token of the answer must appear in the draft. Numeric
    tokens must match as whole numbers (so a blind answer of ``300`` does
    not "support" a draft that says ``500``). An empty answer can neither
    support nor contradict — it counts as inconsistent, because an
    unverifiable claim must not pass silently.
    """
    if not answer_text or not str(answer_text).strip():
        return False
    tokens = re.findall(r"[A-Za-z0-9\u0600-\u06FF]+", str(answer_text))
    stopwords = {"what", "when", "where", "which", "does", "with",
                 "that", "this", "from", "have", "been", "the", "and"}
    tokens = [t for t in tokens if t.lower() not in stopwords]
    if not tokens:
        return True
    draft_lower = draft.lower()
    for token in tokens:
        if re.fullmatch(r"\d[\d,]*(\.\d+)?", token):
            if not re.search(r"(?<![\d])" + re.escape(token) + r"(?![\d])",
                             draft):
                return False
        elif token.lower() not in draft_lower:
            return False
    return True


# ---------------------------------------------------------------------------
# Built-in helpers: check a draft's checkable claims against a fact table.
# ---------------------------------------------------------------------------

_CLAIM_RE = re.compile(
    r"(?P<claim>[A-Z][A-Za-z'’\- ]{2,40}?)\s+is\s+(?P<value>[^.]{1,60})"
    r"|(?P<num>\d[\d,]*(?:\.\d+)?)"
)


def fact_questions(draft):
    """Turn a draft's checkable claims into verification questions.

    Numbers become "What is the value of ...?" questions; simple
    "X is Y" statements become "Is X Y?" questions. Returns a list of
    question strings (possibly empty for a draft with no checkable claims).
    """
    questions = []
    for match in re.finditer(r"\b\d[\d,]*(?:\.\d+)?\b", draft):
        questions.append(f"What is the number stated here: {match.group(0)}?")
    for match in re.finditer(r"([A-Z][A-Za-z'’\- ]{2,40}?)\s+is\s+([^.]{1,60})",
                             draft):
        subject = match.group(1).strip()
        value = match.group(2).strip()
        questions.append(f"Is {subject} {value}?")
    # De-duplicate, keep order.
    seen, unique = set(), []
    for question in questions:
        if question not in seen:
            seen.add(question)
            unique.append(question)
    return unique


def fact_answerer(facts):
    """Build a blind answerer from a fact table.

    *facts* maps a keyword (a number or a subject word) to its true value.
    The returned callable answers a question from the table alone — it never
    sees the draft.
    """
    def answer(question):
        for keyword, value in facts.items():
            if str(keyword).lower() in question.lower():
                return str(value)
        return ""
    return answer


def revise_mark(draft, verifications):
    """Default reviser: keep the draft, append a verification note.

    Inconsistent claims are listed explicitly instead of silently kept, so
    a later pass (or a human) can fix them. A draft with no inconsistent
    claims is returned unchanged.
    """
    bad = [v for v in verifications if not v.consistent]
    if not bad:
        return draft
    note_lines = ["", "[CoVe: UNVERIFIED claims — fix before using:]"]
    for verification in bad:
        note_lines.append(f"- {verification.question} (answer: "
                          f"{verification.answer or 'none'})")
    return draft + "\n".join(note_lines)


def verify_draft(draft, facts):
    """Convenience: run CoVe over *draft* using a fact table.

    Returns a :class:`CoVeResult`. The blind answerer only ever sees the
    questions, never the draft.
    """
    return run_cove(draft, fact_questions, fact_answerer(facts), revise_mark)
