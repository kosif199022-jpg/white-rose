"""Sample baked White Rose storm paths at arbitrary frame rates. No process calls."""
from math import exp, isfinite, sin


def _paths(strokes, count, lengths):
    if not isinstance(strokes, list) or len(strokes) != count:
        raise ValueError("wrong storm worker stroke count")
    result = []
    for index, stroke in enumerate(strokes):
        points = stroke.get("points") if isinstance(stroke, dict) else None
        if not isinstance(points, list) or len(points) != lengths[index]:
            raise ValueError("wrong storm path length")
        for xy in points:
            if not isinstance(xy, list) or len(xy) != 2 or not all(
                    type(v) in (int, float) and isfinite(v) and 0 <= v <= 640 for v in xy):
                raise ValueError("invalid storm point")
        result.append(points)
    return result


def _time(seconds):
    if type(seconds) not in (int, float) or not 0 <= seconds <= 86400:
        raise ValueError("expected elapsed seconds within a day")


def rain_lines(strokes, seconds):
    """Return normalized positions, velocities derived from the seeded SQL lines."""
    _time(seconds)
    result = []
    for a, b in _paths(strokes, 24, [2]*24):
        length = (b[1]-a[1])/270
        x = (a[0]/480 - seconds*(0.13+length)) % 1
        y = (a[1]/270 + seconds*(1.25+18*length)) % 1
        result.append((x, y, x-length*.16, y+length))
    return result


def light_paths(strokes, seconds):
    """Trunk and branches in normalized coordinates, with a short pulse envelope."""
    _time(seconds)
    paths = _paths(strokes, 7, [43]+[13]*6)
    strength = exp(-seconds*22) + 0.38*exp(-((seconds-.119)/.021)**2)
    return min(1., strength), [[(x/480, y/270) for x, y in path] for path in paths]


def wave_offsets(strokes, seconds):
    """12 periodic displacement rows, with depth-dependent propagation speeds."""
    _time(seconds)
    result = []
    for j, path in enumerate(_paths(strokes, 12, [60]*12)):
        mean = sum(y for _, y in path)/60
        phase = seconds*(6+j*.63)
        step = int(phase)
        part = phase-step
        row = []
        for i in range(60):
            a, b = (i+step)%60, (i+step+1)%60
            h = (1-part)*path[a][1] + part*path[b][1] - mean
            row.append(h*(.7+j*.065)+.48*sin(.53*i+seconds*3+j))
        result.append(row)
    return result


def read_storm_pack(folder):
    """Load just the three named layers from a verified 480x270 language pack."""
    import hashlib
    import json
    from pathlib import Path

    folder = Path(folder).resolve()

    def read(name, digest=None):
        path = folder/name
        if path.is_symlink() or not path.is_file():
            raise ValueError("missing or linked pack file")
        with path.open("rb") as stream:
            raw = stream.read(2_000_001)
        if len(raw) > 2_000_000:
            raise ValueError("oversized pack file")
        if digest is not None and hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("batch checksum mismatch")
        obj = json.loads(raw)
        if not isinstance(obj, dict):
            raise ValueError("expected JSON object")
        return obj

    meta = read("manifest.json")
    if meta.get("grid") != [480, 270]:
        raise ValueError("use a 16:9 pack with grid 480x270")
    result = {}
    for row in meta["workers"]:
        lang = row["language"]
        if lang not in ("fortran", "php", "sql"):
            continue
        if row["state"] != "tested_ok" or lang in result:
            raise ValueError("missing or duplicate storm worker")
        i, j, count = row["batch"], row["first_stroke"], row["strokes"]
        if not all(type(x) is int and 0 <= x <= 100 for x in (i, j, count)):
            raise ValueError("invalid layer range")
        name = f"batch-{i:02d}.json"
        record = meta["batches"][i]
        if record["file"] != name or not isinstance(record["sha256"], str):
            raise ValueError("invalid batch metadata")
        scene = read(name, record["sha256"])
        if [scene["width"], scene["height"]] != meta["grid"]:
            raise ValueError("inconsistent grid")
        strokes = scene["strokes"][j:j+count]
        canonical = json.dumps(strokes, sort_keys=True, separators=(",", ":")).encode()
        if len(strokes) != count or hashlib.sha256(canonical).hexdigest() != row["stroke_sha256"]:
            raise ValueError("layer checksum mismatch")
        result[lang] = strokes
    if len(result) != 3:
        raise ValueError("expected Fortran, PHP and SQL")
    return result


def sample(pack, seconds, flash_at=0.0):
    """Sample without running compilers. flash_at and seconds are on the same clock."""
    _time(seconds)
    _time(flash_at)
    strength, paths = light_paths(pack["php"], max(0, seconds-flash_at))
    return {"rain": rain_lines(pack["sql"], seconds),
            "waves": wave_offsets(pack["fortran"], seconds),
            "lightning": paths, "strength": 0.0 if seconds < flash_at else strength}
