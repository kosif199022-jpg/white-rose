"""Tests for film_pipeline. Run: python3 -m pytest test_film_pipeline.py
or: python3 test_film_pipeline.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_pipeline import (animatic_plan, make_shot, make_storyboard,
                           run_pipeline, stage_report, total_duration,
                           validate_storyboard)


def test_make_shot_rejects_bad_transition():
    try:
        make_shot("s1", "x", 1.0, transition="explode")
    except ValueError:
        return
    raise AssertionError("bad transition accepted")


def test_make_shot_rejects_zero_duration():
    try:
        make_shot("s1", "x", 0.0)
    except ValueError:
        return
    raise AssertionError("zero duration accepted")


def test_storyboard_totals_and_validation():
    board = make_storyboard("T", [
        make_shot("a", "one", 2.0), make_shot("b", "two", 3.0)])
    assert total_duration(board) == 5.0
    assert validate_storyboard(board)["valid"]


def test_storyboard_duplicate_id_invalid():
    board = make_storyboard("T", [
        make_shot("a", "one", 2.0), make_shot("a", "two", 3.0)])
    result = validate_storyboard(board)
    assert not result["valid"] and result["errors"]


def test_animatic_plan_frame_counts_exact():
    board = make_storyboard("T", [
        make_shot("a", "one", 2.5), make_shot("b", "two", 1.5)], fps=24)
    plan = animatic_plan(board)
    assert sum(p["frames"] for p in plan) == 96
    assert plan[0]["start_frame"] == 0 and plan[0]["end_frame"] == 60
    assert plan[1]["start_frame"] == 60 and plan[1]["end_frame"] == 96
    assert plan[0]["transition_out"] == "cut"


def test_run_pipeline_records_each_stage():
    calls = []

    def s1(ctx):
        calls.append("s1")
        ctx["x"] = 1
        return {"n": 1}

    def s2(ctx):
        assert ctx["x"] == 1
        calls.append("s2")
        return {}
    report = run_pipeline([("one", s1), ("two", s2)])
    assert report["ok"] and len(report["stages"]) == 2
    assert all(s["status"] == "done" for s in report["stages"])
    assert calls == ["s1", "s2"]


def test_run_pipeline_stops_on_failure():
    def boom(ctx):
        raise RuntimeError("kaboom")

    ran = []
    report = run_pipeline([("boom", boom),
                           ("never", lambda ctx: ran.append(1))])
    assert not report["ok"]
    assert report["stages"][0]["status"] == "failed"
    assert "kaboom" in report["stages"][0]["detail"]["error"]
    assert ran == []


def test_stage_report_shape():
    r = stage_report("lighting", "done", {"lux": 3}, 0.123)
    assert r["stage"] == "lighting" and r["status"] == "done"
    assert r["detail"] == {"lux": 3} and r["elapsed_s"] == 0.123


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
