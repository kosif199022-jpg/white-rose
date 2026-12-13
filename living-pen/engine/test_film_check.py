"""Tests for film_check. Run: python3 -m pytest test_film_check.py
or: python3 test_film_check.py (via the shared runner below)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_check import (Finding, Layer, check_report, check_storyboard,
                        contrast_ratio, estimate_text_width)
from film_pipeline import make_shot, make_storyboard


def _board(shots, width=1080, height=1920):
    return make_storyboard("test", shots, width=width, height=height)


def _clean_shot():
    return make_shot("s1", "a calm wide shot", 4.0,
                     camera={"kind": "push-in", "zoom": 0.1})


def test_clean_board_passes():
    board = _board([_clean_shot()])
    report = check_report(board)
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["findings"] == []


def test_out_of_frame():
    board = _board([_clean_shot()])
    layer = Layer("t1", "s1", x=1000, y=100, w=200, h=60, text="hi")
    rules = [f.rule for f in check_storyboard(board, [layer])]
    assert "out_of_frame" in rules


def test_safe_area_warning():
    board = _board([_clean_shot()])
    # 1080 wide: 5% margin is 54px; x=10 is inside the margin but in frame.
    layer = Layer("t1", "s1", x=10, y=100, w=400, h=60, text="hi")
    findings = check_storyboard(board, [layer])
    assert any(f.rule == "safe_area" and f.severity == "warning"
               for f in findings)
    assert not any(f.rule == "out_of_frame" for f in findings)


def test_text_overflow():
    board = _board([_clean_shot()])
    layer = Layer("t1", "s1", x=100, y=100, w=100, h=60,
                  font_size=48, text="this line is far too long for its box")
    rules = [f.rule for f in check_storyboard(board, [layer])]
    assert "text_overflow" in rules


def test_low_contrast():
    assert contrast_ratio("#000000", "#FFFFFF") == 21.0
    assert contrast_ratio("#FFFFFF", "#FFFFFF") == 1.0
    board = _board([_clean_shot()])
    layer = Layer("t1", "s1", x=100, y=100, w=400, h=60,
                  text="hi", fg="#777777", bg="#888888")
    rules = [f.rule for f in check_storyboard(board, [layer])]
    assert "low_contrast" in rules
    good = Layer("t2", "s1", x=100, y=200, w=400, h=60,
                 text="hi", fg="#FFFFFF", bg="#000000")
    assert "low_contrast" not in [f.rule for f in
                                  check_storyboard(board, [good])]


def test_estimate_text_width():
    assert estimate_text_width("ab", 100) == 120.0
    assert estimate_text_width("", 48) == 0.0


def test_too_fast_shot():
    board = _board([make_shot("s1", "blink", 0.2)])
    findings = check_storyboard(board)
    assert any(f.rule == "too_fast" and f.node == "s1" for f in findings)


def test_too_fast_text_reading_time():
    board = _board([make_shot("s1", "title card", 1.0)])
    layer = Layer("t1", "s1", x=100, y=100, w=800, h=60,
                  font_size=48, text="a very long line that needs seconds to read")
    rules = [f.rule for f in check_storyboard(board, [layer])]
    assert "too_fast" in rules


def test_dead_time():
    board = _board([make_shot("s1", "empty room", 5.0)])
    findings = check_storyboard(board)
    assert any(f.rule == "dead_time" and f.severity == "warning"
               for f in findings)
    # A camera move saves the same shot.
    board2 = _board([make_shot("s1", "empty room", 5.0,
                               camera={"kind": "pan", "angle": 10})])
    assert not any(f.rule == "dead_time" for f in check_storyboard(board2))


def test_nondeterministic():
    board = _board([make_shot("s1", "crowd", 2.0,
                              camera={"kind": "drift", "seed": "random"})])
    findings = check_storyboard(board)
    assert any(f.rule == "nondeterministic" for f in findings)


def test_report_counts_and_order():
    board = _board([
        make_shot("s1", "blink", 0.2),
        make_shot("s2", "empty room", 5.0),
    ])
    report = check_report(board)
    assert report["passed"] is False
    assert report["errors"] == 1          # too_fast on s1
    assert report["warnings"] == 1        # dead_time on s2
    assert report["findings"][0]["start_s"] == 0.0
    assert isinstance(report["findings"][0], dict)


def test_bad_colour_is_a_finding_not_a_crash():
    board = _board([_clean_shot()])
    layer = Layer("t1", "s1", x=100, y=100, w=400, h=60,
                  text="hi", fg="not-a-colour", bg="#000000")
    rules = [f.rule for f in check_storyboard(board, [layer])]
    assert "low_contrast" in rules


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
