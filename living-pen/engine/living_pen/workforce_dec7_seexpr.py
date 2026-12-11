"""Run the standalone WDAS SeExpr interpreter on two fixed Living Pen curves."""

import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess

from . import language_workers

NAMES = ("SeExpr",)
REVISION = "6b0fc581bd2284aa5593eb19762795a6847049a7"
CPP = r"""
#include <Expression.h>
#include <iomanip>
#include <iostream>
#include <string>

int main() {
    std::cout << std::setprecision(12);
    for (int stroke = 0; stroke < 2; ++stroke) {
        for (int i = 0; i <= 32; ++i) {
            const auto t = std::to_string(i) + "/32";
            const auto s = std::to_string(stroke);
            SeExpr2::Expression ex(
                "$t=" + t + ";$s=" + s +
                ";[0.12+0.76*$t,0.51+(2*$s-1)*0.71*$t*(1-$t),0]",
                SeExpr2::ExprType().FP(3), SeExpr2::Expression::UseInterpreter);
            if (!ex.isValid()) { std::cerr << ex.parseError(); return 2; }
            const auto p = ex.evalFP();
            std::cout << p[0] << ' ' << p[1] << '\n';
        }
    }
}
"""


def verify(output):
    if len(output) > 8192 or not re.fullmatch(rb"[0-9. \n]+", output):
        raise ValueError("invalid SeExpr coordinate encoding")
    lines = output.splitlines()
    if len(lines) != 66:
        raise ValueError("expected 66 SeExpr points")
    strokes = [[], []]
    for k, line in enumerate(lines):
        xy = line.split()
        if len(xy) != 2:
            raise ValueError("expected two coordinates")
        x, y = map(float, xy)
        i, stroke = k % 33, k // 33
        t = i / 32
        # Independently evaluate the same closed lens as two quadratic Béziers.
        a, b, c = (1-t)**2, 2*t*(1-t), t*t
        cy = 0.155 if stroke == 0 else 0.865
        expected = (a*.12 + b*.50 + c*.88, a*.51 + b*cy + c*.51)
        if not all(math.isclose(got, want, rel_tol=0, abs_tol=1e-8)
                   for got, want in zip((x, y), expected)):
            raise ValueError(f"SeExpr curve mismatch at point {k}")
        strokes[stroke].append([x, y])
    return strokes


def geometry(name, root, extension_profiles):
    if name not in NAMES:
        raise ValueError("unknown SeExpr probe")
    if extension_profiles is None:
        raise FileNotFoundError("SeExpr requires the isolated dec7-seexpr profile")
    profile = Path(extension_profiles).resolve() / "dec7-seexpr"
    source, build = profile/"source", profile/"build"
    lib = build/"src/SeExpr2/libSeExpr2.so.2.0"
    if not lib.is_file() or not (source/".git").exists():
        raise FileNotFoundError("SeExpr requires the upstream source checkout and compiled library")
    git, compiler = shutil.which("git"), shutil.which("g++")
    if not git or not compiler:
        raise FileNotFoundError("SeExpr needs Git and a trusted C++ compiler")
    env = language_workers._environment()
    env.update(HOME=str(root.resolve()), LC_ALL="C", SE_EXPR_PLUGINS="")
    common = dict(cwd=root, env=env, check=True, capture_output=True)
    rev = subprocess.run([git, "-C", str(source), "rev-parse", "HEAD"],
                         timeout=5, **common).stdout.decode().strip()
    if rev != REVISION:
        raise ValueError("unexpected WDAS SeExpr source revision")
    tracked = subprocess.run([git, "-C", str(source), "status", "--porcelain", "-uno"],
                             timeout=5, **common).stdout
    if tracked:
        raise ValueError("WDAS SeExpr source checkout has tracked changes")
    if lib.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("oversized SeExpr library")
    library_digest = hashlib.sha256(lib.read_bytes()).hexdigest()
    src, exe = root/"curve.cpp", root/"curve"
    with src.open("x", encoding="utf-8") as f:
        f.write(CPP)
    subprocess.run([compiler,"-std=c++17","-I",str(source/"src/SeExpr2"),
                    "-I",str(lib.parent),str(src),str(lib),"-Wl,-rpath,"+str(lib.parent),
                    "-o",str(exe)], timeout=45, **common)
    result = subprocess.run([str(exe)], timeout=10, **common)
    if result.stderr:
        raise ValueError("SeExpr emitted diagnostics")
    strokes = verify(result.stdout)
    return strokes, dict(executed=name, version="WDAS SeExpr v3.0.1",
                         revision=rev, library_sha256=library_digest, points=66,
                         backend="WDAS SeExpr2 C++ expression interpreter",
                         geometry_sha256=hashlib.sha256(json.dumps(strokes,separators=(",",":")).encode()).hexdigest(),
                         native=True, fallback=False)
