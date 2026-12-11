#!/usr/bin/env python3
"""Build one downloadable White Rose archive for people and AI tools.

Writes dist/White-Rose-<version>.zip with every tracked file (old binaries in
releases/ are left out), a freshly generated capabilities.json and
RELEASE-MANIFEST.json holding a SHA-256 for each file. The archive is
reproducible: same commit, same bytes. Nothing is downloaded or installed.

    python tools/build_release.py [--out DIR] [--check]
"""
import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from white_rose import agent_index  # noqa: E402

EXCLUDED_DIRS = {".git", "__pycache__", "dist", ".venv", "releases"}
REQUIRED = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md",
            "docs/AI-AGENT-GUIDE.md", "README.md", "requirements.txt", "install.py",
            "start.py", "start_mcp.py", ".mcp.json", ".vscode/mcp.json",
            "gemini-extension.json", "white_rose/__main__.py", "white_rose/core.py")
GENERATED = ("capabilities.json", "RELEASE-MANIFEST.json")
EPOCH_FALLBACK = (2026, 1, 1, 0, 0, 0)


def _git(*args):
    try:
        out = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True,
                             text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout


def source_files():
    """Tracked files when this is a git checkout, else the folder as it is."""
    listed = _git("ls-files", "-z")
    if listed is not None:
        names = [n for n in listed.split("\0") if n]
    else:
        names = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()]
    keep = []
    for name in names:
        parts = name.split("/")
        if set(parts[:-1]) & EXCLUDED_DIRS or parts[0] in EXCLUDED_DIRS:
            continue
        if name.endswith(".pyc") or name in GENERATED:
            continue
        if (ROOT / name).is_file():
            keep.append(name)
    return sorted(keep)


def stamp():
    raw = _git("log", "-1", "--format=%cI")
    if raw:
        d = raw.strip()
        try:
            return (int(d[0:4]), int(d[5:7]), int(d[8:10]),
                    int(d[11:13]), int(d[14:16]), int(d[17:19]) // 2 * 2)
        except ValueError:
            pass
    return EPOCH_FALLBACK


def build(out_dir):
    files = source_files()
    missing = [r for r in REQUIRED if r not in files]
    if missing:
        raise SystemExit("missing required files: " + ", ".join(missing))
    version = agent_index.version()
    index_text = agent_index.render().encode("utf-8")
    payloads = {name: (ROOT / name).read_bytes() for name in files}
    payloads["capabilities.json"] = index_text
    commit = (_git("rev-parse", "HEAD") or "").strip() or None
    dirty = bool((_git("status", "--porcelain", "--untracked-files=no") or "").strip())
    manifest = {
        "name": "white-rose",
        "version": version,
        "commit": commit,
        "working_tree_changes": dirty,
        "capabilities": json.loads(index_text)["count"],
        "start_here": ["docs/AI-AGENT-GUIDE.md", "AGENTS.md", "capabilities.json"],
        "not_bundled": {
            "python_packages": "requirements.txt (Pillow is compiled per OS and Python version)",
            "optional_programs": sorted(agent_index.OPTIONAL_PROGRAMS),
            "optional_python": sorted(agent_index.OPTIONAL_PYTHON),
            "left_out": "releases/ (older build outputs)",
        },
        "files": {name: hashlib.sha256(data).hexdigest()
                  for name, data in sorted(payloads.items())},
    }
    payloads["RELEASE-MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, indent=1)
                                         + "\n").encode("utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"White-Rose-{version}.zip"
    when = stamp()
    top = "white-rose/"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(payloads):
            info = zipfile.ZipInfo(top + name, date_time=when)
            info.compress_type = zipfile.ZIP_DEFLATED
            executable = name.endswith((".py", ".sh")) and (ROOT / name).exists() \
                and (ROOT / name).stat().st_mode & 0o111
            info.external_attr = (0o100755 if executable else 0o100644) << 16
            zf.writestr(info, payloads[name])
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    return {"archive": str(target), "sha256": digest, "files": len(payloads),
            "capabilities": manifest["capabilities"], "version": version,
            "commit": commit, "working_tree_changes": dirty}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--out", type=Path, default=ROOT / "dist")
    p.add_argument("--check", action="store_true",
                   help="also fail when the committed capabilities.json is out of date")
    a = p.parse_args(argv)
    if a.check:
        committed = ROOT / "capabilities.json"
        if not committed.is_file() or committed.read_text(encoding="utf-8") != agent_index.render():
            raise SystemExit("capabilities.json is out of date: run python -m white_rose index --write")
    print(json.dumps(build(a.out), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
