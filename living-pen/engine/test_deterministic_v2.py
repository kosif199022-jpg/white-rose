"""Tests for keyed_random + determinism_plan (dev-10min 2026-12-06)."""
from deterministic import keyed_random, determinism_plan

def test_keyed_random_stable_and_bounded():
    v = keyed_random(42719, "p7", frame=200, channel=1)
    assert v == keyed_random(42719, "p7", frame=200, channel=1)
    assert 0.0 <= v < 1.0
    assert v != keyed_random(42719, "p7", frame=201, channel=1)
    assert v != keyed_random(42719, "p8", frame=200, channel=1)

def test_stateless_plan():
    p = determinism_plan(stateful=False, total_frames=240)
    assert p["strategy"] == "stateless" and p["worst_case_steps"] == 0

def test_stateful_plans():
    short = determinism_plan(stateful=True, total_frames=90)
    assert short["strategy"] == "fixed_step_replay"
    assert short["worst_case_steps"] == 89
    long = determinism_plan(stateful=True, total_frames=1000, checkpoint_every=240)
    assert long["strategy"] == "checkpoints"
    assert long["checkpoints"] == [0, 240, 480, 720, 960]
    assert long["worst_case_steps"] == 239

if __name__ == "__main__":
    test_keyed_random_stable_and_bounded(); test_stateless_plan(); test_stateful_plans()
    print("test_deterministic_v2: 3/3 PASS")
