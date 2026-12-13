"""Red Rose keyframe interpolation: time-normalized and independently testable.

A track is a list of points {t:0..1, value:number, ease: linear|smooth|hold}.
The easing value belongs to the *arriving* keyframe.

Motion-language additions (from the film/animation repo studies):
- closed-form springs (``spring_closed_form`` / ``om_spring``): the
  analytic damped-oscillator solution — no per-frame integration, so a
  value at time *t* is a pure function of *t* (deterministic, seekable).
  OM.spring defaults (stiffness 200, damping 12, mass 0.6) are the
  punch-in / pop numbers measured in the motion-skills study.
- retargetable spring tracks (``spring_track`` / ``spring_step_response``
  / ``step_time_to``): one analytic step response per target change,
  summed (the product-launch-motion ``Track`` model), plus the
  settle-lead time — issue a target that early and it has arrived by
  the beat.
- one smooth move per element (``smooth_move`` / ``check_one_move``):
  an element does exactly one eased move per beat — ease-in-out, no pop
  or bounce — so the eye can follow one thing at a time.
- twenty motion languages (``MOTION_LANGUAGES``): named, parameterised
  motion vocabularies an element can speak; ``motion_language`` looks
  one up, ``morph_bridge`` blends two shapes through one.
- cubic-bezier easing presets (``EASING_PRESETS`` / ``bezier_ease`` /
  ``preset_ease``) + measured duration bands (``MOTION_DURATIONS``):
  EO/EIO/EI/POP control points and entrance/exit/pop/camera/stagger/
  hold timings from the SaaS motion-design study (Okeha/tonydevs-skills,
  studied 2026-12-05) — numbers only, solver written from scratch, so a
  move is a pure function of its phase (frame-exact, seekable).
- riso-windowseat motion kit (``cue_phase`` / ``hold_step`` /
  ``hold_on_twos`` / ``ease_in_quad`` / ``ease_out_quad`` /
  ``ease_out_cubic`` / ``ease_in_out_cubic`` / ``settle`` / ``wander`` /
  ``loop_fade_life`` / ``loop_phase_in`` / ``mass_ease`` /
  ``check_mass_variety``): deterministic time functions from the
  sevenevesai/riso-windowseat study (MIT, 2026-12-08) — every frame a
  pure function of time, easing as a claim about mass (stone lands
  early, leaf drifts near-linear, iris area grows as its square),
  loops that fade in/out instead of wrapping the picture. Model and
  numbers only; all functions written from scratch here.
- khatt curved calligraphy (``arc_warp_plan`` / ``ring_text_plan`` /
  ``star_points`` / ``arc_warp_check``): Arabic text laid point-by-point
  along an arc from glyph advances, span clamped to [1.8, 2.6] rad,
  chord error within 1.5 px; ring text repeats outward by 0.45 em, at
  most 8 repeats, until the radius reaches 1.7 em; the 8-point star
  centre is two squares at 45 degrees, inner radius 0.42 x outer.
  From the M-Alkassem/khatt study (MIT, 2026-12-08) — model and
  numbers only; all functions written from scratch here.
- the 12 principles of animation (``MOTION_PRINCIPLES`` /
  ``motion_principles_plan`` / ``motion_principles_check``): Disney's
  twelve (Johnston & Thomas, "The Illusion of Life", 1981), as the
  Pen's motion rules — squash & stretch keeps volume (sx*sy ~ 1), a
  big move needs an anticipation counter-move, one focus per beat,
  the method (straight-ahead / pose-to-pose) is declared, trailing
  parts follow through, main moves ease in and out, spatial moves
  travel on arcs, a secondary action never competes with the focus,
  timing fits the mass, exaggeration stays above 1.0, and the appeal
  note is written down. Model from the iart-ai/motion-design-skills
  ``animation-principles`` skill (MIT, studied 2026-12-09) — model
  and numbers only, all functions written from scratch here; the
  same twelve also live as PRINCIPLE-01..12 in the Director's
  rule registry (pen_director.py).
"""
import hashlib
import math

__all__ = ["sample", "scalar", "spring_closed_form", "om_spring",
           "underdamped_spring", "spring_step_response", "spring_track",
           "step_time_to", "smooth_move", "check_one_move",
           "MOTION_LANGUAGES", "motion_language", "list_motion_languages",
           "morph_bridge", "OM_SPRING_DEFAULTS", "ONE_MOVE_PER_BEAT",
           "EASING_PRESETS", "MOTION_DURATIONS", "bezier_ease",
           "preset_ease", "CLIP_CHANNELS", "CLIP_EASINGS",
           "clip_validate", "clip_inspect", "tween_plan",
           "shape_hint_check", "retarget_pose", "actor_crossfade_plan",
           "cue_phase", "hold_step", "hold_on_twos",
           "ease_in_quad", "ease_out_quad", "ease_out_cubic",
           "ease_in_out_cubic", "settle", "wander",
           "loop_fade_life", "loop_phase_in",
           "MASS_EASINGS", "mass_ease", "check_mass_variety",
           "ARC_SPAN_MIN_RAD", "ARC_SPAN_MAX_RAD",
           "ARC_CHORD_TOLERANCE_PX", "RING_GAP_EM", "RING_MAX_REPEATS",
           "RING_MIN_RADIUS_EM", "STAR_INNER_RATIO", "MIRROR_GAP_EM",
           "MARGIN_EM", "arc_warp_plan", "ring_text_plan", "star_points",
           "arc_warp_check",
           "MOTION_PRINCIPLES", "MOTION_PRINCIPLE_METHODS",
           "MOTION_PRINCIPLE_SQUASH_TOL",
           "MOTION_PRINCIPLE_MIN_DURATION_S",
           "MOTION_PRINCIPLE_MAX_DURATION_S",
           "MOTION_PRINCIPLE_BIG_MOVE_PX",
           "MOTION_PRINCIPLE_BIG_TURN_DEG",
           "MOTION_PRINCIPLE_SCALE_MIN",
           "MOTION_PRINCIPLE_SCALE_MAX",
           "motion_principles_plan", "motion_principles_check",
           "motion_principles_report", "motion_principles_text"]


def _spring_params(stiffness, damping, mass):
    """Damping ratio zeta and natural frequency omega0 of a spring."""
    k = float(stiffness)
    c = float(damping)
    m = float(mass)
    if k <= 0 or c < 0 or m <= 0:
        raise ValueError("stiffness and mass must be positive, "
                         "damping non-negative")
    omega0 = math.sqrt(k / m)
    zeta = c / (2.0 * math.sqrt(k * m))
    return zeta, omega0


def spring_closed_form(t, target, stiffness, damping, mass=1.0,
                       x0=0.0, v0=0.0):
    """Closed-form position of a damped spring at time *t* (seconds).

    Analytic solution of ``m x'' + c x' + k (x - target) = 0`` starting
    at ``x0`` with velocity ``v0``. Handles all three regimes:

    - under-damped (zeta < 1): decaying oscillation — the "live"
      overshoot a pose settle or a pop needs;
    - critically damped (zeta == 1): fastest return without overshoot;
    - over-damped (zeta > 1): slow creep back, no oscillation.

    At t = 0 the result is exactly ``x0``; as t -> infinity it tends
    to ``target``. No integration, no state: the same (t, params)
    always gives the same value.
    """
    t = float(t)
    if t < 0:
        raise ValueError("t must be non-negative")
    zeta, omega0 = _spring_params(stiffness, damping, mass)
    target = float(target)
    x0 = float(x0)
    v0 = float(v0)
    d0 = x0 - target  # displacement from equilibrium at t = 0
    if t == 0.0:
        return x0
    if zeta < 1.0:
        # Under-damped: e^(-zeta w t) (A cos(wd t) + B sin(wd t)).
        wd = omega0 * math.sqrt(1.0 - zeta * zeta)
        a = d0
        b = (v0 + zeta * omega0 * d0) / wd
        env = math.exp(-zeta * omega0 * t)
        return target + env * (a * math.cos(wd * t)
                               + b * math.sin(wd * t))
    if zeta == 1.0:
        # Critically damped: e^(-w t) (d0 + (v0 + w d0) t).
        return target + math.exp(-omega0 * t) * (
            d0 + (v0 + omega0 * d0) * t)
    # Over-damped: e^(-w t) (A cosh + B sinh) form, via two real roots.
    disc = math.sqrt(zeta * zeta - 1.0)
    r1 = -omega0 * (zeta - disc)
    r2 = -omega0 * (zeta + disc)
    # x(t) = target + A e^(r1 t) + B e^(r2 t), A + B = d0,
    # A r1 + B r2 = v0.
    a = (v0 - r2 * d0) / (r1 - r2)
    b = d0 - a
    return target + a * math.exp(r1 * t) + b * math.exp(r2 * t)


# OM.spring defaults: punch-in 1 -> 1.12 and word-pop springs measured
# in the motion-skills study (damping 12, stiffness 200, mass 0.6).
OM_SPRING_DEFAULTS = {"stiffness": 200.0, "damping": 12.0, "mass": 0.6}


def om_spring(t, start, end, stiffness=None, damping=None, mass=None):
    """OM.spring: closed-form spring from *start* to *end* at time *t*.

    Defaults are :data:`OM_SPRING_DEFAULTS` (stiffness 200, damping
    12, mass 0.6 — under-damped, zeta ~ 0.55, one visible overshoot
    that settles). At t = 0 the value is exactly *start*; it settles
    on *end*.
    """
    d = dict(OM_SPRING_DEFAULTS)
    if stiffness is not None:
        d["stiffness"] = stiffness
    if damping is not None:
        d["damping"] = damping
    if mass is not None:
        d["mass"] = mass
    return spring_closed_form(t, end, d["stiffness"], d["damping"],
                              d["mass"], x0=start, v0=0.0)


def underdamped_spring(t, target, stiffness, damping, mass=1.0,
                       x0=0.0, v0=0.0):
    """A spring that MUST be under-damped (zeta < 1): raises ValueError
    otherwise. Used for pose settles and live overshoot, where the
    overshoot itself is the point."""
    zeta, _ = _spring_params(stiffness, damping, mass)
    if zeta >= 1.0:
        raise ValueError("under-damped spring needs zeta < 1, got %.3f"
                         % zeta)
    return spring_closed_form(t, target, stiffness, damping, mass,
                              x0=x0, v0=v0)


def spring_step_response(tau, stiffness, damping, mass=1.0):
    """Unit step response of a damped spring at time *tau* >= 0.

    0 at tau = 0, tends to 1 as tau grows — the fraction of the way
    from the start value to the target after *tau* seconds. Built on
    :func:`spring_closed_form` (a 0 -> 1 spring starting at rest), so
    it inherits the analytic solution in all three damping regimes.
    """
    tau = float(tau)
    if tau < 0:
        raise ValueError("tau must be non-negative")
    return spring_closed_form(tau, 1.0, stiffness, damping, mass,
                              x0=0.0, v0=0.0)


def spring_track(t, changes, stiffness, damping, mass=1.0, x0=0.0):
    """Retargetable spring: one analytic spring per target change.

    *changes* is a list of ``(time_s, target)`` pairs; each change
    retargets the spring, and the value at *t* is the sum of one unit
    step response per change (the product-launch-motion ``Track``
    model: a target is a step, the track is the sum of its steps).
    Before the first change the value is *x0*; it settles on the last
    target. The sum is exact because the spring equation is linear
    (superposition), and the value and velocity stay continuous at
    every change — a step response starts at 0 with zero velocity.
    Pure function of *t*: no integration, no state, seekable.
    """
    t = float(t)
    if t < 0:
        raise ValueError("t must be non-negative")
    ordered = sorted((float(tm), float(v)) for tm, v in changes)
    if any(tm < 0 for tm, _ in ordered):
        raise ValueError("change times must be non-negative")
    value = float(x0)
    prev = float(x0)
    for tm, target in ordered:
        if t >= tm:
            value += (target - prev) * spring_step_response(
                t - tm, stiffness, damping, mass)
        prev = target
    return value


def step_time_to(stiffness, damping, mass=1.0, frac=0.99):
    """Seconds for the step response to first reach *frac* of the way.

    Settle-lead: issue a target this early and it has (nearly)
    arrived by the beat. Found by scanning for the first bracket
    where the analytic step response crosses *frac*, then bisecting
    inside it — deterministic, no integration.
    """
    frac = float(frac)
    if not 0.0 < frac < 1.0:
        raise ValueError("frac must be in (0, 1)")
    _, omega0 = _spring_params(stiffness, damping, mass)
    hi = 100.0 / omega0
    if spring_step_response(hi, stiffness, damping, mass) < frac:
        raise ValueError("step response never reaches frac")
    steps = 1000
    prev_t, prev_v = 0.0, 0.0
    lo = hi
    for i in range(1, steps + 1):
        ti = hi * i / steps
        vi = spring_step_response(ti, stiffness, damping, mass)
        if vi >= frac:
            lo = prev_t
            hi = ti
            break
        prev_t, prev_v = ti, vi
    else:  # pragma: no cover - guarded by the hi check above
        return hi
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if spring_step_response(mid, stiffness, damping, mass) < frac:
            lo = mid
        else:
            hi = mid
    return hi


def smooth_move(t, duration, start, end):
    """One smooth move: ease-in-out (smoothstep) from *start* to *end*.

    Exactly one move, no pop, no bounce: the value at t = 0 is *start*,
    at t = duration is *end*, and the velocity is zero at both ends.
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    u = phase * phase * (3.0 - 2.0 * phase)  # smoothstep
    return float(start) + (float(end) - float(start)) * u


# One smooth move per element per beat: an element may not start a
# second move while the first is still running.
ONE_MOVE_PER_BEAT = True


def check_one_move(moves):
    """Check that no element has two overlapping moves.

    *moves* is a list of ``{"element": str, "start": s, "end": s}``.
    Returns ``{"ok": bool, "violations": [...]}`` — a violation names
    the element and the two overlapping moves. Empty input is ok.
    """
    by_element = {}
    for m in moves:
        by_element.setdefault(str(m["element"]), []).append(m)
    violations = []
    for element, ms in sorted(by_element.items()):
        ordered = sorted(ms, key=lambda m: (float(m["start"]),
                                            float(m["end"])))
        for a, b in zip(ordered, ordered[1:]):
            if float(b["start"]) < float(a["end"]):
                violations.append(
                    "%s moves twice at once: [%.2f, %.2f] overlaps "
                    "[%.2f, %.2f]" % (element, float(a["start"]),
                                      float(a["end"]), float(b["start"]),
                                      float(b["end"])))
    return {"ok": not violations, "violations": violations}


# Twenty motion languages: name -> parameters. Each language is a
# named, parameterised way an element may move; the parameters are the
# Pen's own numbers for that language (see the per-language doc note).
# A language is chosen by name; ``motion_language`` returns its params.
MOTION_LANGUAGES = {
    "ken-burns": {"zoom": 0.12, "duration_s": (16.0, 20.0),
                  "easing": "smooth", "note": "slow push-in 12%"},
    "spring-pop": {"stiffness": 200.0, "damping": 12.0, "mass": 0.6,
                   "overshoot": True, "note": "pop in with one bounce"},
    "ease-out-burst": {"peak": 0.06, "easing": "ease-out-cubic",
                       "note": "fast start, settle"},
    "slow-push": {"scale_from": 1.00, "scale_to": 1.05,
                  "note": "one extremely slow push per scene"},
    "slow-pull": {"scale_from": 1.06, "scale_to": 1.00,
                  "note": "one extremely slow pull per scene"},
    "morph-bridge": {"duration_s": 0.6, "easing": "smooth",
                     "note": "one shape becomes the next"},
    "whip-pan": {"angle_deg": 35.0, "duration_s": 0.25,
                 "blur": True, "note": "fast pan with motion blur"},
    "breathing-zoom": {"amplitude": 0.015, "period_s": 4.0,
                       "note": "subtle continuous zoom, never static"},
    "drift": {"amplitude_px": 6.0, "period_s": 8.0,
              "note": "tiny constant drift so the frame never dies"},
    "parallax-dolly": {"pan_frac": 0.16, "zoom_frac": 0.08,
                       "note": "layers move 1/(1+depth)"},
    "orbit": {"angle_deg": 20.0, "duration_s": 6.0,
              "note": "camera circles the subject"},
    "match-cut": {"hold_frames": 2, "note": "graphic match across cut"},
    "smash-in": {"scale_from": 1.6, "scale_to": 1.0, "duration_s": 0.18,
                 "easing": "ease-out", "note": "state switch, hard land"},
    "settle-hold": {"settle_s": 0.4, "note": "hold still after landing"},
    "rise-blur": {"rise_px": 24.0, "blur_from": 12.0, "blur_to": 0.0,
                  "duration_s": 0.5, "note": "words rise out of blur"},
    "strike": {"duration_s": 0.3, "note": "cross out the 'not X'"},
    "counter": {"duration_s": 1.0, "note": "count only real numbers"},
    "scroll-tour": {"speed_frac_s": 0.10, "pause_s": 1.5,
                    "note": "slow scroll, stop before key items"},
    "magnify": {"scale": 2.0, "duration_s": 0.8,
                "note": "lift a detail out and keep it"},
    "carry": {"duration_s": 0.5, "note": "one thing survives the cut"},
}


def list_motion_languages():
    """The 20 registered motion-language names, sorted."""
    return sorted(MOTION_LANGUAGES)


def motion_language(name):
    """A copy of one motion language's parameter dict.

    Raises KeyError for an unknown language name.
    """
    if name not in MOTION_LANGUAGES:
        raise KeyError("unknown motion language %r; known: %s"
                       % (name, ", ".join(list_motion_languages())))
    return dict(MOTION_LANGUAGES[name])


def morph_bridge(t, duration, shape_a, shape_b):
    """Morph one shape into another over *duration*.

    Each shape is a dict of numeric parameters (e.g. ``{"x": 0,
    "scale": 1.0}``); both shapes must share the same keys. The blend
    is one smooth move (smoothstep), so the morph has a single
    ease-in-out and no pop. Returns the blended parameter dict.
    """
    if float(duration) <= 0:
        raise ValueError("duration must be positive")
    if set(shape_a) != set(shape_b):
        raise ValueError("morph shapes must share the same keys")
    phase = max(0.0, min(1.0, float(t) / float(duration)))
    u = phase * phase * (3.0 - 2.0 * phase)
    return {k: float(shape_a[k]) + (float(shape_b[k]) - float(shape_a[k])) * u
            for k in shape_a}


def sample(track, phase, default=0.0):
    """Interpolate a validated scalar track at a normalized phase 0..1."""
    if not isinstance(phase,(int,float)) or not math.isfinite(phase):
        raise ValueError('phase must be finite')
    if track is None:
        return float(default)
    if not isinstance(track,list) or not 1 <= len(track) <= 64:
        raise ValueError('track requires 1..64 keyframes')
    keys=[]
    prev=-1.0
    for key in track:
        if not isinstance(key,dict): raise ValueError('keyframe must be an object')
        t=key.get('t');v=key.get('value');ease=key.get('ease','smooth')
        if not isinstance(t,(int,float)) or not isinstance(v,(int,float)) or not math.isfinite(t) or not math.isfinite(v):
            raise ValueError('time and value must be finite numbers')
        if not 0 <= t <= 1 or t <= prev: raise ValueError('keyframe times must increase in 0..1')
        if ease not in ('linear','smooth','hold'): raise ValueError('unsupported easing')
        keys.append((float(t),float(v),ease))
        prev=t
    phase=max(0.0,min(1.0,phase))
    if phase <= keys[0][0]:return keys[0][1]
    if phase >= keys[-1][0]:return keys[-1][1]
    for left,right in zip(keys,keys[1:]):
        if left[0] <= phase <= right[0]:
            u=(phase-left[0])/(right[0]-left[0])
            if right[2]=='hold': u=0
            elif right[2]=='smooth':u=u*u*(3-2*u)
            return left[1]+(right[1]-left[1])*u
    raise AssertionError('no segment')


def scalar(spec, phase, fallback, minimum, maximum):
    val=sample(spec,phase,fallback)
    if not minimum <= val <= maximum:
        raise ValueError(f'interpolated value {val} exceeds [{minimum}, {maximum}]')
    return val


# Cubic-bezier easing presets: name -> (x1, y1, x2, y2) control points
# (endpoints fixed at (0,0) and (1,1), as in CSS). EO entrances land
# soft, EIO camera/position, EI exits, POP pills/chips overshoot > 1.
EASING_PRESETS = {
    "EO": (0.16, 1.0, 0.3, 1.0),
    "EIO": (0.65, 0.0, 0.35, 1.0),
    "EI": (0.7, 0.0, 0.84, 0.0),
    "POP": (0.34, 1.56, 0.64, 1.0),
}

# Measured duration bands in seconds (min, max); caption stagger is
# frames per word and the readable-text hold is a floor, kept apart.
MOTION_DURATIONS = {
    "entrance_s": (0.6, 0.9),
    "exit_s": (0.3, 0.35),
    "pop_s": (0.3, 0.4),
    "camera_push_s": (1.0, 1.6),
    "stagger_s": (0.1, 0.3),
    "caption_stagger_frames": (3, 5),
    "min_text_hold_s": 1.5,
}


def bezier_ease(phase, x1, y1, x2, y2):
    """CSS cubic-bezier easing: eased value for *phase* in 0..1.

    Solves x(u) = phase for the curve parameter u by bisection (x is
    monotonic when 0 <= x1, x2 <= 1), then returns y(u). y may leave
    0..1 (POP overshoots); endpoints are exact: 0 -> 0, 1 -> 1.
    """
    phase = float(phase)
    if not math.isfinite(phase):
        raise ValueError("phase must be finite")
    if not (0.0 <= float(x1) <= 1.0 and 0.0 <= float(x2) <= 1.0):
        raise ValueError("bezier x control points must be in 0..1")
    phase = max(0.0, min(1.0, phase))
    if phase in (0.0, 1.0):
        return phase
    lo, hi = 0.0, 1.0
    for _ in range(60):
        u = 0.5 * (lo + hi)
        x = (3.0 * (1.0 - u) ** 2 * u * float(x1)
             + 3.0 * (1.0 - u) * u ** 2 * float(x2) + u ** 3)
        if x < phase:
            lo = u
        else:
            hi = u
    u = 0.5 * (lo + hi)
    return (3.0 * (1.0 - u) ** 2 * u * float(y1)
            + 3.0 * (1.0 - u) * u ** 2 * float(y2) + u ** 3)


def preset_ease(name, phase):
    """Eased value of a named preset (EO/EIO/EI/POP) at *phase*."""
    if name not in EASING_PRESETS:
        raise KeyError("unknown easing preset %r; known: %s"
                       % (name, ", ".join(sorted(EASING_PRESETS))))
    return bezier_ease(phase, *EASING_PRESETS[name])


def scene_envelope(t, start, end, enter_frac=0.10, hold_end=0.85,
                   rise_px=24.0, exit_px=-12.0):
    """Opacity/offset envelope for one scene in a half-open window.

    The window is [start, end): outside it the scene is hidden, so
    adjacent scenes never overlap and t == start belongs to the
    entering scene (not the previous one). Inside, the first
    *enter_frac* eases in (ease-out cubic, rising from *rise_px*),
    the middle holds at full opacity, and the tail after *hold_end*
    fades out linearly toward *exit_px*. Pure function of t.
    Returns {"opacity", "ty", "phase"} with phase one of
    "hidden"/"enter"/"hold"/"exit".
    """
    t, start, end = float(t), float(start), float(end)
    if not all(math.isfinite(v) for v in (t, start, end)):
        raise ValueError("t/start/end must be finite")
    if end <= start:
        raise ValueError("end must be after start")
    if not (0.0 < enter_frac < hold_end < 1.0):
        raise ValueError("need 0 < enter_frac < hold_end < 1")
    if t < start or t >= end:
        return {"opacity": 0.0, "ty": 0.0, "phase": "hidden"}
    prog = (t - start) / (end - start)
    if prog < enter_frac:
        u = prog / enter_frac
        eased = 1.0 - (1.0 - u) ** 3
        return {"opacity": eased, "ty": rise_px * (1.0 - eased),
                "phase": "enter"}
    if prog < hold_end:
        return {"opacity": 1.0, "ty": 0.0, "phase": "hold"}
    u = (prog - hold_end) / (1.0 - hold_end)
    return {"opacity": 1.0 - u, "ty": exit_px * u, "phase": "exit"}


def series_layout(durations_frames, offsets=None):
    """Lay segments back-to-back (Series model), offsets shift starts.

    Each segment starts where the previous ended plus its offset
    (negative offset = crossfade overlap, positive = gap). Returns
    placements [{index,start,end,overlap_prev,gap_prev}], total_frames
    (last end; last frame index is total-1) and overlaps list.
    Frame counts are ints >=1; a start may not go before frame 0.
    """
    durations = [int(d) for d in durations_frames]
    if not durations or any(d < 1 for d in durations):
        raise ValueError("durations must be non-empty ints >= 1")
    offs = [0] * len(durations) if offsets is None else [int(o) for o in offsets]
    if len(offs) != len(durations):
        raise ValueError("offsets must match durations length")
    placements, cursor = [], 0
    for i, (dur, off) in enumerate(zip(durations, offs)):
        start = cursor + (off if i else 0)
        if start < 0:
            raise ValueError("segment start before frame 0")
        prev_end = placements[-1]["end"] if placements else start
        placements.append({"index": i, "start": start, "end": start + dur,
                           "overlap_prev": max(0, prev_end - start) if i else 0,
                           "gap_prev": max(0, start - prev_end) if i else 0})
        cursor = start + dur
    return {"placements": placements, "total_frames": cursor,
            "last_frame": cursor - 1,
            "overlaps": [p["overlap_prev"] for p in placements[1:]
                         if p["overlap_prev"]]}


def frame_interpolate(frame, in_range, out_range, clamp=True):
    """Map frame through piecewise-linear stops (interpolate model).

    Clamped by default: outside the input range the value holds at
    the end stops instead of extrapolating past them (opacity > 1
    trap). clamp=False extrapolates the end segments linearly.
    """
    xs = [float(x) for x in in_range]
    ys = [float(y) for y in out_range]
    if len(xs) != len(ys) or len(xs) < 2:
        raise ValueError("in/out ranges must match, >= 2 stops")
    if any(b <= a for a, b in zip(xs, xs[1:])):
        raise ValueError("in_range must be strictly increasing")
    f = float(frame)
    if clamp:
        f = max(xs[0], min(xs[-1], f))
    if f <= xs[0]:
        i = 0
    elif f >= xs[-1]:
        i = len(xs) - 2
    else:
        i = next(j for j in range(len(xs) - 1) if xs[j] <= f <= xs[j + 1])
    u = (f - xs[i]) / (xs[i + 1] - xs[i])
    return ys[i] + u * (ys[i + 1] - ys[i])

CLIP_CHANNELS = ("x", "y", "rotation", "scaleX", "scaleY", "shearX", "shearY")
CLIP_EASINGS = ("linear", "step", "easeIn", "easeOut", "easeInOut", "bezier")


def clip_validate(name, duration, fps, poses, bone_names, loop=False,
                  existing=(), replace=False, expected_revision=None,
                  revision=None):
    """Validate a whole skeletal clip before committing any of it.

    Model (Keyframe.it study 2026-12-06, from scratch): every pose is
    checked first — unique times inside the duration, real bone names,
    known transform channels, known easing (bezier needs [x1,y1,x2,y2]
    with x in 0..1) — plus duration/fps/pose-count limits, an existing
    name needing replace=True, and a stale-revision guard. Returns
    {"ok", "errors", "clip"}; clip is None unless ok, so a bad clip
    changes nothing. loop=True copies the first pose to duration,
    overriding any supplied end pose. Partial channels carry forward
    from setup (absent = setup value), never from the playhead.
    """
    errors = []
    if not str(name).strip():
        errors.append("name empty")
    if name in set(existing) and not replace:
        errors.append("clip exists; replace required")
    if expected_revision is not None and expected_revision != revision:
        errors.append("stale revision")
    try:
        duration, fps = float(duration), float(fps)
    except (TypeError, ValueError):
        return {"ok": False, "errors": errors + ["duration/fps not numeric"],
                "clip": None}
    if not (0.05 <= duration <= 120.0):
        errors.append("duration outside 0.05..120s")
    if not (1 <= fps <= 60):
        errors.append("fps outside 1..60")
    poses = list(poses or [])
    if not (1 <= len(poses) <= 2048):
        errors.append("poses outside 1..2048")
    bones = set(bone_names or [])
    if not bones:
        errors.append("no bone names")
    seen, norm = set(), []
    for p in poses:
        t = p.get("time") if isinstance(p, dict) else None
        if not isinstance(t, (int, float)) or not math.isfinite(t):
            errors.append("pose time not finite"); continue
        if t in seen:
            errors.append(f"duplicate pose time {t}")
        seen.add(t)
        if not (0.0 <= t <= duration):
            errors.append(f"pose time {t} outside duration")
        ease = p.get("ease", "easeInOut")
        if ease not in CLIP_EASINGS:
            errors.append(f"unknown easing {ease}")
        if ease == "bezier":
            b = p.get("bezier")
            if not (isinstance(b, (list, tuple)) and len(b) == 4
                    and all(isinstance(v, (int, float)) for v in b)
                    and 0 <= b[0] <= 1 and 0 <= b[2] <= 1):
                errors.append("bezier needs [x1,y1,x2,y2], x in 0..1")
        pb = p.get("bones") or {}
        for bone, chans in pb.items():
            if bone not in bones:
                errors.append(f"unknown bone {bone}")
            for ch, v in (chans or {}).items():
                if ch not in CLIP_CHANNELS:
                    errors.append(f"unknown channel {ch}")
                elif not isinstance(v, (int, float)) or not math.isfinite(v):
                    errors.append(f"channel {bone}.{ch} not finite")
        norm.append({"time": float(t), "ease": ease,
                     "bones": {b: dict(c or {}) for b, c in pb.items()}})
    if errors:
        return {"ok": False, "errors": sorted(set(errors)), "clip": None}
    norm.sort(key=lambda p: p["time"])
    if loop:
        first = {"time": duration, "ease": norm[0]["ease"],
                 "bones": {b: dict(c) for b, c in norm[0]["bones"].items()}}
        norm = [p for p in norm if p["time"] < duration] + [first]
    return {"ok": True, "errors": [],
            "clip": {"name": name, "duration": duration, "fps": fps,
                     "loop": bool(loop), "poses": norm}}


def clip_inspect(clip, tol=1e-6):
    """Report loop endpoint discontinuities and empty poses in a clip.

    Compares first vs last pose per bone/channel (absent = setup, so a
    channel present at only one end is a discontinuity unless it is 0
    for offsets / 1 for scales). Warnings, not errors: intentional
    fades and non-looping clips may legitimately jump.
    """
    poses = (clip or {}).get("poses") or []
    if len(poses) < 2:
        return {"ok": False, "warnings": ["fewer than 2 poses"],
                "discontinuities": []}
    setup = {"scaleX": 1.0, "scaleY": 1.0}
    first, last = poses[0]["bones"], poses[-1]["bones"]
    disc = []
    for bone in sorted(set(first) | set(last)):
        for ch in CLIP_CHANNELS:
            a = first.get(bone, {}).get(ch, setup.get(ch, 0.0))
            b = last.get(bone, {}).get(ch, setup.get(ch, 0.0))
            if abs(a - b) > tol:
                disc.append({"bone": bone, "channel": ch,
                             "first": a, "last": b, "delta": b - a})
    warnings = [f"empty pose at {p['time']}" for p in poses if not p["bones"]]
    if disc and clip.get("loop"):
        warnings.append("loop endpoint discontinuity")
    return {"ok": not disc and not warnings, "warnings": warnings,
            "discontinuities": disc}


def tween_plan(start, end, frames, ease="EIO", rotate="shortest",
               orient_to_path=False):
    """Classic-tween plan between two keyframe poses (AniCraft model).

    start/end: dicts with x, y, rotation (deg), scaleX, scaleY (missing
    = 0 / 1). Returns frames+1 poses, endpoints exact. rotate picks the
    rotation path: "shortest" (<=180), "cw" (increasing angle, adds
    full turns if needed) or "ccw". orient_to_path replaces rotation
    with the path tangent angle (deg) at each step, holding the last
    tangent on a zero-length step.
    """
    if int(frames) < 1:
        raise ValueError("frames must be >= 1")
    if rotate not in ("shortest", "cw", "ccw"):
        raise ValueError("rotate must be shortest/cw/ccw")
    def pose(p):
        return {"x": float(p.get("x", 0.0)), "y": float(p.get("y", 0.0)),
                "rotation": float(p.get("rotation", 0.0)),
                "scaleX": float(p.get("scaleX", 1.0)),
                "scaleY": float(p.get("scaleY", 1.0))}
    a, b = pose(start), pose(end)
    delta = b["rotation"] - a["rotation"]
    if rotate == "shortest":
        delta = (delta + 180.0) % 360.0 - 180.0
    elif rotate == "cw":
        delta %= 360.0
    else:
        delta = -((-delta) % 360.0)
    out, last_tangent = [], a["rotation"]
    for i in range(int(frames) + 1):
        ph = i / int(frames)
        e = ph if ease == "linear" else preset_ease(ease, ph)
        p = {k: a[k] + (b[k] - a[k]) * e for k in ("x", "y", "scaleX", "scaleY")}
        p["rotation"] = a["rotation"] + delta * e
        if orient_to_path and out:
            dx, dy = p["x"] - out[-1]["x"], p["y"] - out[-1]["y"]
            if dx or dy:
                last_tangent = math.degrees(math.atan2(dy, dx))
            p["rotation"] = last_tangent
        elif orient_to_path:
            p["rotation"] = last_tangent
        out.append(p)
    out[0].update({k: a[k] for k in ("x", "y", "scaleX", "scaleY")})
    out[-1].update({k: b[k] for k in ("x", "y", "scaleX", "scaleY")})
    if not orient_to_path:
        out[0]["rotation"], out[-1]["rotation"] = a["rotation"], a["rotation"] + delta
    return out


def shape_hint_check(points_a, points_b, hints):
    """Validate shape-tween hints pairing outline points (AniCraft model).

    hints: list of (index_in_a, index_in_b). Each hinted point may be
    used once per side; unhinted points are reported so the caller
    knows the morph will pair them by order. Equal point counts are
    required for an order pairing to exist at all.
    """
    errors = []
    if len(points_a) != len(points_b):
        errors.append("point counts differ: %d vs %d"
                      % (len(points_a), len(points_b)))
    seen_a, seen_b = set(), set()
    for ia, ib in hints or []:
        if not (0 <= ia < len(points_a)) or not (0 <= ib < len(points_b)):
            errors.append(f"hint ({ia},{ib}) out of range"); continue
        if ia in seen_a or ib in seen_b:
            errors.append(f"hint ({ia},{ib}) reuses a point")
        seen_a.add(ia); seen_b.add(ib)
    return {"ok": not errors, "errors": errors,
            "unhinted_a": sorted(set(range(len(points_a))) - seen_a),
            "unhinted_b": sorted(set(range(len(points_b))) - seen_b)}


def retarget_pose(pose, bone_map, target_bones, rest=None):
    """Retarget a pose between characters (Rigby2D pose-library model).

    pose: {source_bone: {channel: value}}; bone_map: {source: target};
    target_bones: names the receiving rig actually has. Unmapped or
    unknown-target bones are reported, never silently dropped or
    invented. ``rest`` optionally gives target rest values: channels
    are transferred as offsets from source rest when ``rest`` carries
    a ``_source`` entry, else copied as-is. Returns
    {ok, pose, dropped, unmapped_targets}.
    """
    rest = rest or {}
    src_rest = rest.get("_source", {})
    out, dropped = {}, []
    for bone, channels in (pose or {}).items():
        target = bone_map.get(bone, bone)
        if target not in target_bones:
            dropped.append(bone); continue
        vals = {}
        for ch, v in (channels or {}).items():
            base = src_rest.get(bone, {}).get(ch)
            trest = rest.get(target, {}).get(ch)
            if base is not None and trest is not None:
                vals[ch] = trest + (float(v) - float(base))
            else:
                vals[ch] = float(v)
        out[target] = vals
    return {"ok": not dropped, "pose": out, "dropped": sorted(dropped),
            "unmapped_targets": sorted(set(target_bones) - set(out))}


def actor_crossfade_plan(clips, fps=24):
    """Scene actor clip plan with crossfades (Rigby2D scenes model).

    clips: ordered [{name, start, duration, speed?, crossfade?}] in
    seconds; crossfade is the overlap with the *previous* clip.
    Validates ordering/overlap (a clip may only overlap its
    predecessor, by at most the shorter duration) and returns
    per-frame weights at ``fps`` over the scene: weights of active
    clips sum to 1 wherever any clip is active (linear ramp inside
    a crossfade), so two actors never double-expose or dip.
    """
    errors, norm = [], []
    for c in clips or []:
        start, dur = float(c.get("start", 0)), float(c.get("duration", 0))
        speed, fade = float(c.get("speed", 1.0)), float(c.get("crossfade", 0))
        if dur <= 0 or speed <= 0 or start < 0 or fade < 0:
            errors.append(f"bad clip {c.get('name')!r}"); continue
        norm.append({"name": c.get("name"), "start": start,
                     "duration": dur, "speed": speed, "crossfade": fade,
                     "end": start + dur / speed})
    norm.sort(key=lambda c: c["start"])
    for prev, cur in zip(norm, norm[1:]):
        overlap = prev["end"] - cur["start"]
        if overlap > 1e-9 and abs(overlap - cur["crossfade"]) > 1e-6:
            errors.append(f"{cur['name']!r} overlaps {prev['name']!r} "
                          f"by {overlap:.3f}s, crossfade says "
                          f"{cur['crossfade']:.3f}s")
        if cur["crossfade"] > min(prev["duration"], cur["duration"]) + 1e-9:
            errors.append(f"{cur['name']!r} crossfade longer than a clip")
    if norm and norm[0]["crossfade"]:
        errors.append("first clip cannot crossfade")
    if errors or not norm:
        return {"ok": False, "errors": errors or ["no clips"],
                "frames": [], "duration": 0.0}
    total = max(c["end"] for c in norm)
    frames = []
    for i in range(int(round(total * fps)) + 1):
        t = i / fps
        weights = {}
        for idx, c in enumerate(norm):
            if not (c["start"] - 1e-9 <= t <= c["end"] + 1e-9):
                continue
            w = 1.0
            if idx and c["crossfade"] and t < c["start"] + c["crossfade"]:
                w = (t - c["start"]) / c["crossfade"]
            nxt = norm[idx + 1] if idx + 1 < len(norm) else None
            if nxt and nxt["crossfade"] and t >= nxt["start"]:
                w = min(w, 1.0 - (t - nxt["start"]) / nxt["crossfade"])
            if w > 1e-9:
                weights[c["name"]] = round(w, 6)
        frames.append({"t": round(t, 6), "weights": weights})
    return {"ok": True, "errors": [], "frames": frames,
            "duration": round(total, 6), "clips": norm}


def anim_group_plan(children, mode="parallel", speed=1.0, delay=0.0):
    """Schedule procedural sprite animations as a parallel/sequential group.

    Model studied from SpookyGhost (MIT): parallel or sequential animation
    groups, tunable delay/speed per animation, loop modes, disabled
    animations skipped; inside a sequential group a child's loop mode is
    forced off (it must finish before the next child starts).  Original
    implementation; no source copied.
    Each child: {name, duration, delay=0, speed=1, loop='none'|'loop'|
    'pingpong', enabled=True}.  Returns entries with absolute start/end
    (one cycle for looping children) and the group duration.
    """
    errors = []
    if mode not in ("parallel", "sequential"):
        errors.append(f"bad mode {mode!r}")
    if speed <= 0 or delay < 0:
        errors.append("speed must be > 0 and delay >= 0")
    entries, skipped, cursor = [], [], 0.0
    seen = set()
    for c in children or []:
        name = c.get("name")
        if not name or name in seen:
            errors.append(f"duplicate or missing name {name!r}"); continue
        seen.add(name)
        if not c.get("enabled", True):
            skipped.append(name); continue
        dur = float(c.get("duration", 0))
        cdelay = float(c.get("delay", 0))
        cspeed = float(c.get("speed", 1.0))
        loop = c.get("loop", "none")
        if dur <= 0 or cdelay < 0 or cspeed <= 0:
            errors.append(f"bad child {name!r}"); continue
        if loop not in ("none", "loop", "pingpong"):
            errors.append(f"bad loop mode {loop!r} for {name!r}"); continue
        forced = mode == "sequential" and loop != "none"
        if forced:
            loop = "none"
        span = dur / cspeed
        start = cursor + cdelay if mode == "sequential" else cdelay
        entries.append({"name": name,
                        "start": round(delay + start / speed, 6),
                        "end": round(delay + (start + span) / speed, 6),
                        "span": round(span / speed, 6),
                        "loop": loop, "loop_forced_off": forced})
        if mode == "sequential":
            cursor = start + span
    if errors or not entries:
        return {"ok": False, "errors": errors or ["no enabled children"],
                "entries": [], "skipped": skipped, "duration": 0.0}
    return {"ok": True, "errors": [], "mode": mode, "entries": entries,
            "skipped": skipped,
            "loops": any(e["loop"] != "none" for e in entries),
            "duration": round(max(e["end"] for e in entries), 6)}


def anim_group_phase(plan, t):
    """Phase 0..1 of every group child at time t (None before its start).

    Looping children wrap, pingpong children reflect; a finished
    non-looping child stays at phase 1.
    """
    out = {}
    for e in plan.get("entries", []):
        if t < e["start"]:
            out[e["name"]] = None; continue
        local = (t - e["start"]) / e["span"] if e["span"] else 1.0
        if e["loop"] == "loop":
            phase = local % 1.0
        elif e["loop"] == "pingpong":
            phase = local % 2.0
            if phase > 1.0:
                phase = 2.0 - phase
        else:
            phase = min(local, 1.0)
        out[e["name"]] = round(phase, 6)
    return out

def scene_layer_plan(layers, viewport_w=1080):
    """Plan a side-scrolling scene from layered spritesheets (original).

    Each layer: name, width (px of one tile), parallax (0=fixed sky,
    1=moves with camera, >1 foreground), optional y, z, repeat (tile to
    fill the viewport) and sheet (spritesheet id it draws from).
    Returns layers sorted back-to-front (z, then input order) with the
    tile count needed to cover the viewport at any camera position.
    """
    errors, entries, seen = [], [], set()
    if viewport_w <= 0:
        errors.append("viewport_w must be > 0")
    for i, layer in enumerate(layers or []):
        name = layer.get("name")
        if not name or name in seen:
            errors.append(f"duplicate or missing name {name!r}"); continue
        seen.add(name)
        width = float(layer.get("width", 0))
        parallax = float(layer.get("parallax", 1.0))
        if width <= 0 or not 0.0 <= parallax <= 2.0:
            errors.append(f"bad layer {name!r}"); continue
        repeat = bool(layer.get("repeat", True))
        tiles = int(viewport_w // width) + 2 if repeat else 1
        entries.append({"name": name, "width": width, "parallax": parallax,
                        "y": float(layer.get("y", 0)), "z": layer.get("z", i),
                        "order": i, "repeat": repeat, "tiles": tiles,
                        "sheet": layer.get("sheet")})
    if errors or not entries:
        return {"ok": False, "errors": errors or ["no layers"], "entries": []}
    entries.sort(key=lambda e: (e["z"], e["order"]))
    return {"ok": True, "errors": [], "viewport_w": viewport_w,
            "entries": entries,
            "sheets": sorted({e["sheet"] for e in entries if e["sheet"]})}


def scene_layer_draws(plan, camera_x):
    """Tile x-positions per layer at a camera x (back-to-front order).

    Repeating layers wrap modulo tile width so coverage never gaps;
    non-repeating layers draw once at their parallax offset.
    """
    out = []
    for e in plan.get("entries", []):
        offset = -float(camera_x) * e["parallax"]
        if e["repeat"]:
            start = offset % e["width"] - e["width"]
            xs = [round(start + k * e["width"], 6) for k in range(e["tiles"])]
        else:
            xs = [round(offset, 6)]
        out.append({"name": e["name"], "y": e["y"], "xs": xs})
    return out


def parallax_loop_check(layers, loop_s):
    """Check a looping parallax scene closes cleanly (original).

    A repeating layer loops seamlessly only when the distance it travels
    in one loop (speed * loop_s) is a whole number of tile widths;
    otherwise the seam jumps by the remainder.  For a layer that does
    not close, the two nearest speeds that do close are offered (the
    tile counts just below and above), so the fix is a number, not a
    guess.  A still layer (speed 0) always closes.
    """
    import math
    if loop_s <= 0:
        raise ValueError("loop_s must be > 0")
    entries, seen = [], set()
    for layer in layers or []:
        name = layer.get("name")
        if not name or name in seen:
            raise ValueError(f"duplicate or missing name {name!r}")
        seen.add(name)
        width = float(layer.get("width", 0))
        speed = float(layer.get("speed", 0))
        if width <= 0:
            raise ValueError(f"bad width for {name!r}")
        travel = speed * float(loop_s)
        tiles_exact = travel / width
        nearest = round(tiles_exact)
        closes = abs(tiles_exact - nearest) < 1e-9
        fixes = ()
        if not closes:
            lo, hi = math.floor(tiles_exact), math.ceil(tiles_exact)
            fixes = tuple(sorted({round(n * width / float(loop_s), 6)
                                    for n in (lo, hi)}))
        entries.append({"name": name, "width": width, "speed": speed,
                        "travel_px": round(travel, 6),
                        "tiles_exact": round(tiles_exact, 6),
                        "closes": closes,
                        "remainder_px": round(travel - nearest * width, 6),
                        "fix_speeds": fixes})
    if not entries:
        raise ValueError("no layers")
    return {"ok": all(e["closes"] for e in entries), "loop_s": float(loop_s),
            "entries": entries}


def cel_loop_plan(loop_frames, actors):
    """Check actor cel counts divide the loop length (original).

    An actor cycling through C cels inside an L-frame loop restarts
    cleanly only when C divides L.  When it does not, offer the nearest
    loop lengths below and above that the cel count does divide.
    """
    loop_frames = int(loop_frames)
    if loop_frames <= 0:
        raise ValueError("loop_frames must be > 0")
    entries, seen = [], set()
    for actor in actors or []:
        name = actor.get("name")
        if not name or name in seen:
            raise ValueError(f"duplicate or missing name {name!r}")
        seen.add(name)
        cels = int(actor.get("cels", 0))
        if cels <= 0:
            raise ValueError(f"bad cels for {name!r}")
        closes = loop_frames % cels == 0
        fixes = ()
        if not closes:
            below = (loop_frames // cels) * cels
            above = below + cels
            fixes = tuple(n for n in (below, above) if n > 0)
        entries.append({"name": name, "cels": cels, "closes": closes,
                        "cycles": loop_frames / cels,
                        "fix_loop_frames": fixes})
    if not entries:
        raise ValueError("no actors")
    return {"ok": all(e["closes"] for e in entries),
            "loop_frames": loop_frames, "entries": entries}


# ---------------------------------------------------------------------------
# Riso-windowseat motion kit (sevenevesai/riso-windowseat, MIT, studied
# 2026-12-08 — model + measured numbers only, functions written here).
# Every function is a pure function of time: same t -> same value, no
# hidden state, no random calls, so any frame is inspectable exactly and
# a render cannot drop or drift frames. Easing is a claim about mass:
# a stone lands early and throws grit, a leaf drifts near-linear, an
# iris opens with area growing as the square of its ease.
# ---------------------------------------------------------------------------

def cue_phase(t, t0, dur):
    """Normalised progress of one cue: 0 before t0, 1 at/after t0+dur.

    The cue window is [t0, t0 + dur). Outside it the value clamps, so
    a cue never leaks into its neighbours on a shared clock.
    """
    t, t0, dur = float(t), float(t0), float(dur)
    if not all(math.isfinite(v) for v in (t, t0, dur)):
        raise ValueError("t/t0/dur must be finite")
    if dur <= 0:
        raise ValueError("dur must be positive")
    if t <= t0:
        return 0.0
    if t >= t0 + dur:
        return 1.0
    return (t - t0) / dur


def hold_step(t, step_s):
    """Quantise time *t* down to the last *step_s* boundary (a hold).

    Holds freeze a value between steps instead of interpolating it:
    on-twos animation is hold_step(t, 2/fps). Pure function of t.
    """
    t, step_s = float(t), float(step_s)
    if not all(math.isfinite(v) for v in (t, step_s)):
        raise ValueError("t/step_s must be finite")
    if step_s <= 0:
        raise ValueError("step_s must be positive")
    return math.floor(t / step_s) * step_s


def hold_on_twos(t, fps=30.0):
    """Hold time on twos: a new pose every 2 frames at *fps*."""
    fps = float(fps)
    if not math.isfinite(fps) or fps <= 0:
        raise ValueError("fps must be positive and finite")
    return hold_step(t, 2.0 / fps)


def _clamp01(u):
    u = float(u)
    if not math.isfinite(u):
        raise ValueError("phase must be finite")
    return max(0.0, min(1.0, u))


def ease_in_quad(u):
    """Quadratic ease-in: u^2 — slow start, lands early (stone)."""
    u = _clamp01(u)
    return u * u


def ease_out_quad(u):
    """Quadratic ease-out: 1 - (1-u)^2 — fast start, soft landing."""
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 2


def ease_out_cubic(u):
    """Cubic ease-out: 1 - (1-u)^3 — about two-thirds done in the
    first third (1 - (2/3)^3 = 0.704 at u = 1/3)."""
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def ease_in_out_cubic(u):
    """Cubic ease-in-out: 4u^3 below halfway, 1 - (-2u+2)^3/2 above."""
    u = _clamp01(u)
    if u < 0.5:
        return 4.0 * u ** 3
    return 1.0 - (-2.0 * u + 2.0) ** 3 / 2.0


def settle(u, bounces=2, damp=0.65):
    """Damped settle: arrives with *bounces* decaying overshoots.

    settle(u) = 1 - exp(-damp * 2*pi*bounces*u) * cos(2*pi*bounces*u).
    At u = 0 it is exactly 0; at u = 1 the residual is below 3e-4 for
    the defaults, so the move has landed. Between, it overshoots 1
    (the first overshoot peaks near u = 1/(2*bounces)) and the
    overshoots decay — a landing that throws grit, not a smooth stop.
    """
    u = _clamp01(u)
    bounces = int(bounces)
    damp = float(damp)
    if bounces < 1:
        raise ValueError("bounces must be >= 1")
    if not math.isfinite(damp) or damp <= 0:
        raise ValueError("damp must be positive and finite")
    w = 2.0 * math.pi * bounces
    return 1.0 - math.exp(-damp * w * u) * math.cos(w * u)


def _wander_phases(key, harmonics):
    """Deterministic per-harmonic phase offsets for *key*.

    Derived from SHA-256 of the key (stable across runs and machines —
    never the salted builtin hash), one 64-bit word per harmonic.
    """
    digest = hashlib.sha256(str(key).encode("utf-8")).digest()
    phases = []
    for k in range(harmonics):
        # One 64-bit word per harmonic, counter-derived so harmonics
        # never repeat a phase (no wrap at the digest length).
        word = hashlib.sha256(
            digest + b":" + str(k).encode("ascii")).digest()[:8]
        phases.append(2.0 * math.pi * (int.from_bytes(word, "big")
                                       / 18446744073709551616.0))
    return phases


def wander(key, t, hz=1.0, harmonics=3):
    """Deterministic sine-stack wander in [-1, 1], periodic in 1/hz.

    wander(key, t) = sum_k sin(2*pi*k*hz*t + phi_k) / k, normalised
    by sum_k 1/k. The *key* seeds the phases, so two shots with
    different keys drift differently while the same key always drifts
    the same way; varying in *t* (never frame count) keeps the
    texture still from frame to frame. Periodic: wander(key, t + 1/hz)
    == wander(key, t), so the drift loops cleanly.
    """
    t, hz = float(t), float(hz)
    harmonics = int(harmonics)
    if not all(math.isfinite(v) for v in (t, hz)):
        raise ValueError("t/hz must be finite")
    if hz <= 0:
        raise ValueError("hz must be positive")
    if harmonics < 1:
        raise ValueError("harmonics must be >= 1")
    phases = _wander_phases(key, harmonics)
    total = sum(1.0 / k for k in range(1, harmonics + 1))
    value = 0.0
    for k in range(1, harmonics + 1):
        value += math.sin(2.0 * math.pi * k * hz * t
                          + phases[k - 1]) / k
    return value / total


def _smooth01(x):
    """Smoothstep clamped to [0, 1]: 0 below 0, 1 above 1."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    return x * x * (3.0 - 2.0 * x)


def loop_fade_life(v, edge=0.1):
    """Loop fade: life = smooth01(v/edge) * smooth01((1-v)/edge).

    A ``fract`` wrap moves a number, not the picture — a looping
    element must fade in and out at the seam instead of popping.
    *v* is the loop position in [0, 1]; *edge* is the fade width.
    Returns 0 at both ends, ~1 through the middle.
    """
    v, edge = float(v), float(edge)
    if not all(math.isfinite(x) for x in (v, edge)):
        raise ValueError("v/edge must be finite")
    if not 0.0 <= v <= 1.0:
        raise ValueError("v must be in [0, 1]")
    if not 0.0 < edge <= 0.5:
        raise ValueError("edge must be in (0, 0.5]")
    return _smooth01(v / edge) * _smooth01((1.0 - v) / edge)


def loop_phase_in(u, freq, tau, phase0=0.0):
    """Phase-in angle for a loop that must not pop on at full speed.

    theta = phi + 2*pi*f * (u - tau*(1 - exp(-u/tau))). The cycle
    starts at rest (zero initial velocity: the lag term grows as
    u^2/(2*tau)) and catches up to the steady clock — a loop that
    eases itself in instead of starting with a jump.
    """
    u, freq, tau = float(u), float(freq), float(tau)
    phase0 = float(phase0)
    if not all(math.isfinite(x) for x in (u, freq, tau, phase0)):
        raise ValueError("arguments must be finite")
    if freq <= 0 or tau <= 0:
        raise ValueError("freq and tau must be positive")
    if u < 0:
        raise ValueError("u must be >= 0")
    return phase0 + 2.0 * math.pi * freq * (
        u - tau * (1.0 - math.exp(-u / tau)))


# Easing as a claim about mass (riso-windowseat motion.md).
# stone: easeInQuad — lands early, throws grit.
# leaf: near-linear drift — barely eases at all.
# iris: easeInOutCubic, and the revealed AREA grows as its square.
MASS_EASINGS = {
    "stone": "ease_in_quad",
    "leaf": "linear",
    "iris": "ease_in_out_cubic_sq",
}

_MASS_FNS = {
    "ease_in_quad": ease_in_quad,
    "linear": lambda u: _clamp01(u),
    "ease_in_out_cubic_sq": lambda u: ease_in_out_cubic(u) ** 2,
}


def mass_ease(mass, phase):
    """Eased value for a move of a given *mass* at *phase* in [0, 1].

    ``stone`` -> ease_in_quad, ``leaf`` -> near-linear, ``iris`` ->
    ease_in_out_cubic squared (the iris area grows as the square of
    its ease). Unknown mass raises ValueError.
    """
    if mass not in MASS_EASINGS:
        raise ValueError("unknown mass %r; known: %s"
                         % (mass, ", ".join(sorted(MASS_EASINGS))))
    return _MASS_FNS[MASS_EASINGS[mass]](phase)


def check_mass_variety(masses):
    """Flag a shot whose every move uses the same easing (slideshow).

    easeInOutCubic everywhere reads as a slideshow — a shot needs
    mixed masses. Returns {"ok", "findings"}; ok is False when two or
    more moves all resolve to one easing. Unknown masses raise.
    """
    masses = list(masses or [])
    if not masses:
        raise ValueError("masses must be non-empty")
    easings = [MASS_EASINGS[m] if m in MASS_EASINGS else None
               for m in masses]
    unknown = [m for m, e in zip(masses, easings) if e is None]
    if unknown:
        raise ValueError("unknown mass(es): %s" % ", ".join(unknown))
    findings = []
    if len(masses) >= 2 and len(set(easings)) == 1:
        findings.append(
            "every move uses %s — reads as a slideshow; vary the mass"
            % easings[0])
    return {"ok": not findings, "findings": findings}


# ---------------------------------------------------------------------------
# Khatt curved calligraphy: arc warp + ring text (M-Alkassem/khatt study,
# MIT, 2026-12-08). Model and numbers only; every function written here.
#
# Khatt lays Arabic calligraphy along curved paths with HarfBuzz shaping;
# the Pen keeps the shaping to the renderer and owns the geometry: each
# glyph is placed point-by-point along the arc from its advance width,
# the arc span is clamped, and ring repeats grow outward until the ring
# is wide enough. Numbers below are khatt's measured parameters.
# ---------------------------------------------------------------------------
ARC_SPAN_MIN_RAD = 1.8        # arc warp span clamp, lower bound
ARC_SPAN_MAX_RAD = 2.6        # arc warp span clamp, upper bound
ARC_CHORD_TOLERANCE_PX = 1.5  # point-by-point chord error tolerance
RING_GAP_EM = 0.45            # gap between concentric ring repeats
RING_MAX_REPEATS = 8          # ring text repeats, at most
RING_MIN_RADIUS_EM = 1.7      # repeat rings until radius >= 1.7 * em
STAR_INNER_RATIO = 0.42       # 8-point star: inner radius = 0.42 * r
MIRROR_GAP_EM = 0.08          # gap between a line and its mirror echo
MARGIN_EM = 0.45              # composition margin around curved text


def glyph_advance_px(ch, em_px):
    """Advance width of one character, in px, for arc layout.

    A layout approximation only — real shaping belongs to the renderer
    (HarfBuzz in khatt). Arabic letters run a little wider than Latin
    at the same em; a space is roughly half a letter. Public so the
    caption module can measure Arabic lines with the same model
    (see film_typography.justify_arabic_line).
    """
    code = ord(ch)
    if ch == " ":
        return 0.30 * em_px
    if 0x0600 <= code <= 0x06FF or 0x0750 <= code <= 0x077F \
            or 0xFB50 <= code <= 0xFEFF:
        return 0.62 * em_px
    return 0.55 * em_px


# Back-compat alias: the arc-warp code and its tests used the private
# name before it was promoted to the shared layout model.
_glyph_advance = glyph_advance_px


def _chord_sagitta(advance_px, radius_px):
    """Sagitta of a glyph cell on its arc — chord vs arc deviation, px."""
    half = advance_px / 2.0
    if half >= radius_px:
        return radius_px
    return radius_px - math.sqrt(radius_px * radius_px - half * half)


def _place_glyphs(text, radius_px, em_px, center, start_angle_rad,
                  direction, span_rad):
    """Place every glyph of *text* along an arc of *span_rad*.

    Glyphs are laid point-by-point from their advance widths; when the
    requested span differs from the natural span (total advance /
    radius) the advances are scaled uniformly (tracking) so the text
    exactly fills the span. Returns (glyphs, scale, advance_total_px).
    """
    advances = [glyph_advance_px(ch, em_px) for ch in text]
    total = sum(advances)
    natural_span = total / radius_px
    scale = span_rad / natural_span if natural_span > 0 else 1.0
    glyphs = []
    travelled = 0.0
    for ch, adv in zip(text, advances):
        scaled = adv * scale
        mid = travelled + scaled / 2.0
        angle = start_angle_rad + direction * mid / radius_px
        x = center[0] + radius_px * math.cos(angle)
        y = center[1] + radius_px * math.sin(angle)
        glyphs.append({
            "char": ch,
            "angle_rad": angle,
            "x": x,
            "y": y,
            "rotation_deg": math.degrees(angle) + 90.0 * direction,
            "advance_px": scaled,
            "chord_sagitta_px": _chord_sagitta(scaled, radius_px),
        })
        travelled += scaled
    return glyphs, scale, total


def arc_warp_plan(text, radius_px, em_px=64.0, center=(0.0, 0.0),
                  start_angle_rad=-math.pi / 2, direction=1,
                  span_rad=None):
    """Lay *text* along an open arc (khatt arc warp).

    The natural span (total advance / radius) is clamped to
    [1.8, 2.6] rad; glyphs are placed point-by-point from their
    advance widths, each rotated tangent to the arc (rotation =
    angle + 90 deg). ``direction`` 1 runs counter-clockwise from the
    start angle, -1 clockwise. Returns the plan dict; ``span_clamped``
    says whether the requested span was outside the clamp.
    """
    if not text:
        raise ValueError("text must be non-empty")
    if radius_px <= 0:
        raise ValueError("radius_px must be > 0")
    if em_px <= 0:
        raise ValueError("em_px must be > 0")
    if direction not in (1, -1):
        raise ValueError("direction must be 1 or -1")
    advances = [glyph_advance_px(ch, em_px) for ch in text]
    natural_span = sum(advances) / radius_px
    requested = span_rad if span_rad is not None else natural_span
    span = max(ARC_SPAN_MIN_RAD, min(ARC_SPAN_MAX_RAD, requested))
    glyphs, scale, total = _place_glyphs(
        text, radius_px, em_px, center, start_angle_rad, direction, span)
    return {
        "kind": "arc",
        "text": text,
        "radius_px": radius_px,
        "em_px": em_px,
        "center": [float(center[0]), float(center[1])],
        "direction": direction,
        "start_angle_rad": start_angle_rad,
        "span_rad": span,
        "span_requested_rad": requested,
        "span_clamped": span != requested,
        "tracking_scale": scale,
        "advance_total_px": total,
        "glyphs": glyphs,
    }


def ring_text_plan(text, em_px=64.0, start_radius_px=None,
                   center=(0.0, 0.0), direction=1):
    """Repeat *text* around concentric rings (khatt ring text).

    Rings start at ``start_radius_px`` (default one em) and grow by
    0.45 em per repeat until the radius reaches 1.7 em, at most 8
    repeats. Each ring repeats the text around the full circle as
    many times as fit — ``repetitions`` is the round of circumference
    / advance so one glyph stays near its natural advance instead of
    stretching to fill the ring alone. Returns the plan dict.
    """
    if not text:
        raise ValueError("text must be non-empty")
    if em_px <= 0:
        raise ValueError("em_px must be > 0")
    if direction not in (1, -1):
        raise ValueError("direction must be 1 or -1")
    radius = start_radius_px if start_radius_px is not None else em_px
    if radius <= 0:
        raise ValueError("start_radius_px must be > 0")
    gap = RING_GAP_EM * em_px
    min_radius = RING_MIN_RADIUS_EM * em_px
    advance_total = sum(glyph_advance_px(ch, em_px) for ch in text)
    rings = []
    while len(rings) < RING_MAX_REPEATS:
        circumference = 2.0 * math.pi * radius
        reps = max(1, round(circumference / advance_total))
        glyphs, scale, _total = _place_glyphs(
            text * reps, radius, em_px, center, -math.pi / 2, direction,
            2.0 * math.pi)
        rings.append({
            "radius_px": radius,
            "circumference_px": circumference,
            "repetitions": reps,
            "tracking_scale": scale,
            "advance_total_px": advance_total,
            "glyphs": glyphs,
        })
        if radius >= min_radius:
            break
        radius += gap
    return {
        "kind": "ring",
        "text": text,
        "em_px": em_px,
        "center": [float(center[0]), float(center[1])],
        "direction": direction,
        "gap_px": gap,
        "min_radius_px": min_radius,
        "repeat_count": len(rings),
        "final_radius_px": rings[-1]["radius_px"],
        "rings": rings,
    }


def star_points(radius_px, inner_ratio=STAR_INNER_RATIO,
                center=(0.0, 0.0)):
    """Vertices of an 8-point star — the khatt ring centre ornament.

    Two squares at 45 degrees to each other: 8 outer points at
    *radius_px*, 8 inner points at ``inner_ratio * radius_px``
    (0.42 by default), alternating, starting at the top. Returns
    {"points", "radius_px", "inner_radius_px"} with 16 (x, y) pairs.
    """
    if radius_px <= 0:
        raise ValueError("radius_px must be > 0")
    if not 0.0 < inner_ratio < 1.0:
        raise ValueError("inner_ratio must be between 0 and 1")
    inner = radius_px * inner_ratio
    points = []
    for k in range(8):
        outer_a = -math.pi / 2 + k * math.pi / 4
        inner_a = outer_a + math.pi / 8
        points.append((center[0] + radius_px * math.cos(outer_a),
                       center[1] + radius_px * math.sin(outer_a)))
        points.append((center[0] + inner * math.cos(inner_a),
                       center[1] + inner * math.sin(inner_a)))
    return {"points": points, "radius_px": radius_px,
            "inner_radius_px": inner}


def arc_warp_check(plan):
    """Validate an arc-warp or ring-text plan; {"ok", "findings"}.

    Arc: span inside [1.8, 2.6] rad, one glyph per character, angles
    strictly monotonic in the plan direction, every chord sagitta
    within 1.5 px, rotation tangent to the arc. Ring: at most 8
    repeats, gap exactly 0.45 em, final radius at least 1.7 em, every
    ring covering the full circle.
    """
    findings = []
    kind = (plan or {}).get("kind")
    if kind == "arc":
        span = plan.get("span_rad")
        if span is None or not ARC_SPAN_MIN_RAD - 1e-9 <= span \
                <= ARC_SPAN_MAX_RAD + 1e-9:
            findings.append(
                "arc span %.3f rad outside [%.1f, %.1f]"
                % (span if span is not None else float("nan"),
                   ARC_SPAN_MIN_RAD, ARC_SPAN_MAX_RAD))
        glyphs = plan.get("glyphs") or []
        if len(glyphs) != len(plan.get("text") or ""):
            findings.append("glyph count %d != text length %d"
                            % (len(glyphs), len(plan.get("text") or "")))
        direction = plan.get("direction", 1)
        angles = [g["angle_rad"] for g in glyphs]
        for a, b in zip(angles, angles[1:]):
            if direction == 1 and not b > a:
                findings.append("angles not strictly increasing")
                break
            if direction == -1 and not b < a:
                findings.append("angles not strictly decreasing")
                break
        for i, g in enumerate(glyphs):
            if g["chord_sagitta_px"] > ARC_CHORD_TOLERANCE_PX + 1e-9:
                findings.append(
                    "glyph %d chord sagitta %.2f px > %.1f px"
                    % (i, g["chord_sagitta_px"], ARC_CHORD_TOLERANCE_PX))
            want_rot = math.degrees(g["angle_rad"]) + 90.0 * direction
            if abs(g["rotation_deg"] - want_rot) > 1e-6:
                findings.append("glyph %d rotation not tangent to arc"
                                % i)
    elif kind == "ring":
        if plan.get("repeat_count", 0) > RING_MAX_REPEATS:
            findings.append("ring repeats %d > %d"
                            % (plan["repeat_count"], RING_MAX_REPEATS))
        em = plan.get("em_px") or 0
        if abs(plan.get("gap_px", -1) - RING_GAP_EM * em) > 1e-6:
            findings.append("ring gap %.2f px != %.2f em (%.2f px)"
                            % (plan.get("gap_px", -1), RING_GAP_EM,
                               RING_GAP_EM * em))
        if plan.get("final_radius_px", 0) < RING_MIN_RADIUS_EM * em - 1e-9:
            findings.append("final radius %.2f px < %.1f em (%.2f px)"
                            % (plan.get("final_radius_px", 0),
                               RING_MIN_RADIUS_EM,
                               RING_MIN_RADIUS_EM * em))
        for ri, ring in enumerate(plan.get("rings") or []):
            glyphs = ring.get("glyphs") or []
            if not glyphs:
                findings.append("ring %d has no glyphs" % ri)
                continue
            extent = abs(glyphs[-1]["angle_rad"]
                         - glyphs[0]["angle_rad"]) \
                + (glyphs[-1]["advance_px"] / 2.0
                   + glyphs[0]["advance_px"] / 2.0) / ring["radius_px"]
            if abs(extent - 2.0 * math.pi) > 1e-6:
                findings.append("ring %d covers %.3f rad, not a full "
                                "circle" % (ri, extent))
    else:
        raise ValueError("unknown plan kind: %r" % (kind,))
    return {"ok": not findings, "findings": findings}


def _riso_kit_demo(out_dir):
    """Demo the riso motion kit on one cue sheet; write JSON + PNG.

    Cue sheet (one clock, 0..4.4 s): stone drop, leaf drift, iris
    reveal, settle landing, keyed wander drift. Proves determinism
    (two runs hash-identical) and wander periodicity (t + 1/hz == t).
    """
    import hashlib as _hashlib
    import json as _json
    import os as _os

    from PIL import Image as _Image, ImageDraw as _ImageDraw

    _os.makedirs(out_dir, exist_ok=True)
    cues = [
        {"name": "stone-drop", "mass": "stone", "t0": 0.0, "dur": 0.8},
        {"name": "leaf-drift", "mass": "leaf", "t0": 0.8, "dur": 1.6},
        {"name": "iris-reveal", "mass": "iris", "t0": 2.4, "dur": 1.2},
        {"name": "settle-landing", "mass": "stone", "t0": 3.6, "dur": 0.8},
    ]
    fps = 30.0
    samples = []
    for i in range(int(4.4 * fps) + 1):
        # Round t first so the stored t IS the computed t: the
        # determinism/periodicity re-checks below re-evaluate at the
        # stored t and must agree with the stored (6-decimal) values.
        t = round(i / fps, 4)
        cue = next((c for c in cues if c["t0"] <= t < c["t0"] + c["dur"]),
                   None)
        u = cue_phase(t, cue["t0"], cue["dur"]) if cue else 1.0
        samples.append({
            "t": round(t, 4),
            "cue": cue["name"] if cue else "idle",
            "u": round(u, 4),
            "eased": (round(mass_ease(cue["mass"], u), 6)
                      if cue else None),
            "hold_twos": round(hold_on_twos(t, fps), 4),
            "wander": round(wander("window-seat", t, hz=0.5), 6),
            "settle": round(settle(u), 6),
        })
    again = [wander("window-seat", s["t"], hz=0.5) for s in samples]
    # Samples store wander rounded to 6 decimals, so 1e-6 covers the
    # rounding (max 5e-7); the functions themselves agree to 1e-12.
    periodic = all(abs(wander("window-seat", s["t"] + 2.0, hz=0.5)
                       - s["wander"]) < 1e-6 for s in samples)
    report = {
        "kit": "riso-windowseat motion kit",
        "source": "sevenevesai/riso-windowseat (MIT) — model + numbers",
        "cues": cues,
        "fps": fps,
        "frames": len(samples),
        "deterministic": all(
            abs(a - b["wander"]) < 1e-6
            for a, b in zip(again, samples)),
        "wander_periodic_1_over_hz": periodic,
        "slideshow_check": check_mass_variety(
            [c["mass"] for c in cues]),
        "samples": samples,
    }
    json_path = _os.path.join(out_dir, "riso_motion_kit_report.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        _json.dump(report, fh, indent=2, sort_keys=True)
    # Curve sheet: stone / leaf / iris / settle / wander / loop-fade.
    width, height = 960, 540
    img = _Image.new("RGB", (width, height), (250, 246, 238))
    draw = _ImageDraw.Draw(img)
    curves = [
        ("stone u^2", (196, 60, 60), lambda u: ease_in_quad(u)),
        ("leaf u", (60, 120, 60), lambda u: _clamp01(u)),
        ("iris eio^2", (60, 60, 196), lambda u: mass_ease("iris", u)),
        ("settle", (196, 120, 20), lambda u: settle(u)),
        ("wander", (140, 40, 140),
         lambda u: 0.5 + 0.5 * wander("window-seat", u * 2.0, hz=0.5)),
        ("loop-fade", (40, 140, 140), lambda u: loop_fade_life(u)),
    ]
    margin, top = 40, 60
    plot_w, plot_h = width - 2 * margin, height - top - margin
    draw.line([(margin, top + plot_h / 2), (width - margin, top + plot_h / 2)],
              fill=(200, 200, 200))
    for name, color, fn in curves:
        pts = []
        for x in range(plot_w + 1):
            u = x / plot_w
            y = top + plot_h * (1.0 - max(0.0, min(1.0, fn(u))))
            pts.append((margin + x, y))
        draw.line(pts, fill=color, width=2)
    for i, (name, color, _fn) in enumerate(curves):
        x0 = margin + i * 150
        draw.rectangle([x0, 16, x0 + 14, 30], fill=color)
        draw.text((x0 + 20, 16), name, fill=(30, 30, 30))
    draw.text((margin, height - 28),
              "riso motion kit: pure functions of t (stone/leaf/iris/settle/wander/loop-fade)",
              fill=(30, 30, 30))
    png_path = _os.path.join(out_dir, "riso_motion_kit.png")
    img.save(png_path)
    with open(json_path, "rb") as fh:
        digest = _hashlib.sha256(fh.read()).hexdigest()
    with open(png_path, "rb") as fh:
        png_digest = _hashlib.sha256(fh.read()).hexdigest()
    print("wrote", json_path, digest)
    print("wrote", png_path, png_digest)
    print("deterministic:", report["deterministic"],
          "wander periodic:", periodic)
    return 0


def _arc_warp_demo(out_dir):
    """Demo the khatt arc warp + ring text on one 9:16 sheet.

    Top: "الخط العربي" warped along an arc (natural span below the
    1.8 rad clamp, so the plan clamps and stretches tracking) with
    its mirror echo one mirror-gap below the arc. Bottom: "النور"
    repeated around three concentric rings with the 8-point star at
    the centre. Writes PNG + JSON; proves determinism (two runs
    hash-identical) and that both checks pass.
    """
    from PIL import Image, ImageDraw, ImageFont
    import hashlib as _hashlib
    import json as _json
    import os as _os
    _os.makedirs(out_dir, exist_ok=True)
    width, height = 1080, 1920
    em_arc = 64.0
    margin = int(MARGIN_EM * em_arc)
    arc_center = (540.0, 430.0)
    arc_radius = 300.0
    arc = arc_warp_plan("الخط العربي", arc_radius, em_px=em_arc,
                        center=arc_center)
    arc_ok = arc_warp_check(arc)
    max_sagitta = max(g["chord_sagitta_px"] for g in arc["glyphs"])

    def _font(path, px):
        try:
            return ImageFont.truetype(path, px)
        except Exception:  # noqa: BLE001
            return ImageFont.load_default()

    dejavu = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    noto = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
    f_big = _font(noto, 44)
    f_med = _font(dejavu, 22)
    f_small = _font(dejavu, 18)

    img = Image.new("RGB", (width, height), (250, 248, 240))
    d = ImageDraw.Draw(img)
    d.text((margin, margin), "khatt arc warp + ring text",
           font=_font(dejavu, 30), fill=(30, 30, 30))
    d.text((margin, margin + 44), "الخط العربي",
           font=f_big, fill=(30, 30, 30))

    def _cell(glyph, outline, label):
        ang = math.radians(glyph["rotation_deg"])
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        hw, hh = glyph["advance_px"] / 2.0, em_arc / 2.0
        cx, cy = glyph["x"], glyph["y"]
        pts = [(cx + s1 * hw * ux + s2 * hh * vx,
                cy + s1 * hw * uy + s2 * hh * vy)
               for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        d.polygon(pts, outline=outline)
        d.text((cx - 6, cy - 9), label, font=f_small, fill=outline)

    # Arc path + glyph cells.
    a0 = arc["start_angle_rad"]
    a1 = a0 + arc["direction"] * arc["span_rad"]
    steps = 64
    d.line([(arc_center[0] + arc_radius * math.cos(a0 + (a1 - a0) * i / steps),
             arc_center[1] + arc_radius * math.sin(a0 + (a1 - a0) * i / steps))
            for i in range(steps + 1)], fill=(180, 60, 60), width=2)
    for i, g in enumerate(arc["glyphs"]):
        _cell(g, (180, 60, 60), str(i))
    # Mirror echo: same cells reflected across the mirror line, then
    # translated so the echo's top sits on the line (a raw reflection
    # would scatter the cells across the whole arc height).
    mirror_line = arc_center[1] + arc_radius + MIRROR_GAP_EM * em_arc
    d.line([(margin, mirror_line), (width - margin, mirror_line)],
           fill=(120, 120, 180), width=1)
    max_y = max(g["y"] for g in arc["glyphs"])
    for i, g in enumerate(arc["glyphs"]):
        mirrored = dict(g)
        # Echo top sits on the mirror line: shift down by half a cell
        # so no mirrored cell straddles the line.
        mirrored["y"] = mirror_line + em_arc / 2.0 + (max_y - g["y"])
        mirrored["rotation_deg"] = -g["rotation_deg"]
        _cell(mirrored, (120, 120, 180), str(i))
    d.text((margin, 780),
           "arc span %.2f rad (requested %.2f, clamped=%s)"
           % (arc["span_rad"], arc["span_requested_rad"],
              arc["span_clamped"]),
           font=f_med, fill=(30, 30, 30))
    d.text((margin, 812),
           "max sagitta %.2f px  check: %s"
           % (max_sagitta,
              "PASS" if arc_ok["ok"] else arc_ok["findings"]),
           font=f_med, fill=(30, 30, 30))
    d.text((margin, 844), "mirror gap %.1f px below arc"
           % (MIRROR_GAP_EM * em_arc), font=f_med, fill=(30, 30, 30))

    # Ring text + star centre.
    ring_center = (540.0, 1560.0)
    ring = ring_text_plan("النور", em_px=120.0, center=ring_center)
    star = star_points(40.0, center=ring_center)
    ring_ok = arc_warp_check(ring)
    d.text((margin, 1150), "ring text: %d repeats, gap %.0f px, final "
           "radius %.0f px  check: %s"
           % (ring["repeat_count"], ring["gap_px"],
              ring["final_radius_px"],
              "PASS" if ring_ok["ok"] else ring_ok["findings"]),
           font=f_med, fill=(30, 30, 30))
    d.text((margin, 1182),
           "repetitions per ring: %s"
           % ", ".join(str(r["repetitions"]) for r in ring["rings"]),
           font=f_med, fill=(30, 30, 30))
    d.text((margin, 1214), "النور", font=f_big, fill=(30, 30, 30))
    for ri, r in enumerate(ring["rings"]):
        rr = r["radius_px"]
        d.ellipse([ring_center[0] - rr, ring_center[1] - rr,
                   ring_center[0] + rr, ring_center[1] + rr],
                  outline=(40, 120, 80))
        for gi, g in enumerate(r["glyphs"]):
            ang = math.radians(g["rotation_deg"])
            ux, uy = math.cos(ang), math.sin(ang)
            vx, vy = -uy, ux
            hw, hh = g["advance_px"] / 2.0, ring["em_px"] / 2.0
            pts = [(g["x"] + s1 * hw * ux + s2 * hh * vx,
                    g["y"] + s1 * hw * uy + s2 * hh * vy)
                   for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
            d.polygon(pts, outline=(40, 120, 80))
    d.polygon(star["points"], outline=(200, 140, 20))

    png_path = _os.path.join(out_dir, "arc_warp_sheet.png")
    img.save(png_path)
    report = {
        "arc": {"text": arc["text"], "span_rad": arc["span_rad"],
                "span_requested_rad": arc["span_requested_rad"],
                "span_clamped": arc["span_clamped"],
                "max_sagitta_px": max_sagitta,
                "check": arc_ok},
        "ring": {"text": ring["text"],
                 "repeat_count": ring["repeat_count"],
                 "repetitions": [r["repetitions"] for r in ring["rings"]],
                 "gap_px": ring["gap_px"],
                 "final_radius_px": ring["final_radius_px"],
                 "check": ring_ok},
        "star_points": len(star["points"]),
        "mirror_gap_px": MIRROR_GAP_EM * em_arc,
        "margin_px": margin,
    }
    again = arc_warp_plan("الخط العربي", arc_radius, em_px=em_arc,
                          center=arc_center)
    report["deterministic"] = again == arc
    json_path = _os.path.join(out_dir, "arc_warp_report.json")
    with open(json_path, "w") as fh:
        _json.dump(report, fh, indent=1, ensure_ascii=False)
    with open(json_path, "rb") as fh:
        digest = _hashlib.sha256(fh.read()).hexdigest()
    with open(png_path, "rb") as fh:
        png_digest = _hashlib.sha256(fh.read()).hexdigest()
    print("wrote", json_path, digest)
    print("wrote", png_path, png_digest)
    print("deterministic:", report["deterministic"],
          "arc check:", arc_ok["ok"], "ring check:", ring_ok["ok"])
    return 0 if (report["deterministic"] and arc_ok["ok"]
                 and ring_ok["ok"]) else 1


# ---------------------------------------------------------------------------
# The 12 principles of animation.
#
# Disney's twelve (Johnston & Thomas, "The Illusion of Life", 1981),
# as the Pen's motion rules. Model from the iart-ai/motion-design-skills
# ``animation-principles`` skill (MIT, studied 2026-12-09) — the
# principles themselves are the classic public list; the numbers below
# are the Pen's own thresholds, measured against its motion kit
# (springs, easing presets, tween plans). A motion plan ships only
# when every principle it claims is honoured: the check re-derives
# every finding from the stored moves, so a hand-edited plan cannot
# pass. The same twelve live as PRINCIPLE-01..12 in the Director's
# rule registry (pen_director.py).
# ---------------------------------------------------------------------------
MOTION_PRINCIPLES = (
    {"id": "squash-stretch",
     "name": "Squash & stretch",
     "title": "السحق والتمدد: الحجم ثابت والشكل يتنفس",
     "check": "an impact move declares squash (sx, sy) with sx*sy ~ 1"},
    {"id": "anticipation",
     "name": "Anticipation",
     "title": "الترقب: حركة مضادة صغيرة قبل الحركة الكبيرة",
     "check": "a big move is preceded by an anticipation counter-move"},
    {"id": "staging",
     "name": "Staging",
     "title": "الإخراج: تركيز واحد واضح في كل إيقاع",
     "check": "exactly one focus move per beat"},
    {"id": "straight-ahead-pose-to-pose",
     "name": "Straight ahead & pose to pose",
     "title": "الرسم المباشر أو الوضعية: الطريقة معلنة",
     "check": "the method is declared: straight-ahead or pose-to-pose"},
    {"id": "follow-through-overlapping",
     "name": "Follow through & overlapping action",
     "title": "المتابعة والتداخل: الأجزاء التابعة تتأخر قليلا",
     "check": "trailing parts carry a follow-through lag"},
    {"id": "slow-in-slow-out",
     "name": "Slow in & slow out",
     "title": "البطء في الدخول والخروج: لا حركة خطية",
     "check": "main moves ease in and out, never linear"},
    {"id": "arcs",
     "name": "Arcs",
     "title": "الأقواس: الحركة المكانية تسير على قوس",
     "check": "spatial moves travel on an arc, not a straight line"},
    {"id": "secondary-action",
     "name": "Secondary action",
     "title": "الفعل الثانوي: يدعم ولا ينافس",
     "check": "a secondary move is never the focus"},
    {"id": "timing",
     "name": "Timing",
     "title": "التوقيت: المدة تناسب الكتلة والمسافة",
     "check": "duration in range and heavier means not faster"},
    {"id": "exaggeration",
     "name": "Exaggeration",
     "title": "المبالغة: فوق الحقيقي بقليل، لا تحته",
     "check": "a declared exaggeration factor stays above 1.0"},
    {"id": "solid-drawing",
     "name": "Solid drawing",
     "title": "الرسم المتين: لا مقياس سالب ولا حجم منكسر",
     "check": "scale factors stay positive and bounded"},
    {"id": "appeal",
     "name": "Appeal",
     "title": "الجاذبية: ما الذي يجعل اللقطة محبوبة مكتوب",
     "check": "an appeal note is written down for the shot"},
)

MOTION_PRINCIPLE_METHODS = ("straight-ahead", "pose-to-pose")
MOTION_PRINCIPLE_SQUASH_TOL = 0.05
MOTION_PRINCIPLE_MIN_DURATION_S = 0.08
MOTION_PRINCIPLE_MAX_DURATION_S = 4.0
MOTION_PRINCIPLE_BIG_MOVE_PX = 100.0
MOTION_PRINCIPLE_BIG_TURN_DEG = 90.0
MOTION_PRINCIPLE_SCALE_MIN = 0.2
MOTION_PRINCIPLE_SCALE_MAX = 3.0
_MOTION_PRINCIPLE_KINDS = ("move", "impact", "turn", "idle")


def _motion_principles_normalise_moves(moves):
    rows = []
    for i, raw in enumerate(moves or ()):
        raw = raw if isinstance(raw, dict) else {}
        squash = raw.get("squash")
        if squash is not None:
            try:
                squash = (float(squash[0]), float(squash[1]))
            except (TypeError, ValueError, IndexError):
                squash = None
        exaggeration = raw.get("exaggeration")
        if exaggeration is not None:
            try:
                exaggeration = float(exaggeration)
            except (TypeError, ValueError):
                exaggeration = None
        rows.append({
            "name": str(raw.get("name", "move %d" % (i + 1))),
            "beat": int(raw.get("beat", 1)),
            "focus": bool(raw.get("focus", False)),
            "secondary": bool(raw.get("secondary", False)),
            "kind": str(raw.get("kind", "move")),
            "dx": float(raw.get("dx", 0.0)),
            "dy": float(raw.get("dy", 0.0)),
            "drot": float(raw.get("drot", 0.0)),
            "duration_s": float(raw.get("duration_s", 0.5)),
            "mass": float(raw.get("mass", 1.0)),
            "ease": str(raw.get("ease", "ease-in-out")),
            "path": str(raw.get("path", "arc")),
            "anticipation_s": float(raw.get("anticipation_s", 0.0)),
            "method": str(raw.get("method", "")),
            "squash": squash,
            "trailing": bool(raw.get("trailing", False)),
            "follow_lag_s": float(raw.get("follow_lag_s", 0.0)),
            "exaggeration": exaggeration,
        })
    return rows


def _motion_principles_findings(moves, appeal_note):
    findings = []

    def add(severity, code, message, hint=""):
        findings.append({"severity": severity, "code": code,
                         "message": message, "hint": hint})

    if not moves:
        add("error", "principle-empty-plan",
            "no moves: twelve principles cannot be checked on an empty plan",
            "add at least one move with a beat, a duration and a method")
        return findings
    for m in moves:
        name = m["name"]
        if m["kind"] not in _MOTION_PRINCIPLE_KINDS:
            add("error", "principle-unknown-kind",
                "%s: unknown kind %r (move / impact / turn / idle)"
                % (name, m["kind"]),
                "declare the move kind so the principles know what to check")
        if m["kind"] == "impact" and m["squash"] is None:
            add("error", "principle-no-squash",
                "%s: an impact move with no squash declared — the "
                "landing reads as a dead stop" % name,
                "declare squash (sx, sy) with sx*sy ~ 1")
        if m["squash"] is not None:
            sx, sy = m["squash"]
            if sx <= 0 or sy <= 0 or sx > MOTION_PRINCIPLE_SCALE_MAX \
                    or sy > MOTION_PRINCIPLE_SCALE_MAX \
                    or sx < MOTION_PRINCIPLE_SCALE_MIN \
                    or sy < MOTION_PRINCIPLE_SCALE_MIN:
                add("error", "principle-volume-break",
                    "%s: squash (%.2f, %.2f) breaks the drawing — "
                    "scale must stay in [%.1f, %.1f]"
                    % (name, sx, sy, MOTION_PRINCIPLE_SCALE_MIN,
                       MOTION_PRINCIPLE_SCALE_MAX),
                    "keep the scale positive and inside the drawing range")
            elif abs(sx * sy - 1.0) > MOTION_PRINCIPLE_SQUASH_TOL:
                add("error", "principle-squash-volume",
                    "%s: squash (%.2f, %.2f) changes the volume "
                    "(sx*sy = %.2f, must stay within %.2f of 1.0)"
                    % (name, sx, sy, sx * sy, MOTION_PRINCIPLE_SQUASH_TOL),
                    "squash one axis and stretch the other by the same factor")
        big = (abs(m["dx"]) + abs(m["dy"])
               >= MOTION_PRINCIPLE_BIG_MOVE_PX
               or abs(m["drot"]) >= MOTION_PRINCIPLE_BIG_TURN_DEG)
        if big and m["anticipation_s"] <= 0:
            add("error", "principle-no-anticipation",
                "%s: a big move (dx %.0f, dy %.0f, drot %.0f) with no "
                "anticipation counter-move — it will read as a teleport"
                % (name, m["dx"], m["dy"], m["drot"]),
                "add a small counter-move (anticipation_s > 0) before it")
        if m["method"] not in MOTION_PRINCIPLE_METHODS:
            add("error", "principle-no-method",
                "%s: no animation method declared "
                "(straight-ahead / pose-to-pose)" % name,
                "declare how the move was built so it can be re-drawn")
        if m["trailing"] and m["follow_lag_s"] <= 0:
            add("error", "principle-no-follow-through",
                "%s: trailing parts stop dead with the body — no "
                "follow-through lag" % name,
                "give the trailing parts a follow_lag_s > 0")
        if m["kind"] != "idle" and m["ease"] == "linear":
            add("error", "principle-linear-ease",
                "%s: a linear ease moves like a machine, not a body"
                % name,
                "ease in and out (ease-in-out, ease-out, or a spring)")
        displaced = abs(m["dx"]) + abs(m["dy"]) > 0 \
            or abs(m["drot"]) > 0
        if m["kind"] in ("move", "turn") and displaced \
                and m["path"] == "straight":
            add("error", "principle-straight-path",
                "%s: a spatial move on a straight line — living things "
                "move on arcs" % name,
                "bend the path into an arc")
        if m["secondary"] and m["focus"]:
            add("error", "principle-secondary-competes",
                "%s: a secondary action marked as the focus — it now "
                "competes with the main action" % name,
                "a secondary move supports; only one focus per beat")
        if m["duration_s"] < MOTION_PRINCIPLE_MIN_DURATION_S \
                or m["duration_s"] > MOTION_PRINCIPLE_MAX_DURATION_S:
            add("error", "principle-timing",
                "%s: duration %.2f s is outside [%.2f, %.2f] s"
                % (name, m["duration_s"],
                   MOTION_PRINCIPLE_MIN_DURATION_S,
                   MOTION_PRINCIPLE_MAX_DURATION_S),
                "a move the eye cannot see, or one that outstays its beat")
        if m["exaggeration"] is not None and m["exaggeration"] <= 1.0:
            add("error", "principle-exaggeration",
                "%s: exaggeration %.2f does not exaggerate — it must "
                "stay above 1.0" % (name, m["exaggeration"]),
                "exaggerate a little past the truth, or do not claim it")
    beats = {}
    for m in moves:
        beats.setdefault(m["beat"], 0)
        if m["focus"]:
            beats[m["beat"]] += 1
    for beat in sorted(beats):
        if beats[beat] != 1:
            add("error", "principle-staging",
                "beat %d: %d focus move(s) — staging needs exactly one"
                % (beat, beats[beat]),
                "pick the one thing the eye must follow in this beat")
    moving = [m for m in moves
              if abs(m["dx"]) + abs(m["dy"]) > 0 or abs(m["drot"]) > 0]
    for i in range(len(moving)):
        for j in range(i + 1, len(moving)):
            a, b = moving[i], moving[j]
            disp_a = abs(a["dx"]) + abs(a["dy"]) + abs(a["drot"])
            disp_b = abs(b["dx"]) + abs(b["dy"]) + abs(b["drot"])
            if disp_a <= 0 or disp_b <= 0:
                continue
            if abs(disp_a - disp_b) > 0.1 * max(disp_a, disp_b):
                continue
            if a["mass"] > b["mass"] and a["duration_s"] < b["duration_s"]:
                add("error", "principle-timing-mass",
                    "%s (mass %.1f) is faster (%.2f s) than %s "
                    "(mass %.1f, %.2f s) over the same distance — heavy "
                    "things do not hurry past light ones"
                    % (a["name"], a["mass"], a["duration_s"],
                       b["name"], b["mass"], b["duration_s"]),
                    "give the heavier move at least the lighter one's time")
            elif b["mass"] > a["mass"] \
                    and b["duration_s"] < a["duration_s"]:
                add("error", "principle-timing-mass",
                    "%s (mass %.1f) is faster (%.2f s) than %s "
                    "(mass %.1f, %.2f s) over the same distance — heavy "
                    "things do not hurry past light ones"
                    % (b["name"], b["mass"], b["duration_s"],
                       a["name"], a["mass"], a["duration_s"]),
                    "give the heavier move at least the lighter one's time")
    if not str(appeal_note or "").strip():
        add("warning", "principle-no-appeal",
            "no appeal note: nothing written down about what makes "
            "this shot lovable",
            "write one line — the charm the shot must keep")
    return findings


def motion_principles_plan(moves, appeal_note=""):
    """Plan a shot's motion against the 12 principles of animation.

    ``moves`` is a list of dicts: name, beat (int), focus (bool),
    secondary (bool), kind (move / impact / turn / idle), dx / dy /
    drot (px / degrees), duration_s, mass, ease, path (arc /
    straight), anticipation_s, method (straight-ahead /
    pose-to-pose), squash (sx, sy), trailing (bool), follow_lag_s,
    exaggeration (factor > 1.0). ``appeal_note`` is one line about
    what makes the shot lovable. The plan derives the findings.
    Errors block shipping.
    """
    rows = _motion_principles_normalise_moves(moves)
    note = str(appeal_note or "")
    findings = _motion_principles_findings(rows, note)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "motion_principles", "moves": rows,
            "appeal_note": note, "findings": findings,
            "errors": errors, "warnings": warnings,
            "ok": errors == 0}


def motion_principles_check(plan):
    """Validate a :func:`motion_principles_plan` dict; findings are
    re-derived from the stored moves and appeal note, never trusted
    from the plan's own findings list."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "motion_principles":
        raise ValueError("not a motion_principles_plan dict")
    rows = _motion_principles_normalise_moves(plan.get("moves", ()))
    note = str(plan.get("appeal_note", "") or "")
    findings = _motion_principles_findings(rows, note)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings,
            "principles": len(MOTION_PRINCIPLES),
            "moves": len(rows),
            "beats": len({m["beat"] for m in rows})}


def motion_principles_report(plan):
    """Check result + per-code counts for one motion-principles plan."""
    result = motion_principles_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = motion_principles_text(plan)
    return result


def motion_principles_text(plan):
    """One-line summary + one line per finding."""
    result = motion_principles_check(plan)
    lines = ["motion principles: %d move(s) over %d beat(s), "
             "%d error(s), %d warning(s) — %s"
             % (result["moves"], result["beats"], result["errors"],
                result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


if __name__ == "__main__":
    import os as _os
    import sys as _sys
    _out = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                         "motion_tracks_out")
    raise SystemExit(_riso_kit_demo(_out) or _arc_warp_demo(_out))
