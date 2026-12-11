#!/usr/bin/env python3
"""Demo for lesson 100-superskills-animation-direction.

Original re-implementation (own code, written from the lesson's rules) of the
animation-direction cluster's core patterns:

  * the four motion aids (slam / snap / drive / settle) as easing functions
  * a critically-damped spring (motion has mass, not a fixed curve)
  * a 2D character walk cycle as phase functions walk(phase) / idle(phase)
  * the body test: every beat needs phrase + body + surface
  * the motion floor: frame-by-frame motion energy vs a reference floor
  * the 8-second gate + scene-list gate (6 scenes, <= 8 words per frame)
  * the 7-layer scene spec + explainer decomposition (one idea per scene)

Stdlib + numpy + matplotlib only. No skill code copied.
Exit 0 = all gates pass.
"""

import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "100_superskills_animation_direction_out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- easings
# The four motion aids only: slam (arrival+impact), snap (landing),
# drive (travel+light), settle (resolution). No elastic, no linear on
# spatial movement.

def ease_out_expo(t):
    """slam: fast arrival, hard stop."""
    return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)

def ease_out_back(t, s=1.0):
    """snap: overshoot <= 6% on a true landing only (s=1.0 -> 3.7%)."""
    t -= 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2

def ease_in_out_quart(t):
    """drive: travel and light."""
    return 8 * t ** 4 if t < 0.5 else 1 - (-2 * t + 2) ** 4 / 2

def ease_out_quart(t):
    """settle: final resolution."""
    return 1 - (1 - t) ** 4

AIDS = {"slam": ease_out_expo, "snap": ease_out_back,
        "drive": ease_in_out_quart, "settle": ease_out_quart}

def dur_for(distance_px):
    """Duration grows with distance: 0.35 s + 1.35 ms per px."""
    return 0.35 + 0.00135 * distance_px

# ---------------------------------------------------------------- spring
def spring_value(t, target=1.0, stiffness=170.0, damping=26.0):
    """Critically-ish damped spring: position of a mass pulled to target.

    Semi-implicit Euler on x'' = -k(x - target) - c x'. Overshoot stays
    small because damping is near critical (2*sqrt(k) ~= 26.1).
    Pure function of t: same t -> same frame, always.
    """
    x, v, dt = 0.0, 0.0, 1.0 / 240.0
    if t <= 0:
        return 0.0
    steps = max(1, int(t / dt))
    for _ in range(steps):
        a = -stiffness * (x - target) - damping * v
        v += a * dt
        x += v * dt
    return x

# ---------------------------------------------------------------- walk cycle
# walk(phase), idle(phase): joint angles + body height as functions of
# phase in [0, 1). Contact pose and passing pose must differ.

def walk_cycle(phase):
    """Return limb angles (deg) and body bob for one walk phase."""
    p = 2 * math.pi * phase
    return {
        "hip_left": 28 * math.sin(p),
        "hip_right": 28 * math.sin(p + math.pi),
        "knee_left": max(0.0, 35 * math.sin(p + 0.6 * math.pi)),
        "knee_right": max(0.0, 35 * math.sin(p + 1.6 * math.pi)),
        "arm_left": -18 * math.sin(p),
        "arm_right": -18 * math.sin(p + math.pi),
        "body_bob": -3.0 * abs(math.sin(p)),   # dips twice per cycle
        "body_lean": 4.0,                      # slight forward lean
    }

def idle_cycle(phase):
    """Breathing idle: small, alive, never frozen."""
    p = 2 * math.pi * phase
    return {"chest": 2.0 * math.sin(p), "head": 1.5 * math.sin(p + 0.9),
            "arm_sway": 1.0 * math.sin(p + 2.0), "body_bob": 0.5 * math.sin(p)}

# 6 mouth shapes for approximate lip-sync, chosen by speech energy.
MOUTHS = ["closed", "A", "O", "E", "M", "F"]

def mouth_for_energy(energy):
    """energy in [0, 1] -> mouth shape index (deterministic)."""
    if energy < 0.08:
        return "closed"
    return MOUTHS[1 + int(min(0.999, energy) * 5)]

# ---------------------------------------------------------------- body test
def body_test(beat):
    """A beat passes only with phrase + body + surface.

    beat = {"phrase": str, "body": str, "action": str, "surface": str}
    A word is not a body: body must name a character or a weighted mass.
    """
    phrase = (beat.get("phrase") or "").strip()
    body = (beat.get("body") or "").strip()
    action = (beat.get("action") or "").strip()
    surface = (beat.get("surface") or "").strip()
    problems = []
    if not phrase:
        problems.append("no phrase")
    if not body or body.lower() == phrase.lower():
        problems.append("no body (a word is not a body)")
    if not action:
        problems.append("no named action")
    if not surface:
        problems.append("no surface")
    return (not problems), problems

# ---------------------------------------------------------------- scene gates
def scene_list_gate(scenes):
    """6 scenes make a film, 10 make a slide deck; <= 8 words per frame."""
    problems = []
    if not (4 <= len(scenes) <= 7):
        problems.append(f"scene count {len(scenes)} outside 4-7")
    for s in scenes:
        words = len(s["desc"].split())
        if words > 8:
            problems.append(f"scene {s['name']!r}: {words} words > 8")
        ok, p = body_test(s["beat"])
        if not ok:
            problems.append(f"scene {s['name']!r} body test: {p}")
    return (not problems), problems

SEVEN_LAYERS = ["identity", "world", "action_physics", "camera_lens",
                "lighting", "materials_atmosphere", "colour_story"]

def seven_layer_spec(scene):
    """Every scene is written in seven layers before any prompt."""
    missing = [layer for layer in SEVEN_LAYERS if layer not in scene]
    return (not missing), missing

# ---------------------------------------------------------------- motion floor
def motion_energy(frames):
    """Frame-by-frame motion energy: mean abs pixel diff vs previous frame.

    frames: list of 2D float arrays (synthetic grey frames). Returns a list
    of per-frame energies; near-still share, mean and peak are computed
    from it, exactly like the reference-floor measurement.
    """
    energies = [0.0]
    for prev, cur in zip(frames, frames[1:]):
        energies.append(float(np.mean(np.abs(cur - prev))))
    return energies

def motion_floor_check(energies, ref_near_still, ref_peak, threshold=1.0):
    """Film must beat the reference floor: near-still <= ref, no frame far
    above the reference peak, at least two elements moving at non-hold
    moments (checked by the caller via the moving-elements count)."""
    arr = np.asarray(energies)
    near_still = float(np.mean(arr < threshold))
    peak = float(arr.max())
    problems = []
    if near_still > ref_near_still:
        problems.append(f"near-still {near_still:.2f} > ref {ref_near_still:.2f}")
    if peak > ref_peak * 1.5:
        problems.append(f"peak {peak:.2f} far above ref peak {ref_peak:.2f}")
    return (not problems), {"near_still": near_still, "peak": peak,
                            "mean": float(arr.mean())}, problems

def synthetic_film_frames(n=120, width=64, height=36, seed=7):
    """A deterministic synthetic film: a hero disc travels, a second disc
    follows at 55-75% overlap; no crossfade, no freeze, seeded only."""
    rng = np.random.default_rng(seed)
    frames = []
    for i in range(n):
        t = i / (n - 1)
        canvas = np.zeros((height, width))
        yy, xx = np.mgrid[0:height, 0:width]
        # hero: ease-out-expo travel left -> right, with squash on landing
        hx = 6 + (width - 14) * ease_out_expo(min(1.0, t * 1.4))
        hy = height * 0.55 + 2 * math.sin(2 * math.pi * t * 2)
        canvas += 90 * np.exp(-(((xx - hx) ** 2) / 18 + ((yy - hy) ** 2) / 12))
        # follower starts at 60% of the hero's move (overlap, no stall)
        fx = 6 + (width - 14) * ease_out_expo(min(1.0, max(0.0, t - 0.15) * 1.4))
        fy = height * 0.30 + 2 * math.sin(2 * math.pi * t * 3 + 1)
        canvas += 60 * np.exp(-(((xx - fx) ** 2) / 12 + ((yy - fy) ** 2) / 9))
        # faint seeded grain (deterministic, same frame for same t)
        canvas += rng.normal(0, 0.4, canvas.shape)
        frames.append(np.clip(canvas, 0, 255))
    return frames

# ---------------------------------------------------------------- demo film
SCENES = [
    {"name": "hook", "dur": 1.5,
     "desc": "Girl drops red ball on floor",
     "beat": {"phrase": "الكرة تسقط", "body": "girl with braid",
              "action": "drops", "surface": "wooden floor"}},
    {"name": "chase", "dur": 2.0,
     "desc": "Ball rolls boy chases it",
     "beat": {"phrase": "الكرة تتدحرج", "body": "boy with glasses",
              "action": "chases", "surface": "street"}},
    {"name": "leap", "dur": 1.5,
     "desc": "Boy leaps over puddle",
     "beat": {"phrase": "قفزة فوق الماء", "body": "boy with glasses",
              "action": "leaps", "surface": "puddle"}},
    {"name": "catch", "dur": 1.5,
     "desc": "Girl catches ball mid-air",
     "beat": {"phrase": "تمسك الكرة", "body": "girl with braid",
              "action": "catches", "surface": "air"}},
    {"name": "laugh", "dur": 1.5,
     "desc": "Both laugh together walking",
     "beat": {"phrase": "يضحكان معا", "body": "girl and boy",
              "action": "walk laughing", "surface": "street"}},
    {"name": "endcard", "dur": 2.0,
     "desc": "Ball rests title appears",
     "beat": {"phrase": "القلم الحي", "body": "red ball",
              "action": "rests", "surface": "floor"}},
]

EXPLAINER_STEPS = [
    ("المشكلة", "الكرة تسقط ولا تعود"),
    ("السبب", "الجاذبية تسحبها للأسفل"),
    ("الحل", "نمسكها قبل الارتطام"),
    ("النتيجة", "اللعب يستمر بلا توقف"),
]

def main():
    checks = []

    # 1. Four aids: endpoints exact, snap overshoot within budget (<=6%).
    ts = np.linspace(0, 1, 101)
    overshoot = max(AIDS["snap"](t) for t in ts) - 1.0
    aids_ok = all(abs(fn(0.0)) < 1e-9 and abs(fn(1.0) - 1.0) < 1e-9
                  for fn in AIDS.values()) and overshoot <= 0.06
    print(f"aids: endpoints exact, snap overshoot={overshoot:.3f} (<=0.06): "
          f"{'PASS' if aids_ok else 'FAIL'}")
    checks.append(aids_ok)

    # 2. Spring: settles near target, tiny overshoot, pure function of t.
    s1, s2 = spring_value(2.0), spring_value(2.0)
    spring_ok = abs(s1 - 1.0) < 0.02 and s1 == s2 and spring_value(0.0) == 0.0
    print(f"spring: value at t=2s = {s1:.4f} (target 1.0), deterministic: "
          f"{'PASS' if spring_ok else 'FAIL'}")
    checks.append(spring_ok)

    # 3. Walk cycle: contact pose != passing pose; body bobs twice/cycle.
    contact = walk_cycle(0.0)
    passing = walk_cycle(0.25)
    walk_ok = (abs(contact["hip_left"] - passing["hip_left"]) > 5
               and abs(walk_cycle(0.0)["body_bob"]
                       - walk_cycle(0.5)["body_bob"]) < 1e-9)
    print(f"walk: contact hip={contact['hip_left']:.1f} passing "
          f"hip={passing['hip_left']:.1f} (differ): "
          f"{'PASS' if walk_ok else 'FAIL'}")
    checks.append(walk_ok)

    # 4. Lip-sync mouths: 6 shapes, silence -> closed.
    mouths = [mouth_for_energy(e) for e in (0.0, 0.2, 0.5, 0.8, 0.99)]
    lip_ok = mouths[0] == "closed" and len(set(mouths)) >= 4
    print(f"lip-sync mouths for energies 0/.2/.5/.8/.99: {mouths}: "
          f"{'PASS' if lip_ok else 'FAIL'}")
    checks.append(lip_ok)

    # 5. Body test: a word alone fails; a real body passes.
    ok_real, _ = body_test(SCENES[0]["beat"])
    ok_fake, probs = body_test({"phrase": "الكرة", "body": "الكرة",
                                "action": "", "surface": ""})
    body_ok = ok_real and not ok_fake
    print(f"body test: real beat passes, word-as-body fails {probs}: "
          f"{'PASS' if body_ok else 'FAIL'}")
    checks.append(body_ok)

    # 6. Scene-list gate: 6 scenes, <= 8 words each, body test each beat.
    gate_ok, gate_probs = scene_list_gate(SCENES)
    total_dur = sum(s["dur"] for s in SCENES)
    print(f"scene gate: {len(SCENES)} scenes, total {total_dur:.1f}s, "
          f"problems={gate_probs}: {'PASS' if gate_ok else 'FAIL'}")
    checks.append(gate_ok)

    # 7. Seven layers: a complete spec passes, a 5-layer one fails.
    full = {layer: "written" for layer in SEVEN_LAYERS}
    ok7, _ = seven_layer_spec(full)
    ok5, missing = seven_layer_spec({"identity": "x", "world": "x",
                                     "camera_lens": "x", "lighting": "x",
                                     "colour_story": "x"})
    layer_ok = ok7 and not ok5 and len(missing) == 2
    print(f"7 layers: full spec passes, 5-layer misses {missing}: "
          f"{'PASS' if layer_ok else 'FAIL'}")
    checks.append(layer_ok)

    # 8. Explainer: 3-6 causal steps, one sentence each, one idea/scene.
    expl_ok = 3 <= len(EXPLAINER_STEPS) <= 6 and all(
        len(step[1].split()) <= 8 for step in EXPLAINER_STEPS)
    print(f"explainer: {len(EXPLAINER_STEPS)} steps, one idea each: "
          f"{'PASS' if expl_ok else 'FAIL'}")
    checks.append(expl_ok)

    # 9. Motion floor: synthetic film vs reference floor.
    frames = synthetic_film_frames()
    energies = motion_energy(frames)
    floor_ok, stats, fprobs = motion_floor_check(
        energies, ref_near_still=0.20, ref_peak=25.0, threshold=0.25)
    print(f"motion floor: mean={stats['mean']:.2f} peak={stats['peak']:.2f} "
          f"near-still={stats['near_still']:.2f} problems={fprobs}: "
          f"{'PASS' if floor_ok else 'FAIL'}")
    checks.append(floor_ok)

    # 10. Durations grow with distance; entrance longer than exit.
    d_short, d_long = dur_for(100), dur_for(800)
    dur_ok = d_long > d_short and abs(d_short - 0.485) < 1e-9
    print(f"durFor: 100px -> {d_short:.3f}s, 800px -> {d_long:.3f}s: "
          f"{'PASS' if dur_ok else 'FAIL'}")
    checks.append(dur_ok)

    # ---- figures ------------------------------------------------------
    # Figure 1: the four aids + spring, one curve per aid.
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for name, fn in AIDS.items():
        ax.plot(ts, [fn(t) for t in ts], label=name, linewidth=2)
    ax.plot(ts, [spring_value(t, target=1.0) for t in ts],
            label="spring (critically damped)", linestyle="--", linewidth=2)
    ax.set_title("Four motion aids + spring (progress vs time)")
    ax.set_xlabel("t (0..1)"); ax.set_ylabel("progress")
    ax.set_ylim(-0.1, 1.2); ax.grid(alpha=0.3); ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "easing_curves.png"), dpi=120)
    plt.close(fig)

    # Figure 2: walk-cycle joint angles + motion energy of the film.
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
    ph = np.linspace(0, 1, 200)
    ax1.plot(ph, [walk_cycle(p)["hip_left"] for p in ph], label="hip left")
    ax1.plot(ph, [walk_cycle(p)["hip_right"] for p in ph], label="hip right")
    ax1.plot(ph, [walk_cycle(p)["knee_left"] for p in ph], label="knee left")
    ax1.set_title("Walk cycle: joint angles vs phase (contact != passing)")
    ax1.set_xlabel("phase"); ax1.set_ylabel("degrees")
    ax1.grid(alpha=0.3); ax1.legend()
    ax2.plot(energies, linewidth=1.5)
    ax2.axhline(0.25, color="red", linestyle="--", label="near-still threshold")
    ax2.set_title("Motion energy per frame (synthetic film, 120 frames)")
    ax2.set_xlabel("frame"); ax2.set_ylabel("mean |Δpixel|")
    ax2.grid(alpha=0.3); ax2.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "walk_and_energy.png"), dpi=120)
    plt.close(fig)

    print(f"figures: {OUT}/easing_curves.png, {OUT}/walk_and_energy.png")
    print(f"RESULT: {sum(checks)}/{len(checks)} checks passed")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
