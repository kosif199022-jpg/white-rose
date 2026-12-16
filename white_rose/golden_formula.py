"""Golden Formula 7/10-layer prompt assembler, 8-platform DNA adapter, and viral hook gate.

Re-implemented natively for White Rose with deterministic rules, zero external API calls,
and zero copied secrets or book excerpts.
"""

from __future__ import annotations

import re
from typing import Any

WEAK_OPENERS = (
    "a photo of",
    "an image of",
    "a picture of",
    "picture of",
    "image of",
    "photo of",
    "generate an image of",
    "create a picture of",
    "make a video of",
)

GENERIC_BUZZWORDS = {
    "4k": "specify optics and sensor detail (e.g., ARRI Alexa 35, 35mm prime, fine film grain)",
    "8k": "specify micro-surface texture instead of generic resolution tag",
    "hq": "specify lens sharpness, f-stop, and material detail",
    "high quality": "specify lighting ratio, lens optics, and surface texture",
    "masterpiece": "describe concrete composition, depth, and lighting motivation",
    "warm light": "specify Kelvin temperature and modifier (e.g., 2700K tungsten through 36in octabox)",
    "soft fabric": "specify exact weave/material (e.g., crushed velvet, brushed wool, raw linen)",
    "wooden": "specify wood grain/finish (e.g., weathered oak grain, oiled walnut planks)",
    "cinematic lighting": "specify Key/Fill/Rim setup, contrast ratio (e.g., 3:1 Rembrandt), and Kelvin",
}

DEFAULT_NEGATIVE = (
    "blurry, distorted anatomy, extra fingers, plastic waxy skin, watermark, text overlay, "
    "flat shadowless lighting, over-saturated HDR halo, AI morphing artifacts"
)

PLATFORM_SPECS: dict[str, dict[str, Any]] = {
    "veo": {
        "name": "Veo 3.1",
        "kind": "video",
        "max_tokens": 500,
        "supports_audio": True,
        "supports_dialogue": True,
        "strengths": ["photorealism", "native_audio", "dialogue", "physics_motion"],
        "rules": [
            "Write natural cinematic prose; avoid --flags or negative-prompt syntax.",
            "Include ambient soundscape, dialogue cues, and time-based progression.",
            "Describe camera motion and dynamic lighting transitions explicitly.",
        ],
    },
    "runway": {
        "name": "Runway Gen-4.5",
        "kind": "video",
        "max_tokens": 400,
        "supports_audio": False,
        "supports_dialogue": False,
        "strengths": ["camera_control", "motion_consistency", "style_lock"],
        "rules": [
            "Keep total prompt under 400 tokens.",
            "Lead with explicit camera directive: camera: [motion].",
            "Focus on single clear subject action and lighting mood.",
        ],
    },
    "midjourney": {
        "name": "Midjourney V7",
        "kind": "image",
        "max_tokens": 350,
        "supports_audio": False,
        "supports_dialogue": False,
        "strengths": ["artistic_still", "lighting_craft", "style_reference", "texture"],
        "rules": [
            "Lead with strongest visual subject in the first 5 words.",
            "Append --ar, --style raw, --stylize, and optional --sref / --cw parameters.",
            "Use --no for negative exclusions.",
        ],
    },
    "kling": {
        "name": "Kling 3.0",
        "kind": "video",
        "max_tokens": 420,
        "supports_audio": True,
        "supports_dialogue": True,
        "strengths": ["keyframe_transition", "facial_emotion", "lip_sync", "start_to_end"],
        "rules": [
            "Define Start Frame -> Motion Arc -> End Frame explicitly.",
            "Specify facial emotion beats and timing (5s or 10s clip).",
        ],
    },
    "sora": {
        "name": "Sora 2",
        "kind": "video",
        "max_tokens": 500,
        "supports_audio": True,
        "supports_dialogue": False,
        "strengths": ["narrative_scene", "physics_simulation", "world_atmosphere"],
        "rules": [
            "Describe physical cause-and-effect and continuous environmental motion.",
            "Use narrative shot progression rather than keyword lists.",
        ],
    },
    "flux": {
        "name": "Flux Pro",
        "kind": "image",
        "max_tokens": 380,
        "supports_audio": False,
        "supports_dialogue": False,
        "strengths": ["text_in_image", "photorealistic_still", "crisp_typography"],
        "rules": [
            "Enclose exact on-image text in double quotes.",
            "Use crisp concrete visual descriptors without --flags.",
        ],
    },
    "grok": {
        "name": "Grok Video / Image",
        "kind": "video",
        "max_tokens": 450,
        "supports_audio": False,
        "supports_dialogue": False,
        "strengths": ["micro_detail", "skin_texture", "7_frame_consistency"],
        "rules": [
            "Specify micron skin texture, eye catchlights, and exact lens mm.",
            "Lock identity anchors across sequential frames (TAO micro-consistency).",
        ],
    },
    "nanobanana": {
        "name": "NanoBanana DesignLab",
        "kind": "image",
        "max_tokens": 400,
        "supports_audio": False,
        "supports_dialogue": False,
        "strengths": ["cross_view", "sketch_to_render", "style_transfer", "architectural_edit"],
        "rules": [
            "Declare explicit transformation mode (cross_view, sketch_to_render, style_transfer, markup_edit, plan_to_3d, material_moodboard).",
            "Keep identity/geometry constraints explicit when transforming views.",
        ],
    },
}

NANOBANANA_MODES = {
    "cross_view": "Generate consistent {target_view} view preserving exact subject proportions, colors, and material details",
    "sketch_to_render": "Transform architectural/concept sketch into photorealistic render preserving all structural lines",
    "style_transfer": "Re-render scene in {target_style} style while preserving composition, pose, and subject identity",
    "markup_edit": "Apply precise localized edit per markup instructions without altering surrounding lighting or geometry",
    "plan_to_3d": "Convert 2D floor/elevation plan into isometric 3D cutaway render with physically accurate materials",
    "material_moodboard": "Extract tactile material moodboard swatches with surface grain, weave, and color hex references",
}

HOOK_PATTERNS = {
    "pattern_interrupt": {
        "name": "Pattern Interrupt",
        "name_ar": "كسر النمط",
        "mechanism": "Visual or verbal surprise in the first 1.2s that breaks scroll autopilot.",
        "template_ar": "توقف لحظة! {twist} — والسبب الحقيقي في {subject} غير اللي تتوقعه.",
        "visual_cue": "Hard cut on extreme close-up or unexpected motion reversal at 0.0s-1.2s.",
    },
    "zeigarnik_loop": {
        "name": "Zeigarnik Open Loop",
        "name_ar": "حلقة زيجارنيك المفتوحة",
        "mechanism": "Opens an unfinished tension question that the brain wants closed before scrolling.",
        "template_ar": "في تفصيلة واحدة في {subject} لو فاتتك في أول 3 ثواني، المشهد كله بيتغير...",
        "visual_cue": "Start mid-action right before the reveal; hold payoff until final beat.",
    },
    "curiosity_gap": {
        "name": "Curiosity Gap",
        "name_ar": "فجوة الفضول",
        "mechanism": "Creates a crisp gap between what the viewer knows and a concrete secret/result.",
        "template_ar": "ليه {subject} بيطلع بالشكل ده رغم إن 90% بيعملوه غلط؟",
        "visual_cue": "Split-frame before/after or rapid visual contrast on beat 1.",
    },
    "contrast_reveal": {
        "name": "Contrast Reveal",
        "name_ar": "كشف التباين",
        "mechanism": "Juxtaposes expectation vs. reality immediately with high visual contrast.",
        "template_ar": "الفرق بين النتيجة العادية والنتيجة السينمائية في {subject} بيبدأ من حركة واحدة.",
        "visual_cue": "Cold muted frame snapping into graded high-contrast hero shot at 1.5s.",
    },
}


def _clean_str(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _estimate_tokens(text: str) -> int:
    return len(re.findall(r"\S+", text))


def _strip_weak_opener(text: str) -> tuple[str, list[str]]:
    notes: list[str] = []
    lowered = text.lower().strip()
    for opener in WEAK_OPENERS:
        if lowered.startswith(opener):
            text = text[len(opener):].lstrip(" ,:-")
            notes.append(f"Removed weak opener '{opener}' to preserve 60% weight on the first 5 words.")
            break
    return text, notes


def _lint_buzzwords(text: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    lowered = text.lower()
    for term, fix in GENERIC_BUZZWORDS.items():
        if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", lowered):
            findings.append({"term": term, "fix": fix})
    return findings


def _score_prompt(assembled: str, layers: dict[str, str], negative: str) -> dict[str, Any]:
    lowered = assembled.lower()
    checks = {
        "optics_and_lens": bool(re.search(r"\b(\d{2,3}mm|f/\d(?:\.\d)?|arri|hasselblad|anamorphic|35mm|50mm|85mm)\b", lowered)),
        "lighting_physics": bool(re.search(r"\b(\d{4}k|kelvin|rembrandt|butterfly|chiaroscuro|octabox|rim light|key light|3:1|4:1)\b", lowered)),
        "material_texture": bool(re.search(r"\b(velvet|linen|wool|silk|leather|oak|marble|pores|grain|weathered|brushed|matte|denim)\b", lowered)),
        "atmosphere_particles": bool(re.search(r"\b(dust motes|mist|fog|rain|haze|tyndall|volumetric|steam|embers|bokeh)\b", lowered)),
        "composition_framing": bool(re.search(r"\b(rule of thirds|golden ratio|close-up|wide shot|low angle|high angle|dolly|tracking|silhouette|contrapposto)\b", lowered)),
        "color_grading": bool(re.search(r"(#[0-9a-f]{6}|\bteal\b|\bamber\b|\bpalette\b|\bgrade\b|\bbleach bypass\b|\bmonochrome\b)", lowered)),
        "negative_guard": bool(negative.strip()),
    }
    filled_layers = sum(1 for v in layers.values() if v)
    raw_score = 2.0 + sum(1.0 for ok in checks.values() if ok) + min(1.0, filled_layers / 7.0)
    score = round(min(10.0, raw_score), 1)
    improvements = [
        f"Add concrete {key.replace('_', ' ')} details."
        for key, ok in checks.items()
        if not ok
    ]
    return {"score_out_of_10": score, "checks": checks, "improvements": improvements}


def golden_formula(payload: dict[str, Any]) -> dict[str, Any]:
    """Assemble and audit a 7/10-layer Golden Formula prompt with Iron Rules and JSON/Grid outputs."""
    subject = _clean_str(payload.get("subject"))
    if not subject:
        raise ValueError("subject is required")

    subject, opener_notes = _strip_weak_opener(subject)
    layers = {
        "1_establishing": _clean_str(payload.get("establishing") or payload.get("environment")),
        "2_subject_action": subject,
        "3_wardrobe_props": _clean_str(payload.get("wardrobe") or payload.get("props")),
        "4_camera_optics": _clean_str(payload.get("camera") or "ARRI Alexa 35, 50mm prime lens at f/2.0, rule of thirds framing"),
        "5_lighting_physics": _clean_str(payload.get("lighting") or "Rembrandt 3:1 key light at 3200K through 36in octabox with subtle cool 5600K rim light"),
        "6_color_grade": _clean_str(payload.get("color_grade") or "cinematic warm-amber and deep-teal palette with rich shadow roll-off"),
        "7_motion_sound": _clean_str(payload.get("motion") or payload.get("soundscape")),
        "8_medium_style": _clean_str(payload.get("style")),
        "9_vfx_atmosphere": _clean_str(payload.get("atmosphere") or payload.get("vfx")),
        "10_entity_anchors": ", ".join(_clean_str(x) for x in (payload.get("entity_codes") or []) if _clean_str(x)),
    }

    ordered_parts = [
        layers["2_subject_action"],
        layers["3_wardrobe_props"],
        layers["1_establishing"],
        layers["4_camera_optics"],
        layers["5_lighting_physics"],
        layers["6_color_grade"],
        layers["9_vfx_atmosphere"],
        layers["7_motion_sound"],
        layers["8_medium_style"],
    ]
    assembled = ". ".join(p.rstrip(".") for p in ordered_parts if p) + "."
    if layers["10_entity_anchors"]:
        assembled += f" [Anchors: {layers['10_entity_anchors']}]"

    negative = _clean_str(payload.get("negative_prompt")) or DEFAULT_NEGATIVE
    buzzwords = _lint_buzzwords(assembled)
    audit = _score_prompt(assembled, layers, negative)

    # 2x2 multi-shot grid specification
    grid_2x2 = {
        "layout": "2x2 seamless multi-shot contact grid with locked subject identity",
        "panels": [
            {"panel": "top_left", "shot": "Wide Establishing", "focus": layers["1_establishing"] or subject},
            {"panel": "top_right", "shot": "Medium Action", "focus": layers["2_subject_action"]},
            {"panel": "bottom_left", "shot": "Close-Up Emotion (FACS)", "focus": f"Close-up expression of {subject}"},
            {"panel": "bottom_right", "shot": "Detail / Prop Insert", "focus": layers["3_wardrobe_props"] or "Signature prop & texture detail"},
        ],
    }

    return {
        "master_prompt": assembled,
        "negative_prompt": negative,
        "layers": layers,
        "json_prompt": {
            "subject": layers["2_subject_action"],
            "environment": layers["1_establishing"],
            "wardrobe_props": layers["3_wardrobe_props"],
            "camera": layers["4_camera_optics"],
            "lighting": layers["5_lighting_physics"],
            "color_grade": layers["6_color_grade"],
            "motion_sound": layers["7_motion_sound"],
            "atmosphere": layers["9_vfx_atmosphere"],
            "anchors": payload.get("entity_codes") or [],
            "negative": negative,
        },
        "multi_shot_2x2": grid_2x2,
        "iron_rules_audit": {
            "first_5_words": " ".join(assembled.split()[:5]),
            "opener_fixes": opener_notes,
            "buzzword_warnings": buzzwords,
            "token_estimate": _estimate_tokens(assembled),
            "passed": len(buzzwords) == 0 and audit["score_out_of_10"] >= 7.0,
        },
        "aesthetic_score": audit,
        "next_suggestions": [
            "Adapt this master prompt across all 8 platforms via prompt.platform_dna.",
            "Apply a signature protocol (conan/potter/pharaoh/action/tao) via direct.creative_protocols.",
            "Lock CHR-/LOC- asset codes and scene continuity via direct.story_dna_protocol.",
        ],
    }


def _adapt_single_platform(
    platform_key: str,
    prompt: str,
    aspect_ratio: str,
    camera_motion: str,
    dialogue: str,
    soundscape: str,
    negative: str,
    duration_s: int,
    nanobanana_mode: str,
    target_view: str,
    target_style: str,
    text_in_image: str,
) -> dict[str, Any]:
    spec = PLATFORM_SPECS[platform_key]
    cleaned, _ = _strip_weak_opener(prompt)
    warnings: list[str] = []

    if platform_key == "veo":
        parts = [cleaned]
        if camera_motion:
            parts.append(f"Camera movement: {camera_motion}.")
        if soundscape:
            parts.append(f"Ambient sound: {soundscape}.")
        if dialogue:
            parts.append(f'Spoken dialogue: "{dialogue}".')
        out = " ".join(parts)
    elif platform_key == "runway":
        cam = camera_motion or "smooth slow dolly-in"
        out = f"camera: [{cam}]. {cleaned}"
        if _estimate_tokens(out) > spec["max_tokens"]:
            warnings.append(f"Prompt exceeds Runway {spec['max_tokens']}-token guideline.")
    elif platform_key == "midjourney":
        out = f"{cleaned} --ar {aspect_ratio} --style raw --stylize 250"
        if negative:
            no_terms = ", ".join(t.strip() for t in negative.split(",")[:5] if t.strip())
            out += f" --no {no_terms}"
    elif platform_key == "kling":
        clip_len = 10 if duration_s >= 8 else 5
        motion = camera_motion or "controlled cinematic push-in"
        out = f"[{clip_len}s Start-to-End] Start Frame: {cleaned} Motion Arc: {motion}. End Frame: sustained emotional hold with crisp facial micro-expression."
        if dialogue:
            out += f' Lip-sync line: "{dialogue}".'
    elif platform_key == "sora":
        motion = camera_motion or "continuous fluid tracking shot"
        out = f"Continuous physical scene ({duration_s}s): {cleaned} Motion & physics: {motion}, natural air currents and realistic weight."
    elif platform_key == "flux":
        out = cleaned
        if text_in_image:
            out += f' Crisp legible typography reading "{text_in_image}".'
    elif platform_key == "grok":
        out = (
            f"[TAO 7-Frame Micro-Consistency] {cleaned} "
            "Micron-level skin pores, natural subsurface scattering, crisp dual eye catchlights, zero facial drift across frames."
        )
    else:  # nanobanana
        mode = nanobanana_mode if nanobanana_mode in NANOBANANA_MODES else "cross_view"
        directive = NANOBANANA_MODES[mode].format(
            target_view=target_view or "3/4 turnaround",
            target_style=target_style or "architectural watercolor",
        )
        out = f"[NanoBanana:{mode}] {directive}. Base specification: {cleaned}"

    tokens = _estimate_tokens(out)
    if tokens > spec["max_tokens"] and not warnings:
        warnings.append(f"Prompt ({tokens} tokens) exceeds recommended {spec['max_tokens']} tokens for {spec['name']}.")

    return {
        "platform": platform_key,
        "name": spec["name"],
        "kind": spec["kind"],
        "prompt": out,
        "token_estimate": tokens,
        "max_tokens": spec["max_tokens"],
        "warnings": warnings,
        "rules": spec["rules"],
    }


def platform_dna(payload: dict[str, Any]) -> dict[str, Any]:
    """Adapt a prompt to one or all 8 AI platforms and optionally recommend the best platform."""
    prompt = _clean_str(payload.get("prompt"))
    if not prompt:
        raise ValueError("prompt is required")

    requested = payload.get("platforms") or ["all"]
    if isinstance(requested, str):
        requested = [requested]
    if "all" in [str(p).lower() for p in requested]:
        targets = list(PLATFORM_SPECS.keys())
    else:
        targets = []
        for p in requested:
            key = str(p).lower().strip()
            if key not in PLATFORM_SPECS:
                raise ValueError(f"unknown platform: {p}. Valid: {', '.join(PLATFORM_SPECS)}")
            targets.append(key)

    aspect_ratio = _clean_str(payload.get("aspect_ratio")) or "9:16"
    camera_motion = _clean_str(payload.get("camera_motion"))
    dialogue = _clean_str(payload.get("dialogue"))
    soundscape = _clean_str(payload.get("soundscape"))
    negative = _clean_str(payload.get("negative_prompt"))
    duration_s = int(payload.get("duration_s") or 6)
    nanobanana_mode = _clean_str(payload.get("nanobanana_mode")) or "cross_view"
    target_view = _clean_str(payload.get("target_view"))
    target_style = _clean_str(payload.get("target_style"))
    text_in_image = _clean_str(payload.get("text_in_image"))

    adapted = {
        key: _adapt_single_platform(
            key, prompt, aspect_ratio, camera_motion, dialogue, soundscape,
            negative, duration_s, nanobanana_mode, target_view, target_style, text_in_image,
        )
        for key in targets
    }

    # Deterministic recommendation based on explicit requirements
    needs_dialogue = bool(dialogue or payload.get("needs_dialogue"))
    needs_text = bool(text_in_image or payload.get("needs_text_in_image"))
    needs_cross_view = bool(payload.get("nanobanana_mode"))
    kind_pref = _clean_str(payload.get("kind")).lower()

    if needs_cross_view:
        recommended = ("nanobanana", "Specialized cross-view / sketch-to-render / design transformation mode requested.")
    elif needs_text and kind_pref != "video":
        recommended = ("flux", "Exact quoted typography rendering inside a still image.")
    elif needs_dialogue:
        recommended = ("veo", "Native audio and spoken dialogue synthesis in cinematic prose.")
    elif camera_motion:
        recommended = ("runway", "Explicit camera directive control under 400 tokens.")
    elif kind_pref == "image":
        recommended = ("midjourney", "High-craft still lighting, textures, and --sref/--cw consistency flags.")
    else:
        recommended = ("veo", "Balanced photorealism, physics, and soundscape support.")

    return {
        "recommended_platform": recommended[0],
        "recommendation_reason": recommended[1],
        "adapted_count": len(adapted),
        "platforms": adapted,
    }


def viral_hook(payload: dict[str, Any]) -> dict[str, Any]:
    """Generate and validate 3-second retention hooks with psychological triggers and visual cues."""
    subject = _clean_str(payload.get("subject") or payload.get("idea"))
    if not subject:
        raise ValueError("subject is required")

    twist = _clean_str(payload.get("twist")) or "المشهد اللي شفته مش هو الحقيقة الكاملة"
    cta = _clean_str(payload.get("cta")) or "احفظ الفيديو ده وجرّب الخطوة الأولى في مشروعك الجاي."
    requested_triggers = payload.get("triggers") or list(HOOK_PATTERNS.keys())
    if isinstance(requested_triggers, str):
        requested_triggers = [requested_triggers]

    hooks = []
    for trig in requested_triggers:
        key = str(trig).lower().strip()
        if key not in HOOK_PATTERNS:
            raise ValueError(f"unknown trigger: {trig}. Valid: {', '.join(HOOK_PATTERNS)}")
        spec = HOOK_PATTERNS[key]
        line = spec["template_ar"].format(subject=subject, twist=twist)
        word_count = len(line.split())
        fits_3s = word_count <= 14
        hooks.append({
            "trigger": key,
            "name": spec["name"],
            "name_ar": spec["name_ar"],
            "mechanism": spec["mechanism"],
            "hook_text": line,
            "word_count": word_count,
            "fits_3s_budget": fits_3s,
            "visual_opening_0_to_3s": spec["visual_cue"],
        })

    return {
        "subject": subject,
        "retention_window_seconds": 3,
        "max_recommended_words_3s": 14,
        "hooks": hooks,
        "cta": cta,
        "thumbnail_blueprint": {
            "focal_subject": subject,
            "max_overlay_words": 4,
            "contrast_rule": "High figure-ground luminance separation with single emotional focal point.",
        },
    }


HANDLERS = {
    "prompt.golden_formula": golden_formula,
    "prompt.platform_dna": platform_dna,
    "prompt.viral_hook": viral_hook,
}

INFO = {
    "prompt.golden_formula": (
        "بناء وتدقيق برومبت الصيغة الذهبية (7-10 طبقات) مع قواعد الحديد وتقييم جمالي /10 وشبكة 2x2 وبرومبت JSON",
        "subject, establishing?, wardrobe?, camera?, lighting?, color_grade?, motion?, style?, atmosphere?, entity_codes[]?, negative_prompt?",
    ),
    "prompt.platform_dna": (
        "تكييف البرومبت لـ 8 منصات ذكاء اصطناعي (Veo, Runway, Midjourney, Kling, Sora, Flux, Grok, NanoBanana) مع فحص التوكنات وترشيح المنصة",
        "prompt, platforms[]?, aspect_ratio?, camera_motion?, dialogue?, soundscape?, duration_s?, nanobanana_mode?, text_in_image?",
    ),
    "prompt.viral_hook": (
        "هندسة خطافات الانتباه لأول 3 ثوانٍ (Pattern Interrupt, Zeigarnik, Curiosity Gap, Contrast) مع فحص ميزانية الكلمات واللقطة الافتتاحية",
        "subject, twist?, triggers[]?, cta?",
    ),
}
