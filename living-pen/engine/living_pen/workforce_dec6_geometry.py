"""Bounded Geometry Central intrinsic triangle layout to Pen polyline proof."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .language_workers import _environment

NAMES = ("Geometry Central",)
TAG = "v1.1.0"
REVISION = "1e8e43d2d50b18c98ea0b4a53ffaf5848dbaaa26"
SOURCE = r'''
#include <complex>
#include <iomanip>
#include <iostream>
#include <geometrycentral/utilities/elementary_geometry.h>
int main() {
    using geometrycentral::Vector2;
    using geometrycentral::layoutTriangleVertex;
    const Vector2 a{20,20}, b{80,20};
    const Vector2 c = layoutTriangleVertex(a,b,std::sqrt(4993.),std::sqrt(4753.));
    const Vector2 d = layoutTriangleVertex(b,a,std::sqrt(1124.),std::sqrt(884.));
    const Vector2 e = layoutTriangleVertex(c,b,std::sqrt(3253.),std::sqrt(936.));
    std::cout << std::setprecision(17) << "[";
    bool comma = false;
    for (auto p : {c,d,e}) {
        if (comma) std::cout << ",";
        std::cout << "[" << p.x << "," << p.y << "]";
        comma = true;
    }
    std::cout << "]\n";
}
'''
# Independent direct Cartesian solution; no calls to the C++ algorithm.
EXPECTED = ((48,83), (52,10), (78,77))
EDGES = ((0,1),(0,2),(0,3),(1,2),(1,3),(1,4),(2,4))


def validate(raw):
    if len(raw) > 256:
        raise ValueError("oversized Geometry Central receipt")
    got = json.loads(raw)
    if not isinstance(got,list) or len(got) != len(EXPECTED):
        raise ValueError("invalid Geometry Central vertex count")
    for pair, expected in zip(got, EXPECTED):
        if (not isinstance(pair,list) or len(pair) != 2 or
            any(type(v) not in (float,int) or not math.isfinite(v)
                or abs(v-e)>1e-9 for v,e in zip(pair,expected))):
            raise ValueError("Geometry Central differs from signed Cartesian oracle")
    vertices = [(20,20), (80,20)] + got
    # Normalize computed coordinates only after validation; quantization removes
    # platform-dependent insignificant IEEE-754 differences at stroke boundaries.
    return [[[round(v/100,10) for v in vertices[i]] for i in edge] for edge in EDGES]


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown fixed Geometry Central worker")
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("trusted Linux dec6-geometry-central profile required")
    source = Path(profiles).resolve()/"dec6-geometry-central"/"source"
    compiler, git = shutil.which("g++"), shutil.which("git")
    if not source.is_dir() or not compiler or not git:
        raise FileNotFoundError("pinned Geometry Central checkout, g++ and git required")
    env = _environment()
    rev = subprocess.run([git,"-C",str(source),"rev-parse","HEAD"], timeout=8,
                         env=env,stdin=subprocess.DEVNULL,capture_output=True)
    if rev.returncode or rev.stdout.strip() != REVISION.encode():
        raise ValueError("Geometry Central checkout differs from pinned upstream revision")
    with tempfile.TemporaryDirectory(prefix="geometry-central-",dir=root) as d:
        w = Path(d)
        # Read only committed sources from the reviewed revision, not local edits.
        import io, tarfile
        a = subprocess.run([git,"-C",str(source),"archive",REVISION,"include/geometrycentral"],
                           timeout=15,env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True)
        with tarfile.open(fileobj=io.BytesIO(a.stdout)) as bundle:
            bundle.extractall(w,filter="data")
        src, executable = w/"fixture.cpp", w/"probe"
        src.write_text(SOURCE,encoding="ascii")
        opts = dict(env=env,cwd=w,stdin=subprocess.DEVNULL,capture_output=True)
        build = subprocess.run([compiler,"-std=c++17","-O2","-I",str(w/"include"),
                                str(src),"-o",str(executable)],timeout=40,**opts)
        if build.returncode:
            raise ValueError("Geometry Central compile failed: " +
                             build.stderr.decode(errors="replace")[-400:])
        result = subprocess.run([str(executable)],timeout=8,**opts)
        if result.returncode:
            raise ValueError("native Geometry Central fixture failed")
        paths = validate(result.stdout)
        version = subprocess.run([compiler,"-dumpfullversion"],timeout=3,**opts,check=True)
        evidence = dict(executed=name,version=TAG.removeprefix("v"),upstream_tag=TAG,
                        revision=REVISION,backend="native-cpp-geometry-central-intrinsic-layout",
                        triangles=3,edges=len(paths),native=True,fallback=False,
                        compiler_version=version.stdout.decode("ascii").strip(),
                        geometry_sha256=hashlib.sha256(result.stdout).hexdigest())
    return paths,evidence
