"""Tests for film_typography (lyric / caption typography rules).

Run: python3 -m pytest test_film_typography.py
or: python3 test_film_typography.py (via the shared runner below).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_typography import (
    ASS_MAX_DRIFT_MS,
    KARAOKE_HIGHLIGHT,
    KASHIDA_ADVANCE_EM,
    KASHIDA_CONTRAST,
    KASHIDA_DOT_SHIFT,
    KASHIDA_FREQUENCY,
    LYRICS_SCROLL_ACTIVE_Y_PX,
    LYRICS_SCROLL_TRAVEL_PX,
    apply_karaoke_update,
    arabic_copy_check,
    arabic_copy_plan,
    arabic_copy_report,
    arabic_copy_text,
    ARABIC_KINETIC_FORBIDDEN_MOTIONS,
    arabic_kinetic_check,
    arabic_kinetic_plan,
    arabic_kinetic_report,
    arabic_kinetic_text,
    LYRIC_ALIGN_SOURCES,
    LYRIC_FILL_LIFT_PX,
    lyric_align_check,
    lyric_align_plan,
    lyric_align_report,
    lyric_align_text,
    lyric_fill_frame,
    LYRIC_STORY_PRESETS,
    lyric_story_check,
    lyric_story_coverage,
    lyric_story_plan,
    lyric_story_report,
    lyric_story_text,
    RTL_MAX_SWITCHES,
    rtl_caption_check,
    rtl_caption_ffmpeg_text,
    rtl_caption_plan,
    rtl_caption_report,
    rtl_caption_text,
    rtl_visual_order,
    SHADDA_LIGATURES,
    TASHKEEL_EXTENSION_MARKS,
    TASHKEEL_MARKS,
    is_tashkeel_mark,
    shadda_ligature,
    tashkeel_check,
    tashkeel_mark_name,
    tashkeel_plan,
    tashkeel_report,
    tashkeel_text,
    ARABIC_SHAPING_TARGETS,
    arabic_shaping_conformance_check,
    arabic_shaping_conformance_plan,
    arabic_shaping_conformance_report,
    arabic_shaping_conformance_text,
    ass_export_check,
    ass_karaoke_export,
    ass_karaoke_line,
    ass_time_cs,
    caption_band_9_16,
    caption_qc_plan,
    caption_safe_box,
    check_film_captions,
    check_karaoke_timing,
    clean_caption,
    detect_even_split,
    justify_arabic_check,
    justify_arabic_line,
    karaoke_frame,
    karaoke_triples,
    kinetic_phrase_check,
    live_lyrics_check,
    live_lyrics_frame,
    live_lyrics_plan,
    measure_arabic_width,
    min_type_px,
    page_words,
    plain_subtitle,
    pop_scale,
    read_time_s,
    subtitle_format_loss_plan,
    subtitle_min_px,
    validate_caption,
    wrap_caption,
)
from living_pen.calligraphy import TATWEEL, kashida_slots

_LINES = ["Hold on", "Stay with me", "Through the night",
          "We will find", "The morning light", "Together"]


def test_wrap_caption_basic():
    lines = wrap_caption("one two three four five six seven eight nine ten")
    assert lines == ["one two three four five six seven eight",
                     "nine ten"]
    assert all(len(line) <= 42 for line in lines)


def test_wrap_caption_last_word_stretch():
    # 40 chars + 5-char word = 46: stretches to 46 rather than a lone line.
    lines = wrap_caption("x" * 40 + " " + "y" * 5)
    assert lines == ["x" * 40 + " " + "y" * 5]
    # 40 chars + 11-char word = 52: too far, stays two lines.
    lines = wrap_caption("x" * 40 + " " + "y" * 11)
    assert len(lines) == 2


def test_clean_caption_stutter_and_cutoff():
    assert clean_caption("pro-product is es-- uuum") == "product is"


def test_clean_caption_drawn_out_filler():
    assert clean_caption("hããã da-da, hello") == "da, hello"


def test_clean_caption_self_correction():
    assert clean_caption("get a, an appointment") == "get an appointment"


def test_clean_caption_keeps_voice():
    assert clean_caption("um, this is fine") == "um, this is fine"


def test_plain_subtitle_no_punctuation():
    assert plain_subtitle("Hello, world! It's 3.5 o'clock.") == \
        "Hello world Its 3.5 oclock"


def test_plain_subtitle_hyphen_becomes_space():
    assert plain_subtitle("well-known fact") == "well known fact"


def test_page_words_max_four():
    words = [("a", 0.0, 0.2), ("b", 0.3, 0.5), ("c", 0.6, 0.8),
             ("d", 0.9, 1.1), ("e", 1.2, 1.4)]
    pages = page_words(words)
    assert len(pages) == 2
    assert [w[0] for w in pages[0]] == ["a", "b", "c", "d"]
    assert [w[0] for w in pages[1]] == ["e"]


def test_page_words_gap_breaks_page():
    words = [("a", 0.0, 0.2), ("b", 0.8, 1.0)]
    assert len(page_words(words)) == 2


def test_detect_even_split():
    even = [("hello", 0.0, 0.5), ("world", 0.5, 1.0),
            ("again", 1.0, 1.5)]
    assert detect_even_split(even) is True
    uneven = [("hello", 0.0, 0.3), ("world", 0.3, 1.0),
              ("again", 1.0, 1.2)]
    assert detect_even_split(uneven) is False
    assert detect_even_split([("only", 0.0, 0.5)]) is False
    assert detect_even_split([]) is False


def test_check_karaoke_timing_even_split():
    words = [("hello", 0.0, 0.5), ("world", 0.5, 1.0)]
    violations = check_karaoke_timing(words)
    assert any("even-split" in v for v in violations)


def test_check_karaoke_timing_overlap_and_zero():
    words = [("a", 0.0, 0.6), ("b", 0.5, 0.9), ("c", 1.0, 1.0)]
    violations = check_karaoke_timing(words)
    assert any("before the previous word ends" in v for v in violations)
    assert any("zero/negative duration" in v for v in violations)


def test_check_karaoke_timing_clean():
    words = [("hello", 0.0, 0.3), ("world", 0.3, 0.9)]
    assert check_karaoke_timing(words) == []


def test_pop_scale_starts_at_0_6_and_settles():
    assert pop_scale(0.0) == 0.6
    assert pop_scale(10.0) == 1.0
    assert pop_scale(0.35) == 1.0


def test_pop_scale_overshoots():
    assert pop_scale(0.2) > 1.0


def test_karaoke_frame():
    words = [("hello", 0.0, 0.5), ("world", 0.5, 1.0)]
    frame = karaoke_frame(words, 0.1)
    assert frame["word"] == "hello"
    assert frame["index"] == 0
    assert frame["highlight"] == KARAOKE_HIGHLIGHT
    assert frame["scale"] > 0.6
    assert karaoke_frame(words, 0.5)["word"] == "world"
    assert karaoke_frame(words, 1.5) is None


def test_min_type_px():
    assert abs(min_type_px(1920) - 57.6) < 1e-9
    assert abs(min_type_px(1080) - 32.4) < 1e-9


def test_subtitle_min_px():
    assert abs(subtitle_min_px(1080) - 56.16) < 1e-9
    assert abs(subtitle_min_px(1920) - 99.84) < 1e-9


def test_caption_safe_box():
    assert caption_safe_box(1080, 1920) == (90.0, 260.0, 900.0, 1400.0)


def test_caption_band_9_16():
    assert caption_band_9_16(1920) == (1056.0, 1344.0)


def test_read_time_s():
    assert abs(read_time_s(6) - 2.6) < 1e-9
    assert read_time_s(1) == 1.5


def test_validate_caption_clean():
    caption = {"text": "hello world", "start_s": 0.0, "end_s": 2.0,
               "font_size_px": 60, "last_word_end_s": 1.5,
               "x": 140, "y": 1560, "w": 800, "h": 60}
    assert validate_caption(caption) == []


def test_validate_caption_long_line():
    caption = {"text": "x" * 43, "start_s": 0.0, "end_s": 2.0}
    assert any("43 chars" in v for v in validate_caption(caption))


def test_validate_caption_too_short():
    caption = {"text": "hi", "start_s": 0.0, "end_s": 0.5}
    assert any("0.50s" in v for v in validate_caption(caption))


def test_validate_caption_missing_tail():
    caption = {"text": "hi", "start_s": 0.0, "end_s": 1.1,
               "last_word_end_s": 1.0}
    assert any("tail" in v for v in validate_caption(caption))


def test_validate_caption_type_too_small():
    caption = {"text": "hi", "start_s": 0.0, "end_s": 2.0,
               "font_size_px": 40}
    assert any("under 3%" in v for v in validate_caption(caption))


def test_validate_caption_outside_safe_box():
    caption = {"text": "hi", "start_s": 0.0, "end_s": 2.0,
               "x": 10, "y": 100, "w": 800, "h": 60}
    assert any("safe box" in v for v in validate_caption(caption))


def test_check_film_captions_keyword_pop_cap():
    captions = [{"text": "one", "start_s": 0.0, "end_s": 2.0,
                 "keyword_pop": True} for _ in range(4)]
    res = check_film_captions(captions)
    assert res["keyword_pops"] == 4
    assert any("4 times" in v for v in res["violations"])
    captions = captions[:3]
    res = check_film_captions(captions)
    assert res["keyword_pops"] == 3
    assert res["violations"] == []


def test_kinetic_phrase_check_ok():
    phrases=[{"text":"WORDS","start_s":0.2,"end_s":1.0,"hero_words":[0]},
             {"text":"can MOVE","start_s":1.0,"end_s":2.0,"hero_words":[1]}]
    assert kinetic_phrase_check(phrases)==[]


def test_kinetic_phrase_check_violations():
    phrases=[{"text":"one two three four five","start_s":0.0,"end_s":0.5,
              "hero_words":[0,1]}]
    v=kinetic_phrase_check(phrases)
    assert any("outside 1-4" in x for x in v)
    assert any("hero words" in x for x in v)
    assert any("readable hold" in x for x in v)


def test_kinetic_phrase_check_overlap_and_label():
    phrases=[{"text":"GO","start_s":0.0,"end_s":0.5,"hero_words":[0]},
             {"text":"NOW","start_s":0.4,"end_s":1.4,"hero_words":[0]}]
    v=kinetic_phrase_check(phrases)
    assert any("under 0.8s" in x for x in v)
    assert any("overlaps" in x for x in v)


def test_caption_qc_plan_ok_and_violations():
    ok=[{"text":"hello there","start_s":0.0,"end_s":1.5},
        {"text":"second line","start_s":1.7,"end_s":3.2}]
    r=caption_qc_plan(ok); assert r["ok"] and r["rows"][0]["chars"]==11
    bad=[{"text":"x"*60,"start_s":0.0,"end_s":1.0},
         {"text":"hi","start_s":1.02,"end_s":1.4}]
    v=caption_qc_plan(bad)["violations"]
    assert any("cps over" in x for x in v)
    assert any("line 60" in x for x in v)
    assert any("flickers" in x for x in v)
    assert any("under minimum" in x for x in v)


def test_caption_qc_plan_overlap_and_errors():
    caps=[{"text":"a","start_s":0.0,"end_s":2.0},
          {"text":"b","start_s":1.5,"end_s":3.0}]
    assert any("overlaps" in x for x in caption_qc_plan(caps)["violations"])
    for fn in (lambda: caption_qc_plan([{"text":"a","start_s":1,"end_s":1}]),
               lambda: caption_qc_plan([], max_cps=0)):
        try: fn(); assert False
        except ValueError: pass


def test_subtitle_format_loss_plan():
    feats=["timing","karaoke_sweep","colour"]
    assert subtitle_format_loss_plan(feats,"ass")["lossless"]
    r=subtitle_format_loss_plan(feats,"srt")
    assert r["kept"]==["timing"] and r["lost"]==["colour","karaoke_sweep"]
    for fn in (lambda: subtitle_format_loss_plan(feats,"xyz"),
               lambda: subtitle_format_loss_plan(["nope"],"srt")):
        try: fn(); assert False
        except ValueError: pass


# --------------------------------------------------- live-lyrics scroll
def test_live_lyrics_plan_defaults():
    plan = live_lyrics_plan(_LINES)
    assert plan["step_times"] == [1.6, 2.8, 4.0, 5.2, 6.4]
    assert plan["duration_s"] == 7.6
    assert plan["beat_times"] == plan["step_times"]
    assert plan["active_y_px"] == LYRICS_SCROLL_ACTIVE_Y_PX
    assert plan["travel_px"] == LYRICS_SCROLL_TRAVEL_PX
    assert plan["hearts"]["count"] == 18
    assert len(plan["hearts"]["sizes_px"]) == 18


def test_live_lyrics_plan_rejects_bad_input():
    try:
        live_lyrics_plan(["only one"]); assert False
    except ValueError:
        pass
    try:
        live_lyrics_plan(["a", "b"], step_times=[1.0, 2.0]); assert False
    except ValueError:
        pass
    try:
        live_lyrics_plan(["a", "b", "c"], step_times=[2.0, 1.0])
        assert False
    except ValueError:
        pass


def test_live_lyrics_frame_settled():
    plan = live_lyrics_plan(_LINES)
    f = live_lyrics_frame(plan, 0.0)
    assert f["active_index"] == 0
    assert f["rows"][0]["y"] == 540.0 and f["rows"][0]["opacity"] == 1.0
    assert f["rows"][0]["scale"] == 1.0 and f["rows"][0]["blur_px"] == 0.0
    assert f["rows"][1]["y"] == 690.0 and f["rows"][1]["opacity"] == 0.35
    assert f["rows"][1]["scale"] == 0.88 and f["rows"][1]["blur_px"] == 1.6
    assert f["rows"][2]["opacity"] == 0.22 and f["rows"][2]["blur_px"] == 2.7
    assert f["rows"][5]["opacity"] == 0.04 and f["rows"][5]["blur_px"] == 6.0
    f = live_lyrics_frame(plan, 2.1)  # first step + 0.5 s transition
    assert f["active_index"] == 1
    assert f["rows"][1]["y"] == 540.0 and f["rows"][1]["opacity"] == 1.0
    assert f["rows"][0]["y"] == 390.0 and f["rows"][0]["opacity"] == 0.35


def test_live_lyrics_frame_mid_transition():
    plan = live_lyrics_plan(_LINES)
    f = live_lyrics_frame(plan, 1.85)  # halfway through the 0.5 s slide
    assert f["active_index"] == 1
    assert f["rows"][0]["y"] == 465.0 and f["rows"][1]["y"] == 615.0
    assert f["rows"][0]["opacity"] == f["rows"][1]["opacity"] == 0.675
    # ease_in_out_cubic is power3.inOut: quarter-slide is 1/16 along.
    f = live_lyrics_frame(plan, 1.725)
    assert f["rows"][1]["y"] == 540.0 + (1.0 - 0.0625) * 150.0


def test_live_lyrics_word_fade():
    plan = live_lyrics_plan(_LINES)
    # Line 1 activates at 1.6 s; words sit at 45% until 1.94 s, then
    # ramp linearly to 100% by 2.16 s (power1.out).
    assert live_lyrics_frame(plan, 1.7)["rows"][1]["words"][0]["opacity"] \
        < 0.45
    mid = live_lyrics_frame(plan, 2.05)["rows"][1]["words"][0]["opacity"]
    assert abs(mid - 0.725) < 0.01
    assert live_lyrics_frame(plan, 2.16)["rows"][1]["words"][0]["opacity"] \
        == 1.0
    # Line 0 activates at t=0: its words are done fading by 0.56 s.
    assert live_lyrics_frame(plan, 0.6)["rows"][0]["words"][0]["opacity"] \
        == 1.0


def test_live_lyrics_beat_phase():
    plan = live_lyrics_plan(_LINES)
    assert live_lyrics_frame(plan, 1.6)["beat_phase"] == 0.0
    assert live_lyrics_frame(plan, 2.2)["beat_phase"] == 0.5
    assert live_lyrics_frame(plan, 2.8)["beat_phase"] == 0.0
    assert live_lyrics_frame(plan, 5.05)["beat_phase"] == 0.875


def test_live_lyrics_hearts():
    plan = live_lyrics_plan(_LINES)
    assert live_lyrics_frame(plan, 4.0)["hearts"] == []
    f = live_lyrics_frame(plan, 5.05)
    assert f["hearts_visible"] and len(f["hearts"]) == 18
    assert all(36.0 <= s <= 66.0 for s in f["hearts"])
    assert f["hearts"] == live_lyrics_frame(plan, 5.5)["hearts"]
    assert live_lyrics_frame(plan, 6.25)["hearts"] == []


def test_live_lyrics_check_clean_and_violations():
    assert live_lyrics_check(live_lyrics_plan(_LINES)) == []
    tight = live_lyrics_plan(_LINES, step_times=[1.6, 2.15, 2.7, 3.25, 3.8])
    assert any("fade" in v for v in live_lyrics_check(tight))
    overlap = live_lyrics_plan(_LINES, step_times=[1.6, 2.0, 2.4, 2.8, 3.2])
    assert any("overlap" in v for v in live_lyrics_check(overlap))
    long_line = live_lyrics_plan(["Hold on", "x" * 43])
    assert any("43 chars" in v for v in live_lyrics_check(long_line))
    short = live_lyrics_plan(_LINES)
    short["hearts"] = dict(short["hearts"], count=17)
    assert any("17 hearts" in v for v in live_lyrics_check(short))
    clipped = live_lyrics_plan(_LINES)
    clipped["duration_s"] = 7.0
    assert any("full beat" in v for v in live_lyrics_check(clipped))


def test_live_lyrics_check_settled_position():
    # A hand-built plan whose active line is not pinned at y=540.
    plan = live_lyrics_plan(_LINES)
    plan["active_y_px"] = 600.0
    assert any("y=600" in v for v in live_lyrics_check(plan))


def test_live_lyrics_ease_is_power3_in_out():
    from motion_tracks import ease_in_out_cubic
    plan = live_lyrics_plan(_LINES)
    # At u=0.25 of the slide the line has travelled 1/16 of 150 px.
    f = live_lyrics_frame(plan, 1.6 + 0.125)
    assert f["rows"][1]["y"] == 540.0 + (1.0 - ease_in_out_cubic(0.25)) * 150.0


def test_live_lyrics_scales_with_frame_height():
    plan = live_lyrics_plan(_LINES, frame_height=960)
    assert plan["active_y_px"] == 270.0 and plan["travel_px"] == 75.0
    f = live_lyrics_frame(plan, 0.0)
    assert f["rows"][0]["y"] == 270.0 and f["rows"][1]["y"] == 345.0


def test_kashida_advance_is_the_measured_value():
    # Pinned to the 2026-12-08 Amiri Bold + RAQM measurement (18.5 px
    # per tatweel at 100 px em); a silent drift means the model no
    # longer matches the font it was measured on.
    assert 0.18 < KASHIDA_ADVANCE_EM < 0.19
    assert KASHIDA_FREQUENCY == 6
    assert KASHIDA_CONTRAST == 0.8
    assert KASHIDA_DOT_SHIFT == 0.5


def test_measure_arabic_width_tatweel_and_marks():
    # Two tatweels add exactly two advances; a tashkeel mark rides
    # its base letter and adds nothing.
    base = measure_arabic_width("الدنيا", 64.0)
    stretched = measure_arabic_width("الدنيا" + TATWEEL * 2, 64.0)
    assert abs((stretched - base) - 2 * KASHIDA_ADVANCE_EM * 64.0) < 1e-9
    assert measure_arabic_width("مَ", 64.0) == measure_arabic_width(
        "م", 64.0)


def test_justify_fills_deficit_evenly():
    plan = justify_arabic_line("وحبك قد عنيا", 565, 64)
    assert plan["justified"] is True
    assert plan["width_px"] >= 565
    assert plan["kashida_count"] == 11
    assert plan["text"].replace(TATWEEL, "") == "وحبك قد عنيا"
    assert justify_arabic_check(plan) == []
    # Round-robin: the per-slot counts differ by at most one.
    flat = [c for row in plan["slot_counts"] for c in row]
    assert max(flat) - min(flat) <= 1
    assert plan["dot_shift"] == KASHIDA_DOT_SHIFT
    assert plan["requires_shaped_render"] is True


def test_justify_already_wide_and_no_slots():
    wide = justify_arabic_line("وحبك قد عنيا", 100, 64)
    assert wide["justified"] is False
    assert wide["reason"] == "already wide enough"
    assert wide["text"] == "وحبك قد عنيا"
    assert justify_arabic_check(wide) == []
    # "ورد": و / ر / د never join forward — no valid join at all.
    assert kashida_slots("ورد") == []
    none = justify_arabic_line("ورد", 900, 64)
    assert none["justified"] is False
    assert none["reason"] == "no kashida slots"
    assert none["kashida_count"] == 0
    assert justify_arabic_check(none) == []


def test_justify_per_join_cap():
    # A 10x stretch cannot be reached: every join stops at 6.
    plan = justify_arabic_line("وحبك قد عنيا", 5000, 64)
    assert plan["justified"] is False
    assert plan["reason"] == "per-join cap reached"
    flat = [c for row in plan["slot_counts"] for c in row]
    assert flat and max(flat) == KASHIDA_FREQUENCY
    assert justify_arabic_check(plan) == []


def test_justify_strips_existing_tatweels_first():
    # Kashida goes last: re-justifying a stretched line gives the
    # same result as justifying the clean line.
    clean = justify_arabic_line("وحبك قد عنيا", 565, 64)
    restretched = justify_arabic_line("وحــبك قد عنيا", 565, 64)
    assert restretched["text"] == clean["text"]
    assert restretched["kashida_count"] == clean["kashida_count"]


def test_justify_latin_words_untouched():
    plan = justify_arabic_line("الخط العربي 2026", 700, 64)
    assert plan["justified"] is True
    latin = plan["per_word"][-1]
    assert latin["word"] == "2026"
    assert latin["slots"] == 0 and latin["kashidas"] == 0
    assert justify_arabic_check(plan) == []


def test_justify_check_catches_over_cap_join():
    # Hand-built plan: 7 tatweels at one join of "العربي".
    line = "العربي"
    slots = kashida_slots(line)
    assert slots, "expected at least one valid join"
    text = line[:slots[0]] + TATWEEL * 7 + line[slots[0]:]
    width = measure_arabic_width(text, 64.0)
    plan = {"line": line, "text": text, "target_width_px": width,
            "font_px": 64.0,
            "natural_width_px": measure_arabic_width(line, 64.0),
            "width_px": width, "kashida_count": 7,
            "per_word": [{"index": 0, "word": line, "kashidas": 7,
                          "slots": len(slots)}],
            "slot_counts": [[7] + [0] * (len(slots) - 1)],
            "justified": True, "reason": None,
            "dot_shift": KASHIDA_DOT_SHIFT,
            "requires_shaped_render": True}
    issues = justify_arabic_check(plan)
    assert any("7 tatweels over the 6 cap" in i for i in issues)


def test_justify_check_catches_tatweel_at_invalid_join():
    # A tatweel after ر (non-joining) cannot come from any valid
    # slot distribution, so the text cannot match the slot counts.
    line = "ورد"
    text = "ور" + TATWEEL + "د"
    plan = {"line": line, "text": text, "target_width_px": 200.0,
            "font_px": 64.0,
            "natural_width_px": measure_arabic_width(line, 64.0),
            "width_px": measure_arabic_width(text, 64.0),
            "kashida_count": 1,
            "per_word": [{"index": 0, "word": line, "kashidas": 1,
                          "slots": 0}],
            "slot_counts": [[]], "justified": True, "reason": None,
            "dot_shift": KASHIDA_DOT_SHIFT,
            "requires_shaped_render": True}
    issues = justify_arabic_check(plan)
    assert any("does not match the recorded slot counts" in i
               for i in issues)


def test_justify_check_catches_uneven_and_wrong_width():
    plan = justify_arabic_line("من وجودك انت وبس", 745, 64)
    assert justify_arabic_check(plan) == []
    # Claim a width the text does not have.
    wrong = dict(plan, width_px=plan["width_px"] + 50.0)
    assert any("width_px does not match" in i
               for i in justify_arabic_check(wrong))
    # Claim justified while missing the target.
    short = dict(plan, justified=True,
                 target_width_px=plan["width_px"] + 500.0)
    assert any("misses the target" in i
               for i in justify_arabic_check(short))


def test_karaoke_triples_ms_rounding():
    triples = karaoke_triples([("hello", 0.1234, 0.5678),
                               ("world", 0.6, 1.0)])
    assert triples[0]["start_ms"] == 123
    assert triples[0]["end_ms"] == 568
    assert triples[0]["source"] == "auto"
    assert triples[0]["locked"] is False
    assert triples[0]["key"] == "hello@123"


def test_karaoke_triples_sources_and_locks():
    triples = karaoke_triples(
        [("a", 0.0, 0.2), ("b", 0.2, 0.4), ("c", 0.4, 0.6)],
        sources={0: "manual", "b": "whisper"},
        locked={0, "c"})
    assert [t["source"] for t in triples] == ["manual", "whisper", "auto"]
    assert [t["locked"] for t in triples] == [True, False, True]


def test_karaoke_triples_bad_source_and_interval():
    try:
        karaoke_triples([("a", 0.0, 0.2)], sources={0: "telepathy"})
    except ValueError as exc:
        assert "unknown karaoke source" in str(exc)
    else:
        raise AssertionError("bad source accepted")
    try:
        karaoke_triples([("a", 0.5, 0.5)])
    except ValueError as exc:
        assert "zero/negative duration" in str(exc)
    else:
        raise AssertionError("zero-length word accepted")


def test_ass_time_cs_cumulative_rounding():
    assert ass_time_cs(0) == "0:00:00.00"
    assert ass_time_cs(1234) == "0:00:01.23"
    assert ass_time_cs(1235) == "0:00:01.24"
    assert ass_time_cs(60000) == "0:01:00.00"
    assert ass_time_cs(3723000) == "1:02:03.00"


def test_ass_karaoke_line_k_from_cumulative():
    # Three 333 ms words: per-duration rounding would give 33+33+33
    # = 99 cs; cumulative boundaries give 33+34+33 = 100 cs, exactly
    # the line length — no drift accumulates down the line.
    triples = karaoke_triples([("a", 0.0, 0.333), ("b", 0.333, 0.666),
                               ("c", 0.666, 0.999)])
    line = ass_karaoke_line(triples)
    assert line.startswith("Dialogue: 0,0:00:00.00,0:00:01.00,")
    assert line.endswith("{\\k33}a {\\k34}b {\\k33}c")


def test_ass_karaoke_line_gaps_preserved():
    # A 0.6 s silence between the words: the line spans 1.0 s but
    # the \k values cover only the 0.4 s that is sung.
    triples = karaoke_triples([("a", 0.0, 0.2), ("b", 0.8, 1.0)])
    line = ass_karaoke_line(triples)
    assert "0:00:00.00,0:00:01.00" in line
    assert line.endswith("{\\k20}a {\\k20}b")


def test_apply_karaoke_update_locked_untouched():
    triples = karaoke_triples(
        [("a", 0.0, 0.2), ("b", 0.2, 0.4)], locked={0})
    updates = [{"key": "a@0", "start_ms": 50, "end_ms": 250,
                "source": "whisper"},
               {"key": "b@200", "start_ms": 250, "end_ms": 450,
                "source": "whisper"}]
    new, skipped, orphaned = apply_karaoke_update(triples, updates)
    assert new[0]["start_ms"] == 0 and new[0]["end_ms"] == 200
    assert new[1]["start_ms"] == 250 and new[1]["end_ms"] == 450
    assert new[1]["key"] == "b@250"
    assert skipped == ["a@0"]
    assert orphaned == []


def test_apply_karaoke_update_orphaned_lock_listed():
    triples = karaoke_triples([("a", 0.0, 0.2)], locked={0})
    _new, _skipped, orphaned = apply_karaoke_update(triples, [])
    assert orphaned == ["a@0"]


def test_ass_karaoke_export_structure():
    triples = karaoke_triples([("a", 0.0, 0.2), ("b", 0.3, 0.5),
                               ("c", 0.6, 0.8), ("d", 0.9, 1.1),
                               ("e", 2.0, 2.2)])
    export = ass_karaoke_export(triples, title="test song")
    assert "ScriptType: v4.00+" in export["ass_text"]
    assert "Title: test song" in export["ass_text"]
    assert "Style: Default,Amiri,64" in export["ass_text"]
    # Gap >= 0.5 s pages "e" alone: 2 Dialogue events, 5 words.
    assert export["dialogue_count"] == 2
    assert export["word_count"] == 5
    assert export["max_drift_ms"] <= ASS_MAX_DRIFT_MS
    assert ass_export_check(export, triples) == []


def test_ass_export_check_flags_overlap():
    triples = karaoke_triples([("a", 0.0, 0.2), ("b", 0.3, 0.5),
                               ("c", 2.0, 2.2)])
    export = ass_karaoke_export(triples)
    # Move the second event back so it overlaps the first.
    lines = export["ass_text"].splitlines()
    for i, raw in enumerate(lines):
        if raw.startswith("Dialogue: 0,0:00:02.00"):
            lines[i] = raw.replace("0:00:02.00", "0:00:00.10", 1)
    tampered = {"ass_text": "\n".join(lines) + "\n"}
    violations = ass_export_check(tampered, triples)
    assert any("overlaps" in v for v in violations)


def test_ass_export_check_flags_k_sum():
    triples = karaoke_triples([("a", 0.0, 0.2), ("b", 0.2, 0.4)])
    export = ass_karaoke_export(triples)
    tampered = {"ass_text": export["ass_text"].replace(
        "{\\k20}a {\\k20}b", "{\\k20}a {\\k19}b")}
    violations = ass_export_check(tampered, triples)
    assert any("(k, word) pairs" in v for v in violations)


def test_arabic_copy_clean_passes():
    plan = arabic_copy_plan([
        {"text": "يا حبيبي يا نور عيني", "duration_s": 3.0},
        {"text": "الدنيا بتحلو معاك", "duration_s": 2.5}])
    result = arabic_copy_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert "SHIPS" in arabic_copy_text(plan)


def test_arabic_copy_tatweel_and_spacing():
    plan = arabic_copy_plan(
        [{"text": "يا حبيبـي يا نور عيني", "duration_s": 3.0}],
        letter_spacing_px=2.0)
    result = arabic_copy_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 2
    codes = {f["code"] for f in result["findings"]}
    assert codes == {"tatweel-in-source", "letter-spacing-arabic"}
    assert "BLOCKED" in arabic_copy_text(plan)


def test_arabic_copy_mixed_digits_repeated_word_western_punct():
    plan = arabic_copy_plan(
        ["سنة ٢٠٢٦, كانت 2026 جميلة جميلة"])
    result = arabic_copy_check(plan)
    assert result["ok"] is True  # warnings do not block shipping
    assert result["errors"] == 0
    assert result["warnings"] == 3
    codes = {f["code"] for f in result["findings"]}
    assert codes == {"mixed-digits", "repeated-word",
                     "western-punctuation"}


def test_arabic_copy_partial_tashkeel():
    plan = arabic_copy_plan(["بِسم الله الرحمن"])
    result = arabic_copy_check(plan)
    assert result["warnings"] == 1
    assert result["findings"][0]["code"] == "partial-tashkeel"
    full = arabic_copy_plan(["بِسْمِ اللَّهِ الرَّحْمَنِ"])
    assert arabic_copy_check(full)["warnings"] == 0


def test_arabic_copy_presentation_forms():
    plan = arabic_copy_plan(["ﭐلسلام عليكم"])
    result = arabic_copy_check(plan)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "presentation-forms"


def test_arabic_copy_too_fast_to_read():
    plan = arabic_copy_plan(
        [{"text": "يا حبيبي يا نور عيني", "duration_s": 0.5}])
    result = arabic_copy_check(plan)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "too-fast-to-read"
    assert "2.2" in result["findings"][0]["message"]


def test_arabic_copy_empty_and_double_space():
    plan = arabic_copy_plan(["", "يا  حبيبي"])
    result = arabic_copy_check(plan)
    assert result["errors"] == 1
    assert result["warnings"] == 1
    assert {f["code"] for f in result["findings"]} == \
        {"empty-line", "double-space"}


def test_arabic_copy_bidi_controls():
    plan = arabic_copy_plan(["يا حبيبي\u200f يا نور عيني"])
    result = arabic_copy_check(plan)
    assert result["warnings"] == 1
    assert result["findings"][0]["code"] == "bidi-controls"


def test_arabic_copy_rejects_non_plan():
    try:
        arabic_copy_check({"kind": "nope"})
    except ValueError as exc:
        assert "not an arabic_copy_plan dict" in str(exc)
    else:
        raise AssertionError("expected ValueError")
    try:
        arabic_copy_plan(["يا حبيبي"], letter_spacing_px=-1.0)
    except ValueError as exc:
        assert "letter_spacing_px" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_arabic_copy_report_counts_by_rule():
    plan = arabic_copy_plan([
        {"text": "يا حبيبـي يا نور عيني", "duration_s": 0.5},
        {"text": "سنة ٢٠٢٦, كانت 2026 جميلة جميلة"},
        {"text": "بِسم الله الرحمن"},
        {"text": "ﭐلسلام عليكم"},
    ], letter_spacing_px=2.0)
    report = arabic_copy_report(plan)
    assert report["errors"] == 4
    assert report["warnings"] == 4
    assert report["by_rule"] == {
        "tatweel-in-source": 1, "too-fast-to-read": 1,
        "presentation-forms": 1, "letter-spacing-arabic": 1,
        "repeated-word": 1, "mixed-digits": 1,
        "western-punctuation": 1, "partial-tashkeel": 1}


def test_arabic_shaping_good_ships():
    plan = arabic_shaping_conformance_plan()
    result = arabic_shaping_conformance_check(plan)
    assert result["ok"] is True
    assert result["probes"] == 15
    assert result["passed"] == 15
    assert result["errors"] == 0
    assert result["warnings"] == 0
    assert len(plan["word_probes"]) == 11
    assert len(plan["line_break_probes"]) == 4
    assert all(r["passed"] for r in plan["word_probes"]
               + plan["line_break_probes"])
    assert "SHIPS" in arabic_shaping_conformance_text(plan)
    report = arabic_shaping_conformance_report(plan)
    assert report["by_code"] == {}
    assert report["reference"]["harfara_line_breaks"] == "19346/19346"
    assert report["reference"]["harfara_word_breaks"] == "1944/1944"
    assert ARABIC_SHAPING_TARGETS["pass_rate"] == 1.0
    assert ARABIC_SHAPING_TARGETS["max_unsupported"] == 0


def test_arabic_shaping_wrong_forms():
    plan = arabic_shaping_conformance_plan(
        word_probes=[{"word": "سلام", "kind": "joining",
                      "forms": frozenset({0xFEB3})}],
        line_break_probes=[])
    result = arabic_shaping_conformance_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "joining-form"
    assert "U+FEB3, U+FEE1, U+FEFC" in result["findings"][0]["message"]
    assert "BLOCKED" in arabic_shaping_conformance_text(plan)


def test_arabic_shaping_lam_alef_and_tashkeel():
    plan = arabic_shaping_conformance_plan(
        word_probes=[
            {"word": "لا", "kind": "lam_alef",
             "forms": frozenset({0xFEFB}), "ligature": 0xFEFC},
            {"word": "مُحَمَّد", "kind": "tashkeel",
             "forms": frozenset({0xFEE3, 0xFEA4, 0xFEE4, 0xFEAA}),
             "diacritics": 3}],
        line_break_probes=[])
    result = arabic_shaping_conformance_check(plan)
    assert result["errors"] == 2
    assert {f["code"] for f in result["findings"]} == \
        {"lam-alef-ligature", "tashkeel-lost"}
    assert any("keeps 4 of 3 diacritics" in f["message"]
               for f in result["findings"])


def test_arabic_shaping_unsupported_codepoint():
    plan = arabic_shaping_conformance_plan(
        word_probes=[{"word": "بۀت", "kind": "joining",
                      "forms": frozenset({0xFE91, 0xFE95, 0xFE8F})}],
        line_break_probes=[])
    result = arabic_shaping_conformance_check(plan)
    assert any(f["code"] == "unsupported-codepoint"
               for f in result["findings"])
    assert any("U+06C0" in f["message"] for f in result["findings"])
    assert any(f["code"] == "joining-form"
               for f in result["findings"])


def test_arabic_shaping_line_breaks():
    count = arabic_shaping_conformance_plan(
        word_probes=[],
        line_break_probes=[{
            "text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 20,
            "lines": ["السلام عليكم ورحمة", "الله", "وبركاته"]}])
    result = arabic_shaping_conformance_check(count)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "line-break-count"
    content = arabic_shaping_conformance_plan(
        word_probes=[],
        line_break_probes=[{
            "text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 20,
            "lines": ["السلام عليكم", "ورحمة الله وبركاته"]}])
    result = arabic_shaping_conformance_check(content)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "line-break-content"
    empty = arabic_shaping_conformance_plan(
        word_probes=[],
        line_break_probes=[{"text": "", "max_chars": 20, "lines": []}])
    assert arabic_shaping_conformance_check(empty)["ok"] is True


def test_arabic_shaping_rejects_bad_probes():
    bad_calls = [
        lambda: arabic_shaping_conformance_plan(
            word_probes=[{"word": "", "kind": "joining",
                          "forms": {0xFEB3}}], line_break_probes=[]),
        lambda: arabic_shaping_conformance_plan(
            word_probes=[{"word": "سلام", "kind": "weird",
                          "forms": {0xFEB3}}], line_break_probes=[]),
        lambda: arabic_shaping_conformance_plan(
            word_probes=[{"word": "سلام", "kind": "joining"}],
            line_break_probes=[]),
        lambda: arabic_shaping_conformance_plan(
            word_probes=[{"word": "لا", "kind": "lam_alef",
                          "forms": {0xFEFB}}], line_break_probes=[]),
        lambda: arabic_shaping_conformance_plan(
            word_probes=[],
            line_break_probes=[{"text": "x", "max_chars": 0,
                                "lines": []}]),
        lambda: arabic_shaping_conformance_check({"kind": "nope"}),
    ]
    for call in bad_calls:
        try:
            call()
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError")


def test_arabic_shaping_report_counts_by_code():
    plan = arabic_shaping_conformance_plan(
        word_probes=[
            {"word": "سلام", "kind": "joining",
             "forms": frozenset({0xFEB3})},
            {"word": "بۀت", "kind": "joining",
             "forms": frozenset({0xFE91})}],
        line_break_probes=[{
            "text": "السلام عليكم ورحمة الله وبركاته", "max_chars": 20,
            "lines": ["السلام عليكم ورحمة", "الله", "وبركاته"]}])
    report = arabic_shaping_conformance_report(plan)
    assert report["errors"] == 5
    assert report["by_code"] == {
        "joining-form": 3, "unsupported-codepoint": 1,
        "line-break-count": 1}
    assert report["probes"] == 3
    assert report["passed"] == 0


def _kinetic_dua_line():
    return {"text": "اللهم صل على محمد", "words": [
        {"word": "اللهم", "start_s": 0.0, "end_s": 1.0,
         "motion": "rise"},
        {"word": "صل", "start_s": 1.0, "end_s": 1.8, "motion": "pop"},
        {"word": "على", "start_s": 1.8, "end_s": 2.6, "motion": "fade"},
        {"word": "محمد", "start_s": 2.6, "end_s": 3.6,
         "motion": "highlight", "highlight": True}]}


def test_arabic_kinetic_good_line_ships():
    plan = arabic_kinetic_plan([_kinetic_dua_line()])
    result = arabic_kinetic_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["words"] == 4 and result["lines"] == 1
    assert "SHIPS" in arabic_kinetic_text(plan)
    report = arabic_kinetic_report(plan)
    assert report["by_code"] == {}
    # Directions derive from the script: Arabic slides from the right.
    words = plan["lines"][0]["words"]
    assert words[0]["direction"] == "right"
    assert words[0]["script"] == "arabic"
    assert words[3]["hold_s"] == 3.6 - 2.6 - 0.25 - 0.15


def test_arabic_kinetic_letter_split_is_an_error():
    for motion in ARABIC_KINETIC_FORBIDDEN_MOTIONS:
        plan = arabic_kinetic_plan([{"text": "سلام", "words": [
            {"word": "سلام", "start_s": 0.0, "end_s": 1.0,
             "motion": motion}]}])
        result = arabic_kinetic_check(plan)
        assert result["errors"] == 1, motion
        assert result["findings"][0]["code"] == "kinetic-letter-split"


def test_arabic_kinetic_unknown_motion_and_short_word():
    plan = arabic_kinetic_plan([{"text": "سلام", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0,
         "motion": "spin"}]}])
    assert [f["code"] for f in arabic_kinetic_check(plan)["findings"]] \
        == ["kinetic-unknown-motion"]
    plan = arabic_kinetic_plan([{"text": "سلام", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 0.2,
         "motion": "fade"}]}])
    assert [f["code"] for f in arabic_kinetic_check(plan)["findings"]] \
        == ["kinetic-short-word"]


def test_arabic_kinetic_short_hold():
    plan = arabic_kinetic_plan([{"text": "سلام", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 0.5,
         "motion": "fade"}]}])
    findings = arabic_kinetic_check(plan)["findings"]
    assert [f["code"] for f in findings] == ["kinetic-short-hold"]


def test_arabic_kinetic_wrong_slide_side():
    plan = arabic_kinetic_plan([{"text": "سلام", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0,
         "motion": "slide", "direction": "left"}]}])
    assert [f["code"] for f in arabic_kinetic_check(plan)["findings"]] \
        == ["kinetic-wrong-slide-side"]
    plan = arabic_kinetic_plan([{"text": "Claude Code", "words": [
        {"word": "Claude", "start_s": 0.0, "end_s": 1.0,
         "motion": "slide", "direction": "left"},
        {"word": "Code", "start_s": 1.0, "end_s": 2.0,
         "motion": "slide", "direction": "right"}]}])
    findings = arabic_kinetic_check(plan)["findings"]
    assert [f["code"] for f in findings] \
        == ["kinetic-wrong-slide-side"]


def test_arabic_kinetic_orphan_punctuation_and_order():
    plan = arabic_kinetic_plan([{"text": "يا رب ؟", "words": [
        {"word": "يا", "start_s": 0.0, "end_s": 1.0, "motion": "fade"},
        {"word": "رب", "start_s": 1.0, "end_s": 2.0, "motion": "fade"},
        {"word": "؟", "start_s": 2.0, "end_s": 3.0, "motion": "fade"}]}])
    assert [f["code"] for f in arabic_kinetic_check(plan)["findings"]] \
        == ["kinetic-orphan-punctuation"]
    plan = arabic_kinetic_plan([_kinetic_dua_line()])
    words = plan["lines"][0]["words"]
    words[1]["logical_index"], words[2]["logical_index"] = 2, 1
    findings = arabic_kinetic_check(plan)["findings"]
    assert [f["code"] for f in findings] == ["kinetic-out-of-order"]


def test_arabic_kinetic_missing_timings_and_highlight_overlap():
    plan = arabic_kinetic_plan([{"text": "بلا توقيت"}])
    assert [f["code"] for f in arabic_kinetic_check(plan)["findings"]] \
        == ["kinetic-missing-timings"]
    plan = arabic_kinetic_plan([{"text": "نور على نور", "words": [
        {"word": "نور", "start_s": 0.0, "end_s": 1.6,
         "motion": "highlight", "highlight": True},
        {"word": "على", "start_s": 1.0, "end_s": 1.8, "motion": "fade"},
        {"word": "نور", "start_s": 1.1, "end_s": 3.0,
         "motion": "highlight", "highlight": True}]}])
    assert [f["code"] for f in arabic_kinetic_check(plan)["findings"]] \
        == ["kinetic-highlight-overlap"]


def test_arabic_kinetic_check_rejects_wrong_kind():
    try:
        arabic_kinetic_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def _rtl_dua_line():
    text = "اللهم صل على محمد"
    return {"text": text, "rendered_text": rtl_caption_ffmpeg_text(text)}


def test_rtl_caption_good_line_ships():
    plan = rtl_caption_plan([_rtl_dua_line()])
    result = rtl_caption_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["words"] == 4 and result["lines"] == 1
    assert "SHIPS" in rtl_caption_text(plan)
    report = rtl_caption_report(plan)
    assert report["by_code"] == {}
    line = plan["lines"][0]
    assert line["base"] == "rtl"
    assert line["visual_words"] == ["محمد", "على", "صل", "اللهم"]


def test_rtl_visual_order_keeps_latin_runs_in_order():
    words = "هل جربت تطبيق TikTok اليوم؟".split()
    assert rtl_visual_order(words) == \
        ["اليوم؟", "TikTok", "تطبيق", "جربت", "هل"]
    assert rtl_visual_order(["Hello", "world"], base="ltr") == \
        ["Hello", "world"]
    assert rtl_visual_order(["سلام"]) == ["سلام"]


def test_rtl_caption_ffmpeg_text_shapes_arabic_only():
    shaped = rtl_caption_ffmpeg_text("اللهم صل على محمد")
    assert shaped != "اللهم صل على محمد"
    assert shaped == rtl_caption_ffmpeg_text("اللهم صل على محمد")
    assert rtl_caption_ffmpeg_text("Hello world") == "Hello world"


def test_rtl_caption_unshaped_export_is_an_error():
    text = "هل جربت تطبيق TikTok اليوم؟"
    plan = rtl_caption_plan([{"text": text, "rendered_text": text}])
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-unshaped-export"]


def test_rtl_caption_order_mismatch_is_an_error():
    text = "هل جربت تطبيق TikTok اليوم؟"
    plan = rtl_caption_plan([{"text": text,
                              "rendered_text":
                                  "هل جربت TikTok تطبيق اليوم؟"}])
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-order-mismatch"]


def test_rtl_caption_orphan_punctuation_bidi_and_long_line():
    plan = rtl_caption_plan([{"text": "يا رب اغفر ؟"}])
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-orphan-punctuation"]
    plan = rtl_caption_plan([{"text": "السلام عليكم\u200f"}])
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-bidi-control"]
    long_line = "هذا سطر طويل جدا جدا جدا جدا جدا جدا جدا جدا جدا جدا"
    assert len(long_line) > 50
    plan = rtl_caption_plan([{"text": long_line}])
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-line-too-long"]
    stretch = "يا رب اغفر لي ولوالدي وللمؤمنين يوم يقوم الحساب"
    assert 42 < len(stretch) <= 50, len(stretch)
    plan = rtl_caption_plan([{"text": stretch}])
    findings = rtl_caption_check(plan)["findings"]
    assert [f["code"] for f in findings] == ["rtl-long-line"]
    assert findings[0]["severity"] == "warning"


def test_rtl_caption_split_word_and_empty_line():
    plan = rtl_caption_plan(["اللهم صل على", "محم د"],
                            source_text="اللهم صل على محمد")
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-split-word"]
    plan = rtl_caption_plan(["اللهم صل على محمد"],
                            source_text="اللهم صل على محمد")
    assert rtl_caption_check(plan)["errors"] == 0
    plan = rtl_caption_plan([""])
    assert [f["code"] for f in rtl_caption_check(plan)["findings"]] \
        == ["rtl-empty-line"]


def test_rtl_caption_many_switches_warns():
    text = "قال TikTok ثم YouTube ثم Instagram اليوم"
    plan = rtl_caption_plan([{"text": text}])
    findings = rtl_caption_check(plan)["findings"]
    assert [f["code"] for f in findings] == ["rtl-many-switches"]
    assert findings[0]["severity"] == "warning"
    # One embedded Latin term switches twice and does not warn.
    plan = rtl_caption_plan(
        [{"text": "هل جربت تطبيق TikTok اليوم؟"}])
    assert rtl_caption_check(plan)["warnings"] == 0


def test_rtl_caption_check_rejects_wrong_kind_and_lies():
    try:
        rtl_caption_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    # A hand-edited plan findings list cannot pass: the check
    # re-derives from the stored line texts.
    plan = rtl_caption_plan([{"text": "يا رب اغفر ؟"}])
    plan["findings"] = []
    plan["errors"] = 0
    assert rtl_caption_check(plan)["errors"] == 1


def _tashkeel_dua_line():
    # Canonical mark order (shadda first, then the vowel) — written
    # with explicit escapes: a typed literal easily lands the vowel
    # before its shadda.
    return ("الل\u0651\u064eه\u064fم\u0651\u064e "
            "ص\u064eل\u0651\u0650 "
            "ع\u064eل\u064eى "
            "م\u064fح\u064eم\u0651\u064eد\u064d")


def test_tashkeel_table_has_fourteen_marks():
    assert len(TASHKEEL_MARKS) == 14
    assert TASHKEEL_MARKS[0x064E] == ("FATHA", "vowel")
    assert TASHKEEL_MARKS[0x0651] == ("SHADDA", "shadda")
    assert TASHKEEL_MARKS[0x0670] == ("SUPERSCRIPT ALEF", "alef")
    assert TASHKEEL_MARKS[0x0657] == ("INVERTED DAMMA", "vowel")
    # arabicgo also names Noon Ghunna: U+0658, a combining mark
    # (not the letter U+06BA), kept as a recognised extension.
    assert TASHKEEL_EXTENSION_MARKS[0x0658] == ("NOON GHUNNA", "ghunna")
    assert is_tashkeel_mark("\u064e") is True
    assert is_tashkeel_mark("\u0658") is True
    assert is_tashkeel_mark("A") is False
    assert is_tashkeel_mark("\u0640") is False
    assert tashkeel_mark_name("\u0651") == "SHADDA"
    assert tashkeel_mark_name("x") is None


def test_tashkeel_shadda_ligature_table():
    assert len(SHADDA_LIGATURES) == 6
    assert shadda_ligature("\u064c") == "\ufc5e"
    assert shadda_ligature("\u064d") == "\ufc5f"
    assert shadda_ligature("\u064e") == "\ufc60"
    assert shadda_ligature("\u064f") == "\ufc61"
    assert shadda_ligature("\u0650") == "\ufc62"
    assert shadda_ligature("\u0670") == "\ufc63"
    # Fathatan has no ligature; neither do sukun, maddah or hamza.
    assert shadda_ligature("\u064b") is None
    assert shadda_ligature("\u0652") is None
    assert shadda_ligature("\u0653") is None
    assert shadda_ligature("A") is None


def test_tashkeel_good_vocalised_line_ships():
    plan = tashkeel_plan([{"text": _tashkeel_dua_line()}])
    result = tashkeel_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["marks"] == 15 and result["ligatures"] == 4
    assert result["lines"] == 1
    assert "SHIPS" in tashkeel_text(plan)
    report = tashkeel_report(plan)
    assert report["by_code"] == {}
    ligatures = plan["lines"][0]["ligatures"]
    assert sorted(l["ligature_cp"] for l in ligatures) == \
        ["U+FC60", "U+FC60", "U+FC60", "U+FC62"]


def test_tashkeel_leading_mark_is_an_error():
    plan = tashkeel_plan([{"text": "\u064bالسلام"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-leading-mark"]


def test_tashkeel_double_vocalisation_is_an_error():
    plan = tashkeel_plan([{"text": "م\u064f\u0650حمد"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-double-vocalisation"]
    # Sukun plus a vowel on one base contradicts itself too.
    plan = tashkeel_plan([{"text": "م\u064e\u0652"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-double-vocalisation"]


def test_tashkeel_shadda_after_vowel_is_an_error():
    # Vowel before shadda: the U+FC5E–U+FC63 ligatures are defined
    # for shadda-then-vowel, so this order breaks them.
    plan = tashkeel_plan([{"text": "م\u064e\u0651"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-shadda-after-vowel"]
    # Shadda first is the canonical order and ships.
    plan = tashkeel_plan([{"text": "م\u0651\u064e"}])
    assert tashkeel_check(plan)["errors"] == 0


def test_tashkeel_unknown_mark_and_double_shadda():
    plan = tashkeel_plan([{"text": "م\u0659"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-unknown-mark"]
    plan = tashkeel_plan([{"text": "م\u0651\u0651"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-double-shadda"]


def test_tashkeel_mark_on_non_letter_is_an_error():
    plan = tashkeel_plan([{"text": "A\u064e"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-mark-on-non-letter"]
    plan = tashkeel_plan([{"text": "5\u064e"}])
    assert [f["code"] for f in tashkeel_check(plan)["findings"]] \
        == ["tashkeel-mark-on-non-letter"]


def test_tashkeel_check_rejects_wrong_kind_and_lies():
    try:
        tashkeel_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    # A hand-edited plan findings list cannot pass: the check
    # re-derives from the stored line texts.
    plan = tashkeel_plan([{"text": "م\u064f\u0650حمد"}])
    plan["findings"] = []
    plan["errors"] = 0
    assert tashkeel_check(plan)["errors"] == 1


def _lyric_align_good_lines():
    return [
        {"text": "اللهم صل على محمد", "words": [
            {"word": "اللهم", "start_s": 0.0, "end_s": 0.9,
             "source": "aligned"},
            {"word": "صل", "start_s": 0.9, "end_s": 1.6,
             "source": "aligned"},
            {"word": "على", "start_s": 1.6, "end_s": 2.2,
             "source": "aligned"},
            {"word": "محمد", "start_s": 2.2, "end_s": 3.3,
             "source": "aligned"}]},
        {"text": "يا رب", "words": [
            {"word": "يا", "start_s": 0.0, "end_s": 0.5,
             "source": "aligned"},
            {"word": "رب", "start_s": 0.5, "end_s": 1.4,
             "source": "placed"}]}]


def test_lyric_align_sources_and_lift_constants():
    assert LYRIC_ALIGN_SOURCES == ("aligned", "placed")
    assert LYRIC_FILL_LIFT_PX == 12.0


def test_lyric_align_good_lines_ship():
    plan = lyric_align_plan(_lyric_align_good_lines())
    result = lyric_align_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["words"] == 6 and result["placed"] == 1
    assert result["lines"] == 2
    assert plan["placed"] == [{"line": 1, "word": "رب"}]
    assert "SHIPS" in lyric_align_text(plan)
    assert lyric_align_report(plan)["by_code"] == {}


def test_lyric_align_fill_frame_states():
    plan = lyric_align_plan(_lyric_align_good_lines())
    frame = lyric_fill_frame(plan, 0, 1.0)
    assert [w["state"] for w in frame["words"]] == \
        ["lifted", "filling", "waiting", "waiting"]
    assert frame["words"][0]["fill"] == 1.0
    assert frame["words"][0]["lift_px"] == 12.0
    assert abs(frame["words"][1]["fill"] - 0.1429) < 0.001
    assert frame["words"][1]["lift_px"] == 0.0
    placed = lyric_fill_frame(plan, 1, 1.0)
    assert placed["words"][1]["state"] == "steady"
    assert abs(placed["words"][1]["fill"] - 0.7143) < 0.001
    assert placed["words"][1]["lift_px"] == 0.0
    # At the end of the line every aligned word is lifted.
    done = lyric_fill_frame(plan, 0, 3.3)
    assert all(w["state"] == "lifted" for w in done["words"])
    assert all(w["fill"] == 1.0 for w in done["words"])
    # The frame refuses a plan that does not pass, and bad inputs.
    bad = lyric_align_plan([{"text": "x", "words": [
        {"word": "a", "start_s": 0.0, "end_s": 1.0},
        {"word": "b", "start_s": 1.0, "end_s": 2.0,
         "source": "aligned"}]}])
    try:
        lyric_fill_frame(bad, 0, 1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    try:
        lyric_fill_frame(plan, 5, 1.0)
    except IndexError:
        pass
    else:
        raise AssertionError("expected IndexError")
    try:
        lyric_fill_frame({"kind": "nope"}, 0, 1.0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_lyric_align_missing_source_is_an_error():
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0}]}])
    assert [f["code"] for f in lyric_align_check(plan)["findings"]] \
        == ["lyric_align-missing-source"]


def test_lyric_align_unknown_source_and_fill():
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0,
         "source": "guessed"}]}])
    assert [f["code"] for f in lyric_align_check(plan)["findings"]] \
        == ["lyric_align-unknown-source"]
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0,
         "source": "aligned", "fill": "spin"}]}])
    assert [f["code"] for f in lyric_align_check(plan)["findings"]] \
        == ["lyric_align-unknown-fill"]


def test_lyric_align_placed_per_word_fill_is_an_error():
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0,
         "source": "placed", "fill": "word"}]}])
    # The single-word line is also all-placed (a warning); the
    # error list holds only the per-word-fill error.
    assert [f["code"] for f in lyric_align_check(plan)["findings"]
            if f["severity"] == "error"] \
        == ["lyric_align-placed-per-word-fill"]


def test_lyric_align_even_split_placed_is_an_error():
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "صل", "start_s": 0.0, "end_s": 0.8,
         "source": "placed"},
        {"word": "على", "start_s": 0.8, "end_s": 1.6,
         "source": "placed"}]}])
    # The line is also all-placed (a warning); the error list
    # holds only the even-split error.
    assert [f["code"] for f in lyric_align_check(plan)["findings"]
            if f["severity"] == "error"] \
        == ["lyric_align-even-split-placed"]
    # Uneven placed spans are honest fallback timing, not a fake.
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "صل", "start_s": 0.0, "end_s": 0.8,
         "source": "placed"},
        {"word": "على", "start_s": 0.8, "end_s": 1.9,
         "source": "placed"}]}])
    assert lyric_align_check(plan)["errors"] == 0


def test_lyric_align_bad_duration_and_overlap():
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "a", "start_s": 0.0, "end_s": 0.0,
         "source": "aligned"},
        {"word": "b", "start_s": 0.0, "end_s": 1.0,
         "source": "aligned"}]}])
    codes = [f["code"] for f in lyric_align_check(plan)["findings"]]
    assert "lyric_align-bad-duration" in codes
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "a", "start_s": 0.0, "end_s": 1.0,
         "source": "aligned"},
        {"word": "b", "start_s": 0.5, "end_s": 1.5,
         "source": "aligned"}]}])
    assert [f["code"] for f in lyric_align_check(plan)["findings"]] \
        == ["lyric_align-overlap"]


def test_lyric_align_all_placed_warns_but_ships():
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "يا", "start_s": 0.0, "end_s": 0.5,
         "source": "placed"},
        {"word": "رب", "start_s": 0.5, "end_s": 1.4,
         "source": "placed"}]}])
    result = lyric_align_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 1
    assert result["findings"][0]["code"] == "lyric_align-all-placed"


def test_lyric_align_check_rejects_wrong_kind_and_lies():
    try:
        lyric_align_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    # A hand-edited placed report cannot hide a placed word.
    plan = lyric_align_plan(_lyric_align_good_lines())
    plan["placed"] = []
    result = lyric_align_check(plan)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric_align-placed-unreported"
    # A hand-edited findings list cannot pass either.
    plan = lyric_align_plan([{"text": "x", "words": [
        {"word": "سلام", "start_s": 0.0, "end_s": 1.0}]}])
    plan["findings"] = []
    plan["errors"] = 0
    assert lyric_align_check(plan)["errors"] == 1


def test_lyric_align_bad_lift_raises_and_is_flagged():
    try:
        lyric_align_plan(_lyric_align_good_lines(), lift_px=25.0)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    try:
        lyric_align_plan(_lyric_align_good_lines(), lift_s=0.6)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    plan = lyric_align_plan(_lyric_align_good_lines())
    plan["lift_px"] = 30.0
    result = lyric_align_check(plan)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "lyric_align-bad-lift"


def _lyric_story_good_kwargs():
    return {
        "title": "dua-rajab", "duration_s": 6.0,
        "preset": "vscode-dark",
        "chunks": [
            {"id": "c1", "start_s": 0.0, "end_s": 3.0, "words": [
                {"id": "w1", "text": "اللهم", "start_s": 0.0,
                 "end_s": 1.0},
                {"id": "w2", "text": "صل", "start_s": 1.0,
                 "end_s": 2.0}],
             "highlights": ["w2"], "squiggles": ["w1"],
             "events": [{"kind": "glitch", "at_s": 1.5}],
             "zoom_outs": [{"start_s": 2.0, "end_s": 2.8}]},
            {"id": "c2", "start_s": 3.0, "end_s": 6.0, "words": [
                {"id": "w3", "text": "على", "start_s": 3.0,
                 "end_s": 4.0},
                {"id": "w4", "text": "محمد", "start_s": 4.0,
                 "end_s": 5.0}]}],
        "style": {"text_color": "#ffffff"},
        "look": {"stills": [0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
                 "preview_s": 8.0, "approved": True},
        "final_render": True}


def _lyric_story_bad_kwargs():
    return {
        "title": "", "duration_s": 6.0, "preset": "neon",
        "chunks": [
            {"id": "c1", "start_s": 0.0, "end_s": 3.0, "words": [
                {"id": "w1", "text": "اللهم", "start_s": 0.0,
                 "end_s": 1.0},
                {"id": "w2", "text": "صل", "start_s": 0.8,
                 "end_s": 2.0},
                {"id": "w3", "text": "على", "start_s": 2.0,
                 "end_s": 2.0},
                {"text": "محمد", "start_s": 2.2, "end_s": 2.8}],
             "highlights": ["wX"], "squiggles": ["wY"],
             "events": [{"kind": "explode", "at_s": 1.0},
                        {"kind": "glitch", "at_s": 9.0}],
             "zoom_outs": [{"start_s": 5.0, "end_s": 7.0},
                           {"start_s": 5.5, "end_s": 5.9}],
             "typing": "even"},
            {"id": "c2", "start_s": 2.5, "end_s": 4.0, "words": []},
            {"id": "c3", "start_s": 5.0, "end_s": 7.0, "words": [
                {"id": "w9", "text": "آمين", "start_s": 5.0,
                 "end_s": 5.5}]}],
        "style": {"font_family_x": "x"},
        "final_render": True}


def test_lyric_story_good_plan_ships():
    plan = lyric_story_plan(_lyric_story_good_kwargs())
    assert plan["ok"] is True
    assert plan["errors"] == 0 and plan["warnings"] == 0
    assert plan["words"] == 4 and plan["chunks"] and len(
        plan["chunks"]) == 2
    assert lyric_story_check(plan)["ok"] is True
    assert "SHIPS" in lyric_story_text(plan)
    assert lyric_story_report(plan)["by_code"] == {}
    coverage = lyric_story_coverage()
    assert (coverage["total"], coverage["enforced"]) == (6, 6)
    assert len(coverage["guarantees"]) == 6
    assert len(LYRIC_STORY_PRESETS) == 15
    assert "vscode-dark" in [s for s, _ in LYRIC_STORY_PRESETS]


def test_lyric_story_bad_plan_blocks_with_seventeen_errors():
    plan = lyric_story_plan(_lyric_story_bad_kwargs())
    result = lyric_story_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 17
    assert result["warnings"] == 0
    assert {f["code"] for f in result["findings"]} == {
        "lyric-story-no-title",
        "lyric-story-unknown-preset",
        "lyric-story-word-overlap",
        "lyric-story-word-bad-span",
        "lyric-story-word-no-id",
        "lyric-story-highlight-unknown-word",
        "lyric-story-squiggle-unknown-word",
        "lyric-story-event-unknown-kind",
        "lyric-story-event-outside",
        "lyric-story-zoom-outside",
        "lyric-story-zoom-overlap",
        "lyric-story-typing-even-spread",
        "lyric-story-chunk-no-words",
        "lyric-story-chunk-overlap",
        "lyric-story-chunk-outside",
        "lyric-story-style-unknown-key",
        "lyric-story-look-missing"}
    assert "BLOCKED" in lyric_story_text(plan)


def test_lyric_story_warn_plan_ships_with_three_warnings():
    plan = lyric_story_plan({
        "title": "dua-rajab", "duration_s": 6.0,
        "chunks": [
            {"id": "c1", "start_s": 0.0, "end_s": 3.0, "words": [
                {"id": "w1", "text": "اللهم", "start_s": 0.0,
                 "end_s": 1.0},
                {"id": "w2", "text": "صل", "start_s": 1.0,
                 "end_s": 1.05}]}],
        "final_render": False})
    result = lyric_story_check(plan)
    assert result["ok"] is True
    assert result["warnings"] == 3
    assert [f["code"] for f in result["findings"]] == [
        "lyric-story-preset-default",
        "lyric-story-word-very-short",
        "lyric-story-look-pending"]


def test_lyric_story_look_gate_blocks_final_without_look():
    base = _lyric_story_good_kwargs()
    no_look = dict(base)
    no_look.pop("look")
    result = lyric_story_check(lyric_story_plan(no_look))
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-look-missing"
    few = dict(base)
    few["look"] = {"stills": [0.5, 1.5, 2.5], "preview_s": 8.0,
                   "approved": True}
    result = lyric_story_check(lyric_story_plan(few))
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-look-few-stills"
    short = dict(base)
    short["look"] = {"stills": [0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
                     "preview_s": 4.0, "approved": True}
    result = lyric_story_check(lyric_story_plan(short))
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-look-short-preview"
    unapproved = dict(base)
    unapproved["look"] = {"stills": [0.5, 1.5, 2.5, 3.5, 4.5, 5.5],
                          "preview_s": 8.0, "approved": False}
    result = lyric_story_check(lyric_story_plan(unapproved))
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-look-not-approved"
    # The same story without a final render and without a look only
    # warns: the gate is still ahead.
    pending = dict(base)
    pending.pop("look")
    pending["final_render"] = False
    result = lyric_story_check(lyric_story_plan(pending))
    assert result["ok"] is True
    assert [f["code"] for f in result["findings"]] == [
        "lyric-story-look-pending"]


def test_lyric_story_typing_even_spread_is_an_error():
    base = _lyric_story_good_kwargs()
    base["chunks"][0]["typing"] = "even"
    result = lyric_story_check(lyric_story_plan(base))
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-typing-even-spread"
    base["chunks"][0]["typing"] = "sideways"
    result = lyric_story_check(lyric_story_plan(base))
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-typing-unknown"


def test_lyric_story_marks_and_style_must_be_known():
    base = _lyric_story_good_kwargs()
    base["chunks"][0]["highlights"] = ["w1", "ghost"]
    base["chunks"][0]["squiggles"] = ["ghost"]
    base["style"] = {"text_color": "#fff", "mystery": 1}
    base["preset"] = "neon"
    result = lyric_story_check(lyric_story_plan(base))
    assert result["errors"] == 4
    assert {f["code"] for f in result["findings"]} == {
        "lyric-story-highlight-unknown-word",
        "lyric-story-squiggle-unknown-word",
        "lyric-story-style-unknown-key",
        "lyric-story-unknown-preset"}


def test_lyric_story_check_rejects_wrong_kind_and_lies():
    try:
        lyric_story_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")
    # A hand-edited findings list cannot pass the gate.
    plan = lyric_story_plan(_lyric_story_bad_kwargs())
    plan["findings"] = []
    plan["errors"] = 0
    assert lyric_story_check(plan)["errors"] == 17
    # A hand-edited word span is re-derived, not trusted.
    plan = lyric_story_plan(_lyric_story_good_kwargs())
    plan["chunks"][0]["words"][0]["end_s"] = 0.0
    result = lyric_story_check(plan)
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == \
        "lyric-story-word-bad-span"


def test_lyric_story_plan_needs_a_dict():
    try:
        lyric_story_plan("not a story")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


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
