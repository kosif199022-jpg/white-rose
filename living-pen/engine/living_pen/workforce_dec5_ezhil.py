"""Requalify the existing fixed Ezhil/Tamil probe using the original Linux interpreter."""
import hashlib
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import tempfile
import zipfile

from .language_workers import _environment
from .workforce_dec4_batch6 import validate_leaf
from .workforce_dec4_batch7 import EZHIL_COMMIT, EZHIL_ARCHIVE, EZHIL_SOURCE

NAMES = ("Ezhil",)
TAMIL_VERSION = "1.1"
TAMIL_ARCHIVE = "ezhil-native/Open-Tamil-1.1.tar.gz"
TAMIL_SHA256 = "339623ef6aefbca8e6d8fff3e2901d437f5d9b774576f1eb6c1540fbbe20ebb8"
MARKER = "LIVING-PEN-EZHIL-1"
LAUNCH = (
    "import runpy,sys;"
    "sys.path.insert(0,sys.argv.pop(1));"
    "runpy.run_module('ezhil',run_name='__main__',alter_sys=True)"
)


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _archive(base, rel, sha):
    path = (base / rel).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise FileNotFoundError(f"missing pinned Linux Ezhil archive: {rel}")
    if path.stat().st_size > 20_000_000 or _digest(path.read_bytes()) != sha:
        raise ValueError(f"Linux Ezhil archive digest mismatch: {rel}")
    return path


def _materialize(folder, name, pkg, data):
    # We load only real .py files in the two pinned source packages, not installers
    # or arbitrary archive members. Source layout is retained for relative imports.
    relative = PurePosixPath(name)
    parts = relative.parts
    if (relative.is_absolute() or len(parts) < 3 or parts[1] != pkg
        or any(part in (".", "..") or "\\" in part for part in parts)
        or relative.suffix != ".py"):
        return
    out = folder.joinpath(*parts[1:])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data())


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown Linux Ezhil probe")
    if profiles is None or not sys.platform.startswith("linux"):
        raise FileNotFoundError("trusted Linux Ezhil profile required")
    base = Path(profiles).resolve()
    ezhil = _archive(base, *EZHIL_ARCHIVE)
    tamil = _archive(base, TAMIL_ARCHIVE, TAMIL_SHA256)
    with tempfile.TemporaryDirectory(prefix="ezhil-linux-", dir=root) as tmp:
        work = Path(tmp).resolve()
        libs = work / "packages"
        src = work / "leaf.n"
        with zipfile.ZipFile(ezhil) as z:
            for row in z.infolist():
                if not row.is_dir():
                    _materialize(libs, row.filename, "ezhil", lambda: z.read(row))
        with tarfile.open(tamil, mode="r:gz") as t:
            for row in t:
                if row.isfile():
                    _materialize(libs, row.name, "tamil", lambda: t.extractfile(row).read())
        src.write_text(EZHIL_SOURCE, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", "-c", LAUNCH, str(libs), str(src)],
            cwd=work, env=dict(_environment(), HOME=str(work), LC_ALL="C"), capture_output=True,
            stdin=subprocess.DEVNULL, timeout=30, check=True,
        )
        strokes = validate_leaf(result.stdout, MARKER, name)
    return strokes, dict(
        version=f"Ezhil 1.0rc0 @ {EZHIL_COMMIT[:12]} (open-tamil {TAMIL_VERSION}, Linux)",
        backend="official Ezhil interpreter from pinned source, Tamil-keyword program",
        executed=name, native=True, fallback=False, points=sum(map(len, strokes)),
        source_commit=EZHIL_COMMIT, archive_sha256=EZHIL_ARCHIVE[1],
        open_tamil_sha256=TAMIL_SHA256, source_sha256=_digest(EZHIL_SOURCE.encode("utf-8")),
        geometry_sha256=_digest(result.stdout),
    )
