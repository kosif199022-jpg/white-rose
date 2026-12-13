"""Living Pen education, batch 1: executable art/science algorithms.

Distilled in our own words from the teach/ corpus (1,564 files audited
2026-12-13; see docs/pen-education-audit.json) and checked against the
407 registered capabilities to avoid duplicates: perspective/anatomy/
bezier/spring/story already exist, so this module implements the
missing measurable layer — proportions, foreshortening, ellipse axes,
colour harmony, value contrast, composition grids, gesture/silhouette
metrics, pendulum/projectile physics, easing curves and story tension.
Pure stdlib, original code, no lesson text copied. Independent module:
does not touch paper/ink engines or the core registry; registration
request lives in pending_registration/pen_education.json.
"""
import colorsys
import math

CAPABILITIES = (
    "visual.head_unit_proportions",
    "visual.foreshortening",
    "visual.ellipse_perspective",
    "look.colour_harmony",
    "look.value_contrast",
    "visual.composition_grid",
    "visual.gesture_silhouette",
    "physics.pendulum_projectile",
    "motion.easing_curves",
    "direct.story_tension",
)


def _num(x, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(name + " must be a number")
    return float(x)


def head_unit_proportions(total_heads=7.5, head_px=100.0):
    """Landmark heights (from crown) in head units and px.

    Classic canon: chin 1, nipples 2, navel 3, crotch 4, knees 6,
    scaled linearly when total_heads differs from 7.5.
    """
    total_heads = _num(total_heads, "total_heads")
    head_px = _num(head_px, "head_px")
    if not 2 <= total_heads <= 12 or head_px <= 0:
        raise ValueError("total_heads 2-12, head_px > 0")
    canon = {"chin": 1.0, "shoulders": 1.5, "nipples": 2.0,
             "navel": 3.0, "crotch": 4.0, "knees": 6.0,
             "ankles": 7.25, "soles": 7.5}
    scale = total_heads / 7.5
    return {k: {"heads": round(v * scale, 4),
                "px": round(v * scale * head_px, 2)}
            for k, v in canon.items()}


def foreshortening(length, angle_deg):
    """Apparent length of a segment tilted away from picture plane."""
    length = _num(length, "length")
    angle_deg = _num(angle_deg, "angle_deg")
    if length < 0 or not 0 <= angle_deg <= 90:
        raise ValueError("length >= 0, angle_deg 0-90")
    apparent = length * math.cos(math.radians(angle_deg))
    return {"apparent": round(apparent, 6),
            "ratio": round(apparent / length, 6) if length else 0.0}


def ellipse_perspective(diameter, tilt_deg):
    """Minor/major axis of a circle seen at tilt (0=flat, 90=edge)."""
    diameter = _num(diameter, "diameter")
    tilt_deg = _num(tilt_deg, "tilt_deg")
    if diameter <= 0 or not 0 <= tilt_deg <= 90:
        raise ValueError("diameter > 0, tilt_deg 0-90")
    minor = diameter * math.sin(math.radians(tilt_deg))
    return {"major": diameter, "minor": round(minor, 6),
            "openness": round(minor / diameter, 6)}


def colour_harmony(hex_colour, scheme="complementary"):
    """Harmony palette by hue rotation in HSV; returns hex list."""
    schemes = {"complementary": (0, 180), "analogous": (-30, 0, 30),
               "triadic": (0, 120, 240), "split": (0, 150, 210),
               "tetradic": (0, 90, 180, 270)}
    if scheme not in schemes:
        raise ValueError("unknown scheme: " + str(scheme))
    h = str(hex_colour).lstrip("#")
    if len(h) != 6:
        raise ValueError("hex_colour must be RRGGBB")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hue, sat, val = colorsys.rgb_to_hsv(r, g, b)
    out = []
    for deg in schemes[scheme]:
        rr, gg, bb = colorsys.hsv_to_rgb((hue + deg / 360) % 1, sat, val)
        out.append("#%02X%02X%02X" % (round(rr * 255), round(gg * 255),
                                      round(bb * 255)))
    return {"scheme": scheme, "colours": out}


def value_contrast(values):
    """Value (lightness 0-1) range, mean, and notan grouping check."""
    vals = [_num(v, "value") for v in values]
    if not vals or any(not 0 <= v <= 1 for v in vals):
        raise ValueError("values must be non-empty, each 0-1")
    dark = sum(v < 0.5 for v in vals) / len(vals)
    return {"min": min(vals), "max": max(vals),
            "range": round(max(vals) - min(vals), 6),
            "mean": round(sum(vals) / len(vals), 6),
            "dark_fraction": round(dark, 6),
            "full_range": max(vals) - min(vals) >= 0.8}


def composition_grid(width, height):
    """Rule-of-thirds + golden-ratio intersection points."""
    width = _num(width, "width")
    height = _num(height, "height")
    if width <= 0 or height <= 0:
        raise ValueError("width/height > 0")
    phi = (1 + math.sqrt(5)) / 2
    thirds = [(round(width * a / 3, 2), round(height * b / 3, 2))
              for a in (1, 2) for b in (1, 2)]
    golden = [(round(width * a, 2), round(height * b, 2))
              for a in (1 / phi ** 2, 1 / phi)
              for b in (1 / phi ** 2, 1 / phi)]
    return {"thirds": thirds, "golden": golden,
            "aspect": round(width / height, 6)}


def gesture_silhouette(points):
    """Line-of-action curvature + silhouette bbox aspect from points."""
    pts = [(_num(x, "x"), _num(y, "y")) for x, y in points]
    if len(pts) < 3:
        raise ValueError("need at least 3 points")
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    # Mean turning angle: 0 = straight gesture, high = dynamic curve.
    turns = []
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        v1 = (b[0] - a[0], b[1] - a[1])
        v2 = (c[0] - b[0], c[1] - b[1])
        n1, n2 = math.hypot(*v1), math.hypot(*v2)
        if n1 and n2:
            cosang = max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1])
                                 / (n1 * n2)))
            turns.append(math.degrees(math.acos(cosang)))
    return {"bbox": [w, h],
            "aspect": round(w / h, 6) if h else None,
            "mean_turn_deg": round(sum(turns) / len(turns), 4)
            if turns else 0.0,
            "dynamic": bool(turns and sum(turns) / len(turns) >= 15)}


def pendulum_period(length_m, gravity=9.81):
    length_m = _num(length_m, "length_m")
    gravity = _num(gravity, "gravity")
    if length_m <= 0 or gravity <= 0:
        raise ValueError("length_m/gravity > 0")
    return {"period_s": round(2 * math.pi * math.sqrt(length_m / gravity), 6)}


def projectile(speed, angle_deg, gravity=9.81):
    speed = _num(speed, "speed")
    angle_deg = _num(angle_deg, "angle_deg")
    gravity = _num(gravity, "gravity")
    if speed < 0 or not 0 <= angle_deg <= 90 or gravity <= 0:
        raise ValueError("speed >= 0, angle 0-90, gravity > 0")
    a = math.radians(angle_deg)
    return {"range": round(speed ** 2 * math.sin(2 * a) / gravity, 6),
            "apex": round((speed * math.sin(a)) ** 2 / (2 * gravity), 6),
            "flight_time": round(2 * speed * math.sin(a) / gravity, 6)}


def easing(name, t):
    """Animation easing curves, t in [0,1] -> eased progress."""
    t = _num(t, "t")
    if not 0 <= t <= 1:
        raise ValueError("t must be 0-1")
    curves = {
        "linear": lambda x: x,
        "ease_in": lambda x: x * x,
        "ease_out": lambda x: 1 - (1 - x) ** 2,
        "ease_in_out": lambda x: 2 * x * x if x < 0.5
        else 1 - (-2 * x + 2) ** 2 / 2,
        "ease_out_cubic": lambda x: 1 - (1 - x) ** 3,
        "back_out": lambda x: 1 + 2.70158 * (x - 1) ** 3
        + 1.70158 * (x - 1) ** 2,
    }
    if name not in curves:
        raise ValueError("unknown easing: " + str(name))
    return {"name": name, "t": t, "value": round(curves[name](t), 6)}


def story_tension(beats):
    """Tension curve check: rises to a climax, then resolves.

    beats: list of tension values 0-1 in story order.
    """
    vals = [_num(v, "tension") for v in beats]
    if len(vals) < 3 or any(not 0 <= v <= 1 for v in vals):
        raise ValueError("need >=3 beats, each 0-1")
    peak = max(range(len(vals)), key=lambda i: vals[i])
    rises = sum(vals[i] < vals[i + 1] for i in range(peak))
    falls = sum(vals[i] > vals[i + 1] for i in range(peak, len(vals) - 1))
    return {"climax_index": peak,
            "climax_position": round(peak / (len(vals) - 1), 4),
            "rising_steps": rises, "falling_steps": falls,
            "well_formed": 0 < peak < len(vals) - 1 and rises > 0
            and falls > 0}


# --- Batch 2: math / thinking / novels gaps (348 files analysed) ---

def bayes_update(prior, likelihood_true, likelihood_false):
    """Posterior probability from prior and evidence likelihoods."""
    prior = _num(prior, "prior")
    lt = _num(likelihood_true, "likelihood_true")
    lf = _num(likelihood_false, "likelihood_false")
    if not 0 <= prior <= 1 or lt < 0 or lf < 0 or lt + lf == 0:
        raise ValueError("prior 0-1, likelihoods >= 0, not both 0")
    num = prior * lt
    den = num + (1 - prior) * lf
    return {"posterior": round(num / den, 6) if den else prior}


def evpi(payoffs, probs):
    """Expected value of perfect information for a payoff table.

    payoffs: list of actions, each a list of utilities per state.
    probs: state probabilities summing to 1.
    """
    probs = [_num(p, "prob") for p in probs]
    if not probs or abs(sum(probs) - 1) > 1e-6:
        raise ValueError("probs must sum to 1")
    actions = [[_num(u, "utility") for u in row] for row in payoffs]
    if not actions or any(len(r) != len(probs) for r in actions):
        raise ValueError("each action needs one utility per state")
    best_expected = max(sum(p * u for p, u in zip(probs, row))
                        for row in actions)
    perfect = sum(probs[s] * max(row[s] for row in actions)
                  for s in range(len(probs)))
    return {"best_expected": round(best_expected, 6),
            "evpi": round(perfect - best_expected, 6)}


def ode_rk4(f, y0, t0, t1, steps):
    """Classic RK4 integration of y' = f(t, y), scalar y."""
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive int")
    y, t = _num(y0, "y0"), _num(t0, "t0")
    h = (_num(t1, "t1") - t) / steps
    for _ in range(steps):
        k1 = f(t, y)
        k2 = f(t + h / 2, y + h * k1 / 2)
        k3 = f(t + h / 2, y + h * k2 / 2)
        k4 = f(t + h, y + h * k3)
        y += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        t += h
    return {"t": round(t, 10), "y": y}


def entropy_huffman(probs):
    """Shannon entropy (bits) and optimal Huffman average length."""
    import heapq
    probs = [_num(p, "prob") for p in probs]
    if not probs or any(p < 0 for p in probs) \
            or abs(sum(probs) - 1) > 1e-6:
        raise ValueError("probs must sum to 1")
    ent = -sum(p * math.log2(p) for p in probs if p > 0)
    heap = [(p, i, 0) for i, p in enumerate(probs) if p > 0]
    heapq.heapify(heap)
    if len(heap) <= 1:
        avg = 0.0
    else:
        counter = len(heap)
        weighted = 0.0
        while len(heap) > 1:
            p1, _, d1 = heapq.heappop(heap)
            p2, _, d2 = heapq.heappop(heap)
            weighted += p1 + p2
            heapq.heappush(heap, (p1 + p2, counter, max(d1, d2) + 1))
            counter += 1
        avg = weighted
    return {"entropy_bits": round(ent, 6),
            "huffman_avg_length": round(avg, 6),
            "optimal_bounds": ent <= avg < ent + 1 if avg else ent == 0}


def nash_2x2(a):
    """Pure Nash equilibria of a 2x2 game; a[i][j] = (row, col) payoff."""
    if len(a) != 2 or any(len(r) != 2 for r in a):
        raise ValueError("need 2x2 payoff table")
    eq = []
    for i in range(2):
        for j in range(2):
            row_best = a[i][j][0] >= a[1 - i][j][0]
            col_best = a[i][j][1] >= a[i][1 - j][1]
            if row_best and col_best:
                eq.append([i, j])
    return {"pure_equilibria": eq}


def spaced_practice(strength_days, target_retention=0.9, quality=1.0):
    """Review interval from retention R = exp(-t/S); update strength."""
    s = _num(strength_days, "strength_days")
    r = _num(target_retention, "target_retention")
    q = _num(quality, "quality")
    if s <= 0 or not 0 < r < 1 or not 0 <= q <= 1:
        raise ValueError("strength > 0, retention/quality in (0,1]/[0,1]")
    interval = -s * math.log(r)
    new_s = s * (0.5 + q) if q >= 0.5 else s * 0.5
    return {"interval_days": round(interval, 6),
            "new_strength_days": round(new_s, 6)}


def stockflow_bottleneck(capacities, arrival_rate):
    """Line throughput = min capacity; utilisation and Little's law."""
    caps = [_num(c, "capacity") for c in capacities]
    lam = _num(arrival_rate, "arrival_rate")
    if not caps or any(c <= 0 for c in caps) or lam < 0:
        raise ValueError("capacities > 0, arrival_rate >= 0")
    mu = min(caps)
    return {"throughput": mu,
            "bottleneck_index": caps.index(mu),
            "utilisation": round(lam / mu, 6),
            "stable": lam < mu}


# --- Batch 3: drawing (373 lessons) + montage/code/prompt (134) gaps ---

def form_light_shadow(normal, light_dir, ambient=0.15, diffuse=0.85):
    """Lambert form shading + terminator zone classification."""
    n = [_num(v, "normal") for v in normal]
    l = [_num(v, "light") for v in light_dir]
    if len(n) != 3 or len(l) != 3:
        raise ValueError("normal/light_dir must be 3-vectors")
    nn, ln = math.sqrt(sum(v * v for v in n)), math.sqrt(sum(v * v for v in l))
    if not nn or not ln:
        raise ValueError("zero vector")
    cosang = sum(a * b for a, b in zip(n, l)) / (nn * ln)
    intensity = ambient + diffuse * max(0.0, cosang)
    zone = ("full_light" if cosang > 0.7 else "halftone" if cosang > 0
            else "form_shadow")
    return {"intensity": round(intensity, 6), "cos_angle": round(cosang, 6),
            "zone": zone}


def cast_shadow_point(point, light, ground_y=0.0):
    """Project a point from a light source onto the ground plane."""
    p = [_num(v, "point") for v in point]
    l = [_num(v, "light") for v in light]
    if len(p) != 3 or len(l) != 3 or p[1] == l[1]:
        raise ValueError("3-vectors, point not at light height")
    t = (ground_y - l[1]) / (p[1] - l[1])
    return {"shadow": [round(l[i] + t * (p[i] - l[i]), 6) for i in range(3)]}


def atmospheric_depth(colour, air_colour, depth, beta=0.02):
    """Aerial perspective: blend toward air colour with depth."""
    depth = _num(depth, "depth")
    beta = _num(beta, "beta")
    if depth < 0 or beta < 0:
        raise ValueError("depth/beta >= 0")
    f = math.exp(-beta * depth)
    out = [round(c * f + a * (1 - f), 6)
           for c, a in zip(colour, air_colour)]
    return {"colour": out, "visibility_factor": round(f, 6)}


def drapery_fold(length, tension=1.0):
    """Fold sag grows with span squared, eased by tension."""
    length = _num(length, "length")
    tension = _num(tension, "tension")
    if length < 0 or tension <= 0:
        raise ValueError("length >= 0, tension > 0")
    return {"sag": round(length * length / (8 * tension), 6)}


def judge_calibration(judge, human):
    """Cohen's kappa between automated judge and human labels."""
    if len(judge) != len(human) or not judge:
        raise ValueError("equal non-empty label lists")
    n = len(judge)
    agree = sum(a == b for a, b in zip(judge, human)) / n
    labels = set(judge) | set(human)
    expected = sum((judge.count(l) / n) * (human.count(l) / n)
                   for l in labels)
    kappa = 1.0 if expected == 1 else (agree - expected) / (1 - expected)
    return {"agreement": round(agree, 6), "kappa": round(kappa, 6)}


def pass_at_k(n, c, k):
    """Unbiased pass@k estimator: 1 - C(n-c,k)/C(n,k)."""
    if not (type(n) is int and type(c) is int and type(k) is int) \
            or not 0 <= c <= n or not 1 <= k <= n:
        raise ValueError("ints with 0<=c<=n, 1<=k<=n")
    if n - c < k:
        return {"pass_at_k": 1.0}
    ratio = 1.0
    for i in range(k):
        ratio *= (n - c - i) / (n - i)
    return {"pass_at_k": round(1 - ratio, 6)}


_INJECTION_PATTERNS = (
    "ignore previous", "ignore all previous", "system prompt",
    "you are now", "developer mode", "تجاهل التعليمات",
    "تجاهل كل", "اكشف البرومبت", "أنت الآن",
)


def injection_guard(text):
    """Scan untrusted text for prompt-injection markers; score risk."""
    low = str(text).lower()
    hits = [p for p in _INJECTION_PATTERNS if p in low]
    hidden = sum(1 for ch in str(text)
                 if ch in "​‌‍⁠﻿")
    score = min(1.0, 0.4 * len(hits) + 0.2 * hidden)
    return {"hits": hits, "hidden_chars": hidden,
            "risk": round(score, 6),
            "decision": "block" if score >= 0.4 else
            "wrap_as_data" if score > 0 else "pass"}


def consistency_vote(answers):
    """Majority vote over sampled answers with confidence share."""
    if not answers:
        raise ValueError("answers required")
    norm = [str(a).strip().lower() for a in answers]
    best = max(set(norm), key=norm.count)
    return {"answer": best,
            "confidence": round(norm.count(best) / len(norm), 6),
            "samples": len(norm)}


def chroma_key_alpha(pixel, key=(0, 255, 0), inner=30.0, outer=90.0):
    """Alpha from colour distance to key, feathered between thresholds."""
    dist = math.sqrt(sum((_num(p, "pixel") - _num(k, "key")) ** 2
                         for p, k in zip(pixel, key)))
    if outer <= inner:
        raise ValueError("outer > inner")
    alpha = 0.0 if dist <= inner else 1.0 if dist >= outer \
        else (dist - inner) / (outer - inner)
    return {"alpha": round(alpha, 6), "distance": round(dist, 4)}


def pitch_autocorr(samples, sample_rate, min_hz=50.0, max_hz=1000.0):
    """Fundamental frequency by normalised autocorrelation peak."""
    x = [_num(v, "sample") for v in samples]
    if len(x) < 4 or sample_rate <= 0:
        raise ValueError("need samples and sample_rate > 0")
    mean = sum(x) / len(x)
    x = [v - mean for v in x]
    lo = max(1, int(sample_rate / max_hz))
    hi = min(len(x) - 1, int(sample_rate / min_hz))
    best_lag, best_val = None, -1e18
    for lag in range(lo, hi + 1):
        val = sum(x[i] * x[i + lag] for i in range(len(x) - lag))
        if val > best_val:
            best_lag, best_val = lag, val
    return {"hz": round(sample_rate / best_lag, 4) if best_lag else None,
            "lag": best_lag}
