"""Advanced Sovereign Studio capabilities natively implemented for White Rose.

Includes:
- prompt.iterative_refine: 3-round visible prompt self-refinement with auto-buzzword
  replacement, before/after diffs, and aesthetic score progression
- direct.sovereign_pipeline: end-to-end production orchestrator chaining council,
  protocols, story DNA, refined Golden Formula, multi-platform DNA, viral hooks,
  and SHA-256 signed backup
- direct.consistency_anchor: CHR identity lock (hex/ratios/FACS/Contrapposto),
  age-progression simulator, and cross-scene drift detector
- motion.action_physics: Newtonian trajectory/impact kinematics + 120/240fps
  slow-mo breakpoint frame calculator
- look.brand_identity: HSL harmony generator + real WCAG 2.1 contrast verifier
  + Arabic/Latin typography & mockup prompt blueprint
- direct.veo_extend: seamless long-film multi-clip extension & tail-state stitching planner
"""

from __future__ import annotations

import colorsys
import math
import re
from typing import Any

from . import golden_formula as gf
from . import sovereign_studio as ss

BUZZWORD_UPGRADES: dict[str, str] = {
    "4k": "shot on ARRI Alexa 35 with fine organic 35mm film grain",
    "8k": "micro-surface tactile detail and crisp optical resolution",
    "hq": "razor-sharp prime lens micro-contrast",
    "high quality": "calibrated 3:1 studio lighting ratio and fine surface fidelity",
    "masterpiece": "deliberate rule-of-thirds composition with layered foreground depth",
    "warm light": "2700K tungsten key light diffused through a 36in octabox",
    "soft fabric": "tactile brushed wool and crushed velvet weave",
    "wooden": "weathered hand-planed oak grain with matte oil finish",
    "cinematic lighting": "Rembrandt 3:1 key light at 3200K with subtle 5600K rim separation",
}

FACS_MAP: dict[str, dict[str, Any]] = {
    "joy": {"action_units": ["AU6", "AU12"], "cues": "raised cheeks, crow's-feet crinkles, genuine upward lip corners"},
    "anger": {"action_units": ["AU4", "AU5", "AU7", "AU23"], "cues": "lowered knitted brows, tightened eyelids, pressed lips"},
    "fear": {"action_units": ["AU1", "AU2", "AU4", "AU5", "AU20", "AU26"], "cues": "raised inner/outer brows, widened upper lids, horizontally stretched lips"},
    "grief": {"action_units": ["AU1", "AU4", "AU15"], "cues": "drawn-up inner eyebrows, downturned lip corners, glistening lower lash line"},
    "surprise": {"action_units": ["AU1", "AU2", "AU5", "AU26"], "cues": "arched brows, exposed upper sclera, relaxed dropped jaw"},
    "determination": {"action_units": ["AU4", "AU7", "AU17", "AU24"], "cues": "focused brow tension, raised chin boss, firmly set jaw"},
    "contempt": {"action_units": ["AU12R", "AU14"], "cues": "unilateral lip corner raise with subtle dimpler tension"},
}

POSE_ARCHETYPES: dict[str, dict[str, str]] = {
    "heroic": {
        "stance": "Contrapposto S-curve with 75% weight on lead leg, chest angled 30deg off-axis",
        "silhouette": "Wide grounded base with clear negative space separating arms from torso",
        "gaze": "Eye-line slightly above horizon, chin level for quiet authority",
    },
    "vulnerable": {
        "stance": "Inward-curled C-curve, weight shifted back, shoulders slightly elevated",
        "silhouette": "Compact closed silhouette occupying lower-third frame space",
        "gaze": "Downward 20deg off-camera avoiding direct lens contact",
    },
    "dynamic_action": {
        "stance": "Diagonal 45deg forward lean along line of action, coiled torso twist",
        "silhouette": "Extended limbs creating high-contrast asymmetric motion vector",
        "gaze": "Locked tightly onto target vector ahead of motion path",
    },
    "contemplative": {
        "stance": "Relaxed asymmetric lean against architectural support, soft shoulder slope",
        "silhouette": "Balanced three-quarter profile framed by environmental lines",
        "gaze": "Distant three-quarter off-frame gaze catching soft rim catchlight",
    },
}


def _clean_str(v: Any) -> str:
    return str(v).strip() if v is not None else ""


def _replace_buzzwords(text: str) -> tuple[str, list[dict[str, str]]]:
    updated = text
    replacements: list[dict[str, str]] = []
    for term, upgrade in BUZZWORD_UPGRADES.items():
        pattern = re.compile(rf"(?<![a-zA-Z0-9]){re.escape(term)}(?![a-zA-Z0-9])", re.IGNORECASE)
        if pattern.search(updated):
            updated = pattern.sub(upgrade, updated)
            replacements.append({"replaced": term, "with": upgrade})
    return updated, replacements


def _score_raw_text(text: str, negative: str = "") -> float:
    audit = gf._score_prompt(text, {"raw": text}, negative)
    return audit["score_out_of_10"]


def iterative_refine(payload: dict[str, Any]) -> dict[str, Any]:
    """Run 3 visible deterministic refinement rounds with before/after diffs and score gains."""
    raw_prompt = _clean_str(payload.get("prompt"))
    if not raw_prompt:
        raise ValueError("prompt is required")

    protocol = _clean_str(payload.get("protocol")).lower()
    entity_codes = [_clean_str(c) for c in (payload.get("entity_codes") or []) if _clean_str(c)]
    initial_score = _score_raw_text(raw_prompt, "")

    rounds = []

    # Round 1: Iron Rules — strip weak openers + replace generic buzzwords
    r1_before = raw_prompt
    r1_text, opener_fixes = gf._strip_weak_opener(r1_before)
    r1_text, buzz_fixes = _replace_buzzwords(r1_text)
    r1_text = re.sub(r"\s{2,}", " ", r1_text).strip(" ,.") + "."
    r1_score = _score_raw_text(r1_text, "")
    r1_changes = list(opener_fixes) + [f"Replaced generic '{b['replaced']}' -> '{b['with']}'." for b in buzz_fixes]
    if not r1_changes:
        r1_changes.append("Verified clean opening 5 words and zero generic buzzwords.")
    rounds.append({
        "round": 1,
        "title": "Iron Rules & Buzzword Upgrade",
        "before": r1_before,
        "after": r1_text,
        "changes": r1_changes,
        "score_before": initial_score,
        "score_after": r1_score,
        "delta": round(r1_score - initial_score, 1),
    })

    # Round 2: Optics, Lighting Physics, Atmosphere & Optional Protocol Injection
    r2_before = r1_text
    r2_additions = []
    lower_r1 = r1_text.lower()
    if protocol and protocol in ss.CREATIVE_PROTOCOLS:
        p_spec = ss.CREATIVE_PROTOCOLS[protocol]
        r2_additions.append(p_spec["camera"])
        r2_additions.append(p_spec["lighting"])
        r2_note = f"Injected {p_spec['code']} optics and lighting setup."
    else:
        r2_note = "Added missing camera optics, Kelvin lighting, and framing anchors."
        if not re.search(r"\b(\d{2,3}mm|f/\d|arri|hasselblad)\b", lower_r1):
            r2_additions.append("ARRI Alexa 35, 35mm prime lens at f/2.0, rule of thirds composition")
        if not re.search(r"\b(\d{4}k|rembrandt|chiaroscuro|octabox)\b", lower_r1):
            r2_additions.append("Rembrandt 3:1 key light at 3200K with soft 5600K rim light")
    if not re.search(r"\b(dust motes|mist|fog|rain|haze|volumetric|bokeh)\b", lower_r1):
        r2_additions.append("subtle volumetric atmosphere with airborne dust motes")

    r2_text = (r2_before.rstrip(".") + ". " + ". ".join(r2_additions) + ".") if r2_additions else r2_before
    r2_score = _score_raw_text(r2_text, "")
    rounds.append({
        "round": 2,
        "title": "Cinematography, Lighting & Protocol Layer",
        "before": r2_before,
        "after": r2_text,
        "changes": [r2_note] + [f"Added: {a}" for a in r2_additions],
        "score_before": r1_score,
        "score_after": r2_score,
        "delta": round(r2_score - r1_score, 1),
    })

    # Round 3: Micro-Texture, Color Grade, Entity Locks & Negative Prompt
    r3_before = r2_text
    r3_additions = []
    lower_r2 = r2_text.lower()
    if not re.search(r"\b(velvet|linen|wool|silk|leather|oak|pores|grain|weathered)\b", lower_r2):
        r3_additions.append("authentic micro-surface texture with natural skin pores and weathered fabric weave")
    if not re.search(r"(#[0-9a-f]{6}|\bteal\b|\bamber\b|\bpalette\b|\bgrade\b)", lower_r2):
        r3_additions.append("cinematic warm-amber #E3A857 and deep-teal #1F4E5F color grade with crisp eye catchlights")
    r3_text = (r3_before.rstrip(".") + ". " + ". ".join(r3_additions) + ".") if r3_additions else r3_before
    if entity_codes:
        r3_text += f" [Anchors: {', '.join(entity_codes)}]"
    negative = _clean_str(payload.get("negative_prompt")) or gf.DEFAULT_NEGATIVE
    r3_score = _score_raw_text(r3_text, negative)
    rounds.append({
        "round": 3,
        "title": "Micro-Detail, Color Science & Negative Guard",
        "before": r3_before,
        "after": r3_text,
        "changes": [f"Added: {a}" for a in r3_additions] + ["Attached calibrated negative prompt guard."],
        "score_before": r2_score,
        "score_after": r3_score,
        "delta": round(r3_score - r2_score, 1),
    })

    return {
        "initial_prompt": raw_prompt,
        "final_prompt": r3_text,
        "negative_prompt": negative,
        "initial_score": initial_score,
        "final_score": r3_score,
        "total_improvement": round(r3_score - initial_score, 1),
        "rounds": rounds,
    }


def sovereign_pipeline(payload: dict[str, Any]) -> dict[str, Any]:
    """Run the full end-to-end Sovereign Studio pipeline from a single creative idea."""
    idea = _clean_str(payload.get("idea") or payload.get("logline"))
    if not idea:
        raise ValueError("idea or logline is required")

    title = _clean_str(payload.get("title")) or "مشروع الوردة البيضاء السيادي"
    dialect = _clean_str(payload.get("dialect")) or "العربية المصرية السينمائية"
    aspect_ratio = _clean_str(payload.get("aspect_ratio")) or "9:16"
    target_platforms = payload.get("platforms") or ["veo", "midjourney", "kling", "grok"]
    protocols_req = payload.get("protocols")

    council = ss.omni_council({"task": idea})
    proto = ss.creative_protocols({"brief": idea, "protocols": protocols_req} if protocols_req else {"brief": idea})
    primary_proto = proto["active_protocols"][0]

    characters = payload.get("characters") or [{"name": "البطل الرئيسي", "description": f"Protagonist shaped by: {idea}"}]
    locations = payload.get("locations") or [{"name": "الموقع الرئيسي", "description": f"Primary atmospheric world for: {idea}"}]
    scenes_in = payload.get("scenes") or [
        {"duration_s": 4, "action": f"Opening visual hook introducing {idea}", "dialogue": "", "entity_codes": ["CHR-001", "LOC-001"], "emotion": "ترقب", "intensity": 65},
        {"duration_s": 6, "action": f"Rising tension confrontation in {idea}", "dialogue": "اللحظة دي بتغير كل حاجة.", "entity_codes": ["CHR-001", "LOC-001"], "emotion": "ذروة وتوتر", "intensity": 88},
        {"duration_s": 5, "action": f"Memorable payoff and visual reveal for {idea}", "dialogue": "", "entity_codes": ["CHR-001", "LOC-001"], "emotion": "حسم ودهشة", "intensity": 75},
    ]

    story = ss.story_dna_protocol({
        "title": title,
        "logline": idea,
        "dialect": dialect,
        "characters": characters,
        "locations": locations,
        "wardrobes": payload.get("wardrobes") or [],
        "props": payload.get("props") or [],
        "scenes": scenes_in,
    })

    rendered_scenes = []
    for sc in story["scenes"]:
        gf_res = gf.golden_formula({
            "subject": sc["action"] or idea,
            "establishing": locations[0]["description"] if isinstance(locations[0], dict) else str(locations[0]),
            "camera": proto["directive_bundle"]["primary_camera"],
            "lighting": proto["directive_bundle"]["primary_lighting"],
            "color_grade": f"signature palette {', '.join(proto['directive_bundle']['palette'][:3])}",
            "entity_codes": sc["entity_codes"],
        })
        adapted = gf.platform_dna({
            "prompt": gf_res["master_prompt"],
            "platforms": target_platforms,
            "aspect_ratio": aspect_ratio,
            "dialogue": sc["dialogue"],
            "duration_s": int(round(sc["duration_s"])),
        })
        rendered_scenes.append({
            "scene_number": sc["scene_number"],
            "duration_s": sc["duration_s"],
            "arabic_guidance": sc["arabic_guidance"],
            "dialogue_budget": sc["dialogue_budget"],
            "master_prompt": gf_res["master_prompt"],
            "aesthetic_score": gf_res["aesthetic_score"]["score_out_of_10"],
            "platform_prompts": {k: v["prompt"] for k, v in adapted["platforms"].items()},
        })

    hooks = gf.viral_hook({"subject": title, "twist": idea})
    dna_vault = ss.cinema_arsenal({
        "mode": "export_dna",
        "project_state": {
            "title": title,
            "logline": idea,
            "active_protocols": proto["active_protocols"],
            "declared_codes": story["declared_codes"],
            "scene_count": len(rendered_scenes),
        },
    })

    return {
        "project_title": title,
        "council_summary": {
            "active_specialists": [s["id"] for s in council["active_specialists"]],
            "primary_protocol": primary_proto,
            "all_protocols": proto["active_protocols"],
        },
        "story_dna": {
            "declared_codes": story["declared_codes"],
            "entities": story["entities"],
            "continuity_audit": story["continuity_audit"],
            "emotion_arc": story["emotion_arc"],
        },
        "scenes": rendered_scenes,
        "viral_hooks": hooks["hooks"][:2],
        "dna_fingerprint_sha256": dna_vault["sha256"],
    }


def _norm_hex(value: Any, default: str) -> str:
    s = _clean_str(value).upper()
    if not s:
        return default
    if not s.startswith("#"):
        s = "#" + s
    if not re.fullmatch(r"#[0-9A-F]{6}", s):
        raise ValueError(f"invalid hex color: {value}")
    return s


def consistency_anchor(payload: dict[str, Any]) -> dict[str, Any]:
    """Create a locked CHR consistency anchor with FACS/pose/age-progression, or audit drift."""
    mode = _clean_str(payload.get("mode") or "build").lower()

    if mode == "compare":
        locked = payload.get("locked_anchor")
        candidate = payload.get("candidate_anchor")
        if not isinstance(locked, dict) or not isinstance(candidate, dict):
            raise ValueError("locked_anchor and candidate_anchor objects are required for compare mode")
        drifts = []
        for field in ("skin_hex", "hair_hex", "eye_hex", "body_ratio", "wardrobe_code"):
            if field in locked and field in candidate and str(locked[field]).lower() != str(candidate[field]).lower():
                drifts.append({"field": field, "locked": locked[field], "candidate": candidate[field]})
        locked_acc = {str(a).lower() for a in (locked.get("signature_accessories") or [])}
        cand_acc = {str(a).lower() for a in (candidate.get("signature_accessories") or [])}
        missing_acc = sorted(locked_acc - cand_acc)
        if missing_acc:
            drifts.append({"field": "signature_accessories", "missing": missing_acc})
        return {
            "mode": "compare",
            "consistent": len(drifts) == 0,
            "drift_count": len(drifts),
            "drifts": drifts,
        }

    name = _clean_str(payload.get("name"))
    if not name:
        raise ValueError("name is required")
    code = _clean_str(payload.get("code")) or "CHR-001"
    base_age = int(payload.get("age_years") or 30)
    years_offset = int(payload.get("years_offset") or 0)
    target_age = max(5, min(105, base_age + years_offset))

    skin_hex = _norm_hex(payload.get("skin_hex"), "#C68642")
    hair_hex = _norm_hex(payload.get("hair_hex"), "#1C1815")
    eye_hex = _norm_hex(payload.get("eye_hex"), "#3B2F2F")
    body_ratio = _clean_str(payload.get("body_ratio")) or "7.5 heads athletic-realistic"
    accessories = [_clean_str(a) for a in (payload.get("signature_accessories") or []) if _clean_str(a)]
    wardrobe_code = _clean_str(payload.get("wardrobe_code")) or "CLT-001"
    emotion = _clean_str(payload.get("emotion") or "determination").lower()
    pose_type = _clean_str(payload.get("pose") or "heroic").lower()

    facs = FACS_MAP.get(emotion, FACS_MAP["determination"])
    pose = POSE_ARCHETYPES.get(pose_type, POSE_ARCHETYPES["heroic"])

    age_notes = []
    if years_offset > 0:
        age_notes.append(f"Aged +{years_offset} years (target age {target_age}): deepen nasolabial & crow's-feet lines, add subtle temple silvering while preserving bone structure and {eye_hex} iris.")
    elif years_offset < 0:
        age_notes.append(f"De-aged {years_offset} years (target age {target_age}): smoother skin elasticity, fuller hair density, retaining identical skull proportions and {eye_hex} iris.")
    else:
        age_notes.append(f"Baseline age {target_age} locked with zero age drift.")

    anchor_card = {
        "code": code,
        "name": name,
        "base_age": base_age,
        "target_age": target_age,
        "skin_hex": skin_hex,
        "hair_hex": hair_hex,
        "eye_hex": eye_hex,
        "body_ratio": body_ratio,
        "wardrobe_code": wardrobe_code,
        "signature_accessories": accessories,
    }

    lock_clause = (
        f"Identity Lock [{code} — {name}]: age {target_age}, skin {skin_hex}, hair {hair_hex}, "
        f"eyes {eye_hex}, proportions {body_ratio}, wardrobe {wardrobe_code}"
        + (f", signature items: {', '.join(accessories)}" if accessories else "")
        + f". Expression ({emotion}, {'+'.join(facs['action_units'])}): {facs['cues']}. Pose: {pose['stance']}."
    )

    return {
        "mode": "build",
        "anchor": anchor_card,
        "facs_expression": {"emotion": emotion, **facs},
        "pose_directive": {"archetype": pose_type, **pose},
        "age_progression": {"years_offset": years_offset, "target_age": target_age, "notes": age_notes},
        "prompt_lock_clause": lock_clause,
    }


def action_physics(payload: dict[str, Any]) -> dict[str, Any]:
    """Calculate Newtonian action trajectory, impact energy, and slow-mo breakpoint frames."""
    speed_mps = float(payload.get("speed_mps") or 12.0)
    angle_deg = float(payload.get("angle_deg") if payload.get("angle_deg") is not None else 35.0)
    mass_kg = float(payload.get("mass_kg") or 75.0)
    gravity = float(payload.get("gravity_mps2") or 9.81)
    base_fps = int(payload.get("base_fps") or 24)
    slowmo_fps = int(payload.get("slowmo_fps") or 120)

    if speed_mps <= 0 or mass_kg <= 0 or gravity <= 0 or base_fps <= 0 or slowmo_fps < base_fps:
        raise ValueError("speed_mps, mass_kg, gravity, base_fps must be positive and slowmo_fps >= base_fps")
    if not (0.0 <= angle_deg <= 90.0):
        raise ValueError("angle_deg must be within [0, 90]")

    rad = math.radians(angle_deg)
    vx = speed_mps * math.cos(rad)
    vy = speed_mps * math.sin(rad)
    time_to_apex = vy / gravity
    total_flight_s = max(0.2, 2.0 * time_to_apex) if angle_deg > 0 else round(10.0 / speed_mps, 3)
    peak_height_m = (vy * vy) / (2.0 * gravity)
    range_m = vx * total_flight_s
    kinetic_energy_j = 0.5 * mass_kg * (speed_mps ** 2)

    # Slow-mo window centered on apex or impact
    slowmo_factor = round(slowmo_fps / base_fps, 2)
    window_real_s = min(0.6, total_flight_s * 0.35)
    window_start_s = max(0.0, time_to_apex - window_real_s / 2.0)
    window_end_s = min(total_flight_s, window_start_s + window_real_s)
    screen_time_s = round((total_flight_s - window_real_s) + (window_real_s * slowmo_factor), 3)

    shutter_angle = 45 if speed_mps >= 15.0 else 180
    directive = (
        f"Action physics: {speed_mps:g} m/s launch at {angle_deg:g}deg reaching {peak_height_m:.2f}m peak "
        f"over {range_m:.2f}m. Ramp camera from {base_fps}fps to {slowmo_fps}fps ({slowmo_factor:g}x slow-mo) "
        f"at t={window_start_s:.2f}s..{window_end_s:.2f}s with {shutter_angle}deg shutter for crisp debris and cloth drag."
    )

    return {
        "kinematics": {
            "speed_mps": speed_mps,
            "angle_deg": angle_deg,
            "vx_mps": round(vx, 3),
            "vy_mps": round(vy, 3),
            "time_to_apex_s": round(time_to_apex, 3),
            "total_flight_s": round(total_flight_s, 3),
            "peak_height_m": round(peak_height_m, 3),
            "horizontal_range_m": round(range_m, 3),
            "impact_kinetic_energy_j": round(kinetic_energy_j, 2),
        },
        "slowmo_breakpoints": {
            "base_fps": base_fps,
            "slowmo_fps": slowmo_fps,
            "slowmo_factor": slowmo_factor,
            "ramp_in_real_s": round(window_start_s, 3),
            "ramp_out_real_s": round(window_end_s, 3),
            "ramp_in_frame": int(round(window_start_s * base_fps)),
            "ramp_out_frame": int(round(window_end_s * base_fps)),
            "total_screen_time_s": screen_time_s,
            "recommended_shutter_deg": shutter_angle,
        },
        "physics_prompt_directive": directive,
    }


def _hex_to_rgb(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(max(0, min(255, int(round(c)))) for c in rgb))


def _relative_luminance(hx: str) -> float:
    def _lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = _hex_to_rgb(hx)
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def _wcag_ratio(hex1: str, hex2: str) -> float:
    l1, l2 = _relative_luminance(hex1), _relative_luminance(hex2)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _rotate_hue(hx: str, deg: float, l_override: float | None = None, s_override: float | None = None) -> str:
    r, g, b = [c / 255.0 for c in _hex_to_rgb(hx)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    nh = (h + deg / 360.0) % 1.0
    nl = l if l_override is None else max(0.05, min(0.95, l_override))
    ns = s if s_override is None else max(0.05, min(0.95, s_override))
    nr, ng, nb = colorsys.hls_to_rgb(nh, nl, ns)
    return _rgb_to_hex((nr * 255, ng * 255, nb * 255))


def brand_identity(payload: dict[str, Any]) -> dict[str, Any]:
    """Generate a mathematically WCAG-verified brand color system, typography, and mockup prompts."""
    brand_name = _clean_str(payload.get("brand_name") or payload.get("name"))
    if not brand_name:
        raise ValueError("brand_name is required")

    industry = _clean_str(payload.get("industry")) or "Luxury Creative Studio"
    harmony = _clean_str(payload.get("harmony") or "split_complementary").lower()
    primary = _norm_hex(payload.get("primary_hex"), "#1B3B5F")
    dark_mode = bool(payload.get("dark_mode", True))

    angle_map = {
        "complementary": (180.0, 30.0),
        "split_complementary": (150.0, 210.0),
        "triadic": (120.0, 240.0),
        "analogous": (30.0, -30.0),
    }
    if harmony not in angle_map:
        raise ValueError(f"unknown harmony: {harmony}. Valid: {', '.join(angle_map)}")
    deg1, deg2 = angle_map[harmony]

    secondary = _rotate_hue(primary, deg1, l_override=0.45)
    accent = _rotate_hue(primary, deg2, l_override=0.58, s_override=0.78)
    background = "#0B0E14" if dark_mode else "#F7F5F0"
    text_color = "#F4F6FA" if dark_mode else "#12151C"

    swatches = {
        "primary": primary,
        "secondary": secondary,
        "accent": accent,
        "background": background,
        "text": text_color,
    }
    wcag_checks = {}
    for role, hx in swatches.items():
        vs_white = _wcag_ratio(hx, "#FFFFFF")
        vs_black = _wcag_ratio(hx, "#111111")
        best_fg = "#FFFFFF" if vs_white >= vs_black else "#111111"
        best_ratio = max(vs_white, vs_black)
        wcag_checks[role] = {
            "hex": hx,
            "best_text_hex": best_fg,
            "contrast_ratio": best_ratio,
            "passes_aa": best_ratio >= 4.5,
            "passes_aaa": best_ratio >= 7.0,
        }
    bg_text_ratio = _wcag_ratio(background, text_color)

    return {
        "brand_name": brand_name,
        "industry": industry,
        "harmony": harmony,
        "palette": swatches,
        "wcag_audit": {
            "body_text_on_background_ratio": bg_text_ratio,
            "body_passes_aaa": bg_text_ratio >= 7.0,
            "swatches": wcag_checks,
        },
        "typography": {
            "arabic_display": "Cairo Bold / IBM Plex Sans Arabic SemiBold",
            "arabic_body": "IBM Plex Sans Arabic Regular",
            "latin_display": "Playfair Display / Space Grotesk",
            "latin_mono": "JetBrains Mono",
        },
        "logo_prompt": (
            f"Minimalist iconic geometric emblem for '{brand_name}' ({industry}), "
            f"clean vector silhouette in {primary} and {accent} on {background}, "
            "golden-ratio grid construction, sharp negative space, scalable brand mark."
        ),
        "mockup_prompts": [
            f"Macro studio product shot of embossed matte business cards for '{brand_name}' in {primary} with {accent} foil stamping on textured cotton stock, 85mm prime f/2.8, 3200K key light.",
            f"Minimalist dark-slate mobile app icon showcase for '{brand_name}' emblem in {accent} over {background} glassmorphism tile, crisp studio reflection.",
            f"Architectural signage mockup of '{brand_name}' brushed metal logo mounted on raw travertine stone wall, warm golden-hour sunlight casting soft shadows.",
        ],
    }


def veo_extend(payload: dict[str, Any]) -> dict[str, Any]:
    """Plan seamless long-film Veo/Kling multi-clip extensions with tail-state continuity locks."""
    last_action = _clean_str(payload.get("last_frame_state") or payload.get("current_scene"))
    next_progression = _clean_str(payload.get("next_progression") or payload.get("continuation"))
    if not last_action or not next_progression:
        raise ValueError("last_frame_state and next_progression are required")

    total_seconds = float(payload.get("total_seconds") or 18.0)
    clip_seconds = float(payload.get("clip_seconds") or 6.0)
    if total_seconds <= 0 or clip_seconds <= 0:
        raise ValueError("total_seconds and clip_seconds must be positive")

    camera_velocity = _clean_str(payload.get("camera_velocity")) or "steady slow dolly-in"
    lighting_kelvin = int(payload.get("lighting_kelvin") or 3200)
    audio_bridge = _clean_str(payload.get("audio_bridge")) or "continuous ambient room tone and subtle score sustain"
    transition = _clean_str(payload.get("transition")) or "continuous_motion"

    num_clips = max(1, int(math.ceil(total_seconds / clip_seconds)))
    segments = []
    cursor = 0.0
    for idx in range(1, num_clips + 1):
        seg_dur = round(min(clip_seconds, total_seconds - cursor), 2)
        start_t = round(cursor, 2)
        end_t = round(cursor + seg_dur, 2)
        cursor = end_t
        if idx == 1:
            directive = (
                f"Continue directly from exact tail frame ({last_action}) without re-establishing or cutting. "
                f"Maintain {camera_velocity} and locked {lighting_kelvin}K lighting while progressing into: {next_progression}."
            )
        else:
            directive = (
                f"Seamless extension segment {idx}/{num_clips} via {transition}: inherit exact exit motion vector "
                f"({camera_velocity}) and {lighting_kelvin}K color grade from segment {idx - 1}; advance beat {idx} of {next_progression}."
            )
        segments.append({
            "segment": idx,
            "start_s": start_t,
            "end_s": end_t,
            "duration_s": seg_dur,
            "transition_in": "tail_frame_lock" if idx == 1 else transition,
            "extend_prompt": directive,
            "audio_bridge": audio_bridge,
        })

    return {
        "total_seconds": total_seconds,
        "clip_seconds": clip_seconds,
        "segment_count": num_clips,
        "continuity_locks": {
            "camera_velocity": camera_velocity,
            "lighting_kelvin": lighting_kelvin,
            "audio_bridge": audio_bridge,
            "rule": "Describe ONLY what changes next; never re-specify static wardrobe/environment already locked in the tail frame.",
        },
        "segments": segments,
    }


HANDLERS = {
    "prompt.iterative_refine": iterative_refine,
    "direct.sovereign_pipeline": sovereign_pipeline,
    "direct.consistency_anchor": consistency_anchor,
    "motion.action_physics": action_physics,
    "look.brand_identity": brand_identity,
    "direct.veo_extend": veo_extend,
}

INFO = {
    "prompt.iterative_refine": (
        "محرك التحسين التكراري (3 جولات مرئية): إصلاح تلقائي للكلمات العامة، حقن العدسة والكلفن والبروتوكول، وتقرير فرق قبل/بعد مع تطور التقييم الجمالي /10",
        "prompt, protocol?, entity_codes[]?, negative_prompt?",
    ),
    "direct.sovereign_pipeline": (
        "خط الإنتاج السيادي الشامل بضغطة واحدة: يربط مجلس الخبراء + البروتوكولات + تكويد القصة + برومبت الصيغة الذهبية + تكييف المنصات + خطافات أول 3 ثوانٍ + بصمة DNA",
        "idea, title?, dialect?, aspect_ratio?, platforms[]?, protocols[]?, characters[]?, locations[]?, scenes[]?",
    ),
    "direct.consistency_anchor": (
        "مرساة اتساق الشخصية (CHR Lock): ألوان Hex والنسب + وحدات FACS + وضعيات Contrapposto + محاكي تغيّر العمر + فاحص الانحراف بين المشاهد",
        "mode?, name?, code?, age_years?, years_offset?, skin_hex?, hair_hex?, eye_hex?, signature_accessories[]?, emotion?, pose?, locked_anchor?, candidate_anchor?",
    ),
    "motion.action_physics": (
        "حاسبة فيزياء الأكشن والانسياب البطيء: مسار القذف والارتفاع والطاقة الحركية + حساب إطارات الانتقال إلى 120/240fps وزاوية الغالق",
        "speed_mps?, angle_deg?, mass_kg?, gravity_mps2?, base_fps?, slowmo_fps?",
    ),
    "look.brand_identity": (
        "مهندس الهوية البصرية: توليد تناغم لوني HSL + تدقيق تباين WCAG 2.1 (AA/AAA) لكل لون + خطوط عربية/لاتينية + برومبتات الشعار والـ Mockups",
        "brand_name, industry?, primary_hex?, harmony?, dark_mode?",
    ),
    "direct.veo_extend": (
        "مخطط التمديد السلس للأفلام الطويلة (Veo/Kling Extend): تقسيم مقاطع بقفل الإطار الأخير وسرعة الكاميرا والكلفن وجسر الصوت",
        "last_frame_state, next_progression, total_seconds?, clip_seconds?, camera_velocity?, lighting_kelvin?, transition?, audio_bridge?",
    ),
}
