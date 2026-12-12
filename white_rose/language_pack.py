"""Bake native paths once, preserving worker order and the ink schema limits."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from . import language_layers as ll
from .drawing import ink_schema
from .languages import states
from .production import integer


def _write(path, value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False).encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return hashlib.sha256(raw).hexdigest()


def bake(folder, names=None, width=1920, height=1080, seed=31):
    width = integer(width, 1, 16384)
    height = integer(height, 1, 16384)
    seed = integer(seed, 0, 2**31 - 1)
    requested = list(ll.WORKERS) if names is None else list(names)
    if not requested or any(n not in ll.WORKERS for n in requested) or len(set(requested)) != len(requested):
        raise ValueError("expected distinct bundled worker names")
    # Only the coordinate grid is small. Rasterization belongs to the target renderer.
    scale = min(480 / width, 640 / height)
    w, h = [max(64, 2 * int(x * scale / 2)) for x in (width, height)]
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    manifest = {"grid": [w, h], "target": [width, height],
                "scale_xy": [width / w, height / h], "workers": [], "batches": []}
    rows = {row["language"]: row for row in states({"languages": requested})["languages"]}
    strokes, members = [], []

    def flush():
        if not members:
            return
        scene = dict(width=w, height=h, background="#151a31", paper_grain=0.018,
                     strokes=strokes)
        ink_schema(scene)
        name = f"batch-{len(manifest['batches']):02d}.json"
        digest = _write(folder / name, scene)
        manifest["batches"].append(dict(file=name, sha256=digest, languages=list(members),
                                        strokes=len(strokes)))
        strokes.clear()
        members.clear()

    with tempfile.TemporaryDirectory(prefix="rose-bake-") as tmp:
        for name in requested:
            row = rows[name]
            manifest["workers"].append(row)
            if row["state"] != "detected_not_tested":
                continue
            try:
                scene, proofs = ll.make_scene(dict(width=w, height=h,
                    layers=[dict(language=name, seed=seed)]), tmp)
            except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
                row.update(state="failed", error=str(exc)[:300])
                continue
            if len(members) == 8 or len(strokes) + len(scene["strokes"]) > 100:
                flush()
            row.update(proofs[0], state="tested_ok", batch=len(manifest["batches"]),
                       first_stroke=len(strokes))
            strokes.extend(scene["strokes"])
            members.append(name)
        flush()
    manifest["complete"] = all(r["state"] == "tested_ok" for r in manifest["workers"])
    _write(folder / "manifest.json", manifest)
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--languages", nargs="+", choices=list(ll.WORKERS))
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--seed", type=int, default=31)
    args = parser.parse_args(argv)
    result = bake(args.folder, args.languages, args.width, args.height, args.seed)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["complete"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
