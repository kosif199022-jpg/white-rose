"""Living Pen — promo_writing: promo-post copywriting from a field study.

Model: a field study of the public Facebook group "AI Gemini Prompts"
(575,000 members) — 64 posts and 143 comments read 2026-11-02 to
2026-12-08, distilled into 25 copywriting rules in
``teach/thinking/promo-writing-ai-gemini-prompts-field-study.md``.
Model only, original code: no post or comment text is copied here —
every example below is written fresh for this module.

What the study found, in one line: in that group promotion is not
selling at a price — it is trading a striking image for one small
interaction. The publisher shows one image, writes one short line,
and hides the value (the prompt) behind a single gate in the
comments. The posts that win are short (< 40 characters), carry one
ask, one easy keyword, hashtags stacked at the end, and no link or
price in the body at all (0 of 64 posts had either). The posts that
fail are long text with no image (1,300-1,600 characters, zero
engagement) or the same text reposted verbatim.

``promo_post_plan`` builds a validated plan for one promo post;
``promo_post_check`` validates a plan (or raw post text) against the
study's rules as measurable checks and returns findings;
``promo_check_report`` wraps them with pass/fail counts. The plan is
wired into :func:`film_check.check_storyboard` / ``check_report`` as
the opt-in ``promo`` argument, the same pattern as ``live_lyrics``
and ``lyric_gap_plan``.
"""

from __future__ import annotations

import re

__all__ = [
    "TITLE_MAX_CHARS",
    "BODY_LONG_CHARS",
    "BODY_VERY_LONG_CHARS",
    "GATE_KEYWORD_MAX_CHARS",
    "IMPERATIVE_VERBS",
    "REACH_HASHTAGS",
    "promo_post_plan",
    "render_promo_post",
    "promo_post_check",
    "promo_check_report",
]

# Measured bounds from the study (see the field-study lesson).
TITLE_MAX_CHARS = 60
# A body past this without an image reads as the long-text posts that
# got zero engagement in the study (1,300-1,600 characters, no image).
BODY_LONG_CHARS = 300
# Raw text this long, with no image attached, is the failing shape
# itself — the study's long posts sat at 1,300-1,600 characters.
BODY_VERY_LONG_CHARS = 1300
GATE_KEYWORD_MAX_CHARS = 12

IMPERATIVE_VERBS = (
    "try", "comment", "follow", "grab", "get", "tap", "drop", "save",
    "share", "ask", "see", "make", "create", "prompt", "check", "look",
    "watch", "download", "claim", "type", "write",
)
ASK_VERBS = ("comment", "follow", "share", "subscribe", "like")
# Reach hashtags the study flags as spam-smelling when stacked.
REACH_HASHTAGS = ("everyone", "followers", "highlights", "followme")

_LINK_RE = re.compile(r"https?://|www\.", re.IGNORECASE)
_PRICE_RE = re.compile(
    r"[$€£]\s?\d|\d\s?(USD|EUR|GBP|EGP)\b|price[:\s]|buy now|course",
    re.IGNORECASE)
_HASHTAG_RE = re.compile(r"#([A-Za-z0-9_]+)")
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z'\-]*")


def _norm_hashtags(hashtags):
    if hashtags is None:
        return ()
    if isinstance(hashtags, str):
        hashtags = [hashtags]
    out = []
    for tag in hashtags:
        tag = str(tag).strip()
        if not tag:
            continue
        if not tag.startswith("#"):
            tag = "#" + tag
        out.append(tag)
    return tuple(out)


def _ask_line(gate, gate_keyword, extra_asks):
    keyword = (gate_keyword or "").strip().upper()
    if gate == "comment":
        line = "Comment %s for the prompt" % keyword if keyword \
            else "Comment for the prompt"
    else:
        line = "Follow for the prompt"
    for extra in extra_asks:
        line += " and %s" % extra
    return line + " \U0001f447"


def promo_post_plan(title, image_description="", value="", gate="comment",
                    gate_keyword="", hashtags=(), seasonal_tie=None,
                    emoji_hook=None, has_image=True, signature_hashtag=None,
                    value_location="comments", repost_of=None,
                    body_extra="", ask_line=None):
    """Build a validated plan for one promo post.

    ``title`` is the one-line title (short, ideally an imperative verb
    plus a down-arrow cue). ``image_description`` is the short sensory
    description of the image shown first. ``value`` is the hidden value
    (the prompt, the link, the details) — it lives in the comments,
    never in the body, unless ``value_location`` is set to ``"body"``
    (the mistake the check then flags). ``gate`` is the single ask:
    ``"comment"`` (comment-gate, the common shape) or ``"follow"``
    (follow-gate, the rarer one); a second ask is recorded by
    setting ``extra_asks`` on the returned plan dict, and the check
    flags it. ``gate_keyword`` is the one easy word the audience
    comments.
    ``hashtags`` stack at the end of the rendered body.
    ``seasonal_tie`` names the occasion the post rides (Christmas,
    New Year …) and must appear in the title or the scene line.
    ``emoji_hook`` is the emoji that opens the title. ``has_image``
    must be True for any body longer than a line — long text with no
    image is the failing shape. ``signature_hashtag`` is the one
    field hashtag that should appear in most of the author's posts.
    ``repost_of`` names an earlier post this one repeats verbatim;
    set it only to record the repost the check then flags.
    ``body_extra`` is extra body text the author adds (a link or a
    price here is flagged). Returns the plan with the rendered
    ``body``, ``violations`` and ``ok``; plan only, renders nothing
    but the text. Raises ValueError on a wrong type, an empty title,
    an unknown gate or a ``value_location`` other than comments/body.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be a non-empty string")
    if gate not in ("comment", "follow"):
        raise ValueError("gate must be 'comment' or 'follow'")
    if value_location not in ("comments", "body"):
        raise ValueError("value_location must be 'comments' or 'body'")
    if not isinstance(gate_keyword, str):
        raise ValueError("gate_keyword must be a string")
    if not isinstance(image_description, str):
        raise ValueError("image_description must be a string")
    if not isinstance(value, str):
        raise ValueError("value must be a string")
    if not isinstance(body_extra, str):
        raise ValueError("body_extra must be a string")
    if seasonal_tie is not None and not isinstance(seasonal_tie, str):
        raise ValueError("seasonal_tie must be a string or None")
    if emoji_hook is not None and not isinstance(emoji_hook, str):
        raise ValueError("emoji_hook must be a string or None")
    if signature_hashtag is not None \
            and not isinstance(signature_hashtag, str):
        raise ValueError("signature_hashtag must be a string or None")
    if repost_of is not None and not isinstance(repost_of, str):
        raise ValueError("repost_of must be a string or None")
    if ask_line is not None and not isinstance(ask_line, str):
        raise ValueError("ask_line must be a string or None")

    title = title.strip()
    scene_line = image_description.strip()
    tags = _norm_hashtags(hashtags)
    signature = None
    if signature_hashtag:
        signature = signature_hashtag.strip()
        if not signature.startswith("#"):
            signature = "#" + signature
    if ask_line is None:
        ask_line = _ask_line(gate, gate_keyword, ())
    plan = {
        "kind": "promo_post",
        "title": title,
        "scene_line": scene_line,
        "image_description": scene_line,
        "has_image": bool(has_image),
        "gate": gate,
        "gate_keyword": gate_keyword.strip(),
        "extra_asks": (),
        "ask_line": ask_line.strip(),
        "value": value,
        "value_location": value_location,
        "hashtags": tags,
        "signature_hashtag": signature,
        "seasonal_tie": (seasonal_tie.strip() if seasonal_tie else None),
        "emoji_hook": (emoji_hook.strip() if emoji_hook else None),
        "repost_of": (repost_of.strip() if repost_of else None),
        "body_extra": body_extra.strip(),
        "body": "",
        "violations": [],
        "ok": None,
    }
    plan["body"] = render_promo_post(plan)
    plan["violations"] = promo_post_check(plan)
    plan["ok"] = not [v for v in plan["violations"]
                      if v["severity"] == "error"]
    return plan


def render_promo_post(plan):
    """Render the post body from a plan dict: title, scene line, the
    single ask line, the value only when it is (wrongly) placed in the
    body, any extra body text, then the hashtags stacked at the end.
    Pure text; renders nothing else.
    """
    parts = [plan["title"]]
    if plan.get("scene_line"):
        parts.append(plan["scene_line"])
    if plan.get("ask_line"):
        parts.append(plan["ask_line"])
    if plan.get("value_location") == "body" and plan.get("value"):
        parts.append(plan["value"])
    if plan.get("body_extra"):
        parts.append(plan["body_extra"])
    if plan.get("hashtags"):
        parts.append(" ".join(plan["hashtags"]))
    return "\n".join(parts)


def _finding(rule, severity, message, hint):
    return {"rule": rule, "severity": severity,
            "message": message, "hint": hint}


def _check_plan(plan):
    findings = []
    title = plan.get("title", "") or ""
    body = plan.get("body") or render_promo_post(plan)
    scene = plan.get("scene_line", "") or ""
    ask = plan.get("ask_line", "") or ""
    keyword = plan.get("gate_keyword", "") or ""
    tags = plan.get("hashtags") or ()
    gate = plan.get("gate", "comment")

    # Rule 2 — one short line: the winning posts are a single short
    # line; anything past the cap, or a title broken over two lines,
    # stops being a hook.
    if "\n" in title or len(title) > TITLE_MAX_CHARS:
        findings.append(_finding(
            "promo_title_short", "error",
            "title is %d characters (cap %d) or spans lines"
            % (len(title), TITLE_MAX_CHARS),
            "cut the title to one short line"))
    # Rules 3-4 — an imperative verb or a down-arrow cue: the hook
    # is a direct order plus a finger pointing at the comments.
    first_word = _WORD_RE.findall(title.lower())
    has_imperative = bool(first_word) and first_word[0] in IMPERATIVE_VERBS
    has_arrow = "\U0001f447" in title or "\U0001f447" in ask \
        or "\u2193" in title or "\u2193" in ask
    if not has_imperative and not has_arrow:
        findings.append(_finding(
            "promo_hook", "warning",
            "title has no imperative verb and no down-arrow cue",
            "open with a verb like Try or Comment, and point down"))
    # Rule 6 — exactly one ask: comment-gate OR follow-gate, never
    # comment + follow + share together.
    asks = [gate]
    for extra in plan.get("extra_asks") or ():
        asks.append(str(extra).strip().lower())
    asks = [a for a in asks if a]
    if len(set(asks)) > 1:
        findings.append(_finding(
            "promo_one_ask", "error",
            "post asks for %s — one ask only"
            % " + ".join(sorted(set(asks))),
            "keep the comment-gate or the follow-gate, not both"))
    ask_verbs = [v for v in ASK_VERBS
                 if re.search(r"\b%s\b" % v, ask, re.IGNORECASE)]
    if len(ask_verbs) > 1:
        findings.append(_finding(
            "promo_one_ask", "error",
            "ask line names %s — one ask only"
            % " + ".join(ask_verbs),
            "one ask per post: comment or follow, not both"))
    # Rule 7 — the gate keyword is one easy word: a single token,
    # letters only, short enough to type without thinking.
    if gate == "comment":
        if not keyword:
            findings.append(_finding(
                "promo_gate_keyword", "error",
                "comment-gate has no keyword",
                "pick one easy word for the audience to comment"))
        elif len(keyword.split()) > 1 or not keyword.isalpha() \
                or len(keyword) > GATE_KEYWORD_MAX_CHARS:
            findings.append(_finding(
                "promo_gate_keyword", "error",
                "gate keyword %r is not one easy word" % keyword,
                "one word, letters only, at most %d characters"
                % GATE_KEYWORD_MAX_CHARS))
    # Rule 5 — the value stays hidden: the prompt (or link, or
    # details) lives in the comments, never in the body.
    if plan.get("value_location") == "body" and plan.get("value"):
        findings.append(_finding(
            "promo_value_hidden", "error",
            "value is placed in the body instead of the comments",
            "move the value to a comment and keep the body a gate"))
    # Rule 11 — hashtags stack at the end, never inside sentences.
    if tags:
        body_before_tags = body
        tag_block = " ".join(tags)
        if tag_block and body.rstrip().endswith(tag_block):
            body_before_tags = body.rstrip()[:-len(tag_block)].rstrip()
        stray = _HASHTAG_RE.findall(body_before_tags)
        if stray:
            findings.append(_finding(
                "promo_hashtags_end", "error",
                "hashtags %s appear before the end block"
                % ", ".join("#" + t for t in stray[:3]),
                "move every hashtag into the trailing block"))
    # Rule 13 — no links or prices in the body while gated.
    if _LINK_RE.search(body):
        findings.append(_finding(
            "promo_no_link_price", "error",
            "body contains a link while the value is gated",
            "drop the link; the comments carry the value"))
    if _PRICE_RE.search(body):
        findings.append(_finding(
            "promo_no_link_price", "error",
            "body contains a price or a buy/course word",
            "this group shape sells attention, not a price"))
    # Rule 16 — no long text without an image: long text alone got
    # zero engagement in the study.
    if not plan.get("has_image", True) and len(body) > BODY_LONG_CHARS:
        findings.append(_finding(
            "promo_long_text_image", "error",
            "body is %d characters with no image" % len(body),
            "attach the image first, or cut the body to a line"))
    elif len(body) > BODY_LONG_CHARS:
        findings.append(_finding(
            "promo_long_text_image", "warning",
            "body is %d characters — short wins" % len(body),
            "cut the body; the image does the selling"))
    # Rule 20 — no verbatim repost: repeating the same post word for
    # word reads as spam.
    if plan.get("repost_of"):
        findings.append(_finding(
            "promo_no_verbatim_repost", "error",
            "post repeats %s verbatim" % plan["repost_of"],
            "rewrite the post; never repost it word for word"))
    # Rule 21 — reach hashtags smell of spam.
    reach = [t for t in tags
             if t.lstrip("#").lower() in REACH_HASHTAGS]
    if reach:
        findings.append(_finding(
            "promo_no_everyone", "warning",
            "reach hashtag %s reads as spam" % ", ".join(reach),
            "drop #everyone-style tags except rarely"))
    # Rule 8 — a short sensory description of the scene sells the
    # image before any ask.
    if not scene:
        findings.append(_finding(
            "promo_scene_line", "warning",
            "no scene line describes the image",
            "add one short sensory line before the ask"))
    # Rule 9 — a seasonal tie must actually appear in the post.
    seasonal = plan.get("seasonal_tie")
    if seasonal and seasonal.lower() not in (title + " " + scene).lower():
        findings.append(_finding(
            "promo_seasonal", "warning",
            "seasonal tie %r never appears in the post" % seasonal,
            "name the occasion in the title or the scene line"))
    # Rule 12 — one signature hashtag should recur across posts.
    signature = plan.get("signature_hashtag")
    if signature and signature not in tags:
        findings.append(_finding(
            "promo_signature_hashtag", "warning",
            "signature hashtag %s is missing from this post" % signature,
            "keep the field hashtag on every post"))
    return findings


def _check_text(text):
    findings = []
    lines = [ln for ln in text.splitlines() if ln.strip()]
    title = lines[0] if lines else ""
    if "\n" in title or len(title) > TITLE_MAX_CHARS:
        findings.append(_finding(
            "promo_title_short", "error",
            "title is %d characters (cap %d) or spans lines"
            % (len(title), TITLE_MAX_CHARS),
            "cut the title to one short line"))
    first_word = _WORD_RE.findall(title.lower())
    has_imperative = bool(first_word) and first_word[0] in IMPERATIVE_VERBS
    has_arrow = "\U0001f447" in text or "\u2193" in text
    if not has_imperative and not has_arrow:
        findings.append(_finding(
            "promo_hook", "warning",
            "title has no imperative verb and no down-arrow cue",
            "open with a verb like Try or Comment, and point down"))
    verbs = [v for v in ASK_VERBS
             if re.search(r"\b%s\b" % v, text, re.IGNORECASE)]
    if len(verbs) > 1:
        findings.append(_finding(
            "promo_one_ask", "error",
            "post asks for %s — one ask only" % " + ".join(verbs),
            "one ask per post: comment or follow, not both"))
    if not verbs:
        findings.append(_finding(
            "promo_one_ask", "warning",
            "post names no ask at all",
            "add one ask: comment a keyword, or follow"))
    tag_positions = [(m.start(), m.group(0))
                     for m in _HASHTAG_RE.finditer(text)]
    if tag_positions:
        stripped = text.rstrip()
        tail_start = stripped.rfind("\n")
        tail = stripped[tail_start + 1:] if tail_start >= 0 else stripped
        tail_tags = set(_HASHTAG_RE.findall(tail))
        stray = [t for _, t in tag_positions
                 if t.lstrip("#") not in tail_tags
                 or text.count(t) > tail.count(t)]
        if stray:
            findings.append(_finding(
                "promo_hashtags_end", "error",
                "hashtags %s appear before the end block"
                % ", ".join(sorted(set(stray))[:3]),
                "move every hashtag into the trailing block"))
    if _LINK_RE.search(text):
        findings.append(_finding(
            "promo_no_link_price", "error",
            "body contains a link while the value is gated",
            "drop the link; the comments carry the value"))
    if _PRICE_RE.search(text):
        findings.append(_finding(
            "promo_no_link_price", "error",
            "body contains a price or a buy/course word",
            "this group shape sells attention, not a price"))
    if len(text) > BODY_VERY_LONG_CHARS:
        findings.append(_finding(
            "promo_long_text_image", "error",
            "body is %d characters of bare text" % len(text),
            "long text with no image got zero engagement"))
    reach = [t for _, t in tag_positions
             if t.lstrip("#").lower() in REACH_HASHTAGS]
    if reach:
        findings.append(_finding(
            "promo_no_everyone", "warning",
            "reach hashtag %s reads as spam" % ", ".join(sorted(set(reach))),
            "drop #everyone-style tags except rarely"))
    return findings


def promo_post_check(plan_or_text):
    """Validate a promo post against the study's rules.

    ``plan_or_text`` is a :func:`promo_post_plan` dict (or a dict
    with the same keys) or a raw post text string. Returns a list of
    findings, each ``{"rule", "severity", "message", "hint"}``;
    ``[]`` means the post follows the rules. Errors are the seven
    measurable checks — title length, exactly one ask, one easy gate
    keyword, hashtags only at the end, no link/price in the body, no
    long text without an image, no verbatim repost — and warnings
    cover the hook, the scene line, the seasonal tie, reach hashtags
    and the signature hashtag. When the input carries an ``ok`` flag
    it must agree with the findings found.
    """
    if isinstance(plan_or_text, dict):
        findings = _check_plan(plan_or_text)
        if "ok" in plan_or_text and plan_or_text["ok"] is not None:
            expected = not [f for f in findings
                            if f["severity"] == "error"]
            if bool(plan_or_text["ok"]) != expected:
                findings.append(_finding(
                    "promo_ok_flag", "error",
                    "plan ok=%r disagrees with %d error(s)"
                    % (plan_or_text["ok"],
                       len([f for f in findings
                            if f["severity"] == "error"])),
                    "rebuild the plan so ok matches its findings"))
        return findings
    if isinstance(plan_or_text, str):
        return _check_text(plan_or_text)
    raise ValueError("promo_post_check takes a plan dict or a text string")


def promo_check_report(plan_or_text):
    """Full QA report for one promo post: pass/fail, counts, findings."""
    findings = promo_post_check(plan_or_text)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"passed": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


if __name__ == "__main__":
    good = promo_post_plan(
        "Try this snowy cabin \U0001f447",
        image_description="A wooden cabin glows amber under falling snow.",
        value="full image prompt, shared in the first comment",
        gate="comment", gate_keyword="SNOW",
        hashtags=["#aiphotography", "#winterlight"],
        seasonal_tie="Christmas")
    print("good ok:", good["ok"], "violations:", good["violations"])
    print(good["body"])
    print("---")
    bad = promo_post_plan(
        "This is a very long title that keeps going past the hook",
        image_description="",
        value="the whole prompt pasted here",
        gate="comment", gate_keyword="snow fall",
        hashtags=["#everyone"],
        value_location="body", has_image=False,
        body_extra="see https://example.invalid for $9")
    bad["extra_asks"] = ("follow", "share")
    bad["repost_of"] = "last week's cabin post"
    bad["body"] = render_promo_post(bad)
    bad["violations"] = promo_post_check(bad)
    bad["ok"] = not [v for v in bad["violations"]
                     if v["severity"] == "error"]
    print("bad ok:", bad["ok"])
    for v in bad["violations"]:
        print(" ", v["severity"], v["rule"], "-", v["message"])
