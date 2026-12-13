"""Bounded native Geogram 2D Delaunay proof for Living Pen."""
import hashlib
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from .language_workers import _environment

NAMES = ("Geogram",)
TAG = "v1.9.10"
REVISION = "c8529bb00838186938ab31d96008a59b6a892dee"
VERSION = "1.10.0"  # The tagged source reports this runtime version.
POINTS = ((14,51),(29,18),(72,17),(85,45),(73,79),(39,86),
          (28,55),(47,31),(64,47),(57,66),(45,51))
SOURCE = r'''
#include <geogram/basic/common.h>
#include <geogram/basic/environment.h>
#include <geogram/delaunay/delaunay.h>
#include <iostream>
int main() {
    GEO::initialize(GEO::GEOGRAM_INSTALL_NONE);
    GEO::Delaunay_var d = GEO::Delaunay::create(2, "BDEL2d");
    if (!d) return 1;
    constexpr double data[] = {14,51,29,18,72,17,85,45,73,79,39,86,
                               28,55,47,31,64,47,57,66,45,51};
    d->set_vertices(sizeof(data)/sizeof(data[0])/2, data);
    std::cout << "[\"" << GEO::Environment::instance()->get_value("version") << "\",[";
    for (GEO::index_t i=0; i<d->nb_cells(); ++i) {
        if (i) std::cout << ",";
        std::cout << "[" << d->cell_vertex(i,0) << ","
                 << d->cell_vertex(i,1) << "," << d->cell_vertex(i,2) << "]";
    }
    std::cout << "]]\n";
}
'''


def _incircle(a,b,c,d):
    ax,ay = a[0]-d[0],a[1]-d[1]
    bx,by = b[0]-d[0],b[1]-d[1]
    cx,cy = c[0]-d[0],c[1]-d[1]
    return ((ax*ax+ay*ay)*(bx*cy-by*cx) - (bx*bx+by*by)*(ax*cy-ay*cx)
            + (cx*cx+cy*cy)*(ax*by-ay*bx))


def _oracle():
    """Brute-force exact integer circumcircle test independent of Geogram."""
    cells = set()
    for i,j,k in combinations(range(len(POINTS)), 3):
        a,b,c = POINTS[i],POINTS[j],POINTS[k]
        turn = (b[0]-a[0])*(c[1]-a[1]) - (a[1]-b[1])*(a[0]-c[0])
        others = [_incircle(a,b,c,v) for n,v in enumerate(POINTS) if n not in (i,j,k)]
        if not turn or not all(others):
            raise RuntimeError("fixed Geogram fixture cannot have degenerate circles")
        if all(d*turn < 0 for d in others):
            cells.add((i,j,k))
    return cells


def validate(raw):
    """Accept only the complete triangulation and return its unique edge strokes."""
    if len(raw)>4096:
        raise ValueError("oversized Geogram receipt")
    r = json.loads(raw)
    if (not isinstance(r,list) or len(r)!=2 or r[0]!=VERSION
            or not isinstance(r[1],list) or len(r[1])!=14):
        raise ValueError("unexpected Geogram version or cell count")
    cells = set()
    for cell in r[1]:
        if (not isinstance(cell,list) or len(cell)!=3 or
            any(type(i) is not int or not 0<=i<len(POINTS) for i in cell)
            or len(set(cell))!=3):
            raise ValueError("invalid Geogram cell")
        cells.add(tuple(sorted(cell)))
    if cells != _oracle():
        raise ValueError("native Geogram triangulation differs from the fixed oracle")
    edges = sorted({edge for c in cells for edge in combinations(c, 2)})
    return [[[p/100 for p in POINTS[i]] for i in edge] for edge in edges]


def geometry(name, root, profiles):
    """Run a fixed native Geogram triangulation and expose its pen strokes."""
    if name not in NAMES:
        raise ValueError("unknown fixed Geogram connection")
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("trusted Linux dec5-geogram profile required")
    profile = Path(profiles).resolve() / "dec5-geogram"
    checkout = profile / "source"
    headers = checkout / "src" / "lib"
    lib = profile / "build" / "lib" / "libgeogram.so.1.10.0"
    if not (headers / "geogram" / "delaunay" / "delaunay.h").is_file() or not lib.is_file():
        raise FileNotFoundError("optional built Geogram profile unavailable")
    compiler, git = shutil.which("g++"), shutil.which("git")
    if not (compiler and git):
        raise FileNotFoundError("g++ and git are required")
    env = _environment()
    rev = subprocess.run([git, "-C", str(checkout), "rev-parse", "HEAD"],
                          env=env, capture_output=True, timeout=5)
    if rev.returncode or rev.stdout.strip().decode("ascii")!=REVISION:
        raise ValueError("Geogram checkout differs from the pinned revision")
    changed = subprocess.run([git, "-C", str(checkout), "diff", "--quiet", "HEAD", "--", "src/lib/geogram"],
                              env=env, capture_output=True, timeout=8)
    if changed.returncode:
        raise ValueError("Geogram checkout differs from approved sources")
    with tempfile.TemporaryDirectory(prefix="geogram-", dir=root) as d:
        w = Path(d)
        source, runner = w/"proof.cpp", w/"proof"
        source.write_text(SOURCE, encoding="ascii")
        opts = dict(env=env, cwd=w, stdin=subprocess.DEVNULL, capture_output=True)
        build = subprocess.run([compiler,"-std=c++17","-O2","-I",str(headers),
                                str(source),str(lib),"-Wl,-rpath,"+str(lib.parent),
                                "-o",str(runner)], timeout=45, **opts)
        if build.returncode:
            raise ValueError("Geogram compile failed: "+build.stderr.decode(errors="replace")[-350:])
        r = subprocess.run([str(runner)], timeout=10, **opts)
        if r.returncode:
            raise ValueError("native Geogram geometry worker failed")
    paths = validate(r.stdout)
    return paths, dict(executed=name,version=VERSION,upstream_tag=TAG,revision=REVISION,
                       backend="native-cpp-geogram-delaunay-2d",triangles=14,edges=len(paths),
                       native=True,fallback=False,runtime_sha256=hashlib.sha256(lib.read_bytes()).hexdigest(),
                       geometry_sha256=hashlib.sha256(r.stdout).hexdigest())
