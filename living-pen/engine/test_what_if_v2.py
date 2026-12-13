"""Tests for the What If episode formula (kelano86/what-if-animation
model, MIT — model + numbers only, no code copied).

Run: python3 -m pytest test_what_if_v2.py
or: python3 test_what_if_v2.py
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_check import check_report, what_if_stills_check  # noqa: E402
from film_pipeline import Shot, Storyboard  # noqa: E402
from pen_director import (  # noqa: E402
    WHAT_IF_BEATS, WHAT_IF_CUTS_PER_MIN, WHAT_IF_WPS,
    what_if_check, what_if_episode_plan, what_if_title_text,
)

TOPIC = "What if you could copy and paste anything?"
DEMOS = ["Copy a cookie. Paste. Free cookies, forever.",
         "Copy your homework. Paste. Done.",
         "Copy your best friend. Paste. Okay, that's weird."]
TURN = ("One catch: a copy can't come from nothing. One cookie, made "
        "from pure energy, needs every power plant on Earth running "
        "for over ten minutes. That's real.")
FACT = {
    "claim": "One cookie made from pure energy needs every power "
             "plant on Earth running for over ten minutes.",
    "working": "A 30 g cookie: E = mc^2 = 2.70e15 J. World "
               "electricity, 29,925 TWh in 2023 = 3.4e12 W on average. "
               "2.70e15 / 3.4e12 = about 13 minutes.",
    "source": "mass-energy equivalence; Ember, Global Electricity "
              "Review 2024",
}


def _good_plan():
    return what_if_episode_plan(TOPIC, "Copy", DEMOS, TURN, fact=FACT)


def _board(plan):
    shots = [Shot(shot_id=s["shot_id"], description=s["description"],
                  duration=s["duration"], transition=s["transition"],
                  camera=dict(s["camera"]), notes=s["notes"],
                  poster=s["poster"]) for s in plan["shots"]]
    return Storyboard(title="copy-paste", shots=shots)


def test_beats_are_seven():
    assert len(WHAT_IF_BEATS) == 7
    names = [b["name"] for b in WHAT_IF_BEATS]
    assert names[0] == "cold open"
    assert names[1] == "premise"
    assert names[3] == "not-so-fun"
    assert names[6] == "cliffhanger"


def test_plan_word_count_and_duration():
    plan = _good_plan()
    assert plan["words"] == 63
    assert abs(plan["duration_s"] - 63 / WHAT_IF_WPS) < 0.01
    assert 15.0 <= plan["duration_s"] <= 25.0


def test_plan_title_card():
    plan = _good_plan()
    assert plan["title_card"] == ["WHAT IF YOU COULD",
                                  "COPY AND PASTE ANYTHING?"]
    assert what_if_title_text(plan) == ("WHAT IF YOU COULD",
                                        "COPY AND PASTE ANYTHING?")


def test_plan_script_beats():
    plan = _good_plan()
    assert len(plan["script"]) == 7
    assert plan["script"][0]["beat"].startswith("1 cold open")
    assert plan["script"][3]["beat"].startswith("2 the premise")
    assert plan["script"][5]["beat"].startswith("4 the turn")
    assert plan["script"][6]["text"] == "So where are yours coming from?"


def test_plan_science_field():
    plan = _good_plan()
    assert plan["science"]["claim"].startswith("One cookie")
    assert plan["science"]["source"].startswith("mass-energy")


def test_plan_shots_split_demos_and_vary():
    plan = _good_plan()
    shots = plan["shots"]
    assert len(shots) == 10  # 3 demos x 2 + title + fun + turn + closing
    assert shots[0]["shot_id"] == "demo1-setup"
    assert shots[1]["shot_id"] == "demo1-payoff"
    assert shots[1]["description"] == "Paste. Free cookies, forever."
    assert shots[6]["shot_id"] == "title-card"
    assert shots[6]["camera"]["title_card"] is True
    assert shots[6]["poster"] is True
    assert shots[8]["shot_id"] == "turn"
    assert shots[8]["camera"]["set"] == "schematic"
    for a, b in zip(shots, shots[1:]):
        assert (a["camera"]["size"], a["camera"]["angle"]) != \
            (b["camera"]["size"], b["camera"]["angle"])
    # Cuts land 2 frames before the cue word at 30 fps.
    assert shots[0]["cut_s"] is None
    assert abs(shots[1]["cut_s"]
               - (shots[0]["duration"] - 2 / 30.0)) < 0.002


def test_plan_shots_carry_set_costume_foreground():
    plan = _good_plan()
    fg = [s for s in plan["shots"] if s["camera"]["foreground"]]
    assert len(fg) * 3 >= len(plan["shots"])  # about a third
    for shot in plan["shots"]:
        assert shot["camera"]["costume"] == "pip-everyday"
        assert shot["camera"]["set"] in ("home", "schematic")


def test_plan_deterministic():
    a = _good_plan()
    b = _good_plan()
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_plan_rejects_bad_inputs():
    try:
        what_if_episode_plan(TOPIC, "Copy", DEMOS[:2], TURN, fact=FACT)
    except ValueError:
        pass
    else:
        raise AssertionError("two demos accepted")
    try:
        what_if_episode_plan(TOPIC, "Copy", DEMOS, TURN, fact=FACT,
                             title_power="COPY AND PASTE ANYTHING AT ALL")
    except ValueError:
        pass
    else:
        raise AssertionError("five-word title power accepted")
    try:
        what_if_episode_plan("", "Copy", DEMOS, TURN, fact=FACT)
    except ValueError:
        pass
    else:
        raise AssertionError("empty topic accepted")


def test_check_passes_good_plan():
    assert what_if_check(_good_plan()) == []


def test_check_flags_missing_power_word():
    plan = _good_plan()
    plan["script"][0]["text"] = "You knock your coffee off the desk."
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "power_word" in rules


def test_check_flags_word_count():
    plan = _good_plan()
    plan["words"] = 30
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "word_count" in rules


def test_check_flags_turn_without_number_or_real():
    plan = _good_plan()
    plan["script"][5]["text"] = "One catch: it costs you something."
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "turn" in rules
    plan2 = _good_plan()
    plan2["script"][5]["text"] = ("One catch: it costs ten power plants. "
                                  "No source for that.")
    rules2 = [f["rule"] for f in what_if_check(plan2)]
    assert "turn" in rules2  # number present, "That's real." missing


def test_check_flags_resolution_closing():
    plan = _good_plan()
    plan["script"][6]["text"] = "And they all lived happily ever after."
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "closing" in rules


def test_check_flags_missing_science():
    plan = _good_plan()
    plan["science"] = {"claim": "", "working": "", "source": ""}
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "science" in rules


def test_check_flags_same_size_neighbours():
    plan = _good_plan()
    plan["shots"][1]["camera"]["size"] = plan["shots"][0]["camera"]["size"]
    plan["shots"][1]["camera"]["angle"] = \
        plan["shots"][0]["camera"]["angle"]
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "shot_variety" in rules


def test_check_flags_slow_opening():
    plan = _good_plan()
    for shot in plan["shots"]:
        if shot["beat"] == "1 cold open":
            shot["duration"] = 30.0
    rules = [f["rule"] for f in what_if_check(plan)]
    assert "pace" in rules


def test_check_flags_long_sentence():
    plan = _good_plan()
    plan["script"][0]["text"] = ("Copy a cookie and then copy another "
                                 "cookie and then copy a third cookie.")
    levels = [(f["rule"], f["level"]) for f in what_if_check(plan)]
    assert ("sentence_length", "warning") in levels


def test_stills_check_passes_good_board():
    result = what_if_stills_check(_board(_good_plan()))
    assert result["passed"] is True
    assert result["checks"] == []
    assert len(result["manual"]) == 6  # points 3, 4, 6, 7, 8, 11


def test_stills_check_flags_same_size_neighbours():
    plan = _good_plan()
    plan["shots"][1]["camera"]["size"] = plan["shots"][0]["camera"]["size"]
    plan["shots"][1]["camera"]["angle"] = \
        plan["shots"][0]["camera"]["angle"]
    result = what_if_stills_check(_board(plan))
    assert result["passed"] is False
    assert any(c["point"] == 2 and c["level"] == "error"
               for c in result["checks"])


def test_stills_check_flags_costume_change_and_text():
    plan = _good_plan()
    plan["shots"][1]["camera"]["costume"] = "pip-party"
    plan["shots"][2]["notes"] = "text: HA HA"
    result = what_if_stills_check(_board(plan))
    points = {c["point"] for c in result["checks"]
              if c["level"] == "error"}
    assert points == {9, 10}


def test_stills_check_flags_missing_size():
    plan = _good_plan()
    for shot in plan["shots"]:
        shot["camera"].pop("size")
        shot["camera"].pop("angle")
    result = what_if_stills_check(_board(plan))
    assert any(c["point"] == 2 and c["level"] == "warning"
               for c in result["checks"])


def test_stills_check_empty_description():
    plan = _good_plan()
    plan["shots"][0]["description"] = ""
    result = what_if_stills_check(_board(plan))
    assert any(c["point"] == 1 and c["level"] == "error"
               for c in result["checks"])


def test_check_report_wiring():
    board = _board(_good_plan())
    plain = check_report(board)
    assert plain["passed"] is True
    assert plain["errors"] == 0
    with_what_if = check_report(board, what_if=True)
    assert with_what_if["passed"] is True
    assert with_what_if["errors"] == 0
    bad = copy.deepcopy(_good_plan())
    bad["shots"][1]["camera"]["size"] = bad["shots"][0]["camera"]["size"]
    bad["shots"][1]["camera"]["angle"] = \
        bad["shots"][0]["camera"]["angle"]
    bad_report = check_report(_board(bad), what_if=True)
    assert bad_report["passed"] is False
    assert bad_report["errors"] == 1
    assert bad_report["findings"][0]["rule"] == "what_if_stills"
    # Without the flag the same board passes (opt-in wiring).
    assert check_report(_board(bad))["passed"] is True


def test_opening_pace_meets_genre():
    plan = _good_plan()
    cold = [s for s in plan["shots"] if s["beat"] == "1 cold open"]
    total = sum(s["duration"] for s in cold)
    cpm = 60.0 * len(cold) / total
    assert cpm >= WHAT_IF_CUTS_PER_MIN


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
