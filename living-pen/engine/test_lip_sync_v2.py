"""Tests for energy-tier mouth shapes + crossfade plan in lip_sync."""


def test_energy_tier_boundaries():
    from lip_sync import energy_tier
    assert [energy_tier(e) for e in (0, 0.07, 0.08, 0.39, 0.4, 0.74, 0.75, 1)] \
        == [0, 0, 1, 1, 2, 2, 3, 3]
    for bad in (-0.1, 1.1, float("nan")):
        try:
            energy_tier(bad)
            raise AssertionError("bad energy must raise")
        except ValueError:
            pass


def test_mouth_shape_for_energy_and_phoneme():
    from lip_sync import MOUTH_SHAPES, mouth_shape_for
    assert len(MOUTH_SHAPES) == 9
    assert mouth_shape_for(0.0, "a") == "rest"          # silence rests
    assert mouth_shape_for(0.9, "m") == "closed"        # closure holds
    assert mouth_shape_for(0.5, "f") == "teeth"
    assert mouth_shape_for(0.5, "u") == "pucker"
    assert mouth_shape_for(0.2, "a") == "open"
    assert mouth_shape_for(0.9, "a") == "wide_open"     # widens with tier
    assert mouth_shape_for(0.9) == "wide_open"          # energy-only path
    try:
        mouth_shape_for(0.5, "q")
        raise AssertionError("unknown phoneme must raise")
    except ValueError:
        pass


def test_mouth_crossfade_plan_weights():
    from lip_sync import mouth_crossfade_plan
    plan = mouth_crossfade_plan([(0, "rest"), (0.5, "open")], fps=10,
                                fade_frames=2)
    assert len(plan) == 6                                # frames 0..5
    assert plan[0] == {"rest": 1.0} and plan[4] == {"rest": 1.0}
    assert abs(sum(plan[5].values()) - 1.0) < 1e-9
    assert 0 < plan[5]["open"] < 1 and plan[5]["rest"] > plan[5]["open"]
    hard = mouth_crossfade_plan([(0, "rest"), (0.2, "closed")], fps=10,
                                fade_frames=0)
    assert hard[-1] == {"closed": 1.0}
    for bad in ([(0.1, "rest")], [(0, "nope")], [(0, "rest"), (0, "open")]):
        try:
            mouth_crossfade_plan(bad, fps=10)
            raise AssertionError("bad cues must raise")
        except ValueError:
            pass


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
