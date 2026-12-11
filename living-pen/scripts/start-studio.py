#!/usr/bin/env python3
"""Start Living Pen from a checkout or extracted installation kit."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
# Do not compare resolved binary paths: venv binaries may be symlinks to system Python.
if PYTHON.is_file() and Path(sys.prefix).absolute() != VENV.absolute():
    raise SystemExit(subprocess.call([str(PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]]))

sys.path.insert(0,str(ROOT/"engine"))
try:
    from living_pen.studio import main
except ModuleNotFoundError as exc:
    if exc.name in ("numpy","PIL"):
        print("Missing dependencies. Run: python scripts/install-living-pen.py",file=sys.stderr)
        raise SystemExit(2) from exc
    raise
raise SystemExit(main())
