"""Decompose every file of a verified Living Pen review directory and map it to White Rose.

Run after tools/audit_living_pen_transfer.py:
    python tools/decompose_living_pen.py --review .living-pen-review --out docs/living-pen-decomposition

Static only: Python and JavaScript are parsed, never executed or imported. Book text is never
copied: for Markdown only headings and counts are kept. Each code unit gets
  - its parts (functions, classes, CLI subcommands, external libraries, size)
  - a role (engine, test, demo, lesson, tool, generated output, asset)
  - its domain (keyword vote) and the closest White Rose capabilities (token overlap with id,
    purpose and module) with a coverage verdict: covered / partial / gap / not_applicable.
The verdict is a lexical estimate for triage, not proof that behaviour matches.
"""
import argparse
import ast
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re

DOMAINS = {
    "drawing": "draw stroke line sketch pen ink brush contour silhouette anatomy figure pose perspective doodle whiteboard handwriting calligraphy vector svg bezier paint",
    "motion": "motion animate animation ease easing tween squash stretch anticipation overshoot follow arc keyframe spring rig gesture walk cycle timing spacing secondary",
    "camera": "camera dolly zoom pan parallax shot lens framing orbit truck",
    "film": "film scene shot story storyboard director beat montage edit cut transition sequence xsheet",
    "audio": "audio sound music beat bpm tempo waveform loudness lufs voice tts wav mp3 sync onset",
    "text": "caption subtitle text typography font arabic kashida lyric karaoke lrc ass srt word rtl",
    "look": "color colour palette grade lut light lighting shadow glow bloom grain shader pixel fx style",
    "render": "render ffmpeg encode mp4 frames export png gif video webm h264 blender manim",
    "math_physics": "physics math vector matrix integrate simulation particle fluid noise fourier geometry",
    "thinking": "think reason plan rule book lesson critique council decision research memory",
    "business": "accounting invoice finance tax ledger crm sales agent app builder",
}
STOP = set("the a an and or of to in for with on by from is are be it this that as at py json md test demo out v2 v3 new run make get set".split())
CODE = {".py", ".js", ".mjs", ".cjs", ".ts", ".sh"}
OUTPUT_DIRS = ("_out", "_frames", "out/", "output", "figures", ".pytest_cache", "__pycache__")


def tokens(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text or "")
    return [t for t in re.split(r"[^a-z0-9؀-ۿ]+", text.lower()) if len(t) > 2 and t not in STOP]


def role(path):
    p = str(path).lower(); name = path.name.lower()
    if any(d in p for d in OUTPUT_DIRS):
        return "generated_output"
    if path.suffix.lower() not in CODE | {".md", ".txt", ".json", ".yaml", ".toml"}:
        return "asset"
    if name.startswith("test_") or name.endswith("_test.py") or "/tests/" in p:
        return "test"
    if name.startswith("demo_") or "_demo" in name or name.startswith("smoke"):
        return "demo"
    if p.startswith("teach/"):
        return "lesson"
    if path.suffix.lower() in CODE:
        return "engine" if p.startswith("engine/") else "tool"
    return "doc" if path.suffix.lower() in {".md", ".txt"} else "data"


def parse_python(data):
    tree = ast.parse(data)
    funcs, classes, cli, libs = [], [], [], set()
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_"):
            args = [a.arg for a in n.args.args]
            funcs.append({"name": n.name, "args": args[:8], "doc": (ast.get_docstring(n) or "").split("\n")[0][:160]})
        elif isinstance(n, ast.ClassDef) and not n.name.startswith("_"):
            meth = [m.name for m in n.body if isinstance(m, ast.FunctionDef) and not m.name.startswith("_")]
            classes.append({"name": n.name, "methods": meth[:20], "doc": (ast.get_docstring(n) or "").split("\n")[0][:160]})
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_parser" and n.args and isinstance(n.args[0], ast.Constant):
            cli.append(str(n.args[0].value))
        if isinstance(n, ast.Import):
            libs |= {a.name.split(".")[0] for a in n.names}
        if isinstance(n, ast.ImportFrom) and n.module and not n.level:
            libs.add(n.module.split(".")[0])
    return {"doc": (ast.get_docstring(tree) or "").strip().split("\n")[0][:300], "functions": funcs,
            "classes": classes, "cli": sorted(set(cli)), "libs": sorted(libs)}


def parse_js(text):
    funcs = sorted(set(re.findall(r"(?:function\s+([A-Za-z_]\w*)|(?:const|let)\s+([A-Za-z_]\w*)\s*=\s*(?:async\s*)?\()", text)))
    names = sorted({a or b for a, b in funcs})
    libs = sorted(set(re.findall(r"(?:require\(|from\s+)['\"]([^'\"./][^'\"]*)['\"]", text)))
    doc = re.search(r"/\*\*?(.*?)\*/", text, re.S)
    return {"doc": (doc.group(1).strip().split("\n")[0][:300] if doc else ""), "functions": [{"name": n} for n in names[:60]],
            "classes": [], "cli": [], "libs": libs}


class CapIndex:
    def __init__(self, caps):
        self.caps = caps; self.df = Counter(); self.vec = []
        for c in caps:
            toks = Counter(tokens(c["id"].replace(".", " ") + " " + (c.get("purpose") or "") + " " + (c.get("module") or "").split(".")[-1]))
            self.vec.append(toks); self.df.update(set(toks))
        self.n = len(caps)

    def match(self, toks, k=3):
        q = Counter(toks); out = []
        for c, v in zip(self.caps, self.vec):
            common = set(q) & set(v)
            if not common:
                continue
            s = sum(math.log(1 + self.n / (1 + self.df[t])) * min(q[t], 3) for t in common)
            s /= math.sqrt(1 + sum(v.values())) * 1.0
            out.append((round(s, 3), c["id"]))
        return sorted(out, reverse=True)[:k]


def domain_of(toks):
    votes = {d: sum(1 for t in toks if t in set(words.split())) for d, words in DOMAINS.items()}
    best = max(votes, key=votes.get)
    return best if votes[best] else "general"


def verdict(r, score):
    if r in {"generated_output", "asset", "test"}:
        return "not_applicable"
    if score >= 3.0:
        return "covered"
    if score >= 1.6:
        return "partial"
    return "gap"


def decompose(review, caps):
    idx = CapIndex(caps); units = []
    for path in sorted(p for p in review.rglob("*") if p.is_file() and p.name != "AUDIT.json"):
        rel = path.relative_to(review); r = role(rel); data = path.read_bytes()
        unit = {"path": str(rel), "tree": rel.parts[0], "role": r, "bytes": len(data)}
        info = {}
        suffix = rel.suffix.lower()
        try:
            if suffix == ".py" and r not in {"generated_output"}:
                info = parse_python(data); unit["lines"] = data.count(b"\n") + 1
            elif suffix in {".js", ".mjs", ".cjs", ".ts"} and r != "generated_output":
                info = parse_js(data.decode("utf-8", "replace")); unit["lines"] = data.count(b"\n") + 1
            elif suffix == ".md" and r != "generated_output":
                s = data.decode("utf-8", "replace")
                info = {"headings": [h[:120] for h in s.splitlines() if h.startswith("#")][:12], "words": len(s.split())}
        except (SyntaxError, ValueError, UnicodeError) as exc:
            unit["parse_error"] = str(exc)[:200]
        unit.update(info)
        text = " ".join([rel.stem, info.get("doc", "")] + [f["name"] for f in info.get("functions", [])]
                        + [c["name"] for c in info.get("classes", [])] + info.get("cli", []) + info.get("headings", []))
        toks = tokens(text)
        unit["domain"] = domain_of(toks)
        m = idx.match(toks) if r not in {"generated_output", "asset"} else []
        unit["closest"] = [{"id": i, "score": s} for s, i in m]
        unit["verdict"] = verdict(r, m[0][0] if m else 0)
        units.append(unit)
    return units


def summarize(units):
    s = {"files": len(units), "by_tree": Counter(u["tree"] for u in units), "by_role": Counter(u["role"] for u in units),
         "by_verdict": Counter(u["verdict"] for u in units),
         "code_units": sum(1 for u in units if "functions" in u),
         "functions": sum(len(u.get("functions", [])) for u in units),
         "classes": sum(len(u.get("classes", [])) for u in units),
         "cli_commands": sum(len(u.get("cli", [])) for u in units),
         "parse_errors": sum(1 for u in units if "parse_error" in u)}
    dom = defaultdict(Counter)
    for u in units:
        if u["role"] in {"engine", "tool", "lesson"}:
            dom[u["domain"]][u["verdict"]] += 1
    s["domain_verdicts"] = {d: dict(c) for d, c in sorted(dom.items())}
    libs = Counter(l for u in units if u["role"] == "engine" for l in u.get("libs", []))
    s["engine_libraries"] = dict(libs.most_common(30))
    return {k: (dict(v) if isinstance(v, Counter) else v) for k, v in s.items()}


def gap_rank(units, n=60):
    g = [u for u in units if u["role"] == "engine" and u["verdict"] in {"gap", "partial"} and "functions" in u]
    g.sort(key=lambda u: (u["verdict"] != "gap", -(len(u.get("functions", [])) + 3 * len(u.get("cli", []))) , -u.get("lines", 0)))
    return g[:n]


def write_md(units, summary, out):
    L = ["# تفكيك القلم الحي — كل الملفات", "",
         "مولَّد بـ `tools/decompose_living_pen.py` من أرشيف النقل المتحقق ببصماته. تحليل ثابت فقط (AST وتعبيرات منتظمة)، لم يُشغَّل أي كود قديم ولم يُنسخ نص كتاب.",
         "الحكم (covered/partial/gap) تقدير لفظي بالمطابقة مع أسماء وأغراض قدرات الوردة لترتيب العمل، وليس إثباتًا أن السلوك متطابق.", "",
         "## الأرقام", ""]
    for k in ("files", "code_units", "functions", "classes", "cli_commands", "parse_errors"):
        L.append(f"- {k}: **{summary[k]}**")
    L += ["", "| الشجرة | ملفات |", "|---|---|"] + [f"| {k} | {v} |" for k, v in summary["by_tree"].items()]
    L += ["", "| الدور | ملفات |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(summary["by_role"].items(), key=lambda x: -x[1])]
    L += ["", "| الحكم | ملفات |", "|---|---|"] + [f"| {k} | {v} |" for k, v in summary["by_verdict"].items()]
    L += ["", "## المجالات (محرك + أدوات + دروس كود)", "", "| المجال | covered | partial | gap |", "|---|---|---|---|"]
    for d, c in summary["domain_verdicts"].items():
        L.append(f"| {d} | {c.get('covered', 0)} | {c.get('partial', 0)} | {c.get('gap', 0)} |")
    L += ["", "## مكتبات المحرك الخارجية", "", ", ".join(f"`{k}` ({v})" for k, v in summary["engine_libraries"].items()), "",
          "## أعلى فجوات المحرك (مرشحة لإعادة التنفيذ)", "", "| الوحدة | سطور | دوال | أوامر | المجال | أقرب قدرة | الحكم |", "|---|---|---|---|---|---|---|"]
    for u in gap_rank(units):
        c = u["closest"][0] if u["closest"] else {"id": "—", "score": 0}
        L.append(f"| `{u['path']}` | {u.get('lines', 0)} | {len(u.get('functions', []))} | {len(u.get('cli', []))} | {u['domain']} | {c['id']} ({c['score']}) | {u['verdict']} |")
    L += ["", "## كل وحدات المحرك", "", "| الوحدة | الدور | المجال | الأجزاء | أقرب قدرة | الحكم |", "|---|---|---|---|---|---|"]
    for u in units:
        if u["tree"] == "engine" and u["role"] in {"engine", "demo", "test"} and u["path"].endswith(".py"):
            parts = f"{len(u.get('functions', []))}f/{len(u.get('classes', []))}c/{len(u.get('cli', []))}cli"
            c = u["closest"][0]["id"] if u["closest"] else "—"
            L.append(f"| `{u['path']}` | {u['role']} | {u['domain']} | {parts} | {c} | {u['verdict']} |")
    (out / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--review", type=Path, required=True)
    ap.add_argument("--capabilities", type=Path, default=Path("capabilities.json"))
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    caps = json.loads(a.capabilities.read_text(encoding="utf-8"))["capabilities"]
    units = decompose(a.review, caps); summary = summarize(units)
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "units.json").write_text(json.dumps(units, ensure_ascii=False, indent=0), encoding="utf-8")
    (a.out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    write_md(units, summary, a.out)
    print(json.dumps({k: summary[k] for k in ("files", "code_units", "functions", "classes", "cli_commands", "by_verdict")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
