"""Fixed Wa probe: compile original Wa to WebAssembly, run it, then validate its geometry."""
import hashlib
import platform
from pathlib import Path
import subprocess
import tempfile
import zipfile

from .language_workers import _environment
from .workforce_dec4_batch6 import validate_leaf

NAMES = ("Wa",)
WA_VERSION = "v1.8.0"
WA_SOURCE_COMMIT = "fafa04442fe46be3d6832a57362b144384d6987c"
WA_ARCHIVE_SHA256 = "b3d4bbdc19c5185566647bb6aae55b0ce05a25dc8c4f6c0f1138cde758358cde"
WA_BINARY_SHA256 = "22ed200f3062357adef1bef33627e3b052a531fd3e065dd315395ca497e1070a"
MARKER = "LIVING-PEN-WA-1"
SOURCE = """func coord(i: i32, a: i32, b: i32, c: i32, d: i32) => i32 {
    u := 32 - i
    n := u*u*u*a + 3*u*u*i*b + 3*u*i*i*c + i*i*i*d
    return (2*n + 32768) / 65536
}

func curve(x0: i32, y0: i32, x1: i32, y1: i32, x2: i32, y2: i32, x3: i32, y3: i32) {
    for i: i32 = 0; i <= 32; i = i + 1 {
        println("P", coord(i,x0,x1,x2,x3), coord(i,y0,y1,y2,y3))
    }
    println("END")
}

func main {
    println("LIVING-PEN-WA-1")
    curve(1200,7600,2800,1800,7200,1800,8800,7600)
    curve(1200,7600,3000,9400,7000,9400,8800,7600)
}
"""


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown Dec 5 regional probe")
    if profiles is None or (platform.system(), platform.machine()) != ("Linux", "x86_64"):
        raise FileNotFoundError("trusted Linux x86_64 Wa profile required")
    base = Path(profiles).resolve()
    archive = (base / "wa-native" / "wa.zip").resolve()
    if not archive.is_relative_to(base) or not archive.is_file():
        raise FileNotFoundError("missing pinned Wa release archive: wa-native/wa.zip")
    if archive.stat().st_size > 30_000_000 or _digest(archive.read_bytes()) != WA_ARCHIVE_SHA256:
        raise ValueError("Wa archive digest mismatch")
    with tempfile.TemporaryDirectory(prefix="wa-", dir=root) as td:
        w = Path(td).resolve()
        # Only one pinned archive member is used; no bulk extraction.
        with zipfile.ZipFile(archive) as z:
            payload = z.read("wa/bin/wa")
        if _digest(payload) != WA_BINARY_SHA256:
            raise ValueError("Wa compiler digest mismatch")
        exe = w / "wa"
        exe.write_bytes(payload)
        exe.chmod(0o700)
        (w / "leaf.wa").write_text(SOURCE, encoding="ascii")
        opts = dict(cwd=w, env=dict(_environment(), HOME=str(w), LC_ALL="C"),
                    capture_output=True, stdin=subprocess.DEVNULL, timeout=25)
        version = subprocess.run([str(exe), "-v"], check=True, **opts)
        if version.stdout.strip() != f"Wa version {WA_VERSION}".encode("ascii"):
            raise ValueError("unexpected Wa version")
        subprocess.run([str(exe), "build", "-o", "leaf.wasm", "leaf.wa"], check=True, **opts)
        wasm = (w / "leaf.wasm").read_bytes()
        if not 8 < len(wasm) <= 1_000_000 or not wasm.startswith(b"\0asm\x01\0\0\0"):
            raise ValueError("invalid compiled Wa WebAssembly")
        ran = subprocess.run([str(exe), "run", "leaf.wasm"], check=True, **opts)
        strokes = validate_leaf(ran.stdout, MARKER, name)
    return strokes, dict(executed=name, native=True, fallback=False, version=WA_VERSION,
                         backend="official Wa compiler and its WebAssembly runner (Linux x86_64)",
                         points=sum(map(len, strokes)), source_commit=WA_SOURCE_COMMIT,
                         archive_sha256=WA_ARCHIVE_SHA256, runtime_sha256=WA_BINARY_SHA256,
                         source_sha256=_digest(SOURCE.encode("ascii")),
                         wasm_sha256=_digest(wasm), geometry_sha256=_digest(ran.stdout))
