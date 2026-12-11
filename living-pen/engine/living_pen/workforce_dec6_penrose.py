"""Fixed Penrose Domain/Substance/Style optimization to editable Living Pen strokes."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment

NAMES = ("Penrose",)
VERSION = "3.3.1"
PACKAGE_URL = "https://registry.npmjs.org/@penrose/core/-/core-3.3.1.tgz"
TARBALL_INTEGRITY = (
    "sha512-QofvV/91aZg10nMMIR05asWkFLlDTmn+As5yo4DIpG4/eQDbeZZmJeAu/"
    "vC9hvjyOG8eomq0JXL5596KGAw+qQ=="
)
MARKER = "living-pen-penrose-1"

# Uses Penrose's headless compiler (no equations or DOM) and real constraint
# optimizer. The bridge only reads the subsequently evaluated shape geometry.
RUNNER = r"""
import {pathToFileURL} from "node:url";
const {compileTrio,optimize,isOptimized,showError} =
  await import(pathToFileURL(process.argv[1]).href);
const domain = `type Ring
predicate Left(Ring a)
predicate Right(Ring a)
predicate Twin(Ring a, Ring b)`;
const substance = `Ring A, B
Left(A)
Right(B)
Twin(A, B)`;
const style = `canvas {
  width = 256
  height = 256
}
forall Ring a {
  shape a.ring = Circle { r: 35 }
}
forall Ring a where Left(a) {
  ensure a.ring.center[0] == -62
  ensure a.ring.center[1] == 18
}
forall Ring b where Right(b) {
  ensure b.ring.center[0] == 62
  ensure b.ring.center[1] == -18
}
forall Ring a; Ring b where Twin(a, b) {
  shape a.link = Line {
    start: a.ring.center
    end: b.ring.center
  }
}`;
const parsed = await compileTrio({domain,substance,style,variation:"living-pen-dec6"});
if (parsed.isErr()) throw Error(showError(parsed.error));
const before = parsed.value.computeShapes(parsed.value.varyingValues)
  .filter(s=>s.shapeType==="Circle").map(s=>[s.name.contents,s.center.contents]);
const solved = optimize(parsed.value);
if (solved.isErr()) throw Error(showError(solved.error));
const after = solved.value.computeShapes(solved.value.varyingValues).map(s=>{
  if(s.shapeType==="Circle") return [s.name.contents,s.center.contents,s.r.contents];
  if(s.shapeType==="Line") return [s.name.contents,s.start.contents,s.end.contents];
  throw Error("unexpected Penrose shape");
});
console.log(JSON.stringify({marker:"living-pen-penrose-1", node:process.versions.node,
                            converged:isOptimized(solved.value),before,after}));
"""


def _bounded_vector(value, length=2):
    if not isinstance(value, list) or len(value) != length:
        raise ValueError("unexpected Penrose vector dimensions")
    if any(type(n) not in (int, float) or not math.isfinite(n) or abs(n) > 128
           for n in value):
        raise ValueError("invalid Penrose coordinate")
    return value


def _named(rows, count):
    if not isinstance(rows, list) or len(rows) != count or any(
        not isinstance(row, list) or not row or not isinstance(row[0], str)
        for row in rows
    ):
        raise ValueError("unexpected Penrose shape list")
    return {row[0]: row[1:] for row in rows}


def validate(raw):
    if not raw or len(raw) > 8192:
        raise ValueError("invalid Penrose output size")
    doc = json.loads(raw)
    if not isinstance(doc, dict) or doc.get("marker") != MARKER or doc.get("converged") is not True:
        raise ValueError("Penrose did not report successful optimization")
    before, after = _named(doc.get("before"), 2), _named(doc.get("after"), 3)
    a, b, link = ('`A`.ring', '`B`.ring', '`A`.link')
    if set(before) != {a, b} or set(after) != {a, b, link}:
        raise ValueError("Penrose shape topology differs from oracle")
    for name, target in [(a, (-62, 18)), (b, (62, -18))]:
        if len(before[name]) != 1 or len(after[name]) != 2:
            raise ValueError("unexpected Penrose circle properties")
        initial = _bounded_vector(before[name][0])
        center = _bounded_vector(after[name][0])
        radius = after[name][1]
        if math.dist(initial, target) < 1 or math.dist(center, target) > 0.001 or radius != 35:
            raise ValueError("Penrose layout differs from independent geometry oracle")
    centers = [after[a][0], after[b][0]]
    if len(after[link]) != 2 or any(
        math.dist(_bounded_vector(endpoint), center) > 0.001
        for endpoint, center in zip(after[link], centers)
    ):
        raise ValueError("Penrose link does not connect its two circles")
    def pen(x, y):
        return [round((128 + x) / 256, 8), round((128 - y) / 256, 8)]
    strokes = [[pen(*p) for p in after[link]]]
    for (cx, cy), radius in [after[a], after[b]]:
        circle = [pen(cx + radius * math.cos(math.tau * i / 64),
                      cy + radius * math.sin(math.tau * i / 64)) for i in range(64)]
        strokes.append(circle + [circle[0]])
    return strokes


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown Penrose probe")
    if profiles is None:
        raise FileNotFoundError("requires optional trusted dec6-penrose npm profile")
    # The explicitly trusted runtime root may assemble independently pinned profiles via symlinks.
    profile = (Path(profiles) / "dec6-penrose").resolve()
    package = (profile / "node_modules/@penrose/core").resolve()
    lock_path = (profile / "package-lock.json").resolve()
    entry = (package / "dist/index.js").resolve()
    manifest = (package / "package.json").resolve()
    if not all(p.is_relative_to(profile) and p.is_file() for p in (entry, manifest, lock_path)):
        raise FileNotFoundError("install @penrose/core in dec6-penrose under --extension-profiles")
    if lock_path.stat().st_size > 1_000_000 or manifest.stat().st_size > 65_536:
        raise ValueError("unexpected Penrose metadata size")
    lock_bytes = lock_path.read_bytes()
    lock = json.loads(lock_bytes)["packages"]["node_modules/@penrose/core"]
    info = json.loads(manifest.read_bytes())
    if ((info.get("name"), info.get("version")) != ("@penrose/core", VERSION) or
        (lock.get("version"), lock.get("resolved"), lock.get("integrity")) !=
            (VERSION, PACKAGE_URL, TARBALL_INTEGRITY)):
        raise ValueError("Penrose profile does not match trusted package pin")
    node = shutil.which("node")
    if not node:
        raise FileNotFoundError("node not found")
    proc = subprocess.run(
        [str(Path(node).resolve()), "--input-type=module", "--eval", RUNNER, str(entry)],
        cwd=root, env=_environment(), timeout=25, stdin=subprocess.DEVNULL, capture_output=True,
    )
    if proc.returncode:
        raise ValueError("Penrose headless compile or optimization failed")
    strokes = validate(proc.stdout)
    return strokes, dict(
        executed=name, version=f"@penrose/core {VERSION}", native=True,
        fallback=False, backend="Penrose Domain/Substance/Style compiler + constraint optimizer",
        points=sum(map(len, strokes)), source_url=PACKAGE_URL,
        source_integrity=TARBALL_INTEGRITY, node_version=json.loads(proc.stdout).get("node"),
        lock_sha256=hashlib.sha256(lock_bytes).hexdigest(),
        geometry_sha256=hashlib.sha256(proc.stdout).hexdigest(),
    )
