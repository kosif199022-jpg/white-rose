#!/usr/bin/env python3
"""Build one downloadable White Rose archive for people and AI tools.

Builds an allowlisted archive from one clean, verifiable Git checkout.
Nothing is downloaded or installed.

    python tools/build_release.py [--out DIR] [--check]
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".github/copilot-instructions.md",
            "docs/AI-AGENT-GUIDE.md", "README.md", "requirements.txt", "install.py",
            "start.py", "start_mcp.py", ".mcp.json", ".vscode/mcp.json",
            "gemini-extension.json", "white_rose/__main__.py", "white_rose/core.py")
GENERATED = ("capabilities.json", "RELEASE-MANIFEST.json")
EXTRAS = frozenset((
    "requirements-optional.txt", "requirements/pyxel-3.0.6.lock",
    "runtime_profiles/librosa/linux-cp312.lock",
    "runtime_profiles/nadesiko/package.json",
    "runtime_profiles/nadesiko/package-lock.json",
    "web/capabilities.html", "web/creator-lab.html", "web/intake.html",
    "examples/prompt.json",
    # the journey every agent follows from the GitHub link (docs/JOURNEY.md)
    "docs/JOURNEY.md", "tools/COMPANION_REPOS.json", "tools/install_companions.py",
    "skills/external/EXTERNAL_SKILLS.json", "tools/install_external_skills.py",
    "skills/owner/OWNER_SKILLS.json", "web/sovereign-studio.html",
))
CODE_SUFFIXES = frozenset((
    ".py", ".java", ".ts", ".go", ".sh", ".rs", ".fnl", ".cjs", ".ps",
    ".jq", ".rb", ".c", ".awk", ".mf", ".lua", ".nako3", ".scad",
    ".pl", ".cpp", ".mp", ".tcl",
))


def _git(*args):
    try:
        return subprocess.run(["git", "-C", str(ROOT), *args],
                              capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit("build requires a verifiable Git checkout") from exc


def _clean_commit():
    repo = Path(_git("rev-parse", "--show-toplevel").decode("utf-8").strip())
    if repo.resolve() != ROOT.resolve():
        raise SystemExit("build requires the White Rose Git checkout root")
    commit = _git("rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    if _git("status", "--porcelain", "-z", "--untracked-files=all",
            "--ignore-submodules=none"):
        raise SystemExit("build requires a clean checkout: commit or remove local changes")
    return commit


def _included(name):
    if name in REQUIRED or name in EXTRAS:
        return True
    if name.startswith("knowledge/") and Path(name).suffix in (".jsonl", ".json", ".md"):
        return all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part)
                   for part in name.split("/"))
    return (name.startswith("white_rose/")
            and all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part)
                    for part in name.split("/"))
            and Path(name).suffix in CODE_SUFFIXES)


def _snapshot(commit):
    files, modes = {}, {}
    for record in _git("ls-tree", "-rz", commit).split(b"\0"):
        if not record:
            continue
        header, raw_name = record.split(b"\t", 1)
        name = raw_name.decode("utf-8")
        if not _included(name):
            continue
        mode, kind, blob = header.decode("ascii").split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise SystemExit("non-regular file in runtime allowlist: " + name)
        files[name] = _git("cat-file", "blob", blob)
        modes[name] = int(mode, 8)
    return files, modes


def _generate_index(payloads):
    # Generate from the exact runtime that will be shipped, not from the
    # parent worktree or the older index committed by a parallel branch.
    with TemporaryDirectory(prefix="white-rose-index-") as directory:
        root = Path(directory)
        for name, content in payloads.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-c",
             "import sys; sys.path.insert(0, sys.argv[1]); "
             "from white_rose import agent_index; "
             "sys.stdout.buffer.write(agent_index.render().encode('utf-8'))",
             str(root)],
            cwd=root, check=True, capture_output=True, timeout=120,
        )
        return json.loads(result.stdout)


def _index_bytes(index, bundled):
    for row in index["capabilities"]:
        for key in ("payload_examples", "sample_output"):
            if row.get(key) not in bundled:
                row[key] = None
    return (json.dumps(index, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def build(out_dir):
    commit = _clean_commit()
    payloads, modes = _snapshot(commit)
    missing = set(REQUIRED) - payloads.keys()
    if missing:
        raise SystemExit("missing required files: " + ", ".join(sorted(missing)))
    index = _generate_index(payloads)
    version = index["version"]
    if not isinstance(version, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2}(?:[-+][A-Za-z0-9.-]+)?", version):
        raise SystemExit("invalid committed release version")
    index_text = _index_bytes(index, payloads)
    payloads["capabilities.json"] = index_text
    dirty = False
    manifest = {
        "name": "white-rose",
        "version": version,
        "commit": commit,
        "working_tree_changes": dirty,
        "capabilities": json.loads(index_text)["count"],
        "start_here": ["docs/AI-AGENT-GUIDE.md", "AGENTS.md", "capabilities.json"],
        "not_bundled": {
            "python_packages": "requirements.txt (Pillow is compiled per OS and Python version)",
            "optional_programs": sorted(index["requirements"]["optional_programs"]),
            "optional_python": sorted(index["requirements"]["optional_python"]),
            "left_out": "anything outside the runtime allowlist, including old releases and source records",
        },
        "files": {name: hashlib.sha256(data).hexdigest()
                  for name, data in sorted(payloads.items())},
    }
    payloads["RELEASE-MANIFEST.json"] = (json.dumps(manifest, ensure_ascii=False, indent=1)
                                         + "\n").encode("utf-8")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"White-Rose-{version}.zip"
    timestamp = int(_git("show", "-s", "--format=%ct", commit).strip())
    dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    when = (max(dt.year, 1980), dt.month, dt.day, dt.hour, dt.minute, dt.second // 2 * 2)
    top = "white-rose/"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(payloads):
            info = zipfile.ZipInfo(top + name, date_time=when)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = modes.get(name, 0o100644) << 16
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
        _clean_commit()
        sys.path.insert(0, str(ROOT))
        from white_rose import agent_index

        committed = ROOT / "capabilities.json"
        if not committed.is_file() or committed.read_text(encoding="utf-8") != agent_index.render():
            raise SystemExit("capabilities.json is out of date: run python -m white_rose index --write")
    print(json.dumps(build(a.out), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
