"""Tests for painting composition / draw-on stage planning (v2 additions)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from painting import composition_check, draw_on_stage_plan  # noqa: E402


def test_stage_plan_monotonic_and_complete():
    plan = draw_on_stage_plan(100, 4)
    assert [p["marks_shown"] for p in plan] == [25, 50, 75, 100]
    assert plan[-1]["fraction"] == 1.0
    weighted = draw_on_stage_plan(90, 3, weights=[1, 2, 3])
    assert [p["marks_shown"] for p in weighted] == [15, 45, 90]


def test_stage_plan_guards():
    for bad in [(0, 3), (10, 0), (10, 3)]:
        try:
            draw_on_stage_plan(bad[0], bad[1],
                               weights=[1, 0, 1] if bad == (10, 3) else None)
        except ValueError:
            pass
        else:
            raise AssertionError(bad)
    # More stages than marks: still monotonic, ends complete, no repeats lost.
    plan = draw_on_stage_plan(2, 5)
    assert plan[-1]["marks_shown"] == 2
    assert all(b["marks_shown"] >= a["marks_shown"]
               for a, b in zip(plan, plan[1:]))


def test_composition_check():
    layers = [{"name": "paper", "coverage": 1.0, "depth": 0},
              {"name": "wash", "coverage": 0.55, "depth": 1},
              {"name": "subject", "coverage": 0.30, "depth": 2}]
    ok = composition_check(layers, focal=(0.36, 0.40))
    assert ok["ok"] and ok["breathing"] == 0.45
    bad = composition_check(
        [{"name": "subject", "coverage": 0.95, "depth": 2},
         {"name": "subject", "coverage": 0.9, "depth": 1}],
        focal=(1.2, 0.5))
    assert not bad["ok"]
    assert {"duplicate_layer", "depth_not_ordered", "focal_outside",
            "no_background", "breathing_too_low"} <= set(bad["errors"])


if __name__ == "__main__":
    test_stage_plan_monotonic_and_complete()
    test_stage_plan_guards()
    test_composition_check()
    print("3/3 PASS")
