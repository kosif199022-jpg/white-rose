"""Living Pen — mj_prompt: Midjourney prompt craft from a field study.

Model: a field study of the public Facebook group "Midjourney:
Prompt Tricks" (293,000 members) — 62 posts and 81 comments read
2023-04-18 to 2026-12-05, distilled into 25 prompt-craft rules in
``teach/thinking/mj-prompt-tricks-field-study.md``. Model only,
original code: no post, comment or prompt text is copied here —
every example below is written fresh for this module.

What the study found, in one line: the group is a reusable-prompt
archive, not a gallery — the winning posts put the full prompt as
text at the top, subject first, one narrative sentence, parameters
at the end in order, and the version always named. The comments
hold the sharpest advice: Midjourney does not understand negations
inside the text (``not photorealistic`` does nothing — use ``--no``),
does not understand procedural instructions ("use the reference for
the colour"), and the word ``realistic`` itself does not make a
picture real. ``--ar`` (33 of 62 posts) and ``--v`` (28 of 62)
are the most used parameters; ``--profile`` is the style signature
in 2026, and the newest version is not always the best — the
permutation post that compared versions found ``--v 6.0`` prettiest.

``mj_prompt_plan`` builds a validated plan and the rendered prompt
string; ``mj_prompt_check`` validates a plan (or raw prompt text)
against the study's rules as measurable checks and returns
findings; ``mj_prompt_report`` wraps them with pass/fail counts.
The plan is wired into :func:`film_check.check_storyboard` /
``check_report`` as the opt-in ``mj_prompt`` argument, the same
pattern as ``promo`` / ``live_lyrics`` / ``lyric_gap_plan``.
"""

from __future__ import annotations

import re

# Audit 2026-12-08 (run 6/6): ``_finding`` is single-sourced in
# promo_writing.py — the two field-study check modules carried a
# byte-identical copy. mj_prompt re-exports it (caption_safe_box
# precedent, pinned by test_finding_is_single_source).
from promo_writing import _finding  # noqa: F401  (re-exported)

__all__ = [
    "STYLIZE_MIN",
    "STYLIZE_MAX",
    "CHAOS_MIN",
    "CHAOS_MAX",
    "KNOWN_PARAMS",
    "mj_prompt_plan",
    "render_mj_prompt",
    "mj_prompt_check",
    "mj_prompt_report",
]

# Measured bounds from the study (see the field-study lesson).
# --stylize 400 is the safe middle; 700-1000 is the dreamy range;
# Midjourney's own stylize range is 0-1000.
STYLIZE_MIN = 0
STYLIZE_MAX = 1000
# --chaos 4-5 is a light variation, 20-75 is strange; the range is
# 0-100.
CHAOS_MIN = 0
CHAOS_MAX = 100

# Parameter names the check recognises in a prompt tail. Anything
# else after the first parameter is text that leaked past the end.
KNOWN_PARAMS = (
    "ar", "v", "profile", "stylize", "s", "chaos", "c", "raw", "no",
    "style", "iw", "seed", "q", "weird", "hd", "cref", "sref",
    "niji", "tile", "stop", "repeat", "video",
)

_AR_RE = re.compile(r"^\d+:\d+$")
_VERSION_RE = re.compile(r"^\d+(\.\d+)?$")
_PROFILE_RE = re.compile(r"^[A-Za-z0-9]{3,12}$")
_SLOT_RE = re.compile(r"\[([A-Za-z_][A-Za-z0-9_]*)\]")

# Negations Midjourney does not understand inside the text: the
# builder moves the negated word into --no instead of leaving it.
_NEG_RE = re.compile(
    r"\b(?:not|no|without)\s+(?:a\s+|an\s+|the\s+)?"
    r"([a-z][a-z\-]+(?:\s+[a-z][a-z\-]+)?)",
    re.IGNORECASE)
_NEG_WORD_RE = re.compile(
    r"\b(?:not|no|without|don't|never)\b", re.IGNORECASE)

# Procedural instructions: Midjourney reads descriptions, not
# orders about how to build the picture.
_PROC_RES = (
    re.compile(r"\buse\s+(?:the|this|that|a|an|your)\b", re.IGNORECASE),
    re.compile(r"\bmake\s+sure\b", re.IGNORECASE),
    re.compile(r"\bensure\b", re.IGNORECASE),
    re.compile(r"\bdo\s+not\b", re.IGNORECASE),
    re.compile(r"\bstep\s*\d+\b", re.IGNORECASE),
    re.compile(r"\binstead\s+of\b", re.IGNORECASE),
    re.compile(r"\bkeep\s+(?:the|it|this)\b", re.IGNORECASE),
    re.compile(r"\bchange\s+(?:the|it|this)\b", re.IGNORECASE),
)

# How each parameter's value must look in a prompt tail. "words"
# (the --no list) is the only one that may hold several words;
# every other parameter takes exactly one value — anything more is
# descriptive text that leaked past the end of the prompt.
_PARAM_VALUES = {
    "ar": "ratio", "v": "number", "profile": "code",
    "stylize": "int", "s": "int", "chaos": "int", "c": "int",
    "raw": "none", "no": "words", "style": "word",
    "iw": "number", "seed": "int", "q": "number",
    "weird": "int", "hd": "none", "cref": "token",
    "sref": "token", "niji": "word", "tile": "none",
    "stop": "int", "repeat": "int", "video": "none",
}


def _check_param_tail(tail):
    """Check the parameter tail segment by segment: every segment
    must be a known parameter with exactly the value shape it takes.
    Returns findings (rule mj_params_at_end)."""
    findings = []
    for raw_seg in tail.split("--"):
        seg = raw_seg.strip()
        if not seg:
            continue
        parts = seg.split(None, 1)
        name = parts[0].lower()
        value = parts[1].strip() if len(parts) > 1 else ""
        if name not in _PARAM_VALUES:
            findings.append(_finding(
                "mj_params_at_end", "error",
                "unknown parameter --%s" % name,
                "parameters go last, with nothing after them"))
            continue
        kind = _PARAM_VALUES[name]
        if kind == "words":
            if not value:
                findings.append(_finding(
                    "mj_params_at_end", "error",
                    "--%s has no value" % name,
                    "give the parameter its value, or drop it"))
            continue
        if kind == "none":
            if value:
                findings.append(_finding(
                    "mj_params_at_end", "error",
                    "--%s takes no value, got %r" % (name, value),
                    "parameters go last, with nothing after them"))
            continue
        if not value:
            findings.append(_finding(
                "mj_params_at_end", "error",
                "--%s has no value" % name,
                "give the parameter its value, or drop it"))
        elif len(value.split()) > 1:
            findings.append(_finding(
                "mj_params_at_end", "error",
                "text %r leaks past --%s" % (value[:40], name),
                "parameters go last, with nothing after them"))
    return findings


def _split_text_params(prompt):
    """Split a rendered prompt into (descriptive text, param tail).

    The tail starts at the first `` --``; a prompt with no parameter
    has an empty tail.
    """
    idx = prompt.find(" --")
    if idx < 0:
        return prompt.strip(), ""
    return prompt[:idx].strip(), prompt[idx:].strip()


def _move_negations(text):
    """Move negations out of the text into an exclusions list.

    "a lighthouse keeper, not photorealistic" becomes text "a
    lighthouse keeper" plus exclusion "photorealistic" — the study's
    rule 6: negations belong in ``--no``, never in the text. Returns
    (cleaned text, moved words).
    """
    moved = []
    cleaned = text
    while True:
        m = _NEG_RE.search(cleaned)
        if not m:
            break
        word = m.group(1).strip().lower()
        moved.append(word)
        cleaned = (cleaned[:m.start()] + cleaned[m.end():])
    cleaned = re.sub(r"\s*,\s*,", ", ", cleaned)
    cleaned = re.sub(r"\s{2,}", " ", cleaned)
    cleaned = cleaned.strip(" ,")
    return cleaned, moved


def _fill_slots(text, slots):
    """Fill [slot] placeholders from the slots dict; returns
    (filled text, unresolved slot names)."""
    if not slots:
        return text, sorted(set(_SLOT_RE.findall(text)))
    filled = text
    for name, value in slots.items():
        filled = filled.replace("[%s]" % name, str(value))
    return filled, sorted(set(_SLOT_RE.findall(filled)))


def _check_procedural(text):
    for rx in _PROC_RES:
        m = rx.search(text)
        if m:
            return m.group(0)
    return None


def _validate_version(version, field="version"):
    if version is None:
        return None
    if not isinstance(version, str) or not _VERSION_RE.match(version):
        raise ValueError(
            "%s must look like '8.2' or '6.0', got %r" % (field, version))
    return version


def _validate_profiles(profiles):
    if profiles is None:
        return ()
    if isinstance(profiles, str):
        profiles = [profiles]
    out = []
    for code in profiles:
        code = str(code).strip()
        if not _PROFILE_RE.match(code):
            raise ValueError(
                "profile code must be 3-12 letters/digits, got %r" % code)
        out.append(code)
    return tuple(out)


def _validate_int(value, lo, hi, field):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("%s must be an integer, got %r" % (field, value))
    if value < lo or value > hi:
        raise ValueError(
            "%s must be %d-%d, got %d" % (field, lo, hi, value))
    return value


def mj_prompt_plan(subject, attributes=(), place="", lighting="",
                   style="", camera="", aspect_ratio=None, version=None,
                   profiles=(), stylize=None, chaos=None, raw=False,
                   exclusions=(), slots=None, versions=None,
                   reference=None):
    """Build a validated Midjourney prompt plan.

    ``subject`` is the subject itself, first in the prompt (rule 1:
    Midjourney reads the beginning heaviest). ``attributes`` are its
    details, ``place`` where it stands, ``lighting`` the light,
    ``style`` the style reference, ``camera`` the lens/depth. The
    rendered text joins them in that order with commas, then the
    parameters at the end in order: ``--ar``, ``--v``, ``--profile``,
    ``--stylize`` / ``--chaos`` / ``--raw``, ``--no``.
    ``aspect_ratio`` looks like ``"4:5"``; ``version`` like ``"8.2"``;
    ``profiles`` are style-signature codes (``--profile``). ``stylize``
    is 0-1000 (400 is the safe middle), ``chaos`` 0-100 (4-5 light,
    20-75 strange), ``raw`` adds ``--raw``. ``exclusions`` become
    ``--no``. Negations written in the text (``not photorealistic``)
    are moved into ``--no`` automatically and listed in
    ``moved_to_no`` — they are never left in the text.
    ``slots`` fills template placeholders like ``[character]``,
    ``[color]``, ``[pose]`` (rule 14: a template beats one fixed
    prompt); a slot left unfilled raises ValueError.
    ``versions`` is a permutation list of versions (rule 13): the
    plan then carries one rendered prompt per version in
    ``permutations``. ``reference`` is an image-reference token
    (``--cref``/``--sref`` source) rendered before the text.
    Procedural instructions in any text part raise ValueError —
    Midjourney does not understand them. Returns the plan with the
    rendered ``prompt``, ``text``, ``permutations``, ``violations``
    and ``ok``.
    """
    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("subject must be a non-empty string")
    for name, value in (("place", place), ("lighting", lighting),
                        ("style", style), ("camera", camera)):
        if not isinstance(value, str):
            raise ValueError("%s must be a string" % name)
    if attributes is None:
        attributes = ()
    if isinstance(attributes, str):
        attributes = [attributes]
    attributes = [str(a) for a in attributes]
    if exclusions is None:
        exclusions = ()
    if isinstance(exclusions, str):
        exclusions = [exclusions]
    exclusions = [str(e).strip() for e in exclusions if str(e).strip()]
    if aspect_ratio is not None:
        if not isinstance(aspect_ratio, str) \
                or not _AR_RE.match(aspect_ratio.strip()):
            raise ValueError(
                "aspect_ratio must look like '4:5', got %r" % aspect_ratio)
        aspect_ratio = aspect_ratio.strip()
    version = _validate_version(version)
    if versions is not None:
        if isinstance(versions, str):
            versions = [versions]
        versions = tuple(_validate_version(v, "versions entry")
                         for v in versions)
        if not versions:
            raise ValueError("versions must not be empty")
    profiles = _validate_profiles(profiles)
    stylize = _validate_int(stylize, STYLIZE_MIN, STYLIZE_MAX, "stylize")
    chaos = _validate_int(chaos, CHAOS_MIN, CHAOS_MAX, "chaos")
    if not isinstance(raw, bool):
        raise ValueError("raw must be a boolean")
    if reference is not None and not isinstance(reference, str):
        raise ValueError("reference must be a string or None")
    if slots is not None and not isinstance(slots, dict):
        raise ValueError("slots must be a dict or None")

    parts = [subject.strip()] + [a.strip() for a in attributes if a.strip()]
    for extra in (place, lighting, style, camera):
        if extra.strip():
            parts.append(extra.strip())
    text = ", ".join(parts)
    text, unresolved = _fill_slots(text, slots)
    if unresolved:
        raise ValueError(
            "template slots left unfilled: %s" % ", ".join(unresolved))
    filled_subject = _fill_slots(subject.strip(), slots)[0]
    filled_attrs = tuple(_fill_slots(a.strip(), slots)[0]
                         for a in attributes if a.strip())
    text, moved = _move_negations(text)
    exclusions = list(exclusions)
    for word in moved:
        if word not in exclusions:
            exclusions.append(word)
    bad = _check_procedural(text)
    if bad:
        raise ValueError(
            "procedural instruction %r — Midjourney does not "
            "understand instructions, describe the picture instead"
            % bad)
    if not text:
        raise ValueError("prompt text is empty after cleaning")

    plan = {
        "kind": "mj_prompt",
        "subject": filled_subject,
        "attributes": filled_attrs,
        "place": place.strip(),
        "lighting": lighting.strip(),
        "style": style.strip(),
        "camera": camera.strip(),
        "aspect_ratio": aspect_ratio,
        "version": version,
        "versions": versions,
        "profiles": profiles,
        "stylize": stylize,
        "chaos": chaos,
        "raw": bool(raw),
        "exclusions": tuple(exclusions),
        "moved_to_no": tuple(moved),
        "reference": (reference.strip() if reference else None),
        "slots": dict(slots) if slots else {},
        "text": text,
        "prompt": "",
        "permutations": [],
        "violations": [],
        "ok": None,
    }
    plan["prompt"] = render_mj_prompt(plan)
    if versions:
        plan["permutations"] = [
            render_mj_prompt(plan, version=v) for v in versions]
    plan["violations"] = mj_prompt_check(plan)
    plan["ok"] = not [v for v in plan["violations"]
                      if v["severity"] == "error"]
    return plan


def _param_tail(plan, version=None):
    parts = []
    if plan.get("aspect_ratio"):
        parts.append("--ar %s" % plan["aspect_ratio"])
    ver = version if version is not None else plan.get("version")
    if ver:
        parts.append("--v %s" % ver)
    for code in plan.get("profiles") or ():
        parts.append("--profile %s" % code)
    if plan.get("stylize") is not None:
        parts.append("--stylize %d" % plan["stylize"])
    if plan.get("chaos") is not None:
        parts.append("--chaos %d" % plan["chaos"])
    if plan.get("raw"):
        parts.append("--raw")
    if plan.get("exclusions"):
        parts.append("--no %s" % ", ".join(plan["exclusions"]))
    return " ".join(parts)


def render_mj_prompt(plan, version=None):
    """Render the full prompt string from a plan dict: descriptive
    text first (subject, attributes, place, lighting, style,
    camera), then the parameters at the end in order --ar, --v,
    --profile, --stylize/--chaos/--raw, --no. ``version`` overrides
    the plan's version (used for permutations). A reference token,
    when present, leads the text.
    """
    text = plan.get("text", "") or ""
    if plan.get("reference"):
        text = "%s %s" % (plan["reference"], text)
    tail = _param_tail(plan, version=version)
    if tail:
        return "%s %s" % (text, tail)
    return text


def _check_plan(plan):
    findings = []
    text = plan.get("text", "") or ""
    prompt = plan.get("prompt") or render_mj_prompt(plan)
    subject = plan.get("subject", "") or ""

    # Rule 1 — subject first: the rendered text must open with the
    # subject; Midjourney reads the beginning heaviest.
    if subject and not text.startswith(subject.split(",")[0].strip()):
        findings.append(_finding(
            "mj_subject_first", "error",
            "text does not open with the subject %r" % subject,
            "put the subject itself in the first words"))
    # Rule 4 — --ar first among the parameters, and present.
    if not plan.get("aspect_ratio"):
        findings.append(_finding(
            "mj_ar_present", "error",
            "no --ar aspect ratio in the plan",
            "add --ar first among the parameters (4:5 portrait, "
            "16:9 cinematic, 9:16 vertical)"))
    elif not _AR_RE.match(plan["aspect_ratio"]):
        findings.append(_finding(
            "mj_ar_present", "error",
            "--ar %r is not N:N" % plan["aspect_ratio"],
            "write the ratio as two numbers, like 4:5"))
    # Rule 5 — --v always named; try old versions too.
    if not plan.get("version") and not plan.get("versions"):
        findings.append(_finding(
            "mj_version_present", "error",
            "no --v version in the plan",
            "name the Midjourney version, and try an older one too"))
    # Rule 6 — no negations left in the text; they belong in --no.
    if _NEG_WORD_RE.search(text):
        findings.append(_finding(
            "mj_no_negation", "error",
            "text still carries a negation word",
            "move the negated word into --no"))
    # Rule 7 — the word realistic does not make a picture real.
    if re.search(r"\brealistic\b", text, re.IGNORECASE):
        findings.append(_finding(
            "mj_no_realistic", "warning",
            "text says 'realistic' instead of describing a real photo",
            "describe lens, film and natural light instead"))
    # Rule 18 — no procedural instructions.
    bad = _check_procedural(text)
    if bad:
        findings.append(_finding(
            "mj_no_procedural", "error",
            "procedural instruction %r in the text" % bad,
            "describe the picture; split the job into separate "
            "images instead"))
    # Rule 9 — --stylize in its sane range.
    stylize = plan.get("stylize")
    if stylize is not None and (stylize < STYLIZE_MIN
                                or stylize > STYLIZE_MAX):
        findings.append(_finding(
            "mj_stylize_range", "error",
            "--stylize %d is outside %d-%d"
            % (stylize, STYLIZE_MIN, STYLIZE_MAX),
            "400 is the safe middle, 700-1000 is dreamy"))
    # Rule 11 — --chaos in its sane range.
    chaos = plan.get("chaos")
    if chaos is not None and (chaos < CHAOS_MIN or chaos > CHAOS_MAX):
        findings.append(_finding(
            "mj_chaos_range", "error",
            "--chaos %d is outside %d-%d" % (chaos, CHAOS_MIN, CHAOS_MAX),
            "4-5 is light variation, 20-75 is strange"))
    # Rule 3 — parameters at the end, never mixed into the text.
    if re.search(r"--\w+", text):
        findings.append(_finding(
            "mj_params_at_end", "error",
            "a parameter appears inside the descriptive text",
            "keep every --parameter after the description"))
    # Rule 2/25 — one idea only: a second sentence inside the text
    # is a second idea; the prompt must stay reusable.
    body = text.rstrip().rstrip(".")
    if "." in body:
        findings.append(_finding(
            "mj_one_idea", "warning",
            "text holds more than one sentence",
            "one idea per prompt; split the rest into another image"))
    if text.lower().count(" and ") >= 4:
        findings.append(_finding(
            "mj_one_idea", "warning",
            "text chains many 'and' clauses",
            "trim the list; one idea, a few attributes"))
    # Rule 8 — profile codes look like short codes.
    for code in plan.get("profiles") or ():
        if not _PROFILE_RE.match(code):
            findings.append(_finding(
                "mj_profile_code", "error",
                "profile code %r is not a short code" % code,
                "use the code as shared, 3-12 letters/digits"))
    return findings


def _check_text(text):
    findings = []
    body, tail = _split_text_params(text)
    if not body:
        findings.append(_finding(
            "mj_subject_first", "error",
            "prompt has no descriptive text before the parameters",
            "start with the subject itself"))
    if body.startswith("--"):
        findings.append(_finding(
            "mj_subject_first", "error",
            "prompt opens with a parameter, not the subject",
            "put the subject first, parameters at the end"))
    if not re.search(r"--ar\s+\d+:\d+", tail):
        findings.append(_finding(
            "mj_ar_present", "error",
            "no --ar aspect ratio in the prompt",
            "add --ar first among the parameters"))
    elif re.search(r"--ar\s+(\S+)", tail):
        ar = re.search(r"--ar\s+(\S+)", tail).group(1)
        if not _AR_RE.match(ar):
            findings.append(_finding(
                "mj_ar_present", "error",
                "--ar %r is not N:N" % ar,
                "write the ratio as two numbers, like 4:5"))
    if not re.search(r"--v\s+[\d.]+", tail):
        findings.append(_finding(
            "mj_version_present", "error",
            "no --v version in the prompt",
            "name the Midjourney version"))
    if _NEG_WORD_RE.search(body):
        findings.append(_finding(
            "mj_no_negation", "error",
            "text carries a negation word",
            "move the negated word into --no"))
    if re.search(r"\brealistic\b", body, re.IGNORECASE):
        findings.append(_finding(
            "mj_no_realistic", "warning",
            "text says 'realistic' instead of describing a real photo",
            "describe lens, film and natural light instead"))
    bad = _check_procedural(body)
    if bad:
        findings.append(_finding(
            "mj_no_procedural", "error",
            "procedural instruction %r in the text" % bad,
            "describe the picture; split the job into separate images"))
    if re.search(r"--\w+", body):
        findings.append(_finding(
            "mj_params_at_end", "error",
            "a parameter appears inside the descriptive text",
            "keep every --parameter after the description"))
    if tail:
        findings.extend(_check_param_tail(tail))
    for m in re.finditer(r"--profile\s+(\S+)", tail):
        if not _PROFILE_RE.match(m.group(1)):
            findings.append(_finding(
                "mj_profile_code", "error",
                "profile code %r is not a short code" % m.group(1),
                "use the code as shared, 3-12 letters/digits"))
    for m in re.finditer(r"--(?:stylize|s)\s+(-?\d+)", tail):
        value = int(m.group(1))
        if value < STYLIZE_MIN or value > STYLIZE_MAX:
            findings.append(_finding(
                "mj_stylize_range", "error",
                "--stylize %d is outside %d-%d"
                % (value, STYLIZE_MIN, STYLIZE_MAX),
                "400 is the safe middle, 700-1000 is dreamy"))
    for m in re.finditer(r"--(?:chaos|c)\s+(-?\d+)", tail):
        value = int(m.group(1))
        if value < CHAOS_MIN or value > CHAOS_MAX:
            findings.append(_finding(
                "mj_chaos_range", "error",
                "--chaos %d is outside %d-%d"
                % (value, CHAOS_MIN, CHAOS_MAX),
                "4-5 is light variation, 20-75 is strange"))
    body_stripped = body.rstrip().rstrip(".")
    if "." in body_stripped:
        findings.append(_finding(
            "mj_one_idea", "warning",
            "text holds more than one sentence",
            "one idea per prompt; split the rest into another image"))
    if body.lower().count(" and ") >= 4:
        findings.append(_finding(
            "mj_one_idea", "warning",
            "text chains many 'and' clauses",
            "trim the list; one idea, a few attributes"))
    return findings


def mj_prompt_check(plan_or_text):
    """Validate a Midjourney prompt against the study's rules.

    ``plan_or_text`` is a :func:`mj_prompt_plan` dict (or a dict
    with the same keys) or a raw prompt text string. Returns a list
    of findings, each ``{"rule", "severity", "message", "hint"}``;
    ``[]`` means the prompt follows the rules. Errors are the eight
    measurable checks — subject first, --ar present, --v present, no
    negation words in the text, no procedural instructions,
    parameters at the end, --stylize in range, --chaos in range —
    and warnings cover the word "realistic" and the one-idea shape.
    When the input carries an ``ok`` flag it must agree with the
    findings found.
    """
    if isinstance(plan_or_text, dict):
        findings = _check_plan(plan_or_text)
        if "ok" in plan_or_text and plan_or_text["ok"] is not None:
            expected = not [f for f in findings
                            if f["severity"] == "error"]
            if bool(plan_or_text["ok"]) != expected:
                findings.append(_finding(
                    "mj_ok_flag", "error",
                    "plan ok=%r disagrees with %d error(s)"
                    % (plan_or_text["ok"],
                       len([f for f in findings
                            if f["severity"] == "error"])),
                    "rebuild the plan so ok matches its findings"))
        return findings
    if isinstance(plan_or_text, str):
        return _check_text(plan_or_text)
    raise ValueError("mj_prompt_check takes a plan dict or a text string")


def mj_prompt_report(plan_or_text):
    """Full QA report for one Midjourney prompt: pass/fail, counts,
    findings."""
    findings = mj_prompt_check(plan_or_text)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"passed": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


if __name__ == "__main__":
    good = mj_prompt_plan(
        "a lighthouse keeper in a yellow raincoat",
        attributes=["weathered hands", "a brass lantern"],
        place="on a rocky cliff at dusk",
        lighting="soft window light from the tower lamp",
        style="in the style of an old illustration",
        camera="50mm lens, shallow depth of field",
        aspect_ratio="4:5", version="8.2", profiles=["8c4agcu"],
        stylize=400)
    print("good ok:", good["ok"], "violations:", good["violations"])
    print(good["prompt"])
    print("---")
    moved = mj_prompt_plan(
        "a lighthouse keeper, not photorealistic",
        aspect_ratio="4:5", version="8.2")
    print("moved:", moved["moved_to_no"], "->", moved["prompt"])
    print("---")
    try:
        mj_prompt_plan(
            "a lighthouse keeper",
            attributes=["use the reference photo for the jacket color"],
            aspect_ratio="4:5", version="8.2")
    except ValueError as err:
        print("procedural rejected:", err)
