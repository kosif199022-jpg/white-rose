"""UI slop audit: a deterministic scan of HTML/CSS/Tailwind source for the usual signs of an
AI-generated interface, each with its location and the fix.

Adapted, in our own wording, from the sign list of «unslop» by Damir Sokolovsky
(https://github.com/heydamir/unslop, CC BY 4.0; commit 896748a). The credit is required by the
licence and is returned in every result. Ideas also checked against Hallmark (Nutlope, MIT) and
Impeccable (pbakaus, Apache-2.0). This module only reads the text it is given: it renders
nothing, fetches nothing and changes no file. A sign is a pattern match for a designer to review,
not a verdict on taste.
"""
import re

CREDIT = "Signs adapted from unslop by Damir Sokolovsky (heydamir/unslop, CC BY 4.0)"

# (id, group, regex, fix)
SIGNS = [
    ("gradient_purple", "color", r"(from|via)-(purple|violet|fuchsia|indigo)-\d{3}[^\"'>]*to-(blue|pink|indigo|purple|violet|fuchsia)-\d{3}|linear-gradient\([^)]*(#8b5cf6|#7c3aed|#a855f7|#6366f1|purple|violet)",
     "one neutral surface; keep the accent for what means something"),
    ("gradient_text", "color", r"bg-clip-text[^\"'>]*text-transparent|text-transparent[^\"'>]*bg-clip-text|-webkit-background-clip:\s*text",
     "solid primary text colour"),
    ("glow_shadow", "color", r"shadow-\[0_0_\d+px_rgba?\([^)]*\)\]|box-shadow:\s*0\s+0\s+\d+px\s+rgba?\((?:139|168|124|99|236)|drop-shadow-\[0_0",
     "remove the glow; depth from surface steps and hairlines"),
    ("blur_blob", "color", r"blur-3xl|blur-\[\d{2,}px\]|filter:\s*blur\(\s*[4-9]\d+px",
     "remove radial washes and blurred blobs behind content"),
    ("glass_card", "color", r"backdrop-blur[^\"'>]*bg-white/\d+|backdrop-filter:\s*blur",
     "plain raised surface with a hairline"),
    ("heavy_heading", "type", r"font-(extrabold|black)\b|font-weight:\s*(800|900)",
     "weights 400-500, size for hierarchy"),
    ("uppercase_tracked", "type", r"uppercase[^\"'>]*tracking-(wide|wider|widest)|tracking-(wide|wider|widest)[^\"'>]*uppercase|text-transform:\s*uppercase[^}]*letter-spacing",
     "sentence case at normal tracking"),
    ("emoji_icon", "icons", r"[\U0001F300-\U0001FAFF✨⚠✅❌]",
     "one line-icon set or nothing; no emoji as icons or decoration"),
    ("arbitrary_px", "spacing", r"\b(m|p|mt|mb|ml|mr|mx|my|pt|pb|pl|pr|px|py|gap|h|w|top|left)-\[\d*[13579]px\]",
     "steps on the 4px scale"),
    ("hype_copy_en", "copy", r"\b(supercharge|seamless(ly)?|unlock|revolutioni[sz]e|magic(al)?|game[- ]chang\w*|next[- ]level|effortless(ly)?)\b",
     "say what the product actually does, for whom"),
    ("exclamation", "copy", r">[^<]*!!|>[^<]{2,}![<\s]",
     "plain statement, no exclamation marks"),
    ("greeting_title", "copy", r"(Welcome back|Hey there|Hello)[^<]{0,30}[!👋]",
     "the page or period as the title"),
    ("new_badge", "components", r">\s*(New\s*✨|Beta\s*🚀|PRO|NEW)\s*<",
     "remove, or one quiet text badge"),
    ("pulse_motion", "motion", r"animate-(pulse|ping|bounce)\b|animation:[^;]*(pulse|ping)",
     "static unless the thing is live"),
    ("transition_all", "motion", r"transition-all\b|transition:\s*all\b|hover:scale-1[01]\d",
     "colour/surface step on hover; transform and opacity only"),
    ("layout_animation", "motion", r"transition(-property)?:\s*[^;]*(width|height|top|left)\b",
     "animate transform and opacity, not layout"),
    ("social_proof", "landing", r"(Trusted by|Loved by|Join)\s+[\d,]+\+",
     "ask if it is real; make it quiet and specific or remove it"),
    # Arabic / right to left
    ("ar_hype", "rtl", r"ثوري|ثورية|سحري|سحرية|بلا حدود|أهلاً بعودتك|اهلا بعودتك|مذهل[ةا]?!",
     "what the product does; the page name as the title"),
    ("ar_tracking", "rtl", r"letter-spacing:\s*(0?\.[1-9]|[1-9])[^;]*|tracking-(wide|wider|widest)\b",
     "no letter spacing on Arabic"),
    ("ar_physical_props", "rtl", r"\b(ml|mr|pl|pr)-\d|\btext-left\b|\bleft-\d|margin-left:|padding-left:",
     "logical properties: ms/me/ps/pe, text-start, inset-inline"),
    ("ar_latin_punct", "rtl", r"[؀-ۿ]\s?[,?;](?=\s|$|<)",
     "Arabic punctuation: ، ؟ ؛"),
]
_COMPILED = [(i, g, re.compile(rx, re.I), fix) for i, g, rx, fix in SIGNS]
AR = re.compile(r"[؀-ۿ]")
WEST = re.compile(r"\d"); EAST = re.compile(r"[٠-٩]")


def _line(text, pos):
    return text.count("\n", 0, pos) + 1


def audit(payload):
    src = payload.get("source")
    if not isinstance(src, str) or not src.strip():
        raise ValueError("source must be the HTML/CSS/JSX text to audit")
    if len(src) > 2_000_000:
        raise ValueError("source over 2 MB")
    limit = payload.get("max_per_sign", 5)
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("max_per_sign must be an integer in [1, 100]")
    arabic = bool(AR.search(src))
    found = []
    for sid, group, rx, fix in _COMPILED:
        if group == "rtl" and not arabic:
            continue
        hits = list(rx.finditer(src))
        if hits:
            found.append({"sign": sid, "group": group, "count": len(hits), "fix": fix,
                          "where": [{"line": _line(src, m.start()), "match": m.group(0)[:80]} for m in hits[:limit]]})
    if arabic:
        if not re.search(r"<html[^>]*\bdir=[\"']rtl", src, re.I) and not re.search(r"\bdir=[\"']rtl", src, re.I):
            found.append({"sign": "ar_missing_dir", "group": "rtl", "count": 1, "where": [],
                          "fix": "set lang and dir=\"rtl\" on the root"})
        text = re.sub(r"<[^>]+>", " ", src)
        text = re.sub(r"(class|style|href|src)=\"[^\"]*\"", " ", text)
        if EAST.search(text) and re.search(r"(?<![#\w-])[0-9]+(?![\w-])", re.sub(r"[{][^}]*[}]", " ", text)):
            found.append({"sign": "ar_mixed_digits", "group": "rtl", "count": 1, "where": [],
                          "fix": "one digit system for the whole screen"})
    groups = sorted({f["group"] for f in found})
    total = sum(f["count"] for f in found)
    level = "none" if not found else ("light" if len(found) <= 3 else "heavy")
    return {"signs": found, "sign_types": len(found), "hits": total, "groups": groups, "arabic": arabic,
            "slop_level": level,
            "next": {"none": "say so; suggest at most two or three refinements",
                     "light": "polish mode: fix only the listed signs, keep the brand",
                     "heavy": "full pass: spacing, colour, icons, copy, type, layout, details, visuals, motion"}[level],
            "credit": CREDIT, "limits": "pattern scan of source text; render and look before deciding"}


HANDLERS = {"design.slop_audit": audit}
INFO = {"design.slop_audit": ("فحص علامات الواجهة المولّدة بالذكاء الاصطناعي في HTML/CSS/Tailwind (تدرج بنفسجي، نص متدرج، توهج، إيموجي أيقونات، كلام دعائي، حركة نابضة) مع قواعد العربية وRTL، بالسطر والإصلاح (مقتبس من unslop، CC BY 4.0)",
                              "source, max_per_sign?")}
