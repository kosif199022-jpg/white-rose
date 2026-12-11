"""Probe upstream Enoki's vectorized CPU maths with fixed pen geometry."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .language_workers import _environment

NAMES = ("Enoki",)
REVISION = "b444b1585bbc602860eb0268bdac97ab066730f3"
HEADER_TREE_SHA256 = "f2e0dca63f688b31d8336050dd87f1779d60ffe977b77b862102eed04ef0ee4e"
SOURCE = r'''
#include <enoki/array.h>
#include <iomanip>
#include <iostream>
#ifndef __SSE4_2__
#error This fixture requires the Enoki SSE4.2 CPU profile.
#endif
int main() {
    using V = enoki::Array<float, 4>;
    constexpr float pi = 3.14159265358979323846f;
    std::cout << "[\"" ENOKI_REVISION "\",[" << std::setprecision(9);
    for (int i = 0; i <= 64; i += 4) {
        V t = (V(float(i), float(i+1), float(i+2), float(i+3))
                  * (2.f*pi/64.f)) + (pi/12.f);
        V r = .30f + .105f * enoki::cos(6.f*t);
        V x = .50f + r * enoki::cos(t);
        V y = .50f + .88f * r * enoki::sin(t);
        for (int j = 0; j < 4 && i+j <= 64; ++j) {
            if (i+j) std::cout << ",";
            std::cout << "[" << x[j] << "," << y[j] << "]";
        }
    }
    std::cout << "]]\n";
}
'''


def validate(raw):
    """Check all native lanes against independent scalar trigonometry."""
    if len(raw) > 8192:
        raise ValueError("oversized Enoki receipt")
    result = json.loads(raw)
    if (not isinstance(result, list) or len(result) != 2 or result[0] != REVISION
            or not isinstance(result[1], list) or len(result[1]) != 65):
        raise ValueError("unexpected Enoki version or sample count")
    points = result[1]
    for i, xy in enumerate(points):
        if (not isinstance(xy, list) or len(xy) != 2 or
                any(type(v) not in (int, float) or not 0 <= v <= 1 for v in xy)):
            raise ValueError("invalid Enoki point")
        t = 2*math.pi*i/64 + math.pi/12
        r = .30 + .105*math.cos(6*t)
        expected = [.50+r*math.cos(t), .50+.88*r*math.sin(t)]
        if math.dist(xy, expected) > .00002:
            raise ValueError("Enoki point differs from the fixed rosette oracle")
    return points


def _include(profiles):
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("trusted Linux dec5-enoki profile required")
    root = Path(profiles).resolve() / "dec5-enoki" / "source" / "include"
    if not (root / "enoki" / "array.h").is_file():
        raise FileNotFoundError("optional Enoki 0.1.0 header profile unavailable")
    headers = sorted((root / "enoki").rglob("*.h"))
    digest = hashlib.sha256()
    if len(headers) != 39:
        raise ValueError("unexpected Enoki header count")
    for path in headers:
        if path.is_symlink() or path.stat().st_size > 1024*1024:
            raise ValueError("unexpected Enoki header type or size")
        digest.update(path.relative_to(root).as_posix().encode("ascii") + b"\0"
                      + hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != HEADER_TREE_SHA256:
        raise ValueError("Enoki headers do not match the approved upstream revision")
    return root


def geometry(name, root, profiles):
    """Compile and run fixed CPU array lanes; hand their samples to Living Pen."""
    if name not in NAMES:
        raise ValueError("unknown fixed Enoki connection")
    include = _include(profiles)
    compiler = shutil.which("g++")
    if not compiler:
        raise FileNotFoundError("g++ not found")
    flags = Path("/proc/cpuinfo").read_text(encoding="ascii", errors="replace").split()
    if "sse4_2" not in flags:
        raise FileNotFoundError("this optional Enoki profile requires SSE4.2")
    with tempfile.TemporaryDirectory(prefix="enoki-", dir=root) as d:
        work = Path(d)
        src, runner = work / "curve.cpp", work / "curve"
        src.write_text(SOURCE, encoding="ascii")
        options = dict(cwd=work, env=_environment(), stdin=subprocess.DEVNULL,
                       capture_output=True)
        build = subprocess.run(
            [str(Path(compiler).resolve()), "-std=c++17", "-O2", "-msse4.2",
             '-DENOKI_REVISION="' + REVISION + '"', "-I", str(include),
             str(src), "-o", str(runner)], timeout=45, **options,
        )
        if build.returncode != 0:
            raise ValueError("Enoki compilation failed: " + build.stderr.decode(errors="replace")[-450:])
        run = subprocess.run([str(runner)], timeout=8, **options)
        if run.returncode != 0:
            raise ValueError("native Enoki geometry probe failed")
    points = validate(run.stdout)
    return [points], dict(executed=name, version="0.1.0", revision=REVISION,
                          backend="enoki-array-float4-sse4.2", points=len(points),
                          native=True, fallback=False,
                          geometry_sha256=hashlib.sha256(run.stdout).hexdigest())
