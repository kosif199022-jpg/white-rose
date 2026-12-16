"""Install the companion repositories White Rose uses as tools (tools/COMPANION_REPOS.json).

    python tools/install_companions.py --list
    python tools/install_companions.py --install                 # tier "start" (run this at start-up)
    python tools/install_companions.py --install --tier all
    python tools/install_companions.py --install --only kosif-tool [--dir ~/white-rose-companions]

Each repository is fetched shallow at its pinned commit into <dir>/<name>. An existing
folder is never overwritten: if it is already at the pin it is reported ok, otherwise it is
left alone and reported. Nothing in the companions is run here. Private repositories need
the user's own GitHub access.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "COMPANION_REPOS.json"


def load() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def target_dir(arg: str | None, data: dict) -> Path:
    return Path(arg or data.get("default_dir", "~/white-rose-companions")).expanduser()


def head_of(path: Path) -> str | None:
    if not (path / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def status(repo: dict, base: Path) -> str:
    path = base / repo["name"]
    if not path.exists():
        return "missing"
    head = head_of(path)
    if head == repo["commit"]:
        return "ok"
    return "other_version" if head else "not_a_clone"


def install_one(repo: dict, base: Path) -> str:
    st = status(repo, base)
    if st != "missing":
        return st
    path = base / repo["name"]
    path.mkdir(parents=True)
    url = f"https://github.com/{repo['repo']}.git"
    steps = [["git", "init", "-q"], ["git", "remote", "add", "origin", url],
             ["git", "fetch", "-q", "--depth", "1", "origin", repo["commit"]],
             ["git", "checkout", "-q", "FETCH_HEAD"]]
    for cmd in steps:
        r = subprocess.run(cmd, cwd=path, capture_output=True, text=True)
        if r.returncode != 0:
            return "failed: " + (r.stderr.strip().splitlines() or ["?"])[-1][:200]
    return "installed" if head_of(path) == repo["commit"] else "failed: wrong commit"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--tier", default="start", choices=["start", "on_demand", "all"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--dir")
    a = ap.parse_args(argv)
    data = load()
    base = target_dir(a.dir, data)
    repos = [r for r in data["repos"] if (a.only and r["name"] in a.only)
             or (not a.only and (a.tier == "all" or r["tier"] == a.tier))]
    if a.only and len(repos) != len(set(a.only)):
        known = {r["name"] for r in data["repos"]}
        ap.error("unknown companion: " + ", ".join(sorted(set(a.only) - known)))
    if a.list or not a.install:
        for r in data["repos"]:
            print(f"{r['name']:30} {r['tier']:10} {r['size_mb']:>5} MB  {status(r, base):14} {r['title']}")
        print(f"\ndir: {base}")
        return 0
    bad = 0
    for r in repos:
        res = install_one(r, base)
        bad += res.startswith("failed")
        print(f"{r['name']:30} {res}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
