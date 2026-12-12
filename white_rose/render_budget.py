"""Estimate remaining render time from measured samples of each final-quality shot."""
import argparse
import json
from pathlib import Path

LIMIT_MS = 30 * 24 * 60 * 60 * 1000

def _int(value, label, lo, hi):
    if type(value) is not int or not lo <= value <= hi:
        raise ValueError(f"{label}: expected an integer from {lo} to {hi}")
    return value

def _label(value, name):
    if not isinstance(value, str) or not value.strip() or len(value) > 180:
        raise ValueError(f"{name}: expected a nonempty string up to 180 chars")
    return value

def plan_render_budget(job):
    """Return a sequential estimate; missing or stale samples fail explicitly."""
    if not isinstance(job, dict):
        raise ValueError("expected a JSON object")
    budget = _int(job.get("budget_ms"), "budget_ms", 1, LIMIT_MS)
    setup = _int(job.get("overhead_ms", 0), "overhead_ms", 0, LIMIT_MS)
    margin = _int(job.get("margin_pct", 25), "margin_pct", 0, 400)
    profile = _label(job.get("profile"), "profile")
    shots = job.get("shots")
    if not isinstance(shots, list) or not 1 <= len(shots) <= 100:
        raise ValueError("expected 1 to 100 shots")
    ids, rows = set(), []
    for shot in shots:
        if not isinstance(shot, dict):
            raise ValueError("expected a shot object")
        name = _label(shot.get("id"), "shot id")
        if name in ids:
            raise ValueError(f"duplicate shot: {name}")
        ids.add(name)
        start = _int(shot.get("first"), "first", -1000000, 1000000)
        end = _int(shot.get("last"), "last", start, min(1000000, start + 99999))
        expected = {start, (start + end) // 2, end}
        samples = shot.get("samples")
        if not isinstance(samples, list) or not len(expected) <= len(samples) <= 100:
            raise ValueError(f"{name}: sample first, middle and last frames")
        timings = {}
        for sample in samples:
            if not isinstance(sample, dict) or sample.get("profile") != profile:
                raise ValueError(f"{name}: each sample must use the requested render profile")
            frame = _int(sample.get("frame"), "sample frame", start, end)
            if frame in timings:
                raise ValueError(f"{name}: duplicate sample frame {frame}")
            timings[frame] = _int(sample.get("ms"), "sample ms", 1, LIMIT_MS)
        if not expected <= timings.keys():
            raise ValueError(f"{name}: sample first, middle and last frames")
        count = end - start + 1
        peak = max(timings.values())
        per_frame = (peak * (100 + margin) + 99) // 100
        rows.append({"id": name, "frame_count": count, "samples_used": len(timings),
                     "slowest_sample_ms": peak, "estimated_ms": per_frame * count})
    estimate = setup + sum(row["estimated_ms"] for row in rows)
    return {"schema": "white-rose.render-budget.v1", "profile": profile, "shots": rows,
            "estimated_ms": estimate, "budget_ms": budget, "margin_pct": margin,
            "overhead_ms": setup, "remaining_budget_ms": budget - estimate,
            "fits_budget": estimate <= budget,
            "estimate_only": True}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args(argv)
    try:
        job = json.loads(args.job.read_text(encoding="utf-8"))
        report = plan_render_budget(job)
        with args.report.open("x", encoding="utf-8") as output:
            json.dump(report, output, ensure_ascii=False, indent=2)
            output.write("\n")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    return 0 if report["fits_budget"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
