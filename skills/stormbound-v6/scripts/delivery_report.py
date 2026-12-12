"""Write the Arabic delivery report for a Stormbound film from a manifest.

The report follows the owner's standard (STANDARD_AR.md): result table, repos,
Japanese and world languages, libraries, stages, QA, how to re-run, and future
tools.  A tool is listed as "used" only with evidence: a version string and
the sha256 of an artifact it produced, which is re-hashed here.  Anything
without evidence is moved to "proposed / not used" and reported in `demoted`.

    python3 delivery_report.py MANIFEST.json OUT.md

Manifest keys (all optional except result):
  result: {width, height, fps, frames, duration, shots, audio, method, links:[{label,url}]}
  repos: [{name, url, use}]
  tools: [{name, group: "jp"|"world"|"lib", role, version, artifact}]   # artifact path, relative to manifest
  stages: [{title, body}]
  storyboard: [{from, to, what}]
  qa: [{check, result, ok}]
  rerun: [command, ...]
  proposed: [{name, goal}]
  limits: [text, ...]
"""
import hashlib, json, os, sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def verify_tools(man, base):
    used, demoted = [], []
    for t in man.get("tools", []):
        art = t.get("artifact")
        path = os.path.join(base, art) if art else None
        if t.get("version") and path and os.path.isfile(path):
            t = dict(t, sha256=sha256(path))
            used.append(t)
        else:
            why = "no version" if not t.get("version") else ("no artifact" if not art else "artifact missing")
            demoted.append(dict(t, reason=why))
    return used, demoted


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def build(man, base):
    used, demoted = verify_tools(man, base)
    r = man["result"]
    L = []
    num = iter(range(1, 20))
    L.append(f"# {man.get('title', 'تقرير التسليم')}\n")
    L.append("## 🎬 النتيجة النهائية\n")
    for ln in r.get("links", []):
        L.append(f"* [{ln['label']}]({ln['url']})")
    L.append("")
    rows = [("الدقة", f"{r['width']}×{r['height']}"), ("المدة", f"{r['duration']} ثانية"), ("الإطارات", r["frames"]),
            ("عدد اللقطات", r.get("shots", "—")), ("معدل العرض", f"{r['fps']} FPS"), ("الصوت", r.get("audio", "—")),
            ("أسلوب التحريك", r.get("method", "2.5D"))]
    L.append(table(["المواصفات", "النتيجة"], rows) + "\n")
    if man.get("repos"):
        L.append(f"## {next(num)}. المستودعات المستخدمة\n")
        L.append(table(["المستودع", "الاستخدام الفعلي"], [(f"[{x['name']}]({x['url']})" if x.get("url") else x["name"], x["use"]) for x in man["repos"]]))
        L.append("\nاستخدمت وحدات محددة من هذه المستودعات، مش كل محتواها.\n")
    groups = (("jp", "🇯🇵 الأدوات واللغات اليابانية"), ("world", "🌍 اللغات العالمية"), ("lib", "المكتبات والبرامج"))
    L.append(f"## {next(num)}. اللغات والأدوات (اشتغلت فعلًا)\n")
    for g, title in groups:
        rows = [(t["name"], t.get("version", ""), t["role"], f"`{t['sha256'][:12]}`") for t in used if t.get("group") == g]
        if rows:
            L.append(f"### {title}\n")
            L.append(table(["الأداة", "الإصدار", "وظيفتها", "بصمة ناتجها"], rows) + "\n")
    if man.get("storyboard"):
        L.append(f"## {next(num)}. تقسيم القصة\n")
        L.append(table(["الوقت", "المشهد"], [(f"{s['from']}–{s['to']} ث", s["what"]) for s in man["storyboard"]]) + "\n")
    if man.get("stages"):
        L.append(f"## {next(num)}. خطوات الصناعة\n")
        for i, s in enumerate(man["stages"], 1):
            L.append(f"### المرحلة {i} — {s['title']}\n\n{s['body']}\n")
    if man.get("qa"):
        L.append(f"## {next(num)}. اختبارات الجودة\n")
        L.append(table(["الاختبار", "النتيجة"], [(q["check"], ("✅ " if q.get("ok") else "❌ ") + str(q["result"])) for q in man["qa"]]) + "\n")
    if man.get("rerun"):
        L.append(f"## {next(num)}. إعادة التشغيل\n")
        L.append("```sh\n" + "\n".join(man["rerun"]) + "\n```\n")
    if man.get("limits"):
        L.append(f"## {next(num)}. الحدود (بصراحة)\n")
        L += [f"* {x}" for x in man["limits"]]
        L.append("")
    prop = list(man.get("proposed", [])) + [{"name": d["name"], "goal": f"{d['role']} — ماتعدّش كمستخدم ({d['reason']})"} for d in demoted]
    if prop:
        L.append(f"## {next(num)}. أدوات مقترحة للتطوير (لم تُستخدم في هذا الرندر)\n")
        L.append(table(["الأداة", "التطوير المستهدف"], [(p["name"], p["goal"]) for p in prop]) + "\n")
    return "\n".join(L), used, demoted


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    man_path, out = argv[1], argv[2]
    with open(man_path, encoding="utf-8") as fh:
        man = json.load(fh)
    text, used, demoted = build(man, os.path.dirname(os.path.abspath(man_path)))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(json.dumps({"out": out, "used": [t["name"] for t in used], "demoted": [d["name"] for d in demoted]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
