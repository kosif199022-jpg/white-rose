#!/usr/bin/env python3
"""Living Pen — cross-platform installer.

From a clean machine this script:
  1. checks Python 3.10+,
  2. creates an isolated virtual environment (.venv) and installs the
     pinned requirements into it,
  3. installs the Arabic fonts the Pen needs (Amiri-Bold, Noto Naskh
     Arabic, Aref Ruqaa — all SIL OFL 1.1): it tries the official
     sources first and falls back to the bundled copies in fonts/,
  4. fetches the teaching lessons (public repo, shallow clone) into
     lessons/ — skipped with --offline or when git/network is missing,
  5. runs the bundled test suites,
  6. prints a READINESS REPORT (also saved as READINESS.md).

Usage:
    python3 install.py               # full install
    python3 install.py --offline     # bundled files only, no downloads
    python3 install.py --skip-tests  # install, do not run tests
    python3 install.py --skip-lessons
    python3 install.py --system      # install into the current Python
                                     # instead of creating .venv

No secrets, no credentials, no paid services are involved anywhere.
Only these network sources are ever contacted:
  - pypi.org (pip, pinned packages in requirements.txt)
  - raw.githubusercontent.com/google/fonts (OFL fonts)
  - raw.githubusercontent.com/aliftype/amiri (Amiri, fallback source)
  - github.com/kosif199022-jpg/living-pen (public lessons repo, MIT)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
FONT_DIR = ROOT / "fonts-installed"
LESSONS_DIR = ROOT / "lessons"
REPO_URL = "https://github.com/kosif199022-jpg/living-pen.git"

# Official font sources, tried in order; the bundled copies in fonts/
# are the fallback when every download fails.
FONT_SOURCES = {
    "Amiri-Bold.ttf": [
        "https://raw.githubusercontent.com/google/fonts/main/ofl/amiri/Amiri-Bold.ttf",
        "https://raw.githubusercontent.com/aliftype/amiri/master/Amiri-Bold.ttf",
    ],
    "ArefRuqaa-Bold.ttf": [
        "https://raw.githubusercontent.com/google/fonts/main/ofl/arefruqaa/ArefRuqaa%5Bwght%5D.ttf",
    ],
    "NotoNaskhArabic-Bold.ttf": [
        "https://raw.githubusercontent.com/google/fonts/main/ofl/notonaskharabic/NotoNaskhArabic%5Bwght%5D.ttf",
    ],
}
# Bundled fallback file for each downloadable name (same content, OFL).
FONT_FALLBACK = {
    "Amiri-Bold.ttf": "Amiri-Bold.ttf",
    "ArefRuqaa-Bold.ttf": "ArefRuqaa-Bold.ttf",
    "NotoNaskhArabic-Bold.ttf": "NotoNaskhArabic-Bold.ttf",
}
# Extra bundled fonts that have no download step (already in fonts/).
FONT_BUNDLED_EXTRA = ["NotoNaskhArabic-Regular.ttf", "Gulzar-Regular.ttf"]


def log(msg: str) -> None:
    print(f"[install] {msg}", flush=True)


def run(cmd, cwd=None, check=False, capture=False):
    return subprocess.run(cmd, cwd=cwd, check=check,
                          capture_output=capture, text=True)


def check_python() -> bool:
    ok = sys.version_info >= (3, 10)
    log(f"Python {sys.version.split()[0]} at {sys.executable} "
        f"({'OK' if ok else 'TOO OLD — need 3.10+'})")
    if sys.version_info >= (3, 13):
        log("WARNING: Python 3.13+ is NOT covered by the pinned set "
            "(NumPy 1.26.4 has no 3.13 wheel). Expect pip to fail on "
            "numpy; use Python 3.12, or install numpy>=2.0 + latest "
            "opencv-python-headless by hand.")
    return ok


def make_venv() -> Path | None:
    if VENV.exists():
        log(f"venv already exists: {VENV}")
        return venv_python()
    log("creating virtual environment .venv ...")
    res = run([sys.executable, "-m", "venv", str(VENV)])
    if res.returncode != 0:
        log("venv creation failed (python3-venv may be missing). "
            "On Debian/Ubuntu: sudo apt install python3-venv. "
            "Continuing with the system Python.")
        return None
    return venv_python()


def venv_python() -> Path:
    if os.name == "nt":
        return VENV / "Scripts" / "python.exe"
    return VENV / "bin" / "python"


def install_requirements(python: Path) -> bool:
    req = ROOT / "requirements.txt"
    log(f"installing pinned requirements into {python} ...")
    res = run([str(python), "-m", "pip", "install", "--quiet",
               "--disable-pip-version-check", "-r", str(req)])
    if res.returncode != 0:
        log("pip install FAILED. Re-run with output visible:")
        log(f"  {python} -m pip install -r {req}")
        return False
    log("requirements installed.")
    return True


def download(url: str, dest: Path, timeout: int = 30) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "living-pen-installer/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False
            dest.write_bytes(resp.read())
        return dest.stat().st_size > 10_000
    except Exception:
        return False


def font_loads_ok(python: Path, path: Path) -> bool:
    code = ("import sys; from PIL import ImageFont; "
            f"ImageFont.truetype({str(path)!r}, 20); print('ok')")
    res = run([str(python), "-c", code], capture=True)
    return res.returncode == 0


def install_fonts(python: Path, offline: bool) -> dict:
    FONT_DIR.mkdir(exist_ok=True)
    status = {}
    for name, urls in FONT_SOURCES.items():
        dest = FONT_DIR / name
        got = False
        if not offline:
            for url in urls:
                if download(url, dest):
                    log(f"font downloaded: {name} <- {url}")
                    got = True
                    break
        if not got:
            src = ROOT / "fonts" / FONT_FALLBACK[name]
            if src.is_file():
                shutil.copyfile(src, dest)
                log(f"font from bundled fallback: {name}")
                got = True
        status[name] = "installed" if got and font_loads_ok(python, dest) \
            else ("downloaded but FAILED to load" if got else "MISSING")
    for name in FONT_BUNDLED_EXTRA:
        dest = FONT_DIR / name
        src = ROOT / "fonts" / name
        if src.is_file() and not dest.exists():
            shutil.copyfile(src, dest)
        status[name] = "installed" if dest.exists() and font_loads_ok(python, dest) \
            else "MISSING"
    # Best-effort: register with fontconfig on Linux so other tools see them.
    if sys.platform.startswith("linux"):
        user_fonts = Path.home() / ".local" / "share" / "fonts"
        try:
            user_fonts.mkdir(parents=True, exist_ok=True)
            for f in FONT_DIR.glob("*.ttf"):
                shutil.copyfile(f, user_fonts / f.name)
            if shutil.which("fc-cache"):
                run(["fc-cache", "-f", str(user_fonts)])
                log("fonts registered with fontconfig (~/.local/share/fonts).")
        except Exception as exc:  # never fatal
            log(f"fontconfig registration skipped: {exc}")
    return status


def fetch_lessons(offline: bool) -> str:
    if offline:
        return "skipped (--offline)"
    if LESSONS_DIR.exists():
        res = run(["git", "-C", str(LESSONS_DIR), "rev-parse", "--short", "HEAD"],
                  capture=True)
        head = res.stdout.strip() if res.returncode == 0 else "?"
        return f"already present (HEAD {head})"
    if not shutil.which("git"):
        return "MISSING git — install git and re-run, or clone manually: git clone --depth 1 " + REPO_URL + " lessons"
    log("cloning public lessons repo (shallow, --depth 1) ...")
    res = run(["git", "clone", "--depth", "1", REPO_URL, str(LESSONS_DIR)])
    if res.returncode != 0:
        return "FAILED — check network access to github.com, then clone manually"
    head = run(["git", "-C", str(LESSONS_DIR), "rev-parse", "--short", "HEAD"],
               capture=True).stdout.strip()
    count = sum(1 for _ in LESSONS_DIR.rglob("*.md"))
    return f"cloned (HEAD {head}, {count} .md files)"


def run_tests(python: Path) -> dict:
    results = {}
    # 1. Skill tests (74) — the new engine modules.
    res = run([str(python), "-m", "unittest",
               "test_mitch_leeuwe", "test_living_pen_integration"],
              cwd=str(ROOT / "skill"), capture=True)
    tail = (res.stderr or res.stdout).strip().splitlines()[-3:]
    results["skill_tests_74"] = ("PASS" if res.returncode == 0 else "FAIL",
                                 " ".join(tail))
    # 2. Engine scene + V74 tests. test_sample in test_living_pen_v74
    # fails by design (missing sample_salam.png fixture, kept out by
    # owner decision) — one failure there is EXPECTED, not an install
    # failure; anything else failing is real.
    res = run([str(python), "-m", "unittest",
               "test_living_pen_scene", "test_living_pen_v74"],
              cwd=str(ROOT / "engine"), capture=True)
    out = res.stderr or res.stdout
    results["engine_scene_v74"] = ("PASS" if res.returncode == 0 else
                                   ("PASS-with-known-test_sample"
                                    if "test_sample" in out and
                                    out.count("FAIL:") == 1 else "FAIL"),
                                   " ".join(out.strip().splitlines()[-3:]))
    # 3. Numerics selftest (V75 pen-math core).
    res = run([str(python), "-c",
               "import sys; sys.path.insert(0, 'engine'); "
               "from living_pen import numerics; "
               "print(numerics.selftest()['all_ok'])"],
              cwd=str(ROOT), capture=True)
    results["pen_math_selftest"] = ("PASS" if res.stdout.strip() == "True" else "FAIL",
                                    res.stdout.strip() or res.stderr.strip()[-200:])
    # 4. pen CLI smoke test: render one Academy lesson to PNG.
    out_png = ROOT / "examples" / "output" / "install-smoke-lesson-eye.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if out_png.exists():
        out_png.unlink()
    res = run([str(python), "tools/pen.py", "pen", "lesson", "eye", "--step", "1",
               "--out", str(out_png), "--approve-write"],
              cwd=str(ROOT), capture=True)
    try:
        ok = json.loads(res.stdout.strip())["ok"] is True
    except Exception:
        ok = False
    results["pen_cli_smoke"] = ("PASS" if ok and out_png.exists() else "FAIL",
                                res.stdout.strip()[-200:] or res.stderr.strip()[-200:])
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Living Pen installer")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--skip-tests", action="store_true")
    ap.add_argument("--skip-lessons", action="store_true")
    ap.add_argument("--system", action="store_true",
                    help="install into the current Python instead of .venv")
    args = ap.parse_args()

    log("Living Pen installer — starting")
    if not check_python():
        return 2

    python = Path(sys.executable)
    if not args.system:
        venv = make_venv()
        if venv is not None and venv.exists():
            python = venv
        else:
            log("using system Python (no venv).")
    if not install_requirements(python):
        return 3

    fonts = install_fonts(python, args.offline)
    lessons = "skipped (--skip-lessons)" if args.skip_lessons \
        else fetch_lessons(args.offline)
    tests = run_tests(python) if not args.skip_tests else {}

    # Readiness report (tools/readiness.py does the checks and writes
    # READINESS.md; it is re-runnable by the agent at any time).
    env = dict(os.environ)
    env["LP_INSTALL_FONTS"] = json.dumps(fonts)
    env["LP_INSTALL_LESSONS"] = lessons
    env["LP_INSTALL_TESTS"] = json.dumps(tests)
    env["LP_INSTALL_PYTHON"] = str(python)
    res = run([str(python), "tools/readiness.py"], cwd=str(ROOT),
              capture=False, check=False)
    if res.returncode != 0:
        log("readiness.py did not run cleanly — see above.")
    log("done. Read READINESS.md and AGENT_BOOTSTRAP.md next.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
