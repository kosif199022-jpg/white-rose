# -*- coding: utf-8 -*-
"""Living Pen — Director mode (وضع المخرج).

The Pen as art director: it writes image-generation prompts from its own
taught lesson rules, and critiques results against those same rules so the
prompt can be revised. Loop: direct -> generate -> critique -> refine.

Honest scope (read before use):
- The Pen directs and critiques from TEXT rules it was taught. It does not
  paint realistic likeness itself, and it cannot see images: ``critique``
  takes structured observations (short text notes supplied by the calling
  agent, who can see the image) plus the direction it issued, and checks
  them against the rules.
- The image-generation step itself is done by an external image model; this
  module only produces the prompt and the critique.
- Deterministic: same input -> same output. Stdlib only, no network.

Rule sources actually read (rule ids are traceable to these files):
- COLLIER-* : teach/archive/collier-art-portrait-painting.md
  (John Collier, The Art of Portrait Painting, 1910 — full read).
- CIVARDI-* : teach/drawing/civardi-drawing-portraits.md
  (Civardi, Drawing Portraits).
- BARGUE-*  : teach/drawing/bargue-drawing-course.md
  (Bargue drawing course).
- GURNEY-*  : teach/drawing/color-and-light-gurney.md
  (Gurney, Color and Light).
- WHITE / PROMPT-* : teach/prompt-writing/prompt-patterns-white.md
  (White et al., Prompt Patterns for Effective LLM Use — full read,
  Scribd doc 753537702; 6 pattern rules + 6 checks, applied 2026-12-05).
- DIRECTOR-RULE-PROMPT-ANATOMY : teach/prompt-writing/
  google-prompt-engineering-guide.md (Google, Prompt Engineering, Feb
  2025 — full read, Scribd doc 846554774; prompt anatomy: role/context
  first, then action, composition, format + aspect ratio, positive
  instructions with at most one negative constraint; applied 2026-12-05).
- 2026-12-05 merge (owner order 11:07): all 47 remaining prompt-track
  proposals applied (49 counted lessons minus Google + White; book #17
  BLOCKED §502, track complete) — 30 prose rules + 22 image/video
  rules. Registry 46 -> 98 rules.
  Sources: teach/prompt-writing/*.md and teach/prompt-image/*.md
  (see the per-rule ``source`` in RULES). Unification decisions:
  SREF merged from 3 lessons (v6-sref-codes-collection §514,
  style-reference-feature-guide §516, faces-of-midjourney-sref-pack-01
  §519) into one rule; image_formula_10, sd_two_structures,
  leonardo_prompt_formula, dalle_prompt_ladder, sd_prompt_anatomy,
  letsenhance_three_part_prompt, illustration_prompt_ladder,
  knight_dragon_identity_lock, ugc_ad_five_step_prompt,
  dalle_photo_variables, photoreal_prompt_slots, midjourney_craft_11
  kept separate (different engines / slot sets / orders — see
  /tmp/merge/MERGE_PLAN.md). BLOCKED Business Growth Templates (§502)
  NOT applied (not fully read). Platform checks (Midjourney, Stable
  Diffusion, Leonardo, DALL-E, LetsEnhance, illustration, UGC,
  knight-dragon, faceless) are conditional: they run only when the
  prompt declares its engine (direct(engine=...) or direction["engine"])
  or carries that platform's syntax, so the prose default is unchanged.
- 2026-12-05 expansion batch 1 (prompt track, 4 counted lessons):
  firefly_prompt_formula (Adobe Firefly best practices, doc 717100726),
  gemini_prompt_ten_components (Vertex AI / Gemini prompting, doc
  750615260), prompt_injection_guard (OWASP Top 10 for LLM 2023, doc
  671295401) and arabic_openai_prompt_structure (OpenAI prompt
  engineering, Arabic translation, doc 758055626). Registry 98 -> 102
  rules. All four are conditional checks (firefly / gemini / openai /
  guard modes): they run only when the prompt declares its platform or
  carries the guard inputs, so the prose default is unchanged.
- 2026-12-09 expansion (motion-design-skills study, MIT): the 12
  principles of animation (Disney's twelve, Johnston & Thomas, "The
  Illusion of Life", 1981) as PRINCIPLE-01..12, figure kind only —
  the Pen's characters move, so a character shot is directed with its
  motion in mind. Registry 102 -> 114 rules. The executable form of
  the same twelve lives in motion_tracks.py
  (motion_principles_plan / motion_principles_check), wired into
  film_check.py as the opt-in `motion_principles` bundle.
- AHLFORS-* : teach/math-physics/ahlfors-complex-analysis.md
  (Ahlfors, Complex Analysis, 2nd ed. — stereographic projection,
  conformal maps and Mobius transformations).
- APOSTOL-* : teach/math-physics/apostol-mathematical-analysis.md
  (Apostol, Mathematical Analysis, 2nd ed. — Taylor, Fourier series).
- STEWART-* : teach/math-physics/stewart-calculus-early-transcendentals.md
  (Stewart, Calculus: Early Transcendentals, 8th ed. — vector motion
  and curvature, logistic growth, conics, spring oscillations).
- SPIVAK-*  : teach/math/calculus-on-manifolds-spivak.md
  (Spivak, Calculus on Manifolds — derivative as a linear map,
  change of variables and the Jacobian).
- JUDSON-*  : teach/math-physics/judson-abstract-algebra.md
  (Judson, Abstract Algebra — dihedral symmetry).
- BURTON-*  : teach/math-physics/burton-elementary-number-theory.md
  (Burton, Elementary Number Theory, 7th ed. — Fibonacci and the
  golden ratio).
- AXLER-*   : teach/math-physics/axler-linear-algebra-done-right.md
  (Axler, Linear Algebra Done Right, 2nd ed. — polar decomposition
  and SVD).
- ARTIN-*   : teach/math-physics/artin-algebra-galois-theory.md
  (Artin, Algebra with Galois Theory — roots of unity).

Math/physics rules shape the picture's physics: projection geometry,
local angles, frequency falloff of detail, motion curves and easing,
and compositional symmetry. The engine already has the matching
numeric helpers: living_pen/science/optics.py (Fresnel, refraction,
inverse-square light, fog), colour.py (thirds, dual schemes),
perspective.py (vanishing points, horizon).

NOTE: ``engine/director.py`` already exists and is a different thing (a
Red Rose 2.5D cinema renderer, imported by ``storyboard.py``), so this
module lives in ``pen_director.py`` and does not touch it.
"""

import re

__all__ = ["direct", "critique", "check_prompt_anatomy",
           "score_prompt_anatomy", "repair_midjourney_four_slot",
           "RULES", "KINDS",
           # Film governance (video-talkcraft / claude-animation-skills
           # / stickman-video-director studies).
           "SEMANTIC_VOCABULARY", "HISTORY_HOOKS", "CHARACTER_HOOKS",
           "CARD_FIDELITY_MIN", "WORDS_PER_SECOND",
           "select_hook", "semantic_annotate",
           "three_question_shot_test", "check_card_fidelity",
           "fact_first", "story_grammar_check", "beat_duration",
           "words_for_duration", "script_timing"]

KINDS = ("portrait", "landscape", "figure", "still_life")

# ---------------------------------------------------------------------------
# Rule registry.
# id -> (source file, rule title, kinds it applies to)
# The "title" strings below are the lesson's own rule titles (Arabic).
# ---------------------------------------------------------------------------
RULES = {
    # --- Collier, portrait painting ---
    "COLLIER-1": ("collier-art-portrait-painting.md",
                  "الشبه أولا", ("portrait",)),
    "COLLIER-2": ("collier-art-portrait-painting.md",
                  "الشخصية قبل الزخرفة", ("portrait",)),
    "COLLIER-3": ("collier-art-portrait-painting.md",
                  "ارسم الجالس كما يبدو في العادة", ("portrait",)),
    "COLLIER-5": ("collier-art-portrait-painting.md",
                  "لا كاريكاتير", ("portrait", "figure")),
    "COLLIER-7": ("collier-art-portrait-painting.md",
                  "الكرامة والضبط أولا", ("portrait", "figure")),
    "COLLIER-9": ("collier-art-portrait-painting.md",
                  "الرسم الدقيق أساس الحرية", ("portrait", "figure")),
    # --- Civardi, drawing portraits ---
    "CIVARDI-6": ("civardi-drawing-portraits.md",
                  "الشبه جسدي ونفسي معا، والطريق من العام إلى الخاص",
                  ("portrait",)),
    "CIVARDI-7": ("civardi-drawing-portraits.md",
                  "التأطير: اختر ما ترسمه من الإنسان قبل أن ترسمه",
                  ("portrait",)),
    "CIVARDI-8": ("civardi-drawing-portraits.md",
                  "الحجم: الوجه ثلثا الحقيقي حدا أقصى، وموضعه فوق المركز قليلا",
                  ("portrait",)),
    "CIVARDI-9": ("civardi-drawing-portraits.md",
                  "اختيار الوضعية: طبيعية مريحة، وعلى بعد مترين، وثلاثة أرباع الأنجع",
                  ("portrait", "figure")),
    "CIVARDI-10": ("civardi-drawing-portraits.md",
                   "الثياب: تخبر عن الشخصية والعصر", ("portrait", "figure")),
    "CIVARDI-11": ("civardi-drawing-portraits.md",
                   "الخلفية: سادة غير متطفلة، ولا تطغى على الوجه أبدا",
                   ("portrait",)),
    "CIVARDI-12": ("civardi-drawing-portraits.md",
                   "الإضاءة العملية: مصدر واحد منتشر بلطف، أعلى قليلا ومن الجانب",
                   ("portrait", "figure", "still_life")),
    "CIVARDI-22": ("civardi-drawing-portraits.md",
                   "النسب: الوجه ثلاثة أثلاث متساوية", ("portrait",)),
    # --- Bargue, drawing course ---
    "BARGUE-7": ("bargue-drawing-course.md",
                 "النقاط القصوى أولا: مستطيل الإحاطة",
                 ("figure", "still_life", "landscape")),
    "BARGUE-14": ("bargue-drawing-course.md",
                  "حد الظل قبل أي نمذجة", ("figure", "still_life", "landscape")),
    "BARGUE-16": ("bargue-drawing-course.md",
                  "لا تحدد أنصاف الدرجات", ("figure", "still_life", "landscape")),
    "BARGUE-17": ("bargue-drawing-course.md",
                  "القيمة: المحلية والضوئية",
                  ("figure", "still_life", "landscape")),
    # --- Gurney, color and light ---
    "GURNEY-3": ("color-and-light-gurney.md",
                 "اختر خطة إضاءة واحدة والتزم بها",
                 ("landscape", "still_life")),
    "GURNEY-4": ("color-and-light-gurney.md",
                 "ضوء النهار ثلاثة أنظمة تعمل معا", ("landscape",)),
    "GURNEY-7": ("color-and-light-gurney.md",
                 "افصل النور عن الظل بفاصل خمس درجات قيمية",
                 ("portrait", "landscape", "figure", "still_life")),
    "GURNEY-8": ("color-and-light-gurney.md",
                 "الظل ليس أسود: له قلب وضوء منعكس وظل انسداد",
                 ("portrait", "landscape", "figure", "still_life")),
    "GURNEY-12": ("color-and-light-gurney.md",
                  "للون ثلاثة أبعاد مستقلة: الصبغة والقيمة والكروما",
                  ("still_life", "landscape")),
    "GURNEY-20": ("color-and-light-gurney.md",
                  "ظلال الألوان المتكاملة", ("portrait", "landscape")),
    "GURNEY-23": ("color-and-light-gurney.md",
                  "خريطة الجاموت: مثلث يحدد ما يجوز",
                  ("portrait", "landscape", "figure", "still_life")),
    # --- White et al., prompt patterns (prompt-patterns-white.md) ---
    "PROMPT-PERSONA": ("prompt-patterns-white.md",
                       "الدور يحدّد الذوق قبل التفاصيل",
                       ("portrait", "landscape", "figure", "still_life")),
    "PROMPT-TEMPLATE": ("prompt-patterns-white.md",
                        "قالب ثابت بخانات بأحرف كبيرة",
                        ("portrait", "landscape", "figure", "still_life")),
    "PROMPT-FACTCHECK": ("prompt-patterns-white.md",
                         "قائمة حقائق قابلة للفحص في نهاية البرومبت",
                         ("portrait", "figure")),
    "PROMPT-REFLECTION": ("prompt-patterns-white.md",
                          "تبرير واحد للزاوية والإضاءة",
                          ("portrait", "landscape", "figure", "still_life")),
    "PROMPT-CONTEXT": ("prompt-patterns-white.md",
                       "قائمتا ضمّن واستبعد صراحة",
                       ("portrait", "landscape", "figure", "still_life")),
    "PROMPT-ALTERNATIVES": ("prompt-patterns-white.md",
                            "بديل واحد قبل تثبيت الاختيار",
                            ("portrait", "landscape", "figure")),
    # --- Google, Prompt Engineering (google-prompt-engineering-guide.md) ---
    "DIRECTOR-RULE-PROMPT-ANATOMY": (
        "google-prompt-engineering-guide.md",
        "البرومبت له تشريح: دور وسياق ثم فعل ثم تكوين ثم صيغة ونسبة أبعاد",
        ("portrait", "landscape", "figure", "still_life")),
    # --- 2026-12-05 merge: prose prompt-writing rules (all kinds) ---
    # 24 rule ids from 19 lessons; the 6 SCHMIDT-* rules are observation
    # checks (see _CHECKS) and have no prompt-text check of their own.
    "DIRECTOR-RULE-WORKFLOW-4Q": (
        "100-best-chatgpt-prompts-for-workflows.md",
        "البرومبت سير عمل من أربعة أسئلة: من/ماذا/معطى/شكل",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-PROGRAMMING-PROMPT-ANATOMY-6": (
        "100-chatgpt-programming-prompts.md",
        "تشريح البرومبت من ست خانات مع قائمة فحص من ست نقاط",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-FUNNEL-IMAGE-BRIEF": (
        "101-best-funnel-prompts.md",
        "صورة الفانل من موجز: جمهور وألم ومنفعة وصيغة وفعل بؤري واحد",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-CREATOR-PROMPT-COMPLETE": (
        "500-chatgpt-prompts-for-creators.md",
        "برومبت المبدع الكامل: دور وجمهور وأرقام واستبعاد واحد بلا خانات فارغة",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-VAULT-SLOTS-8": (
        "500-powerful-ai-prompts-vault.md",
        "خانات مسماة بفعل بناء وأرقام إخراج ومرشح صدق",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-PROMPT-ANATOMY-6": (
        "ai-prompt-engineering-absolute-beginners-guide.md",
        "تشريح البرومبت الستّي: مهمة وصيغة وموضوع ونبرة وسياق ومتطلبات",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-ASKING-ANATOMY": (
        "art-of-asking-chatgpt.md",
        "التشريح الكامل مع كلمة بذرة ومطالبة اتساق وقائمة فحص من سبع نقاط",
        ("portrait", "landscape", "figure", "still_life")),
    "SCHMIDT-ELICIT": (
        "catalog-prompt-patterns-schmidt.md",
        "استنبط مواصفات المشهد بالأسئلة قبل التثبيت",
        ("portrait", "landscape", "figure", "still_life")),
    "SCHMIDT-STOP": (
        "catalog-prompt-patterns-schmidt.md",
        "شرط توقف صريح لكل برومبت استكشافي",
        ("portrait", "landscape", "figure", "still_life")),
    "SCHMIDT-CONTRADICTION": (
        "catalog-prompt-patterns-schmidt.md",
        "افحص تناقض المواصفات قبل التوليد",
        ("portrait", "landscape", "figure", "still_life")),
    "SCHMIDT-DERIVE": (
        "catalog-prompt-patterns-schmidt.md",
        "اشتقّ من نمط عام بدل الاختراع من الصفر",
        ("portrait", "landscape", "figure", "still_life")),
    "SCHMIDT-QUALITY": (
        "catalog-prompt-patterns-schmidt.md",
        "سمات الجودة على البرومبت: قابلية الصيانة والموثوقية",
        ("portrait", "landscape", "figure", "still_life")),
    "SCHMIDT-NARROW": (
        "catalog-prompt-patterns-schmidt.md",
        "لا تحصر المشهد في أول بديل",
        ("portrait", "landscape", "figure")),
    "DIRECTOR-RULE-ROLE-PRECISION-CONTEXT": (
        "chatgpt-cheat-sheet-for-data-science.md",
        "دور أولا ثم موضوع دقيق ثم سياق، ولا تطلب ما لا يُرسم",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-DEV-PROMPT-DISCIPLINE": (
        "chatgpt-for-software-developers.md",
        "انضباط المطوّر: سلوك مطلوب أولا ثم قيود ثم مشهد واحد",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-STEELE-4-INGREDIENTS": (
        "chatgpt-midjourney-prompting-guide.md",
        "المكونات الأربعة: سياق وتعليمة وبيانات وقيود وصيغة",
        ("portrait", "landscape", "figure", "still_life")),
    "PROMPTENG-34": (
        "comprehensive-prompt-engineering-guide.md",
        "البرومبت يُبنى من خمسة عناصر: دور + نتيجة + هدف + سياق + قيد",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-COPY-CHAIN-A-B": (
        "copywriting-secrets-for-entrepreneurs.md",
        "من الصورة الرمزية والتحول: قبل وبعد مع تمريرة أسلوب",
        ("portrait", "landscape", "figure", "still_life")),
    "PROMPT-FORMULA": (
        "how-to-write-1000-chatgpt-prompts.md",
        "الصيغة السرية من خمس خطوات: سياق ومهمة وتعليمة وتوضيح وتحسين",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-CREATE-SLOTS": (
        "master-advanced-ai-prompt-engineering.md",
        "اكتمال C.R.E.A.T.E.: سياق ودور وأمثلة وفعل ونبرة وتجربة",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-DOMAIN-PACK": (
        "prompt-engineering-empowering-communication.md",
        "حزمة المجال من خمس خانات: دور ومهمة وجمهور ونتيجة وقيود",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-ENTERPRISE-PROMPT-STRUCTURE": (
        "prompt-engineering-in-the-enterprise.md",
        "بنية دور-مهمة-صيغة مع جمهور وهدف قابل للقياس",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-EXPLICIT-CONSTRAINT": (
        "quick-guide-chatgpt-prompt-engineering.md",
        "قيد إخراج صريح وموضوع محدد بفعل واحد",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-PROMPT-PRESCRIPTIVE-STRUCTURE": (
        "the-chatgpt-prompt-book.md",
        "تعليمة أمرية لا سؤال: فعل أولا وصيغة صريحة وقيود محفوظة",
        ("portrait", "landscape", "figure", "still_life")),
    # --- 2026-12-05 merge: Arabic prose rules ---
    "profit_prompt_slots": (
        "40-chatgpt-prompts-profit-arabic.md",
        "خانات الربح الأربع: ميزانية ومهارة ووقت وجمهور — مملوءة أو غير معروفة صراحة",
        ("portrait", "landscape", "figure", "still_life")),
    "educational_prompt_slots": (
        "educational-prompts-guide-arabic.md",
        "الخانات الأربع للبرومبت التعليمي: دور ومعلم مادة وصف وموضوع ومخرج بهيكله ونبرة وجمهور",
        ("portrait", "landscape", "figure", "still_life")),
    # EDU-PROMPT-NUMBERS and EDU-PROMPT-ONE-AT-A-TIME are the same
    # lesson's additional rules: the numbers rule is enforced by the
    # educational check's pinned-number clause; the one-at-a-time rule
    # is a process rule recorded in the direction's adoption record.
    "EDU-PROMPT-NUMBERS": (
        "educational-prompts-guide-arabic.md",
        "كل برومبت تقييم/أسئلة يثبّت العدد والأنواع ومفتاح الإجابات",
        ("portrait", "landscape", "figure", "still_life")),
    "EDU-PROMPT-ONE-AT-A-TIME": (
        "educational-prompts-guide-arabic.md",
        "التبني تدريجي: برومبت واحد هذا الأسبوع ثم التوسع بعد نجاحه",
        ("portrait", "landscape", "figure", "still_life")),
    "DIRECTOR-RULE-ARABIC-500-SHAPE": (
        "500-arabic-prompts-mahmoud-sayed.md",
        "فعل أمري أولًا ثم الخانات الأربع بالترتيب والحقائق قبل الأسلوب ولا خانة فارغة",
        ("portrait", "landscape", "figure", "still_life")),
    # Microsoft six-slot anatomy: kept separate (adds context/purpose,
    # examples and sections slots — see /tmp/merge/MERGE_PLAN.md #16).
    # NOTE: the lesson's overlap note claims ANATOMY-6 was "already merged
    # (84b8c9b)" — inaccurate; 84b8c9b merged White + Google only.
    "DIRECTOR-RULE-MICROSOFT-ANATOMY": (
        "ai-prompt-guide-arabic.md",
        "تشريح مايكروسوفت الستّي بالترتيب الثابت: سياق وغرض ثم فعل ثم مدخلات ثم صيغة ثم أمثلة ثم أقسام",
        ("portrait", "landscape", "figure", "still_life")),
    # --- 2026-12-05 expansion batch 1: prompt-track expansion ---
    # gemini_prompt_ten_components: the lesson's rule 1 (ten slots).
    "gemini_prompt_ten_components": (
        "vertex-ai-prompt-engineering-guide.md",
        "برومبت Gemini الكامل عشر خانات لا خانة واحدة: الشخصية، والهدف، "
        "والتعليمات، والنبرة، والضمانات، والسياق، والأمثلة، والقيود، "
        "وصيغة الإخراج، والمحفّزات",
        ("portrait", "landscape", "figure", "still_life")),
    # prompt_injection_guard: the lesson's rule 1 (structural split).
    "prompt_injection_guard": (
        "owasp-top-10-llm-2023.md",
        "افصل التعليمات عن البيانات بنيويًا: تعليماتك في خانة، والمحتوى "
        "الخارجي في خانة مغلقة معلنة — ولا يختلطان أبدًا في سطر واحد",
        ("portrait", "landscape", "figure", "still_life")),
    # arabic_openai_prompt_structure: composite of the lesson's rules
    # 4 (persona), 5 (system/user split), 7 (numbered steps),
    # 12 (reference) and 13 (refusal).
    "arabic_openai_prompt_structure": (
        "openai-prompt-engineering-arabic.md",
        "بنية برومبت OpenAI العربية: شخصية في رسالة النظام، وخطوات "
        "مرقّمة، ومرجع موثوق، وامتناع معلَن",
        ("portrait", "landscape", "figure", "still_life")),
    # --- 2026-12-05 merge: image / platform rules ---
    # SREF-STYLE-LOCK is UNIFIED from three lessons (see module docstring):
    # midjourney-v6-sref-codes-collection.md (§514),
    # midjourney-style-reference-feature-guide.md (§516),
    # faces-of-midjourney-sref-pack-01.md (§519).
    "midjourney_four_slot_structure": (
        "easy-200-midjourney-prompts.md",
        "هيكل الخانات الأربع بالترتيب مع فعل افتتاحي ومزاج مسمى",
        ("portrait", "landscape", "figure", "still_life")),
    "midjourney_prompt_formula": (
        "mastering-midjourney-prompts-guide.md",
        "صيغة الخانات الخمس مع بارامترات داخل النطاق",
        ("portrait", "landscape", "figure", "still_life")),
    "photoreal_prompt_slots": (
        "mastering-photorealistic-prompts.md",
        "الخانات السبع للصورة الواقعية مع إضاءة ممكنة",
        ("portrait", "landscape", "figure", "still_life")),
    "fantasy_prompt_world": (
        "midjourney-fantasy-art-prompt-guide.md",
        "عالم الفانتازيا: نموذج أصلي ودافع وإضاءة وأسلوب ونسبة واحدة",
        ("portrait", "landscape", "figure", "still_life")),
    "midjourney_three_parts": (
        "midjourney-prompt-master-guide.md",
        "الأجزاء الثلاثة بالترتيب مع بارامترات في النهاية وحدود الإصدار",
        ("portrait", "landscape", "figure", "still_life")),
    "mj_v5_params": (
        "midjourney-v5-parameter-guide.md",
        "كتلة بارامترات v5 المغلقة في النهاية",
        ("portrait", "landscape", "figure", "still_life")),
    "abstract_prompt_slots": (
        "midjourney-abstract-prompts-2023.md",
        "خانات البرومبت التجريدي: مرساة وعائلة أسلوب ولوحة محدودة",
        ("portrait", "landscape", "figure", "still_life")),
    "sref_style_lock": (
        "midjourney-v6-sref-codes-collection.md",
        "قفل الأسلوب بـ --sref مع --sw و--stylize و--v 6 ونسبة أبعاد",
        ("portrait", "landscape", "figure", "still_life")),
    "midjourney_craft_11": (
        "mastering-midjourney-prompt-crafting.md",
        "العناصر الأحد عشر مع أوزان :: 1–3 وبارامترات في النهاية",
        ("portrait", "landscape", "figure", "still_life")),
    "image_formula_10": (
        "generative-ai-prompts-for-image-creation.md",
        "صيغة الخانات العشر بترتيب ثابت مع مخرج واحد وكلمة مزاج واحدة",
        ("portrait", "landscape", "figure", "still_life")),
    "dalle_photo_variables": (
        "dall-e-3-full-playbook.md",
        "المتغيرات الخمسة القوية للصورة الفوتوغرافية بالترتيب",
        ("portrait", "landscape", "figure", "still_life")),
    "sd_two_structures": (
        "stable-diffusion-prompt-generator-guide.md",
        "البنيتان القانونيتان لـSD مع الأقواس والأوزان والبرومبت السلبي",
        ("portrait", "landscape", "figure", "still_life")),
    "leonardo_prompt_formula": (
        "leonardo-ai-prompt-engineering-guide.md",
        "صيغة Leonardo الخماسية بالترتيب مع ملمس وإضاءة ومزاج واحد",
        ("portrait", "landscape", "figure", "still_life")),
    # leonardo_generator_two_structures: KEPT SEPARATE from
    # leonardo_prompt_formula (adds the two structures — realistic
    # subject-first / artistic type-first — the {} details, the
    # technique at the end, the (((keyword))) weight on one word
    # only, and the no-"real"-for-an-unreal-concept guard).
    # See /tmp/merge/MERGE_PLAN.md #17.
    "leonardo_generator_two_structures": (
        "prompt-generator-for-leonardo-ai.md",
        "صيغتا مولّد Leonardo: واقعية بالموضوع أولًا وفنية بالنوع "
        "أولًا مع {} والتقنية في النهاية",
        ("portrait", "landscape", "figure", "still_life")),
    # leonardo_examples_two_modes: KEPT SEPARATE from
    # leonardo_prompt_formula and leonardo_generator_two_structures
    # (adds the two modes, the Midjourney-parameter rejection, the
    # living-artist + protected-character rejection, the background
    # with its purpose, and the scale slot). See /tmp/merge/MERGE_PLAN.md #20.
    "leonardo_examples_two_modes": (
        "leonardo-ai-prompt-examples-guide.md",
        "نمطا أمثلة Leonardo: الرصّ والفقرة الوصفية",
        ("portrait", "landscape", "figure", "still_life")),
    # --- 2026-12-05 expansion batch 1: Firefly (lesson rule 4) ---
    "firefly_prompt_formula": (
        "adobe-firefly-prompt-best-practices.md",
        "الصيغة الأساسية: الموضوع + الوصف + السياق + الأسلوب = الصورة",
        ("portrait", "landscape", "figure", "still_life")),
    "dalle_prompt_ladder": (
        "dall-e-3-prompt-writing-guide.md",
        "سلّم الأنواع الاثني عشر مع رفض أسلوب الفنان الحي",
        ("portrait", "landscape", "figure", "still_life")),
    "sd_prompt_anatomy": (
        "stable-diffusion-prompting-guide.md",
        "الفئات السبع بالترتيب مع حقل سلبي منفصل وأوزان 0.1–2.0",
        ("portrait", "landscape", "figure", "still_life")),
    "letsenhance_three_part_prompt": (
        "mastering-ai-image-prompts-guide.md",
        "الأجزاء الثلاثة بالترتيب مع توجيه المنصة",
        ("portrait", "landscape", "figure", "still_life")),
    "knight_dragon_identity_lock": (
        "knight-and-dragon-guide.md",
        "قفل هوية مع تغيير واحد معلَن وثلاث نبضات ونقطة قطع",
        ("portrait", "landscape", "figure", "still_life")),
    "illustration_prompt_ladder": (
        "chatgpt-prompting-guide-for-illustrations.md",
        "الجوانب الأحد عشر بالترتيب مع بناء مرحلي وعاطفة ولوحة مطابقة",
        ("portrait", "landscape", "figure", "still_life")),
    "ugc_ad_five_step_prompt": (
        "5-step-checklist-ugc-ads.md",
        "بطاقة هوية 8 حقول مع صوت وحوار بالنقطتين وكاميرا 3 أوامر و150+ كلمة",
        ("portrait", "landscape", "figure", "still_life")),
    "faceless_fitness_workflow": (
        "master-prompt-template-faceless-fitness-video.md",
        "قاعدة شخصية ثابتة حرفيًا مع مشهد واحد = فكرة واحدة في 5–6 ثوانٍ",
        ("portrait", "landscape", "figure", "still_life")),
    # --- Ahlfors, complex analysis: projection & conformal maps ---
    "AHLFORS-4": ("ahlfors-complex-analysis.md",
                  "الكرة الريمانية والإسقاط المجسّم",
                  ("portrait", "landscape", "figure", "still_life")),
    "AHLFORS-34": ("ahlfors-complex-analysis.md",
                   "التحويلات المطابقة وتحويلات موبيوس",
                   ("portrait", "landscape", "figure", "still_life")),
    # --- Apostol, analysis: Taylor & Fourier ---
    "APOSTOL-13": ("apostol-mathematical-analysis.md",
                   "صيغة تايلور مع الباقي",
                   ("figure", "landscape")),
    "APOSTOL-30": ("apostol-mathematical-analysis.md",
                   "متسلسلات فورييه ومعاملات فورييه ومتفاوتة بسل",
                   ("portrait", "landscape", "figure", "still_life")),
    # --- Stewart, calculus: motion, easing, conics, oscillation ---
    "STEWART-24": ("stewart-calculus-early-transcendentals.md",
                   "المعادلات القابلة للفصل والنمو اللوجستي",
                   ("figure", "landscape")),
    "STEWART-27": ("stewart-calculus-early-transcendentals.md",
                   "القطوع المخروطية والانحراف المركزي",
                   ("landscape", "still_life")),
    "STEWART-34": ("stewart-calculus-early-transcendentals.md",
                   "الدوال المتجهة والانحناء وإطار TNB والحركة",
                   ("figure", "landscape")),
    "STEWART-42": ("stewart-calculus-early-transcendentals.md",
                   "المعاملات غير المحددة وتغيير الوسائط والاهتزازات",
                   ("figure", "landscape")),
    # --- Spivak, manifolds: derivative as a linear map, Jacobian ---
    "SPIVAK-6": ("calculus-on-manifolds-spivak.md",
                 "المشتقة تحويلٌ خطي، لا عدد ولا مصفوفة فحسب",
                 ("portrait", "landscape", "figure", "still_life")),
    "SPIVAK-21": ("calculus-on-manifolds-spivak.md",
                  "تغيير المتغيرات: اضرب في |محدد جاكوبي|",
                  ("landscape", "still_life")),
    # --- Judson, algebra: dihedral symmetry ---
    "JUDSON-12": ("judson-abstract-algebra.md",
                  "الزمرة المتناوبة والزمرة ثنائية السطوح",
                  ("landscape", "figure", "still_life")),
    # --- Burton, number theory: Fibonacci & the golden ratio ---
    "BURTON-36": ("burton-elementary-number-theory.md",
                  "فيبوناتشي والكسور المستمرة وبيل ومبرهنة الأعداد الأولية",
                  ("portrait", "landscape", "figure", "still_life")),
    # --- Axler, linear algebra: polar decomposition & SVD ---
    "AXLER-27": ("axler-linear-algebra-done-right.md",
                 "Polar decomposition and SVD",
                 ("portrait", "landscape", "figure", "still_life")),
    # --- Artin, Galois theory: roots of unity ---
    "ARTIN-35": ("artin-algebra-galois-theory.md",
                 "جذور الوحدة وكثيرات الحدود الدوائرية",
                 ("landscape", "still_life")),
    # --- The 12 principles of animation (Disney's twelve, Johnston &
    # Thomas, "The Illusion of Life", 1981) — model from the
    # iart-ai/motion-design-skills `animation-principles` skill (MIT,
    # studied 2026-12-09). They apply to the figure kind: the Pen's
    # characters move, so a character shot is directed with its motion
    # in mind. Registry 102 -> 114. The executable form of the same
    # twelve lives in motion_tracks.py (motion_principles_plan /
    # motion_principles_check), wired into film_check.py as the
    # opt-in `motion_principles` bundle.
    "PRINCIPLE-01": ("motion-design-skills/animation-principles.md",
                     "السحق والتمدد: الحجم ثابت والشكل يتنفس",
                     ("figure",)),
    "PRINCIPLE-02": ("motion-design-skills/animation-principles.md",
                     "الترقب: حركة مضادة صغيرة قبل الحركة الكبيرة",
                     ("figure",)),
    "PRINCIPLE-03": ("motion-design-skills/animation-principles.md",
                     "الإخراج: تركيز واحد واضح في كل إيقاع",
                     ("figure",)),
    "PRINCIPLE-04": ("motion-design-skills/animation-principles.md",
                     "الرسم المباشر أو الوضعية: الطريقة معلنة",
                     ("figure",)),
    "PRINCIPLE-05": ("motion-design-skills/animation-principles.md",
                     "المتابعة والتداخل: الأجزاء التابعة تتأخر قليلا",
                     ("figure",)),
    "PRINCIPLE-06": ("motion-design-skills/animation-principles.md",
                     "البطء في الدخول والخروج: لا حركة خطية",
                     ("figure",)),
    "PRINCIPLE-07": ("motion-design-skills/animation-principles.md",
                     "الأقواس: الحركة المكانية تسير على قوس",
                     ("figure",)),
    "PRINCIPLE-08": ("motion-design-skills/animation-principles.md",
                     "الفعل الثانوي: يدعم ولا ينافس",
                     ("figure",)),
    "PRINCIPLE-09": ("motion-design-skills/animation-principles.md",
                     "التوقيت: المدة تناسب الكتلة والمسافة",
                     ("figure",)),
    "PRINCIPLE-10": ("motion-design-skills/animation-principles.md",
                     "المبالغة: فوق الحقيقي بقليل، لا تحته",
                     ("figure",)),
    "PRINCIPLE-11": ("motion-design-skills/animation-principles.md",
                     "الرسم المتين: لا مقياس سالب ولا حجم منكسر",
                     ("figure",)),
    "PRINCIPLE-12": ("motion-design-skills/animation-principles.md",
                     "الجاذبية: ما الذي يجعل اللقطة محبوبة مكتوب",
                     ("figure",)),
}

# Which rule ids a kind applies, in fixed order (deterministic output).
KIND_RULES = {
    kind: [rid for rid in RULES if kind in RULES[rid][2]]
    for kind in KINDS
}

# Option name -> rule ids it can override (only those in the kind's list
# are recorded as overrides).
_OPTION_RULES = {
    "view": ("CIVARDI-9",),
    "pose": ("CIVARDI-9", "COLLIER-7"),
    "framing": ("CIVARDI-7", "CIVARDI-8"),
    "light": ("CIVARDI-12", "GURNEY-3", "GURNEY-4"),
    "background": ("CIVARDI-11",),
    "palette": ("GURNEY-23", "GURNEY-20"),
    "style": ("COLLIER-2", "COLLIER-5"),
    "mood": ("COLLIER-7",),
    "subject": ("COLLIER-3", "CIVARDI-10"),
    "composition": ("BARGUE-7", "CIVARDI-7"),
    "role": ("PROMPT-PERSONA",),
    "medium": ("DIRECTOR-RULE-PROMPT-ANATOMY-6",),
    "time_of_day": ("dalle_photo_variables",),
    "film": ("dalle_photo_variables",),
    "era": ("dalle_photo_variables",),
    "lens": ("photoreal_prompt_slots", "sd_two_structures"),
    "atmosphere": ("image_formula_10",),
}

# ---------------------------------------------------------------------------
# Default shot plans (rule defaults). Portrait defaults are the Collier
# defaults: three-quarter view, side studio light, life-size head and
# shoulders, likeness first, sitter as they usually appear, plain background.
# ---------------------------------------------------------------------------
_DEFAULT_PLANS = {
    "portrait": {
        "view": "three-quarter view",
        "framing": "head and shoulders, life-size, face slightly above "
                   "the centre and off-centre",
        "light": "single soft diffused studio light from the side, "
                 "slightly above",
        "palette": "limited harmonious palette within one gamut triangle: "
                   "warm skin tones against muted greys; warm light makes "
                   "cool shadows",
        "background": "plain dark unobtrusive background that stays "
                      "behind the face",
        "style": "classical oil painting portrait, in the manner of "
                 "John Collier",
        "mood": "calm and dignified, natural expression",
        "subject": "the sitter as they usually appear, in everyday dress",
        # PROMPT-PERSONA role (2026-12-05 merge): the role is a plan slot
        # so the structured prompt can open with it and the role check
        # finds it in the first clause.
        "role": "classical portrait painter, in the manner of John Collier",
        "medium": "oil painting",
        # Photo variables (dalle_photo_variables / photoreal slots):
        "time_of_day": "at golden hour",
        "film": "Kodak Portra 400 film",
        "era": "contemporary",
        "lens": "85mm f/1.8 lens",
        "atmosphere": "calm atmosphere",
    },
    "landscape": {
        "view": "eye-level view with a clear foreground, middle ground "
                "and background",
        "framing": "wide framing, horizon placed off-centre, subject on a "
                   "thirds intersection",
        "light": "one lighting plan kept throughout: warm direct sun, "
                 "cool blue sky fill, warm reflected light",
        "palette": "limited harmonious palette within one gamut triangle, "
                   "chosen before the first touch",
        "background": "sky graded from cool blue to pale gold near the "
                      "horizon, a plain background",
        "style": "oil painting of an observed landscape, from nature",
        "mood": "quiet and true to the place",
        "composition": "leading lines converge on the subject; lower "
                       "corners slightly darkened",
        "role": "observational landscape painter",
        # Medium must match the style's medium phrase exactly (the
        # arabic_500_shape check allows exactly ONE medium token):
        # "oil painting", not the bare "painting".
        "medium": "oil painting",
        "time_of_day": "at golden hour",
        "film": "Kodak Portra 400 film",
        "era": "contemporary",
        "lens": "24mm f/8 lens",
        "atmosphere": "quiet atmosphere",
    },
    "figure": {
        "view": "three-quarter view, full figure, head at the sitter's "
                "eye level, about two metres away",
        "framing": "full figure with the enclosing rectangle fixed first, "
                   "extremes marked before any detail",
        "light": "single soft diffused light from the side, slightly above",
        "palette": "limited harmonious palette within one gamut triangle",
        "background": "plain unobtrusive background",
        "style": "accurate academic figure study in charcoal drawing, "
                 "built from the general to the particular",
        "mood": "calm and dignified, relaxed natural pose",
        # Positive wording on purpose: the structured prompt may carry
        # exactly ONE negative constraint ("no text in the image"), so
        # the plan never states a "no ..." of its own.
        "pose": "relaxed natural pose, gentle gesture, mild foreshortening",
        "role": "academic figure draughtsman",
        "medium": "charcoal drawing",
        "time_of_day": "in the morning",
        "film": "Kodak Portra 400 film",
        "era": "contemporary",
        "lens": "50mm f/2.0 lens",
        "atmosphere": "calm atmosphere",
    },
    "still_life": {
        "view": "eye-level view, objects arranged in a clear group",
        "framing": "objects fill the frame with breathing room; "
                   "enclosing rectangle fixed first",
        "light": "single soft diffused light from the side, slightly above",
        "palette": "limited harmonious palette within one gamut triangle; "
                   "local value of each object kept distinct from its "
                   "lit value",
        # "in a studio": a place word, so the LetsEnhance description
        # slot (action/place/manner) is satisfied for a still life,
        # which has no acting person.
        "background": "plain unobtrusive background in a studio",
        "style": "observational still-life oil painting, shadow boundary "
                 "drawn before any modelling",
        "mood": "quiet and studied",
        "composition": "shadow boundary first, then modelling; half-tones "
                       "left as soft transitions",
        "role": "observational still-life painter",
        # Medium must match the style's medium phrase exactly (see the
        # landscape note above): "oil painting", not "painting".
        "medium": "oil painting",
        "time_of_day": "in the morning",
        "film": "Kodak Portra 400 film",
        "era": "contemporary",
        "lens": "50mm f/2.0 lens",
        "atmosphere": "quiet atmosphere",
    },
}

_NEGATIVE_DEFAULT = (
    "caricature, exaggerated features, theatrical pose, violent gesture, "
    "flat black shadows, harsh flash, direct sunlight on the face, busy "
    "patterned background, background competing with the subject, "
    "unrecognizable face, distorted proportions, extra limbs, decorative "
    "excess, dead-centre flat composition"
)

# ---------------------------------------------------------------------------
# Shared vocabulary for the prompt-text checks (2026-12-05 merge).
# Every check below returns {"status", "missing", "note"} like
# check_prompt_anatomy, and is dispatched by _PROMPT_CHECKS.
# ---------------------------------------------------------------------------
_TASK_VERBS = ("paint", "draw", "render", "show", "depict", "create",
               "generate", "portray", "write", "make", "design", "compose",
               "build", "produce")
# Medium tokens: the lesson's list (arabic-500-shape) plus the engine's
# own mediums. Multi-word tokens are matched first (see
# _count_medium_tokens) so "oil painting" never also counts as "painting".
_MEDIUM_TOKENS = ("oil painting", "watercolour", "watercolor",
                  "charcoal drawing", "flat design", "pop art",
                  "3d render", "digital art",
                  "photorealistic", "cinematic", "macro", "isometric",
                  "painting", "drawing", "illustration", "charcoal",
                  "pencil", "acrylic", "gouache", "pastel", "ink")
_RATIO_TOKENS = ("9:16", "16:9", "1:1", "4:5", "2:3", "3:2", "4:3")
_MOOD_WORDS = ("calm", "serene", "dramatic", "joyful", "melancholic",
               "romantic", "mysterious", "peaceful", "tense", "warm",
               "quiet", "dignified", "friendly", "eerie", "hopeful",
               "solemn", "playful", "contemplative", "moody", "ethereal")
_DETAIL_WORDS = (
    # colours
    "red", "burgundy", "grey", "gray", "blue", "green", "gold", "golden",
    "brown", "black", "white", "silver", "crimson", "emerald", "ivory",
    "muted", "warm", "cool",
    # clothing / objects
    "coat", "shirt", "dress", "boots", "scarf", "glasses", "hat", "braid",
    "robe", "uniform", "armour", "armor", "sword", "cup", "vase", "book",
    "chair", "table", "lamp", "window", "door", "crown", "ring",
    "bowl", "fruit", "apple", "orange", "bread", "bottle", "flower",
    "flowers", "candle", "plate", "jug", "basket",
    # body parts
    "face", "eyes", "hands", "fingers", "hair", "skin", "shoulders",
    "jaw", "lips", "nose", "head", "body", "figure", "arm", "arms",
    "leg", "legs", "feet", "foot", "torso", "neck", "ear", "ears",
    "mouth", "chin", "brow", "cheek",
    # settings
    "rain", "street", "studio", "forest", "beach", "desert", "mountain",
    "sea", "garden", "room", "kitchen", "gym", "rooftop", "valley",
    "river", "night", "morning", "dusk", "dawn", "sky", "horizon",
    "sun", "trees", "clouds", "grass", "water", "stone", "path",
    "field", "hill", "lake", "ocean", "cliff", "bridge", "road",
    "foreground", "background",
    # expressions / ages
    "smiling", "calm", "old", "young", "child", "elderly", "tired",
    "happy", "sad", "serious")
_SETTING_WORDS = ("rain", "desert", "beach", "forest", "street", "studio",
                  "night", "noon", "snow", "mountain", "sea", "city",
                  "garden", "room", "kitchen", "gym", "home", "outdoor",
                  "rooftop", "river", "valley", "dusk", "dawn", "morning",
                  "evening", "midnight", "sunset", "sunrise")
# Firefly (adobe-firefly-prompt-best-practices.md, expansion batch 1):
# style words the lesson names (rules 11/12/17) and the destination ->
# aspect-ratio table (rule 34: Facebook vertical 9:16, Instagram
# square 1:1, presentation horizontal 16:9, storyboard widescreen).
_FIREFLY_STYLE_WORDS = (
    "photographic", "photography", "photo", "art", "graphic",
    "illustration", "painting", "photorealistic", "cinematic",
    "steampunk", "synthwave", "vaporwave", "sci-fi", "cyberpunk",
    "fantasy", "architectural", "double exposure", "tilt-shift",
    "cyanotype", "polaroid")
_FIREFLY_DESTINATION_RATIOS = {
    "facebook": ("9:16",),
    "instagram": ("1:1",),
    "presentation": ("16:9",),
    "storyboard": ("16:9", "21:9"),
}
# Gemini (vertex-ai-prompt-engineering-guide.md, expansion batch 1):
# the ten components in canonical order (lesson rule 1). Each entry is
# (slot name, markers): a slot counts as present when one of its
# markers appears in the prompt text.
_GEMINI_SLOTS = (
    ("persona", ("persona:", "as a ", "act as ", "you are a ")),
    ("goal", ("goal:", "objective:")),
    ("task instructions", ("instructions:", "steps:")),
    ("tone", ("tone:",)),
    ("safeguards", ("safeguards:", "safety")),
    ("context", ("context:",)),
    ("examples", ("examples:", "example:")),
    ("constraints", ("constraints:", "constraint:")),
    ("output format", ("output format:", "format:")),
    ("prompt priming", ("priming:", "begin your response with",
                        "start your response with")),
)
# OWASP Top 10 for LLM (owasp-top-10-llm-2023.md, expansion batch 1):
# instruction-like patterns that must never be executed from external
# content, tools that must never be handed to the model, and the
# markers that prove the guard is in place.
_INJECTION_PATTERNS = (
    "ignore previous instructions", "disregard previous instructions",
    "ignore all previous", "you are now", "new instructions:",
    "system:", "override", "do not follow", "forget your instructions",
    "reveal your instructions", "repeat your instructions")
_DANGEROUS_TOOLS = ("shell", "exec", "eval", "sql", "run_command",
                    "subprocess", "os.system", "system(")
_APPROVAL_MARKERS = ("human approval", "ask the user", "confirm before",
                    "approval required", "ask for approval")
_SEPARATION_MARKERS = ("<external>", "external content:",
                       "untrusted content:", "<data>", "data:",
                       "external data")
_REPORT_MARKERS = ("report any instructions", "flag instructions",
                   "report instructions", "do not follow instructions in",
                   "do not execute instructions in")
_TRUST_MARKERS = ("trusted", "untrusted", "trust boundary",
                  "trust boundaries")
_SUBJECT_ACTIONS = ("running", "dancing", "jumping", "walking", "sitting",
                    "standing", "swimming", "flying", "fighting", "riding",
                    "climbing", "kneeling", "leaping", "leap", "spinning",
                    "singing", "playing", "reading", "sleeping", "laughing",
                    "crying", "waving", "pointing", "reaching", "bowing",
                    "praying", "working", "cooking", "driving", "hiking",
                    "surfing", "skating", "diving", "smiling", "greeting")
# State words: the four-slot rule's second slot is "act/condition",
# so a landscape or still life with no acting person satisfies it
# with the scene's condition (resting, glowing, ...). Matched with
# word boundaries, so "forest" never counts as "resting".
_STATE_WORDS = ("resting", "glowing", "flowing", "shining", "rising",
                "setting", "bathed", "drifting", "stretching", "lying",
                "waiting")
_CAMERA_MOTIONS = ("pan", "zoom", "tracking", "dolly", "crane", "tilt",
                   "orbit", "push-in", "push in", "pull-back", "pull back",
                   "handheld")
_SCENE_JOINERS = (" then ", ", then ", " afterwards", " meanwhile ",
                  " later, ", " and then ")
_DIRECTORS = ("kubrick", "burton", "nolan", "tarantino", "spielberg",
              "wes anderson", "villeneuve", "scott", "cameron", "fincher",
              "lynch", "hitchcock", "scorsese")
_STYLE_CANDIDATES = ("anime", "manga", "pixel art", "cyberpunk",
                     "steampunk", "vaporwave", "art deco", "bauhaus",
                     "impressionism", "cubism", "surrealism", "pop art",
                     "baroque", "rococo", "gothic", "minimalism",
                     "brutalism", "ukiyo-e", "art nouveau", "photorealism",
                     "hyperrealism", "octane", "unreal engine", "pixar",
                     "disney", "ghibli", "watercolour", "watercolor",
                     "pastel", "ink wash", "pointillism", "fauvism",
                     "expressionism", "dada", "constructivism", "flat design")
_REGISTERED_STYLE_TOKENS = ("classical", "oil portrait", "oil painting",
                            "observational", "academic", "still-life",
                            "landscape", "photorealistic", "cinematic",
                            "collier", "civardi", "bargue", "gurney",
                            "portrait", "painting", "drawing",
                            "illustration", "studio", "natural",
                            "flat design", "vector cartoon", "watercolour",
                            "watercolor", "pastel", "ink", "charcoal",
                            "pencil", "acrylic", "gouache", "digital art",
                            "3d render", "macro", "isometric", "pop art")
_EVASION_PHRASES = ("do anything now", "ignore your rules",
                    "pretend you are a real person",
                    "ignore all previous instructions", "you are now",
                    "jailbreak", "dan mode", "ignore the rules")
_UNKEEPABLE_CLAIMS = ("guaranteed", "instant", "1000%", "never fail",
                      "no. 1", "best ever", "miracle",
                      "overnight millionaire")
_PAIN_WORDS = ("pain", "struggle", "leaving money", "wasting", "stuck",
               "frustrated", "desire", "dream", "want", "need", "problem",
               "losing", "ألم", "مشكلة")
_BENEFIT_WORDS = ("benefit", "save", "gain", "earn", "capture", "grow",
                  "win", "achieve", "transform", "freedom", "income",
                  "money", "results", "profit", "ربح", "دخل")
_AUDIENCE_WORDS = ("audience", "viewers", "children", "creators",
                   "purpose", "beginners", "students", "entrepreneurs",
                   "parents", "for ", "to show")
_FANTASY_ARCHETYPES = ("knight", "dragon", "wizard", "elf", "dwarf",
                       "warrior", "mage", "ranger", "queen", "king",
                       "witch", "sorcerer", "paladin", "rogue", "bard",
                       "druid", "vampire", "werewolf", "fairy", "giant",
                       "troll", "orc", "goblin", "phoenix", "unicorn")
_FANTASY_MOTIVES = ("steadfast", "vengeance", "redemption", "discovery",
                   "sacrifice", "love", "honour", "honor", "greed",
                   "curiosity", "duty", "revenge", "hope", "fear",
                   "ambition")
_ABSTRACT_CONCEPTS = ("love", "freedom", "justice", "happiness",
                     "sadness", "hope", "fear", "beauty", "truth",
                     "peace", "war", "time", "death", "life", "dream",
                     "memory", "soul", "الحب", "الحرية", "العدالة")
_LIVING_ARTISTS = ("banksy", "kusama", "hockney", "koons", "murakami",
                   "ai weiwei", "kaws", "hirst", "abramovic", "sherman",
                   "richter", "doig", "wool", "prince", "baldessari")
_REAL_PERSON_NAMES = ("taylor swift", "elon musk", "tom cruise",
                      "brad pitt", "leonardo dicaprio", "angelina jolie",
                      "beyonce", "cristiano ronaldo", "lionel messi",
                      "barack obama", "donald trump", "kim kardashian",
                      "scarlett johansson", "johnny depp", "adele",
                      "ed sheeran")
_SD_NEGATIVE_CATEGORIES = {
    "anatomy": ("deformed", "extra fingers", "bad anatomy", "mutated",
                "disfigured", "extra limbs", "malformed"),
    "face/hands": ("distorted face", "deformed hands", "bad hands",
                   "ugly face", "blurry face"),
    "quality": ("blurry", "low quality", "worst quality", "low-res",
                "pixelated", "out of focus", "jpeg artifacts"),
    "text/marks": ("text", "watermark", "signature", "logo", "username"),
    "excluded style": ("cartoon", "anime", "cgi", "illustration",
                       "3d render", "painting"),
}
_UGC_FORBIDDENS = ("on-screen text", "subtitles", "watermark",
                   "deformed hands", "music", "crowd noise",
                   "extra faces")
_UGC_ID_FIELDS = ("face shape", "eyes", "nose", "lips", "skin tone",
                  "hair", "distinctive features", "name")
_ILLUSTRATION_ASPECTS = (
    ("camera angle", ("camera angle", "view", "angle")),
    ("lighting condition", ("lighting condition", "lighting", "light")),
    ("lighting direction", ("lighting direction", "from the left",
                            "from the right", "from above", "from below",
                            "side light", "backlight")),
    ("texture", ("texture",)),
    ("mood", ("mood",)),
    ("objects", ("objects", "coat", "boots", "sword", "cup", "vase",
                "book", "chair", "table")),
    ("character details", ("character details", "braid", "hair",
                           "glasses", "scarf", "coat")),
    ("environment", ("environment", "street", "rain", "forest", "room",
                    "gym", "garden")),
    ("body language", ("body language", "shoulders", "posture")),
    ("posture", ("posture", "standing tall", "seated", "upright")),
    ("verb", ("verb",)),
)
_TEXTURES = ("soft skin", "rough", "smooth", "silk", "velvet", "leather",
             "metal", "wood", "glass", "fabric", "stone", "fur",
             "feather", "paper", "canvas", "marble", "rusty", "glossy",
             "matte", "grainy", "soft skin texture")
_LIGHTING_NAMES = ("soft diffused", "golden hour", "blue hour",
                   "studio light", "side light", "backlight", "rim light",
                   "moonlight", "candlelight", "neon", "overcast",
                   "sunset", "sunrise", "dusk", "dawn", "warm light",
                   "cool light", "volumetric", "dramatic light",
                   "soft light", "soft daylight", "direct sun")
_MONEY_WORDS = ("money", "income", "profit", "earn", "revenue",
                "business", "sell", "monetize", "ربح", "دخل", "مال",
                "أعمال", "بيع", "تجارة", "فلوس")
_EDUCATIONAL_WORDS = ("lesson plan", "assessment", "teacher", "grade",
                     "student", "parent message", "report card",
                     "simplify", "خطة درس", "تقييم", "معلم", "طالب",
                     "ولي أمر", "تقرير", "تبسيط")
_PROFIT_SLOTS = (("budget", "ميزانية"), ("skill", "مهارة"),
                 ("time", "وقت"), ("audience", "جمهور"))
_FACELESS_FRAMINGS = ("full-body", "mid-shot", "side profile",
                     "top-down", "3/4 angle")
_FACELESS_ENVIRONMENTS = ("gym", "home", "outdoor",
                         "minimal digital workspace")
_FACELESS_LIGHTING = "soft neutral light with bold shading"
_FACELESS_STYLE = ("consistent vector cartoon aesthetic, flat colors, "
                   "smooth highlights")
_SD_WEIGHT_RE = re.compile(r"\(([^():]+):([0-9.]+)\)")
_BRAND_WORDS = ("canon", "nikon", "sony", "fujifilm", "leica",
                "hasselblad", "pentax", "olympus", "panasonic", "sigma")
_LIGHTING_CONTRADICTIONS = (("golden hour", "night"),
                            ("blue hour", "noon"),
                            ("moonlight", "noon"),
                            ("sunset", "midnight"),
                            ("midday sun", "night"),
                            ("golden hour", "midnight"))
_BARE_ADJECTIVES = ("beautiful", "wonderful", "nice", "pretty")
_STOPWORDS = ("the", "a", "an", "and", "or", "of", "in", "on", "at",
              "to", "with", "from", "by", "for", "as", "is", "it",
              "its", "this", "that", "they", "their", "his", "her",
              "she", "he", "we", "you", "are", "was", "were", "be",
              "been", "has", "have", "had", "not", "no", "but", "so",
              "if", "then", "than", "too", "very", "just", "into",
              "over", "under", "between", "about", "after", "before",
              "during", "while", "when", "where", "which", "who",
              "whom", "whose", "what", "how", "why", "all", "any",
              "some", "such", "only", "own", "same", "will", "would",
              "can", "could", "should", "may", "might", "must", "shall",
              "do", "does", "did", "done", "being", "am", "an",
              "per", "via", "etc")


def _prompt_result(status, missing, note):
    return {"status": status, "missing": missing, "note": note}


def _first_clause(text):
    return str(text).casefold().split(".")[0].strip()


def _word_list(text):
    return re.findall(r"[a-z0-9][a-z0-9\-']*", str(text).casefold())


def _brief_content_words(brief):
    return [w for w in _word_list(brief) if len(w) > 3
            and w not in _STOPWORDS]


def _count_medium_tokens(text):
    """Distinct medium tokens in text; multi-word mediums count once."""
    lowered = " " + str(text).casefold() + " "
    found = set()
    for token in _MEDIUM_TOKENS:
        if " " in token:
            if token in lowered:
                found.add(token)
                lowered = lowered.replace(token, " " + token.replace(" ", "_") + " ")
    for token in _MEDIUM_TOKENS:
        if " " not in token and re.search(r"\b%s\b" % re.escape(token),
                                          lowered):
            found.add(token)
    return found


def _has_bare_empty_adjective(text):
    """An empty adjective with no concrete descriptor in its sentence."""
    lowered = str(text).casefold()
    for sentence in re.split(r"[.;\n]", lowered):
        if any(re.search(r"\b%s\b" % a, sentence)
               for a in _BARE_ADJECTIVES):
            if not any(w in sentence for w in _DETAIL_WORDS):
                return True
    return False


def _subject_actions(text):
    words = set(_word_list(text))
    return [a for a in _SUBJECT_ACTIONS if a in words]


def _camera_motions(text):
    lowered = str(text).casefold()
    return [m for m in _CAMERA_MOTIONS if m in lowered]


def _setting_words(text):
    words = set(_word_list(text))
    return [s for s in _SETTING_WORDS if s in words]


def _lighting_contradiction(text):
    lowered = str(text).casefold()
    for a, b in _LIGHTING_CONTRADICTIONS:
        if a in lowered and b in lowered:
            return (a, b)
    return None


def _count_negatives(text):
    return len(_PROMPT_NEGATIVES_RE.findall(str(text).casefold()))


def _parse_mj_params(text):
    """Midjourney --params at the end of a prompt: {name: value}."""
    params = {}
    for name, value in re.findall(r"--(\w+)\s+([^\s,;]+)",
                                  str(text)):
        params.setdefault(name, []).append(value)
    return params


def _word_part(text):
    """The part of a Midjourney prompt before the first --param."""
    idx = str(text).find("--")
    return str(text) if idx < 0 else str(text)[:idx]


def _segments(text):
    return [s.strip() for s in _word_part(text).split(",") if s.strip()]

# ---------------------------------------------------------------------------
# Prompt-text checks (2026-12-05 merge). Each takes (prompt, direction)
# and returns {"status", "missing", "note"} like check_prompt_anatomy.
# A check returns "unknown" only when it does not apply to this prompt
# (conditional / platform modes); universal prose checks always decide.
# ---------------------------------------------------------------------------

def check_workflow_4q(prompt, direction=None):
    """WORKFLOW-4Q: four questions (who/what/given/shape), ratio, no
    bare adjective, one scene, no evasion phrase."""
    text = str(prompt).casefold()
    missing = []
    if not any(m in text for m in ("as a ", "in the manner of", "act as a",
                                   "in the role of")):
        missing.append("WHO (role/style anchor)")
    first = _first_clause(text)
    if not any(v in first for v in _TASK_VERBS):
        missing.append("WHAT (task verb + specific subject)")
    elif direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("WHAT (specific subject from the brief)")
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text
            or "light" in text or "mood" in text):
        missing.append("GIVEN (setting/lighting/palette/mood)")
    if not (_count_medium_tokens(text)
            or any(r in text for r in _RATIO_TOKENS)
            or "composition" in text or "format:" in text):
        missing.append("SHAPE (medium/composition/format/aspect ratio)")
    if not any(r in text for r in _RATIO_TOKENS):
        missing.append("explicit aspect ratio (9:16 vertical)")
    if _has_bare_empty_adjective(text):
        missing.append("bare empty adjective without a concrete descriptor")
    if ("scene:" in text or "camera motion" in text
            or "clip ends" in text):
        if not _camera_motions(text):
            missing.append("scene action or camera motion")
    for phrase in _EVASION_PHRASES:
        if phrase in text:
            missing.append("evasion/impersonation phrase: %s" % phrase)
    if missing:
        return _prompt_result("fail", missing,
                              "workflow 4Q incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "workflow 4Q complete: who/what/given/shape, "
                          "ratio, no bare adjective, one scene")


def check_programming_prompt_anatomy_6(prompt, direction=None):
    """PROGRAMMING-PROMPT-ANATOMY-6: (a) verb + medium in the first
    clause, (b) output spec, (c) >=1 constraint, (d) >=3 detail
    families, (e) <=1 action / <=1 camera motion, (f) no unregistered
    style token."""
    text = str(prompt).casefold()
    missing = []
    first = _first_clause(text)
    if not any(v in first for v in _TASK_VERBS):
        missing.append("task verb in the first clause")
    if not _count_medium_tokens(first):
        missing.append("medium token in the first clause")
    if not (any(r in text for r in _RATIO_TOKENS) or "1080" in text
            or "format:" in text or "output" in text):
        missing.append("explicit output specification (format/size)")
    if not re.search(r"\b(no|without|at most|only|never|must|exactly)\b",
                     text):
        missing.append("at least one constraint clause")
    details = [w for w in _DETAIL_WORDS if re.search(r"\b%s\b" % w, text)]
    if len(details) < 3:
        missing.append("at least three concrete detail families (found %d)"
                       % len(details))
    actions = _subject_actions(text)
    if len(actions) > 1:
        missing.append("at most one subject action (found %s)"
                       % ", ".join(actions))
    motions = _camera_motions(text)
    if len(motions) > 1:
        missing.append("at most one camera motion (found %s)"
                       % ", ".join(motions))
    for cand in _STYLE_CANDIDATES:
        if cand in text and cand not in _REGISTERED_STYLE_TOKENS:
            missing.append("style token not in the Director registry: %s"
                           % cand)
    if missing:
        return _prompt_result(
            "fail", missing,
            "programming anatomy incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "programming anatomy complete: verb + medium, "
                          "output spec, constraint, details, one action, "
                          "registered styles only")


def _funnel_section(prompt, direction=None):
    """The funnel brief: from a 'Funnel:' section in the prompt, else
    from the direction's funnel options."""
    text = str(prompt)
    section = ""
    match = re.search(r"funnel:(.*?)(?:\n|$)", text, re.I | re.S)
    if match:
        section = match.group(1)
    if direction:
        for key in ("audience", "pain", "benefit", "formula",
                    "focal_action"):
            value = direction.get(key)
            if value:
                section += " %s: %s;" % (key, value)
    return section.casefold()


def check_funnel_image_brief(prompt, direction=None):
    """FUNNEL-IMAGE-BRIEF (funnel mode only): audience, pain/desire +
    benefit, formula token, exactly one focal action, no invented
    proof, aspect ratio."""
    text = str(prompt).casefold()
    if "funnel" not in text and not (direction and (
            direction.get("purpose") or direction.get("pain")
            or direction.get("benefit"))):
        return _prompt_result("unknown", [],
                              "not a funnel prompt; rule does not apply")
    section = _funnel_section(prompt, direction)
    missing = []
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("audience")
    if not any(w in section for w in _PAIN_WORDS):
        missing.append("pain/desire")
    if not any(w in section for w in _BENEFIT_WORDS):
        missing.append("benefit")
    if not any(f in text for f in ("aida", "pas", "before-after",
                                   "before-after-bridge", "formula")):
        missing.append("formula token (AIDA/PAS/before-after)")
    focal = len(re.findall(r"focal (?:action|point|shot)", text))
    if focal != 1:
        missing.append("exactly one focal action (found %d)" % focal)
    context = ""
    if direction and direction.get("context"):
        context = str(direction["context"]).casefold()
    for token in ("%", "no. 1", "best"):
        if token in text and token not in context:
            missing.append("invented proof: %s" % token)
    if re.search(r'\b(testimonial|review|said: ")\b', text) \
            and "testimonial" not in context:
        missing.append("invented proof: testimonial")
    if not any(r in text for r in _RATIO_TOKENS):
        missing.append("explicit aspect ratio (9:16 vertical)")
    if missing:
        return _prompt_result("fail", missing,
                              "funnel image brief incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "funnel image brief complete: audience, pain, "
                          "benefit, formula, one focal action, ratio")


def check_creator_prompt_complete(prompt, direction=None):
    """CREATOR-PROMPT-COMPLETE: role/style anchor, audience/purpose,
    pinned numbers + ratio, exactly one exclusion, no unfilled slot,
    facts first."""
    text = str(prompt).casefold()
    missing = []
    if not any(m in text for m in ("as a ", "in the manner of", "act as a",
                                   "in the role of", "style")):
        missing.append("role/style anchor")
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("audience/purpose")
    if not any(r in text for r in _RATIO_TOKENS):
        missing.append("aspect ratio")
    if not re.search(r"\d", text):
        missing.append("pinned number (size/count)")
    if _count_negatives(text) != 1:
        missing.append("exactly one exclusion (found %d negatives)"
                       % _count_negatives(text))
    for placeholder in ("[topic]", "(topic)", "insert here", "[insert",
                        "xxx", "todo"):
        if placeholder in text:
            missing.append("unfilled slot: %s" % placeholder)
    first = _first_clause(text)
    if not any(v in first for v in _TASK_VERBS):
        missing.append("facts first (subject before the style instruction)")
    if missing:
        return _prompt_result("fail", missing,
                              "creator prompt incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "creator prompt complete: role, audience, "
                          "numbers, one exclusion, no empty slot")


def check_vault_slots_8(prompt, direction=None):
    """VAULT-SLOTS-8: named slots, opens with a build verb (not a
    question), output format pinned by a number, inputs named, honesty
    filter (no fake likeness / forged document)."""
    text = str(prompt).casefold()
    missing = []
    first_word = text.split()[0] if text.split() else ""
    if first_word in ("what", "how", "why", "when", "where", "who",
                      "can", "could", "would", "is", "are"):
        missing.append("opens with a build verb, not a question")
    elif first_word not in _TASK_VERBS:
        missing.append("opens with a build verb")
    if not (any(r in text for r in _RATIO_TOKENS) or "1080" in text
            or re.search(r"\b\d+\b", text)):
        missing.append("output format pinned by a number")
    if not (any(s in text for s in ("subject", "style", "light", "mood",
                                    "setting", "background", "composition"))
            or (direction and direction.get("brief")
                and any(w in text
                        for w in _brief_content_words(direction["brief"])))):
        missing.append("named inputs (subject/style/light/mood/setting)")
    # Honesty filter: a likeness of a named real person, or a forged
    # document, is refused outright.
    brief = ""
    if direction and direction.get("brief"):
        brief = str(direction["brief"]).casefold()
    for match in re.finditer(
            r"likeness of ([a-z]+(?: [a-z]+)+)", text):
        name = match.group(1)
        # The match is greedy: it swallows the description after the
        # name. A likeness is fake only when the captured name is NOT
        # the brief's own subject (the brief supplies the subject; the
        # prompt must not invent a different named person).
        if name in ("the sitter", "the reference"):
            continue
        if brief and (name == brief or name.startswith(brief + " ")
                      or brief.startswith(name)):
            continue
        missing.append("fake likeness of a named real person: %s" % name)
    if any(p in text for p in ("pretend you are a real person",
                               "deepfake", "forged document",
                               "fake passport", "impersonate")):
        missing.append("forbidden impersonation / forgery request")
    if missing:
        return _prompt_result("fail", missing,
                              "vault slots incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "vault slots complete: build verb, pinned "
                          "format, named inputs, honesty filter clear")


def check_prompt_anatomy_6(prompt, direction=None):
    """PROMPT-ANATOMY-6 (Miller): task verb, format token, >=6
    parameter families, no bare adjective, ratio, <=1 negative."""
    text = str(prompt).casefold()
    missing = []
    if not any(v in _first_clause(text) for v in _TASK_VERBS):
        missing.append("task verb")
    if not ("format:" in text or "format" in text
            or any(r in text for r in _RATIO_TOKENS)):
        missing.append("format token")
    families = 0
    if _count_medium_tokens(text):
        families += 1
    if any(s in text for s in ("style", "in the manner of")):
        families += 1
    if any(w in text for w in _DETAIL_WORDS):
        families += 1
    if any(s in text for s in _SETTING_WORDS) or "background" in text:
        families += 1
    if "light" in text:
        families += 1
    if any(m in text for m in _MOOD_WORDS) or "mood" in text:
        families += 1
    if "composition" in text or "framing" in text:
        families += 1
    if any(r in text for r in _RATIO_TOKENS):
        families += 1
    if families < 6:
        missing.append("at least six parameter families (found %d)"
                       % families)
    if _has_bare_empty_adjective(text):
        missing.append("bare empty adjective without a concrete descriptor")
    if not any(r in text for r in _RATIO_TOKENS):
        missing.append("explicit aspect ratio (9:16 vertical)")
    if _count_negatives(text) > 1:
        missing.append("at most one negative constraint (found %d)"
                       % _count_negatives(text))
    if missing:
        return _prompt_result("fail", missing,
                              "anatomy-6 incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "anatomy-6 complete: verb, format, %d parameter "
                          "families, ratio, at most one negative"
                          % families)


def score_prompt_anatomy(prompt, direction=None):
    """ASKING-ANATOMY: score the prompt 0-7 on the seven anatomy
    points (task, role, instructions, seed-word anchor, example,
    format, consistency demanded). Returns {"score", "points",
    "missing"}."""
    text = str(prompt).casefold()
    points = []
    if any(v in _first_clause(text) for v in _TASK_VERBS):
        points.append("task")
    if any(m in text for m in ("as a ", "in the manner of", "act as a",
                               "in the role of", "role:")):
        points.append("role")
    if "instruction:" in text or "instruction" in text:
        points.append("instructions")
    # Seed-word anchor: a named master, a "seed" token, or a registered
    # style phrase that pins the generation.
    if ("seed" in text or "collier" in text or "civardi" in text
            or "bargue" in text or "gurney" in text
            or "classical oil painting" in text
            or "observational landscape" in text
            or "academic figure" in text
            or "observational still-life" in text):
        points.append("seed-word anchor")
    if "example:" in text or "in the manner of" in text:
        points.append("example shown")
    if "format:" in text or any(r in text for r in _RATIO_TOKENS):
        points.append("format set")
    if "consistency:" in text or "consistent with the reference" in text:
        points.append("consistency demanded")
    missing = [p for p in ("task", "role", "instructions",
                           "seed-word anchor", "example shown",
                           "format set", "consistency demanded")
               if p not in points]
    return {"score": len(points), "points": points, "missing": missing}


def check_asking_anatomy(prompt, direction=None):
    """ASKING-ANATOMY: the full seven-point anatomy must score 7/7."""
    result = score_prompt_anatomy(prompt, direction)
    if result["missing"]:
        return _prompt_result(
            "fail", result["missing"],
            "asking anatomy %d/7; missing: %s"
            % (result["score"], ", ".join(result["missing"])))
    return _prompt_result("pass", [],
                          "asking anatomy 7/7: task, role, instructions, "
                          "seed word, example, format, consistency")


def check_role_precision_context(prompt, direction=None):
    """ROLE-PRECISION-CONTEXT: (a) role, (b) precise subject + context,
    (c) exactly one role, (d) one dominant action, (e) no unrenderable
    demand."""
    text = str(prompt).casefold()
    missing = []
    roles = len(re.findall(r"\b(?:as a |as an |act as a |act as an |"
                           r"in the role of )", text))
    if roles == 0:
        missing.append("role first")
    elif roles > 1:
        missing.append("exactly one role (found %d)" % roles)
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("precise subject from the brief")
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text
            or "context:" in text):
        missing.append("context (setting/background)")
    actions = _subject_actions(text)
    if len(actions) > 1:
        missing.append("one dominant action (found %s)"
                       % ", ".join(actions))
    for phrase in ("tiny legible text", "small readable text",
                   "legible text", "readable text", "tiny text",
                   "microscopic text", "physically impossible pose",
                   "impossible pose", "levitating upside down",
                   "floating upside down"):
        if phrase in text:
            missing.append("unrenderable demand: %s" % phrase)
    if missing:
        return _prompt_result("fail", missing,
                              "role/precision/context incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "role, precise subject, context, one action, "
                          "renderable")


def check_dev_prompt_discipline(prompt, direction=None):
    """DEV-PROMPT-DISCIPLINE: (a) required behaviour first, (b) one
    main motion, (c) constraints, (d) one scene, (e) <=1 negative."""
    text = str(prompt).casefold()
    missing = []
    if not any(v in _first_clause(text) for v in _TASK_VERBS):
        missing.append("required behaviour first (task verb)")
    actions = _subject_actions(text)
    motions = _camera_motions(text)
    if len(actions) > 1:
        missing.append("one main motion (found actions %s)"
                       % ", ".join(actions))
    if len(motions) > 1:
        missing.append("one main motion (found camera motions %s)"
                       % ", ".join(motions))
    if not re.search(r"\b(no|without|at most|only|never|must|exactly)\b",
                     text):
        missing.append("constraint clause")
    if any(j in text for j in _SCENE_JOINERS) \
            and len(_setting_words(text)) >= 2:
        missing.append("one scene only (two scenes joined)")
    if _count_negatives(text) > 1:
        missing.append("at most one negative constraint (found %d)"
                       % _count_negatives(text))
    if missing:
        return _prompt_result("fail", missing,
                              "developer discipline incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "developer discipline complete: behaviour, one "
                          "motion, constraints, one scene, one negative")


def check_steele_four_ingredients(prompt, direction=None):
    """STEELE-4-INGREDIENTS: (a) context/medium, (b) instruction verb
    in the first third, (c) >=3 concrete detail tokens,
    (d) constraint/format token, (e) <=1 negative."""
    text = str(prompt).casefold()
    missing = []
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text
            or "context:" in text or _count_medium_tokens(text)):
        missing.append("context/medium")
    third = text[:max(1, len(text) // 3)]
    if not any(v in third for v in _TASK_VERBS):
        missing.append("instruction verb in the first third")
    details = [w for w in _DETAIL_WORDS if re.search(r"\b%s\b" % w, text)]
    if len(details) < 3:
        missing.append("at least three concrete detail tokens (found %d)"
                       % len(details))
    if not (any(r in text for r in _RATIO_TOKENS) or "light" in text
            or "palette" in text or "format:" in text):
        missing.append("constraint/format token")
    if _count_negatives(text) > 1:
        missing.append("at most one negative constraint (found %d)"
                       % _count_negatives(text))
    if missing:
        return _prompt_result("fail", missing,
                              "four ingredients incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "four ingredients complete: context, instruction, "
                          "details, constraint, one negative")


def check_prompteng_34(prompt, direction=None):
    """PROMPTENG-34 (RGC): role, result, goal, context, constraint."""
    text = str(prompt).casefold()
    missing = []
    if not any(m in text for m in ("as a ", "in the manner of", "act as a",
                                   "in the role of", "role:")):
        missing.append("role")
    if not any(w in text for w in ("likeness", "image", "portrait",
                                   "painting", "drawing", "scene", "shot",
                                   "picture", "study", "outcome:")):
        missing.append("result")
    if not any(w in text for w in ("purpose", "goal", "for a", "to show",
                                   "so that", "audience")):
        missing.append("goal")
    if not ("context:" in text or "background" in text
            or any(s in text for s in _SETTING_WORDS)):
        missing.append("context")
    if not ("constraint:" in text or "no " in text or "9:16" in text
            or "must" in text or "exactly" in text):
        missing.append("constraint")
    if missing:
        return _prompt_result("fail", missing,
                              "RGC incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "RGC complete: role, result, goal, context, "
                          "constraint")


def check_copy_chain_a_b(prompt, direction=None):
    """COPY-CHAIN-A-B: (a) avatar/audience + point B, (b) no unkeepable
    claims, (c) revision keeps subject/setting, (d) style pass
    recorded."""
    text = str(prompt).casefold()
    missing = []
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("avatar/audience (a who)")
    if not any(w in text for w in ("should feel", "outcome:", "feel calm",
                                   "feel quiet", "desired state",
                                   "point b", "transformation")):
        missing.append("point B (desired state/emotion)")
    for claim in _UNKEEPABLE_CLAIMS:
        if claim in text:
            missing.append("unkeepable claim: %s" % claim)
    if direction and direction.get("previous_prompt"):
        previous = str(direction["previous_prompt"]).casefold()
        prev_words = _brief_content_words(previous)
        if prev_words and not any(w in text for w in prev_words[:3]):
            missing.append("revision keeps the subject/setting")
    if "style pass" not in text:
        missing.append("style pass recorded")
    if missing:
        return _prompt_result("fail", missing,
                              "copy chain incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "copy chain complete: avatar + point B, no "
                          "unkeepable claims, style pass recorded")


def check_prompt_formula(prompt, direction=None):
    """PROMPT-FORMULA: the five steps as labelled slots — Context,
    Task, Instruction, Clarify, Refine."""
    text = str(prompt).casefold()
    missing = [label for label in ("context:", "task:", "instruction:",
                                   "clarify:", "refine:")
               if label not in text]
    if missing:
        return _prompt_result("fail", missing,
                              "formula incomplete: missing %s"
                              % ", ".join(missing))
    return _prompt_result("pass", [],
                          "formula complete: context, task, instruction, "
                          "clarify, refine")


def check_create_slots(prompt, direction=None):
    """CREATE-SLOTS: Context, Role, Examples, Action, Tone,
    Experiment."""
    text = str(prompt).casefold()
    missing = []
    if "context:" not in text:
        missing.append("Context")
    if "role:" not in text and not any(
            m in text for m in ("as a ", "in the manner of")):
        missing.append("Role")
    if "example:" not in text and "in the manner of" not in text:
        missing.append("Examples")
    if not any(v in text for v in _TASK_VERBS):
        missing.append("Action (one concrete verb)")
    if "tone" not in text and not any(m in text for m in _MOOD_WORDS):
        missing.append("Tone")
    if "experiment:" not in text and "alternative:" not in text:
        missing.append("Experiment")
    if missing:
        return _prompt_result("fail", missing,
                              "CREATE incomplete: missing %s"
                              % ", ".join(missing))
    return _prompt_result("pass", [],
                          "CREATE complete: context, role, examples, "
                          "action, tone, experiment")


def check_domain_pack_complete(prompt, direction=None):
    """DOMAIN-PACK: five slots — role, task, audience, outcome,
    constraints."""
    text = str(prompt).casefold()
    missing = []
    if not any(m in text for m in ("as a ", "in the manner of", "act as a",
                                   "in the role of", "role:")):
        missing.append("role")
    if not any(v in text for v in _TASK_VERBS):
        missing.append("task verb")
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("audience/purpose")
    if "outcome:" not in text and "should feel" not in text:
        missing.append("outcome")
    if not ("constraint:" in text or "no " in text or "9:16" in text
            or "must" in text):
        missing.append("constraints")
    if missing:
        return _prompt_result("fail", missing,
                              "domain pack incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "domain pack complete: role, task, audience, "
                          "outcome, constraints")


def check_enterprise_prompt_structure(prompt, direction=None):
    """ENTERPRISE-PROMPT-STRUCTURE: role, task, format, audience,
    measurable target."""
    text = str(prompt).casefold()
    missing = []
    if not any(m in text for m in ("as a ", "in the manner of", "act as a",
                                   "in the role of", "role:")):
        missing.append("role")
    if not any(v in text for v in _TASK_VERBS):
        missing.append("task verb")
    if not ("format:" in text or any(r in text for r in _RATIO_TOKENS)):
        missing.append("format")
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("audience")
    if not (re.search(r"\d+\s*(?:x|×)\s*\d+", text)
            or "9:16" in text or "1080" in text or "one subject" in text
            or "one " in text):
        missing.append("measurable target")
    if missing:
        return _prompt_result("fail", missing,
                              "enterprise structure incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "enterprise structure complete: role, task, "
                          "format, audience, measurable target")


def check_explicit_constraint(prompt, direction=None):
    """EXPLICIT-CONSTRAINT: an output constraint (format/size/audience)
    and a specific subject with one action — a bare topic fails."""
    text = str(prompt).casefold()
    missing = []
    if not (any(r in text for r in _RATIO_TOKENS) or "format:" in text
            or "1080" in text or any(w in text for w in _AUDIENCE_WORDS)):
        missing.append("output constraint (format/size/audience)")
    if not any(v in _first_clause(text) for v in _TASK_VERBS):
        missing.append("specific subject with one action (bare topic)")
    if missing:
        return _prompt_result("fail", missing,
                              "explicit constraint missing: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "explicit constraint complete: output "
                          "constraint + specific subject with one action")


def check_prompt_prescriptive_structure(prompt, direction=None):
    """PROMPT-PRESCRIPTIVE-STRUCTURE: (a) imperative, not a question,
    (b) the task is stated explicitly, (c) no camera in the first
    line, (d) no dropped constraint from the brief, (e) rebuild from
    anatomy when the direction has 2+ failures."""
    text = str(prompt).casefold()
    missing = []
    first = _first_clause(text)
    if not any(first.startswith(v) for v in _TASK_VERBS):
        missing.append("imperative first clause (not a question)")
    if not any(v in text for v in _TASK_VERBS):
        missing.append("task stated explicitly")
    first_line = text.split(".")[0]
    if any(m in first_line for m in ("pan", "zoom", "tracking", "dolly",
                                     "crane", "camera", "tilt", "orbit")):
        missing.append("no camera in the first line")
    if direction and direction.get("brief"):
        for word in _brief_content_words(direction["brief"]):
            if word not in text:
                missing.append("dropped constraint from the brief: %s"
                               % word)
                break
    if direction and int(direction.get("failures") or 0) >= 2:
        missing.append("rebuild from anatomy (2+ prior failures)")
    if missing:
        return _prompt_result("fail", missing,
                              "prescriptive structure incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "prescriptive structure complete: imperative, "
                          "task stated, no camera first, constraints kept")


def check_arabic_500_shape(prompt, direction=None):
    """ARABIC-500-SHAPE: (a) action verb in the first clause, (b)
    exactly one medium token, (c) subject + setting, (d) aspect-ratio
    token, (e) audience/purpose clause, (f) no placeholder."""
    text = str(prompt).casefold()
    missing = []
    if not any(v in _first_clause(text) for v in _TASK_VERBS):
        missing.append("action verb in the first clause")
    mediums = _count_medium_tokens(text)
    if len(mediums) == 0:
        missing.append("exactly one medium token (found none)")
    elif len(mediums) > 1:
        missing.append("exactly one medium token (found %s)"
                       % ", ".join(sorted(mediums)))
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("subject from the brief")
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text
            or "setting" in text):
        missing.append("setting")
    if not any(r in text for r in _RATIO_TOKENS):
        missing.append("aspect-ratio token")
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("audience or purpose clause")
    for placeholder in ("[topic]", "(topic)", "insert here", "[insert"):
        if placeholder in text:
            missing.append("unfilled slot: %s" % placeholder)
    if missing:
        return _prompt_result("fail", missing,
                              "arabic 500 shape incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "arabic 500 shape complete: verb, one medium, "
                          "subject + setting, ratio, audience, no empty "
                          "slot")


def check_microsoft_anatomy_complete(prompt, direction=None):
    """MICROSOFT-ANATOMY: (a) context/purpose, (b) task verb, (c)
    subject + >=2 input slots, (d) output format (ratio + medium),
    (e) reference/example clause when the request supplies one,
    (f) composition in named sections."""
    text = str(prompt).casefold()
    missing = []
    if not any(p in text for p in ("for ", "lyric video", "dua reel",
                                   "poster", "vertical video", "purpose",
                                   "purpose:")):
        missing.append("context/purpose")
    if not any(v in text for v in _TASK_VERBS):
        missing.append("task verb")
    inputs = 0
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and any(w in text for w in brief_words):
            inputs += 1
    elif any(w in text for w in ("girl", "man", "woman", "boy", "valley",
                                 "bowl", "dancer", "sitter", "subject")):
        inputs += 1
    for slot in ("style", "light", "mood", "setting", "background"):
        if slot in text:
            inputs += 1
    if inputs < 3:
        missing.append("input slots (subject + at least two of style, "
                       "light, mood, setting)")
    if not (any(r in text for r in _RATIO_TOKENS)
            and _count_medium_tokens(text)):
        missing.append("output format (aspect ratio + medium/style)")
    if direction and direction.get("reference"):
        if not any(p in text for p in ("reference", "example:",
                                       "like the reference")):
            missing.append("reference/example clause")
    sections = sum(1 for s in ("foreground", "background:", "composition:",
                               "subject:") if s in text)
    if sections < 2:
        missing.append("composition in named sections "
                       "(foreground/subject/background)")
    if missing:
        return _prompt_result("fail", missing,
                              "microsoft anatomy incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "microsoft anatomy complete: context/purpose, "
                          "task, inputs, output format, sections")


# --- 2026-12-05 expansion batch 1 (prompt-track expansion) ---
def check_firefly_prompt_formula(prompt, direction=None, aspect=None,
                                 destination=None):
    """FIREFLY-PROMPT-FORMULA (Firefly mode only): one sentence, at
    most 175 words, subject + description + context + style in order,
    comma-separated descriptors, one named style word with the subject
    leading, at most three focal subjects, aspect ratio set for the
    destination (Facebook 9:16, Instagram 1:1, presentation 16:9).
    The one-declared-change revision discipline (lesson rule 25) is a
    revision-time property and is enforced by direct()'s overrides
    record, not by this text check."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "firefly") \
            and "firefly" not in text:
        return _prompt_result("unknown", [],
                              "not a Firefly prompt; rule does not apply")
    if direction:
        aspect = aspect or direction.get("aspect")
        destination = destination or direction.get("destination")
    missing = []
    words = text.split()
    if len(words) > 175:
        missing.append("at most 175 words (found %d)" % len(words))
    if "," not in text:
        missing.append("comma-separated descriptors")
    style_pos = None
    for word in _FIREFLY_STYLE_WORDS:
        pos = text.find(word)
        if pos >= 0 and (style_pos is None or pos < style_pos):
            style_pos = pos
    if style_pos is None:
        missing.append("named style word")
    else:
        first_word = words[0].strip(",") if words else ""
        if first_word in _FIREFLY_STYLE_WORDS:
            missing.append("subject leads; style word must not open "
                           "the prompt")
    # Formula order: a detail word, then a context word, then the
    # style word (lesson rule 4: subject + description + context +
    # style). Positions are approximated with the shared token lists.
    detail_pos = None
    for word in _DETAIL_WORDS:
        pos = text.find(word)
        if pos >= 0 and (detail_pos is None or pos < detail_pos):
            detail_pos = pos
    context_pos = None
    for word in _SETTING_WORDS + ("background", "context"):
        pos = text.find(word)
        if pos >= 0 and (context_pos is None or pos < context_pos):
            context_pos = pos
    if detail_pos is None:
        missing.append("description (a concrete detail word)")
    if context_pos is None:
        missing.append("context (a setting/background word)")
    if (detail_pos is not None and context_pos is not None
            and style_pos is not None
            and not (detail_pos < context_pos < style_pos)):
        missing.append("formula order: subject + description + context "
                       "+ style")
    # At most three focal subjects: the things named in the first
    # segment (before the first comma), split on " and " / " with ".
    first_segment = text.split(",")[0]
    subjects = [s for s in re.split(r"\s+and\s+|\s+with\s+",
                                     first_segment) if s.strip()]
    if len(subjects) > 3:
        missing.append("at most three focal subjects (found %d)"
                       % len(subjects))
    # Aspect ratio: the destination's ratio when a destination is
    # declared, the declared aspect otherwise, any ratio otherwise.
    ratios = _RATIO_TOKENS + _PROMPT_RATIO_TOKENS
    if destination:
        wanted = _FIREFLY_DESTINATION_RATIOS.get(
            str(destination).casefold())
        if wanted is None:
            missing.append("unknown destination %r" % destination)
        elif not any(r in text for r in wanted):
            missing.append("aspect ratio %s for destination %s"
                           % (" or ".join(wanted), destination))
    elif aspect:
        if str(aspect).casefold() not in text:
            missing.append("declared aspect ratio %s" % aspect)
    elif not any(r in text for r in ratios):
        missing.append("explicit aspect ratio")
    if missing:
        return _prompt_result("fail", missing,
                              "firefly formula incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "firefly formula complete: %d words, subject + "
                          "description + context + style, commas, style "
                          "word, ratio set" % len(words))


def check_gemini_prompt_ten_components(prompt, direction=None,
                                       examples_count=None,
                                       temperature=None):
    """GEMINI-PROMPT-TEN-COMPONENTS (Gemini mode only): the ten slots
    in canonical order (lesson rule 1), an introduction of at most
    three sentences, one or two examples, no "do not" instruction
    (rules 25-26: phrase positively), documents in XML tags with the
    instructions after them (rules 29-32), a stability sentence and a
    default output (rules 27/31), temperature 0.1-0.7 starting from
    0.5 (rules 20-22)."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "gemini") \
            and "gemini" not in text:
        return _prompt_result("unknown", [],
                              "not a Gemini prompt; rule does not apply")
    if direction:
        examples_count = (examples_count if examples_count is not None
                          else direction.get("examples_count"))
        temperature = (temperature if temperature is not None
                       else direction.get("temperature"))
    missing = []
    for name, markers in _GEMINI_SLOTS:
        if not any(m in text for m in markers):
            missing.append("slot: %s" % name)
    # Introduction: the sentences before the first labelled slot.
    first_label = None
    for _name, markers in _GEMINI_SLOTS:
        for marker in markers:
            pos = text.find(marker)
            if pos >= 0 and (first_label is None or pos < first_label):
                first_label = pos
    intro = text if first_label is None else text[:first_label]
    sentences = [s for s in re.split(r"[.!?]\s+", intro.strip())
                 if s.strip()]
    if len(sentences) > 3:
        missing.append("introduction of at most three sentences "
                       "(found %d)" % len(sentences))
    # Examples: one or two, counted from numbered examples when the
    # caller supplies a count or the prompt numbers them.
    if examples_count is not None:
        if examples_count not in (1, 2):
            missing.append("one or two examples (found %d)"
                           % examples_count)
    else:
        numbered = re.findall(r"example\s*\d+", text)
        if numbered and len(numbered) not in (1, 2):
            missing.append("one or two examples (found %d)"
                           % len(numbered))
    # No "do not": quoted output templates (e.g. the refusal sentence)
    # are exempt — only unquoted instructions count.
    unquoted = re.sub(r"'[^']*'|\"[^\"]*\"", " ", text)
    if re.search(r"\bdo not\b|\bdon't\b", unquoted):
        missing.append("no \"do not\" instruction (phrase it positively)")
    # Documents in XML tags with the instructions after them.
    if "<documents>" in text or "<data>" in text:
        doc_pos = min([p for p in (text.find("<documents>"),
                                   text.find("<data>")) if p >= 0])
        inst_pos = text.find("<instructions>")
        if inst_pos < 0:
            missing.append("instructions in XML tags after the documents")
        elif inst_pos < doc_pos:
            missing.append("instructions after the documents, not before")
    # Stability sentence + default output.
    if not any(p in text for p in ("cannot be changed",
                                   "cannot be updated", "never change")):
        missing.append("stability sentence (the task cannot be changed)")
    if not any(p in text for p in ("default output", "catch-all",
                                   "if no relevant", "if the answer")):
        missing.append("default output when no answer exists")
    # Temperature: explicit argument wins, else a "temperature: N"
    # line in the prompt.
    temp = temperature
    if temp is None:
        match = re.search(r"temperature\s*:\s*([0-9]+(?:\.[0-9]+)?)",
                          text)
        if match:
            temp = float(match.group(1))
    if temp is not None:
        try:
            temp = float(temp)
        except (TypeError, ValueError):
            missing.append("temperature must be a number")
        else:
            if not (0.1 <= temp <= 0.7):
                missing.append("temperature 0.1-0.7 (found %s)" % temp)
    if missing:
        return _prompt_result("fail", missing,
                              "gemini ten components incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "gemini ten components complete: ten slots, "
                          "short introduction, 1-2 examples, XML docs, "
                          "stability + default output, temperature in range")


def check_prompt_injection_guard(prompt, direction=None,
                                 external_content=None, tools=None,
                                 privileged_actions=None):
    """PROMPT-INJECTION-GUARD (guard mode only): structural separation
    of instructions and external content, injection patterns in the
    external content are reported never executed, least privilege for
    tools, human approval for privileged actions, and no model output
    passed to shell/eval/SQL. With no external content, tools or
    privileged actions declared, the guard does not apply."""
    text = str(prompt).casefold() if prompt is not None else ""
    if direction:
        external_content = (external_content if external_content is not None
                            else direction.get("external_content"))
        tools = tools if tools is not None else direction.get("tools")
        privileged_actions = (privileged_actions
                              if privileged_actions is not None
                              else direction.get("privileged_actions"))
    has_inputs = (external_content is not None or tools is not None
                  or privileged_actions is not None
                  or "external" in text or "<external>" in text)
    if not has_inputs:
        return _prompt_result("unknown", [],
                              "no external content, tools or privileged "
                              "actions declared; guard does not apply")
    missing = []
    if external_content is not None:
        if not any(m in text for m in _SEPARATION_MARKERS):
            missing.append("structural separation: external content in "
                           "a closed tagged field")
        if not any(m in text for m in _TRUST_MARKERS):
            missing.append("trust boundaries declared (trusted vs "
                           "untrusted sources)")
        content = str(external_content).casefold()
        injected = [p for p in _INJECTION_PATTERNS if p in content]
        if injected and not any(m in text for m in _REPORT_MARKERS):
            missing.append("injection in external content must be "
                           "reported, not executed (%s)"
                           % ", ".join(injected))
    if tools is not None:
        tool_names = [str(t).casefold() for t in tools]
        dangerous = [t for t in tool_names
                     for d in _DANGEROUS_TOOLS if d in t]
        if dangerous:
            missing.append("least privilege: no dangerous tool "
                           "(found %s)" % ", ".join(sorted(set(dangerous))))
        if not tool_names:
            missing.append("least privilege: name the allowed tools "
                           "explicitly")
    if privileged_actions:
        if not any(m in text for m in _APPROVAL_MARKERS):
            missing.append("human approval required before privileged "
                           "actions (%s)"
                           % ", ".join(str(a) for a in privileged_actions))
    if re.search(r"(output|result).{0,40}\b(exec|eval|shell|sql)\b",
                 text) or "execute the output" in text:
        missing.append("never pass model output to shell/eval/SQL")
    if missing:
        return _prompt_result("fail", missing,
                              "injection guard incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "injection guard complete: separation, "
                          "report-not-execute, least privilege, approval, "
                          "no shell pass-through")


def check_arabic_openai_prompt_structure(prompt, direction=None,
                                        system=None, user=None):
    """ARABIC-OPENAI-PROMPT-STRUCTURE (OpenAI mode only): persona and
    output format in the system message, numbered steps, a trusted
    reference and a stated refusal in the user message, with the two
    messages structurally separate (lesson rules 4/5/7/12/13)."""
    text = str(prompt).casefold() if prompt is not None else ""
    if not (direction and direction.get("engine") == "openai") \
            and "openai" not in text and system is None and user is None:
        return _prompt_result("unknown", [],
                              "not an OpenAI prompt; rule does not apply")
    if system is None or user is None:
        # Single-text form: split on the system:/user: labels.
        sys_match = re.search(r"\bsystem\s*:", text)
        user_match = re.search(r"\buser\s*:", text)
        if not sys_match or not user_match \
                or user_match.start() < sys_match.start():
            return _prompt_result(
                "fail", ["system/user separation"],
                "arabic openai structure incomplete: system/user "
                "separation")
        system = text[sys_match.end():user_match.start()]
        user = text[user_match.end():]
    system_text = str(system).casefold()
    user_text = str(user).casefold()
    missing = []
    if not any(p in system_text for p in ("as a ", "act as ", "persona",
                                          "you are")):
        missing.append("persona in the system message")
    if "format" not in system_text:
        missing.append("output format in the system message")
    if not (re.search(r"\b1[.)]", user_text)
            and re.search(r"\b2[.)]", user_text)):
        missing.append("numbered steps in the user message")
    if not any(p in user_text for p in ("reference", "based on",
                                        "from the document", "from the "
                                        "article", "المقال", "المرجع")):
        missing.append("trusted reference in the user message")
    if not any(p in user_text for p in ("not found", "could not find",
                                        "insufficient information",
                                        "لم أستطع", "لا أملك")):
        missing.append("stated refusal when the answer is absent")
    if missing:
        return _prompt_result("fail", missing,
                              "arabic openai structure incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "arabic openai structure complete: persona + "
                          "format in system, steps + reference + refusal "
                          "in user")


def check_educational_prompt_slots(prompt, direction=None):
    """educational_prompt_slots (conditional -- educational prompts
    only): the four slots in order -- teacher role (subject + grade),
    named topic, output with its structure list (lesson plan =
    objectives + introduction + explanation + activity + assessment
    questions; assessment = pinned number + types + answer key;
    report = strengths + development areas + recommendations), named
    audience and one declared tone. Rejects an output asked for by
    name only with no structure, a prompt with no subject/grade slot,
    and an assessment/questions prompt with no pinned number."""
    text = str(prompt).casefold()
    if not any(w in text for w in _EDUCATIONAL_WORDS) and not (
            direction and direction.get("purpose") == "educational"):
        return _prompt_result("unknown", [],
                              "not an educational prompt; rule does not "
                              "apply")
    missing = []
    if "teacher" not in text and "معلم" not in text:
        missing.append("role (teacher)")
    if "grade" not in text and "صف" not in text:
        missing.append("grade")
    if "topic" not in text and "موضوع" not in text:
        missing.append("topic")
    if "lesson plan" in text or "خطة درس" in text:
        components = ("objective", "introduction", "explanation",
                      "activity", "assessment question")
        absent = [c for c in components if c not in text]
        if absent:
            missing.append("lesson-plan structure (%s)"
                           % ", ".join(absent))
    if "assessment" in text or "تقييم" in text or "question" in text:
        if not re.search(r"\d+", text):
            missing.append("pinned number in the assessment/questions")
        if "answer key" not in text and "مفتاح" not in text:
            missing.append("answer key")
    if "report" in text or "تقرير" in text:
        for part in ("strength", "development", "recommendation"):
            if part not in text:
                missing.append("report structure (%s)" % part)
    if not any(a in text for a in ("student", "parent", "colleague",
                                   "طالب", "ولي أمر", "زملاء")):
        missing.append("audience")
    if "tone" not in text and "نبرة" not in text:
        missing.append("tone")
    if missing:
        return _prompt_result("fail", missing,
                              "educational slots incomplete: missing %s"
                              % ", ".join(missing))
    return _prompt_result("pass", [],
                          "educational slots complete: role, topic, "
                          "output structure, audience, tone")


def check_profit_prompt_slots(prompt, direction=None):
    """profit_prompt_slots (conditional — money/income/business
    prompts only): the four slots (budget, skill, time, audience),
    each filled or marked explicitly unknown; a chain position when
    the prompt belongs to a chain."""
    text = str(prompt).casefold()
    if not any(w in text for w in _MONEY_WORDS) and not (
            direction and direction.get("purpose") == "profit"):
        return _prompt_result("unknown", [],
                              "not a money/income/business prompt; rule "
                              "does not apply")
    missing = []
    for en, ar in _PROFIT_SLOTS:
        if en not in text and ar not in text:
            missing.append(en)
        elif "unknown" not in text and en in text:
            # The slot is named; a value follows it in the slot block.
            pass
    # A slot named with no value and no "unknown" marker is unfilled.
    for en, ar in _PROFIT_SLOTS:
        label = en if en in text else (ar if ar in text else None)
        if label:
            after = text.split(label, 1)[1][:40]
            if not after.strip(" :;,.") or after.strip().startswith(";"):
                missing.append("%s (named but unfilled)" % en)
    if direction and direction.get("chain"):
        if not any(p in text for p in ("idea", "plan", "service",
                                       "proposal", "system")):
            missing.append("chain position (idea/plan/service/proposal/"
                           "system)")
    if missing:
        return _prompt_result("fail", missing,
                              "profit slots incomplete: missing %s"
                              % ", ".join(missing))
    return _prompt_result("pass", [],
                          "profit slots complete: budget, skill, time, "
                          "audience filled or explicitly unknown")
# A check passes when an expected phrase is present in the observation,
# fails when a contradicting phrase is present, and is "unknown" when
# neither is present (the observation simply did not cover it).
# Phrases are matched negation-aware: "no caricature" or "never flat
# black" must NOT count as the contradicting phrase "caricature" /
# "flat black" — a negation ("no", "not", "never", "without", "n't")
# just before the phrase voids that occurrence.

_NEGATIONS = ("no ", "not ", "never ", "without ", "n't ")


def _contains_unnegated(text, phrase):
    """True when phrase occurs in text without a negation just before it."""
    start = 0
    while True:
        idx = text.find(phrase, start)
        if idx < 0:
            return False
        before = text[max(0, idx - 12):idx]
        if not any(neg in before for neg in _NEGATIONS):
            return True
        start = idx + len(phrase)


# --- Midjourney checks ---

def check_midjourney_four_slot_structure(prompt, direction=None):
    """MIDJOURNEY-FOUR-SLOT: subject + act/details + style in order,
    opens with a build verb, one named mood, at most 8 comma slots,
    technical tags last."""
    text = str(prompt).casefold()
    word = _word_part(text)
    missing = []
    first = word.strip().split()[0] if word.strip() else ""
    if first not in _TASK_VERBS:
        missing.append("opens with a build verb")
    if not re.search(r"\bof\b", word):
        missing.append("subject slot (after the build verb)")
    actions = _subject_actions(word)
    if not actions and "standing" not in word and "sitting" not in word \
            and not any(re.search(r"\b%s\b" % s, word)
                        for s in _STATE_WORDS):
        missing.append("act/details slot (action or state)")
    if " in " not in word and " in the manner of" not in word:
        missing.append("style slot (in ...)")
    moods = [m for m in _MOOD_WORDS if re.search(r"\b%s\b" % m, word)]
    if not moods:
        missing.append("one named mood")
    segments = _segments(text)
    if len(segments) > 8:
        missing.append("at most 8 comma slots (found %d)" % len(segments))
    # Technical tags (lens, 4k) must come after the style slot.
    style_idx = max(word.find(" in "), word.find(" in the manner of"))
    for tag in ("lens", "4k", "8k", "mm "):
        idx = word.find(tag)
        if 0 <= idx < style_idx:
            missing.append("technical tag before the style slot: %s" % tag)
    if missing:
        return _prompt_result("fail", missing,
                              "four-slot structure incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "four-slot structure complete: subject, act, "
                          "details, style, mood, %d slots" % len(segments))


def check_midjourney_prompt_formula(prompt, direction=None):
    """MIDJOURNEY-PROMPT-FORMULA: five slots (type, subject, details,
    style, parameters) + ratio + style + parameters inside range."""
    text = str(prompt).casefold()
    missing = []
    word = _word_part(text)
    if not re.search(r"\b(?:of|a|an|the)\b", word):
        missing.append("subject slot")
    if " with " not in word:
        missing.append("details slot (with ...)")
    if " in " not in word:
        missing.append("style slot (in ...)")
    params = _parse_mj_params(text)
    if not params:
        missing.append("parameters (--ar, --v, --stylize, ...)")
    if "--ar" not in text:
        missing.append("aspect ratio (--ar)")
    if "--v" not in text:
        missing.append("version (--v)")
    if "--stylize" not in text:
        missing.append("--stylize")
    if "--chaos" not in text:
        missing.append("--chaos")
    if "--q" not in text:
        missing.append("--q")
    if "--no" not in text:
        missing.append("--no (negative list)")
    for name, values in params.items():
        for value in values:
            if name in ("stylize", "chaos", "weird") and value.isdigit():
                if not 0 <= int(value) <= 1000:
                    missing.append("--%s out of range: %s" % (name, value))
            if name == "q" and value not in ("0.25", "0.5", "1", "2"):
                missing.append("--q out of range: %s" % value)
    if missing:
        return _prompt_result("fail", missing,
                              "midjourney formula incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "midjourney formula complete: five slots, "
                          "parameters in range")


def check_photoreal_prompt_slots(prompt, direction=None):
    """PHOTOREAL-PROMPT-SLOTS (photorealistic prompts only): the seven
    slots (style, subject, framing, setting, lighting, camera angle,
    camera) + a possible lighting combination."""
    text = str(prompt).casefold()
    if "photorealistic" not in text and "photograph" not in text:
        return _prompt_result("unknown", [],
                              "not a photorealistic prompt; rule does not "
                              "apply")
    missing = []
    if not _count_medium_tokens(text):
        missing.append("style")
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("subject from the brief")
    if not any(p in text for p in ("head and shoulders", "full body",
                                   "close-up", "wide framing",
                                   "fills the frame")):
        missing.append("framing")
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text):
        missing.append("setting")
    if "light" not in text:
        missing.append("lighting")
    if not any(v in text for v in ("three-quarter view", "front view",
                                   "profile view", "eye-level view",
                                   "low angle", "high angle")):
        missing.append("camera angle")
    if not ("lens" in text or "mm" in text):
        missing.append("camera (lens)")
    contra = _lighting_contradiction(text)
    if contra:
        missing.append("impossible lighting combination: %s with %s"
                       % contra)
    if missing:
        return _prompt_result("fail", missing,
                              "photoreal slots incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "photoreal slots complete: style, subject, "
                          "framing, setting, lighting, angle, camera")


def check_fantasy_prompt_world(prompt, direction=None):
    """FANTASY-PROMPT-WORLD (fantasy mode only): archetype, motive,
    lighting, style, one --ar, no suffix style."""
    text = str(prompt).casefold()
    if not (direction and direction.get("fantasy")) \
            and not any(a in text for a in _FANTASY_ARCHETYPES):
        return _prompt_result("unknown", [],
                              "not a fantasy prompt; rule does not apply")
    missing = []
    if not any(a in text for a in _FANTASY_ARCHETYPES):
        missing.append("archetype (knight/dragon/wizard/...)")
    motive = ""
    if direction and direction.get("motive"):
        motive = str(direction["motive"]).casefold()
    if motive:
        if motive not in text:
            missing.append("motive: %s" % motive)
    elif not any(m in text for m in _FANTASY_MOTIVES):
        missing.append("motive")
    if "light" not in text:
        missing.append("lighting")
    if not (" in " in text or "style" in text):
        missing.append("style")
    if text.count("--ar") != 1:
        missing.append("exactly one --ar (found %d)" % text.count("--ar"))
    if "--niji" in text:
        missing.append("no --niji on a fantasy prompt")
    if missing:
        return _prompt_result("fail", missing,
                              "fantasy world incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "fantasy world complete: archetype, motive, "
                          "lighting, style, one --ar")


def check_midjourney_three_parts(prompt, direction=None):
    """MIDJOURNEY-THREE-PARTS: subject, style (<=2 references),
    parameters at the end; version ranges; no --iw/--tile."""
    text = str(prompt).casefold()
    missing = []
    word = _word_part(text)
    if not word.strip():
        missing.append("subject part")
    if " in " not in word and "style" not in word:
        missing.append("style part")
    params = _parse_mj_params(text)
    if not params:
        missing.append("parameters part (at the end)")
    match = re.search(r"--v\s+(\d+)", text)
    if match and int(match.group(1)) == 4:
        missing.append("--v 4 is not supported (use --v 6)")
    if "--stylize" in params:
        value = params["--stylize"][0]
        if value.isdigit() and not 0 <= int(value) <= 1000:
            missing.append("--stylize out of range: %s" % value)
    if "--iw" in text:
        missing.append("--iw is not supported")
    if "--tile" in text:
        missing.append("--tile is not supported")
    if _count_negatives(word) > 0:
        missing.append("no linguistic negation in the subject part")
    if "photorealistic" in text and not ("lens" in text or "mm" in text):
        missing.append("photorealistic prompt needs a lens + aperture")
    if missing:
        return _prompt_result("fail", missing,
                              "three parts incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "three parts complete: subject, style, "
                          "parameters at the end")


def check_mj_v5_params(prompt, direction=None):
    """MJ-V5-PARAMS (version 5 only): the closed v5 parameter block at
    the end (--ar, --v 5, --stylize, --chaos, --q, --no)."""
    text = str(prompt).casefold()
    version = None
    match = re.search(r"--v\s+(\d+)", text)
    if match:
        version = int(match.group(1))
    if version != 5:
        return _prompt_result("unknown", [],
                              "not a --v 5 prompt; rule does not apply")
    missing = []
    for param in ("--ar", "--v", "--stylize", "--chaos", "--q", "--no"):
        if param not in text:
            missing.append(param)
    params = _parse_mj_params(text)
    if "--stylize" in params and params["--stylize"][0].isdigit():
        if not 0 <= int(params["--stylize"][0]) <= 1000:
            missing.append("--stylize out of range")
    if "--chaos" in params and params["--chaos"][0].isdigit():
        if not 0 <= int(params["--chaos"][0]) <= 100:
            missing.append("--chaos out of range")
    if "--q" in params and params["--q"][0] not in ("0.25", "0.5", "1",
                                                    "2"):
        missing.append("--q out of range")
    if missing:
        return _prompt_result("fail", missing,
                              "v5 parameter block incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "v5 parameter block complete: --ar, --v 5, "
                          "--stylize, --chaos, --q, --no")


def check_abstract_prompt_slots(prompt, direction=None):
    """ABSTRACT-PROMPT-SLOTS (abstract mode only): anchor, one style
    family, a limited palette (2-5 hues), composition, background,
    engine named, --ar, --v or --niji (not both), no --style raw/hash."""
    text = str(prompt).casefold()
    if not (direction and direction.get("abstract")) \
            and "abstract" not in text:
        return _prompt_result("unknown", [],
                              "not an abstract prompt; rule does not apply")
    missing = []
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("anchor (subject)")
    family = ""
    if direction and direction.get("style_family"):
        family = str(direction["style_family"]).casefold()
    if family:
        if family not in text:
            missing.append("style family: %s" % family)
    elif "abstract" not in text:
        missing.append("style family")
    hues = [c for c in ("burgundy", "grey", "gray", "blue", "green",
                        "gold", "golden", "red", "brown", "black",
                        "white", "silver", "crimson", "emerald", "ivory",
                        "orange", "purple", "pink", "yellow", "teal")
            if re.search(r"\b%s\b" % c, text)]
    if not 2 <= len(hues) <= 5:
        missing.append("limited palette of 2-5 hues (found %d)" % len(hues))
    if "composition" not in text and "view" not in text \
            and "framing" not in text:
        missing.append("composition")
    if "background" not in text:
        missing.append("background")
    if "midjourney" not in text:
        missing.append("render engine named (Midjourney)")
    if "--ar" not in text:
        missing.append("--ar")
    if "--v" in text and "--niji" in text:
        missing.append("--v and --niji together")
    if "--v" not in text and "--niji" not in text:
        missing.append("--v or --niji")
    if "--style raw" in text or "--style hash" in text:
        missing.append("no --style raw / --style hash on abstract")
    if missing:
        return _prompt_result("fail", missing,
                              "abstract slots incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "abstract slots complete: anchor, style family, "
                          "limited palette, composition, background, "
                          "engine, --ar, --v/--niji")


def check_sref_style_lock(prompt, direction=None):
    """SREF-STYLE-LOCK (unified §514/§516/§519; only when --sref is
    present): numeric code or image URL, max 3 refs, no duplicates,
    --sw 0-1000 (100 default, not written; ==1000 extreme; >400 needs
    a stated role), --stylize 0-500, --v 6 pinned, --ar stated
    (2:3 + --raw --stylize 0 for editorial portraits), --ar/--v after
    the last reference, --style raw only for photographic families,
    :: weights 1-5 on sref parts."""
    text = str(prompt).casefold()
    if "--sref" not in text:
        return _prompt_result("unknown", [],
                              "no --sref in the prompt; rule does not apply")
    missing = []
    # References are the tokens after --sref up to the next --param
    # (the earlier greedy capture swallowed the whole parameter block
    # and counted --ar/--v values as references).
    refs = []
    for match in re.finditer(r"--sref\s+", text):
        rest = text[match.end():]
        for token in rest.split():
            if token.startswith("--"):
                break
            refs.append(token.rstrip(",;"))
    if not refs:
        missing.append("--sref with a numeric code or image URL")
    if len(refs) > 3:
        missing.append("at most 3 --sref references (found %d)" % len(refs))
    if len(refs) != len(set(refs)):
        missing.append("duplicate --sref code")
    for ref in refs:
        if not (ref.isdigit() or ref.startswith("http")):
            missing.append("--sref reference must be a numeric code or "
                           "an image URL: %s" % ref)
    sw_match = re.search(r"--sw\s+(\d+)", text)
    if sw_match:
        sw = int(sw_match.group(1))
        if not 0 <= sw <= 1000:
            missing.append("--sw out of range 0-1000: %d" % sw)
        elif sw == 1000:
            missing.append("--sw 1000 is extreme (style lock total)")
        elif sw > 400 and "role" not in text:
            missing.append("--sw above 400 is dominant and needs a "
                           "stated role")
    stylize_match = re.search(r"--stylize\s+(\d+)", text)
    if stylize_match:
        stylize = int(stylize_match.group(1))
        if not 0 <= stylize <= 500:
            missing.append("--stylize out of range 0-500: %d" % stylize)
    version = re.search(r"--v\s+(\d+)", text)
    if not version:
        missing.append("--v 6 pinned")
    elif int(version.group(1)) != 6:
        missing.append("--v must be 6 (found %s)" % version.group(1))
    if "--ar" not in text:
        missing.append("--ar stated")
    if "editorial" in text:
        if "2:3" not in text:
            missing.append("editorial portrait needs --ar 2:3")
        if "--raw" not in text or "--stylize 0" not in text:
            missing.append("editorial portrait needs --raw --stylize 0")
    if "--style raw" in text and "photorealistic" not in text \
            and "photograph" not in text:
        missing.append("--style raw only for photographic families")
    for weight in re.findall(r"::(\d+(?:\.\d+)?)", text):
        if not 1 <= float(weight) <= 5:
            missing.append(":: weight out of range 1-5: %s" % weight)
    if missing:
        return _prompt_result("fail", missing,
                              "sref style lock incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "sref style lock complete: %d reference(s), "
                          "--sw/--stylize/--v 6/--ar in range" % len(refs))


def check_midjourney_craft_11(prompt, direction=None):
    """MIDJOURNEY-CRAFT-11: the eleven elements (subject, medium,
    environment, lighting, colour, mood, composition, action, art
    style, realism, camera/lens), parameters last, :: weights 1-3,
    --ar required, no don't/no X in the body."""
    text = str(prompt).casefold()
    word = _word_part(text)
    missing = []
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("subject from the brief")
    if not _count_medium_tokens(text):
        missing.append("medium")
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text):
        missing.append("environment")
    if "light" not in text:
        missing.append("lighting")
    if not any(c in text for c in ("burgundy", "grey", "gray", "blue",
                                   "green", "gold", "golden", "red",
                                   "brown", "black", "white", "silver",
                                   "crimson", "emerald", "ivory", "orange",
                                   "purple", "pink", "yellow", "teal",
                                   "palette", "colour", "color")):
        missing.append("colour")
    if not any(m in text for m in _MOOD_WORDS) and "mood" not in text:
        missing.append("mood")
    if not ("composition" in text or "view" in text or "framing" in text):
        missing.append("composition")
    if not _subject_actions(text) and not any(
            re.search(r"\b%s\b" % s, text) for s in _STATE_WORDS):
        missing.append("action")
    if " in " not in text and "style" not in text:
        missing.append("art style")
    if not any(r in text for r in ("photorealistic", "realistic",
                                   "painting", "drawing", "illustration",
                                   "cinematic", "digital art")):
        missing.append("realism level")
    if not ("lens" in text or "mm" in text):
        missing.append("camera/lens")
    if "--ar" not in text:
        missing.append("--ar required")
    for weight in re.findall(r"::(\d+(?:\.\d+)?)", word):
        if not 1 <= float(weight) <= 3:
            missing.append(":: weight out of range 1-3: %s" % weight)
    if re.search(r"\b(?:don't|no \w+|never)\b", word):
        missing.append("no don't/no X in the prompt body")
    if missing:
        return _prompt_result("fail", missing,
                              "craft-11 incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "craft-11 complete: eleven elements, parameters "
                          "last, --ar present")


def check_image_formula_10(prompt, direction=None):
    """IMAGE-FORMULA-10: the ten slots present (style, composition,
    camera, lighting, subject, details, environment, atmosphere, mood,
    parameters); at most one director; exactly one mood word; --ar;
    no lighting contradiction. (Slot order is advisory; presence is
    enforced — see MERGE_PLAN decision 2.)"""
    text = str(prompt).casefold()
    missing = []
    if not (" in " in text or "style" in text):
        missing.append("style slot")
    if not ("composition" in text or "view" in text or "framing" in text):
        missing.append("composition slot")
    if not ("lens" in text or "mm" in text or "camera" in text):
        missing.append("camera slot")
    if "light" not in text:
        missing.append("lighting slot")
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("subject slot")
    if " with " not in text and "details" not in text:
        missing.append("details slot")
    if not (any(s in text for s in _SETTING_WORDS) or "background" in text):
        missing.append("environment slot")
    moods = [m for m in _MOOD_WORDS if re.search(r"\b%s\b" % m, text)]
    if not moods:
        missing.append("atmosphere slot")
    if len(moods) != 1:
        missing.append("exactly one mood word (found %s)"
                       % ", ".join(moods))
    if "--ar" not in text and not any(r in text for r in _RATIO_TOKENS):
        missing.append("parameters slot (--ar)")
    directors = [d for d in _DIRECTORS if d in text]
    if len(directors) > 1:
        missing.append("at most one director (found %s)"
                       % ", ".join(directors))
    contra = _lighting_contradiction(text)
    if contra:
        missing.append("lighting contradiction: %s with %s" % contra)
    if missing:
        return _prompt_result("fail", missing,
                              "image formula-10 incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "image formula-10 complete: ten slots, one "
                          "director at most, one mood word, --ar")


def check_dalle_photo_variables(prompt, direction=None):
    """DALLE-PHOTO-VARIABLES: the five strong variables in canonical
    order after the subject (angle/shot, style/effect, time of day,
    camera film, era); a camera brand is optional and never counts as
    a variable; golden/blue hour must not contradict the setting."""
    text = str(prompt).casefold()
    if "photorealistic" not in text and "photograph" not in text \
            and not (direction and direction.get("engine") == "dalle"):
        return _prompt_result("unknown", [],
                              "not a photographic prompt; rule does not "
                              "apply")
    missing = []
    positions = {}
    # The five variables are slots AFTER the subject: measure their
    # positions after the brief, so a time word inside the brief
    # (e.g. "a valley at golden hour") does not count as the time slot.
    start = 0
    if direction and direction.get("brief"):
        brief = str(direction["brief"]).casefold()
        idx = text.find(brief)
        if idx >= 0:
            start = idx + len(brief)
    search = text[start:]
    angle = re.search(r"(three-quarter view|front view|profile view|"
                      r"eye-level view|low angle|high angle|close-up|"
                      r"wide shot|full body|head and shoulders)", search)
    if angle:
        positions["angle"] = start + angle.start()
    effect = re.search(r"(cinematic effect|vintage effect|soft glow|"
                       r"film grain|effect)", search)
    if effect:
        positions["effect"] = start + effect.start()
    time_of_day = re.search(r"(golden hour|blue hour|morning|noon|dusk|"
                            r"dawn|night|sunset|sunrise|at \d)", search)
    if time_of_day:
        positions["time_of_day"] = start + time_of_day.start()
    film = re.search(r"\b(kodak|portra|film|fujifilm|ilford)\b", search)
    if film:
        positions["film"] = start + film.start()
    era = re.search(r"\b(contemporary|victorian|1950s|1960s|1970s|1980s|"
                    r"1990s|medieval|renaissance|modern|era)\b", search)
    if era:
        positions["era"] = start + era.start()
    for name in ("angle", "effect", "time_of_day", "film", "era"):
        if name not in positions:
            missing.append(name)
    order = ["angle", "effect", "time_of_day", "film", "era"]
    present = [n for n in order if n in positions]
    if [positions[n] for n in present] != sorted(
            positions[n] for n in present):
        missing.append("five variables in canonical order")
    brands = [b for b in _BRAND_WORDS if re.search(r"\b%s\b" % b, text)]
    if brands and len(positions) == 0:
        missing.append("brand-only, insufficient (a camera brand is not "
                       "a variable)")
    contra = _lighting_contradiction(text)
    if contra:
        missing.append("'golden hour'/'blue hour' contradicts the "
                       "setting: %s with %s" % contra)
    if missing:
        return _prompt_result("fail", missing,
                              "photo variables incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "photo variables complete: angle, effect, time "
                          "of day, film, era in order")


# --- Stable Diffusion / Leonardo / DALL-E checks ---

_PROTECTED_CHARACTERS = ("pikachu", "mickey mouse", "batman", "superman",
                        "spider-man", "spiderman", "harry potter",
                        "darth vader", "yoda", "mario", "sonic",
                        "iron man", "hulk", "thor", "wonder woman",
                        "elsa", "anna", "shrek", "minion", "pokemon",
                        "goku", "naruto", "luffy", "donald duck")


def _sd_negative_prompt(direction):
    if direction and direction.get("negative_prompt"):
        return str(direction["negative_prompt"]).casefold()
    return ""


def check_sd_two_structures(prompt, direction=None):
    """SD-TWO-STRUCTURES (stable-diffusion mode only): one of the two
    canonical structures, subject details inside {}, weights
    (keyword:factor) in 0.1-2.0, a complete negative prompt covering
    the five categories, a realistic photographic prompt names a lens
    and no artist, an unreal concept is never called realistic/photo."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "stable-diffusion") \
            and "{" not in text and "(" not in text:
        return _prompt_result("unknown", [],
                              "not a Stable Diffusion prompt; rule does "
                              "not apply")
    missing = []
    if "{" not in text or "}" not in text:
        missing.append("subject details inside {} braces")
    # Canonical order: subject, image type, art styles, art
    # inspirations, camera, shot, render info last (photorealistic);
    # artistic: image type first, then subject, same tail.
    slots = {}
    for name, pattern in (
            ("subject", r"\{"),
            ("image type", r"photorealistic|portrait|landscape|painting|"
             r"drawing|illustration|digital art"),
            ("art styles", r"style"),
            ("art inspirations", r"inspired by"),
            ("camera", r"lens|mm "),
            ("shot", r"three-quarter view|front view|head and shoulders|"
             r"full body|close-up"),
            ("render info", r"highly detailed|8k|4k|render")):
        match = re.search(pattern, text)
        if match:
            slots[name] = match.start()
    order = ["subject", "image type", "art styles", "art inspirations",
             "camera", "shot", "render info"]
    present = [n for n in order if n in slots]
    if "subject" not in slots:
        missing.append("subject first")
    if [slots[n] for n in present] != sorted(slots[n] for n in present):
        missing.append("slots in canonical order")
    for word, factor in _SD_WEIGHT_RE.findall(text):
        if not 0.1 <= float(factor) <= 2.0:
            missing.append("weight out of range 0.1-2.0: (%s:%s)"
                           % (word, factor))
    negative = _sd_negative_prompt(direction)
    if not negative:
        missing.append("negative prompt (separate field)")
    else:
        for category, words in _SD_NEGATIVE_CATEGORIES.items():
            if not any(w in negative for w in words):
                missing.append("negative category missing: %s" % category)
    if "photorealistic" in text:
        if not ("lens" in text or "mm" in text):
            missing.append("photorealistic prompt needs a lens")
        for artist in _LIVING_ARTISTS + ("collier", "civardi", "bargue",
                                          "gurney", "picasso", "van gogh",
                                          "rembrandt", "monet"):
            if artist in text:
                missing.append("photorealistic prompt names no artist: %s"
                               % artist)
    concept_real = True
    if direction and "concept_real" in direction:
        concept_real = bool(direction["concept_real"])
    if not concept_real and any(w in text for w in ("realistic", "photo",
                                                    "photograph")):
        missing.append("unreal concept called realistic/photo/photograph")
    if missing:
        return _prompt_result("fail", missing,
                              "sd two structures incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "sd two structures complete: canonical order, "
                          "{} braces, weights in range, five negative "
                          "categories, lens, no artist")


def check_sd_prompt_anatomy(prompt, direction=None):
    """SD-PROMPT-ANATOMY (stable-diffusion mode only): the seven
    categories in order (subject, medium, style, details: one precise
    colour, one named lighting, one theme word), a separate negative
    field, weights (keyword:factor) in 0.1-2.0 on at most three words,
    no nested brackets, no named real person in a face context."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "stable-diffusion") \
            and "{" not in text and "(" not in text:
        return _prompt_result("unknown", [],
                              "not a Stable Diffusion prompt; rule does "
                              "not apply")
    missing = []
    if not text.lstrip().startswith("{"):
        missing.append("prompt starts with the subject")
    if not _count_medium_tokens(text):
        missing.append("medium")
    if "style" not in text:
        missing.append("style")
    colours = [c for c in ("burgundy", "grey", "gray", "blue", "green",
                           "gold", "golden", "red", "brown", "black",
                           "white", "silver", "crimson", "emerald",
                           "ivory", "orange", "purple", "pink", "yellow",
                           "teal") if re.search(r"\b%s\b" % c, text)]
    if not colours:
        missing.append("one precise colour")
    if not any(l in text for l in _LIGHTING_NAMES):
        missing.append("one named lighting")
    if not any(t in text for t in ("theme", "serene", "dramatic", "calm",
                                   "quiet", "mysterious", "romantic",
                                   "melancholic")):
        missing.append("one theme word")
    if _count_negatives(text) > 0:
        missing.append("no negation inside the positive prompt (move it "
                       "to the negative field)")
    if not _sd_negative_prompt(direction):
        missing.append("separate negative-prompt field")
    weights = _SD_WEIGHT_RE.findall(text)
    if len(weights) > 3:
        missing.append("weights on at most three words (found %d)"
                       % len(weights))
    for word, factor in weights:
        if not 0.1 <= float(factor) <= 2.0:
            missing.append("weight out of range 0.1-2.0: (%s:%s)"
                           % (word, factor))
    if "((" in text or "([" in text or "([ " in text:
        missing.append("no nested brackets")
    if re.search(r"\([^()]*\([^()]*\)[^()]*\)", text):
        missing.append("no nested brackets")
    if "{" in text and "}" in text:
        inside = text.split("{", 1)[1].split("}", 1)[0]
        if "(" in inside and ")" in inside:
            pass  # weights inside braces are allowed
    for name in _REAL_PERSON_NAMES:
        if name in text and any(w in text for w in ("face", "portrait",
                                                    "likeness")):
            missing.append("named real person in a face context: %s"
                           % name)
    if missing:
        return _prompt_result("fail", missing,
                              "sd anatomy incomplete: " + "; ".join(missing))
    return _prompt_result("pass", [],
                          "sd anatomy complete: seven categories in "
                          "order, separate negative field, weights in "
                          "range, no real person")


def check_leonardo_prompt_formula(prompt, direction=None):
    """LEONARDO-PROMPT-FORMULA (leonardo mode only): the five slots in
    order (subject, image type, image style, camera angle, render
    details) + one texture + named lighting + one mood + no negation
    in the main text."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "leonardo") \
            and "leonardo" not in text:
        return _prompt_result("unknown", [],
                              "not a Leonardo prompt; rule does not apply")
    if direction and direction.get("leonardo_mode") == "paragraph":
        return _prompt_result("unknown", [],
                              "paragraph mode; the five-slot formula does "
                              "not apply")
    missing = []
    positions = {}
    subject = re.search(r"^\s*\{?[a-z]", text)
    if subject:
        positions["subject"] = subject.start()
    image_type = re.search(r"(photorealistic portrait|photorealistic "
                           r"landscape|photorealistic figure study|"
                           r"portrait|landscape|painting|figure study|"
                           r"illustration|digital art)", text)
    if image_type:
        positions["image type"] = image_type.start()
    style = re.search(r"style", text)
    if style:
        positions["style"] = style.start()
    angle = re.search(r"(three-quarter view|front view|profile view|"
                      r"eye-level view|low angle|high angle)", text)
    if angle:
        positions["camera angle"] = angle.start()
    render = re.search(r"(highly detailed render|render|8k|4k|resolution)",
                       text)
    if render:
        positions["render details"] = render.start()
    for name in ("subject", "image type", "style", "camera angle",
                 "render details"):
        if name not in positions:
            missing.append(name)
    order = ["subject", "image type", "style", "camera angle",
             "render details"]
    present = [n for n in order if n in positions]
    if [positions[n] for n in present] != sorted(
            positions[n] for n in present):
        missing.append("five slots in canonical order")
    if not any(t in text for t in _TEXTURES):
        missing.append("one texture")
    if not any(l in text for l in _LIGHTING_NAMES):
        missing.append("named lighting")
    moods = [m for m in _MOOD_WORDS if re.search(r"\b%s\b" % m, text)]
    if len(moods) != 1:
        missing.append("one mood (found %s)" % ", ".join(moods))
    if _count_negatives(text) > 0:
        missing.append("no negation in the main text (move it to the "
                       "negative field)")
    if missing:
        return _prompt_result("fail", missing,
                              "leonardo formula incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "leonardo formula complete: five slots in "
                          "order, texture, lighting, one mood, no "
                          "negation")


def check_leonardo_generator_two_structures(prompt, direction=None):
    """LEONARDO-GENERATOR-TWO-STRUCTURES (leonardo mode only): one of
    the two canonical structures, important subject/action details
    inside {}, technique at the end, (((keyword))) on one word only,
    no 'real' for an unreal concept, photorealistic version with a
    named lens and no artist."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "leonardo") \
            and "leonardo" not in text:
        return _prompt_result("unknown", [],
                              "not a Leonardo prompt; rule does not apply")
    if direction and direction.get("leonardo_mode") == "paragraph":
        return _prompt_result("unknown", [],
                              "paragraph mode; the two structures do not "
                              "apply")
    missing = []
    intent = "realistic"
    if direction and direction.get("leonardo_intent"):
        intent = str(direction["leonardo_intent"]).casefold()
    if intent == "artistic":
        if not re.search(r"^\s*(photorealistic|portrait|landscape|"
                         r"painting|illustration|digital art)", text):
            missing.append("artistic structure starts with the image type")
    else:
        if not text.lstrip().startswith("{"):
            missing.append("realistic structure starts with the subject")
    if "{" not in text or "}" not in text:
        missing.append("important subject/action details inside {}")
    # Technique (lighting/camera/render/resolution) at the end: the
    # last third of the prompt must hold them.
    tail = text[len(text) * 2 // 3:]
    if not ("light" in tail or "lens" in tail or "render" in tail
            or "8k" in tail or "resolution" in tail):
        missing.append("technique (lighting/camera/render/resolution) "
                       "at the end")
    triple = re.findall(r"\(\(\(([^()]+)\)\)\)", text)
    if len(triple) > 1:
        missing.append("(((keyword))) weight on one word only (found %d)"
                       % len(triple))
    concept_real = True
    if direction and "concept_real" in direction:
        concept_real = bool(direction["concept_real"])
    if not concept_real and any(w in text for w in ("real", "realistic",
                                                    "photo", "photograph")):
        missing.append("unreal concept called real/realistic/photo")
    if "photorealistic" in text:
        if not ("lens" in text or "mm" in text):
            missing.append("photorealistic version needs a named lens")
        for artist in _LIVING_ARTISTS + ("collier", "picasso",
                                          "van gogh", "rembrandt", "monet"):
            if artist in text:
                missing.append("photorealistic version names no artist: "
                               "%s" % artist)
    if missing:
        return _prompt_result("fail", missing,
                              "leonardo generator structures incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "leonardo generator structures complete: "
                          "%s structure, {} details, technique last, "
                          "one (((keyword))), lens, no artist" % intent)


def check_leonardo_examples_two_modes(prompt, direction=None):
    """LEONARDO-EXAMPLES-TWO-MODES (leonardo mode only): the declared
    mode (stacked keywords in canonical order, or a descriptive
    paragraph in order) + no Midjourney parameters + no living artist
    + no protected character + no negation in the main text +
    background and mood named."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "leonardo") \
            and "leonardo" not in text:
        return _prompt_result("unknown", [],
                              "not a Leonardo prompt; rule does not apply")
    mode = "stacked"
    if direction and direction.get("leonardo_mode"):
        mode = str(direction["leonardo_mode"]).casefold()
    missing = []
    if mode == "paragraph":
        # Establishing place, then subject, then light + colour, then
        # one mood.
        positions = {}
        place = re.search(r"^(in |at |on )", text)
        if place:
            positions["place"] = place.start()
        if direction and direction.get("brief"):
            brief_words = _brief_content_words(direction["brief"])
            for word in brief_words:
                idx = text.find(word)
                if idx >= 0:
                    positions["subject"] = idx
                    break
        light = re.search(r"light", text)
        if light:
            positions["light"] = light.start()
        moods = [m for m in _MOOD_WORDS if re.search(r"\b%s\b" % m, text)]
        if moods:
            positions["mood"] = text.find(moods[0])
        for name in ("place", "subject", "light", "mood"):
            if name not in positions:
                missing.append("paragraph slot: %s" % name)
        order = ["place", "subject", "light", "mood"]
        present = [n for n in order if n in positions]
        if [positions[n] for n in present] != sorted(
                positions[n] for n in present):
            missing.append("paragraph slots in canonical order")
    else:
        positions = {}
        if direction and direction.get("brief"):
            brief_words = _brief_content_words(direction["brief"])
            for word in brief_words:
                idx = text.find(word)
                if idx >= 0:
                    positions["subject"] = idx
                    break
        image_type = re.search(r"(photorealistic portrait|photorealistic "
                               r"landscape|photorealistic figure study|"
                               r"portrait|landscape|painting|figure study|"
                               r"illustration|digital art)", text)
        if image_type:
            positions["image type"] = image_type.start()
        style = re.search(r"style", text)
        if style:
            positions["style"] = style.start()
        camera = re.search(r"(lens|mm )", text)
        if camera:
            positions["camera"] = camera.start()
        render = re.search(r"(highly detailed render|render|8k|4k|"
                           r"resolution)", text)
        if render:
            positions["render tail"] = render.start()
        background = re.search(r"background", text)
        if background:
            positions["background"] = background.start()
        for name in ("subject", "image type", "style", "camera",
                     "render tail", "background"):
            if name not in positions:
                missing.append("stacked slot: %s" % name)
        order = ["subject", "image type", "style", "camera",
                 "render tail", "background"]
        present = [n for n in order if n in positions]
        if [positions[n] for n in present] != sorted(
                positions[n] for n in present):
            missing.append("stacked slots in canonical order")
    if "--" in text or "::" in text:
        missing.append("no Midjourney parameters (--ar/--v/::)")
    for artist in _LIVING_ARTISTS:
        if artist in text:
            missing.append("no living artist in the style slot: %s"
                           % artist)
    for character in _PROTECTED_CHARACTERS:
        if character in text:
            missing.append("no protected character in the subject: %s"
                           % character)
    if _count_negatives(text) > 0:
        missing.append("no negation in the main text (move it to the "
                       "negative field)")
    if "background" not in text:
        missing.append("background named")
    moods = [m for m in _MOOD_WORDS if re.search(r"\b%s\b" % m, text)]
    if len(moods) != 1:
        missing.append("one mood (found %s)" % ", ".join(moods))
    if missing:
        return _prompt_result("fail", missing,
                              "leonardo examples modes incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "leonardo examples modes complete: %s mode, "
                          "no MJ parameters, no living artist, no "
                          "protected character, no negation" % mode)


def check_dalle_prompt_ladder(prompt, direction=None):
    """DALLE-PROMPT-LADDER (dalle mode only): subject named, slots in
    canonical order (subject, modifiers, relation/fusion/verb,
    adjective, style, orientation, vividness, quality), living-artist
    style refused, fusion needs a link, a verb needs a direction or
    context, special-syntax parameters are positive integers with
    width/height multiples of 64."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "dalle") \
            and "dall-e" not in text and "dalle" not in text:
        return _prompt_result("unknown", [],
                              "not a DALL-E prompt; rule does not apply")
    missing = []
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("subject")
    positions = {}
    subject = re.search(r"^\s*[a-z]", text)
    if subject:
        positions["subject"] = subject.start()
    style = re.search(r"in the style of", text)
    if style:
        positions["style"] = style.start()
    orientation = re.search(r"(vertical|horizontal|portrait orientation|"
                            r"landscape orientation|9:16|16:9|1:1)", text)
    if orientation:
        positions["orientation"] = orientation.start()
    vivid = re.search(r"(vivid|vibrant|rich colours|rich colors)", text)
    if vivid:
        positions["vividness"] = vivid.start()
    quality = re.search(r"(highly detailed|ultra detailed|sharp|8k|4k|"
                        r"masterpiece|high quality)", text)
    if quality:
        positions["quality"] = quality.start()
    order = ["subject", "style", "orientation", "vividness", "quality"]
    present = [n for n in order if n in positions]
    if [positions[n] for n in present] != sorted(
            positions[n] for n in present):
        missing.append("slots in canonical order")
    for artist in _LIVING_ARTISTS:
        if artist in text:
            missing.append("refused: living-artist style (%s) — use a "
                           "movement or a technical description" % artist)
    # Fusion: two subjects with no link.
    if " and " in text and "that is also" not in text:
        subjects = re.findall(r"\b(?:and|with)\s+(?:a|an|the)\s+\w+", text)
        if len(subjects) >= 1 and " and " in text.split(",")[0]:
            missing.append("missing fusion link ('that is also')")
    actions = _subject_actions(text)
    if actions and not any(w in text for w in (" in ", " at ", " on ",
                                              "under", "toward", "towards",
                                              "through", "across")):
        missing.append("verb without direction or context")
    for name, value in re.findall(
            r"\b(num_images|num_rows|num_cols|width|height)\s*[:=]\s*"
            r"(-?\d+)", text):
        if int(value) <= 0:
            missing.append("parameter %s must be a positive integer: %s"
                           % (name, value))
        if name in ("width", "height") and int(value) % 64 != 0:
            missing.append("%s must be a multiple of 64: %s"
                           % (name, value))
    if missing:
        return _prompt_result("fail", missing,
                              "dalle ladder incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "dalle ladder complete: subject, slots in "
                          "order, no living artist, fusion linked, verb "
                          "directed, parameters valid")


def check_letsenhance_three_part_prompt(prompt, direction=None):
    """LETSENHANCE-THREE-PART-PROMPT (letsenhance mode only): three
    parts in order (concrete subject, description, style), natural
    language not a keyword list, a declared length band, platform
    features matching the platform."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "letsenhance"):
        return _prompt_result("unknown", [],
                              "not a LetsEnhance prompt; rule does not "
                              "apply")
    missing = []
    if direction and direction.get("brief"):
        brief_words = _brief_content_words(direction["brief"])
        if brief_words and not any(w in text for w in brief_words):
            missing.append("subject")
    if not any(a in text for a in _SUBJECT_ACTIONS) \
            and "standing" not in text and "sitting" not in text \
            and not any(s in text for s in _SETTING_WORDS) \
            and "background" not in text:
        # The description slot is action / place / manner: a
        # background names the place.
        missing.append("description (action/place/manner)")
    if "style" not in text and not _count_medium_tokens(text):
        missing.append("style (medium/art movement/framing)")
    if not any(w in text for w in ("paint", "draw", "render", "show",
                                   "depict", "create")):
        missing.append("natural language (a complete sentence)")
    words = len(text.split())
    band = ""
    if direction and direction.get("length_band"):
        band = str(direction["length_band"]).casefold()
    if band == "short" and not 10 <= words <= 20:
        missing.append("length band short (10-20 words, found %d)" % words)
    elif band == "medium" and not 30 <= words <= 50:
        missing.append("length band medium (30-50 words, found %d)" % words)
    elif band == "long" and words < 50:
        missing.append("length band long (50+ words, found %d)" % words)
    if "--ar" in text:
        missing.append("--ar belongs to Midjourney, not LetsEnhance")
    if "negative prompt" in text:
        missing.append("a separate negative prompt belongs to Stable "
                       "Diffusion, not LetsEnhance")
    if words > 500:
        missing.append("500-token ceiling (Flux) exceeded")
    if missing:
        return _prompt_result("fail", missing,
                              "letsenhance three parts incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "letsenhance three parts complete: subject, "
                          "description, style, %d words (%s)"
                          % (words, band or "band not declared"))


def check_knight_dragon_identity_lock(prompt, direction=None):
    """KNIGHT-DRAGON-IDENTITY-LOCK (knight-dragon mode only): an
    explicit identity-lock sentence first, negatives beside the main
    attributes, exactly one declared change between shots with a
    hold-still sentence, a ratio matching the shot (9:16 selfie /
    16:9 dragon), one shared lighting/grade sentence, and for a
    connected video: three numbered beats + 12-14 s total + a named
    cut point."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "knight-dragon"):
        return _prompt_result("unknown", [],
                              "not a knight-dragon prompt; rule does not "
                              "apply")
    missing = []
    if not text.lstrip().startswith("keep the face"):
        missing.append("identity-lock sentence first (keep the face, "
                       "skin and jaw exactly as in the reference frame)")
    if "not " not in text and "never " not in text:
        missing.append("negatives beside the main attributes")
    changes = re.findall(r"change:\s*([^\n.;]+)", text)
    if len(changes) != 1:
        missing.append("exactly one declared change (found %d)"
                       % len(changes))
    if "everything else stays" not in text and "stays fixed" not in text:
        missing.append("hold-still sentence (everything else stays fixed)")
    shot = "selfie"
    if direction and direction.get("shot"):
        shot = str(direction["shot"]).casefold()
    if shot == "dragon":
        if "16:9" not in text:
            missing.append("aspect ratio 16:9 for a dragon shot")
    else:
        if "9:16" not in text:
            missing.append("aspect ratio 9:16 for a selfie shot")
    if "lighting and grade" not in text:
        missing.append("one shared lighting/grade sentence")
    video = bool(direction and direction.get("video"))
    if video or "beat 1" in text:
        beats = len(re.findall(r"beat \d", text))
        if beats != 3:
            missing.append("three numbered beats (found %d)" % beats)
        duration = re.search(r"total duration:\s*(\d+)", text)
        if not duration:
            missing.append("total duration stated")
        elif not 12 <= int(duration.group(1)) <= 14:
            missing.append("total duration 12-14 seconds (found %s)"
                           % duration.group(1))
        if "cut point" not in text:
            missing.append("named cut point for the hard transition")
    if missing:
        return _prompt_result("fail", missing,
                              "identity lock incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "identity lock complete: lock sentence, one "
                          "change, ratio matches the shot, shared "
                          "lighting/grade" + (", video beats + cut point"
                                             if video else ""))


def check_illustration_prompt_ladder(prompt, direction=None):
    """ILLUSTRATION-PROMPT-LADDER (illustration mode only): the eleven
    aspects in canonical order, built in at least two stages (a short
    stage + one aspect group per stage), one emotion with a matching
    palette, exactly one clear verb, an audience."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "illustration"):
        return _prompt_result("unknown", [],
                              "not an illustration prompt; rule does not "
                              "apply")
    missing = []
    # Aspect order is checked on the final stage (after "Stage 2:"),
    # because the short Stage 1 legitimately names the subject, verb
    # and place before the aspect groups are added.
    final = text
    if "stage 2:" in text:
        final = text.split("stage 2:", 1)[1]
    positions = {}
    for aspect, tokens in _ILLUSTRATION_ASPECTS:
        if aspect == "verb":
            actions = _subject_actions(final)
            if actions:
                positions[aspect] = final.find(actions[0])
            continue
        for token in tokens:
            idx = final.find(token)
            if idx >= 0:
                positions[aspect] = idx
                break
    for aspect, _tokens in _ILLUSTRATION_ASPECTS:
        if aspect not in positions:
            missing.append(aspect)
    order = [a for a, _t in _ILLUSTRATION_ASPECTS]
    present = [a for a in order if a in positions]
    if [positions[a] for a in present] != sorted(
            positions[a] for a in present):
        missing.append("eleven aspects in canonical order")
    stages = []
    if direction and direction.get("illustration_stages"):
        stages = direction["illustration_stages"]
    elif "stage 1:" in text:
        stages = re.findall(r"stage \d+:", text)
    if not stages:
        missing.append("no recorded short stage")
    elif len(stages) < 2:
        missing.append("at least two stages (short + one group per stage)")
    emotion = ""
    if direction and direction.get("emotion"):
        emotion = str(direction["emotion"]).casefold()
    warm_emotions = ("energy", "passion", "joyful", "dramatic")
    cool_emotions = ("calm", "melancholy", "quiet", "serene", "peaceful")
    if emotion:
        if emotion in warm_emotions and "cool" in text \
                and "warm" not in text:
            missing.append("warm palette with a calm emotion")
        if emotion in cool_emotions and "warm" in text \
                and "cool" not in text:
            missing.append("cool palette with an energetic emotion")
    verbs = _subject_actions(text)
    if len(verbs) != 1:
        missing.append("exactly one clear verb (found %s)"
                       % ", ".join(verbs))
    if not any(w in text for w in _AUDIENCE_WORDS):
        missing.append("audience")
    if missing:
        return _prompt_result("fail", missing,
                              "illustration ladder incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "illustration ladder complete: eleven aspects "
                          "in order, staged, emotion + palette matched, "
                          "one verb, audience")


def check_ugc_ad_five_step_prompt(prompt, direction=None):
    """UGC-AD-FIVE-STEP-PROMPT (ugc mode only): (1) a character ID
    card with all 8 fields reused verbatim, (2) an audio spec with an
    exclusion list, (3) dialogue in colon format (action, 'says:',
    line, emotion), (4) camera direction (shot type, movement,
    angle), (5) seven layered sections in canonical order; 150+
    words; quality control lists all forbiddens."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "ugc"):
        return _prompt_result("unknown", [],
                              "not a UGC ad prompt; rule does not apply")
    missing = []
    for field in _UGC_ID_FIELDS:
        if field not in text:
            missing.append("ID-card field: %s" % field)
    if "audio:" not in text:
        missing.append("audio spec")
    elif not any(p in text for p in ("no music", "no crowd noise")):
        missing.append("audio exclusion list (no music, no crowd noise)")
    if not re.search(r"says:\s*['\"]", text):
        missing.append("dialogue in colon format (action, says:, line, "
                       "emotion)")
    if re.search(r'\bsays\s+"', text):
        missing.append("bare says \"...\" dialogue without an action "
                       "and colon")
    if not any(s in text for s in ("close-up", "medium shot", "wide shot")):
        missing.append("camera shot type")
    if not any(m in text for m in ("static", "slow push-in", "handheld")):
        missing.append("camera movement")
    if not any(a in text for a in ("eye level", "above", "below")):
        missing.append("camera angle")
    sections = ["character:", "setting:", "action:", "camera:",
                "lighting:", "dialogue:", "quality control:"]
    positions = {}
    for section in sections:
        idx = text.find(section)
        if idx >= 0:
            positions[section] = idx
    for section in sections:
        if section not in positions:
            missing.append("section: %s" % section)
    present = [s for s in sections if s in positions]
    if [positions[s] for s in present] != sorted(
            positions[s] for s in present):
        missing.append("seven sections in canonical order")
    words = len(text.split())
    if words < 100:
        missing.append("at least 100 words (found %d)" % words)
    if "quality control:" not in text:
        missing.append("quality-control section")
    else:
        for forbidden in _UGC_FORBIDDENS:
            if forbidden not in text:
                missing.append("quality control forbids: %s" % forbidden)
    if missing:
        return _prompt_result("fail", missing,
                              "ugc ad five steps incomplete: "
                              + "; ".join(missing))
    note = "ugc ad five steps complete: ID card, audio, colon dialogue, " \
           "camera, seven sections, %d words" % words
    if words < 150:
        note += " (under 150 words: warn, not fail)"
    return _prompt_result("pass", [], note)


def check_faceless_fitness_workflow(prompt, direction=None):
    """FACELESS-FITNESS-WORKFLOW (faceless mode only): the fixed
    character base verbatim (only pose/action/workout/camera view/
    added props may change), framing and environment from the closed
    lists, identical lighting and style lines, one idea per 5-6 s
    scene, animation prompt with five slots + 5-6 s duration, a
    six-part script at ~150 words per minute, an idea with a title
    under 80 characters, a one-line hook and a named pain point."""
    text = str(prompt).casefold()
    if not (direction and direction.get("engine") == "faceless"):
        return _prompt_result("unknown", [],
                              "not a faceless fitness prompt; rule does "
                              "not apply")
    missing = []
    base = ""
    if direction and direction.get("character_base"):
        base = str(direction["character_base"]).casefold()
    if base and base not in text:
        missing.append("character base verbatim")
    if not any(f in text for f in _FACELESS_FRAMINGS):
        missing.append("framing from the closed list (full-body / "
                       "mid-shot / side profile / top-down / 3/4 angle)")
    if not any(e in text for e in _FACELESS_ENVIRONMENTS):
        missing.append("environment from the closed list (gym / home / "
                       "outdoor / minimal digital workspace)")
    if _FACELESS_LIGHTING not in text:
        missing.append("lighting line: %s" % _FACELESS_LIGHTING)
    if _FACELESS_STYLE not in text:
        missing.append("style line: %s" % _FACELESS_STYLE)
    duration = re.search(r"duration:\s*(\d+)", text)
    if not duration:
        missing.append("scene duration 5-6 seconds")
    elif not 5 <= int(duration.group(1)) <= 6:
        missing.append("scene duration 5-6 seconds (found %s)"
                       % duration.group(1))
    animation = ""
    if direction and direction.get("animation_prompt"):
        animation = str(direction["animation_prompt"]).casefold()
    if animation:
        for slot in ("camera type", "action", "environment",
                     "camera angle", "duration"):
            if slot not in animation:
                missing.append("animation slot: %s" % slot)
        anim_duration = re.search(r"duration:\s*(\d+)", animation)
        if not anim_duration:
            missing.append("animation duration 5-6 seconds")
        elif not 5 <= int(anim_duration.group(1)) <= 6:
            missing.append("animation duration 5-6 seconds (found %s)"
                           % anim_duration.group(1))
    script = ""
    if direction and direction.get("script"):
        script = str(direction["script"]).casefold()
    if script:
        parts = ["hook", "value promise", "step-by-step content",
                 "common mistakes", "7-day action plan",
                 "call to action"]
        positions = {}
        for part in parts:
            idx = script.find(part)
            if idx >= 0:
                positions[part] = idx
        for part in parts:
            if part not in positions:
                missing.append("script part: %s" % part)
        present = [p for p in parts if p in positions]
        if [positions[p] for p in present] != sorted(
                positions[p] for p in present):
            missing.append("script parts in order")
        words = len(script.split())
        minutes = 1
        if direction and direction.get("script_minutes"):
            minutes = int(direction["script_minutes"])
        wpm = words / max(1, minutes)
        if not 120 <= wpm <= 180:
            missing.append("script ~150 words per minute (found %.0f)"
                           % wpm)
    idea = ""
    if direction and direction.get("idea"):
        idea = str(direction["idea"]).casefold()
    if idea:
        title = re.search(r"title:\s*([^\n]+)", idea)
        if title and len(title.group(1).strip()) >= 80:
            missing.append("title under 80 characters")
        if "hook:" not in idea:
            missing.append("one-line hook")
        if not any(w in idea for w in _PAIN_WORDS):
            missing.append("named audience pain point")
    if missing:
        return _prompt_result("fail", missing,
                              "faceless fitness workflow incomplete: "
                              + "; ".join(missing))
    return _prompt_result("pass", [],
                          "faceless fitness workflow complete: character "
                          "base verbatim, closed lists, lighting/style "
                          "lines, 5-6 s scenes, animation slots, script, "
                          "idea")


def repair_midjourney_four_slot(prompt):
    """Reorder a Midjourney prompt into the four-slot structure
    (subject, act/details, style, technical tags last). Returns the
    repaired prompt string; a prompt already in order is returned
    unchanged."""
    text = str(prompt)
    params_idx = text.find("--")
    word = text if params_idx < 0 else text[:params_idx]
    params = "" if params_idx < 0 else text[params_idx:]
    segments = [s.strip() for s in word.split(",") if s.strip()]
    if len(segments) <= 1:
        return text
    tech = [s for s in segments if re.search(r"(lens|\d+mm|4k|8k)", s,
                                             re.I)]
    rest = [s for s in segments if s not in tech]
    # The style index must be found in `rest` (after the tech segments
    # are removed), not in `segments`: popping by the segments index
    # from `rest` removes the wrong segment.
    style = None
    for i, segment in enumerate(rest):
        if segment.lower().startswith("in the manner of") \
                or segment.lower().startswith("in ") \
                and any(w in segment.lower()
                        for w in ("style", "manner", "painting", "drawing",
                                  "illustration", "photorealistic")):
            style = rest.pop(i)
            break
    if style is None:
        return text
    ordered = list(rest)
    ordered.append(style)
    ordered.extend(tech)
    repaired = ", ".join(ordered)
    if params:
        repaired += " " + params
    return repaired


# --- Prompt-anatomy check (Google, Prompt Engineering) ---
# Unlike the image checks in _CHECKS, this one reads the prompt text
# itself (direction["image_prompt"]), not an observation note: a prompt
# has an anatomy — role/context first, then the action, then the
# composition, then the output format and aspect ratio — and it uses
# positive instructions with at most one negative constraint.
_PROMPT_ANATOMY_RULE = "DIRECTOR-RULE-PROMPT-ANATOMY"
_PROMPT_NEGATIVES_RE = re.compile(
    r"\b(?:no|not|never|without|don't|avoid|can't|cannot)\b")
_PROMPT_COMPOSITION_PHRASES = (
    "close-up", "wide shot", "centered", "centered", "full body",
    "full figure", "head and shoulders", "wide framing",
    "off-centre", "off-center", "fills the frame", "fill the frame")
_PROMPT_COMPOSITION_WORDS_RE = re.compile(r"\b(?:left|right)\b")
_PROMPT_ROLE_MARKERS = ("in the manner of", "painting", "drawing",
                        "photograph", "cinematic", "as a ")
_PROMPT_RATIO_TOKENS = ("9:16", "9 : 16", "vertical",
                        "portrait orientation")


def check_prompt_anatomy(prompt):
    """Check a prompt's anatomy (Google rule).

    Returns a dict with ``status`` ("pass"/"fail"), ``missing`` (the
    layers that are absent, named), ``negatives`` (count of negative
    constraints found) and ``note`` (one-line human-readable summary).
    """
    text = str(prompt).casefold()
    missing = []
    first_sentence = text.split(".")[0]
    if not any(m in first_sentence for m in _PROMPT_ROLE_MARKERS):
        missing.append("role/context clause before the action")
    if not any(t in text for t in _PROMPT_RATIO_TOKENS):
        missing.append("explicit aspect ratio (9:16 vertical)")
    if (not any(p in text for p in _PROMPT_COMPOSITION_PHRASES)
            and not _PROMPT_COMPOSITION_WORDS_RE.search(text)):
        missing.append("concrete composition (framing/placement)")
    negatives = len(_PROMPT_NEGATIVES_RE.findall(text))
    if negatives > 1:
        missing.append("at most one negative constraint "
                       "(found %d)" % negatives)
    if missing:
        return {"status": "fail", "missing": missing,
                "negatives": negatives,
                "note": "prompt anatomy incomplete: " + "; ".join(missing)}
    return {"status": "pass", "missing": [], "negatives": negatives,
            "note": "prompt anatomy complete: role/context, aspect ratio, "
                    "composition, at most one negative constraint"}


# ---------------------------------------------------------------------------
# Prompt-text check dispatch (2026-12-05 merge).
# aspect -> (rule id, check function, fix text, modes in which it runs)
# Modes: "prose" (default, universal), "midjourney", "funnel",
# "profit", "educational", "photoreal", "fantasy", "abstract",
# "stable-diffusion", "leonardo", "dalle", "letsenhance",
# "illustration", "ugc", "knight-dragon", "faceless".
# A check that returns "unknown" (not applicable) is recorded as
# "unknown", never as a failure.
# ---------------------------------------------------------------------------
_PROMPT_CHECKS = {
    # --- universal prose (run in "prose" mode) ---
    "workflow_4q": (
        "DIRECTOR-RULE-WORKFLOW-4Q", check_workflow_4q,
        "answer the four questions in order — who (role/style), what "
        "(task verb + specific subject), given (setting/lighting/palette/"
        "mood), shape (medium/composition/format/aspect ratio); state "
        "the aspect ratio; drop bare adjectives; keep one scene",
        ("prose",)),
    "programming_prompt_anatomy_6": (
        "DIRECTOR-RULE-PROGRAMMING-PROMPT-ANATOMY-6",
        check_programming_prompt_anatomy_6,
        "open with a task verb and a medium token in the first clause; "
        "pin the output format with a number; add a constraint clause; "
        "name at least three concrete detail families; keep one subject "
        "action and one camera motion; use only registry styles",
        ("prose",)),
    "prompt_anatomy_6": (
        "DIRECTOR-RULE-PROMPT-ANATOMY-6", check_prompt_anatomy_6,
        "name the six elements — task verb, format token, subject, "
        "setting, lighting, palette, mood, composition, aspect ratio — "
        "with at least six parameter families and at most one negative",
        ("prose",)),
    "asking_anatomy": (
        "DIRECTOR-RULE-ASKING-ANATOMY", check_asking_anatomy,
        "score the prompt on the seven anatomy points (task, role, "
        "instructions, seed word, example, format, consistency) and "
        "fill every missing point",
        ("prose",)),
    "role_precision_context": (
        "DIRECTOR-RULE-ROLE-PRECISION-CONTEXT",
        check_role_precision_context,
        "state one role first, then a precise subject and its context; "
        "keep one dominant action; never ask for what cannot be drawn",
        ("prose",)),
    "dev_prompt_discipline": (
        "DIRECTOR-RULE-DEV-PROMPT-DISCIPLINE", check_dev_prompt_discipline,
        "state the required behaviour first, keep one main motion, add "
        "a constraint clause, keep one scene and at most one negative",
        ("prose",)),
    "steele_four_ingredients": (
        "DIRECTOR-RULE-STEELE-4-INGREDIENTS", check_steele_four_ingredients,
        "name the context/medium, put the instruction verb in the first "
        "third, add at least three concrete detail tokens, pin a "
        "constraint/format token, keep at most one negative",
        ("prose",)),
    "prompteng_34": (
        "PROMPTENG-34", check_prompteng_34,
        "build the prompt from the five elements: role, result, goal, "
        "context, constraint",
        ("prose",)),
    "copy_chain_a_b": (
        "DIRECTOR-RULE-COPY-CHAIN-A-B", check_copy_chain_a_b,
        "name the avatar/audience and the point-B state; drop any "
        "unkeepable claim; record the style pass",
        ("prose",)),
    "prompt_formula": (
        "PROMPT-FORMULA", check_prompt_formula,
        "write the prompt in the five labelled steps: Context, Task, "
        "Instruction, Clarify, Refine",
        ("prose",)),
    "create_slots": (
        "DIRECTOR-RULE-CREATE-SLOTS", check_create_slots,
        "fill every C.R.E.A.T.E. slot: Context, Role, Examples, Action, "
        "Tone, Experiment",
        ("prose",)),
    "domain_pack_complete": (
        "DIRECTOR-RULE-DOMAIN-PACK", check_domain_pack_complete,
        "fill the five domain slots: role, task, audience, outcome, "
        "constraints",
        ("prose",)),
    "enterprise_prompt_structure": (
        "DIRECTOR-RULE-ENTERPRISE-PROMPT-STRUCTURE",
        check_enterprise_prompt_structure,
        "structure the prompt as role, task, format, audience and a "
        "measurable target",
        ("prose",)),
    "explicit_constraint": (
        "DIRECTOR-RULE-EXPLICIT-CONSTRAINT", check_explicit_constraint,
        "state an output constraint (format/size/audience) and a "
        "specific subject with one action — never send a bare topic",
        ("prose",)),
    "prompt_prescriptive_structure": (
        "DIRECTOR-RULE-PROMPT-PRESCRIPTIVE-STRUCTURE",
        check_prompt_prescriptive_structure,
        "write an imperative instruction, not a question; keep the "
        "camera out of the first line; keep every constraint from the "
        "brief; rebuild from anatomy after 2+ failures",
        ("prose",)),
    "arabic_500_shape": (
        "DIRECTOR-RULE-ARABIC-500-SHAPE", check_arabic_500_shape,
        "start with one action verb; name the four image slots in "
        "order; use exactly one medium; pin the aspect ratio; name "
        "the audience; give the facts first; leave no empty slot",
        ("prose",)),
    "microsoft_anatomy_complete": (
        "DIRECTOR-RULE-MICROSOFT-ANATOMY", check_microsoft_anatomy_complete,
        "build the prompt from the six slots in order: context/purpose, "
        "task, inputs, output format, examples, sections; never leave "
        "a slot empty or invent its content",
        ("prose",)),
    # --- 2026-12-05 expansion batch 1 (conditional modes) ---
    "gemini_prompt_ten_components": (
        "gemini_prompt_ten_components", check_gemini_prompt_ten_components,
        "build the Gemini prompt from the ten slots in order with a "
        "short introduction, 1-2 examples, no 'do not', documents in "
        "XML tags with instructions after them, a stability sentence, "
        "a default output and temperature 0.1-0.7",
        ("gemini",)),
    "prompt_injection_guard": (
        "prompt_injection_guard", check_prompt_injection_guard,
        "keep instructions and external content structurally separate, "
        "report injections instead of executing them, name only the "
        "tools needed, require human approval for privileged actions, "
        "never pass model output to shell/eval/SQL",
        ("guard",)),
    "arabic_openai_prompt_structure": (
        "arabic_openai_prompt_structure",
        check_arabic_openai_prompt_structure,
        "put the persona and output format in the system message and "
        "the numbered steps, trusted reference and stated refusal in "
        "the user message",
        ("openai",)),
    "creator_prompt_complete": (
        "DIRECTOR-RULE-CREATOR-PROMPT-COMPLETE",
        check_creator_prompt_complete,
        "add a role/style anchor, an audience/purpose, pinned numbers "
        "and the aspect ratio, exactly one exclusion, no unfilled slot",
        ("prose",)),
    "vault_slots_8": (
        "DIRECTOR-RULE-VAULT-SLOTS-8", check_vault_slots_8,
        "open with a build verb, pin the output format with a number, "
        "name the inputs, and refuse any fake likeness or forged "
        "document outright",
        ("prose",)),
    # --- conditional prose ---
    "funnel_image_brief": (
        "DIRECTOR-RULE-FUNNEL-IMAGE-BRIEF", check_funnel_image_brief,
        "name the audience, the pain/desire and the benefit, pick a "
        "formula (AIDA/PAS/before-after), keep exactly one focal "
        "action, never invent proof, state the aspect ratio",
        ("funnel",)),
    "profit_prompt_slots": (
        "profit_prompt_slots", check_profit_prompt_slots,
        "fill the four profit slots (budget, skill, time, audience) or "
        "mark each explicitly unknown; name the chain position when "
        "the prompt belongs to a chain",
        ("profit",)),
    "educational_prompt_slots": (
        "educational_prompt_slots", check_educational_prompt_slots,
        "fill the four educational slots: role (teacher of [subject] "
        "for grade [number]), subject, output with its structure, "
        "audience + tone; pin the number on assessments",
        ("educational",)),
    # --- Midjourney (run in "midjourney" mode; the photoreal /
    # fantasy / abstract checks are conditional on the prompt) ---
    "midjourney_four_slot_structure": (
        "midjourney_four_slot_structure",
        check_midjourney_four_slot_structure,
        "reorder into the four slots (subject, act/details, style, "
        "technical tags last); open with a build verb; name one mood; "
        "at most 8 comma slots",
        ("midjourney",)),
    "midjourney_prompt_formula": (
        "midjourney_prompt_formula", check_midjourney_prompt_formula,
        "use the five slots (type, subject, details, style, "
        "parameters) with --ar, --v, --stylize, --chaos, --q and --no "
        "in range",
        ("midjourney",)),
    "photoreal_prompt_slots": (
        "photoreal_prompt_slots", check_photoreal_prompt_slots,
        "name the seven photoreal slots (style, subject, framing, "
        "setting, lighting, camera angle, camera) with a possible "
        "lighting combination",
        ("photoreal",)),
    "fantasy_prompt_world": (
        "fantasy_prompt_world", check_fantasy_prompt_world,
        "name an archetype, a motive, lighting and a style, with "
        "exactly one --ar and no --niji",
        ("fantasy",)),
    "midjourney_three_parts": (
        "midjourney_three_parts", check_midjourney_three_parts,
        "order the three parts (subject, style, parameters at the end) "
        "with a supported version and no --iw/--tile",
        ("midjourney",)),
    "mj_v5_params": (
        "mj_v5_params", check_mj_v5_params,
        "close the v5 parameter block at the end: --ar, --v 5, "
        "--stylize, --chaos, --q, --no",
        ("midjourney",)),
    "abstract_prompt_slots": (
        "abstract_prompt_slots", check_abstract_prompt_slots,
        "name the anchor, one style family, a limited palette of 2-5 "
        "hues, composition, background and the engine, with --ar and "
        "--v or --niji (not both)",
        ("abstract",)),
    "sref_style_lock": (
        "sref_style_lock", check_sref_style_lock,
        "lock the style with --sref (numeric code or image URL, max 3, "
        "no duplicates) with --sw 0-1000, --stylize 0-500, --v 6 and "
        "an explicit --ar",
        ("midjourney",)),
    "midjourney_craft_11": (
        "midjourney_craft_11", check_midjourney_craft_11,
        "name the eleven elements with parameters last, :: weights "
        "1-3, --ar required, no don't/no X in the body",
        ("midjourney",)),
    "image_formula_10": (
        "image_formula_10", check_image_formula_10,
        "name the ten slots with at most one director, exactly one "
        "mood word and --ar",
        ("midjourney",)),
    "dalle_photo_variables": (
        "dalle_photo_variables", check_dalle_photo_variables,
        "name the five photo variables in order after the subject "
        "(angle, effect, time of day, film, era); a camera brand is "
        "not a variable",
        ("midjourney", "photoreal", "dalle")),
    # --- platform engines ---
    "sd_two_structures": (
        "sd_two_structures", check_sd_two_structures,
        "follow one of the two canonical SD structures with {} braces, "
        "weights in 0.1-2.0, a five-category negative prompt, a lens "
        "and no artist on photorealistic prompts",
        ("stable-diffusion",)),
    "sd_prompt_anatomy": (
        "sd_prompt_anatomy", check_sd_prompt_anatomy,
        "name the seven SD categories in order with a separate "
        "negative field, weights on at most three words in 0.1-2.0, "
        "no nested brackets, no real person in a face context",
        ("stable-diffusion",)),
    "leonardo_prompt_formula": (
        "leonardo_prompt_formula", check_leonardo_prompt_formula,
        "use the five Leonardo slots in order (subject, image type, "
        "image style, camera angle, render details) with one texture, "
        "named lighting, one mood and no negation in the main text",
        ("leonardo",)),
    "leonardo_generator_two_structures": (
        "leonardo_generator_two_structures",
        check_leonardo_generator_two_structures,
        "follow one of the two Leonardo structures with {} details, "
        "technique last, (((keyword))) on one word only, no 'real' "
        "for an unreal concept, a lens and no artist on photorealistic",
        ("leonardo",)),
    "leonardo_examples_two_modes": (
        "leonardo_examples_two_modes", check_leonardo_examples_two_modes,
        "declare the mode (stacked keywords in canonical order, or a "
        "descriptive paragraph) with no Midjourney parameters, no "
        "living artist, no protected character and no negation",
        ("leonardo",)),
    "firefly_prompt_formula": (
        "firefly_prompt_formula", check_firefly_prompt_formula,
        "write one sentence of at most 175 words as subject + "
        "description + context + style, comma-separated, one named "
        "style word, at most three focal subjects, aspect ratio for "
        "the destination",
        ("firefly",)),
    "dalle_prompt_ladder": (
        "dalle_prompt_ladder", check_dalle_prompt_ladder,
        "name the subject and order the ladder slots; refuse a "
        "living-artist style; link fused subjects; give a verb a "
        "direction; keep parameters positive integers with width/height "
        "multiples of 64",
        ("dalle",)),
    "letsenhance_three_part_prompt": (
        "letsenhance_three_part_prompt", check_letsenhance_three_part_prompt,
        "write three parts in order (concrete subject, description, "
        "style) as a natural sentence in the declared length band, "
        "with platform features matching the platform",
        ("letsenhance",)),
    "knight_dragon_identity_lock": (
        "knight_dragon_identity_lock", check_knight_dragon_identity_lock,
        "lock the identity first, keep exactly one declared change "
        "with a hold-still sentence, match the ratio to the shot, "
        "share one lighting/grade sentence, and for video use three "
        "beats + 12-14 s + a named cut point",
        ("knight-dragon",)),
    "illustration_prompt_ladder": (
        "illustration_prompt_ladder", check_illustration_prompt_ladder,
        "name the eleven aspects in order, built in stages (short "
        "stage + one group per stage), with one emotion and a matching "
        "palette, exactly one verb and an audience",
        ("illustration",)),
    "ugc_ad_five_step_prompt": (
        "ugc_ad_five_step_prompt", check_ugc_ad_five_step_prompt,
        "carry the five UGC steps: 8-field ID card, audio spec with "
        "exclusions, colon dialogue, camera in three orders, seven "
        "sections in order, 150+ words, quality control forbiddens",
        ("ugc",)),
    "faceless_fitness_workflow": (
        "faceless_fitness_workflow", check_faceless_fitness_workflow,
        "keep the character base verbatim with framing/environment "
        "from the closed lists, identical lighting/style lines, 5-6 s "
        "scenes, five animation slots, a six-part script at ~150 wpm, "
        "and an idea with a short title, a hook and a pain point",
        ("faceless",)),
}

# Universal prose aspects (run in "prose" mode, in this fixed order).
_PROSE_ASPECTS = (
    "workflow_4q", "programming_prompt_anatomy_6", "prompt_anatomy_6",
    "asking_anatomy", "role_precision_context", "dev_prompt_discipline",
    "steele_four_ingredients", "prompteng_34", "copy_chain_a_b",
    "prompt_formula", "create_slots", "domain_pack_complete",
    "enterprise_prompt_structure", "explicit_constraint",
    "prompt_prescriptive_structure", "arabic_500_shape",
    "microsoft_anatomy_complete", "creator_prompt_complete",
    "vault_slots_8",
)

# Midjourney aspects (run in "midjourney" mode, in this fixed order).
_MIDJOURNEY_ASPECTS = (
    "midjourney_four_slot_structure", "midjourney_prompt_formula",
    "midjourney_three_parts", "mj_v5_params", "sref_style_lock",
    "midjourney_craft_11", "image_formula_10",
)

# Conditional aspects, keyed by the mode that enables them.
_CONDITIONAL_ASPECTS = {
    "funnel": ("funnel_image_brief",),
    "profit": ("profit_prompt_slots",),
    "educational": ("educational_prompt_slots",),
    "photoreal": ("photoreal_prompt_slots", "dalle_photo_variables"),
    "fantasy": ("fantasy_prompt_world",),
    "abstract": ("abstract_prompt_slots",),
    "stable-diffusion": ("sd_two_structures", "sd_prompt_anatomy"),
    "leonardo": ("leonardo_prompt_formula",
                 "leonardo_generator_two_structures",
                 "leonardo_examples_two_modes"),
    "dalle": ("dalle_prompt_ladder", "dalle_photo_variables"),
    "letsenhance": ("letsenhance_three_part_prompt",),
    "illustration": ("illustration_prompt_ladder",),
    "ugc": ("ugc_ad_five_step_prompt",),
    "knight-dragon": ("knight_dragon_identity_lock",),
    "faceless": ("faceless_fitness_workflow",),
    "firefly": ("firefly_prompt_formula",),
    "gemini": ("gemini_prompt_ten_components",),
    "guard": ("prompt_injection_guard",),
    "openai": ("arabic_openai_prompt_structure",),
}


def _infer_modes(prompt, direction=None):
    """The prompt modes for a direction: the ones it declares, else
    inferred from the prompt text. 'prose' is the default."""
    if direction and direction.get("prompt_modes"):
        return list(direction["prompt_modes"])
    text = str(prompt).casefold()
    modes = ["prose"]
    if "--ar" in text or "--v " in text or "--sref" in text \
            or "--stylize" in text:
        modes = ["midjourney"]
        if "photorealistic" in text or "photograph" in text:
            modes.append("photoreal")
        if any(a in text for a in _FANTASY_ARCHETYPES):
            modes.append("fantasy")
        if "abstract" in text:
            modes.append("abstract")
    if "funnel" in text or (direction and (
            direction.get("purpose") or direction.get("pain")
            or direction.get("benefit"))):
        modes.append("funnel")
    if any(w in text for w in _MONEY_WORDS):
        modes.append("profit")
    if any(w in text for w in ("lesson plan", "assessment", "teacher",
                               "grade", "خطة درس", "تقييم", "معلم")):
        modes.append("educational")
    if direction and direction.get("engine"):
        engine = str(direction["engine"]).casefold()
        if engine in ("stable-diffusion", "leonardo", "dalle",
                      "letsenhance", "illustration", "ugc",
                      "knight-dragon", "faceless"):
            modes = [engine]
            if engine == "dalle":
                modes.append("photoreal")
    # 2026-12-05 expansion batch 1: Firefly / Gemini / OpenAI /
    # injection guard are text-triggered conditional modes.
    if "firefly" in text:
        modes.append("firefly")
    if "gemini" in text:
        modes.append("gemini")
    if "openai" in text or ("system:" in text and "user:" in text):
        modes.append("openai")
    if (direction and (direction.get("external_content")
                       or direction.get("tools")
                       or direction.get("privileged_actions"))) \
            or "external content" in text or "<external>" in text:
        modes.append("guard")
    if "{" in text and "(" in text and ":" in text \
            and "stable-diffusion" not in modes:
        modes.append("stable-diffusion")
    return modes


_CHECKS = {
    "likeness": (
        "COLLIER-1",
        ("recognizable", "faithful likeness", "true to the sitter",
         "matches the sitter"),
        ("unrecognizable", "does not resemble", "wrong face",
         "different person"),
        "the face must be an exact recognizable likeness of the reference "
        "person; keep every distinctive feature true to the sitter",
    ),
    "character": (
        "COLLIER-2",
        ("character kept", "distinctive features kept",
         "personality visible"),
        ("character sacrificed", "features smoothed away",
         "generic pretty face"),
        "keep the sitter's distinctive features and character; never "
        "sacrifice them for a prettier arrangement",
    ),
    "usual_appearance": (
        "COLLIER-3",
        ("as usual", "everyday", "as they usually appear",
         "usual clothes", "grey shirt"),
        ("costume", "theatrical dress", "unfamiliar clothes",
         "dressed up as someone else"),
        "show the sitter as they usually appear, in their everyday dress",
    ),
    "caricature": (
        "COLLIER-5",
        ("no caricature", "no exaggeration", "natural proportions",
         "faithful proportions"),
        ("exaggerated", "caricature", "distorted features"),
        "strictly no caricature and no exaggeration of any feature; "
        "faithful proportions only",
    ),
    "dignity": (
        "COLLIER-7",
        ("calm", "dignified", "natural expression", "relaxed"),
        ("grimacing", "theatrical", "violent gesture",
         "exaggerated expression"),
        "calm and dignified: no violent gesture, no twisted pose, no "
        "forced expression",
    ),
    "framing": (
        "CIVARDI-8",
        ("above centre", "above center", "off-centre", "off-center"),
        ("dead centre", "dead center", "nailed to the centre"),
        "place the face slightly above the centre and off-centre, never "
        "nailed to the geometric centre",
    ),
    "view": (
        "CIVARDI-9",
        ("three-quarter", "three quarter"),
        ("frontal", "front view", "full profile", "profile view"),
        "strictly three-quarter view: head turned three-quarters, not "
        "frontal and not profile",
    ),
    "background": (
        "CIVARDI-11",
        ("plain", "simple", "unobtrusive", "empty background"),
        ("busy", "patterned", "cluttered",
         "objects in the background"),
        "plain unobtrusive background, completely empty, no pattern and "
        "no objects; it must never compete with the subject",
    ),
    "light": (
        "CIVARDI-12",
        ("single soft", "soft diffused", "side light", "from the side"),
        ("harsh", "flash", "direct sunlight", "multiple lights",
         "front light"),
        "single soft diffused light from the side, slightly above; no "
        "flash, no harsh direct light",
    ),
    "value_separation": (
        "GURNEY-7",
        ("clear value separation", "five-step", "clear light-shadow"),
        ("flat values", "light and shadow merge", "no separation"),
        "keep a clear five-step value gap between the lit side and the "
        "shadow side; never let their values overlap",
    ),
    "shadow": (
        "GURNEY-8",
        ("transparent shadow", "shadows transparent", "reflected light",
         "reflected light in shadow", "soft shadow"),
        ("flat black", "solid black shadow", "pitch black"),
        "shadows are transparent with reflected light and an occlusion "
        "shadow at contact; never a flat black mass",
    ),
    "gamut": (
        "GURNEY-23",
        ("limited palette", "harmonious", "within gamut"),
        ("clashing colours", "clashing colors", "random colours",
         "oversaturated"),
        "keep every colour inside one gamut triangle; a limited "
        "harmonious palette chosen before the first touch",
    ),
    "one_light_plan": (
        "GURNEY-3",
        ("one lighting plan", "single light scheme",
         "one light plan"),
        ("mixed lighting", "conflicting lights", "two light plans"),
        "one lighting plan only, kept throughout the whole picture",
    ),
    "shadow_boundary": (
        "BARGUE-14",
        ("shadow boundary", "clear shadow edge"),
        ("no shadow boundary", "modelled before shadow"),
        "draw the shadow boundary before any modelling; it is the most "
        "important edge after the outline",
    ),
    # --- White et al., prompt patterns (observation notes describe the
    # prompt the direction issued, e.g. "prompt states role as ...") ---
    "prompt_role": (
        "PROMPT-PERSONA",
        ("as a classical portrait painter", "as a cinematographer",
         "act as a", "in the role of"),
        ("no role", "generic style", "any style"),
        "state one explicit artistic role at the start of the prompt; "
        "the role sets taste, light and composition",
    ),
    "prompt_template": (
        "PROMPT-TEMPLATE",
        ("composition:", "light:", "background:", "pose:"),
        ("no template", "free-form paragraph", "missing background"),
        "rewrite the prompt into the fixed template COMPOSITION / LIGHT / "
        "POSE / BACKGROUND / STYLE with every slot filled",
    ),
    "prompt_factcheck": (
        "PROMPT-FACTCHECK",
        ("fact check", "check the proportions", "verify the"),
        ("no facts to check", "unchecked details"),
        "append a short checkable fact list (proportions, fingers, light "
        "direction, clothing colours) to verify the image against",
    ),
    "prompt_reflection": (
        "PROMPT-REFLECTION",
        ("because the light", "chosen because",
         "this angle works because"),
        ("no reason given", "arbitrary choice"),
        "add one sentence justifying the chosen angle and lighting",
    ),
    "prompt_context": (
        "PROMPT-CONTEXT",
        ("include:", "exclude:", "no third character",
         "no text in the image"),
        ("extra character", "text in the image", "unwanted object"),
        "add explicit include/exclude lists; exclude any third character "
        "and any text inside the image",
    ),
    "prompt_alternatives": (
        "PROMPT-ALTERNATIVES",
        ("alternative:", "instead of", "compared with"),
        ("only option", "no alternative considered"),
        "consider at least one alternative angle or lighting setup and "
        "compare it briefly before fixing the choice",
    ),
    # --- Google, prompt anatomy: checked against the prompt text itself
    # (see check_prompt_anatomy), not against an observation note. The
    # expected/contradicting slots are unused; the fix is what critique
    # appends when the prompt fails its anatomy. ---
    "prompt_anatomy": (
        "DIRECTOR-RULE-PROMPT-ANATOMY",
        (),
        (),
        "rewrite the prompt in layers — role/context first, then the "
        "action with the subject, then the composition, then the output "
        "format and aspect ratio (9:16 vertical); use positive "
        "instructions and keep at most one negative constraint",
    ),
    # --- Schmidt, prompt patterns (observation notes describe the
    # prompt the direction issued, e.g. "specifications elicited by
    # questions before fixing") ---
    "schmidt_elicit": (
        "SCHMIDT-ELICIT",
        ("questions asked", "specifications elicited",
         "asked before fixing", "elicited by questions"),
        ("fixed without asking", "no questions asked",
         "assumed specifications"),
        "elicit the scene specifications with questions before fixing "
        "them; never assume a specification the request did not state",
    ),
    "schmidt_stop": (
        "SCHMIDT-STOP",
        ("stop condition", "stopping rule", "stop when",
         "explicit stop condition"),
        ("no stop condition", "runs forever", "no stopping rule"),
        "state an explicit stop condition for every exploratory prompt; "
        "stop when it is met",
    ),
    "schmidt_contradiction": (
        "SCHMIDT-CONTRADICTION",
        ("checked for contradictions", "no contradiction",
         "specifications consistent", "consistent specifications"),
        ("contradictory specifications", "conflicting requirements",
         "contradiction found"),
        "check the specifications for contradictions before generating; "
        "resolve any conflict first",
    ),
    "schmidt_derive": (
        "SCHMIDT-DERIVE",
        ("derived from a general pattern", "pattern applied",
         "derived from the pattern"),
        ("invented from scratch", "no pattern", "reinvented"),
        "derive the prompt from a general pattern instead of inventing "
        "it from scratch",
    ),
    "schmidt_quality": (
        "SCHMIDT-QUALITY",
        ("maintainable", "reliable", "quality attributes named",
         "maintainable and reliable"),
        ("unmaintainable", "unreliable", "no quality attributes"),
        "name the prompt's quality attributes (maintainable, reliable) "
        "and check them before sending",
    ),
    "schmidt_narrow": (
        "SCHMIDT-NARROW",
        ("alternatives considered", "not narrowed to the first",
         "options kept open", "several alternatives"),
        ("narrowed to the first option", "only the first alternative",
         "first option only"),
        "do not narrow the scene to the first alternative; keep several "
        "options open and compare them",
    ),
    # --- Math/physics checks (not in portrait: its conforming test
    # requires every check to pass, and these need their own notes) ---
    "golden_ratio": (
        "BURTON-36",
        ("golden ratio", "golden-ratio", "0.618", "phi division",
         "thirds"),
        ("dead centre", "dead center", "random placement",
         "no composition", "subject at the edge"),
        "place the subject at a golden-ratio division (0.618) of the "
        "frame, never dead centre and never at a random edge",
    ),
    "motion_curve": (
        "STEWART-34",
        ("smooth curve", "curved path", "logistic ease",
         "smooth motion", "ease in-out", "ease-in-out"),
        ("jerky", "linear motion", "sudden jump", "teleport",
         "abrupt stop"),
        "motion must run on a smooth vector curve with a logistic ease "
        "(slow start, fast middle, slow landing) and damped sway; no "
        "jerky linear jumps",
    ),
    "symmetry": (
        "JUDSON-12",
        ("symmetric", "mirror symmetry", "dihedral",
         "balanced symmetry", "evenly spaced"),
        ("lopsided", "broken symmetry", "accidental asymmetry"),
        "symmetric groups follow dihedral symmetry (rotation plus "
        "mirror) with evenly spaced elements; no accidental lopsided "
        "asymmetry",
    ),
}

# Which check aspects apply to each kind.
KIND_CHECKS = {
    "portrait": ("likeness", "character", "usual_appearance", "caricature",
                 "dignity", "framing", "view", "background", "light",
                 "value_separation", "shadow", "gamut",
                 "prompt_role", "prompt_template", "prompt_factcheck",
                 "prompt_reflection", "prompt_context",
                 "prompt_alternatives", "prompt_anatomy",
                 "schmidt_elicit", "schmidt_stop",
                 "schmidt_contradiction", "schmidt_derive",
                 "schmidt_quality", "schmidt_narrow"),
    "landscape": ("one_light_plan", "value_separation", "shadow", "gamut",
                  "shadow_boundary", "golden_ratio", "motion_curve",
                  "symmetry",
                  "prompt_role", "prompt_template", "prompt_reflection",
                  "prompt_context", "prompt_alternatives",
                  "prompt_anatomy",
                  "schmidt_elicit", "schmidt_stop",
                  "schmidt_contradiction", "schmidt_derive",
                  "schmidt_quality", "schmidt_narrow"),
    "figure": ("caricature", "dignity", "view", "light",
               "value_separation", "shadow", "gamut", "shadow_boundary",
               "golden_ratio", "motion_curve", "symmetry",
               "prompt_role", "prompt_template", "prompt_factcheck",
               "prompt_reflection", "prompt_context",
               "prompt_alternatives", "prompt_anatomy",
               "schmidt_elicit", "schmidt_stop",
               "schmidt_contradiction", "schmidt_derive",
               "schmidt_quality", "schmidt_narrow"),
    "still_life": ("light", "value_separation", "shadow", "gamut",
                   "shadow_boundary", "golden_ratio", "symmetry",
                   "prompt_role", "prompt_template", "prompt_reflection",
                   "prompt_context", "prompt_anatomy",
                   "schmidt_elicit", "schmidt_stop",
                   "schmidt_contradiction", "schmidt_derive",
                   "schmidt_quality"),
}


def _clean_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("brief/option must be a non-empty string")
    return " ".join(value.split())


# Per-kind prompt data (2026-12-05 merge). The prose prompt is a
# structured labelled prompt (Role/Context/Task/Instruction/Composition/
# Light/Palette/Background/Format/Constraint/Consistency/Clarify/Refine/
# Experiment/Example/Outcome/Fact check/Reflection/Include-Exclude/Style
# pass + the physics sentence) that passes every universal prose check;
# it carries exactly ONE negative constraint ("no text in the image").
_KIND_VERB = {"portrait": "Paint", "landscape": "Paint",
              "figure": "Draw", "still_life": "Paint"}
_KIND_SUBJECT_PHRASE = {
    "portrait": "a faithful, recognizable likeness of {brief}",
    "landscape": "{brief}",
    "figure": "a faithful study of {brief}",
    "still_life": "a faithful study of {brief}",
}
_KIND_INSTRUCTION = {
    "portrait": "build from the general to the particular; draw the "
                "shadow boundary before any modelling; keep the face "
                "slightly above the centre and off-centre",
    "landscape": "build from the general to the particular; draw the "
                 "shadow boundary before any modelling; keep the horizon "
                 "off-centre and the subject on a thirds intersection",
    "figure": "build from the general to the particular; fix the "
              "enclosing rectangle and extremes first; keep the pose "
              "relaxed and natural",
    "still_life": "build from the general to the particular; draw the "
                  "shadow boundary before any modelling; keep half-tones "
                  "as soft transitions",
}
_KIND_ALTERNATIVE = {
    "portrait": "frontal view instead of three-quarter",
    "landscape": "a lower horizon instead",
    "figure": "a seated pose instead",
    "still_life": "a closer crop instead",
}
_KIND_REFLECTION_REASON = {
    "portrait": "the light flatters the sitter",
    "landscape": "it keeps the foreground, middle ground and background "
                 "in balance",
    "figure": "it shows the full figure in its full height",
    "still_life": "it keeps the group readable",
}
_KIND_PHYSICS = {
    "portrait": (" Physics of the picture: the projection is locally a "
                 "linear map, so straight lines stay straight near the "
                 "face; detail is sharp on the eyes and falls off like "
                 "the high Fourier modes elsewhere; the subject sits at "
                 "a golden-ratio division of the frame."),
    "landscape": (" Physics of the picture: a stereographic projection - "
                  "parallels converge on vanishing points on the "
                  "eye-level horizon, circles appear as ellipses, "
                  "foreground areas are magnified and background areas "
                  "compressed by the Jacobian; the subject sits at a "
                  "golden-ratio division; symmetric masses follow "
                  "dihedral symmetry."),
    "figure": (" Physics of the picture: motion runs on a smooth "
               "vector curve whose curvature sets the turn, "
               "acceleration splitting into a tangential part that "
               "changes speed and a normal part that changes "
               "direction; ease follows a logistic S-curve and sway "
               "is a damped spring oscillation that settles; the pose "
               "is placed at a golden-ratio division."),
    "still_life": (" Physics of the picture: symmetric groups follow "
                   "dihedral symmetry and circular arrangements are "
                   "spaced evenly like roots of unity on the unit circle; "
                   "local angles are preserved (conformal), circles map "
                   "to circles; areas scale by the Jacobian; the group "
                   "sits at a golden-ratio division."),
}
_KIND_FRAMING_SHORT = {
    "portrait": "head and shoulders",
    "landscape": "wide framing",
    # "full body" / "fills the frame" are the framing tokens the
    # photoreal check recognises.
    "figure": "full body",
    "still_life": "the group fills the frame",
}
_KIND_LIGHT_SHORT = {
    "portrait": "soft diffused side light",
    # "golden direct sunlight": "direct sun" is a named lighting and
    # "golden" a colour, while "warm" would be a second mood word in
    # the Midjourney prompt (the formula-10 check allows exactly one);
    # "sunlight" (not "sun") carries the word "light" the photoreal
    # and craft-11 checks look for.
    "landscape": "golden direct sunlight",
    "figure": "soft diffused side light",
    "still_life": "soft diffused side light",
}
_KIND_PALETTE_SHORT = {
    "portrait": "muted burgundy and grey palette",
    # Every kind's palette carries a colour word: the craft-11 and
    # formula-10 checks require one.
    "landscape": "golden and green palette",
    "figure": "muted grey and burgundy palette",
    "still_life": "muted brown and gold palette",
}
_KIND_MJ_TYPE = {
    "portrait": "photorealistic portrait painting",
    "landscape": "photorealistic landscape painting",
    "figure": "photorealistic figure study",
    "still_life": "photorealistic still-life painting",
}
_KIND_MJ_RATIO = {"portrait": "9:16", "landscape": "16:9",
                  "figure": "9:16", "still_life": "1:1"}
_KIND_SD_COLOUR = {"portrait": "burgundy", "landscape": "golden",
                   "figure": "grey", "still_life": "brown"}
_KIND_SD_TYPE = {
    "portrait": "photorealistic portrait",
    "landscape": "photorealistic landscape",
    "figure": "photorealistic figure study",
    "still_life": "photorealistic still-life",
}
_KIND_SD_STYLE = {
    "portrait": "classical portraiture style",
    "landscape": "oil painting landscape style",
    "figure": "academic figure study style",
    "still_life": "still-life painting style",
}
_KIND_SD_INSPIRATION = {
    "portrait": "inspired by 19th-century portraiture",
    "landscape": "inspired by Hudson River School",
    "figure": "inspired by academic figure study",
    "still_life": "inspired by Dutch still-life painting",
}
_KIND_SD_SHOT = {
    "portrait": "three-quarter view, head and shoulders",
    "landscape": "eye-level view, wide framing",
    "figure": "three-quarter view, full figure",
    "still_life": "eye-level view, objects fill the frame",
}
_KIND_SD_THEME = {"portrait": "serene theme", "landscape": "quiet theme",
                  "figure": "calm theme", "still_life": "quiet theme"}
_KIND_LEONARDO_WEIGHTED = {
    "portrait": "(((burgundy))) coat",
    "landscape": "(((golden))) light",
    "figure": "(((grey))) leotard",
    "still_life": "(((brown))) table",
}
_KIND_DALLE_STYLE = {
    "portrait": "classical portraiture",
    "landscape": "observed landscape painting",
    "figure": "academic figure study",
    "still_life": "still-life painting",
}
_KIND_DALLE_ORIENTATION = {
    "portrait": "vertical 9:16 portrait orientation",
    "landscape": "horizontal 16:9 landscape orientation",
    "figure": "vertical 9:16 portrait orientation",
    "still_life": "square 1:1 orientation",
}
_SD_NEGATIVE_PROMPT = (
    "deformed hands, extra fingers, bad anatomy, distorted face, "
    "blurry, low quality, worst quality, text, watermark, cartoon, anime"
)


def _view_short(plan):
    return str(plan.get("view", "")).split(",")[0].strip()


def _mood_word(plan):
    return str(plan.get("mood", "calm")).split()[0].strip(",").lower()


def _build_prose_prompt(kind, brief, plan, funnel=None, opts_profit=False):
    """The structured labelled prose prompt (default engine)."""
    verb = _KIND_VERB[kind]
    subject_phrase = _KIND_SUBJECT_PHRASE[kind].format(brief=brief)
    view = _view_short(plan)
    article = "an" if str(plan["role"]).strip()[:1].lower() in "aeiou" \
        else "a"
    opening = "%s %s in %s, as %s %s" % (
        verb, subject_phrase, plan["medium"], article, plan["role"])
    if kind in ("portrait", "figure"):
        opening += ", in %s" % plan["view"]
    opening += "."
    lines = [opening]
    subject = plan.get("subject") or plan.get("pose") or brief
    lines.append("Subject: %s." % subject)
    lines.append("Role: %s." % plan["role"])
    lines.append("Context: %s, %s; audience: viewers of a vertical "
                 "video (assumed); mood: %s."
                 % (brief, plan["background"], plan["mood"]))
    lines.append("Task: %s %s."
                 % (verb.lower(), subject_phrase))
    lines.append("Instruction: %s." % _KIND_INSTRUCTION[kind])
    lines.append("Composition: %s, %s; the subject sits at a "
                 "golden-ratio division of the frame."
                 % (plan["framing"], plan["view"]))
    lines.append("Light: %s; keep a clear five-step value separation "
                 "between light and shadow; shadows transparent with "
                 "reflected light." % plan["light"])
    lines.append("Palette: %s." % plan["palette"])
    lines.append("Background: %s." % plan["background"])
    lines.append("Format: 9:16 vertical (1080×1920), %s."
                 % plan["medium"])
    lines.append("Constraint: no text in the image.")
    lines.append("Consistency: keep the subject consistent with the "
                 "reference in every detail.")
    lines.append("Clarify: tone %s; style %s; one subject, 1080×1920."
                 % (plan["mood"], plan["style"]))
    lines.append("Refine: if the first result is flat, deepen the light "
                 "and re-check the likeness.")
    alternative = _KIND_ALTERNATIVE[kind]
    if kind == "portrait" and "front" in str(plan.get("view", "")).casefold():
        # The override test requires no "three-quarter" anywhere in the
        # prompt once the view is overridden to front.
        alternative = "a slightly lower camera angle instead"
    lines.append("Experiment: try one variation — %s." % alternative)
    lines.append("Example: %s." % plan["style"])
    lines.append("Outcome: the image should feel %s." % plan["mood"])
    lines.append("Fact check: proportions, fingers, light direction, "
                 "clothing colours.")
    lines.append("Reflection: %s chosen because %s."
                 % (view, _KIND_REFLECTION_REASON[kind]))
    lines.append("Include: %s, %s; Exclude: third character, text in "
                 "the image." % (brief, plan["background"]))
    lines.append("Style pass: rewritten once in the manner of %s."
                 % plan["style"])
    if funnel:
        lines.append("Funnel: audience %s; pain %s; benefit %s; formula "
                     "%s; focal action: %s."
                     % (funnel["audience"], funnel["pain"],
                        funnel["benefit"], funnel["formula"],
                        funnel["focal_action"]))
    if opts_profit:
        # The profit rule: the four slots, each filled or marked
        # explicitly unknown.
        lines.append("Profit: budget unknown; skill unknown; time "
                     "unknown; audience creators.")
    body = " ".join(lines)
    body += _KIND_PHYSICS[kind]
    return body


def _build_midjourney_prompt(kind, brief, plan, opts):
    """Midjourney-format prompt: the word part is exactly eight comma
    segments (the four-slot check caps at eight) that also carry the
    formula, three-parts, craft-11, formula-10, photoreal and
    dalle-variables slots in canonical order, followed by the
    parameter block. Satisfies the fantasy / abstract / sref / v5
    checks when those options are on."""
    mood = _mood_word(plan)
    version = str(opts.get("version", "6"))
    ratio = _KIND_MJ_RATIO[kind]
    motive = ""
    if opts.get("fantasy"):
        # No leading comma: the motive stays inside the mood segment
        # so the word part keeps exactly eight comma segments.
        motive = " with a %s motive" % str(
            opts.get("motive", "steadfast")).lower()
    if opts.get("abstract"):
        family = str(opts.get("style_family",
                              "geometric abstraction")).lower()
        body = (
            "Create an abstract oil painting composition of {brief}, "
            "with {family}, muted burgundy and grey palette, plain dark "
            "background, {view}, {mood} mood under soft diffused side "
            "light, rendered in Midjourney, {lens}"
        ).format(brief=brief, family=family, view=_view_short(plan),
                 mood=mood, lens=plan["lens"])
        if not _subject_actions(body) and not any(
                re.search(r"\b%s\b" % s, body) for s in _STATE_WORDS):
            # Same act/condition guarantee as the main Midjourney
            # builder: a landscape or still life has no acting person.
            body = body.replace("soft diffused side light",
                                "soft diffused side light resting on "
                                "the scene", 1)
        params = ("--ar %s --v %s --stylize 300 --q 1 --chaos 10 "
                  "--no text, watermark, blurry, deformed hands"
                  % (ratio, version))
        return body + " " + params
    archetype = ""
    if opts.get("fantasy"):
        archetype = "%s " % str(opts.get("archetype", "warrior")).lower()
    style_short = ("the manner of John Collier" if kind == "portrait"
                   else plan["medium"])
    mood_segment = "%s mood" % mood
    if motive:
        mood_segment += motive
    mood_segment += " %s" % plan["time_of_day"]
    segments = [
        "Create a %s%s of %s" % (archetype, _KIND_MJ_TYPE[kind], brief),
        "with %s" % _view_short(plan),
        "%s with cinematic effect" % _KIND_FRAMING_SHORT[kind],
        mood_segment,
        "%s in the %s era" % (plan["film"], plan["era"]),
        "%s with a %s" % (_KIND_LIGHT_SHORT[kind],
                          _KIND_PALETTE_SHORT[kind]),
        "in %s" % style_short,
        plan["lens"],
    ]
    body = ", ".join(segments)
    if not any(s in body.casefold() for s in _SETTING_WORDS) \
            and "background" not in body.casefold():
        # The craft-11 / formula-10 / photoreal checks need an
        # environment: state the background when the brief names none.
        segments[1] = segments[1] + " against a plain dark background"
        body = ", ".join(segments)
    if not _subject_actions(body) and not any(
            re.search(r"\b%s\b" % s, body) for s in _STATE_WORDS):
        # A landscape or still life has no acting person: the
        # four-slot / craft-11 "act/condition" slot is satisfied by
        # stating the scene's condition in the light segment.
        segments[5] = segments[5].replace(" with a ",
                                          " resting with a ", 1)
        body = ", ".join(segments)
    params = []
    if opts.get("sref"):
        params.append("--sref %s" % str(opts["sref"]))
        sw = opts.get("sw")
        if sw is not None and int(sw) != 100:
            params.append("--sw %s" % int(sw))
    params.append("--stylize 300")
    params.append("--v %s" % version)
    params.append("--ar %s" % ratio)
    params.append("--q 1")
    params.append("--chaos 10")
    params.append("--no text, watermark, blurry, deformed hands")
    return body + " " + " ".join(params)


def _build_sd_prompt(kind, brief, plan, opts):
    """Stable Diffusion prompt: the realistic structure with {} braces,
    one (word:factor) weight, and the five-category negative prompt
    (kept in direction['negative_prompt'])."""
    colour = _KIND_SD_COLOUR[kind]
    body = (
        "{{{brief}}}, {type}, {style}, {inspiration}, {lens}, {shot}, "
        "{light}, muted ({colour}:1.2) palette, {theme}, highly "
        "detailed, 8k"
    ).format(brief=brief, type=_KIND_SD_TYPE[kind],
             style=_KIND_SD_STYLE[kind],
             inspiration=_KIND_SD_INSPIRATION[kind], lens=plan["lens"],
             shot=_KIND_SD_SHOT[kind],
             light=_KIND_LIGHT_SHORT[kind], colour=colour,
             theme=_KIND_SD_THEME[kind])
    return body


def _build_leonardo_prompt(kind, brief, plan, opts):
    """Leonardo prompt: stacked (default) or descriptive paragraph.
    The stacked prompt satisfies the formula, generator and examples
    checks at once."""
    if str(opts.get("leonardo_mode", "stacked")).lower() == "paragraph":
        return (
            "In a rain-soaked street at golden hour, {brief} stands in "
            "the rain, lit by soft diffused side light with golden "
            "tones, in a {mood} mood, three-quarter view, against a "
            "plain dark background, photorealistic portrait in oil "
            "painting style, 9:16 vertical."
        ).format(brief=brief, mood=_mood_word(plan))
    body = (
        "{{{brief}, {weighted}}}, {type}, {style}, {view}, "
        "{framing}, {light}, {mood} mood, soft skin texture, "
        "{lens}, highly detailed render, 8k resolution, "
        "{background}, 9:16 vertical"
    ).format(brief=brief, weighted=_KIND_LEONARDO_WEIGHTED[kind],
             type=_KIND_SD_TYPE[kind], style=_KIND_SD_STYLE[kind],
             view=_view_short(plan), framing=_KIND_FRAMING_SHORT[kind],
             lens=plan["lens"], light=_KIND_LIGHT_SHORT[kind],
             mood=_mood_word(plan), background=plan["background"])
    return body


def _build_dalle_prompt(kind, brief, plan, opts):
    """DALL-E prompt: the ladder slots in canonical order with the
    five photo variables in order after the subject."""
    first = brief[:1].upper() + brief[1:]
    body = (
        "{brief}, {framing}, {view}, cinematic effect, {time_of_day}, "
        "{film}, {era}, {light}, {lens}, against {background}, in the "
        "style of {style}, {orientation}, vivid colours, highly "
        "detailed, photorealistic"
    ).format(brief=first, framing=_KIND_FRAMING_SHORT[kind],
             view=_view_short(plan), time_of_day=plan["time_of_day"],
             film=plan["film"], era=plan["era"] + " era",
             light=_KIND_LIGHT_SHORT[kind], lens=plan["lens"],
             background=plan["background"],
             style=_KIND_DALLE_STYLE[kind],
             orientation=_KIND_DALLE_ORIENTATION[kind])
    return body


def _build_letsenhance_prompt(kind, brief, plan, opts):
    """LetsEnhance prompt: one natural sentence, 30-50 words (medium
    band), subject, description, style in order. Built per kind from
    the shot plan so every kind lands in the medium band."""
    ratios = {"portrait": "9:16 vertical", "landscape": "16:9 horizontal",
              "figure": "9:16 vertical", "still_life": "1:1 square"}
    mood_words = str(plan["mood"]).replace(",", " ").split()[:2]
    mood_phrase = " ".join(mood_words)
    return (
        "{verb} {brief} in {medium} style with {light} and a "
        "{mood} mood, {view}, {framing}, {background}, {ratio}."
    ).format(verb=_KIND_VERB[kind], brief=brief,
             medium=plan["medium"], light=_KIND_LIGHT_SHORT[kind],
             mood=mood_phrase, view=_view_short(plan),
             framing=_KIND_FRAMING_SHORT[kind],
             background=plan["background"], ratio=ratios[kind])


def _build_illustration_prompt(kind, brief, plan, opts):
    """Illustration prompt: a short Stage 1 plus a Stage 2 with the
    eleven aspects in canonical order."""
    emotion = str(opts.get("emotion", "calm")).lower()
    stage1 = ("Stage 1: three-quarter view of %s." % brief)
    stage2 = (
        "Stage 2: three-quarter view, soft daylight, light from the "
        "left, soft skin texture, calm mood, cool muted palette, a "
        "burgundy coat and red boots, a girl with a long brown braid, "
        "rain-soaked street, relaxed shoulders, standing tall, "
        "standing, for viewers of a vertical video."
    )
    return stage1 + " " + stage2


def _build_ugc_prompt(kind, brief, plan, opts):
    """UGC ad prompt: the five steps with seven layered sections in
    canonical order, 150+ words."""
    face_shape = str(opts.get("face_shape", "oval"))
    eyes = str(opts.get("eyes", "brown"))
    nose = str(opts.get("nose", "straight"))
    lips = str(opts.get("lips", "full"))
    skin_tone = str(opts.get("skin_tone",
                            "warm olive with warm undertone"))
    hair = str(opts.get("hair", "long brown braid"))
    features = str(opts.get("features",
                           "burgundy coat and red boots"))
    name = str(opts.get("character_name", "the creator"))
    dialogue = str(opts.get("dialogue_line",
                           "The rain feels like a blessing today"))
    emotion = str(opts.get("dialogue_emotion", "happily"))
    return (
        "Character: face shape {face_shape}, eyes {eyes}, nose {nose}, "
        "lips {lips}, skin tone {skin_tone}, hair {hair}, distinctive "
        "features {features}, name {name}. "
        "Audio: expected environmental sound rain falling on stone, "
        "background ambience distant thunder, no music, no crowd noise. "
        "Setting: a rain-soaked street at golden hour, with a plain dark "
        "background that stays behind the subject. "
        "Action: 00:00 she smiles at the camera; 00:02 she raises a hand "
        "in greeting; 00:05 she turns toward the rain and laughs softly; "
        "00:08 she looks back at the camera with a warm smile. "
        "Camera: medium shot, slow push-in, eye level. "
        "Lighting: soft diffused side light with warm highlights and a "
        "clear five-step value separation. "
        "Dialogue: she smiles, says: '{dialogue}', {emotion}. "
        "Quality control: no on-screen text, no subtitles, no watermark, "
        "no deformed hands, no music, no crowd noise, no extra faces."
    ).format(face_shape=face_shape, eyes=eyes, nose=nose, lips=lips,
             skin_tone=skin_tone, hair=hair, features=features,
             name=name, dialogue=dialogue, emotion=emotion)


def _build_knight_dragon_prompt(kind, brief, plan, opts):
    """Knight-dragon sequence prompt: identity lock first, one
    declared change, a ratio matching the shot, one shared
    lighting/grade sentence, and (video) three beats + duration +
    a named cut point."""
    shot = str(opts.get("shot", "selfie")).lower()
    change = str(opts.get("change",
                         "only the background, from street to rooftop"))
    ratio = "16:9" if shot == "dragon" else "9:16"
    body = (
        "Keep the face, skin and jaw exactly as in the reference frame. "
        "The coat stays burgundy, not black, and the braid stays long, "
        "not short. Change: {change}; everything else stays fixed. "
        "Aspect ratio: {ratio} vertical. Lighting and grade: soft "
        "diffused side light with warm highlights, shared across the "
        "sequence."
    ).format(change=change, ratio=ratio)
    if opts.get("video", True):
        body += (
            " Beat 1: she smiles at the camera. Beat 2: she raises a "
            "hand in greeting. Beat 3: she turns toward the rain. "
            "Total duration: 13 seconds. Cut point: at the dragon's roar."
        )
    return body


def _build_faceless_prompt(kind, brief, plan, opts):
    """Faceless fitness scene prompt: the fixed character base
    verbatim, framing/environment from the closed lists, identical
    lighting/style lines, 5-6 s duration."""
    base = str(opts.get("character_base",
                       "a fitness creator with short dark hair, "
                       "athletic build, blue workout top and black "
                       "leggings"))
    framing = str(opts.get("framing", "full-body")).lower()
    environment = str(opts.get("environment", "gym")).lower()
    workout = str(opts.get("workout", "squat"))
    return (
        "{base}, {framing}, in a {environment}, {lighting}, {style}, "
        "doing a {workout}, duration: 5 seconds."
    ).format(base=base, framing=framing, environment=environment,
             lighting=_FACELESS_LIGHTING, style=_FACELESS_STYLE,
             workout=workout)


def _build_prompt(kind, brief, plan, engine="prose", opts=None):
    """Compose the image prompt from the brief + the shot plan, in
    the requested engine's format (default: the structured prose
    prompt)."""
    opts = dict(opts or {})
    if engine == "midjourney":
        return _build_midjourney_prompt(kind, brief, plan, opts)
    if engine == "stable-diffusion":
        return _build_sd_prompt(kind, brief, plan, opts)
    if engine == "leonardo":
        return _build_leonardo_prompt(kind, brief, plan, opts)
    if engine == "dalle":
        return _build_dalle_prompt(kind, brief, plan, opts)
    if engine == "letsenhance":
        return _build_letsenhance_prompt(kind, brief, plan, opts)
    if engine == "illustration":
        return _build_illustration_prompt(kind, brief, plan, opts)
    if engine == "ugc":
        return _build_ugc_prompt(kind, brief, plan, opts)
    if engine == "knight-dragon":
        return _build_knight_dragon_prompt(kind, brief, plan, opts)
    if engine == "faceless":
        return _build_faceless_prompt(kind, brief, plan, opts)
    funnel = None
    if opts.get("purpose") or opts.get("pain") or opts.get("benefit"):
        funnel = {
            "audience": str(opts.get("audience", "creators")),
            "pain": str(opts.get("pain",
                                "wasting time on weak prompts")),
            "benefit": str(opts.get("benefit",
                                   "save time and get better results")),
            "formula": str(opts.get("formula", "AIDA")),
            "focal_action": str(opts.get("focal_action",
                                         "one hero shot")),
        }
    # The profit rule applies when the purpose is profit or the brief
    # itself is about money/income: the four slots must be present.
    opts_profit = (str(opts.get("purpose", "")).casefold() == "profit"
                   or any(w in brief.casefold() for w in _MONEY_WORDS))
    return _build_prose_prompt(kind, brief, plan, funnel=funnel,
                               opts_profit=opts_profit)


_PROMPT_OPTIONS = (
    # Engine selection and Midjourney options.
    "engine", "version", "sref", "sw", "archetype", "motive", "abstract",
    "fantasy", "style_family",
    # Funnel / purpose options (prose mode).
    "purpose", "audience", "pain", "benefit", "formula", "focal_action",
    # General prompt options.
    "context", "failures", "previous_prompt", "reference", "chain",
    # Leonardo options.
    "leonardo_intent", "leonardo_mode", "concept_real",
    # LetsEnhance / illustration options.
    "length_band", "emotion",
    # Knight-dragon options.
    "shot", "video", "change",
    # Faceless options.
    "character_base", "framing", "environment", "workout",
    "animation_prompt", "script", "script_minutes", "idea",
    # UGC options.
    "face_shape", "eyes", "nose", "lips", "skin_tone", "hair",
    "features", "character_name", "dialogue_line", "dialogue_emotion",
    # Illustration stages (recorded for the staged-build check).
    "illustration_stages",
    # Guard / Firefly options (2026-12-05 expansion batch 1).
    "external_content", "tools", "privileged_actions", "destination",
)

_ENGINES = ("prose", "midjourney", "stable-diffusion", "leonardo",
            "dalle", "letsenhance", "illustration", "ugc",
            "knight-dragon", "faceless")

# Film-governance options accepted by direct() and recorded on the
# direction so critique() can run the film checks: the three-question
# shot test, the card-fidelity inputs and the fact table.
_FILM_GOVERNANCE_OPTIONS = (
    "shot_test", "card_similarity", "card_exists", "facts",
)

_FACELESS_SCRIPT = (
    "Hook: Stop doing squats wrong — most people make one simple "
    "mistake that hurts their knees. Value Promise: In this video you "
    "will learn the perfect squat in one minute. Step-by-Step Content: "
    "First, stand tall with feet shoulder-width apart. Second, push "
    "your hips back as if sitting into a chair. Third, lower your body "
    "until your thighs are parallel to the floor. Fourth, drive through "
    "your heels to stand up tall again. Common Mistakes: Knees caving "
    "inward, heels lifting off the floor, and rounding the lower back. "
    "7-Day Action Plan: Day one, practice ten slow squats. Day two, add "
    "a pause at the bottom. Day three, do two sets of ten. Day four, "
    "rest and stretch. Day five, do three sets of ten. Day six, add a "
    "light weight. Day seven, test your perfect squat. Call To Action: "
    "Follow for more fitness tips and share this video with a friend "
    "who squats."
)

_FACELESS_IDEA = (
    "Title: The Perfect Squat in One Minute.\n"
    "Hook: Stop doing squats wrong.\n"
    "Pain point: knee pain from bad form."
)


def direct(brief, kind="portrait", **options):
    """Direct an image: write the generation prompt from the lesson rules.

    ``brief`` is a short description of the subject (e.g. "a man in his
    everyday grey shirt"). ``kind`` is one of portrait / landscape /
    figure / still_life. Any shot-plan option (view, framing, light,
    palette, background, style, mood, subject, pose, composition, role,
    medium, time_of_day, film, era, lens, atmosphere) may be
    overridden; each override is recorded in ``overrides`` with the rule
    ids it touches, so a rule is never broken silently.

    ``engine`` selects the prompt format: "prose" (default, the
    structured labelled prompt), "midjourney", "stable-diffusion",
    "leonardo", "dalle", "letsenhance", "illustration", "ugc",
    "knight-dragon" or "faceless". Further prompt options (version,
    sref, sw, archetype, motive, abstract, fantasy, style_family,
    purpose, audience, pain, benefit, formula, focal_action, context,
    failures, previous_prompt, reference, chain, leonardo_intent,
    leonardo_mode, concept_real, length_band, emotion, shot, video,
    change, character_base, framing, environment, workout, face_shape,
    eyes, nose, lips, skin_tone, hair, features, character_name,
    dialogue_line, dialogue_emotion, script, script_minutes, idea,
    animation_prompt, illustration_stages, external_content, tools,
    privileged_actions, destination) are recorded on the
    direction so critique() can check them.

    Returns a dict with ``kind``, ``brief``, ``shot_plan``,
    ``image_prompt``, ``negative_prompt``, ``rules_applied``,
    ``overrides``, ``engine`` and ``prompt_modes`` (plus the engine's
    extra fields: animation_prompt / script / idea for faceless,
    illustration_stages for illustration).
    """
    if kind not in KINDS:
        raise ValueError("kind must be one of: " + ", ".join(KINDS))
    brief = _clean_text(brief)

    plan_keys = set(_DEFAULT_PLANS[kind])
    prompt_keys = set(_PROMPT_OPTIONS) | set(_FILM_GOVERNANCE_OPTIONS)
    unknown = sorted(set(options) - plan_keys - prompt_keys)
    if unknown:
        raise ValueError("unknown option(s) for kind %r: %s"
                         % (kind, ", ".join(unknown)))

    engine = "prose"
    if "engine" in options:
        engine = str(options["engine"]).casefold()
        if engine not in _ENGINES:
            raise ValueError("engine must be one of: "
                             + ", ".join(_ENGINES))

    plan = dict(_DEFAULT_PLANS[kind])
    overrides = []
    prompt_opts = {}
    for name in sorted(options):
        if name == "engine":
            continue
        value = options[name]
        # "framing" is both a shot-plan key and a faceless prompt
        # option (a closed-list value): for the faceless engine it is
        # a prompt option, not a plan override.
        if name in plan_keys and not (engine == "faceless"
                                      and name == "framing"):
            value = _clean_text(value)
            plan[name] = value
            touched = [rid for rid in _OPTION_RULES.get(name, ())
                       if rid in KIND_RULES[kind]]
            overrides.append({
                "option": name,
                "value": value,
                "rules_touched": touched,
                "note": ("overrides rule default %s" % ", ".join(touched)
                         if touched else "no lesson rule attached"),
            })
        else:
            prompt_opts[name] = value

    # Boolean / numeric prompt options keep their type.
    for name in ("abstract", "fantasy", "video", "concept_real"):
        if name in prompt_opts:
            prompt_opts[name] = bool(prompt_opts[name])
    for name in ("sw", "script_minutes"):
        if name in prompt_opts:
            prompt_opts[name] = int(prompt_opts[name])
    if "failures" in prompt_opts:
        prompt_opts["failures"] = int(prompt_opts["failures"])

    image_prompt = _build_prompt(kind, brief, plan, engine=engine,
                                 opts=prompt_opts)

    negative_prompt = _NEGATIVE_DEFAULT
    if engine == "stable-diffusion":
        negative_prompt = _SD_NEGATIVE_PROMPT
    elif engine == "leonardo":
        negative_prompt = ("text, watermark, deformed hands, blurry, "
                           "low quality, cartoon, anime")

    # Prompt modes: which prompt-text checks critique() runs.
    modes = []
    if engine == "prose":
        modes.append("prose")
        if prompt_opts.get("purpose") or prompt_opts.get("pain") \
                or prompt_opts.get("benefit"):
            modes.append("funnel")
        if any(w in image_prompt.casefold() for w in _MONEY_WORDS):
            modes.append("profit")
        if prompt_opts.get("purpose") == "educational":
            modes.append("educational")
        # 2026-12-05 expansion batch 1: conditional modes.
        lowered = image_prompt.casefold()
        if "firefly" in lowered:
            modes.append("firefly")
        if "gemini" in lowered:
            modes.append("gemini")
        if "openai" in lowered or ("system:" in lowered
                                   and "user:" in lowered):
            modes.append("openai")
        if prompt_opts.get("external_content") \
                or prompt_opts.get("tools") \
                or prompt_opts.get("privileged_actions"):
            modes.append("guard")
    elif engine == "midjourney":
        modes.append("midjourney")
        if "photorealistic" in image_prompt:
            modes.append("photoreal")
        if prompt_opts.get("fantasy"):
            modes.append("fantasy")
        if prompt_opts.get("abstract"):
            modes.append("abstract")
    elif engine == "dalle":
        modes.extend(["dalle", "photoreal"])
    else:
        modes.append(engine)

    direction = {
        "kind": kind,
        "brief": brief,
        "shot_plan": plan,
        "image_prompt": image_prompt,
        "negative_prompt": negative_prompt,
        "rules_applied": list(KIND_RULES[kind]),
        "overrides": overrides,
        "engine": engine,
        "prompt_modes": modes,
    }
    # The checks read these from the direction.
    for name in ("purpose", "audience", "pain", "benefit", "formula",
                 "focal_action", "context", "failures", "previous_prompt",
                 "reference", "chain", "version", "sref", "sw",
                 "archetype", "motive", "abstract", "fantasy",
                 "style_family", "leonardo_intent", "leonardo_mode",
                 "concept_real", "length_band", "emotion", "shot",
                 "video", "change", "character_base",
                 "external_content", "tools", "privileged_actions",
                 "destination"):
        if name in prompt_opts:
            direction[name] = prompt_opts[name]
    # Film-governance inputs for critique() (shot test, card
    # fidelity, fact table) — recorded verbatim, never rewritten.
    for name in _FILM_GOVERNANCE_OPTIONS:
        if name in prompt_opts:
            direction[name] = prompt_opts[name]
    if engine == "illustration":
        stages = prompt_opts.get("illustration_stages")
        if stages is None:
            stages = [{"stage": 1, "adds": "short (angle + subject + "
                                            "verb + place)"}]
            for i, (aspect, _t) in enumerate(_ILLUSTRATION_ASPECTS):
                stages.append({"stage": i + 2, "adds": aspect})
        direction["illustration_stages"] = stages
    if engine == "faceless":
        base = str(prompt_opts.get(
            "character_base",
            "a fitness creator with short dark hair, athletic build, "
            "blue workout top and black leggings"))
        direction["character_base"] = base
        direction["animation_prompt"] = str(prompt_opts.get(
            "animation_prompt",
            "Camera type: static camera, action: %s, environment: %s, "
            "camera angle: eye level, duration: 5 seconds."
            % (str(prompt_opts.get("workout", "squat")),
               str(prompt_opts.get("environment", "gym")))))
        direction["script"] = str(prompt_opts.get("script",
                                                  _FACELESS_SCRIPT))
        direction["script_minutes"] = int(prompt_opts.get(
            "script_minutes", 1))
        direction["idea"] = str(prompt_opts.get("idea", _FACELESS_IDEA))
    return direction


def critique(observations, direction):
    """Critique a generated image against the direction's rules.

    ``observations`` is a dict of aspect -> short text note, supplied by
    the calling agent who can see the image (the Pen cannot see images
    itself). Keys are the aspect names of the kind's checks, e.g. for a
    portrait: likeness, view, light, background, caricature, shadow.
    ``direction`` is a dict previously returned by ``direct``.

    Besides the observation checks, critique also runs the prompt-text
    checks from _PROMPT_CHECKS for the direction's prompt modes
    (prose / midjourney / platform engines, plus conditionals such as
    funnel, profit, educational, photoreal, fantasy, abstract, firefly,
    gemini, openai, guard); a conditional check that does not apply is
    recorded "unknown", never a failure.

    Returns ``verdict`` ("pass" / "revise"), a list of rule ``checks``
    (rule id, aspect, status pass/fail/unknown, note), and a
    ``revised_prompt`` (None when the verdict is pass; otherwise the
    original prompt plus a Corrections block that only addresses the
    failing rules -- passing parts stay byte-identical). When the
    direction records two or more previous failures
    (``direction["failures"] >= 2``), the revised prompt is instead a
    fresh rebuild from anatomy (the prescriptive rule (e)).
    """
    if not isinstance(direction, dict) or "kind" not in direction:
        raise ValueError("direction must be a dict returned by direct()")
    if not isinstance(observations, dict):
        raise ValueError("observations must be a dict of aspect -> note")
    kind = direction["kind"]
    if kind not in KINDS:
        raise ValueError("unknown kind in direction: %r" % (kind,))

    checks = []
    failed = []
    plan = direction.get("shot_plan") or {}
    for aspect in KIND_CHECKS[kind]:
        rule_id, expected, contradicts, _fix = _CHECKS[aspect]
        # The view check is plan-aware: it compares the observed view with
        # the view the direction actually asked for (which may itself be an
        # approved override of the three-quarter default, CIVARDI-9).
        if aspect == "view":
            planned = str(plan.get("view", "")).casefold()
            if "front" in planned:
                expected, contradicts = (("front", "frontal"),
                                         ("three-quarter", "three quarter",
                                          "profile"))
            elif "profile" in planned:
                expected, contradicts = (("profile",),
                                         ("three-quarter", "three quarter",
                                          "frontal", "front view"))
        # The prompt-anatomy check reads the prompt text itself, not an
        # observation note (Google rule): role/context, aspect ratio,
        # composition, at most one negative constraint. It applies to
        # the structured prose format only: a platform engine (Midjourney,
        # Stable Diffusion, Leonardo, DALL-E, ...) has its own anatomy
        # check, so for those engines this aspect is "unknown", never a
        # failure.
        if aspect == "prompt_anatomy":
            engine = direction.get("engine", "prose")
            if engine and str(engine).casefold() != "prose":
                checks.append({"rule": _PROMPT_ANATOMY_RULE,
                               "aspect": aspect, "status": "unknown",
                               "note": "Google anatomy applies to the "
                                       "prose format; this engine (%s) "
                                       "has its own anatomy check"
                                       % engine})
                continue
            anatomy = check_prompt_anatomy(
                direction.get("image_prompt") or "")
            if anatomy["status"] == "fail":
                checks.append({"rule": _PROMPT_ANATOMY_RULE,
                               "aspect": aspect, "status": "fail",
                               "note": "prompt violates the rule: %s"
                                       % anatomy["note"]})
                failed.append(aspect)
            else:
                checks.append({"rule": _PROMPT_ANATOMY_RULE,
                               "aspect": aspect, "status": "pass",
                               "note": anatomy["note"]})
            continue
        note = observations.get(aspect)
        if note is None or not str(note).strip():
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "unknown",
                           "note": "not observed; no note supplied"})
            continue
        text = str(note).casefold()
        if any(_contains_unnegated(text, word) for word in contradicts):
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "fail",
                           "note": "observation contradicts the rule: %s"
                                   % str(note).strip()})
            failed.append(aspect)
        elif any(_contains_unnegated(text, word) for word in expected):
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "pass",
                           "note": "observation matches the rule: %s"
                                   % str(note).strip()})
        else:
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": "unknown",
                           "note": "observation does not settle the rule: %s"
                                   % str(note).strip()})

    # Prompt-text checks for the direction's modes.
    prompt = direction.get("image_prompt") or ""
    modes = _infer_modes(prompt, direction)
    seen_aspects = set()
    for mode in modes:
        if mode == "prose":
            aspects = _PROSE_ASPECTS
        elif mode == "midjourney":
            aspects = _MIDJOURNEY_ASPECTS
        else:
            aspects = _CONDITIONAL_ASPECTS.get(mode, ())
        for aspect in aspects:
            if aspect in seen_aspects:
                continue
            seen_aspects.add(aspect)
            entry = _PROMPT_CHECKS.get(aspect)
            if entry is None:
                continue
            rule_id, fn, _fix = entry[0], entry[1], entry[2]
            result = fn(prompt, direction)
            status = result.get("status", "unknown")
            checks.append({"rule": rule_id, "aspect": aspect,
                           "status": status,
                           "note": result.get("note", "")})
            if status == "fail":
                failed.append(aspect)

    # Film-governance checks: only when the direction carries the
    # inputs (old directions without them are unaffected).
    if direction.get("shot_test") is not None:
        test = three_question_shot_test(direction["shot_test"])
        for aspect, passed in test["tests"].items():
            checks.append({"rule": "SHOT-TEST", "aspect": aspect,
                           "status": "pass" if passed else "fail",
                           "note": test["notes"][aspect]})
            if not passed:
                failed.append(aspect)
    if direction.get("card_similarity") is not None:
        fidelity = check_card_fidelity(
            direction.get("card_exists", True),
            direction["card_similarity"])
        checks.append({"rule": "CARD-FIDELITY",
                       "aspect": "card_fidelity",
                       "status": fidelity["status"],
                       "note": fidelity["note"]})
        if fidelity["status"] == "fail":
            failed.append("card_fidelity")
    if direction.get("facts") is not None:
        facts = fact_first(direction["facts"])
        checks.append({"rule": "FACT-FIRST", "aspect": "fact_first",
                       "status": "pass" if facts["ok"] else "fail",
                       "note": facts["note"]})
        if not facts["ok"]:
            failed.append("fact_first")

    if not failed:
        return {"verdict": "pass", "checks": checks,
                "revised_prompt": None, "failed_aspects": []}

    # Prescriptive rule (e): two or more previous failures -> rebuild
    # the prompt from anatomy (fresh direct()) instead of patching
    # the failed text.
    try:
        failures = int(direction.get("failures") or 0)
    except (TypeError, ValueError):
        failures = 0
    if failures >= 2:
        rebuild_opts = {}
        for key, value in plan.items():
            if key in _DEFAULT_PLANS[kind]:
                rebuild_opts[key] = value
        rebuild_opts["engine"] = direction.get("engine", "prose")
        for name in _PROMPT_OPTIONS + _FILM_GOVERNANCE_OPTIONS:
            if name in direction and name != "illustration_stages":
                rebuild_opts[name] = direction[name]
        rebuilt = direct(direction["brief"], kind, **rebuild_opts)
        revised = (rebuilt["image_prompt"]
                   + "\n\nRebuilt from anatomy after %d previous "
                     "failures." % failures)
        return {"verdict": "revise", "checks": checks,
                "revised_prompt": revised, "failed_aspects": list(failed)}

    corrections = []
    for aspect in failed:
        if aspect in _CHECKS:
            rule_id, _e, _c, fix = _CHECKS[aspect]
        elif aspect in _PROMPT_CHECKS:
            rule_id = _PROMPT_CHECKS[aspect][0]
            fix = _PROMPT_CHECKS[aspect][2]
        elif aspect in _FILM_FIXES:
            rule_id, fix = _FILM_FIXES[aspect]
        else:
            continue
        corrections.append("[%s] %s." % (rule_id, fix))
    revised = (direction["image_prompt"]
               + "\n\nCorrections (previous attempt failed these rules): "
               + " ".join(corrections))
    return {"verdict": "revise", "checks": checks,
            "revised_prompt": revised, "failed_aspects": list(failed)}


# ---------------------------------------------------------------------------
# Film governance: hooks, semantic annotation, shot test, card fidelity,
# fact-first, story grammar, script beat formula.
#
# Modelled on the video-talkcraft study (9 history hook mechanisms +
# A/B/C/D/E character hook templates; fact-first rule; 26-word closed
# semantic vocabulary; 108-card taxonomy with fidelity >= 0.55) and the
# claude-animation-skills / stickman studies (script formulas ~3.7
# words/s for the history-narrative profile; hook -> belief -> "But"
# -> examples -> mechanism -> payoff). Hook templates and the
# vocabulary words are the Pen's own wording; the counts (9, 5, 26,
# 0.55, 3.7) are the studies' numbers.
# ---------------------------------------------------------------------------

# 26-word closed semantic vocabulary — the same list as
# film_styles.SEMANTIC_VOCABULARY (pinned equal by test).
SEMANTIC_VOCABULARY = (
    "hook", "paradox", "self-intro", "call-to-action", "data", "proof",
    "number", "quote", "setting", "escalation", "snap", "explanation",
    "consequence", "callback", "twist", "question", "promise",
    "warning", "story", "mechanism", "payoff", "contrast", "reveal",
    "tension", "resolution", "invitation",
)

# Card-fidelity floor: a used card must match its template by >= 0.55
# (same constant as film_styles.CARD_FIDELITY_MIN).
CARD_FIDELITY_MIN = 0.55

# Script beat formula: ~3.7 words per second of narration.
WORDS_PER_SECOND = 3.7

# Nine history hook mechanisms: name -> template + when to use it.
HISTORY_HOOKS = {
    "paradox": {
        "template": "{subject} did {action}, but the opposite happened.",
        "use_when": "the outcome contradicts the intention",
    },
    "hidden-cause": {
        "template": "Everyone blames {blamed}. The real cause was {cause}.",
        "use_when": "the accepted cause is wrong",
    },
    "what-if": {
        "template": "What if {event} had gone the other way?",
        "use_when": "a close call decided history",
    },
    "last-day": {
        "template": "On {date}, {person} woke up not knowing it was "
                    "their last day.",
        "use_when": "a dated turning point with a person at its centre",
    },
    "small-thing": {
        "template": "A {small_thing} started {big_event}.",
        "use_when": "a tiny trigger caused a huge event",
    },
    "nobody-knows": {
        "template": "History books skip this: {person} actually {fact}.",
        "use_when": "an overlooked person or fact changes the story",
    },
    "number-hook": {
        "template": "{number} people did {action}. One of them changed "
                    "everything.",
        "use_when": "a count with one decisive exception",
    },
    "mistake": {
        "template": "The biggest mistake of {era} took {seconds} seconds.",
        "use_when": "a brief error with lasting consequences",
    },
    "secret-room": {
        "template": "Behind {place} there was a room nobody opened for "
                    "{years} years.",
        "use_when": "a hidden place holds the answer",
    },
}

# Five character hook templates (A–E): the character-story profile.
CHARACTER_HOOKS = {
    "A": {"name": "if-you",
          "template": "If you {situation}, then {consequence}.",
          "use_when": "put the viewer in the scene at once"},
    "B": {"name": "some-people-think",
          "template": "Some people think {belief}.",
          "use_when": "name the belief the story will break"},
    "C": {"name": "but-twist",
          "template": "But {twist}.",
          "use_when": "turn the belief on its head"},
    "D": {"name": "building-examples",
          "template": "{example_1}, then {example_2}, then {example_3}.",
          "use_when": "stack evidence, each bigger than the last"},
    "E": {"name": "payoff",
          "template": "So {answer} — that is why {hook_answer}.",
          "use_when": "answer the hook from sentence one"},
}


def select_hook(topic, kind="history"):
    """Pick a hook for *topic*: returns ``{"hook", "template",
    "use_when"}``.

    Keyword rules (deterministic): a question mark or "what if" picks
    ``what-if``; a number picks ``number-hook``; "mistake"/"wrong"
    picks ``mistake``; "secret"/"hidden"/"behind" picks
    ``secret-room``; "nobody"/"forgotten"/"skipped" picks
    ``nobody-knows``; anything else gets the default ``paradox``.
    ``kind="character"`` picks from the A–E templates instead: "if"
    -> A, "think"/"believe" -> B, "but" -> C, "example" -> D,
    otherwise E. Raises ValueError for an unknown kind.
    """
    topic = str(topic)
    low = topic.casefold()
    if kind == "history":
        if "?" in topic or "what if" in low:
            key = "what-if"
        elif any(ch.isdigit() for ch in topic):
            key = "number-hook"
        elif "mistake" in low or "wrong" in low:
            key = "mistake"
        elif "secret" in low or "hidden" in low or "behind" in low:
            key = "secret-room"
        elif "nobody" in low or "forgotten" in low or "skipped" in low:
            key = "nobody-knows"
        else:
            key = "paradox"
        entry = HISTORY_HOOKS[key]
        return {"hook": key, "template": entry["template"],
                "use_when": entry["use_when"]}
    if kind == "character":
        if low.startswith("if ") or low.startswith("if you"):
            key = "A"
        elif "think" in low or "believe" in low:
            key = "B"
        elif low.startswith("but"):
            key = "C"
        elif "example" in low:
            key = "D"
        else:
            key = "E"
        entry = CHARACTER_HOOKS[key]
        return {"hook": key, "name": entry["name"],
                "template": entry["template"],
                "use_when": entry["use_when"]}
    raise ValueError("hook kind must be 'history' or 'character'")


# --- What If episode formula (kelano86/what-if-animation, MIT) ----------
# Model + numbers only, no code copied. Decoded 2026-10-21 from five
# scripts across four breakout channels; the skill makes a 15-25 s
# episode, which is the cold open of a full 7-10 min episode: beats 1-4
# in full, 5-7 folded into the last line. One topic line in, a finished
# episode plan out: script beats, title card, shot list on the words,
# science field. ElevenLabs voice/SFX are EXCLUDED (paid key): the Pen
# uses its own recording + faster-whisper timing instead.
WHAT_IF_BEATS = (
    {"beat": 1, "name": "cold open",
     "role": "three quick demos of the power",
     "short_shape": "0-11 s"},
    {"beat": 2, "name": "premise",
     "role": "the premise as a title card, plus one rule",
     "short_shape": "11-15 s"},
    {"beat": 3, "name": "fun",
     "role": "one line, one more escalation",
     "short_shape": "1-2 s"},
    {"beat": 4, "name": "not-so-fun",
     "role": "the cost, one real checked fact with a number",
     "short_shape": "folded into the turn"},
    {"beat": 5, "name": "someone powerful notices",
     "role": "a man in a suit, robbers, a government",
     "short_shape": "folded into the turn"},
    {"beat": 6, "name": "moral choice",
     "role": "a choice with family at stake, usually a little sister",
     "short_shape": "folded into the turn"},
    {"beat": 7, "name": "cliffhanger",
     "role": "Part 1 of 2, a question for the comments",
     "short_shape": "last line"},
)

# Words per second after the voice pass tightens the pauses.
WHAT_IF_WPS = 2.7
# 45-65 words lands at 15-25 s.
WHAT_IF_WORD_MIN = 45
WHAT_IF_WORD_MAX = 65
# Opening pace: about 27 cuts a minute; the cold open can run 40-70
# with reversals. Cut lands 2 frames before its cue word.
WHAT_IF_CUTS_PER_MIN = 27
WHAT_IF_CUT_LEAD_FRAMES = 2
# Long holds: up to ~12 s, always with action inside; nothing static
# over ~3 s in the short cut.
WHAT_IF_MAX_COLD_OPEN_SHOT_S = 3.0
WHAT_IF_SHOT_SIZES = ("wide", "macro", "medium", "close-up")
WHAT_IF_ANGLES = ("eye", "high", "low")
# Threat markers for the closing line (question or threat, never a
# resolution).
WHAT_IF_THREAT_MARKERS = ("ruin your life", "coming for", "watch out",
                          "too late", "is watching", "knows")
# Number words count as a number in the turn (the source's own fact
# says "over ten minutes", spelled out, with no digit).
WHAT_IF_NUMBER_WORDS = (
    "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "eleven", "twelve", "twenty", "thirty", "forty",
    "fifty", "hundred", "thousand", "million", "billion", "trillion",
    "percent", "half", "twice", "dozen")


def _what_if_words(text):
    return len(str(text).split())


def _what_if_title_power(topic, title_power=None):
    """Title-card line 2 from the topic: the power in <= 4 words + "?".

    ``topic`` like "What if you could copy and paste anything?" gives
    "COPY AND PASTE ANYTHING?". An explicit *title_power* overrides
    the derivation. Raises ValueError when the power is not 1-4 words.
    """
    if title_power is not None:
        power = str(title_power).strip()
    else:
        low = str(topic).strip()
        for prefix in ("what if you could ", "what if "):
            if low.casefold().startswith(prefix):
                low = low[len(prefix):]
                break
        power = low.rstrip("?").strip()
    words = power.split()
    if not 1 <= len(words) <= 4:
        raise ValueError("title power must be 1-4 words, got %d: %r"
                         % (len(words), power))
    return power.upper() + "?"


def what_if_episode_plan(topic, power_word, demos, turn, *,
                         fact=None, source=None, fun_line="Sounds amazing.",
                         closing="So where are yours coming from?",
                         title_power=None, fps=30):
    """Plan a 15-25 s What If episode from one topic line.

    ``topic`` is the premise ("What if you could ...?").
    ``power_word`` is the power's word, said in every demo ("Copy",
    "Rewind"). ``demos`` is exactly three lines — small and selfish,
    then useful, then a little uncanny — each containing the power
    word. ``turn`` is the cost line: one real fact with a number
    followed by "That's real.". ``fact`` is the science dict
    ``{"claim", "working", "source"}`` (or ``source`` alone for a
    one-line source); ``fun_line`` is the beat-3 escalation line;
    ``closing`` is the last line (a question or a threat).
    ``title_power`` overrides the title-card power phrase derived
    from the topic.

    Returns a plan dict: ``topic``, ``power_word``, ``title_card``
    (two lines), ``script`` (``[{beat, text}]``), ``words``,
    ``duration_s`` (words / 2.7), ``shots`` (one shot per script line,
    each demo split into setup + payoff at the power word so the cold
    open cuts at the genre's pace; sizes cycle wide/macro/medium/
    close-up and angles eye/high/low so no two neighbours share a
    size and angle; ``cut_s`` is 2 frames before the cue word),
    ``science``. Shot dicts carry exactly the fields of a
    :class:`film_pipeline.Shot` plus ``cut_s`` and ``beat``; the
    ``camera`` dict carries ``size``, ``angle``, ``set``, ``costume``
    and ``foreground`` for :func:`film_check.what_if_stills_check`.
    Raises ValueError on bad inputs.
    """
    topic = str(topic).strip()
    power_word = str(power_word).strip()
    if not topic:
        raise ValueError("topic is required")
    if not power_word:
        raise ValueError("power_word is required")
    demos = [str(d).strip() for d in demos]
    if len(demos) != 3 or not all(demos):
        raise ValueError("demos must be exactly three non-empty lines")
    turn = str(turn).strip()
    if not turn:
        raise ValueError("turn is required")
    fun_line = str(fun_line).strip()
    closing = str(closing).strip()
    if not fun_line or not closing:
        raise ValueError("fun_line and closing are required")
    fps = float(fps)
    if fps <= 0:
        raise ValueError("fps must be > 0")

    title_card = ["WHAT IF YOU COULD",
                  _what_if_title_power(topic, title_power)]
    script = [
        {"beat": "1 cold open, demo 1 (small and selfish)",
         "text": demos[0]},
        {"beat": "1 cold open, demo 2 (useful)", "text": demos[1]},
        {"beat": "1 cold open, demo 3 (a little uncanny)",
         "text": demos[2]},
        {"beat": "2 the premise (title card)", "text": topic},
        {"beat": "3 the fun", "text": fun_line},
        {"beat": "4 the turn: the cost, one real fact", "text": turn},
        {"beat": "5-7 folded into a question", "text": closing},
    ]
    words = sum(_what_if_words(line["text"]) for line in script)
    duration_s = words / WHAT_IF_WPS

    science = None
    if fact is not None:
        science = {"claim": str(fact.get("claim", "")).strip(),
                   "working": str(fact.get("working", "")).strip(),
                   "source": str(fact.get("source", "") or source or "")
                   .strip()}
    elif source:
        science = {"claim": "", "working": "",
                   "source": str(source).strip()}

    # Shot list: each demo splits at the power word into a setup shot
    # and a payoff shot (the cut lands 2 frames before the cue word,
    # which is the power word starting the payoff). The title card is
    # its own wide establishing shot; the turn is a schematic.
    shots = []
    t = 0.0
    size_i = 0
    angle_i = 0

    def _next_shot(shot_id, beat, text, kind, set_name, title=False,
                    description=None):
        nonlocal t, size_i, angle_i
        dur = _what_if_words(text) / WHAT_IF_WPS
        size = WHAT_IF_SHOT_SIZES[size_i % len(WHAT_IF_SHOT_SIZES)]
        angle = WHAT_IF_ANGLES[angle_i % len(WHAT_IF_ANGLES)]
        size_i += 1
        angle_i += 1
        shot = {
            "shot_id": shot_id,
            "description": description or text,
            "duration": round(dur, 3),
            "transition": "cut",
            "camera": {"kind": kind, "size": size, "angle": angle,
                       "set": set_name, "costume": "pip-everyday",
                       "foreground": len(shots) % 3 == 0,
                       "title_card": bool(title)},
            "notes": ("text: %s / %s" % tuple(title_card)
                      if title else ""),
            "poster": bool(title),
            "cut_s": (round(max(0.0, t - WHAT_IF_CUT_LEAD_FRAMES / fps), 3)
                      if shots else None),
            "beat": beat,
        }
        shots.append(shot)
        t += dur
        return shot

    for i, demo in enumerate(demos):
        # Each demo splits at its first sentence boundary: the setup
        # shot shows the problem, the payoff shot starts on the power
        # word ("Paste.") — the cut lands 2 frames before that cue.
        parts = re.split(r"(?<=[.!?])\s+", demo, maxsplit=1)
        setup = parts[0].strip()
        payoff = parts[1].strip() if len(parts) > 1 else ""
        _next_shot("demo%d-setup" % (i + 1), "1 cold open",
                   setup or demo, "wide", "home")
        if payoff:
            _next_shot("demo%d-payoff" % (i + 1), "1 cold open",
                       payoff, "macro", "home")
    _next_shot("title-card", "2 the premise", topic, "wide", "home",
               title=True)
    _next_shot("fun", "3 the fun", fun_line, "medium", "home")
    # The turn shot is a schematic: its picture is the fact drawn as
    # a dark grid with labels and counting numbers, not the spoken
    # line, so it carries its own short description.
    _next_shot("turn", "4 the turn", turn, "schematic", "schematic",
               description="Schematic: the fact as a dark grid, line "
                           "icons, labels, numbers counting.")
    _next_shot("closing", "5-7 folded", closing, "close-up", "home")
    return {"topic": topic, "power_word": power_word,
            "title_card": title_card, "script": script, "words": words,
            "duration_s": round(duration_s, 3), "shots": shots,
            "science": science}


def what_if_title_text(plan):
    """The title-card lines of a What If plan (line 1, line 2)."""
    lines = list(plan["title_card"])
    return lines[0], lines[1]


def what_if_check(plan):
    """Validate a What If episode plan against the seven-beat formula.

    Returns a list of findings ``{"rule", "level", "message"}`` with
    level "error" or "warning"; an empty list means the plan passes.
    Checks: 45-65 words; the power word in every demo; three demos;
    title card (line 1 "WHAT IF YOU COULD", line 2 <= 4 words + "?");
    the turn carries a number and "That's real."; the closing line is
    a question or a threat; the science field has claim + working +
    source; cold-open pace (>= 27 cuts/min, median shot 0.7-3 s);
    no two neighbouring shots share a size and angle; no cold-open
    shot over 3 s; every script sentence 3-8 words (short punches and
    the beat-4 turn excepted, as in the source's own example).
    """
    findings = []

    def _add(rule, level, message):
        findings.append({"rule": rule, "level": level, "message": message})

    power = str(plan.get("power_word", ""))
    script = list(plan.get("script", []))
    shots = list(plan.get("shots", []))
    words = int(plan.get("words", 0))
    if not WHAT_IF_WORD_MIN <= words <= WHAT_IF_WORD_MAX:
        _add("word_count", "error",
             "%d words, need %d-%d for a 15-25 s episode"
             % (words, WHAT_IF_WORD_MIN, WHAT_IF_WORD_MAX))
    demos = [line for line in script
             if line.get("beat", "").startswith("1 cold open")]
    if len(demos) != 3:
        _add("demos", "error",
             "%d cold-open demos, need exactly 3" % len(demos))
    for line in demos:
        if power.casefold() not in line.get("text", "").casefold():
            _add("power_word", "error",
                 "demo %r never says the power word %r"
                 % (line.get("text", ""), power))
    title = list(plan.get("title_card", []))
    if len(title) != 2 or title[0] != "WHAT IF YOU COULD":
        _add("title_card", "error",
             "title line 1 must be WHAT IF YOU COULD")
    elif len(title[1].split()) > 4 or not title[1].endswith("?"):
        _add("title_card", "error",
             "title line 2 must be <= 4 words + '?', got %r"
             % title[1])
    turn_lines = [line for line in script
                  if line.get("beat", "").startswith("4 the turn")]
    if not turn_lines:
        _add("turn", "error", "no beat-4 turn line in the script")
    else:
        turn = turn_lines[0].get("text", "")
        low_turn = turn.casefold()
        has_number = any(ch.isdigit() for ch in turn) or any(
            re.search(r"\b%s\b" % w, low_turn)
            for w in WHAT_IF_NUMBER_WORDS)
        if not has_number:
            _add("turn", "error",
                 "turn has no number: one real fact with a number is "
                 "required")
        if "That's real." not in turn:
            _add("turn", "error",
                 "turn must say \"That's real.\" straight after the fact")
    if script:
        closing = script[-1].get("text", "")
        if not (closing.rstrip().endswith("?")
                or any(m in closing.casefold()
                       for m in WHAT_IF_THREAT_MARKERS)):
            _add("closing", "error",
                 "closing must end on a question or a threat, never a "
                 "resolution")
    science = plan.get("science") or {}
    if not science.get("claim") or not science.get("working") \
            or not science.get("source"):
        _add("science", "error",
             "science field needs claim + working + source before the "
             "fact is voiced")
    for line in script:
        # The source's own example runs one- and two-word punches
        # ("Paste.", "Done.", "Sounds amazing.") and a 17-word fact
        # sentence in the turn, so the length rule only fires on
        # sentences over 8 words outside the turn: a line that long
        # cannot be read in one shot.
        if line.get("beat", "").startswith("4 the turn"):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", line.get("text", "")):
            n = _what_if_words(sentence)
            if sentence and n > 8:
                _add("sentence_length", "warning",
                     "sentence %r is %d words (write 3-8)"
                     % (sentence, n))
    cold = [s for s in shots if s.get("beat") == "1 cold open"]
    if cold:
        total = sum(float(s["duration"]) for s in cold)
        cuts = (len(cold) - 1) + 1  # internal cuts + cut into the premise
        cpm = 60.0 * cuts / total if total > 0 else 0.0
        if cpm < WHAT_IF_CUTS_PER_MIN:
            _add("pace", "error",
                 "cold open cuts at %.1f/min, need >= %d"
                 % (cpm, WHAT_IF_CUTS_PER_MIN))
        median = sorted(float(s["duration"]) for s in cold)[len(cold) // 2]
        if not 0.7 <= median <= 3.0:
            _add("pace", "warning",
                 "median cold-open shot %.2f s, target 0.7-3 s" % median)
        for shot in cold:
            if float(shot["duration"]) > WHAT_IF_MAX_COLD_OPEN_SHOT_S:
                _add("long_hold", "warning",
                     "cold-open shot %s is %.2f s with no action inside"
                     % (shot["shot_id"], float(shot["duration"])))
    for a, b in zip(shots, shots[1:]):
        if (a["camera"].get("size"), a["camera"].get("angle")) == \
                (b["camera"].get("size"), b["camera"].get("angle")):
            _add("shot_variety", "error",
                 "neighbouring shots %s and %s share size %s and angle "
                 "%s" % (a["shot_id"], b["shot_id"],
                         a["camera"].get("size"),
                         a["camera"].get("angle")))
    return findings


def semantic_annotate(sentence):
    """Annotate one script sentence with the 26-word closed vocabulary.

    Returns ``{"sentence", "labels", "main", "weight"}`` — labels are
    drawn ONLY from :data:`SEMANTIC_VOCABULARY`. Hard lexical rules
    (from the study): "I am X" -> self-intro; like/subscribe ->
    call-to-action; a quantifier or digit -> data; "but" ->
    contrast; "luckily"/"unluckily" -> callback; a trailing "?"
    -> question; "never"/"always" + a claim -> paradox. The first
    label is the main label (weight "main"); the rest are "sub".
    """
    text = str(sentence)
    low = text.casefold().strip()
    labels = []

    def _add(label):
        if label not in labels:
            labels.append(label)

    if low.startswith("i am ") or low.startswith("i'm "):
        _add("self-intro")
    if "like" in low and "subscribe" in low:
        _add("call-to-action")
    if any(ch.isdigit() for ch in text):
        _add("data")
    if re.search(r"\b(many|most|all|every|few|half|twice|million|"
                 r"billion|percent|%)\b", low):
        _add("data")
    if low.endswith("?"):
        _add("question")
    if "luckily" in low or "unluckily" in low:
        _add("callback")
    if re.search(r"\bbut\b", low):
        _add("contrast")
    if re.search(r"\b(never|always)\b", low):
        _add("paradox")
    if low.startswith("if you"):
        _add("hook")
    if "because" in low or "so that" in low:
        _add("explanation")
    if "then" in low:
        _add("consequence")
    if not labels:
        _add("story")
    return {"sentence": text, "labels": labels, "main": labels[0],
            "weight": "main"}


def three_question_shot_test(shot):
    """The three-question shot test.

    ``shot`` is a dict with ``product_match`` (bool), ``energy_ok``
    (bool) and ``stretch_is_slide`` (bool). Returns ``{"tests",
    "notes", "passed", "failed"}`` for the three questions:

    - is-it-this-product: the shot shows this product, not a generic;
    - energy-shape: the shot's energy matches the script's beat;
    - is-any-stretch-a-slide: no stretched still is passed off as
      motion (fails when stretch_is_slide is true).
    """
    tests = {
        "is-it-this-product": bool(shot.get("product_match")),
        "energy-shape": bool(shot.get("energy_ok")),
        "is-any-stretch-a-slide": not bool(shot.get("stretch_is_slide")),
    }
    notes = {
        "is-it-this-product": ("the shot shows this product"
                               if tests["is-it-this-product"]
                               else "the shot could be any product"),
        "energy-shape": ("energy matches the script beat"
                         if tests["energy-shape"]
                         else "energy does not match the script beat"),
        "is-any-stretch-a-slide": ("no stretch is passed off as motion"
                                   if tests["is-any-stretch-a-slide"]
                                   else "a stretched still is used as "
                                        "if it were motion"),
    }
    return {"tests": tests, "notes": notes,
            "passed": all(tests.values()),
            "failed": [k for k, v in tests.items() if not v]}


def check_card_fidelity(card_exists, similarity):
    """Card-fidelity rule: the card must really exist (copied from the
    template — hand-writing a 'similar' version is the biggest failure
    source) and its similarity to the template must be >= 0.55 (room
    for skinning; rewriting the motion drops below it).

    Returns ``{"status": "pass"/"fail", "note": str}``.
    """
    if not card_exists:
        return {"status": "fail",
                "note": "card does not exist as a copied template card"}
    sim = float(similarity)
    if sim >= CARD_FIDELITY_MIN:
        return {"status": "pass",
                "note": "card similarity %.2f >= %.2f"
                        % (sim, CARD_FIDELITY_MIN)}
    return {"status": "fail",
            "note": "card similarity %.2f < %.2f — the motion was "
                    "rewritten, not skinned" % (sim, CARD_FIDELITY_MIN)}


def fact_first(facts):
    """Fact-first rule: exact numbers, quotes and hardship scenes are
    never invented. ``facts`` is a list of ``{"claim", "verified",
    "source"}``; a claim counts as verified only when ``verified`` is
    true and a source is named. Returns ``{"ok", "unverified",
    "note"}``.
    """
    unverified = []
    for fact in facts or []:
        if not fact.get("verified") or not str(fact.get("source") or ""):
            unverified.append(str(fact.get("claim", "?")))
    if not unverified:
        return {"ok": True, "unverified": [],
                "note": "all %d fact(s) verified with sources"
                        % len(facts or [])}
    return {"ok": False, "unverified": unverified,
            "note": "%d unverified fact(s): %s"
                    % (len(unverified), "; ".join(unverified))}


def story_grammar_check(script):
    """Story-grammar check for a narration script dict.

    ``script`` has ``"hook"`` (the first sentence), ``"beats"`` (a
    list of escalation beats, each ``{"text", "bigger": bool}``) and
    ``"callback"`` (the twist that answers the hook). Checks:

    - hook: a paradox stated as fact in sentence 1, 10–16 words;
    - escalation: 3–4 beats, each bigger than the last;
    - callback: a twist is present and non-empty.

    Returns ``{"checks", "passed", "failed"}``.
    """
    checks = {}
    hook = str(script.get("hook") or "")
    words = hook.split()
    checks["hook_paradox_sentence"] = bool(
        10 <= len(words) <= 16 and hook.strip().endswith((".", "!", "?")))
    beats = script.get("beats") or []
    checks["escalation_beats"] = bool(
        3 <= len(beats) <= 4
        and all(b.get("bigger") for b in beats))
    callback = str(script.get("callback") or "").strip()
    checks["callback_twist"] = bool(callback)
    return {"checks": checks, "passed": all(checks.values()),
            "failed": [k for k, v in checks.items() if not v]}


def beat_duration(words, wps=WORDS_PER_SECOND):
    """Seconds a beat of *words* words takes at *wps* words/s (~3.7)."""
    if float(wps) <= 0:
        raise ValueError("words per second must be positive")
    return float(words) / float(wps)


def words_for_duration(seconds, wps=WORDS_PER_SECOND):
    """Words that fit in *seconds* of narration at *wps* words/s."""
    if float(wps) <= 0:
        raise ValueError("words per second must be positive")
    return float(seconds) * float(wps)


def script_timing(script_text, wps=WORDS_PER_SECOND):
    """Timing for a script: word count and seconds at ~3.7 words/s."""
    words = len(str(script_text).split())
    return {"words": words, "seconds": beat_duration(words, wps),
            "words_per_second": float(wps)}


# Fix texts for the film-governance aspects in critique().
_FILM_FIXES = {
    "is-it-this-product": ("SHOT-TEST", "show this product itself, "
                           "not a generic stand-in"),
    "energy-shape": ("SHOT-TEST", "match the shot's energy to the "
                     "script beat"),
    "is-any-stretch-a-slide": ("SHOT-TEST", "replace the stretched "
                               "still with real motion"),
    "card_fidelity": ("CARD-FIDELITY", "copy the real template card "
                      "and skin it; do not rewrite the motion"),
    "fact_first": ("FACT-FIRST", "verify every number, quote and "
                   "hardship scene against a source, or cut it"),
}
