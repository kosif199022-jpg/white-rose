"""Install the owner-approved external Claude skills listed in skills/external/EXTERNAL_SKILLS.json.

    python tools/install_external_skills.py --list
    python tools/install_external_skills.py --install [--target ~/.claude/skills] [--only unslop,hallmark]

Each repository is cloned at its pinned commit into a temporary folder (git, network), and only the
listed skill folders are copied, with the upstream licence beside them. Nothing from the skills is
executed, nothing is overwritten (an existing folder is skipped), and the White Rose runtime never
imports them. Run it only with the owner's yes for these skills (AGENTS.md).
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parents[1]
MANIFEST = HERE / "skills" / "external" / "EXTERNAL_SKILLS.json"


def load():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def fetch(repo, commit, into):
    subprocess.run(["git", "init", "-q", str(into)], check=True)
    subprocess.run(["git", "-C", str(into), "remote", "add", "origin", f"https://github.com/{repo}"], check=True)
    subprocess.run(["git", "-C", str(into), "fetch", "-q", "--depth", "1", "origin", commit], check=True)
    subprocess.run(["git", "-C", str(into), "checkout", "-q", "FETCH_HEAD"], check=True)


def install(target, only=None):
    target.mkdir(parents=True, exist_ok=True); done, skipped = [], []
    for r in load()["repos"]:
        wanted = [s for s in r["skills"] if not only or s["install_as"] in only]
        if not wanted:
            continue
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "repo"; fetch(r["repo"], r["commit"], src)
            lic = next((src / n for n in ("LICENSE", "LICENSE.md", "LICENSE.txt") if (src / n).exists()), None)
            for s in wanted:
                dst = target / s["install_as"]
                if dst.exists():
                    skipped.append(s["install_as"]); continue
                shutil.copytree(src / s["path"], dst, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__"))
                if s["install_as"] != Path(s["path"]).name:
                    md = dst / "SKILL.md"
                    md.write_text(re.sub(r"(?m)^name:\s*\S+\s*$", "name: " + s["install_as"], md.read_text(encoding="utf-8"), count=1), encoding="utf-8")
                if lic and not (dst / "UPSTREAM-LICENSE").exists() and not (dst / lic.name).exists():
                    shutil.copy(lic, dst / "UPSTREAM-LICENSE")
                done.append(s["install_as"])
    return {"installed": done, "skipped_existing": skipped, "target": str(target)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true"); ap.add_argument("--install", action="store_true")
    ap.add_argument("--target", type=Path, default=Path.home() / ".claude" / "skills")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    if a.install:
        print(json.dumps(install(a.target.expanduser(), set(filter(None, a.only.split(",")))), ensure_ascii=False, indent=1))
    else:
        for r in load()["repos"]:
            print(f"{r['repo']}@{r['commit'][:7]} ({r['license']}): " + ", ".join(s["install_as"] for s in r["skills"]))


if __name__ == "__main__":
    main()
