#!/usr/bin/env python3
"""AI Style Atlas — style-taxonomy tool (Living Pen teaching demo).

Original code written for the Living Pen lesson on the Futurepedia
AI Style Atlas. The catalogue below is a *paraphrase* distilled from the
atlas segment notes: style name, category, palette words, motion
character. No prompt text from the atlas is reproduced.

Usage:
    python3 ai_style_atlas_prompts_demo.py [topic] [category]

    topic    — what the explainer is about (default: "how AI learns")
    category — optional category filter, e.g. "Painterly", "Print",
               "Retro Digital", "Data & Information"
"""

import sys
import textwrap

# ---------------------------------------------------------------- catalogue
# Each entry: slug, display name, category, palette words, motion character,
# best-for topics (keywords), and what to avoid mixing it with.
CATALOGUE = [
    dict(slug="flat-space", name="Flat-Vector Science",
         category="Popular Explainer Looks",
         palette="deep navy to violet sky; teal, orange and tan ramps; yellow and hot-pink highlights",
         motion="smooth eased motion with overshoot pops; camera pulls back through scales; planet wipes",
         topics=["space", "science", "ai", "general"],
         avoid="watercolour washes, hand-drawn wobble"),
    dict(slug="watercolor", name="Watercolor Wash",
         category="Painterly",
         palette="warm off-white paper; indigo, alizarin crimson, sap green, cerulean, burnt sienna",
         motion="washes bloom in from pencil outlines; one long sheet, camera pans along it",
         topics=["art", "nature", "ideas", "growth"],
         avoid="hard vector edges, neon glow"),
    dict(slug="shadow-puppet", name="Shadow Puppet Theatre",
         category="Paper & Craft",
         palette="near-black silhouettes on amber backlit cloth; colour only as gels in punched holes",
         motion="puppets slide and hop on control rods; hanging cards sway; lamp flicker",
         topics=["story", "folklore", "history", "myth"],
         avoid="bright flat colour, clean vector"),
    dict(slug="whiteboard", name="Whiteboard Explainer",
         category="Hand-Drawn",
         palette="glossy near-white board; black, blue, red and green marker inks only",
         motion="live hand draws every stroke; marker tip follows the line; eraser wipes scenes",
         topics=["business", "teaching", "process", "ai"],
         avoid="photorealism, glow effects"),
    dict(slug="psychedelic", name="Psychedelic Poster",
         category="Cosmic & Psychedelic",
         palette="full-strength clashing pairs: magenta vs acid green, orange vs blue, purple vs yellow",
         motion="liquid bands churn; lettering melts into place; kaleidoscope transitions",
         topics=["music", "mind", "cosmos", "counterculture"],
         avoid="muted corporate palettes, quiet minimalism"),
    dict(slug="tech-glow", name="Tech Glow Explainer",
         category="Popular Explainer Looks",
         palette="deep navy-indigo ground; cyan, blue, violet and magenta gradients; green/red for verdicts",
         motion="slow camera push; glows bloom; light pulses travel along connectors",
         topics=["technology", "ai", "data", "software"],
         avoid="warm paper textures, hand-drawn wobble"),
    dict(slug="papercraft", name="Papercraft Models",
         category="Popular Explainer Looks",
         palette="warm cream cardstock; flat blue, orange, yellow, red, green on a green cutting mat",
         motion="stop-motion on twos; flat templates fold up into 3D models; camera slides along the mat",
         topics=["craft", "making", "kids", "ai"],
         avoid="smooth morphs, photographic realism"),
    dict(slug="film-noir", name="1940s Film Noir",
         category="Light & Imaging",
         palette="strict black and white greyscale; light itself is the only colour",
         motion="projector flicker and gate weave; iris and clock wipes; spinning newspapers",
         topics=["mystery", "history", "detective", "crime"],
         avoid="saturated colour, bouncy motion"),
    dict(slug="math-anim", name="Manim-Style Math",
         category="Popular Explainer Looks",
         palette="pure black; blue, red, yellow, green used only as meaning, never decoration",
         motion="Write, Create, Transform on a sigmoid ease; one moving camera over one world",
         topics=["math", "physics", "ai", "proof"],
         avoid="decorative colour, bounces, pops"),
    dict(slug="illuminated", name="Illuminated Manuscript",
         category="Illustration",
         palette="warm vellum; iron-gall ink, vermilion, lapis, malachite; burnished gold leaf",
         motion="scribe works the page; gold leaf laid square by square; leaf turns between folios",
         topics=["history", "religion", "literature", "manuscript"],
         avoid="modern sans type, neon"),
    dict(slug="deep-sea", name="Bioluminescent Deep Sea",
         category="Light & Imaging",
         palette="near-black midnight water; cyan and teal glow; amber reserved for one lure",
         motion="camera slowly sinks; creatures flicker on one by one; words gather from plankton dots",
         topics=["ocean", "biology", "science", "mystery"],
         avoid="bright daylight palettes, hard cuts"),
    dict(slug="product-launch", name="Product Launch Reveal",
         category="Popular Explainer Looks",
         palette="near-black studio stage; violet-magenta-orange gradients; finale flips to white",
         motion="one continuous orbiting camera; rim light, key light, specular sweep in that order",
         topics=["product", "launch", "gadget", "startup"],
         avoid="hand-drawn texture, busy patterns"),
    dict(slug="halftone-pop", name="Halftone Pop Panel",
         category="Print",
         palette="strict four-colour comic print: yellow, red, blue, black on warm off-white paper",
         motion="panel-by-panel camera slides; words slam in with overshoot; bursts shake",
         topics=["comics", "pop", "youth", "energy"],
         avoid="subtle gradients, quiet minimalism"),
    dict(slug="isometric", name="Isometric Pastel",
         category="Dimensional",
         palette="soft pastels on cream-to-lilac; one coral-red accent spent only on errors and the key number",
         motion="camera glides along one long factory floor; buildings pop up with springy overshoot",
         topics=["systems", "factory", "logistics", "data"],
         avoid="dark moody grounds, photographic detail"),
    dict(slug="oscilloscope", name="Oscilloscope Vector Art",
         category="Retro Digital",
         palette="monochrome P31 phosphor green on near-black glass; amber for error, red for cross-out",
         motion="beam always visibly drawing; brightness follows beam speed; collapse-to-dot transitions",
         topics=["electronics", "signal", "retro", "physics"],
         avoid="filled shapes, font-based lettering"),
    dict(slug="risograph", name="Risograph Zine",
         category="Print",
         palette="exactly three fluorescent spot inks — hot pink, medium blue, fluorescent yellow — on off-white stock",
         motion="sheet goes through the drum three times, one plate per pass; print boils at 8 fps",
         topics=["zine", "music", "diy", "print"],
         avoid="smooth gradients, perfect registration"),
    dict(slug="claymation", name="Claymation Set",
         category="Paper & Craft",
         palette="warm plasticine on a teal wall: butter yellow, coral, cream, pink, mint, sky blue",
         motion="animated on twos; props pop on with squash-and-stretch; surface boils subtly",
         topics=["kids", "craft", "story", "play"],
         avoid="clean vector, fades and cross-dissolves"),
    dict(slug="neon-sign", name="Neon Sign at Night",
         category="Light & Imaging",
         palette="dark red-brown brick wall; hot pink, cyan and warm amber tubes with white-hot cores",
         motion="tubes buzz on letter by letter with a stutter; camera whip-pans along one long wall",
         topics=["nightlife", "city", "music", "street"],
         avoid="daylight scenes, flat fills"),
    dict(slug="kawaii", name="Kawaii Anime",
         category="Popular Explainer Looks",
         palette="strawberry-milk pastels on cream; pink, mint, butter yellow, lavender, sky; plum outlines",
         motion="on twos; bouncy squash-and-stretch pops; star and heart iris wipes",
         topics=["kids", "cute", "anime", "fun"],
         avoid="dark moody grounds, realistic shading"),
    dict(slug="ukiyo-e", name="Ukiyo-e Woodblock",
         category="Art & Design Movements",
         palette="Prussian blue, ochre sky, foam cream, vermilion sun and seals on warm washi paper",
         motion="keyblock lands first, then one colour impression at a time; handscroll unrolls right to left",
         topics=["japan", "art history", "ocean", "tradition"],
         avoid="neon, 3D chrome, modern UI"),
    dict(slug="pixel-16bit", name="16-Bit Pixel Odyssey",
         category="Retro Digital",
         palette="strict ~40-colour master palette; banded sunset sky; cyan AI core; pink-haired hero",
         motion="12 fps game tick; mosaic, battle-swirl and iris transitions; dialog types out glyph by glyph",
         topics=["games", "retro", "adventure", "ai"],
         avoid="anti-aliasing, smooth motion"),
    dict(slug="chalkboard", name="Chalkboard Lesson",
         category="Hand-Drawn",
         palette="deep green slate; dusty white chalk; yellow, pink and pale blue chalk accents",
         motion="chalk scratches on with a visible stick; dust puffs; camera tracks one very long board",
         topics=["teaching", "school", "math", "classroom"],
         avoid="glossy digital UI, neon glow"),
    dict(slug="stained-glass", name="Cathedral Glass",
         category="Painterly",
         palette="deep cobalt field, ruby borders, gold halo, purple robes, pale white glass",
         motion="daylight sweeps the window so pieces brighten one by one; camera walks the nave",
         topics=["religion", "history", "architecture", "light"],
         avoid="fast cuts, modern sans type"),
    dict(slug="editorial-chart", name="Editorial Chart",
         category="Data & Information",
         palette="warm salmon paper; near-black ink; one claret highlight series; quiet greys for context",
         motion="grid rules across, context lines settle, highlight line draws left to right",
         topics=["data", "news", "economics", "journalism"],
         avoid="decorative colour, 3D effects"),
    dict(slug="synthwave", name="Synthwave Outrun",
         category="Retro UI & Neon",
         palette="indigo-violet night grading to hot pink at the horizon; striped sunset sun; neon magenta grid",
         motion="grid races toward the camera; chrome title slams in with a glint sweep; tubes flicker on",
         topics=["retro", "music", "driving", "80s"],
         avoid="pastel softness, hand-drawn wobble"),
    dict(slug="origami", name="Origami Studio",
         category="Paper & Craft",
         palette="warm off-white paper studio; muted indigo, mustard, vermilion, teal; dusty rose brain",
         motion="every model starts flat and folds up crease by crease; slow camera dolly",
         topics=["craft", "paper", "making", "geometry"],
         avoid="morphing shapes, photographic texture"),
    dict(slug="linocut", name="Linocut Relief Print",
         category="Print",
         palette="cream rice paper; dense near-black ink; one vermilion reduction layer slightly out of register",
         motion="stop-motion on twos; each beat is a fresh proof peeled back diagonally",
         topics=["print", "craft", "poster", "ideas"],
         avoid="smooth gradients, perfect alignment"),
    dict(slug="voxel", name="Voxel Diorama",
         category="Dimensional",
         palette="warm toy palette on a peachy sweep; grass greens, dirt oranges, cyan pond, cream robot",
         motion="voxels rain down and stack layer by layer; camera orbits one long island",
         topics=["games", "toys", "building", "worlds"],
         avoid="smooth surfaces, flat UI"),
    dict(slug="sumi-e", name="Sumi-e Ink Wash",
         category="Painterly",
         palette="monochrome ink on warm kozo paper; one vermilion accent for the seal and the summit",
         motion="one stroke, one breath; washes dissolve into mist; handscroll unrolls right to left",
         topics=["zen", "nature", "japan", "calm"],
         avoid="bright colour, busy detail"),
    dict(slug="kinetic-type", name="Kinetic Type",
         category="Generative & Type",
         palette="strictly two colours: near-black and acid yellow; depth from fill vs outline and halftone",
         motion="one word per beat at 120 bpm; words slam in with overshoot; slice-glitch transitions",
         topics=["music", "manifesto", "type", "energy"],
         avoid="pictures, soft easing, extra colours"),
    dict(slug="mosaic", name="Byzantine Mosaic",
         category="Illustration",
         palette="gold-smalti ground in six warm golds; Byzantine reds; lapis robe blue; mortar grout",
         motion="tiles laid one by one in liturgical order; raking light makes gold smalti flash in turn",
         topics=["history", "religion", "art", "sacred"],
         avoid="flat vector, modern UI chrome"),
    dict(slug="y2k-chrome", name="Y2K Liquid Chrome",
         category="Retro UI & Neon",
         palette="pearly silver to ice-blue to lilac; liquid chrome reflecting a painted sky; hot pink and cyan accents",
         motion="mercury droplets merge into one living blob; letters inflate with springy pops; bubbles drift up",
         topics=["fashion", "tech", "y2k", "pop"],
         avoid="matte flat colour, hand-drawn texture"),
    dict(slug="swiss-grid", name="International Typographic Style",
         category="Art & Design Movements",
         palette="red, black and white only on warm off-white paper; red earns its place",
         motion="rules draw out; headline lines rise from baseline masks; column-by-column red wipes",
         topics=["design", "typography", "poster", "grid"],
         avoid="decoration, bouncy easing, extra colours"),
    dict(slug="ascii-render", name="ASCII Demoscene",
         category="Retro Digital",
         palette="near-black terminal; saturated rainbow hues per character; red for error, yellow for labels",
         motion="demo intro boots; torus rasterised top-to-bottom; terminal scrolls between beats",
         topics=["hacking", "retro", "code", "demo"],
         avoid="smooth gradients, photographic images"),
    dict(slug="flow-field", name="Flow Field",
         category="Data & Information",
         palette="near-black deep blue field; warm ivory hairlines; teal for cat, coral for dog",
         motion="~7,000 particles stream in curl noise; turbulence visibly combs into order as accuracy climbs",
         topics=["data", "ai", "flow", "systems"],
         avoid="boxes and diagrams, floating captions"),
    dict(slug="truchet", name="Multi-scale Truchet",
         category="Generative & Type",
         palette="three inks on cream paper: deep navy, warm cream, one accent orange-red",
         motion="tiles laid in a diagonal sweep; scene changes re-lay the tiling with quarter-turns",
         topics=["patterns", "math", "puzzle", "generative"],
         avoid="freehand curves, solid shapes"),
]

CATEGORIES = sorted({s["category"] for s in CATALOGUE})


# ------------------------------------------------------------------ queries
def styles_for_topic(topic, category=None):
    """Pick suitable styles for an explainer topic.

    Score: +2 per matching topic keyword, +1 if the topic word appears in
    the style's palette/motion words. A category filter restricts the pool.
    Returns the top 5, best first.
    """
    words = {w.strip(".,!?").lower() for w in topic.split()}
    pool = [s for s in CATALOGUE if category is None or s["category"] == category]
    scored = []
    for s in pool:
        score = 0
        for w in words:
            if w in s["topics"]:
                score += 2
            if w in s["palette"].lower() or w in s["motion"].lower():
                score += 1
        scored.append((score, s))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["name"]))
    return [s for score, s in scored if score > 0][:5] or scored[:3]


def style_spec(style, topic):
    """Emit a compact, original style spec for one style + topic."""
    lines = [
        "STYLE SPEC — %s [%s]" % (style["name"], style["slug"]),
        "  Category : %s" % style["category"],
        "  Topic    : %s" % topic,
        "  Palette  : %s." % style["palette"],
        "  Motion   : %s." % style["motion"],
        "  Do NOT mix with: %s." % style["avoid"],
        "  Rule     : keep one ground, one accent discipline, one transition device.",
    ]
    return "\n".join(lines)


def main(argv):
    topic = argv[1] if len(argv) > 1 else "how AI learns"
    category = argv[2] if len(argv) > 2 else None
    print("AI Style Atlas — taxonomy tool")
    print("Catalogue: %d styles across %d categories" % (len(CATALOGUE), len(CATEGORIES)))
    print("Categories: %s" % ", ".join(CATEGORIES))
    print()
    print('Topic: "%s"%s' % (topic, ("  [category: %s]" % category) if category else ""))
    picks = styles_for_topic(topic, category)
    print("Top picks:")
    for i, s in enumerate(picks, 1):
        print("  %d. %s — %s" % (i, s["name"], s["category"]))
    print()
    print(style_spec(picks[0], topic))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
