"""Export a selected StoryCanvas branch as FFmpeg chapter metadata."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile

from .production_chapters import _escape, titles
from .storycanvas import storycanvas_compile


_REQUIRED = {"title", "nodes", "edges", "duration_s"}
_OPTIONAL = {"captions", "canvas"}
_INVALID = ("in_cycle", "duplicate_nodes", "duplicate_edges", "unknown_node_kinds",
            "unknown_edge_kinds", "unknown_endpoints", "self_loops", "no_start")


def route_chapters(scene, route):
    """Rebase only the selected start-to-end path, not a topological listing."""
    if not isinstance(scene, dict) or not _REQUIRED <= scene.keys() <= _REQUIRED | _OPTIONAL:
        raise ValueError("expected a StoryCanvas compiler scene")
    for key, limit in (("nodes", 128), ("edges", 512), ("captions", 512)):
        rows = scene.get(key, [])
        if rows is not None and (not isinstance(rows, list) or len(rows) > limit):
            raise ValueError(f"invalid or too many {key}")
    if not isinstance(route, list) or not 3 <= len(route) <= 128 or any(
            not isinstance(item, str) or not item for item in route
    ) or len(set(route)) != len(route):
        raise ValueError("route must list unique node IDs from start to end")
    plan = storycanvas_compile(**scene)
    if any(plan["stats"][field] for field in _INVALID):
        raise ValueError("resolve StoryCanvas graph diagnostics before exporting")
    nodes = {node["id"]: node for node in plan["nodes"]}
    if any(node_id not in nodes for node_id in route):
        raise ValueError("route names an undeclared node")
    if nodes[route[0]]["kind"] != "start" or nodes[route[-1]]["kind"] != "end":
        raise ValueError("route must begin at a start node and finish at an end node")
    pairs = {(e["from"], e["to"]) for e in plan["edges"]
             if e["kind"] in {"flow", "branch", "merge"}}
    if any(pair not in pairs for pair in zip(route, route[1:])):
        raise ValueError("route must follow declared flow, branch, or merge edges")
    elapsed, chapters = 0, []
    for index, node_id in enumerate(route):
        node = nodes[node_id]
        kind, duration = node["kind"], node["duration_s"]
        if kind in {"shot", "scene"}:
            duration_ms = round(1000 * duration)
            if duration_ms < 1 or abs(duration_ms / 1000 - duration) > 1e-9:
                raise ValueError("each shot or scene needs a positive whole-millisecond duration")
            chapters.append({"node_id": node_id, "title": node["label"],
                             "start_ms": elapsed, "end_ms": elapsed + duration_ms})
            elapsed += duration_ms
        elif duration or (0 < index < len(route)-1 and kind != "decision"):
            raise ValueError("only zero-duration start, decision, and end nodes are editorial markers")
    if not chapters or elapsed / 1000 > plan["duration_s"] + 1e-9:
        raise ValueError("the route needs shots and cannot exceed the declared duration")
    titles([row["title"] for row in chapters], len(chapters))
    return chapters


def export_chapters(scene, route, output):
    output = Path(output)
    if output.suffix.lower() != ".ffmetadata" or output.exists() or output.is_symlink():
        raise ValueError("choose a new .ffmetadata file")
    chapters = route_chapters(scene, route)
    lines = [";FFMETADATA1"]
    for row in chapters:
        lines.extend(("[CHAPTER]", "TIMEBASE=1/1000", f"START={row['start_ms']}",
                      f"END={row['end_ms']}", "title=" + _escape(row["title"])))
    payload = ("\n".join(lines) + "\n").encode("utf-8")
    with tempfile.TemporaryDirectory(prefix=".story-route-", dir=output.parent) as directory:
        preview = Path(directory, "chapters.ffmetadata")
        preview.write_bytes(payload)
        os.link(preview, output)
    return chapters


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path, help="JSON containing scene and route")
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.job.open("rb") as file:
            raw = file.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("job JSON exceeds 1 MiB")
        job = json.loads(raw)
        if not isinstance(job, dict) or set(job) != {"scene", "route"}:
            raise ValueError("expected a scene and route in the job")
        chapters = export_chapters(job["scene"], job["route"], args.output)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"storycanvas-route: {exc}\n")
    print(json.dumps(chapters, ensure_ascii=False))


if __name__ == "__main__":
    main()
