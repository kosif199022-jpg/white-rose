#!/usr/bin/env python3
"""Living Pen — readiness report.

Re-runnable at any time by the agent:
    python3 tools/readiness.py            (uses the install venv if present)
    python3 tools/readiness.py --python .venv/bin/python

Checks: Python version, pinned packages, fonts, ffmpeg/ffprobe/git,
lessons clone, the bundled test suites (only when --with-tests is
given; install.py passes its own test results through the environment
instead, so a plain re-run stays fast), and a pen CLI smoke render.

Prints the report and writes READINESS.md in the program root.
Exit code 0 when the core is ready (Python + deps + fonts + smoke
render all pass); 1 otherwise. A missing lessons clone or a missing
optional tool never fails the core verdict — it is listed under
"missing / manual steps".
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def pkg_version(python, name, import_name=None):
    code = (f"import {import_name or name}; print({import_name or name}.__version__)")
    res = run([str(python), "-c", code])
    return res.stdout.strip() if res.returncode == 0 else None


def font_loads(python, path: Path) -> bool:
    code = (f"from PIL import ImageFont; ImageFont.truetype({str(path)!r}, 20)")
    return run([str(python), "-c", code]).returncode == 0


def tool_version(name, args=("--version",)):
    path = shutil.which(name)
    if not path:
        return None
    res = run([path, *args])
    out = (res.stdout or res.stderr).strip().splitlines()
    return out[0] if out else "present"


def pen_smoke(python) -> tuple[bool, str]:
    out = ROOT / "examples" / "output" / "readiness-smoke-lesson-eye.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    res = run([str(python), "tools/pen.py", "pen", "lesson", "eye",
               "--step", "1", "--out", str(out), "--approve-write"],
              cwd=str(ROOT))
    try:
        ok = json.loads(res.stdout.strip())["ok"] is True
    except Exception:
        ok = False
    # Full last output line, never truncated: the pen CLI prints a JSON
    # line containing the rendered file's path, and slicing it (the old
    # [-160:] cut) hid the path in READINESS.md.
    last_line = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else ""
    return bool(ok and out.exists()), last_line


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--python", default=None)
    ap.add_argument("--with-tests", action="store_true",
                    help="also run the bundled test suites (slow)")
    args = ap.parse_args()

    venv_python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt"
                                     else "bin/python")
    python = Path(args.python) if args.python else (
        venv_python if venv_python.exists() else Path(sys.executable))

    lines = ["# Living Pen — readiness report", ""]
    problems: list[str] = []
    manual: list[str] = []

    py = sys.version.split()[0]
    lines.append(f"- Python: {py} ({python})")
    if sys.version_info < (3, 10):
        problems.append("Python is older than 3.10 — install Python 3.10–3.12.")
    if sys.version_info >= (3, 13):
        manual.append("Python 3.13+: the pinned NumPy 1.26.4 has no 3.13 "
                      "wheel; use Python 3.12 or install numpy>=2.0 by hand.")

    lines.append("")
    lines.append("## Packages (pinned)")
    for name, want in [("numpy", "1.26.4"), ("Pillow", "10.2.0"),
                       ("cv2", "4.9.0")]:
        got = pkg_version(python, name, {"Pillow": "PIL"}.get(name, name))
        mark = "OK" if got == want else ("MISMATCH" if got else "MISSING")
        lines.append(f"- {name}: {got or '-'} (pinned {want}) [{mark}]")
        if not got:
            problems.append(f"{name} is not installed — run install.py.")
        elif got != want:
            manual.append(f"{name} is {got}, pinned {want}; the suites were "
                          "verified on the pinned versions.")

    lines.append("")
    lines.append("## System tools")
    for name in ("ffmpeg", "ffprobe", "git"):
        ver = tool_version(name)
        lines.append(f"- {name}: {ver or 'MISSING'}")
        if not ver:
            manual.append(f"{name} is missing — needed for "
                          + {"ffmpeg": "MP4 export", "ffprobe": "video verification",
                             "git": "fetching lessons"}[name] + ".")

    lines.append("")
    lines.append("## Fonts (OFL 1.1)")
    font_dir = ROOT / "fonts-installed"
    for fname in ("Amiri-Bold.ttf", "NotoNaskhArabic-Bold.ttf",
                  "NotoNaskhArabic-Regular.ttf", "ArefRuqaa-Bold.ttf",
                  "Gulzar-Regular.ttf"):
        path = font_dir / fname
        ok = path.exists() and font_loads(python, path)
        lines.append(f"- {fname}: {'OK' if ok else 'MISSING'} ({path})")
        if not ok:
            problems.append(f"Font {fname} is missing or unloadable — "
                            "re-run install.py (it falls back to fonts/).")

    lines.append("")
    lines.append("## Teaching lessons (public repo)")
    lessons = ROOT / "lessons"
    if lessons.exists():
        head = run(["git", "-C", str(lessons), "rev-parse", "--short", "HEAD"]).stdout.strip()
        count = sum(1 for _ in lessons.rglob("*.md"))
        lines.append(f"- lessons/: cloned, HEAD {head or '?'}, {count} .md files")
    else:
        lines.append("- lessons/: NOT present (clone skipped or failed)")
        manual.append("Clone the lessons: git clone --depth 1 "
                      "https://github.com/kosif199022-jpg/living-pen.git lessons")

    lines.append("")
    lines.append("## Tests")
    env_tests = os.environ.get("LP_INSTALL_TESTS")
    if env_tests:
        for key, (status, detail) in json.loads(env_tests).items():
            lines.append(f"- {key}: {status} — {detail}")
            if status.startswith("FAIL"):
                problems.append(f"Test suite failed: {key} — {detail}")
    elif args.with_tests:
        res = run([str(python), "-m", "unittest",
                   "test_mitch_leeuwe", "test_living_pen_integration"],
                  cwd=str(ROOT / "skill"))
        ok = res.returncode == 0
        lines.append(f"- skill tests (74): {'PASS' if ok else 'FAIL'}")
        if not ok:
            problems.append("Skill test suite failed.")
    else:
        lines.append("- (not run by this check; run `python3 install.py` "
                     "or the unittest commands in AGENT_BOOTSTRAP.md)")

    lines.append("")
    lines.append("## Pen CLI smoke render")
    ok, detail = pen_smoke(python)
    lines.append(f"- `pen lesson eye --step 1`: {'PASS' if ok else 'FAIL'}"
                 + (f" — {detail}" if detail else ""))
    if not ok:
        problems.append("pen CLI smoke render failed — the engine does not run.")

    lines.append("")
    if problems:
        lines.append("## VERDICT: NOT READY")
        lines.append("")
        lines.append("Problems:")
        for p in problems:
            lines.append(f"- {p}")
    else:
        lines.append("## VERDICT: READY")
        lines.append("")
        lines.append("The core works: Python + pinned packages + fonts + "
                     "the pen CLI render. See below for optional gaps.")
    if manual:
        lines.append("")
        lines.append("## Manual steps / optional gaps")
        for m in manual:
            lines.append(f"- {m}")
    lines.append("")
    lines.append("## What this program does NOT include (honest limits)")
    lines.append("- Stage 1 only: deterministic strokes → PNG. Stages 2–7 "
                "(Arabic calligraphy shaping, ink/paper physics, inverse "
                "painting, mesh animation, audio sync) are specifications, "
                "not code.")
    lines.append("- No `rose.py` CLI: that lives in the private Red Rose "
                "repository (golden-dragon-alloy-private). tools/pen.py "
                "covers the same pen subcommands from the bundled engine.")
    lines.append("- No AI video generation (regionally blocked on this "
                "account) and no paid services (Grok/Higgsfield scenes, "
                "Playwright/Chromium) — those need the owner's accounts.")
    lines.append("- Dua reels need the owner's approved footage library "
                "and the reference's own audio; the outro needs the "
                "owner's avatar image. None of those are in this package.")
    lines.append("- The two-character rule still applies to couple work: "
                "only the braided girl (burgundy coat, red boots) and the "
                "curly-haired boy (glasses, maroon scarf, grey coat).")
    text = "\n".join(lines) + "\n"
    (ROOT / "READINESS.md").write_text(text, encoding="utf-8")
    print(text)
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
