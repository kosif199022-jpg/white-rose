"""Native CBQN probe; fixed array-code geometry, exact oracle, no user code."""
import hashlib
from pathlib import Path
import subprocess
import tempfile

from .language_workers import _environment
from .workforce_dec4_batch6 import validate_leaf

NAMES = ("BQN",)
SOURCE_COMMIT = "b4db324a99d6590d91b9b09bc36847f3254c1543"
BYTECODE_COMMIT = "156b47caf895f6706811c5c34bbbbaf192b8018b"
PIN = "9bc69dc6894deda1001081332fcb3b84164969a5c7f4e7f6bcfaad2d78d53569"
MARKER = "LIVING-PEN-BQN-1"
PROGRAM = """•Out "LIVING-PEN-BQN-1"
Curve ← {
  c ← 𝕩
  {
    i←𝕩
    u←32-i
    w←⟨u×u×u,3×u×u×i,3×u×i×i,i×i×i⟩
    xy←⌊ (32768+2×+˝ w×c)÷65536
    •Out "P "∾(•Fmt 0⊑xy)∾" "∾•Fmt 1⊑xy
  }¨ ↕33
  •Out "END"
}
Curve 4‿2⥊1200‿7600‿2800‿1800‿7200‿1800‿8800‿7600
Curve 4‿2⥊1200‿7600‿3000‿9400‿7000‿9400‿8800‿7600
"""


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown BQN probe")
    if profiles is None:
        raise FileNotFoundError("requires a trusted compiled CBQN profile")
    profile = Path(profiles).resolve()
    exe = (profile / "dec5-bqn" / "BQN").resolve()
    if not exe.is_relative_to(profile) or not exe.is_file():
        raise FileNotFoundError("expected dec5-bqn/BQN under --extension-profiles")
    if exe.stat().st_size > 10_000_000 or hashlib.sha256(exe.read_bytes()).hexdigest() != PIN:
        raise ValueError("unrecognized CBQN build SHA-256")
    with tempfile.TemporaryDirectory(dir=root) as d:
        work = Path(d)
        script = work / "leaf.bqn"
        script.write_text(PROGRAM, encoding="utf-8")
        p = subprocess.run([str(exe), "-M", "80", str(script)], cwd=work, timeout=30,
                           env=_environment(), stdin=subprocess.DEVNULL, capture_output=True)
    if p.returncode:
        raise ValueError("fixed CBQN source did not execute successfully")
    strokes = validate_leaf(p.stdout, MARKER, name)
    return strokes, dict(executed=name, version="CBQN 0.12.0 (b4db324a99d6)", native=True,
                         fallback=False, backend="CBQN native C runtime, BQN array program",
                         points=66, runtime_sha256=PIN, source_commit=SOURCE_COMMIT,
                         bytecode_commit=BYTECODE_COMMIT,
                         geometry_sha256=hashlib.sha256(p.stdout).hexdigest())
