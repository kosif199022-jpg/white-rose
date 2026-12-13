"""Verify and materialize the Living Pen transfer for independent review.

Run from the White Rose checkout:
    python tools/audit_living_pen_transfer.py --out .living-pen-review

No imported source code is executed, no network access or package installation.
The output is a new review directory, never an overwrite of White Rose runtime.
Archive format is detected (tar, compressed tar, or zip).
The delta is inventoried separately; it is not silently applied.
"""
import argparse
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import tempfile
import zipfile


def clean_name(name):
    p = PurePosixPath(name)
    if p.is_absolute() or not p.parts or ".." in p.parts or "\\" in name or ":" in name:
        raise ValueError(f"Unsafe archive path: {name!r}")
    return p


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def describe(path, data):
    result = {"suffix": path.suffix.lower(), "review": "manual_required"}
    if path.suffix.lower() == ".py":
        try:
            tree = ast.parse(data, filename=str(path))
            result["functions"] = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
            result["classes"] = [n.name for n in tree.body if isinstance(n, ast.ClassDef)]
            result["imports"] = sorted({alias.name for n in ast.walk(tree) if isinstance(n, ast.Import) for alias in n.names} |
                                       {("." * n.level) + (n.module or "") for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)})
            result["docstring"] = (ast.get_docstring(tree) or "")[:500]
            result["review"] = "static_ast_only"
        except (SyntaxError, UnicodeError, ValueError) as exc:
            result["parse_error"] = str(exc)
    elif path.suffix.lower() in {".md", ".txt"}:
        s = data.decode("utf-8", errors="replace")
        result["headings"] = [line[:200] for line in s.splitlines() if line.startswith("#")][:40]
        result["review"] = "text_index_only"
    elif path.suffix.lower() == ".json":
        try:
            obj = json.loads(data)
            result["structure"] = list(obj.keys())[:50] if isinstance(obj, dict) else type(obj).__name__
            result["review"] = "json_structure_only"
        except (ValueError, UnicodeError) as exc:
            result["parse_error"] = str(exc)
    return result


def materialize(source, out):
    source, out = source.resolve(), out.resolve()
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    if source == out or source in out.parents:
        raise ValueError("Choose an output outside the transfer directory")
    manifest = json.loads((source / "TRANSFER-MANIFEST.json").read_text(encoding="utf-8"))
    expected = {}
    for item in manifest["transferred"]:
        path = str(clean_name(item["tree"] + "/" + item["path"]))
        if path in expected:
            raise ValueError(f"Duplicate manifest path: {path}")
        expected[path] = item
    parts = sorted(source.glob("living-pen-transfer-part-*"))
    if [p.name for p in parts] != [f"living-pen-transfer-part-{i:02d}" for i in range(4)]:
        raise ValueError("Expected exactly four numbered transfer parts")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".living-pen-", dir=out.parent) as tmp:
        tmp = Path(tmp)
        archive = tmp / "transfer.archive"
        stage = tmp / "verified"
        stage.mkdir()
        with archive.open("wb") as dst:
            for part in parts:
                with part.open("rb") as src:
                    shutil.copyfileobj(src, dst)
        seen = {}
        extras = []
        def accept(name, size, reader):
            p = clean_name(name)
            candidates = [str(PurePosixPath(*p.parts[i:])) for i in range(len(p.parts))]
            matches = [x for x in candidates if x in expected]
            if not matches:
                extras.append(str(p))
                return
            if len(matches) != 1:
                raise ValueError(f"Ambiguous member: {name}")
            key = matches[0]
            item = expected[key]
            if key in seen or size != item["bytes"]:
                raise ValueError(f"Duplicate or size mismatch: {key}")
            data = reader.read(item["bytes"] + 1)
            if len(data) != item["bytes"] or sha256(data) != item["sha256"]:
                raise ValueError(f"SHA-256 mismatch: {key}")
            target = stage.joinpath(*PurePosixPath(key).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            seen[key] = {"path": key, "bytes": size, "sha256": item["sha256"], **describe(target, data)}
        if zipfile.is_zipfile(archive):
            with zipfile.ZipFile(archive) as z:
                for member in z.infolist():
                    if member.is_dir():
                        continue
                    if (member.external_attr >> 16) & 0o170000 == 0o120000:
                        raise ValueError(f"Symlink not accepted: {member.filename}")
                    with z.open(member) as r:
                        accept(member.filename, member.file_size, r)
        else:
            with tarfile.open(archive, "r:*") as t:
                for member in t:
                    if member.isdir():
                        continue
                    if not member.isfile():
                        raise ValueError(f"Non-regular archive member: {member.name}")
                    with t.extractfile(member) as r:
                        accept(member.name, member.size, r)
        missing = sorted(set(expected) - set(seen))
        if missing:
            raise ValueError(f"{len(missing)} missing manifest files; first: {missing[:10]}")
        delta = []
        delta_root = source / "delta-run350"
        if delta_root.exists():
            for p in sorted(delta_root.rglob("*")):
                if p.is_symlink():
                    raise ValueError(f"Delta symlink not accepted: {p}")
                if p.is_file():
                    data = p.read_bytes()
                    key = p.relative_to(delta_root).as_posix()
                    delta.append({"path": key, "bytes": len(data), "sha256": sha256(data),
                                  "base_sha256": expected.get(key, {}).get("sha256"),
                                  **describe(p, data)})
        counts = Counter(key.split("/")[0] for key in seen)
        report = {"status": "archive_hash_verified_not_integrated",
                  "verified_files": len(seen), "trees": dict(counts),
                  "excluded_count": len(manifest.get("excluded", [])),
                  "unlisted_archive_members_not_extracted": extras,
                  "delta_not_applied": delta, "files": list(seen.values()),
                  "runtime_execution": False, "semantic_review_complete": False}
        (stage / "AUDIT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        stage.rename(out)
    return {"verified_files": len(seen), "trees": dict(counts), "delta_files": len(delta),
            "unlisted_members": len(extras), "report": str(out / "AUDIT.json")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("living-pen"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(materialize(args.source, args.out), ensure_ascii=False, indent=2))
