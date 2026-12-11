"""Tests for mj_prompt (Midjourney: Prompt Tricks field-study
prompt craft).

Run: python3 -m pytest test_mj_prompt.py
or: python3 test_mj_prompt.py (via the shared runner below).
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mj_prompt import (
    mj_prompt_check,
    mj_prompt_plan,
    mj_prompt_report,
    render_mj_prompt,
)


def _good(**over):
    kw = dict(
        subject="a blacksmith at his forge",
        attributes=["soot on his forearms", "a glowing horseshoe"],
        place="in a stone workshop at night",
        lighting="orange firelight from the coals",
        style="in the style of an old illustration",
        camera="50mm lens, shallow depth of field",
        aspect_ratio="4:5", version="8.2", profiles=["8c4agcu"],
        stylize=400)
    kw.update(over)
    return mj_prompt_plan(**kw)


def _rules(plan_or_text):
    return [f["rule"] for f in mj_prompt_check(plan_or_text)]


def _errors(plan_or_text):
    return [f for f in mj_prompt_check(plan_or_text)
            if f["severity"] == "error"]


def test_good_plan_passes():
    plan = _good()
    assert plan["ok"] is True
    assert plan["violations"] == []
    assert plan["prompt"].startswith("a blacksmith at his forge")
    assert "--ar 4:5" in plan["prompt"]
    assert "--v 8.2" in plan["prompt"]
    assert "--profile 8c4agcu" in plan["prompt"]
    assert "--stylize 400" in plan["prompt"]


def test_param_order():
    plan = mj_prompt_plan(
        "a lighthouse keeper",
        aspect_ratio="16:9", version="6.0", profiles=["yn5ks8p"],
        stylize=250, chaos=5, raw=True, exclusions=["crowds"])
    prompt = plan["prompt"]
    order = ["--ar 16:9", "--v 6.0", "--profile yn5ks8p",
             "--stylize 250", "--chaos 5", "--raw", "--no crowds"]
    idx = [prompt.index(part) for part in order]
    assert idx == sorted(idx)


def test_negation_moves_to_no():
    plan = mj_prompt_plan(
        "a lighthouse keeper, not photorealistic",
        aspect_ratio="4:5", version="8.2")
    assert plan["moved_to_no"] == ("photorealistic",)
    assert "photorealistic" not in plan["text"]
    assert plan["prompt"].endswith("--no photorealistic")
    assert plan["ok"] is True


def test_without_moves_to_no():
    plan = mj_prompt_plan(
        "a snowy cabin without people",
        aspect_ratio="4:5", version="8.2")
    assert "people" in plan["exclusions"]
    assert "--no people" in plan["prompt"]


def test_procedural_rejected():
    try:
        mj_prompt_plan(
            "a lighthouse keeper",
            attributes=["use the reference photo for the jacket color"],
            aspect_ratio="4:5", version="8.2")
    except ValueError as err:
        assert "procedural" in str(err)
    else:
        raise AssertionError("procedural instruction was accepted")


def test_procedural_make_sure_rejected():
    try:
        mj_prompt_plan(
            "a lighthouse keeper",
            attributes=["make sure the jacket is red"],
            aspect_ratio="4:5", version="8.2")
    except ValueError as err:
        assert "procedural" in str(err)
    else:
        raise AssertionError("procedural instruction was accepted")


def test_bad_ar_rejected():
    try:
        mj_prompt_plan("a lighthouse keeper", aspect_ratio="wide",
                       version="8.2")
    except ValueError as err:
        assert "aspect_ratio" in str(err)
    else:
        raise AssertionError("bad aspect ratio was accepted")


def test_bad_version_rejected():
    try:
        mj_prompt_plan("a lighthouse keeper", aspect_ratio="4:5",
                       version="latest")
    except ValueError as err:
        assert "version" in str(err)
    else:
        raise AssertionError("bad version was accepted")


def test_bad_profile_rejected():
    try:
        mj_prompt_plan("a lighthouse keeper", aspect_ratio="4:5",
                       version="8.2", profiles=["not a code!"])
    except ValueError as err:
        assert "profile" in str(err)
    else:
        raise AssertionError("bad profile code was accepted")


def test_stylize_out_of_range_rejected():
    try:
        mj_prompt_plan("a lighthouse keeper", aspect_ratio="4:5",
                       version="8.2", stylize=1500)
    except ValueError as err:
        assert "stylize" in str(err)
    else:
        raise AssertionError("stylize 1500 was accepted")


def test_chaos_out_of_range_rejected():
    try:
        mj_prompt_plan("a lighthouse keeper", aspect_ratio="4:5",
                       version="8.2", chaos=150)
    except ValueError as err:
        assert "chaos" in str(err)
    else:
        raise AssertionError("chaos 150 was accepted")


def test_template_slots_fill():
    plan = mj_prompt_plan(
        "a [character] in [pose]",
        attributes=["a [color] cloak"],
        aspect_ratio="4:5", version="8.2",
        slots={"character": "fox", "pose": "mid-leap",
               "color": "ember orange"})
    assert "[character]" not in plan["prompt"]
    assert "a fox in mid-leap" in plan["text"]
    assert "a ember orange cloak" in plan["text"]
    assert plan["ok"] is True


def test_template_unresolved_slot_rejected():
    try:
        mj_prompt_plan(
            "a [character] in [pose]",
            aspect_ratio="4:5", version="8.2",
            slots={"character": "fox"})
    except ValueError as err:
        assert "pose" in str(err)
    else:
        raise AssertionError("unfilled slot was accepted")


def test_permutations():
    plan = mj_prompt_plan(
        "a lighthouse keeper",
        aspect_ratio="4:5", version="8.2",
        versions=("6.0", "7", "8.2"))
    assert len(plan["permutations"]) == 3
    assert "--v 6.0" in plan["permutations"][0]
    assert "--v 7" in plan["permutations"][1]
    assert "--v 8.2" in plan["permutations"][2]
    assert plan["ok"] is True


def test_missing_ar_fires():
    plan = _good(aspect_ratio=None)
    assert "mj_ar_present" in _rules(plan)
    assert plan["ok"] is False


def test_missing_version_fires():
    plan = _good(version=None)
    assert "mj_version_present" in _rules(plan)
    assert plan["ok"] is False


def test_raw_text_negation_fires():
    text = ("a lighthouse keeper, not photorealistic "
            "--ar 4:5 --v 8.2")
    assert "mj_no_negation" in _rules(text)
    assert _errors(text)


def test_raw_text_realistic_warning():
    text = ("a realistic lighthouse keeper, 50mm lens "
            "--ar 4:5 --v 8.2")
    findings = mj_prompt_check(text)
    assert [f for f in findings if f["rule"] == "mj_no_realistic"
            and f["severity"] == "warning"]
    assert not _errors(text)


def test_raw_text_procedural_fires():
    text = ("a lighthouse keeper, use the reference photo for the "
            "jacket color --ar 4:5 --v 8.2")
    assert "mj_no_procedural" in _rules(text)


def test_raw_text_params_mixed_fires():
    text = "a lighthouse keeper --ar 4:5 in a storm --v 8.2"
    assert "mj_params_at_end" in _rules(text)


def test_raw_text_stylize_range_fires():
    text = "a lighthouse keeper --ar 4:5 --v 8.2 --stylize 1500"
    assert "mj_stylize_range" in _rules(text)


def test_raw_text_chaos_range_fires():
    text = "a lighthouse keeper --ar 4:5 --v 8.2 --chaos 150"
    assert "mj_chaos_range" in _rules(text)


def test_raw_text_missing_ar_v_fire():
    text = "a lighthouse keeper, soft window light"
    rules = _rules(text)
    assert "mj_ar_present" in rules
    assert "mj_version_present" in rules


def test_one_idea_warning():
    text = ("a lighthouse keeper stands on the cliff. He waves at "
            "a passing ship. --ar 4:5 --v 8.2")
    findings = mj_prompt_check(text)
    assert [f for f in findings if f["rule"] == "mj_one_idea"
            and f["severity"] == "warning"]


def test_subject_first_fires():
    plan = _good()
    plan = dict(plan)
    plan["text"] = "in a stone workshop at night, a blacksmith"
    plan["prompt"] = render_mj_prompt(plan)
    plan["violations"] = mj_prompt_check(plan)
    plan["ok"] = not _errors(plan)
    assert "mj_subject_first" in _rules(plan)


def test_ok_flag_mismatch_fires():
    plan = _good()
    plan = dict(plan)
    plan["ok"] = False
    assert "mj_ok_flag" in _rules(plan)


def test_check_rejects_bad_type():
    try:
        mj_prompt_check(42)
    except ValueError:
        pass
    else:
        raise AssertionError("non-plan non-text was accepted")


def test_plan_deterministic():
    first = _good()
    second = _good()
    assert first["prompt"] == second["prompt"]
    assert first["violations"] == second["violations"]


def test_render_shape():
    plan = _good()
    prompt = render_mj_prompt(plan)
    text, tail = prompt.split(" --", 1)
    assert text.startswith("a blacksmith")
    assert tail.startswith("ar 4:5")


def test_report_counts():
    good = mj_prompt_report(_good())
    assert good["passed"] is True
    assert good["errors"] == 0
    bad = mj_prompt_report(
        "a lighthouse keeper, not photorealistic --stylize 1500")
    assert bad["passed"] is False
    assert bad["errors"] == 4


def test_reference_leads_text():
    plan = mj_prompt_plan(
        "a lighthouse keeper",
        aspect_ratio="4:5", version="8.2",
        reference="https://example.invalid/ref.jpg")
    assert plan["prompt"].startswith(
        "https://example.invalid/ref.jpg a lighthouse keeper")


def test_finding_is_single_source():
    # Audit 2026-12-08 (run 6/6): mj_prompt carried a byte-identical
    # copy of promo_writing._finding. Single source now: the same
    # function object, re-exported (caption_safe_box precedent).
    import promo_writing

    import mj_prompt
    assert mj_prompt._finding is promo_writing._finding
    assert mj_prompt._finding("r", "error", "m", "h") == {
        "rule": "r", "severity": "error", "message": "m", "hint": "h"}


def test_demo_proof_deterministic():
    import demo_mj_prompt
    png1, report1 = demo_mj_prompt.build_proof()
    png2, report2 = demo_mj_prompt.build_proof()
    assert hashlib.sha256(png1).hexdigest() == \
        hashlib.sha256(png2).hexdigest()
    assert report1 == report2
    assert report1["prompts"][0]["ok"] is True
    assert report1["prompts"][1]["ok"] is False
    assert report1["prompts"][1]["errors"] == 5
    assert report1["prompts"][2]["ok"] is True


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
