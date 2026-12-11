# -*- coding: utf-8 -*-
"""Tests for pen_director film governance (v2 additions).

Run: python3 -m pytest test_pen_director_v2.py
or: python3 test_pen_director_v2.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pen_director import (  # noqa: E402
    CARD_FIDELITY_MIN, CHARACTER_HOOKS, HISTORY_HOOKS,
    SEMANTIC_VOCABULARY, WORDS_PER_SECOND, beat_duration, check_card_fidelity,
    critique, direct, fact_first, script_timing,
    select_hook, semantic_annotate, story_grammar_check,
    three_question_shot_test, words_for_duration,
)


def test_semantic_vocabulary_is_26_words():
    assert len(SEMANTIC_VOCABULARY) == 26
    assert len(set(SEMANTIC_VOCABULARY)) == 26
    for word in ("hook", "paradox", "self-intro", "call-to-action",
                 "data", "number", "quote", "callback", "twist"):
        assert word in SEMANTIC_VOCABULARY


def test_semantic_vocabulary_matches_film_styles():
    from film_styles import SEMANTIC_VOCABULARY as STYLES_VOCAB
    assert tuple(SEMANTIC_VOCABULARY) == tuple(STYLES_VOCAB)


def test_history_hooks_nine():
    assert len(HISTORY_HOOKS) == 9
    for key in ("paradox", "hidden-cause", "what-if", "last-day",
                "small-thing", "nobody-knows", "number-hook", "mistake",
                "secret-room"):
        assert key in HISTORY_HOOKS
        assert HISTORY_HOOKS[key]["template"]
        assert HISTORY_HOOKS[key]["use_when"]


def test_character_hooks_five():
    assert len(CHARACTER_HOOKS) == 5
    assert set(CHARACTER_HOOKS) == {"A", "B", "C", "D", "E"}
    assert CHARACTER_HOOKS["A"]["name"] == "if-you"
    assert CHARACTER_HOOKS["C"]["name"] == "but-twist"
    assert CHARACTER_HOOKS["E"]["name"] == "payoff"


def test_select_hook_history_rules():
    assert select_hook("What if the fleet had turned back?")["hook"] == \
        "what-if"
    assert select_hook("300 ships sailed north")["hook"] == "number-hook"
    assert select_hook("The general's biggest mistake")["hook"] == "mistake"
    assert select_hook("A secret room behind the palace")["hook"] == \
        "secret-room"
    assert select_hook("The forgotten engineer of the dam")["hook"] == \
        "nobody-knows"
    assert select_hook("The king built a wall")["hook"] == "paradox"


def test_select_hook_character_rules():
    assert select_hook("If you miss this train", "character")["hook"] == "A"
    assert select_hook("Some people think it was luck",
                       "character")["hook"] == "B"
    assert select_hook("But the maps were wrong",
                       "character")["hook"] == "C"
    assert select_hook("Three examples prove it",
                       "character")["hook"] == "D"
    assert select_hook("That is the whole story",
                       "character")["hook"] == "E"


def test_select_hook_bad_kind_raises():
    try:
        select_hook("topic", kind="nope")
    except ValueError:
        return
    raise AssertionError("bad hook kind accepted")


def test_semantic_annotate_hard_rules():
    assert semantic_annotate("I am Wanli, a courier.")["main"] == \
        "self-intro"
    assert semantic_annotate("Like and subscribe for part two.")["main"] == \
        "call-to-action"
    assert semantic_annotate("Three million people crossed.")["labels"] \
        == ["data"]
    assert semantic_annotate("Luckily, the maps survived.")["main"] == \
        "callback"
    assert semantic_annotate("Was the dam ever finished?")["main"] == \
        "question"
    assert semantic_annotate("If you cross the river, beware.")["main"] == \
        "hook"


def test_semantic_annotate_only_closed_vocabulary():
    for sentence in ("I am Wanli.", "Like and subscribe.",
                     "Three ships sailed.", "Why did it fall?",
                     "A quiet day in the village."):
        ann = semantic_annotate(sentence)
        assert all(label in SEMANTIC_VOCABULARY
                   for label in ann["labels"])
        assert ann["main"] in SEMANTIC_VOCABULARY


def test_three_question_shot_test():
    out = three_question_shot_test({"product_match": True,
                                    "energy_ok": True,
                                    "stretch_is_slide": False})
    assert out["passed"] is True and out["failed"] == []
    bad = three_question_shot_test({"product_match": False,
                                    "energy_ok": True,
                                    "stretch_is_slide": True})
    assert bad["passed"] is False
    assert bad["failed"] == ["is-it-this-product",
                             "is-any-stretch-a-slide"]


def test_card_fidelity_threshold():
    assert CARD_FIDELITY_MIN == 0.55
    assert check_card_fidelity(True, 0.55)["status"] == "pass"
    assert check_card_fidelity(True, 0.9)["status"] == "pass"
    assert check_card_fidelity(True, 0.54)["status"] == "fail"
    assert check_card_fidelity(False, 0.99)["status"] == "fail"


def test_fact_first():
    facts = [{"claim": "The dam opened in 1970", "verified": True,
              "source": "official history"},
             {"claim": "A million people watched", "verified": False,
              "source": ""}]
    out = fact_first(facts)
    assert out["ok"] is False
    assert out["unverified"] == ["A million people watched"]
    good = fact_first(facts[:1])
    assert good["ok"] is True and good["unverified"] == []


def test_story_grammar_check():
    script = {
        "hook": "The king built a wall to keep the sea out forever today.",
        "beats": [{"text": "b1", "bigger": True},
                  {"text": "b2", "bigger": True},
                  {"text": "b3", "bigger": True}],
        "callback": "The sea kept the receipt.",
    }
    out = story_grammar_check(script)
    assert out["passed"] is True
    assert out["checks"]["hook_paradox_sentence"] is True
    short = dict(script, hook="Too short.")
    assert story_grammar_check(short)["checks"][
        "hook_paradox_sentence"] is False
    two_beats = dict(script, beats=script["beats"][:2])
    assert story_grammar_check(two_beats)["checks"][
        "escalation_beats"] is False
    no_callback = dict(script, callback="")
    assert story_grammar_check(no_callback)["checks"][
        "callback_twist"] is False


def test_script_beat_formula_3_7_words_per_second():
    assert WORDS_PER_SECOND == 3.7
    assert abs(beat_duration(37) - 10.0) < 1e-9
    assert abs(words_for_duration(10.0) - 37.0) < 1e-9
    timing = script_timing("one two three four five six seven")
    assert timing["words"] == 7
    assert abs(timing["seconds"] - 7 / 3.7) < 1e-9


def test_critique_shot_test_wiring():
    direction = direct("a man in his everyday grey shirt", "portrait",
                       shot_test={"product_match": True, "energy_ok": True,
                                  "stretch_is_slide": False})
    assert "shot_test" in direction
    result = critique({}, direction)
    aspects = {c["aspect"]: c["status"] for c in result["checks"]}
    assert aspects["is-it-this-product"] == "pass"
    assert aspects["energy-shape"] == "pass"
    assert aspects["is-any-stretch-a-slide"] == "pass"


def test_critique_shot_test_failure_revises():
    direction = direct("a man in his everyday grey shirt", "portrait",
                       shot_test={"product_match": False, "energy_ok": True,
                                  "stretch_is_slide": False})
    result = critique({}, direction)
    assert result["verdict"] == "revise"
    assert "is-it-this-product" in result["failed_aspects"]
    assert result["revised_prompt"] is not None
    assert "SHOT-TEST" in result["revised_prompt"]


def test_critique_card_fidelity_wiring():
    good = direct("a man in his everyday grey shirt", "portrait",
                  card_similarity=0.8)
    result = critique({}, good)
    aspects = {c["aspect"]: c["status"] for c in result["checks"]}
    assert aspects["card_fidelity"] == "pass"
    bad = direct("a man in his everyday grey shirt", "portrait",
                 card_similarity=0.4)
    result = critique({}, bad)
    assert result["verdict"] == "revise"
    assert "card_fidelity" in result["failed_aspects"]


def test_critique_fact_first_wiring():
    facts = [{"claim": "The dam opened in 1970", "verified": True,
              "source": "official history"}]
    direction = direct("a man in his everyday grey shirt", "portrait",
                       facts=facts)
    result = critique({}, direction)
    aspects = {c["aspect"]: c["status"] for c in result["checks"]}
    assert aspects["fact_first"] == "pass"
    bad_facts = [{"claim": "A million watched", "verified": False,
                  "source": ""}]
    direction = direct("a man in his everyday grey shirt", "portrait",
                       facts=bad_facts)
    result = critique({}, direction)
    assert result["verdict"] == "revise"
    assert "fact_first" in result["failed_aspects"]


def test_direct_and_critique_still_pass_without_film_options():
    direction = direct("a man in his everyday grey shirt", "portrait")
    result = critique({}, direction)
    # No film inputs: no film checks run, verdict from the image rules.
    aspects = [c["aspect"] for c in result["checks"]]
    assert "is-it-this-product" not in aspects
    assert "card_fidelity" not in aspects
    assert "fact_first" not in aspects


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
