"""Batch 7 native proofs: Dart, Factor and Ezhil compute the pen's leaf geometry.

Each runtime is an isolated, SHA-256 pinned profile under --extension-profiles.
The fixed program prints two 33-point integer cubic Bezier curves; they must
match the exact Fraction De Casteljau oracle shared with the C# route before
the pen draws them. No user code is executed and nothing is installed.
"""

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from .language_workers import _environment
from .workforce_dec4_batch6 import validate_leaf

NAMES = ("Dart", "Factor", "Ezhil")

DART_VERSION = "3.14.2"
DART_EXE = ("dart-native/dart-sdk/bin/dart.exe", "ac09f0e8cda4d49cdfe2d0c736854b0e3a7536fff584b5e60963ce150456e72a")
DART_ARCHIVE_SHA256 = "8b30218b7fa0c138c86b10b2d235cf10d1cfddd78470bc28e27cea3b793c9ad5"  # official .sha256sum
FACTOR_VERSION = "0.100"
FACTOR_EXE = ("factor-native/factor/factor.com", "7698b64622fccc3462dabd50b2b9512edc9a1afcf08e3d0c988d5d33f0118006")
FACTOR_IMAGE = ("factor-native/factor/factor.image", "46b50844ff881a8f5c492e09259724686a90ea4d697cafe56cefbd776d0c6342")
FACTOR_ARCHIVE_SHA256 = "547fa40974ce773e3903e3b62b2f15131d53022f6ed727ef73a9fbacd9ab46f3"  # first-download pin; no upstream digest
EZHIL_COMMIT = "d70279e4e66349a00a6b9d281a04e7b6325e7324"
EZHIL_ARCHIVE = (f"ezhil-native/ezhil-{EZHIL_COMMIT}.zip", "ff3eef564c8d8f3695ab962704bcf2b40ab92bff3f3d88dffc29ccf7375dfe68")
EZHIL_PYTHON = "ezhil-native/venv/Scripts/python.exe"

DART_SOURCE = """void main() {
  print('LIVING-PEN-DART-1');
  final curves = [
    [1200, 7600, 2800, 1800, 7200, 1800, 8800, 7600],
    [1200, 7600, 3000, 9400, 7000, 9400, 8800, 7600]];
  for (final c in curves) {
    for (var i = 0; i <= 32; i++) {
      final u = 32 - i;
      final w = [u * u * u, 3 * u * u * i, 3 * u * i * i, i * i * i];
      var x = 0, y = 0;
      for (var k = 0; k < 4; k++) { x += w[k] * c[2 * k]; y += w[k] * c[2 * k + 1]; }
      print('P ${(2 * x + 32768) ~/ 65536} ${(2 * y + 32768) ~/ 65536}');
    }
    print('END');
  }
}
"""

FACTOR_SOURCE = """USING: io kernel locals math math.parser sequences ;
IN: livingpen
:: coord ( i a b c d -- v )
    32 i - :> u
    u u * u * a * 3 u * u * i * b * + 3 u * i * i * c * + i i * i * d * + 2 * 32768 + 65536 /i ;
:: curve ( x0 y0 x1 y1 x2 y2 x3 y3 -- )
    33 <iota> [| i |
        "P " write i x0 x1 x2 x3 coord number>string write " " write
        i y0 y1 y2 y3 coord number>string print
    ] each "END" print ;
"LIVING-PEN-FACTOR-1" print
1200 7600 2800 1800 7200 1800 8800 7600 curve
1200 7600 3000 9400 7000 9400 8800 7600 curve
"""

# Ezhil (Tamil): நிரல்பாகம் = function, பின்கொடு = return, பதிப்பி = print, முடி = end.
EZHIL_SOURCE = """நிரல்பாகம் புள்ளி( i, a, b, c, d )
  u = 32 - i
  n = u*u*u*a + 3*u*u*i*b + 3*u*i*i*c + i*i*i*d
  m = 2*n + 32768
  பின்கொடு (m - m % 65536) / 65536
முடி
நிரல்பாகம் வளைவு( x0, y0, x1, y1, x2, y2, x3, y3 )
  @( i = 0 , i <= 32 , i = i + 1 ) ஆக
    பதிப்பி "P " + str(int(புள்ளி(i, x0, x1, x2, x3))) + " " + str(int(புள்ளி(i, y0, y1, y2, y3)))
  முடி
  பதிப்பி "END"
முடி
பதிப்பி "LIVING-PEN-EZHIL-1"
வளைவு(1200, 7600, 2800, 1800, 7200, 1800, 8800, 7600)
வளைவு(1200, 7600, 3000, 9400, 7000, 9400, 8800, 7600)
"""


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _file(profiles, rel, expected=None):
    if profiles is None:
        raise FileNotFoundError("trusted --extension-profiles directory required")
    if os.name != "nt":
        raise FileNotFoundError("the pinned batch-7 profiles are Windows x64 builds")
    root = Path(profiles).resolve()
    path = (root / rel).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise FileNotFoundError(f"pinned profile file missing: {rel}")
    if expected and _sha(path.read_bytes()) != expected:
        raise ValueError(f"unrecognized profile file (SHA-256 mismatch): {rel}")
    return path


def _run(argv, work, marker, label, *, encoding_env=None):
    env = dict(_environment(), **(encoding_env or {}))
    proc = subprocess.run(argv, cwd=work, env=env, capture_output=True,
                          stdin=subprocess.DEVNULL, timeout=180)
    if proc.returncode:
        raise ValueError(f"native {label} execution failed: " + proc.stderr.decode("utf-8", "replace")[-160:])
    return validate_leaf(proc.stdout, marker, label), proc.stdout


def geometry(name, root, profiles):
    """Return (two pen strokes in 0..1, evidence)."""
    with tempfile.TemporaryDirectory(prefix="batch7-", dir=root) as tmp:
        work = Path(tmp)
        if name == "Dart":
            exe = _file(profiles, *DART_EXE)
            (work / "leaf.dart").write_text(DART_SOURCE, encoding="utf-8")
            pts, raw = _run([str(exe), "--disable-analytics", "run", "leaf.dart"], work, "LIVING-PEN-DART-1", name)
            meta = dict(version=f"Dart SDK {DART_VERSION} (windows_x64)", backend="dart run (JIT VM)",
                        archive_sha256=DART_ARCHIVE_SHA256, runtime_sha256=DART_EXE[1])
        elif name == "Factor":
            exe = _file(profiles, *FACTOR_EXE)
            _file(profiles, *FACTOR_IMAGE)
            (work / "leaf.factor").write_text(FACTOR_SOURCE, encoding="utf-8")
            pts, raw = _run([str(exe), "-script", "leaf.factor"], work, "LIVING-PEN-FACTOR-1", name)
            meta = dict(version=f"Factor {FACTOR_VERSION} (windows-x86-64)", backend="factor.com -script",
                        archive_sha256=FACTOR_ARCHIVE_SHA256, runtime_sha256=FACTOR_EXE[1],
                        image_sha256=FACTOR_IMAGE[1])
        elif name == "Ezhil":
            _file(profiles, *EZHIL_ARCHIVE)
            py = _file(profiles, EZHIL_PYTHON)
            check = subprocess.run([str(py), "-I", "-c", "from importlib.metadata import version as v;"
                                    "import ezhil,pathlib;print(v('ezhil'),v('open-tamil'),pathlib.Path(ezhil.__file__).parent)"],
                                   capture_output=True, text=True, timeout=60)
            parts = check.stdout.split()
            if check.returncode or len(parts) < 3 or parts[0] != "1.0rc0":
                raise ValueError("Ezhil profile is not the pinned upstream build")
            if not Path(" ".join(parts[2:])).resolve().is_relative_to(Path(profiles).resolve()):
                raise ValueError("Ezhil is not imported from the isolated profile")
            (work / "leaf.n").write_text(EZHIL_SOURCE, encoding="utf-8")
            pts, raw = _run([str(py), "-I", "-X", "utf8", "-m", "ezhil", "leaf.n"], work,
                            "LIVING-PEN-EZHIL-1", name, encoding_env=dict(PYTHONIOENCODING="utf-8"))
            meta = dict(version=f"Ezhil {parts[0]} @ {EZHIL_COMMIT[:12]} (open-tamil {parts[1]})",
                        backend="upstream Ezhil interpreter, Tamil-keyword source",
                        source_commit=EZHIL_COMMIT, archive_sha256=EZHIL_ARCHIVE[1])
        else:
            raise ValueError("unknown batch-7 probe")
    strokes = pts
    return strokes, dict(meta, executed=name, native=True, fallback=False,
                         points=sum(map(len, strokes)), geometry_sha256=_sha(raw),
                         source_sha256=_sha({"Dart": DART_SOURCE, "Factor": FACTOR_SOURCE,
                                             "Ezhil": EZHIL_SOURCE}[name].encode("utf-8")))
