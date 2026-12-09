"""كتالوج قوالب برومبت — بيانات وصفية من أطلس الأنماط + أمثلة تركيبية.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة المستودع
kosif199022-jpg/ai-style-atlas-prompts @ e557c993 (ملفان فقط):

* ``README.md`` (24 بايت: عنوان فقط).
* ``ai-style-atlas-prompts-FULL.zip`` (2,432,496 بايت) وبداخله ملف
  واحد ``ai-style-atlas-prompts-FULL.txt`` (7,744,177 بايت،
  104,032 سطر): «THE AI STYLE ATLAS — Futurepedia»: 86 نمطًا
  بصريًا لفيديوهات الشرح المتحركة، في 14 فئة، مصدرها
  https://www.futurepedia.io/resources/ai-style-atlas/view

لا رخصة معلنة في الريبو ولا داخل النص (لا ملف LICENSE ولا أي
ذكر للترخيص أو حقوق النشر) — لذلك هذا الكتالوج بيانات وصفية
فقط: الاسم والفئة والـ slug وعدد القوالب واسم الخانة الوحيدة،
مع مثال تركيبي واحد من كتابة الوردة نفسها لكل فئة. لا يُنسَخ
أي نص قالب من المصدر إلى الوردة أبدًا؛ نصوص القوالب الأصلية
ملكٌ لمصدرها (Futurepedia) بلا رخصة استخدام معلنة.

الخانة الوحيدة: القوالب الـ 86 كلها تحمل الخانة نفسها — خانة
الموضوع أو النص (``topic_or_script``). لا خانات أخرى مسمّاة
في المصدر.

المكتبة القياسية فقط. كل الأمثلة التركيبية في هذا الملف من
كتابة الوردة، لا من المصدر.
"""

CATALOG_KIND = "white-rose-template-catalog/1"

SOURCE_REPO = "kosif199022-jpg/ai-style-atlas-prompts"
SOURCE_SHA = "e557c99378b731c0c13b6dc3e742897daa38b6c9"
SOURCE_ZIP_SHA1 = "5d6c13884cd1977267c311bd28ca9d71ddfc2493"
SOURCE_ZIP_SIZE = 2432496
SOURCE_ZIP_ENTRIES = 1
SOURCE_URL = "https://www.futurepedia.io/resources/ai-style-atlas/view"
SOURCE_LICENSE = "none-declared"

SLOTS = ("topic_or_script",)

# البيانات الوصفية للفهرس: الاسم والفئة والـ slug فقط — حقائق
# من فهرس المصدر، لا نصوص قوالب.
TEMPLATES = [
    {
        "n": 1,
        "name": "Flat-Vector Science",
        "category": "Popular Explainer Looks",
        "slug": "flat-space"
    },
    {
        "n": 2,
        "name": "Watercolor Wash",
        "category": "Painterly",
        "slug": "watercolor"
    },
    {
        "n": 3,
        "name": "Shadow Puppet Theatre",
        "category": "Paper & Craft",
        "slug": "shadow-puppet"
    },
    {
        "n": 4,
        "name": "Whiteboard Explainer",
        "category": "Hand-Drawn",
        "slug": "whiteboard"
    },
    {
        "n": 5,
        "name": "Psychedelic Poster",
        "category": "Cosmic & Psychedelic",
        "slug": "psychedelic"
    },
    {
        "n": 6,
        "name": "Tech Glow Explainer",
        "category": "Popular Explainer Looks",
        "slug": "tech-glow"
    },
    {
        "n": 7,
        "name": "Papercraft Models",
        "category": "Popular Explainer Looks",
        "slug": "papercraft"
    },
    {
        "n": 8,
        "name": "1940s Film Noir",
        "category": "Light & Imaging",
        "slug": "film-noir"
    },
    {
        "n": 9,
        "name": "Manim-Style Math",
        "category": "Popular Explainer Looks",
        "slug": "math-anim"
    },
    {
        "n": 10,
        "name": "Illuminated Manuscript",
        "category": "Illustration",
        "slug": "illuminated"
    },
    {
        "n": 11,
        "name": "Editorial Essay Collage",
        "category": "Popular Explainer Looks",
        "slug": "editorial-collage"
    },
    {
        "n": 12,
        "name": "Bioluminescent Deep Sea",
        "category": "Light & Imaging",
        "slug": "deep-sea"
    },
    {
        "n": 13,
        "name": "Product Launch Reveal",
        "category": "Popular Explainer Looks",
        "slug": "product-launch"
    },
    {
        "n": 14,
        "name": "Halftone Pop Panel",
        "category": "Print",
        "slug": "halftone-pop"
    },
    {
        "n": 15,
        "name": "Isometric Pastel",
        "category": "Dimensional",
        "slug": "isometric"
    },
    {
        "n": 16,
        "name": "Oscilloscope Vector Art",
        "category": "Retro Digital",
        "slug": "oscilloscope"
    },
    {
        "n": 17,
        "name": "Risograph Zine",
        "category": "Print",
        "slug": "risograph"
    },
    {
        "n": 18,
        "name": "Claymation Set",
        "category": "Paper & Craft",
        "slug": "claymation"
    },
    {
        "n": 19,
        "name": "Neon Sign at Night",
        "category": "Light & Imaging",
        "slug": "neon-sign"
    },
    {
        "n": 20,
        "name": "Kawaii Anime",
        "category": "Popular Explainer Looks",
        "slug": "kawaii"
    },
    {
        "n": 21,
        "name": "Ukiyo-e Woodblock",
        "category": "Art & Design Movements",
        "slug": "ukiyo-e"
    },
    {
        "n": 22,
        "name": "16-Bit Pixel Odyssey",
        "category": "Retro Digital",
        "slug": "pixel-16bit"
    },
    {
        "n": 23,
        "name": "Chalkboard Lesson",
        "category": "Hand-Drawn",
        "slug": "chalkboard"
    },
    {
        "n": 24,
        "name": "Cut-Paper Diorama",
        "category": "Paper & Craft",
        "slug": "cut-paper"
    },
    {
        "n": 25,
        "name": "Cathedral Glass",
        "category": "Painterly",
        "slug": "stained-glass"
    },
    {
        "n": 26,
        "name": "Editorial Chart",
        "category": "Data & Information",
        "slug": "editorial-chart"
    },
    {
        "n": 27,
        "name": "Synthwave Outrun",
        "category": "Retro UI & Neon",
        "slug": "synthwave"
    },
    {
        "n": 28,
        "name": "Origami Studio",
        "category": "Paper & Craft",
        "slug": "origami"
    },
    {
        "n": 29,
        "name": "Linocut Relief Print",
        "category": "Print",
        "slug": "linocut"
    },
    {
        "n": 30,
        "name": "Holographic Foil Card",
        "category": "Light & Imaging",
        "slug": "holographic-foil"
    },
    {
        "n": 31,
        "name": "Voxel Diorama",
        "category": "Dimensional",
        "slug": "voxel"
    },
    {
        "n": 32,
        "name": "Sumi-e Ink Wash",
        "category": "Painterly",
        "slug": "sumi-e"
    },
    {
        "n": 33,
        "name": "Etch A Sketch Toy",
        "category": "Hand-Drawn",
        "slug": "etch-sketch"
    },
    {
        "n": 34,
        "name": "Cosmic Star Chart",
        "category": "Cosmic & Psychedelic",
        "slug": "cosmic"
    },
    {
        "n": 35,
        "name": "Punk Zine Collage",
        "category": "Paper & Craft",
        "slug": "collage-zine"
    },
    {
        "n": 36,
        "name": "Thermal Camera",
        "category": "Light & Imaging",
        "slug": "thermal-camera"
    },
    {
        "n": 37,
        "name": "Engineering Blueprint",
        "category": "Hand-Drawn",
        "slug": "blueprint"
    },
    {
        "n": 38,
        "name": "Impasto Night",
        "category": "Painterly",
        "slug": "impasto-oil"
    },
    {
        "n": 39,
        "name": "Win95 Desktop",
        "category": "Retro UI & Neon",
        "slug": "win95"
    },
    {
        "n": 40,
        "name": "Low-Poly Faceted",
        "category": "Dimensional",
        "slug": "low-poly"
    },
    {
        "n": 41,
        "name": "Manga Page",
        "category": "Illustration",
        "slug": "manga-panel"
    },
    {
        "n": 42,
        "name": "Wood Type Letterpress",
        "category": "Print",
        "slug": "letterpress"
    },
    {
        "n": 43,
        "name": "Light Painting",
        "category": "Light & Imaging",
        "slug": "light-painting"
    },
    {
        "n": 44,
        "name": "Felt & Patchwork",
        "category": "Paper & Craft",
        "slug": "felt-quilt"
    },
    {
        "n": 45,
        "name": "Phosphor Terminal",
        "category": "Retro Digital",
        "slug": "crt-terminal"
    },
    {
        "n": 46,
        "name": "Glassmorphism UI",
        "category": "Dimensional",
        "slug": "glassmorphism"
    },
    {
        "n": 47,
        "name": "Tarot Card",
        "category": "Illustration",
        "slug": "tarot-card"
    },
    {
        "n": 48,
        "name": "Transit Map",
        "category": "Data & Information",
        "slug": "transit-map"
    },
    {
        "n": 49,
        "name": "Gouache Travel Poster",
        "category": "Painterly",
        "slug": "gouache-poster"
    },
    {
        "n": 50,
        "name": "Napkin Sketch",
        "category": "Hand-Drawn",
        "slug": "napkin-sketch"
    },
    {
        "n": 51,
        "name": "Art Deco Foil",
        "category": "Art & Design Movements",
        "slug": "art-deco"
    },
    {
        "n": 52,
        "name": "Radiograph on Lightbox",
        "category": "Light & Imaging",
        "slug": "x-ray"
    },
    {
        "n": 53,
        "name": "Vaporwave",
        "category": "Retro UI & Neon",
        "slug": "vaporwave"
    },
    {
        "n": 54,
        "name": "Ebru Paper Marbling",
        "category": "Generative & Type",
        "slug": "paper-marbling"
    },
    {
        "n": 55,
        "name": "ISOTYPE Pictograms",
        "category": "Data & Information",
        "slug": "isotype"
    },
    {
        "n": 56,
        "name": "Soft 3D Clay",
        "category": "Dimensional",
        "slug": "soft-3d"
    },
    {
        "n": 57,
        "name": "Cross-Stitch Sampler",
        "category": "Paper & Craft",
        "slug": "cross-stitch"
    },
    {
        "n": 58,
        "name": "Constructivist Propaganda",
        "category": "Art & Design Movements",
        "slug": "constructivist"
    },
    {
        "n": 59,
        "name": "Pocket Monochrome",
        "category": "Retro Digital",
        "slug": "gameboy"
    },
    {
        "n": 60,
        "name": "Botanical Plate",
        "category": "Illustration",
        "slug": "botanical-plate"
    },
    {
        "n": 61,
        "name": "Kinetic Type",
        "category": "Generative & Type",
        "slug": "kinetic-type"
    },
    {
        "n": 62,
        "name": "Byzantine Mosaic",
        "category": "Illustration",
        "slug": "mosaic"
    },
    {
        "n": 63,
        "name": "Y2K Liquid Chrome",
        "category": "Retro UI & Neon",
        "slug": "y2k-chrome"
    },
    {
        "n": 64,
        "name": "Sticky-Note Wall",
        "category": "Illustration",
        "slug": "sticky-notes"
    },
    {
        "n": 65,
        "name": "Vintage Newsprint",
        "category": "Print",
        "slug": "newsprint"
    },
    {
        "n": 66,
        "name": "Hidden-Line Wireframe",
        "category": "Dimensional",
        "slug": "wireframe-terrain"
    },
    {
        "n": 67,
        "name": "Memphis Group",
        "category": "Art & Design Movements",
        "slug": "memphis"
    },
    {
        "n": 68,
        "name": "Ballpoint Notebook",
        "category": "Hand-Drawn",
        "slug": "ballpoint-notebook"
    },
    {
        "n": 69,
        "name": "Op Art Sphere",
        "category": "Generative & Type",
        "slug": "op-art"
    },
    {
        "n": 70,
        "name": "Topographic Survey",
        "category": "Data & Information",
        "slug": "topographic"
    },
    {
        "n": 71,
        "name": "Pointillist Afternoon",
        "category": "Painterly",
        "slug": "pointillism"
    },
    {
        "n": 72,
        "name": "Vector Arcade 1980",
        "category": "Retro Digital",
        "slug": "vector-arcade"
    },
    {
        "n": 73,
        "name": "Patent Drawing",
        "category": "Illustration",
        "slug": "patent-drawing"
    },
    {
        "n": 74,
        "name": "Bauhaus Poster",
        "category": "Art & Design Movements",
        "slug": "bauhaus"
    },
    {
        "n": 75,
        "name": "Bitmap Paint Doodle",
        "category": "Retro UI & Neon",
        "slug": "ms-paint"
    },
    {
        "n": 76,
        "name": "Nail & Thread String Art",
        "category": "Generative & Type",
        "slug": "string-art"
    },
    {
        "n": 77,
        "name": "Ridgeline",
        "category": "Data & Information",
        "slug": "ridgeline"
    },
    {
        "n": 78,
        "name": "Sketchbook Graphite",
        "category": "Hand-Drawn",
        "slug": "sketchbook-pencil"
    },
    {
        "n": 79,
        "name": "Teletext Page",
        "category": "Retro UI & Neon",
        "slug": "teletext"
    },
    {
        "n": 80,
        "name": "Silkscreen Grid",
        "category": "Print",
        "slug": "screenprint-grid"
    },
    {
        "n": 81,
        "name": "Guilloché Security Print",
        "category": "Generative & Type",
        "slug": "spirograph"
    },
    {
        "n": 82,
        "name": "ASCII Demoscene",
        "category": "Retro Digital",
        "slug": "ascii-render"
    },
    {
        "n": 83,
        "name": "International Typographic Style",
        "category": "Art & Design Movements",
        "slug": "swiss-grid"
    },
    {
        "n": 84,
        "name": "Flow Field",
        "category": "Data & Information",
        "slug": "flow-field"
    },
    {
        "n": 85,
        "name": "MacPaint 1984",
        "category": "Retro Digital",
        "slug": "mac-1bit"
    },
    {
        "n": 86,
        "name": "Multi-scale Truchet",
        "category": "Generative & Type",
        "slug": "truchet"
    }
]

# مثال تركيبي واحد لكل فئة، من كتابة الوردة نفسها (بكلماتها)،
# لا من نصوص المصدر. الخانة الوحيدة هي {topic_or_script}.
CATEGORY_EXAMPLES = {
    "Popular Explainer Looks":
        "A clean flat-vector explainer frame about {topic_or_script}: "
        "bold simple shapes, limited palette, clear focal subject, "
        "generous negative space, friendly instructional tone.",
    "Painterly":
        "A soft watercolor-style illustration of {topic_or_script}: "
        "visible wash texture, gentle edges, muted pigments bleeding "
        "lightly into paper white.",
    "Paper & Craft":
        "A handcrafted paper scene about {topic_or_script}: layered "
        "cut-paper shapes, subtle drop shadows, matte craft textures, "
        "warm handmade feel.",
    "Hand-Drawn":
        "A hand-drawn sketch explaining {topic_or_script}: loose ink "
        "lines, sketchbook paper, simple annotations, as if drawn live "
        "on camera.",
    "Cosmic & Psychedelic":
        "A cosmic poster-style frame about {topic_or_script}: deep "
        "space gradients, glowing stars, flowing psychedelic curves, "
        "dreamlike color.",
    "Light & Imaging":
        "A cinematic light-driven frame about {topic_or_script}: strong "
        "single light source, deep shadows, glowing highlights, "
        "atmospheric haze.",
    "Illustration":
        "A detailed editorial illustration of {topic_or_script}: careful "
        "linework, balanced composition, restrained palette, "
        "print-magazine clarity.",
    "Print":
        "A bold print-style frame about {topic_or_script}: visible "
        "halftone dots, flat inks, slight misregistration, zine energy.",
    "Dimensional":
        "A dimensional 3D-style scene about {topic_or_script}: soft "
        "volume, gentle depth, clean geometric forms, calm studio "
        "lighting.",
    "Retro Digital":
        "A retro-digital frame about {topic_or_script}: chunky pixels, "
        "limited 8-bit palette, scanline texture, playful arcade "
        "nostalgia.",
    "Art & Design Movements":
        "A poster in a classic art-movement style about "
        "{topic_or_script}: strong geometry, period palette, bold "
        "composition, museum-poster confidence.",
    "Data & Information":
        "A clear data-visual frame about {topic_or_script}: tidy charts "
        "and pictograms, one message per frame, legible labels, calm "
        "grid.",
    "Retro UI & Neon":
        "A retro-interface frame about {topic_or_script}: neon glow on "
        "dark glass, chunky old-UI panels, synthwave sunset accents.",
    "Generative & Type":
        "A generative type-driven frame about {topic_or_script}: letters "
        "as the main visual, rhythmic repetition, algorithmic pattern, "
        "one strong focal word.",
}

_FINDING_CODES = ("unknown-category", "no-match", "unknown-template",
                  "empty-topic", "topic-without-template",
                  "license-undeclared")


def template_catalog_categories():
    """عدد القوالب في كل فئة من الفئات الـ 14."""
    counts = {}
    for t in TEMPLATES:
        counts[t["category"]] = counts.get(t["category"], 0) + 1
    return counts


def template_catalog_search(category=None, keyword=None):
    """ابحث بالفئة و/أو كلمة مفتاح في الاسم والـ slug.

    الفئة مطابقة تامة؛ الكلمة المفتاحية بحث جزئي غير حساس لحالة
    الأحرف في الاسم والـ slug. بلا قيود تعيد القوالب الـ 86 كلها
    بترتيب الفهرس.
    """
    if category is not None and not isinstance(category, str):
        raise ValueError("category must be a string")
    if keyword is not None and not isinstance(keyword, str):
        raise ValueError("keyword must be a string")
    out = []
    needle = keyword.lower() if keyword else None
    for t in TEMPLATES:
        if category is not None and t["category"] != category:
            continue
        if needle and needle not in t["name"].lower() \
                and needle not in t["slug"]:
            continue
        out.append(dict(t))
    return out


def template_catalog_get(slug_or_number):
    """أعطِ قالبًا بالـ slug أو برقمه في الفهرس (1–86).

    قالب غير موجود: ``ValueError``.
    """
    if isinstance(slug_or_number, bool):
        raise ValueError("template id must be a slug or a number")
    if isinstance(slug_or_number, int):
        for t in TEMPLATES:
            if t["n"] == slug_or_number:
                return dict(t)
    elif isinstance(slug_or_number, str):
        for t in TEMPLATES:
            if t["slug"] == slug_or_number:
                return dict(t)
    raise ValueError("no template %r in the catalog"
                     % (slug_or_number,))


def template_catalog_fill(slug_or_number, topic_or_script):
    """املأ قالبًا: الموضوع ← برومبت مكتمل من المثال التركيبي.

    البرومبت المكتمل مبني على المثال التركيبي الخاص بفئة القالب
    (من كتابة الوردة)، لا على نص القالب الأصلي في المصدر.
    موضوع فارغ أو قالب غير موجود: ``ValueError``.
    """
    template = template_catalog_get(slug_or_number)
    if (not isinstance(topic_or_script, str)
            or not topic_or_script.strip()):
        raise ValueError("topic_or_script must be a non-empty string")
    skeleton = CATEGORY_EXAMPLES[template["category"]]
    prompt = skeleton.replace("{topic_or_script}",
                              topic_or_script.strip())
    return {"template": template, "slots": list(SLOTS),
            "topic_or_script": topic_or_script.strip(),
            "prompt": prompt, "synthetic": True}


def template_catalog_plan(category=None, keyword=None, slug=None,
                          topic_or_script=None):
    """خطط: بحث اختياري + ملء اختياري لقالب واحد.

    ``slug`` وحده يعرض القالب؛ ``slug`` مع ``topic_or_script``
    يملؤه. موضوع بلا قالب لا يُملأ (يُسجَّل تحذيرًا في الفحص).
    """
    results = template_catalog_search(category, keyword)
    filled = None
    template = None
    if slug is not None:
        template = template_catalog_get(slug)
        if topic_or_script is not None:
            filled = template_catalog_fill(slug, topic_or_script)
    return {"kind": CATALOG_KIND,
            "category": category, "keyword": keyword,
            "slug": slug, "topic_or_script": topic_or_script,
            "total": len(TEMPLATES),
            "categories": template_catalog_categories(),
            "match_count": len(results), "templates": results,
            "template": template, "filled": filled,
            "slots": list(SLOTS),
            "source": {"repo": SOURCE_REPO, "sha": SOURCE_SHA,
                       "zip_sha1": SOURCE_ZIP_SHA1,
                       "zip_size": SOURCE_ZIP_SIZE,
                       "zip_entries": SOURCE_ZIP_ENTRIES,
                       "url": SOURCE_URL,
                       "license": SOURCE_LICENSE}}


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != CATALOG_KIND
            or "templates" not in plan or "categories" not in plan):
        raise ValueError("not a template_catalog_plan dict")


def template_catalog_check(plan):
    """افحص خطة الكتالوج؛ الأخطاء تمنع التسليم والتحذيرات تُسجَّل.

    فئة غير موجودة خطأ، وكلمة بلا نتائج تحذير، وموضوع بلا قالب
    تحذير، وانعدام الرخصة المعلنة تحذير دائم (يُذكَّر به في كل
    تقرير: الكتالوج بيانات وصفية فقط).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if plan.get("category") is not None \
            and plan["category"] not in plan["categories"]:
        add("unknown-category", "error",
            "no such category %r" % plan["category"],
            "pick one of the %d catalog categories"
            % len(plan["categories"]))
    if plan.get("keyword") and plan["match_count"] == 0:
        add("no-match", "warning",
            "keyword %r matched no template" % plan["keyword"],
            "try a shorter keyword or browse by category")
    if plan.get("topic_or_script") is not None \
            and plan.get("slug") is None:
        add("topic-without-template", "warning",
            "a topic was given with no template to fill",
            "give a template slug (or number) with the topic")
    add("license-undeclared", "warning",
        "source declares no license: catalog is metadata only, "
        "no source template text is copied",
        "use the synthetic category examples for prompts; do not "
        "republish the source texts")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def template_catalog_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + نتائج + ملء، جاهز لـ JSON."""
    _require_plan(plan)
    check = template_catalog_check(plan)
    result = {"capability": "prompt.template_catalog",
              "kind": CATALOG_KIND,
              "total": plan["total"],
              "categories": plan["categories"],
              "category_count": len(plan["categories"]),
              "match_count": plan["match_count"],
              "templates": plan["templates"],
              "template": plan["template"],
              "filled": plan["filled"],
              "slots": plan["slots"],
              "source": plan["source"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = template_catalog_text(plan)
    return result


def template_catalog_text(plan):
    """سطور ملخصة: سطر للخطة وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = template_catalog_check(plan)
    status = ("تُسلَّم" if check["ok"]
              else "%d خطأ — ممنوعة التسليم" % check["errors"])
    lines = ["كتالوج قوالب: %d قالبًا في %d فئة، %d نتيجة مطابقة، %s"
             % (plan["total"], len(plan["categories"]),
                plan["match_count"], status)]
    if plan.get("filled") is not None:
        lines.append("مملوء: %s ← %s"
                     % (plan["filled"]["template"]["slug"],
                        plan["filled"]["topic_or_script"]))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _template_catalog_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("template_catalog needs a dict payload")
    plan = template_catalog_plan(
        category=payload.get("category"),
        keyword=payload.get("keyword"),
        slug=payload.get("slug"),
        topic_or_script=payload.get("topic_or_script"))
    return template_catalog_report(plan)


HANDLERS = {"prompt.template_catalog": _template_catalog_handler}
INFO = {
    "prompt.template_catalog": ("ابحث في كتالوج قوالب برومبت "
                                "(86 قالبًا، 14 فئة) واملأ قالبًا "
                                "بموضوعك", "category?, keyword?, "
                                "slug?, topic_or_script?"),
}
