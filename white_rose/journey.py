"""رحلة الوردة البيضاء: the path every agent follows after receiving the GitHub link.

1. journey.requirements   what the machine needs (Python, packages, programs, skills)
2. journey.machine_check  what this machine really has, and what is blocked without it
3. journey.mind_map       a short mind map of every capability (titles + one line each)
4. (ask the owner)        «ماذا تريد؟»
5. journey.compose        a new mix of capabilities for the wish, staged with handoffs
6. journey.proposal       execution plan + expected storyboard + plan mind map + report,
                          sealed with an approval digest
7. journey.revise /       the owner approves, or asks to change one part or something
   journey.approve /      else; any change makes a new version that needs a new approval;
   journey.gate           execution starts only when the gate matches the approved digest

Everything here is local, deterministic and read-only. Nothing is installed,
downloaded, published or paid for. Approving a proposal is the owner's act;
a digest by itself is never consent.
"""
from __future__ import annotations

import hashlib
import html
import importlib.util
import json
import os
import platform
import re
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "white_rose.journey.v1"
STEPS = [
    ("requirements", "مطلبات التشغيل", "كل الأدوات والمهارات والمستودعات المرافقة المطلوبة"),
    ("machine_check", "فحص الجهاز وتثبيت الأدوات المرافقة", "الموجود والناقص، وتثبيت الأدوات المرافقة tier start الأول"),
    ("mind_map", "خريطة القدرات", "عناوين القدرات ووصف مختصر لكل واحدة"),
    ("ask", "ماذا تريد؟", "المالك يقول عايز إيه بكلامه"),
    ("compose", "خليط القدرات", "تركيبة جديدة من القدرات على قد الطلب"),
    ("proposal", "الخطة والستوريبورد", "خطة التنفيذ وستوريبورد متوقع وخريطة الخطة"),
    ("self_review", "المراجعة والنقد الذاتي", "الوردة تراجع خطتها وتنتقدها وتقيّمها من 10 وتصلّح قبل ما تعرضها"),
    ("approve", "الموافقة", "موافق، أو تعديل جزء معيّن، أو تعديل حاجة تانية"),
    ("execute", "التنفيذ", "يبدأ بس لما البوابة تطابق النسخة الموافَق عليها"),
    ("final_review", "المراجعة النهائية والتقييم الذاتي", "مراجعة الناتج بالدليل، وأضعف نقطة، وإيه اللي يتعمل أحسن"),
    ("deliver", "التسليم", "بس لما المراجعة النهائية تعدّي"),
]

# ---------------------------------------------------------------- 1. requirements

PROGRAM_UNLOCKS = {
    "ffmpeg": ["render", "edit", "audio", "film"], "ffprobe": ["render", "audit"],
    "blender": ["blender", "three", "film"], "node": ["render", "film"],
    "magick": ["look"], "inkscape": ["visual"], "dot": ["think"],
}
CORE_PROGRAMS = ("ffmpeg", "ffprobe")  # most production paths end in a video file


def _capabilities_json() -> dict[str, Any]:
    p = ROOT / "capabilities.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def _req_lines(name: str) -> list[str]:
    p = ROOT / name
    if not p.is_file():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line and not line.startswith("-"):
            out.append(line)
    return out


def _pkg_name(spec: str) -> str:
    return re.split(r"[<>=!~\[; ]", spec, maxsplit=1)[0].strip()


def _skills_manifest() -> list[dict[str, Any]]:
    skills = []
    for d in sorted((ROOT / "skills").glob("*/SKILL.md")):
        skills.append({"name": d.parent.name, "kind": "bundled", "path": str(d.relative_to(ROOT))})
    ext = ROOT / "skills" / "external" / "EXTERNAL_SKILLS.json"
    if ext.is_file():
        data = json.loads(ext.read_text(encoding="utf-8"))
        for repo in data.get("repos", []):
            for s in repo.get("skills", []):
                name = s.get("install_as") or Path(s["path"]).name
                skills.append({"name": name, "kind": "external", "repo": repo["repo"],
                               "commit": repo["commit"][:7], "license": repo.get("license")})
    own = ROOT / "skills" / "owner" / "OWNER_SKILLS.json"
    if own.is_file():
        for s in json.loads(own.read_text(encoding="utf-8")).get("skills", []):
            skills.append({"name": s["name"], "kind": "owner", "title": s.get("title"), "what": s.get("what"),
                           "needs": s.get("needs", []), "paid_steps": s.get("paid_steps")})
    return skills


def _companions() -> dict[str, Any]:
    p = ROOT / "tools" / "COMPANION_REPOS.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"repos": []}


def requirements(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    req = _capabilities_json().get("requirements", {})
    programs = req.get("optional_programs", {})
    opt_py = req.get("optional_python", {})
    items = [{"id": "python", "kind": "runtime", "need": "required", "spec": req.get("python", ">=3.10"),
              "why": "تشغيل الوردة كلها"}]
    for spec in _req_lines("requirements.txt"):
        items.append({"id": _pkg_name(spec), "kind": "python", "need": "required", "spec": spec,
                      "why": "مطلوب للنواة (صور وفريمات)"})
    for name, why in opt_py.items():
        items.append({"id": name, "kind": "python", "need": "optional", "why": why})
    for name, why in programs.items():
        items.append({"id": name, "kind": "program",
                      "need": "recommended" if name in CORE_PROGRAMS else "optional",
                      "why": why, "unlocks": PROGRAM_UNLOCKS.get(name, [])})
    for s in _skills_manifest():
        if s["kind"] == "owner":
            items.append({"id": s["name"], "kind": "skill", "need": "owner",
                          "why": f"مهارة المالك «{s['title']}»: {s['what']}", "needs": s["needs"],
                          **({"paid_steps": s["paid_steps"]} if s.get("paid_steps") else {})})
            continue
        items.append({"id": s["name"], "kind": "skill", "need": "optional" if s["kind"] == "external" else "bundled",
                      "why": "مهارة مرفقة مع الوردة" if s["kind"] == "bundled" else
                      f"مهارة خارجية مثبتة على {s['repo']}@{s['commit']} ({s['license']})", **{
                          k: v for k, v in s.items() if k in ("path", "repo", "commit", "license")}})
    for r in _companions()["repos"]:
        items.append({"id": r["name"], "kind": "companion", "need": r["tier"], "repo": r["repo"],
                      "commit": r["commit"][:7], "size_mb": r.get("size_mb"),
                      "why": f"أداة مرافقة «{r['title']}»: {r['provides']} (مش مدموجة: {r['why_not_merged']})"})
    counts: dict[str, int] = {}
    for it in items:
        counts[f"{it['kind']}:{it['need']}"] = counts.get(f"{it['kind']}:{it['need']}", 0) + 1
    return {"step": 1, "title": STEPS[0][1], "items": items, "counts": counts,
            "install_policy": "لا تثبيت ولا تنزيل من غير موافقة المالك على الأداة دي بالاسم",
            "start_up": "python tools/install_companions.py --install  (الأدوات المرافقة tier start، قرار المالك 2026-12-16)",
            "next": "journey.machine_check"}


# ---------------------------------------------------------------- 2. machine check

def _skills_dirs(payload: dict[str, Any]) -> list[Path]:
    dirs = [Path(p).expanduser() for p in payload.get("skills_dirs", []) if isinstance(p, str)]
    if not dirs:
        dirs = [Path.home() / ".claude" / "skills", ROOT / ".claude" / "skills"]
    return dirs


def machine_check(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    req = requirements()
    skill_dirs = _skills_dirs(payload)
    have_py = sys.version_info[:2]
    rows = []
    for it in req["items"]:
        kind, ident = it["kind"], it["id"]
        if kind == "runtime":
            ok = have_py >= (3, 10)
            found = platform.python_version()
        elif kind == "python":
            mod = {"pillow": "PIL", "Pillow": "PIL"}.get(ident, ident)
            ok = importlib.util.find_spec(mod) is not None
            found = "installed" if ok else None
        elif kind == "program":
            alt = {"gs": ("gs", "gswin64c")}.get(ident, (ident,))
            path = next((shutil.which(a) for a in alt if shutil.which(a)), None)
            ok, found = path is not None, path
        elif kind == "companion":
            base = Path(payload.get("companions_dir") or _companions().get("default_dir", "~/white-rose-companions")).expanduser()
            path = base / ident
            ok, found = (path / ".git").exists(), str(path) if path.exists() else None
        else:  # skill
            if it["need"] == "bundled":
                ok, found = (ROOT / it["path"]).is_file(), it["path"]
            else:
                hit = next((d / ident for d in skill_dirs if (d / ident / "SKILL.md").is_file()), None)
                ok, found = hit is not None, str(hit) if hit else None
        rows.append({**{k: it[k] for k in ("id", "kind", "need")}, "ok": ok, "found": found,
                     "why": it["why"], **({"unlocks": it["unlocks"]} if it.get("unlocks") else {})})
    have_prog = {r["id"] for r in rows if r["kind"] in ("program", "runtime") and r["ok"]}
    for r, it in zip(rows, req["items"]):
        if it.get("needs"):
            r["needs_missing"] = [n for n in it["needs"] if n not in have_prog]
    missing_required = [r["id"] for r in rows if not r["ok"] and r["need"] == "required"]
    missing_recommended = [r["id"] for r in rows if not r["ok"] and r["need"] == "recommended"]
    blocked_groups = sorted({g for r in rows if not r["ok"] for g in r.get("unlocks", [])})
    hints = {}
    for r in rows:
        if r["ok"]:
            continue
        if r["kind"] == "companion":
            hints[r["id"]] = "python tools/install_companions.py --install --only " + r["id"]
        elif r["kind"] == "skill" and r["need"] == "owner":
            hints[r["id"]] = "مهارة المالك: فك الـ ZIP بتاعها في ~/.claude/skills/" + r["id"]
        elif r["kind"] == "skill" and r["need"] == "optional":
            hints[r["id"]] = "python tools/install_external_skills.py --install --only " + r["id"]
        elif r["kind"] == "python" and r["need"] == "required":
            hints[r["id"]] = "python -m pip install -r requirements.txt"
        elif r["kind"] == "program" and r["need"] == "recommended":
            hints[r["id"]] = "ثبّت FFmpeg من الموقع الرسمي أو مدير الحزم (بعد موافقة المالك)"
    ready = not missing_required
    summary = {k: sum(1 for r in rows if r["kind"] == k and r["ok"]) for k in ("python", "program", "skill", "companion")}
    totals = {k: sum(1 for r in rows if r["kind"] == k) for k in ("python", "program", "skill", "companion")}
    owner = [{"id": r["id"], "installed": r["ok"], "needs_missing": r.get("needs_missing", [])}
             for r in rows if r["need"] == "owner"]
    companions = [{"id": r["id"], "tier": r["need"], "installed": r["ok"]} for r in rows if r["kind"] == "companion"]
    missing_start = [c_["id"] for c_ in companions if c_["tier"] == "start" and not c_["installed"]]
    return {"step": 2, "title": STEPS[1][1], "ready": ready, "owner_skills": owner, "companions": companions,
            "missing_start_companions": missing_start,
            "start_up_install": ("python tools/install_companions.py --install" if missing_start else None), "production_ready": ready and not missing_recommended and not missing_start,
            "platform": f"{platform.system()} {platform.machine()}", "python": platform.python_version(),
            "found": summary, "of": totals, "missing_required": missing_required,
            "missing_recommended": missing_recommended, "blocked_groups_without_missing": blocked_groups,
            "rows": rows, "install_hints_need_owner_yes": hints,
            "next": "journey.mind_map" if ready else "اطلب من المالك يوافق على تثبيت الناقص المطلوب"}


# ---------------------------------------------------------------- 3. mind map

THEMES = [
    ("draw", "🖋️", "الرسم والقلم الحي", "حبر وفرشاة وورق ورسم بخط اليد",
     ("pen", "ink", "brush", "draw", "sketch", "paper", "حبر", "رسم", "قلم", "فرشاة", "ورق", "خط اليد", "notan", "stroke")),
    ("motion", "🌀", "الموشن والتحريك", "حركة وتوقيت وشخصيات وريج",
     ("motion", "anim", "rig", "pose", "spring", "ease", "حركة", "تحريك", "toon", "acting", "physics", "keyframe")),
    ("edit", "✂️", "المونتاج والقطع", "قص وترتيب لقطات وجداول زمنية",
     ("edit", "cut", "edl", "timeline", "montage", "مونتاج", "قطع", "قص", "shot", "clip", "لقطة", "xsheet", "conform")),
    ("text", "🔤", "الكلام العربي والكابشن", "خطوط عربية وكابشن متزامن كلمة كلمة",
     ("text", "caption", "srt", "subtitle", "font", "arabic", "كابشن", "خط", "عربي", "كلمة", "typo", "lyric", "copy")),
    ("audio", "🎵", "الصوت", "صوت ومزامنة ومؤثرات",
     ("audio", "sound", "wav", "music", "beat", "صوت", "إيقاع", "sfx", "foley", "voice")),
    ("three", "🧊", "ثلاثي الأبعاد والسينما", "Blender وكاميرا ومشاهد ثلاثية",
     ("blender", "3d", "mesh", "three", "camera", "lens", "سينما", "كاميرا", "bpy", "pathtrace", "scene")),
    ("look", "🎨", "اللون والإضاءة واللوك", "لوحات ألوان وإضاءة وتلوين وحبيبات",
     ("look", "color", "colour", "grade", "light", "palette", "لون", "ألوان", "إضاءة", "grain", "glow", "optic", "visual")),
    ("prompt", "🧭", "الإخراج والبرومبت", "موجز الإنتاج وبرومبتات وقصة وخطافات",
     ("prompt", "direct", "story", "hook", "brief", "قصة", "إخراج", "برومبت", "خطاف", "storyboard", "ستوريبورد")),
    ("think", "🧠", "التفكير وقواعد الكتب", "قواعد مستخرجة ومجالس تفكير",
     ("think", "rule", "knowledge", "book", "قاعدة", "تفكير", "council", "reader")),
    ("render", "🎬", "الرندر والتصدير", "فريمات وفيديو MP4 وصور",
     ("render", "export", "mp4", "png", "frame", "رندر", "تصدير", "فيديو", "encode", "language")),
    ("audit", "✅", "الفحص والتسليم", "بوابات جودة وتحقق قبل التسليم",
     ("gate", "check", "verify", "qa", "فحص", "تحقق", "بوابة", "delivery", "تسليم", "slop")),
    ("business", "📒", "المراجعة والمحاسبة", "ميزان مراجعة وعينات وأدلة (منفصل عن الإعلام)",
     ("trial_balance", "ledger", "accounting", "محاسبة", "مراجعة حسابات")),
]
GROUP_THEME = {"audio": "audio", "audit": "business", "finance": "business", "journey": "audit", "blender": "three", "three": "three", "design": "audit",
               "direct": "prompt", "prompt": "prompt", "edit": "edit", "look": "look", "motion": "motion",
               "rig": "motion", "physics": "motion", "render": "render", "text": "text", "think": "think",
               "reader": "think", "jp": "draw", "fx": "look"}


def _short(text: str, n: int = 70) -> str:
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    for sep in (":", "؛", ";", " — ", " - ", "("):
        head = text.split(sep, 1)[0].strip()
        if 12 <= len(head) < len(text):
            text = head
            break
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def _theme_of(cid: str, purpose: str) -> str:
    group = cid.split(".", 1)[0]
    if group in GROUP_THEME:
        return GROUP_THEME[group]
    hay = (cid + " " + purpose).lower()
    best, score = "render", 0
    for key, *_rest, words in THEMES:
        s = sum(1 for w in words if w.lower() in hay)
        if s > score:
            best, score = key, s
    return best


def _catalog() -> list[dict[str, str]]:
    from . import core
    return [{"id": k, "purpose": core.INFO[k][0], "inputs": core.INFO[k][1]} for k in sorted(core.HANDLERS)]


def _mermaid(center: str, branches: list[tuple[str, list[str]]]) -> str:
    def clean(s: str) -> str:
        return re.sub(r"[()\[\]{}\"`]", " ", s).strip()
    lines = ["mindmap", f"  root(({clean(center)}))"]
    for title, leaves in branches:
        lines.append(f"    {clean(title)}")
        lines += [f"      {clean(leaf)}" for leaf in leaves]
    return "\n".join(lines)


PALETTE = ["#b5543c", "#c98a2b", "#6d8a3a", "#2f7f7a", "#3d6aa8", "#6b4fa0", "#a14d7f",
           "#8a6d3b", "#4f7d5c", "#5a5f9e", "#9c5b3b", "#5d6b73"]


def _radial_svg(center: str, center_sub: str, nodes: list[tuple[str, str, str]]) -> str:
    """Radial map on an ellipse wide enough that pills never overlap; centre drawn last."""
    import math
    e = html.escape
    n = max(1, len(nodes))
    w, cx = 1200, 600
    rx, ry = 430, max(250, min(330, 40 * n))
    h = 2 * ry + 130
    cy = h / 2
    links, pills = [], []
    for i, (title, sub, tip) in enumerate(nodes):
        a = -math.pi / 2 + 2 * math.pi * i / n
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        col = PALETTE[i % len(PALETTE)]
        sx, sy = cx + 96 * math.cos(a), cy + 96 * math.sin(a)
        links.append(f'<path d="M{sx:.0f},{sy:.0f} Q{(sx + x) / 2 + 26 * math.sin(a):.0f},{(sy + y) / 2 - 26 * math.cos(a):.0f} '
                     f'{x:.0f},{y:.0f}" stroke="{col}" stroke-width=3 fill=none opacity=.7 />')
        pills.append(f'<g class=node tabindex=0><rect x={x - 100:.0f} y={y - 30:.0f} width=200 height=60 rx=30 fill="{col}" />'
                     f'<text x={x:.0f} y={y - 4:.0f} class=t>{e(title)}</text>'
                     f'<text x={x:.0f} y={y + 18:.0f} class=c>{e(sub)}</text><title>{e(tip)}</title></g>')
    centre = (f'<circle cx={cx} cy={cy:.0f} r=96 fill="#fff" stroke="#1d1b18" stroke-width=2 />'
              f'<text x={cx} y={cy - 10:.0f} class=center>{e(center)}</text>'
              f'<text x={cx} y={cy + 22:.0f} class=sub>{e(center_sub)}</text>')
    return f'<svg viewBox="0 0 {w} {h:.0f}" role=img aria-label="{e(center)}">{"".join(links)}{"".join(pills)}{centre}</svg>'


SVG_CSS = (".center{font-size:19px;font-weight:700} .sub{font-size:14px;fill:#6b665c} text{text-anchor:middle;font-family:inherit}"
           " .t{fill:#fff;font-size:15px;font-weight:700} .c{fill:#fff;font-size:12px;opacity:.92}"
           " .node:hover rect,.node:focus rect{filter:brightness(1.12)} svg{width:100%;height:auto;display:block}")


def _mind_map_html(total: int, themes: list[dict[str, Any]]) -> str:
    """The rose in the middle, one branch per theme, then one line per capability."""
    e = html.escape
    palette = PALETTE
    svg = _radial_svg("🌹 الوردة البيضاء", f"{total} قدرة",
                      [(f"{t['icon']} {t['title']}", f"{t['count']} قدرة", t["blurb"]) for t in themes])
    cards = "".join(
        f'<section style="border-top:4px solid {palette[i % len(palette)]}"><h3>{e(t["icon"])} {e(t["title"])} '
        f'<small>{t["count"]}</small></h3><p>{e(t["blurb"])}</p><ul>'
        + "".join(f'<li><code>{e(c["id"])}</code> {e(c["line"])}</li>' for c in t["top"]) + "</ul></section>"
        for i, t in enumerate(themes))
    return f"""<!doctype html><html lang=ar dir=rtl><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>خريطة قدرات الوردة البيضاء</title>
<style>body{{margin:0;font-family:system-ui,"Segoe UI",Tahoma,sans-serif;background:#f6f4ef;color:#1d1b18}}
main{{max-width:1200px;margin:auto;padding:16px}} {SVG_CSS}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px;margin-top:8px}}
section{{background:#fff;border-radius:8px;padding:10px 14px;border:1px solid #e2ddd0}} h3{{margin:.2em 0;font-size:1rem}}
h3 small{{color:#8a8478;font-weight:400}} p{{margin:.2em 0 .5em;color:#57524a;font-size:.88rem}} ul{{margin:0;padding-inline-start:1.1em;font-size:.84rem}}
li{{margin:.25em 0}} code{{direction:ltr;unicode-bidi:isolate;background:#f1eee6;padding:0 4px;border-radius:4px;font-size:.78rem}}</style>
<main><h1 style="font-size:1.4rem">خريطة قدرات الوردة البيضاء</h1>{svg}
<div class=grid>{cards}</div></main></html>"""


def mind_map(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    per = int(payload.get("per_theme", 5))
    if not 1 <= per <= 30:
        raise ValueError("per_theme must be 1..30")
    cat = _catalog()
    buckets: dict[str, list[dict[str, str]]] = {t[0]: [] for t in THEMES}
    for c in cat:
        buckets[_theme_of(c["id"], c["purpose"])].append(c)
    themes = []
    for key, icon, title, blurb, _w in THEMES:
        caps = buckets[key]
        caps.sort(key=lambda c: (c["id"].split(".")[0] not in GROUP_THEME, len(c["id"])))
        themes.append({"id": key, "icon": icon, "title": title, "blurb": blurb, "count": len(caps),
                       "top": [{"id": c["id"], "line": _short(c["purpose"])} for c in caps[:per]],
                       "all_ids": [c["id"] for c in caps] if payload.get("full") else None})
    md = [f"# 🌹 الوردة البيضاء: {len(cat)} قدرة في {len(themes)} فرع", ""]
    for t in themes:
        md.append(f"- {t['icon']} **{t['title']}** ({t['count']}): {t['blurb']}")
        md += [f"  - `{c['id']}`: {c['line']}" for c in t["top"]]
    branches = [(f"{t['icon']} {t['title']} {t['count']}", [c["id"] for c in t["top"][:3]]) for t in themes]
    return {"step": 3, "title": STEPS[2][1], "total": len(cat), "themes": themes,
            "markdown": "\n".join(md), "mermaid": _mermaid("الوردة البيضاء", branches),
            "html": _mind_map_html(len(cat), themes),
            "next": "اسأل المالك سؤال واحد: «ماذا تريد؟»"}


# ---------------------------------------------------------------- 5. compose

WANT_STAGES = {"video": ("render", "edit"), "drawing": ("draw", "look"), "captions": ("text",),
               "audio": ("audio",), "three_d": ("three",)}
STAGE_ORDER = ["think", "prompt", "draw", "look", "three", "motion", "text", "audio", "edit", "render", "audit",
               "business"]
STAGE_TITLE = {t[0]: t[2] for t in THEMES}
OUTPUT_KIND = {"think": "rules", "prompt": "brief", "draw": "frames", "look": "frames", "three": "frames",
               "motion": "timeline", "text": "captions", "audio": "audio", "edit": "edl", "render": "video",
               "audit": "qa_report", "business": "evidence"}
CREATIVE_WORDS = ("فيديو", "ريل", "فيلم", "رسم", "موشن", "مونتاج", "ستوريبورد", "انيميشن", "video", "reel",
                  "film", "draw", "motion", "animation", "edit", "cartoon", "كرتون")
WANTS = {
    "video": ("فيديو", "ريل", "فيلم", "video", "reel", "film", "mp4"),
    "drawing": ("رسم", "صورة", "لوحة", "draw", "image", "poster", "بوستر"),
    "captions": ("كلام", "كابشن", "كتابة", "اغنية", "أغنية", "دعاء", "caption", "lyrics", "text"),
    "audio": ("صوت", "اغنية", "أغنية", "موسيقى", "audio", "music", "song"),
    "three_d": ("3d", "ثلاثي", "بلندر", "blender"),
}


def _wish_text(payload: dict[str, Any]) -> str:
    wish = payload.get("wish")
    if isinstance(wish, list):
        wish = " ، ".join(str(w) for w in wish)
    if not isinstance(wish, str) or not 2 <= len(wish.strip()) <= 4000:
        raise ValueError("wish: write what you want (2–4000 characters, or a list of items)")
    return wish.strip()


_SRC_CACHE: dict[str, str] = {}


def _programs_used(cid: str, programs: list[str]) -> list[str]:
    """Missing programs named in this capability's own handler code (e.g. which("blender"))."""
    import inspect
    from . import core
    if not programs:
        return []
    if cid not in _SRC_CACHE:
        try:
            _SRC_CACHE[cid] = inspect.getsource(core.HANDLERS[cid])
        except (OSError, TypeError):
            _SRC_CACHE[cid] = ""
    src = _SRC_CACHE[cid]
    return [p for p in programs if re.search(r"[\"']" + re.escape(p) + r"(\.exe)?[\"']", src)]

def compose(payload: dict[str, Any]) -> dict[str, Any]:
    from . import core
    wish = _wish_text(payload)
    low = wish.lower()
    wants = sorted(k for k, words in WANTS.items() if any(w in low for w in words))
    creative = any(w in low for w in CREATIVE_WORDS)
    planned = core.plan(wish)["steps"]
    picks: dict[str, dict[str, Any]] = {}

    def pick(cid: str, why: str, source: str) -> None:
        if cid in core.HANDLERS and cid not in picks:
            picks[cid] = {"id": cid, "why": why, "source": source,
                          "line": _short(core.INFO[cid][0]), "inputs": core.INFO[cid][1]}

    for s in planned:
        pick(s["id"], s["why"], "planner")
    if creative:  # house rule (AGENTS.md): the production brief and book rules come first
        pick("direct.production_brief", "قاعدة البيت: موجز الإنتاج ومراجعة قواعد الكتب قبل أي توليد", "house_rule")
        pick("think.book_rules", "استرجاع قواعد الكتب اللي تغيّر التكوين أو الكاميرا أو الحركة أو القطع", "house_rule")
    # widen with keyword search over the catalogue so the mix is not only the planner's
    tokens = {t for t in re.findall(r"[\w؀-ۿ]{3,}", low)}
    extra_limit = int(payload.get("extra", 6))
    scored = []
    for c in _catalog():
        if c["id"] in picks:
            continue
        hay = (c["id"] + " " + c["purpose"]).lower()
        s = sum(1 for t in tokens if t in hay)
        if s:
            scored.append((s, c))
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    for _s, c in scored[:max(0, min(extra_limit, 20))]:
        pick(c["id"], "يطابق كلمات الطلب في وصف القدرة", "catalog_match")
    if "video" in wants:
        pick("edit.delivery_check", "فحص ملف MP4 قبل التسليم: أبعاد وإطارات وصوت", "delivery")
    machine = payload.get("machine") or machine_check({})
    missing_programs = [r["id"] for r in machine.get("rows", []) if r["kind"] == "program" and not r["ok"]]
    stages: dict[str, list[dict[str, Any]]] = {}
    if "three_d" in wants:  # Blender step 0 (docs/BLENDER-CONNECT.md) before any 3D film
        pick("film.blender_connect", "خطوة Blender صفر: تأكد إن Blender شغال قبل أي فيلم 3D", "house_rule")
        picks["film.blender_connect"]["theme"] = "three"
    # every wanted kind of output gets a stage, even if the planner missed it
    have_themes = {p.get("theme") or _theme_of(p["id"], core.INFO[p["id"]][0]) for p in picks.values()}
    for want in wants:
        targets = WANT_STAGES.get(want, ())
        if have_themes & set(targets):
            continue
        for c_ in _catalog():
            if c_["id"] not in picks and _theme_of(c_["id"], c_["purpose"]) == targets[0] \
                    and GROUP_THEME.get(c_["id"].split(".", 1)[0]) == targets[0]:
                pick(c_["id"], f"الطلب فيه {want} ومفيش قدرة اتختارت له", "coverage")
                have_themes.add(targets[0])
                break
    for p in picks.values():
        theme = p.pop("theme", None) or _theme_of(p["id"], core.INFO[p["id"]][0])
        p["needs_missing_program"] = _programs_used(p["id"], missing_programs)
        p["blocked_by_machine"] = bool(p["needs_missing_program"])
        stages.setdefault(theme, []).append(p)
    # AGENTS.md: a small compatible set. Keep the strongest few per stage, the rest become alternatives.
    per_stage = int(payload.get("max_per_stage", 3))
    if not 1 <= per_stage <= 12:
        raise ValueError("max_per_stage must be 1..12")
    rank = {"house_rule": 0, "delivery": 1, "coverage": 1, "planner": 2, "catalog_match": 3}
    alternatives = []
    for theme, caps in stages.items():
        caps.sort(key=lambda p: (rank.get(p["source"], 9), GROUP_THEME.get(p["id"].split(".", 1)[0]) != theme))
        alternatives += [{"id": p["id"], "stage": STAGE_TITLE[theme], "line": p["line"]} for p in caps[per_stage:]]
        stages[theme] = caps[:per_stage]
    chosen = {p["id"] for caps in stages.values() for p in caps}
    picks = {k: v for k, v in picks.items() if k in chosen}
    ordered = [s for s in STAGE_ORDER if s in stages]
    graph = []
    for i, s in enumerate(ordered):
        graph.append({"stage": i + 1, "theme": s, "title": STAGE_TITLE[s], "capabilities": stages[s],
                      "input": OUTPUT_KIND[ordered[i - 1]] if i else "wish",
                      "output": OUTPUT_KIND[s]})
    themes_used = set(ordered) | set(wants)
    installed = {x["id"] for x in machine.get("companions", []) if x["installed"]}
    companions = [{"name": r["name"], "title": r["title"], "provides": r["provides"], "installed": r["name"] in installed,
                   "install": "python tools/install_companions.py --install --only " + r["name"]}
                  for r in _companions()["repos"] if themes_used & set(r.get("serves", []))]
    mix_id = "MIX-" + hashlib.sha256(json.dumps([wish, sorted(picks)], ensure_ascii=False).encode()).hexdigest()[:10]
    return {"step": 5, "title": STEPS[4][1], "wish": wish, "wants": wants, "creative": creative,
            "mix_id": mix_id, "capability_count": len(picks), "stages": graph,
            "handoffs": " → ".join(f"{g['title']}({g['output']})" for g in graph),
            "blocked": [p["id"] for p in picks.values() if p["blocked_by_machine"]],
            "alternatives": alternatives,
            "companions": companions,
            "status": "proposed_not_executed", "next": "journey.proposal"}


# ---------------------------------------------------------------- 6. proposal

def _default_beats(mix: dict[str, Any], n: int) -> list[dict[str, Any]]:
    wish = mix["wish"]
    names = ["الافتتاح", "التأسيس", "التطور", "الذروة", "الهدوء", "الخاتمة", "التوقيع", "النهاية"]
    beats = []
    for i in range(n):
        beats.append({"title": names[i] if i < len(names) else f"مشهد {i + 1}",
                      "visual": f"مشهد {i + 1} من: {wish[:80]}",
                      "text": "", "camera": ["ثابتة", "دفع بطيء للأمام", "حركة جانبية", "اقتراب",
                                             "ابتعاد", "ثابتة"][i % 6]})
    return beats


def _storyboard(mix: dict[str, Any], payload: dict[str, Any]) -> list[dict[str, Any]]:
    duration = float(payload.get("duration_s", 30))
    if not 1 <= duration <= 3600:
        raise ValueError("duration_s must be 1..3600")
    beats = payload.get("beats")
    if beats is None:
        beats = _default_beats(mix, int(payload.get("panels", 6)))
        for b in beats:
            b["draft"] = True
    if not isinstance(beats, list) or not 1 <= len(beats) <= 24:
        raise ValueError("beats must be a list of 1..24 panels")
    total_w = sum(float(b.get("weight", 1)) for b in beats)
    t = 0.0
    panels = []
    for i, b in enumerate(beats):
        length = duration * float(b.get("weight", 1)) / total_w
        panels.append({"panel": i + 1, "start_s": round(t, 2), "end_s": round(t + length, 2),
                       "title": str(b.get("title", f"لوحة {i + 1}"))[:60],
                       "visual": str(b.get("visual", ""))[:240], "camera": str(b.get("camera", ""))[:60],
                       "on_screen_text": str(b.get("text", ""))[:120],
                       "draft": bool(b.get("draft")),
                       "text_rule": "الكلام المعتمد فقط، وتوقيته من بيانات صريحة" if b.get("text") else "بدون كلام",
                       "stage_capabilities": [c["id"] for g in mix["stages"] for c in g["capabilities"]
                                              if g["theme"] in ("draw", "look", "three", "motion", "text")][:4]})
        t += length
    return panels


def _proposal_html(prop: dict[str, Any]) -> str:
    e = html.escape
    stage_cards = "".join(
        f"<div class=stage><b>{g['stage']}. {e(g['title'])}</b><small>{e(g['input'])} → {e(g['output'])}</small>"
        + "".join(f"<div class=cap{' blocked' if c['blocked_by_machine'] else ''}><code>{e(c['id'])}</code>"
                  f"<span>{e(c['line'])}</span></div>" for c in g["capabilities"]) + "</div>"
        for g in prop["mix"]["stages"])
    panels = "".join(
        f"<figure class=panel><div class=frame data-cam='{e(p['camera'])}'><div class=subject></div>"
        f"{'<div class=caption>' + e(p['on_screen_text']) + '</div>' if p['on_screen_text'] else ''}"
        f"<span class=time>{p['start_s']}–{p['end_s']} ث</span></div>"
        f"<figcaption><b>{p['panel']}. {e(p['title'])}</b><br>{e(p['visual'])}<br><i>🎥 {e(p['camera'])}</i>"
        f"</figcaption></figure>" for p in prop["storyboard"])
    steps = "".join(f"<li><b>{e(s['title'])}</b>: {e(s['do'])} <small>{e(', '.join(s['capabilities']))}</small></li>"
                    for s in prop["plan"])
    sev = {"blocking": "⛔", "major": "⚠️", "minor": "•"}
    review_items = "".join(f"<li>{sev[i['severity']]} {e(i['issue'])}: <i>{e(i['fix'])}</i></li>"
                           for i in prop["self_review"]["issues"]) or "<li>✅ مفيش ملاحظات</li>"
    premortem_items = "".join(f"<li>{e(x['failure'])} ← {e(x['check'])}</li>" for x in prop["self_review"]["premortem"])
    plan_svg = _radial_svg(prop["title"][:28], f"{prop['mix']['capability_count']} قدرة",
                           [(f"{g['stage']}. {g['title']}", f"{g['input']} → {g['output']}",
                             ", ".join(c["id"] for c in g["capabilities"])) for g in prop["mix"]["stages"]])
    return f"""<!doctype html><html lang=ar dir=rtl><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>{e(prop['title'])}</title>
<style>{SVG_CSS}
body{{font-family:system-ui,"Segoe UI",Tahoma,sans-serif;margin:0;background:#f6f4ef;color:#1d1b18;line-height:1.6}}
main{{max-width:1100px;margin:auto;padding:24px}} h1{{font-size:1.6rem;margin:.2em 0}} h2{{font-size:1.15rem;margin-top:2em;border-bottom:1px solid #d9d4c7;padding-bottom:.3em}}
.meta{{color:#6b665c}} .stages{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}}
.stage{{background:#fff;border:1px solid #e2ddd0;border-radius:8px;padding:12px}} .stage small{{display:block;color:#8a8478;margin-bottom:6px}}
.cap{{font-size:.85rem;margin:4px 0}} .cap code{{direction:ltr;unicode-bidi:isolate;background:#f1eee6;padding:0 4px;border-radius:4px}}
.cap span{{display:block;color:#57524a}} .blocked{{opacity:.55}} .blocked code::after{{content:" ⛔";}}
.board{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px}}
.panel{{margin:0}} .frame{{position:relative;aspect-ratio:9/16;background:linear-gradient(#e9e4d8,#cfc7b4);border-radius:6px;overflow:hidden;border:1px solid #bdb5a2}}
.subject{{position:absolute;left:30%;right:30%;top:38%;bottom:30%;border:2px dashed #7d7466;border-radius:40% 40% 8px 8px}}
.frame[data-cam*="اقتراب"] .subject,.frame[data-cam*="دفع"] .subject{{left:18%;right:18%;top:28%;bottom:22%}}
.caption{{position:absolute;left:8%;right:8%;bottom:9%;background:#1d1b18cc;color:#fff;font-size:.8rem;padding:4px 6px;border-radius:4px;text-align:center}}
.time{{position:absolute;top:6px;inset-inline-start:6px;font-size:.7rem;background:#fff9;padding:0 4px;border-radius:3px}}
figcaption{{font-size:.82rem;margin-top:6px}} ol li{{margin:.4em 0}} ol small{{color:#8a8478;direction:ltr;unicode-bidi:isolate}}
.approve{{background:#fff;border:1px solid #e2ddd0;border-radius:8px;padding:14px}} .digest{{direction:ltr;font-family:monospace;font-size:.8rem;color:#6b665c}}
pre{{direction:ltr;background:#fff;border:1px solid #e2ddd0;padding:10px;overflow:auto;font-size:.8rem}}
</style><main>
<h1>🌹 {e(prop['title'])}</h1>
<p class=meta>الطلب: «{e(prop['mix']['wish'])}» · {prop['mix']['capability_count']} قدرة في {len(prop['mix']['stages'])} مراحل ·
النسخة {prop['version']} · الحالة: في انتظار موافقتك</p>
<h2>الستوريبورد المتوقع للشكل النهائي</h2><div class=board>{panels}</div>
<h2>خليط القدرات (خريطة الخطة)</h2><div class=stages>{stage_cards}</div>
<h2>خطة التنفيذ</h2><ol>{steps}</ol>
<h2>الخريطة الذهنية للخطة</h2>{plan_svg}
<details><summary>Mermaid</summary><pre>{e(prop['mind_map_mermaid'])}</pre></details>
<h2>مراجعتي لنفسي ({prop['self_review']['score_10']}/10)</h2><div class=approve>
<p><b>أضعف نقطة:</b> {e(prop['self_review']['weakest_point'])}</p><ul>{review_items}</ul>
<p><b>إيه اللي ممكن يبوظ (pre-mortem):</b></p><ul>{premortem_items}</ul></div>
<h2>ردك</h2><div class=approve><p>✅ <b>موافق</b>: أبدأ التنفيذ بالنسخة دي بالظبط.<br>
✏️ <b>عدّل جزء</b>: قول رقم اللوحة أو المرحلة والتعديل.<br>🔁 <b>عدّل حاجة تانية</b>: اكتب التغيير بكلامك.</p>
<p class=digest>approval_digest: {e(prop['approval_digest'])}</p></div>
</main></html>"""


def _digest(obj: dict[str, Any]) -> str:
    core_obj = {k: obj[k] for k in ("version", "mix", "plan", "storyboard")}
    return hashlib.sha256(json.dumps(core_obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def proposal(payload: dict[str, Any]) -> dict[str, Any]:
    mix = payload.get("mix") or compose(payload)
    if not isinstance(mix, dict) or "stages" not in mix:
        raise ValueError("mix must be a journey.compose result (or give wish)")
    version = int(payload.get("version", 1))
    plan = []
    for g in mix["stages"]:
        ids = [c["id"] for c in g["capabilities"]]
        plan.append({"stage": g["stage"], "title": g["title"], "capabilities": ids,
                     "do": f"شغّل {len(ids)} قدرة، وسلّم {g['output']} للمرحلة اللي بعدها",
                     "acceptance": "ناتج المرحلة موجود ومفحوص قبل ما المرحلة اللي بعدها تبدأ"})
    board = _storyboard(mix, payload)
    branches = [(g["title"], [c["id"] for c in g["capabilities"]][:4]) for g in mix["stages"]]
    prop = {"schema": SCHEMA, "step": 6, "title": str(payload.get("title") or "مقترح الوردة البيضاء")[:80],
            "version": version, "mix": mix, "plan": plan, "storyboard": board,
            "mind_map_mermaid": _mermaid(mix["wish"][:40], branches),
            "report": {"wish": mix["wish"], "stages": len(plan), "capabilities": mix["capability_count"],
                       "blocked_on_this_machine": mix["blocked"],
                       "storyboard_is_draft": any(p["draft"] for p in board),
                       "honesty": "مقترح فقط: ولا قدرة اتنفّذت لسه، والستوريبورد تخطيط متوقع مش ناتج نهائي"},
            "owner_options": ["موافق", "عدّل جزء: <رقم اللوحة أو المرحلة> <التعديل>", "عدّل حاجة تانية: <التغيير>"],
            "status": "awaiting_owner"}
    if payload.get("revision_note"):
        prop["revision_note"] = str(payload["revision_note"])[:500]
    prop["approval_digest"] = _digest(prop)
    prop["self_review"] = self_review({"proposal": prop})
    prop["html"] = _proposal_html(prop)
    return prop


# ---------------------------------------------------------------- 7. revise / approve / gate

def revise(payload: dict[str, Any]) -> dict[str, Any]:
    prev = payload.get("proposal")
    if not isinstance(prev, dict) or prev.get("schema") != SCHEMA:
        raise ValueError("proposal: give the previous journey.proposal result")
    target = str(payload.get("target") or "other")
    change = str(payload.get("change") or "").strip()
    if not change:
        raise ValueError("change: write what to change")
    mix = json.loads(json.dumps(prev["mix"]))
    board = json.loads(json.dumps(prev["storyboard"]))
    m = re.fullmatch(r"(panel|stage):(\d+)", target)
    if m and m.group(1) == "panel":
        n = int(m.group(2))
        if not 1 <= n <= len(board):
            raise ValueError("no such panel")
        beats = [{"title": p["title"], "visual": p["visual"], "camera": p["camera"], "text": p["on_screen_text"],
                  "weight": max(0.01, p["end_s"] - p["start_s"])} for p in board]
        beats[n - 1]["visual"] = change[:240]
        new = proposal({"mix": mix, "beats": beats, "duration_s": board[-1]["end_s"], "title": prev["title"],
                        "version": prev["version"] + 1, "revision_note": f"لوحة {n}: {change}"})
    elif m and m.group(1) == "stage":
        n = int(m.group(2))
        if not 1 <= n <= len(mix["stages"]):
            raise ValueError("no such stage")
        mix["stages"][n - 1]["note"] = change[:240]
        beats = [{"title": p["title"], "visual": p["visual"], "camera": p["camera"], "text": p["on_screen_text"],
                  "weight": max(0.01, p["end_s"] - p["start_s"])} for p in board]
        new = proposal({"mix": mix, "beats": beats, "duration_s": board[-1]["end_s"], "title": prev["title"],
                        "version": prev["version"] + 1, "revision_note": f"مرحلة {n}: {change}"})
    else:  # something else: recompose with the change added to the wish
        new = proposal({"wish": mix["wish"] + " ، " + change, "duration_s": board[-1]["end_s"],
                        "panels": len(board), "title": prev["title"], "version": prev["version"] + 1,
                        "revision_note": change})
    new["supersedes"] = prev["approval_digest"]
    new["previous_approval_void"] = True
    return new


def approve(payload: dict[str, Any]) -> dict[str, Any]:
    prop = payload.get("proposal")
    words = str(payload.get("owner_words") or "").strip()
    if not isinstance(prop, dict) or prop.get("schema") != SCHEMA:
        raise ValueError("proposal: give the journey.proposal result the owner saw")
    if _digest(prop) != prop.get("approval_digest"):
        raise ValueError("proposal was changed after it was shown: show it again")
    if not re.search(r"(موافق|أوافق|اوافق|تمام نفذ|نفّذ|نفذ|approve|approved|\byes\b|go ahead)", words, re.I):
        raise ValueError("owner_words must be the owner's own approval (e.g. «موافق»)")
    return {"step": 8, "approved": True, "approval_digest": prop["approval_digest"], "version": prop["version"],
            "owner_words": words[:200], "capabilities": [c for s in prop["plan"] for c in s["capabilities"]],
            "approved_with_open_issues": [i["issue"] for i in self_review({"proposal": prop})["issues"]],
            "note": "الموافقة على النسخة دي بالظبط؛ أي تعديل بعد كده محتاج موافقة جديدة"}


def gate(payload: dict[str, Any]) -> dict[str, Any]:
    prop, appr = payload.get("proposal"), payload.get("approval")
    if not isinstance(prop, dict) or not isinstance(appr, dict):
        raise ValueError("give proposal and approval")
    reasons = []
    if _digest(prop) != prop.get("approval_digest"):
        reasons.append("المقترح اتغيّر بعد ما اتعرض")
    if not appr.get("approved") or appr.get("approval_digest") != prop.get("approval_digest"):
        reasons.append("الموافقة مش على النسخة دي")
    cap = payload.get("capability")
    allowed = [c for s in prop.get("plan", []) for c in s["capabilities"]]
    if cap is not None and cap not in allowed:
        reasons.append(f"{cap} مش في الخطة الموافَق عليها")
    return {"step": 9, "open": not reasons, "reasons": reasons, "allowed_capabilities": allowed,
            "next": "نفّذ المراحل بالترتيب، وكل مرحلة تتفحص قبل اللي بعدها" if not reasons else "ارجع للمالك"}


# ---------------------------------------------------------------- self review / self critique

WANT_LABEL = {"video": "فيديو", "drawing": "رسم", "captions": "كلام على الشاشة", "audio": "صوت", "three_d": "3D"}
PREMORTEM = {
    "video": ("الصوت يتغيّر أو يتقص في التصدير", "الصوت منقول بالبايت (-c:a copy) وبصمته زي الأصل؟"),
    "captions": ("الكلام يتأخر عن الصوت أو فيه كلمة غلط", "كل كلمة على الشاشة معتمدة وتوقيتها من بيانات صريحة؟"),
    "drawing": ("الرسم يطلع مشوّه أو مش واضح على الموبايل", "اتفرجت على فريم من كل لوحة وكان واضح على شاشة موبايل؟"),
    "audio": ("المزامنة مع الإيقاع تبوظ في النص", "الحركات المهمة على الضربات بفرق أقل من 0.12 ث؟"),
    "three_d": ("Blender مش موجود أو الرندر يقف", "journey.machine_check قال Blender موجود واختبار الرندر عدّى؟"),
}
GENERAL_CRITIC = [
    ("goal", "الناتج بيعمل اللي المالك طلبه بكلامه، مش حاجة قريبة منه؟"),
    ("simpler", "فيه طريقة أبسط كانت هتوصل لنفس النتيجة؟"),
    ("honesty", "كل حاجة قلت إنها اتعملت ليها دليل (ملف أو قياس أو صورة)؟"),
]
SEVERITY_COST = {"blocking": 3.0, "major": 1.5, "minor": 0.5}


def _issue(sev: str, code: str, text: str, fix: str) -> dict[str, str]:
    return {"severity": sev, "code": code, "issue": text, "fix": fix}


def self_review(payload: dict[str, Any]) -> dict[str, Any]:
    """Review, score and criticise a proposal before the owner sees it."""
    prop = payload.get("proposal")
    if not isinstance(prop, dict) or prop.get("schema") != SCHEMA:
        raise ValueError("proposal: give a journey.proposal result")
    mix, board = prop["mix"], prop["storyboard"]
    themes = {g["theme"] for g in mix["stages"]}
    ids = [c for s in prop["plan"] for c in s["capabilities"]]
    issues = []
    for want in mix.get("wants", []):
        if not themes & set(WANT_STAGES.get(want, ())):
            issues.append(_issue("blocking", f"uncovered_{want}", f"الطلب فيه {WANT_LABEL[want]} ومفيش مرحلة بتعمله",
                                 "ضيف مرحلة ليه بـ journey.revise أو اشرح للمالك ليه مش محتاجه"))
    if mix.get("creative") and not {"direct.production_brief", "think.book_rules"} <= set(ids):
        issues.append(_issue("blocking", "house_rules", "طلب إبداعي من غير موجز الإنتاج وقواعد الكتب",
                             "ضيف direct.production_brief وthink.book_rules أول الخطة"))
    if "video" in mix.get("wants", []) and "edit.delivery_check" not in ids:
        issues.append(_issue("major", "no_delivery_check", "فيديو من غير فحص تسليم", "ضيف edit.delivery_check"))
    for cid in mix.get("blocked", []):
        need = next((", ".join(x["needs_missing_program"]) for g in mix["stages"] for x in g["capabilities"]
                     if x["id"] == cid and x.get("needs_missing_program")), "برنامج")
        issues.append(_issue("major", "blocked_on_machine", f"{cid} محتاج {need} ومش موجود على الجهاز",
                             "اطلب موافقة على تثبيته أو بدّله بقدرة شغالة"))
    for comp in mix.get("companions", []):
        if not comp["installed"]:
            issues.append(_issue("minor", "companion_missing", f"الأداة المرافقة {comp['name']} مش متثبتة",
                                 comp["install"]))
    if prop["report"].get("storyboard_is_draft"):
        issues.append(_issue("major", "draft_storyboard", "الستوريبورد لسه مسودة عامة مش مكتوبة للطلب",
                             "اكتب لكل لوحة الصورة والكاميرا والكلام (--beats)"))
    if any(p["on_screen_text"] for p in board):
        issues.append(_issue("minor", "text_needs_owner", "فيه كلام على الشاشة",
                             "اتأكد إنه كلام المالك المعتمد بالحرف وقول له ده في التقرير"))
    for a, b in zip(board, board[1:]):
        if abs(a["end_s"] - b["start_s"]) > 0.011:
            issues.append(_issue("blocking", "timeline_gap", f"فجوة بين لوحة {a['panel']} و{b['panel']}", "رتّب التوقيت"))
    for pnl in board:
        if pnl["end_s"] - pnl["start_s"] < 1.0:
            issues.append(_issue("minor", "short_panel", f"لوحة {pnl['panel']} أقل من ثانية",
                                 "طوّلها أو ادمجها، الكلام مش هيتقري"))
    if len(ids) > 24:
        issues.append(_issue("minor", "too_many", f"{len(ids)} قدرة كتير على طلب واحد", "قلّل max_per_stage"))
    score = max(0.0, 10.0 - sum(SEVERITY_COST[i["severity"]] for i in issues))
    blocking = [i for i in issues if i["severity"] == "blocking"]
    premortem = [{"want": w, "failure": PREMORTEM[w][0], "check": PREMORTEM[w][1]}
                 for w in mix.get("wants", []) if w in PREMORTEM]
    critic = [{"id": k, "question": q} for k, q in GENERAL_CRITIC] + \
             [{"id": f"pm_{x['want']}", "question": x["check"]} for x in premortem]
    weakest = max(issues, key=lambda i: (SEVERITY_COST[i["severity"]], i["code"] != "companion_missing"))["issue"] if issues else "مفيش مشكلة ظاهرة؛ أضعف نقطة هتبان في التنفيذ"
    return {"step": 7, "title": "المراجعة والنقد الذاتي", "version": prop["version"],
            "approval_digest": prop["approval_digest"], "score_10": round(score, 1),
            "verdict": "fix_first" if blocking or score < 7 else "ready_to_show",
            "issues": issues, "weakest_point": weakest, "premortem": premortem,
            "critic_questions_for_final_review": critic,
            "rule": "صلّح كل blocking قبل ما تعرض المقترح، واعرض الباقي على المالك بصراحة"}


def final_review(payload: dict[str, Any]) -> dict[str, Any]:
    """After execution: answer every critic question with evidence, criticise yourself, then deliver."""
    prop, appr = payload.get("proposal"), payload.get("approval")
    if not isinstance(prop, dict) or not isinstance(appr, dict):
        raise ValueError("give proposal and approval")
    g = gate({"proposal": prop, "approval": appr})
    review = self_review({"proposal": prop})
    answers = payload.get("answers") or {}
    if not isinstance(answers, dict):
        raise ValueError("answers must map question id -> {passed, evidence}")
    open_items, rows = [], []
    for q in review["critic_questions_for_final_review"]:
        a = answers.get(q["id"]) or {}
        ev = str(a.get("evidence") or "").strip()
        ok = bool(a.get("passed")) and len(ev) >= 8
        rows.append({**q, "passed": ok, "evidence": ev[:300]})
        if not ok:
            open_items.append(q["question"] if a.get("passed") else f"{q['question']} (مش متحقق أو من غير دليل)")
    out = payload.get("output") or {}
    measured = []
    if out:
        want_dur = prop["storyboard"][-1]["end_s"]
        if "duration_s" in out:
            ok = abs(float(out["duration_s"]) - want_dur) <= 0.1
            measured.append({"check": "duration", "want": want_dur, "got": out["duration_s"], "passed": ok})
        if "video" in prop["mix"].get("wants", []) and "width" in out:
            ok = (out.get("width"), out.get("height")) == (1080, 1920)
            measured.append({"check": "size_1080x1920", "got": [out.get("width"), out.get("height")], "passed": ok})
        if "audio_identical" in out:
            measured.append({"check": "audio_identical", "passed": bool(out["audio_identical"])})
        open_items += [f"القياس {m['check']} فشل" for m in measured if not m["passed"]]
    critique = {k: str(payload.get(k) or "").strip()[:400] for k in ("weakest", "next_time")}
    for k, label in (("weakest", "أضعف نقطة في الناتج"), ("next_time", "إيه اللي هتعمله أحسن المرة الجاية")):
        if len(critique[k]) < 8:
            open_items.append(f"النقد الذاتي ناقص: {label}")
    if not g["open"]:
        open_items += g["reasons"]
    passed = sum(r["passed"] for r in rows) + sum(m["passed"] for m in measured)
    total = len(rows) + len(measured)
    score = round(10 * passed / total, 1) if total else 0.0
    if any(len(critique[k]) < 8 for k in critique):
        score = min(score, 6.0)
    return {"step": 10, "title": "المراجعة النهائية والتقييم الذاتي", "deliver": not open_items,
            "score_10": score, "answers": rows, "measured": measured, "self_critique": critique,
            "open_items": open_items,
            "next": "سلّم وقول الدرجة وأضعف نقطة بصراحة" if not open_items else "صلّح المفتوح وارجع للمراجعة"}


def journey_map(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"schema": SCHEMA, "steps": [{"n": i + 1, "id": s, "title": t, "what": w} for i, (s, t, w) in enumerate(STEPS)],
            "capabilities": ["journey.requirements", "journey.machine_check", "journey.mind_map", "journey.compose",
                             "journey.proposal", "journey.self_review", "journey.revise", "journey.approve",
                             "journey.gate", "journey.final_review"],
            "cli": "python start.py journey"}


HANDLERS = {
    "journey.start": journey_map,
    "journey.requirements": requirements,
    "journey.machine_check": machine_check,
    "journey.mind_map": mind_map,
    "journey.compose": compose,
    "journey.proposal": proposal,
    "journey.revise": revise,
    "journey.approve": approve,
    "journey.gate": gate,
    "journey.self_review": self_review,
    "journey.final_review": final_review,
}
INFO = {
    "journey.start": ("رحلة أي وكيل من رابط GitHub: الخطوات الإحدى عشرة من المتطلبات حتى التسليم بعد الموافقة والمراجعة", "{}?"),
    "journey.requirements": ("مطلبات التشغيل: Python والحزم والبرامج والمهارات المرفقة والخارجية، وكل واحدة بتفتح إيه", "{}?"),
    "journey.machine_check": ("فحص الجهاز مقابل المتطلبات: البرامج والمهارات والأدوات المرافقة، الموجود والناقص واقتراح التثبيت", "skills_dirs[]?, companions_dir?"),
    "journey.mind_map": ("خريطة ذهنية مختصرة لكل القدرات: 11 فرعًا بعناوين ووصف سطر لكل قدرة وMermaid", "per_theme?, full?"),
    "journey.compose": ("خليط قدرات جديد لطلب المالك: مراحل مرتبة بمدخل ومخرج لكل مرحلة وقواعد البيت", "wish|wish[], extra?, max_per_stage?, machine?"),
    "journey.proposal": ("المقترح: خطة التنفيذ وستوريبورد متوقع وخريطة الخطة وتقرير وصفحة HTML وبصمة موافقة", "wish|mix, beats[]?, panels?, duration_s?, title?"),
    "journey.revise": ("تعديل المقترح: لوحة أو مرحلة معيّنة أو حاجة تانية، ونسخة جديدة تلغي الموافقة القديمة", "proposal, target(panel:N|stage:N|other), change"),
    "journey.approve": ("تسجيل موافقة المالك بكلامه على نسخة المقترح بالظبط", "proposal, owner_words"),
    "journey.self_review": ("المراجعة والنقد الذاتي للمقترح: تغطية الطلب وقواعد البيت والتوقيت وpre-mortem ودرجة من 10 وأضعف نقطة", "proposal"),
    "journey.final_review": ("المراجعة النهائية بعد التنفيذ: إجابة أسئلة الناقد بدليل وقياس الناتج ونقد ذاتي قبل التسليم", "proposal, approval, answers{id:{passed,evidence}}, output{duration_s?,width?,height?,audio_identical?}?, weakest, next_time"),
    "journey.gate": ("بوابة التنفيذ: تفتح بس لو الموافقة على نفس البصمة والقدرة جوه الخطة", "proposal, approval, capability?"),
}
