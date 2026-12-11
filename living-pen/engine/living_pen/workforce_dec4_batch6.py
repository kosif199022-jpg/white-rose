"""Batch 6 native proofs: C#, AnimCJK, Shan Shui and PyMO feed real geometry to the pen.

Every route runs the original engine or upstream file against a fixed input,
checks the result with an independent oracle, and returns pen strokes.
Nothing here downloads, installs or executes user-supplied code.
"""

from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

from .language_workers import _environment

NAMES = ("C#", "AnimCJK", "Shan Shui", "Pymo")
POINTS = 33

# --- pinned upstream inputs (profile files are checked byte-for-byte) -------
ANIMCJK_COMMIT = "5bcfadee2ecdea8f87bea22fef6985017b116191"
ANIMCJK_FILE = ("animcjk-native/27704.svg", "0669a25227770193b98e10145983883e007f41973fbbd46eeea6e2bfead3816e")
SHANSHUI_COMMIT = "9f754d2b2e73495db7883d4d4055a7b0903b0454"
SHANSHUI_FILE = ("shanshui-native/index.html", "858792db2659e7d4c6604606d4ff2175f137f07061f8af51644f06ab0788215f")
SHANSHUI_SEED = "1729"
PYMO_COMMIT = "ba24f5f8d8911173f41e2ea1a367fa7955a6da9f"
PYMO_FILES = {
    "pymo-native/src/pymo/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "pymo-native/src/pymo/data.py": "333f8c61cd4dc69cb6a45efdac36cd635e133c13478175087ad567fdfad07971",
    "pymo-native/src/pymo/parsers.py": "7525d956d9489231a79cf2bbda869cc33c3a51bcaf422166c9e3a2281bd7e788",
    "pymo-native/src/pymo/preprocessing.py": "72411db2b194ae66d069c8c6c2b2a04c99e97e5a79687df3e85041f2b139bc76",
    "pymo-native/src/pymo/rotation_tools.py": "90f2661de697f74d0a07ef1d5c83881b8372482cc50c358f4cf0439291299ccf",
    "pymo-native/src/demos/data/AV_8Walk_Meredith_HVHA_Rep1.bvh": "f81412d16adb128b3ab0bf9c12dc5d847f89490bd2974b87d2c0ca604ee484a4",
}


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _pinned(profiles, rel, expected, limit=40_000_000):
    if profiles is None:
        raise FileNotFoundError("trusted --extension-profiles directory required")
    root = Path(profiles).resolve()
    path = (root / rel).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise FileNotFoundError(f"pinned profile file missing: {rel}")
    if path.stat().st_size > limit:
        raise ValueError(f"unexpected profile file size: {rel}")
    data = path.read_bytes()
    if expected and _sha(data) != expected:
        raise ValueError(f"unrecognized profile file (SHA-256 mismatch): {rel}")
    return path, data


def _dedupe(points):
    out = []
    for p in points:
        if not out or (abs(out[-1][0] - p[0]) > 1e-9 or abs(out[-1][1] - p[1]) > 1e-9):
            out.append(p)
    return out


def _normalise(strokes, lo=0.08, hi=0.92, flip_y=False):
    xs = [x for s in strokes for x, _ in s]
    ys = [y for s in strokes for _, y in s]
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    if not span > 0:
        raise ValueError("degenerate native geometry")
    scale = (hi - lo) / span
    ox = lo + ((hi - lo) - (max(xs) - min(xs)) * scale) / 2
    oy = lo + ((hi - lo) - (max(ys) - min(ys)) * scale) / 2
    out = []
    for s in strokes:
        pts = []
        for x, y in s:
            ny = (y - min(ys)) * scale + oy
            pts.append([round((x - min(xs)) * scale + ox, 6), round(1 - ny if flip_y else ny, 6)])
        pts = _dedupe(pts)
        if len(pts) >= 2:
            out.append(pts)
    return out


# --- C#: real Microsoft C# compiler, integer cubic Bezier leaf --------------
CS_MARKER = "LIVING-PEN-CSHARP-1"
CS_CURVES = ((1200, 7600, 2800, 1800, 7200, 1800, 8800, 7600),
             (1200, 7600, 3000, 9400, 7000, 9400, 8800, 7600))
CS_SOURCE = """using System;
class LivingPenLeaf {
  static void Main() {
    Console.WriteLine("LIVING-PEN-CSHARP-1");
    long[][] curves = {
      new long[] {1200,7600, 2800,1800, 7200,1800, 8800,7600},
      new long[] {1200,7600, 3000,9400, 7000,9400, 8800,7600}};
    foreach (long[] c in curves) {
      for (long i = 0; i <= 32; i++) {
        long u = 32 - i;
        long[] w = {u*u*u, 3*u*u*i, 3*u*i*i, i*i*i};
        long x = 0, y = 0;
        for (int k = 0; k < 4; k++) { x += w[k]*c[2*k]; y += w[k]*c[2*k+1]; }
        Console.WriteLine("P " + ((2*x + 32768) / 65536) + " " + ((2*y + 32768) / 65536));
      }
      Console.WriteLine("END");
    }
  }
}
"""


def _casteljau(ctrl, t):
    pts = [(Fraction(ctrl[2 * k]), Fraction(ctrl[2 * k + 1])) for k in range(4)]
    while len(pts) > 1:
        pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(pts, pts[1:])]
    return tuple(math.floor(v + Fraction(1, 2)) for v in pts[0])


def validate_csharp(raw):
    return validate_leaf(raw, CS_MARKER, "C#")


def validate_leaf(raw, marker, label):
    """Two 33-point integer Bezier curves, exact against the Fraction oracle."""
    if len(raw) > 8192:
        raise ValueError(f"oversized native {label} result")
    text = raw.decode("utf-8").splitlines()
    if text.count(marker) != 1 or text.count("END") != 2:
        raise ValueError(f"missing native {label} result markers")
    body = text[text.index(marker) + 1:]
    strokes, current = [], []
    for row in body:
        if row == "END":
            strokes.append(current)
            current = []
            continue
        m = re.fullmatch(r"P ([0-9]{3,5}) ([0-9]{3,5})", row)
        if not m:
            raise ValueError(f"invalid native {label} point")
        current.append(tuple(map(int, m.groups())))
    if [len(s) for s in strokes] != [POINTS, POINTS]:
        raise ValueError(f"unexpected native {label} point count")
    for ctrl, got in zip(CS_CURVES, strokes):
        oracle = [_casteljau(ctrl, Fraction(i, POINTS - 1)) for i in range(POINTS)]
        if got != oracle:
            raise ValueError(f"native {label} geometry differs from exact De Casteljau oracle")
    return [[[x / 10000, y / 10000] for x, y in s] for s in strokes]


def _csc():
    if os.name != "nt":
        raise FileNotFoundError("the bundled Windows .NET Framework C# compiler is required")
    windir = Path(os.environ.get("WINDIR", r"C:\Windows"))
    csc = windir / "Microsoft.NET" / "Framework64" / "v4.0.30319" / "csc.exe"
    if not csc.is_file():
        raise FileNotFoundError("csc.exe from .NET Framework 4.x not found")
    return csc


def csharp(root):
    csc = _csc()
    with tempfile.TemporaryDirectory(prefix="csharp-", dir=root) as tmp:
        work = Path(tmp)
        (work / "leaf.cs").write_text(CS_SOURCE, encoding="ascii")
        base = dict(cwd=work, capture_output=True, stdin=subprocess.DEVNULL, timeout=60, env=_environment())
        build = subprocess.run([str(csc), "/optimize+", "/out:leaf.exe", "leaf.cs"], **base)
        banner = build.stdout.decode("utf-8", "replace").splitlines()
        if build.returncode or not banner or "Visual C# Compiler" not in banner[0]:
            raise ValueError("C# compiler failed on the fixed source")
        exe = work / "leaf.exe"
        if not exe.is_file() or not 1024 <= exe.stat().st_size <= 65536:
            raise ValueError("invalid compiled C# assembly")
        run = subprocess.run([str(exe)], **base)
        if run.returncode:
            raise ValueError("native C# execution failed")
        strokes = validate_csharp(run.stdout)
        return strokes, dict(executed="C#", version=banner[0].strip()[:120],
                             backend="csc.exe (.NET Framework 4.x) compiled assembly", native=True,
                             fallback=False, points=sum(map(len, strokes)),
                             assembly_sha256=_sha(exe.read_bytes()), geometry_sha256=_sha(run.stdout))


# --- Chromium helper (Playwright, local files only, network blocked) --------
def _chromium():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise FileNotFoundError("Playwright with a local Chromium is required") from exc
    return sync_playwright


def _local_only(route):
    if route.request.url.startswith("file:"):
        route.continue_()
    else:
        route.abort()


# --- AnimCJK: upstream stroke-order SVG, its own CSS animation in Chromium --
SVG_NS = "{http://www.w3.org/2000/svg}"


def animcjk_strokes(data):
    root = ET.fromstring(data)
    rows = []
    for el in root.iter(SVG_NS + "path"):
        if "clip-path" not in el.attrib:
            continue
        m = re.fullmatch(r"--d:(\d+)s;", el.attrib.get("style", ""))
        d = el.attrib.get("d", "")
        if not m or not re.fullmatch(r"M\d+ \d+(L\d+ \d+)+", d):
            raise ValueError("unexpected AnimCJK median path")
        pts = [(int(x), int(y)) for x, y in re.findall(r"[ML](\d+) (\d+)", d)]
        if not all(0 <= v <= 1024 for p in pts for v in p):
            raise ValueError("AnimCJK median outside its 1024 viewBox")
        rows.append((int(m.group(1)), pts))
    order = [r[0] for r in rows]
    if len(rows) != 5 or order != sorted(order) or len(set(order)) != 5:
        raise ValueError("AnimCJK 永 must expose five ordered strokes")
    return [pts for _, pts in rows]


def _dark(img, x, y):
    px = img.getpixel((x, y))
    return sum(px[:3]) < 200


def animcjk(root, profiles):
    path, data = _pinned(profiles, *ANIMCJK_FILE, limit=64_000)
    strokes = animcjk_strokes(data)
    sync_playwright = _chromium()
    from io import BytesIO
    from PIL import Image
    size = 512
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport=dict(width=size, height=size))
            page.route("**/*", _local_only)
            page.goto(path.as_uri())
            page.wait_for_timeout(300)
            early = Image.open(BytesIO(page.screenshot())).convert("RGB")
            page.wait_for_timeout(6500)
            late = Image.open(BytesIO(page.screenshot())).convert("RGB")
            version = browser.version
        finally:
            browser.close()
    # Before the first stroke's delay nothing is inked; after the last one every
    # median midpoint is covered by the upstream black animated stroke.
    early_dark = sum(1 for x in range(0, size, 4) for y in range(0, size, 4) if _dark(early, x, y))
    hits = total = 0
    for s in strokes:
        for (ax, ay), (bx, by) in zip(s, s[1:]):
            total += 1
            hits += _dark(late, int((ax + bx) / 2 * size / 1024), int((ay + by) / 2 * size / 1024))
    if early_dark > 20 or total == 0 or hits < total:
        raise ValueError("native AnimCJK animation did not ink the median strokes in order")
    pen = _normalise([[list(p) for p in s] for s in strokes])
    return pen, dict(executed="AnimCJK", version=f"AnimCJK@{ANIMCJK_COMMIT[:12]} (svgsJa/27704 永) in Chromium {version}",
                     backend="upstream SVG + CSS stroke animation in headless Chromium", native=True,
                     fallback=False, source_commit=ANIMCJK_COMMIT, strokes=len(pen),
                     stroke_delays_s=[1, 2, 3, 4, 5], median_hits=f"{hits}/{total}",
                     source_sha256=ANIMCJK_FILE[1], late_frame_sha256=_sha(late.tobytes()))


# --- Shan Shui: upstream generator, fixed seed, two identical runs ----------
def _polylines(svg):
    out = []
    for attr in re.findall(r'<polyline points="([^"]*)"', svg):
        pts = [(float(a), float(b)) for a, b in re.findall(r"(-?[0-9.]+),(-?[0-9.]+)", attr)]
        if len(pts) >= 2:
            out.append(pts)
    return out


def shanshui(root, profiles):
    path, _ = _pinned(profiles, *SHANSHUI_FILE, limit=400_000)
    sync_playwright = _chromium()
    url = path.as_uri() + "?seed=" + SHANSHUI_SEED
    svgs = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            for _ in range(2):
                page = browser.new_page(viewport=dict(width=1200, height=600))
                page.route("**/*", _local_only)
                page.goto(url)
                page.wait_for_timeout(1500)
                svgs.append(page.evaluate("() => { const s = document.querySelector('svg'); return s ? s.outerHTML : '' }"))
                page.close()
            version = browser.version
        finally:
            browser.close()
    if not svgs[0] or len(svgs[0]) > 60_000_000:
        raise ValueError("Shan Shui produced no bounded SVG")
    if svgs[0] != svgs[1]:
        raise ValueError("Shan Shui output is not deterministic for a fixed seed")
    lines = _polylines(svgs[0])
    if len(lines) < 1000:
        raise ValueError("Shan Shui produced too few native polylines")
    # Fixed crop of the generated landscape; keep the longest native lines.
    x0, x1, y0, y1 = 1500.0, 2000.0, 60.0, 560.0
    inside = [l for l in lines if all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in l) and len(l) >= 4]
    if len(inside) < 24:
        raise ValueError("Shan Shui crop holds too few native polylines")
    # Even, order-preserving sample of the generator's own drawing order.
    step = max(1, len(inside) // 240)
    chosen = [l[::max(1, len(l) // 64)] for l in inside[::step][:240]]
    pen = _normalise([[list(p) for p in l] for l in chosen])
    return pen, dict(executed="Shan Shui", version=f"shan-shui-inf@{SHANSHUI_COMMIT[:12]} seed={SHANSHUI_SEED} in Chromium {version}",
                     backend="upstream generator in headless Chromium, network blocked", native=True,
                     fallback=False, source_commit=SHANSHUI_COMMIT, native_polylines=len(lines),
                     crop_polylines=len(inside), strokes=len(pen), source_sha256=SHANSHUI_FILE[1],
                     svg_sha256=_sha(svgs[0].encode("utf-8")))


# --- PyMO: upstream BVH parser + forward kinematics -------------------------
PYMO_SCRIPT = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from pymo.parsers import BVHParser
from pymo.preprocessing import MocapParameterizer
d = BVHParser().parse(sys.argv[2])
pos = MocapParameterizer('position').fit_transform([d])[0].values
chains = [['Hips', 'Spine', 'Head'], ['Hips', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'],
          ['Hips', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase'],
          ['Spine', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand'],
          ['Spine', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']]
frames = list(range(0, len(pos), len(pos) // 6))[:6]
out = [[[float(pos[j + '_Zposition'].iloc[f]), float(pos[j + '_Yposition'].iloc[f])] for j in c]
       for f in frames for c in chains]
fa, h = 'RightForeArm', 'RightHand'
bone = [sum((float(pos[h + a].iloc[i]) - float(pos[fa + a].iloc[i])) ** 2
            for a in ('_Xposition', '_Yposition', '_Zposition')) ** .5 for i in range(len(pos))]
off = sum(v * v for v in d.skeleton[h]['offsets']) ** .5
print(json.dumps(dict(frames=len(pos), framerate=d.framerate, tracks=out,
                      bone_min=min(bone), bone_max=max(bone), bone_offset=off)))
"""


def pymo(root, profiles):
    if profiles is None:
        raise FileNotFoundError("trusted --extension-profiles directory required")
    for rel, expected in PYMO_FILES.items():
        _pinned(profiles, rel, expected)
    commit = Path(profiles).resolve() / "pymo-native" / "source-commit.txt"
    if not commit.is_file() or commit.read_text(encoding="ascii").strip() != PYMO_COMMIT:
        raise FileNotFoundError("PyMO profile source pin unavailable")
    src = Path(profiles).resolve() / "pymo-native" / "src"
    bvh = src / "demos" / "data" / "AV_8Walk_Meredith_HVHA_Rep1.bvh"
    proc = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", PYMO_SCRIPT, str(src), str(bvh)],
                          cwd=root, capture_output=True, stdin=subprocess.DEVNULL, timeout=180, env=_environment())
    if proc.returncode:
        raise ValueError("PyMO failed: " + proc.stderr.decode("utf-8", "replace")[-160:])
    res = json.loads(proc.stdout.decode("utf-8").strip().splitlines()[-1])
    if res["frames"] != 1064:
        raise ValueError("unexpected PyMO frame count")
    # Independent check: forward kinematics keeps a rigid bone length equal to its BVH offset.
    if not (abs(res["bone_max"] - res["bone_offset"]) < 1e-6 and abs(res["bone_min"] - res["bone_offset"]) < 1e-6):
        raise ValueError("PyMO forward kinematics changed a rigid bone length")
    if len(res["tracks"]) != 30:
        raise ValueError("expected six poses of five skeleton chains")
    pen = _normalise(res["tracks"], flip_y=True)
    import pandas, numpy
    return pen, dict(executed="Pymo", version=f"PyMO@{PYMO_COMMIT[:12]} (pandas {pandas.__version__}, numpy {numpy.__version__})",
                     backend="upstream BVHParser + MocapParameterizer('position')", native=True, fallback=False,
                     source_commit=PYMO_COMMIT, frames=res["frames"], framerate=res["framerate"],
                     strokes=len(pen), bone_length=round(res["bone_offset"], 6),
                     geometry_sha256=_sha(json.dumps(res["tracks"], separators=(",", ":")).encode()))


def strokes(name, root, profiles):
    """Return (list of pen strokes in 0..1, evidence) from the native route."""
    if name == "C#":
        return csharp(root)
    if name == "AnimCJK":
        return animcjk(root, profiles)
    if name == "Shan Shui":
        return shanshui(root, profiles)
    if name == "Pymo":
        return pymo(root, profiles)
    raise ValueError("unknown batch-6 probe")
