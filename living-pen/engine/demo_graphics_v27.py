"""Demo: graphics_v27 showcase — render every graphics feature wrapper to a
standalone SVG file.

Run:  python3 demo_graphics_v27.py
Out:  film_demo_out/graphics_showcase/<op>.svg (one per feature, 960x540)
      film_demo_out/graphics_showcase/showcase_manifest.json

Why this demo exists (audit 2026-12-07): the 11 per-feature wrappers in
graphics_v27.py (shape_morph, draw_on, neon_glow, textures, particles_svg,
data_viz, route_map, explainer_diagram, retro_pixel, ui_mock, brand_reveal)
plus svg_document were dead code — nothing in the engine called them; the
live paths are render_layer() (used by studio_v27) and run()/OPS. This demo
wires them into a real production path: one standalone, previewable SVG per
feature, each rendered twice to prove determinism, with a manifest carrying
the sha256 of every file. It also emits the SMIL animated exports (draw_on one-shot, shape_morph
looping, neon_glow flicker, route_map journey) — self-contained animated
files an <img> or a README can play — each certified before it is written.
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from graphics_v27 import (animated_svg_export, brand_reveal,
                          certify_animated_svg, data_viz, draw_on,
                          explainer_diagram, neon_glow, particles_svg,
                          retro_pixel, route_map, shape_morph, svg_document,
                          textures, ui_mock)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "film_demo_out", "graphics_showcase")

# op -> (wrapper, params, t, background). Params are the feature defaults
# except textures, whose overlays are OFF by default (empty fragment) — the
# showcase names three overlays so the file shows something.
SHOWCASE = [
    ("shape_morph", shape_morph, {}, 1.0, "#ffffff"),
    ("draw_on", draw_on, {}, 1.0, "#ffffff"),
    ("neon_glow", neon_glow, {}, 1.0, "#101018"),
    ("textures", textures, {"overlays": ["grain", "paper", "vignette"]}, 0.0, "#ffffff"),
    ("particles_svg", particles_svg, {}, 1.0, "#ffffff"),
    ("data_viz", data_viz, {}, 1.0, "#ffffff"),
    ("route_map", route_map, {}, 2.0, "#ffffff"),
    ("explainer_diagram", explainer_diagram, {}, 3.0, "#ffffff"),
    ("retro_pixel", retro_pixel, {}, 1.0, "#ffffff"),
    ("ui_mock", ui_mock, {}, 1.5, "#ffffff"),
    ("brand_reveal", brand_reveal, {}, 1.6, "#ffffff"),
]

WIDTH, HEIGHT = 960, 540


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    entries = []
    for op, fn, params, t, background in SHOWCASE:
        first = fn(dict(params), t, WIDTH, HEIGHT)
        second = fn(dict(params), t, WIDTH, HEIGHT)
        deterministic = first == second
        if not deterministic:
            raise AssertionError(f"{op}: second render differs from the first")
        if not first:
            raise AssertionError(f"{op}: empty fragment (check params)")
        doc = svg_document(first, WIDTH, HEIGHT, background=background)
        path = os.path.join(OUT_DIR, f"{op}.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(doc)
        with open(path, "rb") as fh:
            digest = _sha256(fh.read())
        entries.append({"op": op, "t": t, "params": params,
                        "background": background, "file": f"{op}.svg",
                        "bytes": len(doc.encode("utf-8")),
                        "sha256": digest, "deterministic": deterministic})
        print(f"{op}: {len(doc.encode('utf-8'))} bytes sha256 {digest[:12]}... deterministic")
    # Animated SMIL exports (svg-animations study, 2026-12-07): the same
    # features as self-contained animated files, each certified before it
    # is written. draw_on is a one-shot draw; shape_morph loops seamlessly;
    # neon_glow flickers on a dark ground; route_map rides the journey.
    animated = []
    for op, loop, background in (("draw_on", False, None),
                                 ("shape_morph", True, None),
                                 ("neon_glow", False, "#101018"),
                                 ("route_map", False, None)):
        doc = animated_svg_export(op, {}, width=WIDTH, height=HEIGHT,
                                  loop=loop, background=background)
        second = animated_svg_export(op, {}, width=WIDTH, height=HEIGHT,
                                     loop=loop, background=background)
        if doc != second:
            raise AssertionError(f"{op}: animated export is not deterministic")
        report = certify_animated_svg(doc, op, {}, width=WIDTH, height=HEIGHT)
        if not report["ok"]:
            raise AssertionError(f"{op}: certification failed: {report['failures']}")
        path = os.path.join(OUT_DIR, f"{op}_animated.svg")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(doc)
        with open(path, "rb") as fh:
            digest = _sha256(fh.read())
        animated.append({"op": op, "loop": loop, "file": f"{op}_animated.svg",
                         "bytes": len(doc.encode("utf-8")), "sha256": digest,
                         "certified": report["ok"], "animates": report["animates"],
                         "loop_seamless": report["loop_seamless"],
                         "checks": report["checks"]})
        print(f"{op}_animated: {len(doc.encode('utf-8'))} bytes sha256 {digest[:12]}... certified")
    manifest = {"showcase": entries, "animated": animated, "count": len(entries),
                "width": WIDTH, "height": HEIGHT}
    manifest_path = os.path.join(OUT_DIR, "showcase_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2)
    print("wrote", manifest_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
