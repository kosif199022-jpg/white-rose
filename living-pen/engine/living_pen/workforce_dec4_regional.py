"""Fixed native OpenHSP console probe; no user-supplied HSP code is executed."""

import hashlib
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from .language_workers import _environment

NAMES = ("OpenHSP",)
SOURCE_COMMIT = "3dbb8729dad53ee876fc681696c8fe542698860b"
POINTS = 33
MARKER = "LIVING-PEN-OPENHSP-1"
SOURCE = """#include "hsp3cl.as"
mes "LIVING-PEN-OPENHSP-1"
repeat 33
    ix = 1200 + (7600 * cnt) / 32
    iy = 7600 - (19 * cnt * (32 - cnt))
    mes "P " + str(ix) + " " + str(iy)
loop
end
"""


def validate(raw):
    if len(raw) > 4096:
        raise ValueError("oversized native OpenHSP result")
    lines = raw.decode("utf-8").splitlines()
    if lines.count(MARKER) != 1:
        raise ValueError("missing native OpenHSP result marker")
    rows = lines[lines.index(MARKER) + 1:]
    if len(rows) != POINTS:
        raise ValueError("unexpected native OpenHSP point count")
    out = []
    for i, row in enumerate(rows):
        m = re.fullmatch(r"P ([0-9]{4}) ([0-9]{4})", row)
        if not m:
            raise ValueError("invalid native OpenHSP point")
        x, y = map(int, m.groups())
        oracle = (1200 + 7600 * i // (POINTS - 1), 2736 + 19 * (i - 16) ** 2)
        if (x, y) != oracle:
            raise ValueError("native OpenHSP geometry differs from integer parabola oracle")
        out.append([x / 10000, y / 10000])
    return out


def _profile(profiles):
    if profiles is None or not sys.platform.startswith("linux"):
        raise FileNotFoundError("trusted Linux OpenHSP profile required")
    profile = Path(profiles).resolve() / "openhsp-native"
    engine = profile / "OpenHSP"
    libs = profile / "profile-deps" / "usr" / "lib" / "x86_64-linux-gnu"
    compiler, runtime, common = engine / "hspcmp", engine / "hsp3cl", engine / "common"
    if not all(p.is_file() for p in (compiler, runtime, common / "hsp3cl.as")) or not libs.is_dir():
        raise FileNotFoundError("OpenHSP compiler, runtime or dependency profile unavailable")
    commit = profile / "source-commit.txt"
    if not commit.is_file() or commit.stat().st_size > 100:
        raise FileNotFoundError("OpenHSP profile source pin unavailable")
    if commit.read_text(encoding="ascii").strip() != SOURCE_COMMIT:
        raise ValueError("unexpected OpenHSP source pin")
    return compiler, runtime, common, libs


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown OpenHSP probe")
    compiler, runtime, common, libs = _profile(profiles)
    with tempfile.TemporaryDirectory(prefix="openhsp-", dir=root) as tmp:
        work = Path(tmp)
        (work / "arc.hsp").write_text(SOURCE, encoding="ascii")
        env = dict(_environment(), LC_ALL="C", HOME=str(work.resolve()))
        run_env = dict(env, LD_LIBRARY_PATH=str(libs.resolve()))
        base = dict(cwd=work, capture_output=True, stdin=subprocess.DEVNULL, timeout=20)
        build = subprocess.run([str(compiler), "--compath=" + str(common) + "/",
                                "-i", "-u", "-oarc.ax", "arc.hsp"], env=env, **base)
        if build.returncode or b"HSP code generator ver3.7" not in build.stdout:
            raise ValueError("OpenHSP 3.7 failed to compile the fixed source")
        obj = work / "arc.ax"
        if not obj.is_file() or not 32 <= obj.stat().st_size <= 4096:
            raise ValueError("invalid compiled OpenHSP object")
        proof = subprocess.run([str(runtime), "arc.ax"], env=run_env, **base)
        if proof.returncode:
            raise ValueError("native OpenHSP console execution failed")
        points = validate(proof.stdout)
        return points, dict(
            executed=name, version="3.7", backend="native Linux hspcmp + hsp3cl",
            native=True, fallback=False, source_commit=SOURCE_COMMIT,
            points=len(points), object_sha256=hashlib.sha256(obj.read_bytes()).hexdigest(),
            geometry_sha256=hashlib.sha256(proof.stdout).hexdigest(),
        )
