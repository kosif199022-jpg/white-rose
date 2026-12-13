"""Tests for promo_writing (AI Gemini Prompts field-study copywriting).

Run: python3 -m pytest test_promo_writing.py
or: python3 test_promo_writing.py (via the shared runner below).
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from promo_writing import (
    BODY_LONG_CHARS,
    promo_check_report,
    promo_post_check,
    promo_post_plan,
    render_promo_post,
)


def _good(**over):
    kw = dict(
        title="Try this rainy cafe \U0001f447",
        image_description="Rain on the window, a warm cup on wood.",
        value="full image prompt, shared in the first comment",
        gate="comment", gate_keyword="RAIN",
        hashtags=["#aiphotography", "#coffeetime"],
        signature_hashtag="#aiphotography")
    kw.update(over)
    return promo_post_plan(**kw)


def _rules(plan):
    return [f["rule"] for f in promo_post_check(plan)]


def _errors(plan):
    return [f for f in promo_post_check(plan)
            if f["severity"] == "error"]


def test_good_plan_passes():
    plan = _good()
    assert plan["ok"] is True
    assert plan["violations"] == []
    assert plan["value"] not in plan["body"]
    assert plan["body"].rstrip().endswith("#aiphotography #coffeetime")


def test_follow_gate_needs_no_keyword():
    plan = _good(title="Follow for more winter scenes \U0001f447",
                 gate="follow", gate_keyword="")
    assert plan["ok"] is True
    assert plan["violations"] == []


def test_plan_rejects_empty_title():
    try:
        promo_post_plan("   ", gate="comment", gate_keyword="RAIN")
    except ValueError:
        return
    raise AssertionError("empty title must raise")


def test_plan_rejects_unknown_gate():
    try:
        promo_post_plan("Try this \U0001f447", gate="share",
                        gate_keyword="RAIN")
    except ValueError:
        return
    raise AssertionError("unknown gate must raise")


def test_plan_rejects_bad_value_location():
    try:
        promo_post_plan("Try this \U0001f447", gate="comment",
                        gate_keyword="RAIN", value_location="dm")
    except ValueError:
        return
    raise AssertionError("bad value_location must raise")


def test_plan_rejects_nonstring_keyword():
    try:
        promo_post_plan("Try this \U0001f447", gate="comment",
                        gate_keyword=7)
    except ValueError:
        return
    raise AssertionError("non-string keyword must raise")


def test_title_too_long_fires():
    plan = _good(title="This title keeps going and going past the hook "
                       "and past the cap")
    assert "promo_title_short" in _rules(plan)
    assert plan["ok"] is False


def test_title_multiline_fires():
    plan = _good(title="First line\nSecond line")
    assert "promo_title_short" in _rules(plan)


def test_two_asks_fire():
    plan = _good()
    plan["extra_asks"] = ("follow", "share")
    plan["violations"] = promo_post_check(plan)
    plan["ok"] = not [v for v in plan["violations"]
                      if v["severity"] == "error"]
    assert "promo_one_ask" in _rules(plan)
    assert plan["ok"] is False


def test_ask_line_two_verbs_fire():
    plan = _good(ask_line="Comment and follow for the prompt \U0001f447")
    assert "promo_one_ask" in _rules(plan)


def test_gate_keyword_multiword_fires():
    plan = _good(gate_keyword="snow fall")
    assert "promo_gate_keyword" in _rules(plan)
    assert plan["ok"] is False


def test_gate_keyword_too_long_fires():
    plan = _good(gate_keyword="CHRISTMASLIGHTS")
    assert "promo_gate_keyword" in _rules(plan)


def test_gate_keyword_missing_fires():
    plan = _good(gate_keyword="")
    assert "promo_gate_keyword" in _rules(plan)


def test_value_in_body_fires():
    plan = _good(value_location="body")
    assert "promo_value_hidden" in _rules(plan)
    assert plan["value"] in plan["body"]
    assert plan["ok"] is False


def test_hashtags_mid_body_fire():
    plan = _good(body_extra="more in the #flash post")
    assert "promo_hashtags_end" in _rules(plan)


def test_link_in_body_fires():
    plan = _good(body_extra="see https://example.invalid for details")
    assert "promo_no_link_price" in _rules(plan)
    assert plan["ok"] is False


def test_price_in_body_fires():
    plan = _good(body_extra="only $9 today")
    assert "promo_no_link_price" in _rules(plan)


def test_long_text_no_image_fires():
    plan = _good(has_image=False,
                 body_extra="word " * (BODY_LONG_CHARS // 5 + 10))
    assert "promo_long_text_image" in _rules(plan)
    assert plan["ok"] is False


def test_repost_fires():
    plan = _good(repost_of="last week's cafe post")
    assert "promo_no_verbatim_repost" in _rules(plan)
    assert plan["ok"] is False


def test_everyone_warning():
    plan = _good(hashtags=["#aiphotography", "#everyone"])
    hits = [f for f in promo_post_check(plan)
            if f["rule"] == "promo_no_everyone"]
    assert hits and hits[0]["severity"] == "warning"
    assert plan["ok"] is True


def test_no_hook_warning():
    plan = _good(title="A rainy cafe scene",
                 ask_line="The prompt is in the comments")
    hits = [f for f in promo_post_check(plan)
            if f["rule"] == "promo_hook"]
    assert hits and hits[0]["severity"] == "warning"


def test_no_scene_line_warning():
    plan = _good(image_description="")
    hits = [f for f in promo_post_check(plan)
            if f["rule"] == "promo_scene_line"]
    assert hits and hits[0]["severity"] == "warning"


def test_seasonal_missing_warning():
    plan = _good(seasonal_tie="Christmas")
    hits = [f for f in promo_post_check(plan)
            if f["rule"] == "promo_seasonal"]
    assert hits and hits[0]["severity"] == "warning"


def test_seasonal_present_passes():
    plan = _good(title="Try this Christmas cabin \U0001f447",
                 image_description="A cabin glows on Christmas night.",
                 gate_keyword="SNOW", seasonal_tie="Christmas")
    assert "promo_seasonal" not in _rules(plan)
    assert plan["ok"] is True


def test_signature_hashtag_missing_warning():
    plan = _good(hashtags=["#coffeetime"])
    hits = [f for f in promo_post_check(plan)
            if f["rule"] == "promo_signature_hashtag"]
    assert hits and hits[0]["severity"] == "warning"


def test_check_report_counts():
    report = promo_check_report(_good())
    assert report == {"passed": True, "errors": 0, "warnings": 0,
                      "findings": []}
    bad = _good(title="x" * 61)
    report = promo_check_report(bad)
    assert report["passed"] is False and report["errors"] >= 1


def test_raw_text_good_passes():
    text = ("Try this rainy cafe \U0001f447\n"
            "Rain on the window, a warm cup on wood.\n"
            "Comment RAIN for the prompt \U0001f447\n"
            "#aiphotography #coffeetime")
    assert promo_post_check(text) == []


def test_raw_text_bad_fires():
    text = ("Check this out and follow and comment and share\n"
            + "word " * 300 + "\n"
            + "#flash sale https://example.invalid $9\n"
            + "#everyone")
    rules = [f["rule"] for f in promo_post_check(text)]
    for want in ("promo_one_ask", "promo_hashtags_end",
                 "promo_no_link_price", "promo_long_text_image",
                 "promo_no_everyone"):
        assert want in rules, rules


def test_ok_flag_mismatch_fires():
    plan = _good()
    plan["ok"] = False
    assert "promo_ok_flag" in _rules(plan)


def test_check_rejects_bad_type():
    try:
        promo_post_check(42)
    except ValueError:
        return
    raise AssertionError("non-dict non-str input must raise")


def test_plan_deterministic():
    first = _good()
    second = _good()
    assert json.dumps(first, sort_keys=True, ensure_ascii=False) == \
        json.dumps(second, sort_keys=True, ensure_ascii=False)


def test_render_body_shape():
    plan = _good()
    body = render_promo_post(plan)
    lines = body.splitlines()
    assert lines[0] == plan["title"]
    assert lines[-1] == "#aiphotography #coffeetime"
    assert "Comment RAIN for the prompt" in body


def test_demo_proof_deterministic():
    from demo_promo_writing import build_proof
    png1, report1 = build_proof()
    png2, report2 = build_proof()
    assert hashlib.sha256(png1).hexdigest() == \
        hashlib.sha256(png2).hexdigest()
    assert report1 == report2
    assert report1["posts"][0]["ok"] is True
    assert report1["posts"][1]["ok"] is False
    assert report1["posts"][1]["errors"] == 9
    assert report1["posts"][2]["ok"] is True


if __name__ == "__main__":
    import traceback
    names = [n for n in sorted(dir()) if n.startswith("test_")]
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
    print(f"{len(names) - failed}/{len(names)} passed")
    raise SystemExit(1 if failed else 0)
