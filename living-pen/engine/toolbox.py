"""PC toolbox inventory for the Living Pen engine.

Re-implements the *idea* of ``toolbox_v33`` from
kosif199022-jpg/golden-dragon-alloy-private (``red-rose/``; no LICENSE
file declared in that repo) as original, from-scratch code. No code is
copied from the source repository; the item list, the detection rules and
the wording here are our own, chosen for the Linux host the Pen runs on
and for the tools the Pen's own first-run bootstrap needs.

The Pen stays able to run without any of these tools. This module only
finds them and says what each is for, so an agent (or the bootstrap)
picks a real installed tool instead of guessing. Nothing here runs a
tool, installs anything or touches the network: detection is
``shutil.which`` for programs, ``importlib.util.find_spec`` for Python
libraries, directory checks for repos, and a glob of the usual font
directories for fonts.

    summary()                    everything, with ready / missing
    summary(domain='montage')    one domain
    summary(find='words')        search by Arabic or English words
    summary(missing=True)        only what is not installed
    fonts()                      font files found on this machine

Run:  PYTHONPATH=engine python3 engine/toolbox.py
Output: inventory counts per domain and a PASS/FAIL check list.
"""
from __future__ import annotations

import glob
import importlib.util
import shutil
import sys
from pathlib import Path

HOME = Path.home()
WORKSPACE = HOME / "workspace"

# (id, kind, domain, name to detect, licence, Arabic purpose,
#  English purpose, how to use)
# kind: 'program' (on PATH), 'pylib' (importable), 'repo' (directory).
_ITEMS = [
    # ---- montage / video
    ("ffmpeg", "program", "montage", "ffmpeg", "LGPL/GPL",
     "قص ودمج وترميز وفلاتر الفيديو والصوت",
     "cut, join, encode and filter video and audio", "ffmpeg -i in.mp4 ..."),
    ("ffprobe", "program", "montage", "ffprobe", "LGPL/GPL",
     "قياس المدة والمقاس والفريمات والصوت",
     "measure duration, size, frames and audio",
     "ffprobe -v error -show_entries ..."),
    ("blender", "program", "montage", "blender", "GPL",
     "تصميم ورندر 3D في الخلفية", "3D design and headless render",
     "blender -b -P script.py"),
    ("node", "program", "montage", "node", "MIT",
     "تشغيل أدوات الفيديو المبنية على جافاسكربت",
     "run JavaScript-based video tooling", "node script.js"),
    ("yt-dlp", "program", "montage", "yt-dlp", "Unlicense",
     "تنزيل فيديو مرجع من لينك (بملكية أو ترخيص فقط)",
     "download a reference video from a link (owned/licensed only)",
     "yt-dlp URL"),
    ("scenedetect", "program", "montage", "scenedetect", "BSD-3",
     "كشف القطعات بين اللقطات", "detect cuts between shots",
     "scenedetect -i in.mp4 detect-adaptive list-scenes"),
    ("mediainfo", "program", "montage", "mediainfo", "BSD-2",
     "تفاصيل ملف الميديا", "media file details", "mediainfo file"),
    ("exiftool", "program", "montage", "exiftool", "GPL/Artistic",
     "قراءة ومسح بيانات الملف (metadata)", "read or strip metadata",
     "exiftool file"),
    ("magick", "program", "image", "magick", "Apache-2",
     "تحويل ومعالجة الصور من سطر الأوامر",
     "convert and process images from the command line",
     "magick in.png -resize 50% out.png"),
    ("inkscape", "program", "image", "inkscape", "GPL",
     "رسم متجهي وتحويل SVG", "vector drawing and SVG conversion",
     "inkscape in.svg -o out.png"),
    ("sox", "program", "audio", "sox", "LGPL/GPL",
     "معالجة الصوت من سطر الأوامر", "command-line audio processing",
     "sox in.wav out.wav trim 0 5"),
    ("git", "program", "utility", "git", "GPL",
     "إدارة نسخ الكود والمستودعات", "version control for code",
     "git status"),
    ("7z", "program", "utility", "7z", "LGPL",
     "ضغط وفك الملفات", "archive and extract files", "7z x file.7z"),
    ("curl", "program", "utility", "curl", "MIT",
     "جلب ملف من رابط", "fetch a file from a URL", "curl -L -o out URL"),
    ("aria2c", "program", "utility", "aria2c", "GPL",
     "تنزيل سريع بأكثر من اتصال", "fast multi-connection download",
     "aria2c -x 8 URL"),
    # ---- python libraries
    ("numpy", "pylib", "image", "numpy", "BSD-3",
     "حسابات رقمية ومصفوفات", "numeric arrays and maths", "import numpy"),
    ("pillow", "pylib", "image", "PIL", "HPND",
     "قراءة وكتابة الصور", "read and write images",
     "from PIL import Image"),
    ("opencv", "pylib", "image", "cv2", "Apache-2",
     "تحليل الصورة والحركة والتتبع",
     "image, motion and tracking analysis", "import cv2"),
    ("librosa", "pylib", "audio", "librosa", "ISC",
     "تحليل الصوت والإيقاع", "audio and beat analysis", "import librosa"),
    ("scipy", "pylib", "audio", "scipy", "BSD-3",
     "معالجة إشارات ودوال علمية", "signal processing and numerics",
     "import scipy"),
    ("matplotlib", "pylib", "thinking", "matplotlib", "PSF-based",
     "رسم مخططات وبيانات", "plot charts and data",
     "import matplotlib.pyplot"),
    ("moviepy", "pylib", "montage", "moviepy", "MIT",
     "مونتاج بالبايثون", "video editing in Python", "import moviepy"),
    ("pyav", "pylib", "montage", "av", "BSD-3",
     "قراءة وكتابة الفريمات مباشرة", "direct frame read/write",
     "import av"),
    # ---- repos on this machine (the Pen's own trees)
    ("living-pen-build", "repo", "thinking", "living-pen-build", "owner",
     "شجرة بناء القلم الحي", "the Living Pen build tree",
     "workspace/living-pen-build"),
    ("red-rose-skill", "repo", "thinking", "red-rose", "owner",
     "مهارة الوردة الحمراء المعتمدة", "the adopted Red Rose skill",
     "workspace/custom-skills/red-rose"),
    ("living-pen-skill", "repo", "thinking", "living-pen", "owner",
     "مهارة القلم الحي", "the Living Pen skill",
     "workspace/custom-skills/living-pen"),
]

_DOMAINS = ("montage", "audio", "image", "thinking", "utility")

_FONT_DIRS = (
    HOME / ".fonts",
    HOME / ".local" / "share" / "fonts",
    Path("/usr/share/fonts"),
    Path("/usr/local/share/fonts"),
)


def _locate(kind: str, detect: str) -> str | None:
    """Where the item lives, or None when it is not installed."""
    if kind == "program":
        return shutil.which(detect)
    if kind == "pylib":
        spec = importlib.util.find_spec(detect)
        if spec is None or spec.origin is None:
            return None
        return spec.origin
    if kind == "repo":
        candidate = WORKSPACE / detect
        if candidate.is_dir():
            return str(candidate)
        # Some repos live one level deeper (custom-skills/*).
        nested = WORKSPACE / "custom-skills" / detect
        return str(nested) if nested.is_dir() else None
    raise ValueError(f"unknown kind {kind!r}")


def _matches(item: dict, find: str | None) -> bool:
    if not find:
        return True
    needle = find.strip().lower()
    haystack = " ".join([item["id"], item["name"], item["purpose_ar"],
                         item["purpose_en"], item["use"]]).lower()
    return needle in haystack


def items(domain: str | None = None, find: str | None = None,
          missing: bool = False) -> list[dict]:
    """One record per toolbox item, with a ``found`` flag and a path."""
    if domain is not None and domain not in _DOMAINS:
        raise ValueError(f"domain must be one of {', '.join(_DOMAINS)}")
    out = []
    for ident, kind, dom, detect, licence, ar, en, use in _ITEMS:
        if domain is not None and dom != domain:
            continue
        path = _locate(kind, detect)
        record = {"id": ident, "kind": kind, "domain": dom, "name": detect,
                  "licence": licence, "purpose_ar": ar, "purpose_en": en,
                  "use": use, "found": path is not None,
                  "path": path}
        if not _matches(record, find):
            continue
        if missing and record["found"]:
            continue
        out.append(record)
    return out


def summary(domain: str | None = None, find: str | None = None,
            missing: bool = False) -> dict:
    """Inventory roll-up: totals plus the item records."""
    found_items = items(domain, find, missing)
    ready = sum(1 for it in found_items if it["found"])
    return {"ok": True, "count": len(found_items), "ready": ready,
            "missing": len(found_items) - ready, "items": found_items}


def fonts() -> list[str]:
    """Font files found in the usual per-user and system font folders."""
    found = set()
    for base in _FONT_DIRS:
        if not base.is_dir():
            continue
        for ext in ("*.ttf", "*.otf", "*.ttc"):
            for path in glob.glob(str(base / "**" / ext), recursive=True):
                found.add(path)
    return sorted(found)


def _demo() -> int:
    checks = []
    all_items = items()
    checks.append(("inventory is non-empty", len(all_items) >= 20))
    checks.append(("every item has id/kind/domain/licence/purpose",
                   all(isinstance(it["id"], str) and it["kind"] in
                       ("program", "pylib", "repo") and it["domain"] in
                       _DOMAINS and it["licence"] and it["purpose_en"]
                       for it in all_items)))
    whole = summary()
    checks.append(("summary counts add up",
                   whole["count"] == whole["ready"] + whole["missing"]
                   and whole["count"] == len(all_items)))
    montage = summary(domain="montage")
    checks.append(("domain filter only returns that domain",
                   all(it["domain"] == "montage" for it in montage["items"])
                   and montage["count"] > 0))
    missing_only = summary(missing=True)
    checks.append(("missing filter only returns absent tools",
                   all(not it["found"] for it in missing_only["items"])))
    found_ffmpeg = summary(find="ffmpeg")
    checks.append(("find matches by name",
                   any(it["id"] == "ffmpeg" for it in found_ffmpeg["items"])))
    checks.append(("python itself is found (sanity)",
                   any(it["id"] == "numpy" or it["found"]
                       for it in all_items) and
                   shutil.which("python3") is not None))
    try:
        summary(domain="nope")
        checks.append(("summary rejects an unknown domain", False))
    except ValueError:
        checks.append(("summary rejects an unknown domain", True))
    font_list = fonts()
    checks.append(("fonts() returns a sorted list",
                   font_list == sorted(font_list)))
    failed = 0
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
        failed += 0 if ok else 1
    print(f"toolbox demo: {len(checks) - failed}/{len(checks)} checks passed; "
          f"{whole['ready']}/{whole['count']} tools present; "
          f"{len(font_list)} font files found")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(_demo())
