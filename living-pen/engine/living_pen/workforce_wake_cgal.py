"""Bounded native CGAL convex-hull probe for the Living Pen workforce."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .language_workers import _environment

NAMES = ("CGAL",)
CGAL_VERSION = "6.0.1"
# The fixture deliberately includes duplicate, interior, and edge points.
# The six expected extreme points (ordered CCW, starting at leftmost) form
# a petal. Every requested point and every accepted output is bounded.
HULL = [(16, 56), (37, 20), (65, 16), (84, 30), (78, 64), (47, 84)]

SOURCE = r'''
#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/convex_hull_2.h>
#include <CGAL/version.h>
#include <iostream>
#include <iterator>
#include <vector>

int main() {
    using K = CGAL::Exact_predicates_inexact_constructions_kernel;
    using P = K::Point_2;
    const std::vector<P> cloud{
        {84,30}, {47,84}, {52,44}, {37,20}, {65,16}, {16,56},
        {65,16}, {78,64}, {51,18}, {62,56}, {59,74}, {51,52}
    };
    std::vector<P> hull;
    CGAL::convex_hull_2(cloud.begin(), cloud.end(), std::back_inserter(hull));
    std::cout << "[\"" << CGAL_VERSION_STR << "\",[";
    for (std::size_t i = 0; i < hull.size(); ++i) {
        if (i != 0) std::cout << ",";
        std::cout << "[" << hull[i].x() << "," << hull[i].y() << "]";
    }
    std::cout << "]]\n";
}
'''


def validate(raw):
    """Verify a native result without depending on its starting vertex."""
    if len(raw) > 4096:
        raise ValueError("oversized CGAL geometry result")
    result = json.loads(raw)
    if not isinstance(result, list) or len(result) != 2:
        raise ValueError("invalid CGAL geometry result")
    version, vertices = result
    if version != CGAL_VERSION:
        raise ValueError("unexpected CGAL version")
    if not isinstance(vertices, list) or len(vertices) != len(HULL) or any(
        not isinstance(pt, list) or len(pt) != 2
        or any(type(v) is not int or not 0 <= v <= 100 for v in pt)
        for pt in vertices
    ):
        raise ValueError("invalid CGAL hull vertices")
    ordered = list(map(tuple, vertices))
    start = min(range(len(ordered)), key=ordered.__getitem__)
    ordered = ordered[start:] + ordered[:start]
    if ordered != HULL:
        raise ValueError("CGAL result differs from the fixed counterclockwise hull")
    return [[x / 100, y / 100] for x, y in ordered + ordered[:1]]


def geometry(name, root, profiles):
    """Compile the fixed fixture with trusted CGAL headers; return pen points."""
    if name not in NAMES:
        raise ValueError("unknown fixed geometry runtime")
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("trusted Linux wake-cgal profile required")
    include = Path(profiles).resolve() / "wake-cgal" / "usr" / "include"
    if not all((include / h).is_file() for h in (
        "CGAL/convex_hull_2.h", "CGAL/version.h", "boost/version.hpp",
    )):
        raise FileNotFoundError("optional CGAL 6.0.1 and Boost header profile unavailable")
    compiler = shutil.which("g++")
    if compiler is None:
        raise FileNotFoundError("g++ not found")
    compiler = str(Path(compiler).resolve())
    with tempfile.TemporaryDirectory(prefix="cgal-", dir=root) as d:
        work = Path(d)
        source, runner = work / "hull.cpp", work / "hull"
        source.write_text(SOURCE, encoding="ascii")
        options = dict(cwd=work, env=_environment(), stdin=subprocess.DEVNULL, capture_output=True)
        # Boost multiprecision backend keeps this header-only probe independent
        # of system GMP/MPFR development and linker paths.
        build = subprocess.run(
            [compiler, "-std=c++17", "-O1", "-DCGAL_DISABLE_GMP",
             "-I", str(include), str(source), "-o", str(runner)],
            timeout=60, **options,
        )
        if build.returncode != 0:
            raise ValueError("CGAL compilation failed: " + build.stderr.decode(errors="replace")[-350:])
        run = subprocess.run([str(runner)], timeout=8, **options)
        if run.returncode != 0:
            raise ValueError("native CGAL geometry worker failed")
    points = validate(run.stdout)
    return points, dict(
        executed=name, version=CGAL_VERSION, backend="native-cpp-convex-hull",
        points=len(points), native=True, fallback=False,
        geometry_sha256=hashlib.sha256(run.stdout).hexdigest(),
    )
