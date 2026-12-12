"""Record trusted PNG render frames and plan a checked, non-destructive resume."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re

from PIL import Image

MAX_PIXELS = 16_777_216
MAX_BYTES = 96 * 1024 * 1024
SHA256 = re.compile(r"[0-9a-f]{64}")


def _digest(value):
    return isinstance(value, str) and SHA256.fullmatch(value) is not None


def _normal_plan(plan):
    if not isinstance(plan, dict) or not _digest(plan.get("render_sha256")):
        raise ValueError("render_sha256 must be a lowercase SHA-256 digest")
    first, count, width, height = (plan.get(k) for k in ("first_frame", "frame_count", "width", "height"))
    if not all(type(i) is int for i in (first, count, width, height)):
        raise ValueError("frame range and image dimensions must be integers")
    if not (0 <= first <= 999999 and 1 <= count <= 10_000 and first + count <= 1_000_000
            and 1 <= width <= 8192 and 1 <= height <= 8192 and width * height <= MAX_PIXELS):
        raise ValueError("frame range or image dimensions exceed supported bounds")
    return {"render_sha256": plan["render_sha256"], "first_frame": first, "frame_count": count,
            "width": width, "height": height}


def _samples(plan, root):
    if not root.is_dir():
        raise ValueError("frames directory does not exist")
    size = plan["width"], plan["height"]
    first = plan["first_frame"]
    for frame in range(first, first + plan["frame_count"]):
        name = f"frame_{frame:06d}.png"
        path = root / name
        if path.is_symlink():
            yield name, None, "not_regular"
            continue
        if not path.exists():
            yield name, None, "missing"
            continue
        if not path.is_file():
            yield name, None, "not_regular"
            continue
        try:
            with path.open("rb") as fh:
                raw = fh.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                yield name, None, "too_large"
                continue
            with Image.open(io.BytesIO(raw), formats=["PNG"]) as image:
                if image.size != size:
                    yield name, None, "wrong_dimensions"
                    continue
                if getattr(image, "is_animated", False):
                    yield name, None, "animated_png"
                    continue
                image.verify()
            with Image.open(io.BytesIO(raw), formats=["PNG"]) as image:
                image.load()
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            yield name, None, "invalid_png"
            continue
        yield name, hashlib.sha256(raw).hexdigest(), None


def record(plan, root):
    """Seal existing usable files; call only on trusted matching render output."""
    plan = _normal_plan(plan)
    return {"schema": "white-rose.render-checkpoint.v1", "plan": plan,
            "frames": {name: digest for name, digest, _ in _samples(plan, root) if digest is not None}}


def check(plan, root, checkpoint):
    """Report whether each frame can be reused. Never write or render a frame."""
    plan = _normal_plan(plan)
    if (not isinstance(checkpoint, dict) or checkpoint.get("schema") != "white-rose.render-checkpoint.v1"
            or _normal_plan(checkpoint.get("plan")) != plan):
        raise ValueError("checkpoint belongs to a different render or uses an unsupported schema")
    previous = checkpoint.get("frames")
    if not isinstance(previous, dict) or len(previous) > plan["frame_count"]:
        raise ValueError("checkpoint frames must be a bounded object")
    lo, hi = plan["first_frame"], plan["first_frame"] + plan["frame_count"]
    for name, digest in previous.items():
        match = re.fullmatch(r"frame_([0-9]{6})[.]png", name) if isinstance(name, str) else None
        if not match or not lo <= int(match[1]) < hi or not _digest(digest):
            raise ValueError("invalid checkpoint frame entry")
    reuse, rerender = [], []
    for name, digest, problem in _samples(plan, root):
        if problem is None and name not in previous:
            problem = "not_checkpointed"
        elif problem is None and previous[name] != digest:
            problem = "hash_changed"
        if problem is None:
            reuse.append(name)
        else:
            rerender.append({"name": name, "reason": problem})
    return {"schema": "white-rose.render-resume.v1", "plan": plan, "reuse": reuse, "rerender": rerender}


def _read_json(path):
    with path.open("rb") as fh:
        raw = fh.read(2_097_153)
    if len(raw) > 2_097_152:
        raise ValueError("JSON is larger than 2 MiB")
    return json.loads(raw)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("record", "check"):
        sub = actions.add_parser(name)
        sub.add_argument("plan", type=Path)
        sub.add_argument("frames", type=Path)
        sub.add_argument("checkpoint", type=Path)
        if name == "check":
            sub.add_argument("report", type=Path)
    args = parser.parse_args(argv)
    try:
        plan = _read_json(args.plan)
        if args.action == "record":
            out = args.checkpoint
            report = record(plan, args.frames)
        else:
            out = args.report
            report = check(plan, args.frames, _read_json(args.checkpoint))
        with out.open("x", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    return int(args.action == "check" and bool(report["rerender"]))


if __name__ == "__main__":
    raise SystemExit(main())
