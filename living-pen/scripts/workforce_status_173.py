"""Merge workforce-verify runs into one 173-row status CSV.

  python scripts/workforce_status_173.py OUT.csv RUN_DIR [RUN_DIR ...]

Each RUN_DIR is a workforce-verify output (verification.json). A later run wins
over an earlier one for the same row when it verified the row. The Linux
follow-up result (ba7b80f, 75 rows) is not re-run here: only the probes that
existed at ba7b80f (LINUX_75) carry that reference, marked as reported.
"""
import csv
import json
from pathlib import Path
import sys

LINUX_REF = "linux@ba7b80f (reported in docs/WORKFORCE_VERIFICATION.md; not re-run here)"
# Exactly the 76 probes registered in the workforce_proof of ba7b80f, minus HSP
# (Windows-only profile): the 75 the follow-up branch reports as verified on Linux.
# Extracted with workforce_proof.inventory() from a ba7b80f checkout; probes added
# later are never attributed to that run.
LINUX_75 = frozenset((
    'OCaml',
    'METAFONT',
    'MetaPost',
    'Asymptote',
    'Typst',
    'CeTZ',
    'CFDG',
    'Logo',
    'Nadesiko',
    'Tonyu',
    'OpenHSP',
    'Wenyan',
    'Python',
    'Ruby',
    'mruby',
    'JavaScript',
    'TypeScript',
    'C',
    'C++',
    'Rust',
    'Go',
    'Zig',
    'D',
    'Nim',
    'Java',
    'Kotlin',
    'Lua',
    'Haxe',
    'Fennel',
    'Janet',
    'MoonScript',
    'Vala',
    'Forth',
    'Raku',
    'CoffeeScript',
    'LiveScript',
    'Scala',
    'Julia',
    'Racket',
    'Clojure',
    'J',
    'Uiua',
    'Taichi',
    'Halide',
    'Futhark',
    'GLSL',
    'HLSL',
    'WGSL',
    'Slang',
    'OSL',
    'Pyxel',
    'Skia',
    'Processing',
    'LÖVE',
    'resvg',
    'FFmpeg',
    'p5.js',
    'Paper.js',
    'Rough.js',
    'Perfect Freehand',
    'Atrament',
    'libmypaint',
    'Anti-Grain Geometry',
    'LineDraw',
    'FishDraw',
    'Blender',
    'Grease Pencil',
    'Godot',
    'GDScript',
    'Spiro',
    'CGAL',
    'OpenCascade',
    'Dr.Jit',
    'NVIDIA Warp',
    'Bullet',
))
assert len(LINUX_75) == 75
# Named blockers found on the Windows machine (2026-12-04).
KNOWN = {"Dolittle": "local runtime-profiles/dolittle-3.31.zip is not a valid zip (SHA-256 45604591...b662); no adapter"}


def main(out, *runs):
    rows = {}
    order = []
    for run in runs:
        data = json.loads((Path(run) / "verification.json").read_text(encoding="utf-8"))
        for e in data["entries"]:
            if e["name"] not in rows:
                order.append(e["name"])
                rows[e["name"]] = dict(e)
                continue
            if e["verification"].startswith("verified") or rows[e["name"]]["verification"] in ("not_selected", "probe_available"):
                keep = rows[e["name"]]
                rows[e["name"]] = dict(e)
                if not e["verification"].startswith("verified") and keep.get("reason") and not e.get("reason"):
                    rows[e["name"]]["reason"] = keep["reason"]
    assert len(order) == 173, len(order)
    fields = ("name", "group", "status_ar", "status", "windows_today", "windows_version",
              "windows_artifact", "windows_artifact_sha256", "linux_followup", "reason")
    counts = {}
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for name in order:
            e = rows[name]
            v = e["verification"]
            win_ok = v.startswith("verified")
            linux = "verified" if name in LINUX_75 else ""
            if e["proposed_job"] == "research methods":
                status, ar = "research_reference", "مرجع بحثي"
            elif win_ok or linux:
                status, ar = "working_now", "شغّال حاليًا"
            elif name == "HSP":
                status, ar = "old_proof", "إثبات قديم"
            else:
                status, ar = "needs_runtime_or_adapter", "محتاج اعتماد أو محوّل"
            counts[status] = counts.get(status, 0) + 1
            reason = "" if win_ok else (KNOWN.get(name) or e.get("reason") or
                     ("no validated adapter yet" if v == "not_qualified" else ""))
            w.writerow([name, e["proposed_job"], ar, status, v if v != "not_qualified" else "",
                        str(e.get("version") or "")[:120], e.get("artifact", "") if win_ok else "",
                        e.get("artifact_sha256", "") if win_ok else "", LINUX_REF if linux else "", reason[:220]])
    print(json.dumps(counts))


if __name__ == "__main__":
    main(*sys.argv[1:])
