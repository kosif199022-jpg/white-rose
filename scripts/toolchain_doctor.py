#!/usr/bin/env python3
"""Probe local tools for real and adjudicate via tools.toolchain_doctor.

Local commands are executed with --version (bounded). Skills are checked
as folders when WHITE_ROSE_SKILLS_DIR points at the installed skills dir.
Laptop/GitHub/Drive states come from --observations JSON (verified by the
operator through SSH/connectors); this script never invents them.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from white_rose import owner_pack  # noqa: E402

LOCAL = {"ffmpeg": ["ffmpeg", "-version"], "ffprobe": ["ffprobe", "-version"],
         "python": [sys.executable, "--version"], "node": ["node", "--version"],
         "ruby": ["ruby", "--version"], "blender": ["blender", "--version"],
         "krita": ["krita", "--version"], "inkscape": ["inkscape", "--version"],
         "obs": ["obs", "--version"]}
SKILL_DIRS = {"maharat_al_dua": "maharat-al-dua", "el_ragel_wel_sit": "el-ragel-wel-sit",
              "motion_graphic": "motion-graphic", "living_pen": "living-pen",
              "red_rose": "red-rose", "whiteboard": "whiteboard-animation-prompt"}


def probe_local():
    obs = {}
    for tid, cmd in LOCAL.items():
        if not shutil.which(cmd[0]):
            obs[tid] = {"state": "missing", "detail": "not on PATH here"}
            continue
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            first = (r.stdout or r.stderr).strip().splitlines()[0][:120]
            obs[tid] = {"state": "verified", "detail": first}
        except Exception as e:  # noqa: BLE001
            obs[tid] = {"state": "missing", "detail": str(e)[:120]}
    skills = os.environ.get("WHITE_ROSE_SKILLS_DIR", "")
    for tid, folder in SKILL_DIRS.items():
        if skills and (Path(skills) / folder / "SKILL.md").exists():
            obs[tid] = {"state": "verified", "detail": folder + "/SKILL.md present"}
    mm = Path(__file__).resolve().parent.parent / "skills/motion-mesh-director/SKILL.md"
    if mm.exists():
        obs["motion_mesh_director"] = {"state": "verified", "detail": "SKILL.md in repo"}
    return obs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--observations", help="JSON file with extra verified states")
    a = ap.parse_args()
    obs = probe_local()
    if a.observations:
        obs.update(json.loads(Path(a.observations).read_text(encoding="utf-8")))
    print(json.dumps(owner_pack.toolchain_doctor({"observations": obs}),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
