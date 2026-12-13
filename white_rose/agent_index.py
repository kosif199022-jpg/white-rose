"""Machine-readable tool index for AI agents.

Built from the live registry in ``core`` only: no network, no installs,
no file writes unless the caller asks for one.
"""
import importlib.util
import inspect
import re
import shutil
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parent.parent
INDEX_FILE = "capabilities.json"
SCHEMA = "white-rose.capabilities/1"

# External programs some capabilities call when present. Never bundled or
# installed by White Rose; each is checked only by the task that needs it.
OPTIONAL_PROGRAMS = {
    "ffmpeg": "video/audio encode, mux and render",
    "ffprobe": "media inspection for exports",
    "blender": "3D and cinema renders",
    "node": "JavaScript workers and web smoke tests",
    "manim": "math animation scenes",
    "openscad": "CAD stencil and orbit renders",
    "magick": "ImageMagick finishing passes",
    "dot": "Graphviz diagrams",
    "inkscape": "SVG to raster export",
    "gs": "PostScript engraving (gswin64c on Windows)",
    "go": "Go language layer",
    "rustc": "Rust language layer",
    "ruby": "Ruby language layer",
    "java": "Java language layer",
    "perl": "Perl language layer",
    "tclsh": "Tcl language layer",
    "lua": "Lua/Fennel language layer",
    "jq": "jq language layer",
    "gcc": "C language layer",
    "g++": "C++ language layer",
    "bash": "Bash language layer",
    "awk": "AWK language layer",
    "mf": "METAFONT language layer",
    "mpost": "MetaPost language layer",
    "lua5.4": "Fennel language layer (with the pinned Fennel profile)",
}
OPTIONAL_PYTHON = {
    "playwright": "optional approved local HTML capture; existing Chromium browser required",
    "numpy": "dua_track, foil_sweep, creative_seven (requirements-optional.txt)",
    "pyxel": "pixel drawing (requirements/pyxel-3.0.6.lock)",
    "librosa": "audio features (runtime_profiles/librosa)",
}


def version():
    """Release label from the README title, or "unknown" outside a checkout."""
    try:
        first = (ROOT / "README.md").read_text(encoding="utf-8").splitlines()[0]
    except (OSError, IndexError):
        return "unknown"
    m = re.search(r"(\d+\.\d+(?:\.\d+)*)", first)
    return m.group(1) if m else "unknown"


def _modules():
    owner = {}
    for module in core._MODULES:
        for name in module.HANDLERS:
            owner[name] = module.__name__.rsplit(".", 1)[-1]
    return owner


def _existing(relative):
    return relative if (ROOT / relative).is_file() else None


def describe(capability):
    if not isinstance(capability, str) or capability not in core.HANDLERS:
        raise ValueError("unknown capability; list them with white_rose_capabilities")
    purpose, inputs = core.INFO[capability]
    module = _modules()[capability]
    return {
        "id": capability,
        "group": capability.split(".", 1)[0],
        "module": "white_rose." + module,
        "purpose": purpose,
        "inputs": inputs,
        "doc": inspect.getdoc(core.HANDLERS[capability]),
        "status": "implemented_unverified",
        "external_calls": False,
        "payload_examples": _existing(f"tests/test_{module}.py"),
        "sample_output": _existing(f"examples/{module}_demo.json"),
        "run": {
            "cli": f"python -m white_rose run {capability} payload.json",
            "mcp": {"tool": "white_rose_run",
                    "arguments": {"capability": capability, "payload": {}}},
        },
    }


def build():
    from .mcp_stdio import TOOLS  # late import: mcp_stdio imports this module

    caps = []
    for k in core.INFO:
        entry = describe(k)
        del entry["run"]
        caps.append(entry)
    groups = {}
    for c in caps:
        groups[c["group"]] = groups.get(c["group"], 0) + 1
    return {
        "schema": SCHEMA,
        "name": "white-rose",
        "version": version(),
        "count": len(caps),
        "groups": dict(sorted(groups.items())),
        "rules": "AGENTS.md",
        "agent_guide": "docs/AI-AGENT-GUIDE.md",
        "requirements": {
            "python": ">=3.10",
            "python_packages": "requirements.txt",
            "optional_python_packages": "requirements-optional.txt",
            "optional_programs": OPTIONAL_PROGRAMS,
            "optional_python": OPTIONAL_PYTHON,
        },
        "entry_points": {
            "check": "python install.py",
            "first_creative_run": "python start.py",
            "list": "python -m white_rose capabilities",
            "describe": "python -m white_rose describe <capability>",
            "plan": "python -m white_rose plan \"<goal>\"",
            "run": "python -m white_rose run <capability> <payload.json>",
            "doctor": "python -m white_rose doctor",
            "index": "python -m white_rose index --write",
            "mcp_run_arguments": {"capability": "<id>", "payload": {"...": "fields named in inputs"}},
            "mcp_stdio": {"command": "python", "args": ["start_mcp.py"],
                          "tools": [t["name"] for t in TOOLS]},
        },
        "capabilities": caps,
    }


def render(index=None):
    import json

    return json.dumps(build() if index is None else index,
                      ensure_ascii=False, indent=1, sort_keys=False) + "\n"


def doctor():
    return {
        "optional_programs": {k: shutil.which(k) is not None for k in OPTIONAL_PROGRAMS},
        "optional_python": {k: importlib.util.find_spec(k) is not None for k in OPTIONAL_PYTHON},
    }
