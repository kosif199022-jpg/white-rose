"""Sovereign Studio capabilities natively re-implemented for White Rose.

Includes:
- direct.creative_protocols: 5 evolutionary protocols (Conan, Potter, Pharaoh, Action, TAO)
- direct.story_dna_protocol: 9-step story protocol, CHR/CLT/CRT/LOC/PRP coding, guidance,
  dialogue word-budget gate, continuity audit, and emotion arc map
- think.omni_council: 10-step omni-thinking pipeline & 12-specialist council router
- visual.forensic_deconstruct: 8-point image pixel forensics (Pillow) & video timecode/bbox gate
- think.cinema_arsenal: searchable Cinema AI Director hub/tool catalog & secret-safe DNA backup
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

from PIL import Image, ImageFilter, ImageStat

CREATIVE_PROTOCOLS: dict[str, dict[str, Any]] = {
    "conan": {
        "code": "FORENSIC_CONAN_GATE",
        "name_ar": "بوابة كونان الجنائية",
        "keywords": ("غموض", "جريمة", "تحقيق", "لغز", "mystery", "detective", "noir", "clue", "forensic"),
        "lighting": "Neo-Noir hard key 4500K with venetian shadow slashes and 6:1 contrast ratio",
        "camera": "50mm prime at eye level with deliberate push-in on visual evidence",
        "palette": ["#141824", "#2B3A4A", "#C89B3C", "#8C2D2D", "#DCE3EC"],
        "rules": [
            "Plant at least one visible foreground/background forensic clue before the reveal.",
            "Keep timeline timestamps, shadows, and character motives logically consistent.",
            "Preserve a logical thread of hope even at peak tension.",
        ],
    },
    "potter": {
        "code": "ATMOSPHERIC_POTTER_CORE",
        "name_ar": "نواة الأجواء السحرية الدافئة",
        "keywords": ("سحر", "ديزني", "شتاء", "شموع", "magic", "fantasy", "cozy", "autumn", "candle", "enchanted"),
        "lighting": "Warm 2700K amber practical candlelight with soft 3:1 fill and volumetric dust motes",
        "camera": "35mm Cooke-style warm prime at f/2.0 with creamy bokeh and gentle floating dolly",
        "palette": ["#2B1B12", "#8A4B1C", "#E3A857", "#3D5A45", "#F5E6C8"],
        "rules": [
            "Anchor warmth at 2700K amber practicals contrasted against cool twilight shadows.",
            "Specify tactile wool, crushed velvet, carved stone, and floating airborne dust particles.",
            "Use subsurface scattering on glowing magical or candlelit materials.",
        ],
    },
    "pharaoh": {
        "code": "EPIC_PHARAOH_LAYOUT",
        "name_ar": "تكوين الملحمة الفرعونية",
        "keywords": ("فرعوني", "هرم", "معبد", "ملحمي", "تاريخي", "pharaoh", "pyramid", "temple", "epic", "monumental"),
        "lighting": "Low-angle golden-hour 3400K Tyndall sunbeams piercing colossal stone pillars",
        "camera": "14mm-24mm wide anamorphic low angle looking up to emphasize monumental human scale",
        "palette": ["#1E1A16", "#A67C37", "#E6B84C", "#1F6F78", "#D9C39E"],
        "rules": [
            "Place human figure small against colossal architectural columns/statues for scale.",
            "Balance sandstone/gold warm tones with turquoise/lapis mineral accents.",
            "Include airborne desert dust catching directional sun shafts.",
        ],
    },
    "action": {
        "code": "ACTION_WILLY_SURVIVAL",
        "name_ar": "بروتوكول الأكشن والفيزياء الحركية",
        "keywords": ("أكشن", "مطاردة", "انفجار", "قتال", "action", "chase", "fight", "physics", "stunt", "impact"),
        "lighting": "High-contrast 5200K directional rim light separating moving silhouettes from debris",
        "camera": "28mm handheld tracking at 120fps slow-motion apex on impact with shutter crispness",
        "palette": ["#12151C", "#3A4454", "#E85D2A", "#F2A649", "#9FB3C8"],
        "rules": [
            "State explicit force vectors, projectile/jump arc, and impact deformation.",
            "Use slow-motion breakpoint strictly at the apex of contact or collision.",
            "Couple cloth, hair, sparks, and dust trajectories to wind and momentum.",
        ],
    },
    "tao": {
        "code": "TAO_GROK_PROMPTING",
        "name_ar": "بروتوكول التناسق الدقيق لـ 7 إطارات",
        "keywords": ("تناسق", "بورتريه", "جروك", "واقعية", "grok", "portrait", "micro", "skin", "7-frame", "tao"),
        "lighting": "Soft 36in octabox Rembrandt 4200K key with clean dual corneal catchlights",
        "camera": "85mm f/1.4 prime at eye level with shallow focus on iris and micro-skin texture",
        "palette": ["#1E1B18", "#5C4738", "#D4A88C", "#2E4052", "#EFE6DC"],
        "rules": [
            "Lock identity across 7 sequential temporal keyframes with zero facial morphing.",
            "Specify micron skin pores, natural subsurface scattering, and FACS expression units.",
            "Keep lens focal length and eye-level horizon constant across consecutive beats.",
        ],
    },
}

OMNI_STEPS = [
    ("PERCEIVE", "استيعاب النية والمرفقات والقيود الصريحة"),
    ("RECALL", "استدعاء ذاكرة المشروع والأكواد المرجعية المعتمدة"),
    ("DECONSTRUCT", "تفكيك الطلب إلى قصة وكاميرا وإضاءة وصوت ومونتاج"),
    ("CROSS_REFERENCE", "مطابقة قواعد الكتب المحلية والبروتوكولات الخمسة"),
    ("STRATEGIZE", "اختيار الوكلاء المتخصصين ومسار القدرات المتوافقة"),
    ("SYNTHESIZE", "توليف البنية السردية والبرومبت ذي الطبقات السبع"),
    ("EVALUATE", "فحص القواعد الحديدية وتناسق الكيانات وميزانية الحوار"),
    ("REFINE", "ترقية الكلمات العامة إلى مواصفات عدسة وكلفن وخامة"),
    ("OPTIMIZE", "تكييف المخرج للمنصة المستهدفة ونسبة الأبعاد"),
    ("PRESENT", "تقديم مخرج منظم قابل للتنفيذ مع الخطوات التالية"),
]

SOVEREIGN_COUNCIL = [
    {"id": "director", "role_ar": "المخرج السينمائي", "focus": "Emotional arc, pacing, shot rhythm", "capabilities": ["direct.shot_plan", "direct.creative_protocols"]},
    {"id": "cinematographer", "role_ar": "مدير التصوير (DP)", "focus": "Lens mm, f-stop, camera movement, aspect ratio", "capabilities": ["direct.camera_moves", "direct.camera_motion"]},
    {"id": "lighting_engineer", "role_ar": "مهندس الإضاءة", "focus": "Key/Fill/Rim ratios, Kelvin temperature, modifiers", "capabilities": ["prompt.golden_formula", "look.grade"]},
    {"id": "story_architect", "role_ar": "مهندس السرد والقصة", "focus": "3-Act structure, Want vs Need, CHR/LOC bible", "capabilities": ["direct.story_dna_protocol", "direct.project_bible"]},
    {"id": "forensic_analyst", "role_ar": "المحلل الجنائي البصري", "focus": "Pixel audit, shadow logic, bbox & timecode breakdown", "capabilities": ["visual.forensic_deconstruct", "visual.shot_analysis"]},
    {"id": "colorist", "role_ar": "خبير الألوان والتدريج", "focus": "Hex palettes, color harmony, WCAG contrast, LUT", "capabilities": ["look.palette_lab", "look.palette_gate"]},
    {"id": "action_coordinator", "role_ar": "منسق الأكشن والفيزياء", "focus": "Force vectors, slow-mo breakpoints, collisions", "capabilities": ["physics.collision", "direct.creative_protocols"]},
    {"id": "sound_designer", "role_ar": "مصمم الصوت والموسيقى", "focus": "SFX cues, BPM/key score, dialogue ducking, LUFS", "capabilities": ["direct.reel_assemble", "audio.beat_map"]},
    {"id": "performance_coach", "role_ar": "مدرب التمثيل والوضعيات", "focus": "FACS facial units, Contrapposto, Egyptian/Arabic dialogue", "capabilities": ["direct.character_build", "direct.story_dna_protocol"]},
    {"id": "prompt_engineer", "role_ar": "مهندس البرومبتات", "focus": "Golden Formula 7-10 layers & 8-platform DNA adaptation", "capabilities": ["prompt.golden_formula", "prompt.platform_dna"]},
    {"id": "viral_strategist", "role_ar": "استراتيجي الانتشار", "focus": "3s hooks, Zeigarnik open loops, CTA & thumbnails", "capabilities": ["prompt.viral_hook", "prompt.promo_post"]},
    {"id": "continuity_guard", "role_ar": "حارس الاتساق الكوني", "focus": "Entity code locks, orphan detection, word-budget gate", "capabilities": ["direct.story_dna_protocol", "direct.project_truth"]},
]

CREATIVE_ARCHETYPES = [
    {"id": "cinemander", "name_ar": "سينماندر", "specialty": "Directing & 7-Layer Golden Formula", "capability": "prompt.golden_formula"},
    {"id": "narravox", "name_ar": "نارافوكس", "specialty": "Storytelling & 3-Act Structure", "capability": "direct.story_dna_protocol"},
    {"id": "luxion", "name_ar": "لوكسيون", "specialty": "Lighting Ratios & Kelvin Engineering", "capability": "prompt.golden_formula"},
    {"id": "chromagic", "name_ar": "كروماجيك", "specialty": "Color Alchemy & LUT Grading", "capability": "look.palette_lab"},
    {"id": "lensaur", "name_ar": "لينزور", "specialty": "Prime/Anamorphic Optics & Framing", "capability": "direct.camera_moves"},
    {"id": "phantazor", "name_ar": "فانتازور", "specialty": "Atmospheric Fantasy Worlds (2700K)", "capability": "direct.creative_protocols"},
    {"id": "mystrix", "name_ar": "ميستريكس", "specialty": "Visual Forensics & Deductive Clues", "capability": "visual.forensic_deconstruct"},
    {"id": "psychomaster", "name_ar": "سايكوماستر", "specialty": "FACS Expressions & Contrapposto Posing", "capability": "direct.character_build"},
    {"id": "architektor", "name_ar": "أركيتكتور", "specialty": "Cross-View & Architectural DesignLab", "capability": "prompt.platform_dna"},
    {"id": "sonara", "name_ar": "سونارا", "specialty": "Soundscape, BPM & Dialogue Timing", "capability": "direct.reel_assemble"},
    {"id": "dragonium", "name_ar": "دراجونيوم", "specialty": "Omni-Council Meta-Reasoning", "capability": "think.omni_council"},
]

CINEMA_ARSENAL_HUBS: list[dict[str, Any]] = [
    {
        "hub_id": "dragon-core",
        "name_ar": "الجوهرة الذهبية والزرقاء — العقل المدبر",
        "tools": [
            {"id": "golden-jewel-agent", "label_ar": "الجوهرة الذهبية — العقل المدبر", "white_rose_cap": "think.omni_council"},
            {"id": "bj-master", "label_ar": "الجوهرة الزرقاء — النواة السيادية", "white_rose_cap": "think.omni_council"},
            {"id": "bj-visual-iq", "label_ar": "الذكاء البصري الخارق", "white_rose_cap": "visual.forensic_deconstruct"},
            {"id": "bj-self-refine", "label_ar": "التحسين الذاتي المتكرر (3 جولات)", "white_rose_cap": "prompt.iterative_refine"},
            {"id": "bj-agents", "label_ar": "مجلس الخبراء والوكلاء", "white_rose_cap": "think.omni_council"},
            {"id": "bj-knowledge", "label_ar": "قاعدة المعرفة التفاعلية", "white_rose_cap": "think.book_rules"},
            {"id": "bj-physics", "label_ar": "حاسبة فيزياء الأكشن والانسياب البطيء", "white_rose_cap": "motion.action_physics"},
            {"id": "bj-emotion-map", "label_ar": "خريطة المشاعر الدرامية", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "bj-consistency", "label_ar": "مرساة اتساق الشخصيات وتغيّر العمر", "white_rose_cap": "direct.consistency_anchor"},
        ],
    },
    {
        "hub_id": "prompt-gate",
        "name_ar": "بوابة هندسة البرومبتات",
        "tools": [
            {"id": "golden-formula-builder", "label_ar": "باني الصيغة الذهبية 7-10 طبقات", "white_rose_cap": "prompt.golden_formula"},
            {"id": "prompt-sidekick", "label_ar": "مساعد البرومبت الذكي (JSON + 2x2)", "white_rose_cap": "prompt.golden_formula"},
            {"id": "platform-adapter", "label_ar": "تكييف المنصات الـ 8", "white_rose_cap": "prompt.platform_dna"},
            {"id": "nanobanana-studio", "label_ar": "استوديو NanoBanana DesignLab", "white_rose_cap": "prompt.platform_dna"},
            {"id": "prompt-templates", "label_ar": "كتالوج قوالب البرومبت", "white_rose_cap": "prompt.template_catalog"},
        ],
    },
    {
        "hub_id": "story-protocol",
        "name_ar": "بروتوكول القصة والسيناريو",
        "tools": [
            {"id": "story-foundation", "label_ar": "تأسيس القصة (3 فصول)", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "script-doctor-pro", "label_ar": "طبيب السيناريو المحترف", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "dialogue-gen", "label_ar": "مولد ومراجع الحوار الدرامي", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "novel-to-scenes", "label_ar": "تحويل الرواية إلى مشاهد", "white_rose_cap": "direct.film_plan"},
            {"id": "storyboard-core", "label_ar": "ستوري بورد تفصيلي", "white_rose_cap": "direct.storyboard_core"},
            {"id": "continuity-guard", "label_ar": "حارس الاستمرارية والأكواد", "white_rose_cap": "direct.story_dna_protocol"},
        ],
    },
    {
        "hub_id": "characters-worlds",
        "name_ar": "معمل الشخصيات وبناء العوالم",
        "tools": [
            {"id": "character360", "label_ar": "بطاقة شخصية 360° + FACS", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "wardrobe-director", "label_ar": "مخرج الأزياء والخامات (CLT)", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "creature-design", "label_ar": "تصميم المخلوقات (CRT)", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "world-builder", "label_ar": "مهندس العوالم والمواقع (LOC)", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "prop-genesis-lab", "label_ar": "مختبر الدعائم والأسلحة (PRP)", "white_rose_cap": "direct.story_dna_protocol"},
            {"id": "posing-master", "label_ar": "سيد الوضعيات والتشريح", "white_rose_cap": "direct.character_build"},
        ],
    },
    {
        "hub_id": "cinema-photo-color",
        "name_ar": "أكاديمية التصوير والإضاءة والألوان",
        "tools": [
            {"id": "lighting-oracle", "label_ar": "أوراكل الإضاءة (Rembrandt/Kelvin)", "white_rose_cap": "prompt.golden_formula"},
            {"id": "lens-guide", "label_ar": "دليل العدسات وحركة الكاميرا", "white_rose_cap": "direct.camera_moves"},
            {"id": "color-palette-lab", "label_ar": "مختبر لوحة الألوان وWCAG", "white_rose_cap": "look.palette_lab"},
            {"id": "color-grading-lab", "label_ar": "معمل تدريج الألوان وLUT", "white_rose_cap": "look.grade"},
            {"id": "composition-rules", "label_ar": "قواعد التكوين والثلث الذهبي", "white_rose_cap": "visual.shot_analysis"},
        ],
    },
    {
        "hub_id": "forensics-analysis",
        "name_ar": "التحليل الجنائي البصري والفيديو",
        "tools": [
            {"id": "visual-forensic-analyst", "label_ar": "المحلل الجنائي البصري (8 نقاط)", "white_rose_cap": "visual.forensic_deconstruct"},
            {"id": "video-analysis", "label_ar": "محلل الفيديو وإطارات الإلهام", "white_rose_cap": "visual.forensic_deconstruct"},
            {"id": "conan-plot-scanner", "label_ar": "فاحص الثغرات الدرامية (كونان)", "white_rose_cap": "direct.creative_protocols"},
            {"id": "cadence-temporal-qa", "label_ar": "فحص إيقاع الفيديو والقطعات", "white_rose_cap": "visual.video_analysis"},
        ],
    },
    {
        "hub_id": "marketing-viral",
        "name_ar": "استوديو الانتشار والتسويق",
        "tools": [
            {"id": "viral-hook-architect", "label_ar": "مهندس خطافات أول 3 ثوانٍ", "white_rose_cap": "prompt.viral_hook"},
            {"id": "promo-post-writer", "label_ar": "كاتب منشورات البرومو", "white_rose_cap": "prompt.promo_post"},
            {"id": "thumbnail-blueprint", "label_ar": "مخطط الصور المصغرة", "white_rose_cap": "prompt.viral_hook"},
            {"id": "reel-assembler", "label_ar": "مجمّع الريل المتكامل", "white_rose_cap": "direct.reel_assemble"},
        ],
    },
    {
        "hub_id": "protocols-backup",
        "name_ar": "البروتوكولات الخمسة وخزنة DNA",
        "tools": [
            {"id": "creative-protocols-5", "label_ar": "البروتوكولات التطورية الخمسة", "white_rose_cap": "direct.creative_protocols"},
            {"id": "grok-tao-7", "label_ar": "جروك-7 بالتناسق الدقيق (TAO)", "white_rose_cap": "direct.creative_protocols"},
            {"id": "disney-potter-core", "label_ar": "أجواء السحر الدافئ (2700K)", "white_rose_cap": "direct.creative_protocols"},
            {"id": "sovereign-dna-vault", "label_ar": "خزنة البيانات السيادية (Backup/Verify)", "white_rose_cap": "think.cinema_arsenal"},
            {"id": "sovereign-pipeline-oneshot", "label_ar": "خط الإنتاج السيادي الشامل بضغطة واحدة", "white_rose_cap": "direct.sovereign_pipeline"},
            {"id": "brand-identity-wcag", "label_ar": "مهندس الهوية البصرية وتباين WCAG", "white_rose_cap": "look.brand_identity"},
            {"id": "veo-long-extend", "label_ar": "مخطط التمديد السلس للأفلام الطويلة (Veo Extend)", "white_rose_cap": "direct.veo_extend"},
        ],
    },
]

SECRET_KEY_PATTERNS = (
    re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"sk-[0-9A-Za-z]{20,}"),
    re.compile(r"ghp_[0-9A-Za-z]{20,}"),
    re.compile(r"(?i)(api[_-]?key|secret|token|password)\s*[:=]\s*['\"]?[^\s'\",}]+"),
)


def _clean_str(v: Any) -> str:
    return str(v).strip() if v is not None else ""


def _word_limit_for_duration(seconds: float) -> int:
    if seconds <= 3.0:
        return 5
    if seconds <= 6.0:
        return 12
    if seconds <= 10.0:
        return 25
    return 40


def creative_protocols(payload: dict[str, Any]) -> dict[str, Any]:
    """Apply one, multiple, or auto-detected evolutionary creative protocols to a brief."""
    brief = _clean_str(payload.get("brief") or payload.get("scene"))
    if not brief:
        raise ValueError("brief is required")

    requested = payload.get("protocols")
    if isinstance(requested, str):
        requested = [requested]

    if requested:
        chosen_keys = []
        for item in requested:
            k = str(item).lower().strip()
            if k not in CREATIVE_PROTOCOLS:
                raise ValueError(f"unknown protocol: {item}. Valid: {', '.join(CREATIVE_PROTOCOLS)}")
            if k not in chosen_keys:
                chosen_keys.append(k)
        selection_mode = "explicit"
    else:
        lowered = brief.lower()
        chosen_keys = [
            k for k, spec in CREATIVE_PROTOCOLS.items()
            if any(kw in lowered for kw in spec["keywords"])
        ]
        if not chosen_keys:
            chosen_keys = ["tao"]
        selection_mode = "auto_detected"

    applied = []
    combined_rules: list[str] = []
    merged_palette: list[str] = []
    for key in chosen_keys:
        spec = CREATIVE_PROTOCOLS[key]
        applied.append({
            "id": key,
            "code": spec["code"],
            "name_ar": spec["name_ar"],
            "lighting": spec["lighting"],
            "camera": spec["camera"],
            "palette": spec["palette"],
            "rules": spec["rules"],
        })
        combined_rules.extend(spec["rules"])
        for hx in spec["palette"]:
            if hx not in merged_palette:
                merged_palette.append(hx)

    primary = CREATIVE_PROTOCOLS[chosen_keys[0]]
    return {
        "brief": brief,
        "selection_mode": selection_mode,
        "active_protocols": chosen_keys,
        "protocols": applied,
        "directive_bundle": {
            "primary_lighting": primary["lighting"],
            "primary_camera": primary["camera"],
            "palette": merged_palette[:6],
            "qa_rules": combined_rules,
        },
    }


def story_dna_protocol(payload: dict[str, Any]) -> dict[str, Any]:
    """Build 9-step Master Story DNA with CHR/CLT/CRT/LOC/PRP codes, guidance, and continuity audit."""
    title = _clean_str(payload.get("title")) or "مشروع سينمائي جديد"
    logline = _clean_str(payload.get("logline") or payload.get("idea"))
    if not logline:
        raise ValueError("logline or idea is required")

    dialect = _clean_str(payload.get("dialect")) or "العربية المصرية السينمائية"
    raw_chars = payload.get("characters") or []
    raw_locs = payload.get("locations") or []
    raw_clothes = payload.get("wardrobes") or []
    raw_creatures = payload.get("creatures") or []
    raw_props = payload.get("props") or []
    raw_scenes = payload.get("scenes") or []

    def _build_entities(items: list[Any], prefix: str, prompt_builder) -> list[dict[str, Any]]:
        out = []
        for idx, item in enumerate(items, start=1):
            if isinstance(item, str):
                name, desc = item.strip(), item.strip()
                explicit_code = ""
            elif isinstance(item, dict):
                name = _clean_str(item.get("name")) or f"{prefix}-{idx:03d}"
                desc = _clean_str(item.get("description") or item.get("brief") or name)
                explicit_code = _clean_str(item.get("code"))
            else:
                raise ValueError(f"invalid entity entry in {prefix}")
            code = explicit_code or f"{prefix}-{idx:03d}"
            out.append({
                "code": code,
                "name": name,
                "description": desc,
                "reference_prompt": prompt_builder(name, code, desc),
            })
        return out

    characters = _build_entities(
        raw_chars,
        "CHR",
        lambda n, c, d: (
            f"Character turnaround reference sheet for {n} ({c}): 4 vertical columns "
            f"(Front, Left Profile, Right Profile, Back View) with matching close-up FACS expressions beneath. "
            f"Details: {d}. Neutral studio 5600K lighting, 85mm lens. Label '{n} | {c}' at top margin."
        ),
    )
    wardrobes = _build_entities(
        raw_clothes,
        "CLT",
        lambda n, c, d: f"Wardrobe turnaround sheet for {n} ({c}): Front/Side/Back views showing exact fabric weave and drape: {d}.",
    )
    creatures = _build_entities(
        raw_creatures,
        "CRT",
        lambda n, c, d: f"Creature anatomy sheet for {n} ({c}): 4 angles with skeletal landmarks and surface texture: {d}.",
    )
    locations = _build_entities(
        raw_locs,
        "LOC",
        lambda n, c, d: {
            "wide": f"Wide establishing 14mm shot of {n} ({c}): {d}.",
            "medium_plate": f"Hero background plate of {n} ({c}) with shallow depth of field for character placement: {d}.",
            "close_up_texture": f"Macro 85mm architectural texture study of {n} ({c}): {d}.",
        },
    )
    props = _build_entities(
        raw_props,
        "PRP",
        lambda n, c, d: f"Hero prop turntable sheet for {n} ({c}): 4 orthographic angles with material spec and scale: {d}.",
    )

    known_codes = {
        e["code"]
        for group in (characters, wardrobes, creatures, locations, props)
        for e in group
    }

    # Build scene breakdown + Guidance System + Dialogue Word-Budget Gate + Emotion Arc
    scene_plans = []
    continuity_issues: list[dict[str, Any]] = []
    emotion_arc = []

    for idx, sc in enumerate(raw_scenes, start=1):
        if not isinstance(sc, dict):
            raise ValueError("each scene must be an object")
        dur = float(sc.get("duration_s") or 6.0)
        if dur <= 0:
            raise ValueError("scene duration_s must be positive")
        action = _clean_str(sc.get("action") or sc.get("beat"))
        dialogue = _clean_str(sc.get("dialogue"))
        refs = [_clean_str(r) for r in (sc.get("entity_codes") or []) if _clean_str(r)]
        emotion = _clean_str(sc.get("emotion")) or "تأمل وترقب"
        intensity = max(0, min(100, int(sc.get("intensity") if sc.get("intensity") is not None else 60)))

        # Continuity check for undeclared codes
        unknown = [r for r in refs if r not in known_codes]
        if unknown:
            continuity_issues.append({
                "scene": idx,
                "severity": "error",
                "issue": f"Undeclared entity codes referenced: {', '.join(unknown)}",
            })

        # Dialogue word budget check
        word_count = len(dialogue.split()) if dialogue else 0
        word_limit = _word_limit_for_duration(dur)
        dialogue_ok = word_count <= word_limit
        if not dialogue_ok:
            continuity_issues.append({
                "scene": idx,
                "severity": "warning",
                "issue": f"Dialogue has {word_count} words, exceeding {word_limit}-word limit for {dur}s shot.",
            })

        attach_list = ", ".join(refs) if refs else "بطاقة المرجع العام"
        arabic_guidance = (
            f"إرشاد المشهد {idx}: ارفع بطاقات المرجع ({attach_list}) كمدخل مرجعي منفصل دون إدراجها كإطار داخل المشهد، "
            f"واستخدم لهجة الحوار ({dialect}) ضمن مدة {dur:g} ثانية."
        )

        # Map intensity to Kelvin & BPM
        kelvin = 2700 if intensity >= 75 else (4200 if intensity >= 45 else 5600)
        bpm = 65 + int(intensity * 0.75)
        hex_color = "#C84B31" if intensity >= 75 else ("#D4A359" if intensity >= 45 else "#2D4263")

        scene_plans.append({
            "scene_number": idx,
            "duration_s": dur,
            "action": action,
            "entity_codes": refs,
            "dialogue": dialogue,
            "dialogue_budget": {
                "words": word_count,
                "max_words": word_limit,
                "passed": dialogue_ok,
            },
            "arabic_guidance": arabic_guidance,
        })
        emotion_arc.append({
            "scene": idx,
            "emotion": emotion,
            "intensity": intensity,
            "color_hex": hex_color,
            "lighting_kelvin": kelvin,
            "music_bpm": bpm,
        })

    return {
        "project_title": title,
        "logline": logline,
        "dialect": dialect,
        "three_act_blueprint": {
            "act_1_setup": "تأسيس العالم والشخصية والخطاف الدرامي (Want vs Need).",
            "act_2_confrontation": "تصاعد العقبات ونقطة التحول الوسطى والاختبار.",
            "act_3_resolution": "الذروة والحل العاطفي والتوازن الجديد.",
        },
        "entities": {
            "characters": characters,
            "wardrobes": wardrobes,
            "creatures": creatures,
            "locations": locations,
            "props": props,
        },
        "declared_codes": sorted(known_codes),
        "scenes": scene_plans,
        "emotion_arc": emotion_arc,
        "continuity_audit": {
            "passed": not any(i["severity"] == "error" for i in continuity_issues),
            "issue_count": len(continuity_issues),
            "issues": continuity_issues,
        },
    }


def omni_council(payload: dict[str, Any]) -> dict[str, Any]:
    """Run the 10-step Omni-Thinking protocol and route to Sovereign Council specialists."""
    task = _clean_str(payload.get("task") or payload.get("request"))
    if not task:
        raise ValueError("task is required")

    lowered = task.lower()
    selected_specialists = []
    recommended_caps: list[str] = []

    routing_keywords = {
        "director": ("فيلم", "مشهد", "إخراج", "سينما", "film", "scene", "direct"),
        "cinematographer": ("كاميرا", "عدسة", "لقطة", "camera", "lens", "shot", "anamorphic"),
        "lighting_engineer": ("إضاءة", "ضوء", "كلفن", "ظل", "lighting", "kelvin", "rembrandt"),
        "story_architect": ("قصة", "سيناريو", "رواية", "حوار", "story", "script", "novel", "character"),
        "forensic_analyst": ("تحليل", "فحص", "جنائي", "صورة", "فيديو", "analyze", "forensic", "video", "image"),
        "colorist": ("ألوان", "لون", "تدريج", "تباين", "color", "palette", "grade", "lut"),
        "action_coordinator": ("أكشن", "فيزياء", "مطاردة", "انفجار", "action", "physics", "collision"),
        "sound_designer": ("صوت", "موسيقى", "إيقاع", "audio", "sound", "music", "bpm"),
        "performance_coach": ("تمثيل", "وضعية", "تعبير", "شخصية", "pose", "facs", "acting"),
        "prompt_engineer": ("برومبت", "توليد", "منصة", "prompt", "veo", "midjourney", "runway", "grok", "nanobanana"),
        "viral_strategist": ("فيروسي", "انتشار", "خطاف", "ريل", "تيك توك", "viral", "hook", "tiktok", "reel"),
        "continuity_guard": ("اتساق", "تناسق", "استمرارية", "أكواد", "consistency", "continuity", "chr-"),
    }

    for spec in SOVEREIGN_COUNCIL:
        kws = routing_keywords.get(spec["id"], ())
        if any(k in lowered for k in kws):
            selected_specialists.append(spec)
            for cap in spec["capabilities"]:
                if cap not in recommended_caps:
                    recommended_caps.append(cap)

    if not selected_specialists:
        selected_specialists = [SOVEREIGN_COUNCIL[0], SOVEREIGN_COUNCIL[3], SOVEREIGN_COUNCIL[9]]
        recommended_caps = ["prompt.golden_formula", "direct.story_dna_protocol", "direct.creative_protocols"]

    proto_match = creative_protocols({"brief": task})
    matched_archetypes = [
        a for a in CREATIVE_ARCHETYPES
        if a["capability"] in recommended_caps or a["id"] == "dragonium"
    ]

    return {
        "task": task,
        "omni_thinking_trace": [
            {"step": idx, "stage": stage, "description_ar": desc}
            for idx, (stage, desc) in enumerate(OMNI_STEPS, start=1)
        ],
        "active_specialists": selected_specialists,
        "active_archetypes": matched_archetypes,
        "suggested_protocols": proto_match["active_protocols"],
        "recommended_white_rose_capabilities": recommended_caps,
        "execution_mode": "local_deterministic_plan",
    }


def _parse_timecode(tc: str) -> float:
    parts = [p.strip() for p in str(tc).split(":")]
    if len(parts) == 1:
        return float(parts[0])
    if len(parts) == 2:
        return int(parts[0]) * 60.0 + float(parts[1])
    if len(parts) == 3:
        return int(parts[0]) * 3600.0 + int(parts[1]) * 60.0 + float(parts[2])
    raise ValueError(f"invalid timecode: {tc}")


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, int(rgb[0]))),
        max(0, min(255, int(rgb[1]))),
        max(0, min(255, int(rgb[2]))),
    )


def _estimate_kelvin(r: float, g: float, b: float) -> int:
    # Deterministic heuristic mapping R/B warmth ratio to studio Kelvin range 2200K..8000K
    ratio = (r + 1.0) / (b + 1.0)
    if ratio >= 1.45:
        return 2700
    if ratio >= 1.20:
        return 3400
    if ratio >= 0.95:
        return 5200
    if ratio >= 0.80:
        return 6500
    return 7500


def forensic_deconstruct(payload: dict[str, Any]) -> dict[str, Any]:
    """Perform 8-point pixel image forensics (Pillow) and/or video shot/bbox/timecode deconstruction."""
    image_path = _clean_str(payload.get("image_path"))
    duration_s = payload.get("video_duration_s")
    raw_shots = payload.get("shots") or []
    raw_bboxes = payload.get("face_bboxes") or []

    if not image_path and duration_s is None and not raw_shots and not raw_bboxes:
        raise ValueError("provide at least one of: image_path, video_duration_s, shots[], face_bboxes[]")

    result: dict[str, Any] = {"forensic_points": 8}

    if image_path:
        p = Path(image_path)
        if not p.is_file():
            raise ValueError(f"image_path does not exist: {image_path}")
        with Image.open(p) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            stat = ImageStat.Stat(rgb)
            mean_r, mean_g, mean_b = stat.mean
            std_r, std_g, std_b = stat.stddev
            luma = 0.2126 * mean_r + 0.7152 * mean_g + 0.0722 * mean_b
            contrast = (std_r + std_g + std_b) / 3.0
            kelvin = _estimate_kelvin(mean_r, mean_g, mean_b)

            # Dominant 5-color palette via Pillow adaptive quantization
            small = rgb.resize((min(160, w), min(160, h)))
            pal_img = small.quantize(colors=5, method=Image.Quantize.MEDIANCUT).convert("RGB")
            colors = sorted(pal_img.getcolors(maxcolors=256) or [], reverse=True)
            palette_hex = [_rgb_to_hex(c[1]) for c in colors[:5]]

            # Sharpness / micro-texture proxy via FIND_EDGES mean
            edges = rgb.convert("L").filter(ImageFilter.FIND_EDGES)
            edge_energy = round(ImageStat.Stat(edges).mean[0], 2)

            # Rule of thirds luminance balance (center vs outer thirds)
            gray = rgb.convert("L")
            cx0, cx1 = w // 3, (2 * w) // 3
            cy0, cy1 = h // 3, (2 * h) // 3
            center_luma = ImageStat.Stat(gray.crop((cx0, cy0, max(cx0 + 1, cx1), max(cy0 + 1, cy1)))).mean[0]

            result["image_forensics"] = {
                "width": w,
                "height": h,
                "aspect_ratio": round(w / max(1, h), 3),
                "mean_luminance_0_255": round(luma, 2),
                "contrast_stddev": round(contrast, 2),
                "estimated_kelvin": kelvin,
                "dominant_palette_hex": palette_hex,
                "edge_sharpness_energy": edge_energy,
                "center_third_luminance": round(center_luma, 2),
                "lighting_key_assessment": (
                    "Low-Key / High-Contrast" if luma < 85 else ("High-Key" if luma > 175 else "Mid-Key Balanced")
                ),
            }

    if raw_bboxes:
        validated_bboxes = []
        for idx, box in enumerate(raw_bboxes, start=1):
            if not isinstance(box, (list, tuple)) or len(box) != 4:
                raise ValueError(f"face_bboxes[{idx}] must be [ymin, xmin, ymax, xmax]")
            ymin, xmin, ymax, xmax = [int(v) for v in box]
            if not (0 <= ymin < ymax <= 1000 and 0 <= xmin < xmax <= 1000):
                raise ValueError(f"face_bboxes[{idx}] out of 0..1000 bounds or inverted: {box}")
            validated_bboxes.append({
                "index": idx,
                "box_0_1000": [ymin, xmin, ymax, xmax],
                "area_ratio": round(((ymax - ymin) * (xmax - xmin)) / 1_000_000.0, 4),
            })
        result["face_bboxes"] = validated_bboxes

    if duration_s is not None:
        dur = float(duration_s)
        if dur <= 0:
            raise ValueError("video_duration_s must be positive")
        base_marks = [1.0, 5.0, 10.0, 15.0, 20.0]
        sample_times = sorted({round(min(t, max(0.0, dur - 0.1)), 2) for t in base_marks if t <= dur} or {round(dur / 2.0, 2)})
        result["inspiration_sample_timestamps_s"] = sample_times

    if raw_shots:
        parsed_shots = []
        for idx, sh in enumerate(raw_shots, start=1):
            if not isinstance(sh, dict):
                raise ValueError("each shot must be an object")
            start_s = _parse_timecode(sh.get("start", "0:00"))
            end_s = _parse_timecode(sh.get("end", "0:05"))
            if end_s <= start_s:
                raise ValueError(f"shot {idx} end ({end_s}) must be greater than start ({start_s})")
            parsed_shots.append({
                "shot": idx,
                "start_s": round(start_s, 3),
                "end_s": round(end_s, 3),
                "duration_s": round(end_s - start_s, 3),
                "camera": _clean_str(sh.get("camera")) or "unspecified",
                "motion": _clean_str(sh.get("motion")) or "static",
                "notes": _clean_str(sh.get("notes")),
            })
        result["video_shots"] = parsed_shots
        result["total_shot_duration_s"] = round(sum(s["duration_s"] for s in parsed_shots), 3)

    return result


def _redact_secrets(obj: Any, redacted_count: list[int]) -> Any:
    if isinstance(obj, dict):
        cleaned = {}
        for k, v in obj.items():
            if re.search(r"(?i)(api[_-]?key|secret|token|password)", str(k)):
                cleaned[k] = "[REDACTED]"
                redacted_count[0] += 1
            else:
                cleaned[k] = _redact_secrets(v, redacted_count)
        return cleaned
    if isinstance(obj, list):
        return [_redact_secrets(item, redacted_count) for item in obj]
    if isinstance(obj, str):
        text = obj
        for pat in SECRET_KEY_PATTERNS:
            if pat.search(text):
                text = pat.sub("[REDACTED]", text)
                redacted_count[0] += 1
        return text
    return obj


def cinema_arsenal(payload: dict[str, Any]) -> dict[str, Any]:
    """Search the Cinema AI Director studio catalog or export/verify a secret-safe Project DNA vault."""
    mode = _clean_str(payload.get("mode") or "search").lower()

    if mode == "search":
        query = _clean_str(payload.get("query")).lower()
        hub_filter = _clean_str(payload.get("hub_id")).lower()
        matches = []
        for hub in CINEMA_ARSENAL_HUBS:
            if hub_filter and hub["hub_id"] != hub_filter:
                continue
            for tool in hub["tools"]:
                haystack = f"{hub['hub_id']} {hub['name_ar']} {tool['id']} {tool['label_ar']} {tool['white_rose_cap']}".lower()
                if not query or query in haystack:
                    matches.append({
                        "hub_id": hub["hub_id"],
                        "hub_name_ar": hub["name_ar"],
                        **tool,
                    })
        return {
            "mode": "search",
            "total_hubs": len(CINEMA_ARSENAL_HUBS),
            "total_catalog_tools": sum(len(h["tools"]) for h in CINEMA_ARSENAL_HUBS),
            "matched_count": len(matches),
            "matches": matches,
        }

    if mode == "export_dna":
        project_state = payload.get("project_state")
        if not isinstance(project_state, dict):
            raise ValueError("project_state object is required for export_dna")
        redacted_counter = [0]
        sanitized = _redact_secrets(project_state, redacted_counter)
        canonical = json.dumps(sanitized, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return {
            "mode": "export_dna",
            "schema": "white_rose.sovereign_dna.v1",
            "sha256": digest,
            "redacted_secrets_count": redacted_counter[0],
            "sanitized_state": sanitized,
        }

    if mode == "verify_dna":
        sanitized = payload.get("sanitized_state")
        expected_sha = _clean_str(payload.get("sha256"))
        if not isinstance(sanitized, dict) or not expected_sha:
            raise ValueError("sanitized_state and sha256 are required for verify_dna")
        canonical = json.dumps(sanitized, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        actual_sha = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return {
            "mode": "verify_dna",
            "verified": actual_sha == expected_sha,
            "expected_sha256": expected_sha,
            "actual_sha256": actual_sha,
        }

    if mode == "dashboard":
        unique_caps = sorted({t["white_rose_cap"] for h in CINEMA_ARSENAL_HUBS for t in h["tools"]})
        return {
            "mode": "dashboard",
            "total_hubs": len(CINEMA_ARSENAL_HUBS),
            "total_catalog_tools": sum(len(h["tools"]) for h in CINEMA_ARSENAL_HUBS),
            "mapped_white_rose_capabilities_count": len(unique_caps),
            "mapped_white_rose_capabilities": unique_caps,
            "hubs_summary": [
                {"hub_id": h["hub_id"], "name_ar": h["name_ar"], "tool_count": len(h["tools"])}
                for h in CINEMA_ARSENAL_HUBS
            ],
        }

    raise ValueError(f"unknown mode: {mode}. Valid: search, dashboard, export_dna, verify_dna")


HANDLERS = {
    "direct.creative_protocols": creative_protocols,
    "direct.story_dna_protocol": story_dna_protocol,
    "think.omni_council": omni_council,
    "visual.forensic_deconstruct": forensic_deconstruct,
    "think.cinema_arsenal": cinema_arsenal,
}

INFO = {
    "direct.creative_protocols": (
        "تطبيق البروتوكولات التطورية الخمسة (كونان الجنائي، بوتر 2700K، الفرعوني الملحمي، الأكشن الفيزيائي، تناسق TAO لـ7 إطارات) على أي مشهد",
        "brief, protocols[]?",
    ),
    "direct.story_dna_protocol": (
        "بروتوكول القصة السيادي (9 خطوات): تكويد الكيانات CHR/CLT/CRT/LOC/PRP + إرشادات المراجع + فحص ميزانية كلمات الحوار + تدقيق الاستمرارية + خريطة المشاعر",
        "logline, title?, dialect?, characters[]?, wardrobes[]?, creatures[]?, locations[]?, props[]?, scenes[]?",
    ),
    "think.omni_council": (
        "بروتوكول التفكير العميق ذو الـ 10 خطوات ومجلس الخبراء السيادي (12 متخصصًا + 11 نموذجًا إبداعيًا) لتوجيه المشاريع نحو قدرات الوردة البيضاء",
        "task",
    ),
    "visual.forensic_deconstruct": (
        "المحلل الجنائي البصري (8 نقاط) ومفكك الفيديو: قياس سطوع وتباين وكلفن ولوحة 5 ألوان وحدّة حواف لصور محلية + تحقق مربعات الوجوه (0..1000) + أختام إطارات الإلهام",
        "image_path?, video_duration_s?, shots[]?, face_bboxes[]?",
    ),
    "think.cinema_arsenal": (
        "فهرس أدوات استوديو المخرج الذكي والجوهرة الزرقاء والذهبية مربوطًا بقدرات الوردة البيضاء + خزنة نسخ وتحقق DNA المشروع ببصمة SHA-256 وحجب الأسرار",
        "mode?, query?, hub_id?, project_state?, sanitized_state?, sha256?",
    ),
}
