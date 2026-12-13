"""Compile a fixed Odin drawing probe with the authentic pinned Linux toolchain."""
import hashlib
import io
from pathlib import Path
import platform
import shutil
import subprocess
import tarfile
import tempfile

from .language_workers import _environment
from .workforce_dec4_batch6 import _pinned, validate_leaf

NAMES = ("Odin",)
ARCHIVE = "dec6-odin/odin-linux-amd64-dev-2026-12.tar.gz"
PIN = "ba6a84b22abf05827792352b859a573ddca5c25c7fd1743ca9194609b11fec01"
VERSION = "dev-2026-12-nightly:709b1cf"
RELEASE = "https://github.com/odin-lang/Odin/releases/tag/dev-2026-12"
MARKER = "LIVING-PEN-ODIN-1"
PROGRAM = """package main

import "core:fmt"

main :: proc() {
    curves := [2][4][2]int{
        {{1200, 7600}, {2800, 1800}, {7200, 1800}, {8800, 7600}},
        {{1200, 7600}, {3000, 9400}, {7000, 9400}, {8800, 7600}},
    }
    fmt.println("LIVING-PEN-ODIN-1")
    for ctrl in curves {
        for i in 0..=32 {
            u := 32-i
            w := [4]int{u*u*u, 3*u*u*i, 3*u*i*i, i*i*i}
            xy := [2]int{}
            for a in 0..<2 {
                n := 0
                for j in 0..<4 {
                    n += w[j]*ctrl[j][a]
                }
                xy[a] = (16384+n)/32768
            }
            fmt.printfln("P %d %d", xy[0], xy[1])
        }
        fmt.println("END")
    }
}
"""


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown Odin probe")
    if platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64"):
        raise FileNotFoundError("the pinned Odin release requires Linux x86_64")
    gcc = shutil.which("gcc")
    if gcc is None:
        raise FileNotFoundError("GCC driver required to link Odin-generated object files")
    gcc = str(Path(gcc).resolve())
    _, archive = _pinned(profiles, ARCHIVE, PIN, limit=82_000_000)
    with tempfile.TemporaryDirectory(prefix="odin-", dir=root) as temporary:
        work = Path(temporary)
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as bundle:
            bundle.extractall(work / "toolchain", filter="data")
        compiler = work / "toolchain" / "odin-linux-amd64-nightly+2026-12-01" / "odin"
        if not compiler.is_file():
            raise ValueError("pinned archive does not contain Odin")
        source = work / "leaf.odin"
        source.write_text(PROGRAM, encoding="ascii")
        output = work / "leaf"
        env = _environment()
        env["ODIN_ROOT"] = str(compiler.parent)
        options = dict(cwd=work, env=env, stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=60)
        info = subprocess.run([str(compiler), "version"], **options)
        banner = info.stdout.decode("utf-8", "replace").strip().rsplit(" ", 1)[-1]
        if info.returncode or banner != VERSION:
            raise ValueError("unexpected Odin runtime version")
        build = subprocess.run([str(compiler), "build", str(source), "-file",
                                "-build-mode:obj", "-out:leaf.o"], **options)
        objects = sorted(work.glob("leaf-*.o"))
        if build.returncode or not objects or len(objects) > 128:
            detail = build.stderr.decode("utf-8", "replace").strip()[:250]
            raise ValueError(f"pinned Odin compiler failed: {detail}")
        if any(not obj.is_file() or obj.stat().st_size > 4_000_000 for obj in objects):
            raise ValueError("invalid Odin-generated objects")
        link = subprocess.run([gcc, "-no-pie", "-Wl,--gc-sections", "-o", str(output),
                               *(str(obj) for obj in objects), "-lm", "-ldl", "-pthread"], **options)
        gcc_info = subprocess.run([gcc, "-dumpfullversion"], **options)
        if link.returncode or gcc_info.returncode or not output.is_file():
            raise ValueError("GCC driver could not link the Odin-generated objects")
        binary_hash = hashlib.sha256(output.read_bytes()).hexdigest()
        run = subprocess.run([str(output)], **options)
        if run.returncode:
            raise ValueError("compiled Odin program failed")
    strokes = validate_leaf(run.stdout, MARKER, name)
    return strokes, dict(executed=name, version=f"Odin {VERSION}", native=True,
                         fallback=False, backend="Odin native objects, GCC driver linked ELF", points=66,
                         linker_driver_version=gcc_info.stdout.decode().strip(),
                         archive_sha256=PIN, source_url=RELEASE, binary_sha256=binary_hash,
                         geometry_sha256=hashlib.sha256(run.stdout).hexdigest())
