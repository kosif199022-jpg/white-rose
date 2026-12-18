"""`python start.py journey`: run the White Rose journey step by step and keep its files.

    python start.py journey                      # interactive: checks, map, «ماذا تريد؟», proposal, approval
    python start.py journey check                # steps 1-2 only
    python start.py journey map                  # step 3 (writes mind_map.html / .md)
    python start.py journey propose --wish "..." [--duration 30] [--beats beats.json]
    python start.py journey revise --target panel:2 --change "..."
    python start.py journey approve --words "موافق"
    python start.py journey gate [--capability ID]

Files go to out/journey/<id>/ (or --dir). Each version is a new file; nothing is overwritten.
Nothing is installed, downloaded, published or paid for.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import journey

ROOT = Path(__file__).resolve().parent.parent


def _write_new(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as fh:  # never overwrite
        fh.write(text)
    return path


def _latest(d: Path, stem: str) -> tuple[int, dict | None]:
    files = sorted(d.glob(f"{stem}_v*.json"), key=lambda p: int(p.stem.rsplit("_v", 1)[1]))
    if not files:
        return 0, None
    return int(files[-1].stem.rsplit("_v", 1)[1]), json.loads(files[-1].read_text(encoding="utf-8"))


def _save_proposal(d: Path, prop: dict) -> Path:
    v = prop["version"]
    data = {k: val for k, val in prop.items() if k != "html"}
    _write_new(d / f"proposal_v{v}.json", json.dumps(data, ensure_ascii=False, indent=1))
    return _write_new(d / f"proposal_v{v}.html", prop["html"])


def _print_check(chk: dict) -> None:
    print(f"① مطلبات التشغيل و② فحص الجهاز ({chk['platform']}، Python {chk['python']})")
    for kind, label in (("python", "حزم Python"), ("program", "برامج"), ("skill", "مهارات"), ("companion", "أدوات مرافقة")):
        print(f"   {label}: {chk['found'][kind]}/{chk['of'][kind]}")
    for s in chk["owner_skills"]:
        state = "✅" if s["installed"] else "⬜ مش متثبتة"
        gap = f" (ناقص: {', '.join(s['needs_missing'])})" if s["needs_missing"] else ""
        print(f"   مهارة المالك {s['id']}: {state}{gap}")
    if chk["missing_start_companions"]:
        print("   🧰 أدوات مرافقة لازم تتثبت الأول:", ", ".join(chk["missing_start_companions"]))
        print("      " + chk["start_up_install"])
    if chk["missing_required"]:
        print("   ⛔ ناقص ومطلوب:", ", ".join(chk["missing_required"]))
    if chk["missing_recommended"]:
        print("   ⚠️ ناقص ومستحسن:", ", ".join(chk["missing_recommended"]))
    for k, hint in chk["install_hints_need_owner_yes"].items():
        if k in chk["missing_required"] + chk["missing_recommended"]:
            print(f"      {k}: {hint}  (بعد موافقتك)")
    print("   ✅ الجهاز جاهز" if chk["ready"] else "   ⛔ الجهاز مش جاهز: كمّل بعد تثبيت الناقص المطلوب")


def _print_proposal(prop: dict, html_path: Path) -> None:
    print(f"\n⑥ المقترح نسخة {prop['version']}: {prop['mix']['capability_count']} قدرة في {len(prop['plan'])} مراحل")
    for s in prop["plan"]:
        print(f"   {s['stage']}. {s['title']}: {', '.join(s['capabilities'])}")
    print("   الستوريبورد:")
    for p in prop["storyboard"]:
        txt = f" «{p['on_screen_text']}»" if p["on_screen_text"] else ""
        print(f"   [{p['start_s']}–{p['end_s']} ث] {p['panel']}. {p['title']}: {p['visual']} · 🎥 {p['camera']}{txt}")
    rv = prop["self_review"]
    print(f"   ⑦ مراجعتي لنفسي: {rv['score_10']}/10 ({rv['verdict']}) · أضعف نقطة: {rv['weakest_point']}")
    for i in rv["issues"]:
        print(f"      {dict(blocking='⛔', major='⚠️', minor='•')[i['severity']]} {i['issue']} ← {i['fix']}")
    print(f"   الصفحة: {html_path}")
    print("   ردك: موافق / عدّل جزء panel:N أو stage:N / عدّل حاجة تانية")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="start.py journey")
    ap.add_argument("action", nargs="?", default="run",
                    choices=["run", "check", "map", "propose", "revise", "approve", "gate", "review"])
    ap.add_argument("--evidence", type=Path, help="review: JSON {answers, output?, weakest, next_time}")
    ap.add_argument("--dir", type=Path)
    ap.add_argument("--wish")
    ap.add_argument("--duration", type=float, default=30)
    ap.add_argument("--panels", type=int, default=6)
    ap.add_argument("--beats", type=Path)
    ap.add_argument("--title")
    ap.add_argument("--target", default="other")
    ap.add_argument("--change")
    ap.add_argument("--words")
    ap.add_argument("--capability")
    a = ap.parse_args(argv)
    d = a.dir or ROOT / "out" / "journey" / date.today().strftime("%Y%m%d")

    if a.action in ("run", "check"):
        chk = journey.machine_check({})
        _print_check(chk)
        if a.action == "check" or not chk["ready"]:
            return 0 if chk["ready"] else 2
    if a.action in ("run", "map"):
        mm = journey.mind_map({})
        n = len(list(d.glob("mind_map*.html"))) + 1
        html_path = _write_new(d / f"mind_map_{n}.html", mm["html"])
        _write_new(d / f"mind_map_{n}.md", mm["markdown"])
        print(f"\n③ خريطة القدرات: {mm['total']} قدرة في {len(mm['themes'])} فرع")
        for t in mm["themes"]:
            print(f"   {t['icon']} {t['title']} ({t['count']}): {t['blurb']}")
        print(f"   الخريطة كاملة: {html_path}")
        if a.action == "map":
            return 0
    if a.action == "run":
        if a.wish:
            wish = a.wish
        elif sys.stdin.isatty():
            wish = input("\n④ ماذا تريد؟ ").strip()
        else:
            print("\n④ ماذا تريد؟ (شغّلها تاني بـ --wish \"…\")")
            return 0
        a.wish, a.action = wish, "propose"
    if a.action == "propose":
        if not a.wish:
            ap.error("--wish is required")
        payload = {"wish": a.wish, "duration_s": a.duration, "panels": a.panels, "title": a.title,
                   "version": _latest(d, "proposal")[0] + 1}
        if a.beats:
            payload["beats"] = json.loads(a.beats.read_text(encoding="utf-8"))
        prop = journey.proposal(payload)
        _print_proposal(prop, _save_proposal(d, prop))
        if not sys.stdin.isatty():
            return 0
        while True:  # interactive approval loop
            ans = input("\n⑦ ردك: ").strip()
            if journey.re.search(r"^(موافق|أوافق|اوافق|نفذ|نفّذ|yes|approve)", ans, journey.re.I):
                a.words, a.action = ans, "approve"
                break
            target, _, change = ans.partition(" ") if journey.re.match(r"(panel|stage):\d+", ans) else ("other", "", ans)
            prop = journey.revise({"proposal": prop, "target": target, "change": change or ans})
            _print_proposal(prop, _save_proposal(d, prop))
    if a.action == "revise":
        _v, prev = _latest(d, "proposal")
        if not prev or not a.change:
            ap.error("needs an earlier proposal in --dir and --change")
        prop = journey.revise({"proposal": prev, "target": a.target, "change": a.change})
        _print_proposal(prop, _save_proposal(d, prop))
        return 0
    if a.action == "approve":
        v, prev = _latest(d, "proposal")
        if not prev or not a.words:
            ap.error("needs an earlier proposal in --dir and --words")
        appr = journey.approve({"proposal": prev, "owner_words": a.words})
        _write_new(d / f"approval_v{v}.json", json.dumps(appr, ensure_ascii=False, indent=1))
        print(f"\n✅ موافقة على النسخة {v} ({appr['approval_digest'][:12]}…). ⑨ التنفيذ يبدأ بالمراحل بالترتيب، وبعده ⑩ المراجعة النهائية (review).")
        return 0
    if a.action == "gate":
        v, prev = _latest(d, "proposal")
        ap_file = d / f"approval_v{v}.json"
        appr = json.loads(ap_file.read_text(encoding="utf-8")) if ap_file.is_file() else {}
        res = journey.gate({"proposal": prev or {}, "approval": appr, "capability": a.capability})
        print(json.dumps({k: res[k] for k in ("open", "reasons", "next")}, ensure_ascii=False, indent=1))
        return 0 if res["open"] else 3
    if a.action == "review":
        v, prev = _latest(d, "proposal")
        ap_file = d / f"approval_v{v}.json"
        if not prev or not ap_file.is_file() or not a.evidence:
            ap.error("needs an approved proposal in --dir and --evidence")
        ev = json.loads(a.evidence.read_text(encoding="utf-8"))
        res = journey.final_review({"proposal": prev, "approval": json.loads(ap_file.read_text(encoding="utf-8")), **ev})
        n = len(list(d.glob("final_review_*.json"))) + 1
        _write_new(d / f"final_review_{n}.json", json.dumps(res, ensure_ascii=False, indent=1))
        print(f"\n⑩ المراجعة النهائية: {res['score_10']}/10 · {'✅ جاهز للتسليم' if res['deliver'] else '⛔ لسه'}")
        for item in res["open_items"]:
            print("   -", item)
        return 0 if res["deliver"] else 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
