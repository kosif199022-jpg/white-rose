"""Deterministic job runner for Living Pen work.

The engine pattern the deep analysis prescribes: JSON in, files out,
SHA-256 everywhere. A job is a JSON-serialisable spec plus a producer
function; the runner validates the spec, runs the producer, hashes every
output file, and returns a manifest. Anything invalid fails closed — no
partial manifest is ever returned.

    manifest = run_job(spec, produce, out_dir)
    manifest["spec_sha256"]        # hash of the canonical spec JSON
    manifest["outputs"]            # [{path, sha256, bytes}] in sorted order
    verify_manifest(manifest, out_dir)  # True when every output still matches
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def hash_bytes(data: bytes) -> str:
    """SHA-256 hex digest of *data*."""
    return hashlib.sha256(data).hexdigest()


def hash_file(path) -> str:
    """SHA-256 hex digest of a file's bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_json(obj) -> str:
    """SHA-256 of the canonical JSON encoding of *obj*.

    Keys are sorted and separators are tight, so the same spec always
    hashes the same way regardless of dict ordering.
    """
    canonical = json.dumps(obj, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=False)
    return hash_bytes(canonical.encode("utf-8"))


def validate_spec(spec) -> dict:
    """Validate a job spec, fail-closed.

    The spec must be a dict and JSON-serialisable. Returns the spec
    unchanged; raises ValueError otherwise.
    """
    if not isinstance(spec, dict):
        raise ValueError(f"spec must be a dict, got {type(spec).__name__}")
    try:
        json.dumps(spec, sort_keys=True, ensure_ascii=False)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"spec is not JSON-serialisable: {exc}") from exc
    return spec


def run_job(spec, produce, out_dir):
    """Run one deterministic job.

    *spec* is validated (see :func:`validate_spec`). *produce(spec, out_dir)*
    writes the output files and returns their paths. The runner hashes every
    output and returns a manifest::

        {"spec_sha256": ..., "outputs": [{"path", "sha256", "bytes"}]}

    Paths in the manifest are relative to *out_dir*, sorted. If the producer
    raises, the exception propagates and no manifest is returned.
    """
    validate_spec(spec)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    produced = produce(spec, out_dir)
    outputs = []
    for path in sorted(Path(p) for p in produced):
        full = path if path.is_absolute() else out_dir / path
        data = full.read_bytes()
        outputs.append({
            "path": str(path),
            "sha256": hash_bytes(data),
            "bytes": len(data),
        })
    return {"spec_sha256": hash_json(spec), "outputs": outputs}


def verify_manifest(manifest, out_dir) -> bool:
    """Re-hash every output in *manifest* against *out_dir*.

    Returns True only when every listed file exists and matches its
    recorded SHA-256.
    """
    out_dir = Path(out_dir)
    for entry in manifest.get("outputs", []):
        full = out_dir / entry["path"]
        if not full.is_file():
            return False
        if hash_file(full) != entry["sha256"]:
            return False
        if full.stat().st_size != entry["bytes"]:
            return False
    return True


def keyed_random(seed, object_id, frame=0, channel=0):
    """Random-access deterministic value in [0, 1).

    Keyed by (seed, object_id, frame, channel) via SHA-256, so rendering
    any frame directly gives the same value as rendering sequentially --
    no dependence on how many values earlier frames consumed.
    """
    key = f"{seed}:{object_id}:{int(frame)}:{int(channel)}".encode()
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big") / 2**64


def determinism_plan(stateful, total_frames, random_access=True,
                     checkpoint_every=240):
    """Choose how a procedural scene stays reproducible frame by frame.

    Stateless scenes (every object a pure function of frame) need no
    replay. Stateful scenes replay fixed steps from frame 0, or from the
    nearest checkpoint when the run is long and random access is needed.
    Returns the strategy plus the worst-case steps to reach any frame.
    """
    total_frames = max(1, int(total_frames))
    checkpoint_every = max(1, int(checkpoint_every))
    if not stateful:
        return {"strategy": "stateless", "worst_case_steps": 0,
                "checkpoints": []}
    if random_access and total_frames > checkpoint_every:
        checkpoints = list(range(0, total_frames, checkpoint_every))
        return {"strategy": "checkpoints",
                "worst_case_steps": checkpoint_every - 1,
                "checkpoints": checkpoints}
    return {"strategy": "fixed_step_replay",
            "worst_case_steps": total_frames - 1, "checkpoints": [0]}
