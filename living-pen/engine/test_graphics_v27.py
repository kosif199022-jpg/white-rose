"""Tests for graphics_v27 — the per-feature SVG wrappers and svg_document.

Run: python3 test_graphics_v27.py

Audit 2026-12-07: these wrappers (shape_morph, draw_on, neon_glow, textures,
particles_svg, data_viz, route_map, explainer_diagram, retro_pixel, ui_mock,
brand_reveal) plus svg_document were dead code — nothing called them. The
showcase demo (demo_graphics_v27.py) wires them into a real path; these
tests pin the contract: every wrapper returns a real SVG fragment, renders
deterministically, rejects bad input, and svg_document wraps fragments into
a standalone document that parses as XML. The SMIL export tests pin the
animated form: draw_on / shape_morph / neon_glow / route_map export to
self-contained animated SVGs whose every value matches the module's own
measured geometry, and certify_animated_svg refuses tampered values,
scripts and external hrefs.
"""
import os
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from graphics_v27 import (animated_svg_export, brand_reveal,
                          certify_animated_svg, data_viz, draw_on,
                          explainer_diagram, neon_glow, particles_svg,
                          retro_pixel, route_map, shape_morph, svg_document,
                          textures, ui_mock)

WRAPPERS = [
    ("shape_morph", shape_morph, {}, 1.0),
    ("draw_on", draw_on, {}, 1.0),
    ("neon_glow", neon_glow, {}, 1.0),
    ("textures", textures, {"overlays": ["grain", "paper", "vignette"]}, 0.0),
    ("particles_svg", particles_svg, {}, 1.0),
    ("data_viz", data_viz, {}, 1.0),
    ("route_map", route_map, {}, 2.0),
    ("explainer_diagram", explainer_diagram, {}, 3.0),
    ("retro_pixel", retro_pixel, {}, 1.0),
    ("ui_mock", ui_mock, {}, 1.5),
    ("brand_reveal", brand_reveal, {}, 1.6),
]


def _expect_value_error(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("ValueError not raised")


def test_each_wrapper_returns_svg_fragment():
    for op, fn, params, t in WRAPPERS:
        svg = fn(dict(params), t, 960, 540)
        assert isinstance(svg, str) and svg, f"{op}: empty fragment"
        assert svg.lstrip().startswith("<"), f"{op}: fragment is not markup"
        assert "<g" in svg or "<rect" in svg or "<path" in svg or "<text" in svg, \
            f"{op}: fragment has no drawing element"


def test_textures_off_by_default_returns_empty():
    # Overlays are OFF unless named: the default render is an empty fragment.
    assert textures({}, 0.0, 960, 540) == ""


def test_textures_rejects_unknown_overlay():
    _expect_value_error(lambda: textures({"overlays": ["nope"]}, 0.0, 960, 540))


def test_wrappers_are_deterministic():
    for op, fn, params, t in WRAPPERS:
        first = fn(dict(params), t, 960, 540)
        second = fn(dict(params), t, 960, 540)
        assert first == second, f"{op}: second render differs"


def test_wrapper_rejects_negative_t():
    _expect_value_error(lambda: shape_morph({}, -1.0, 960, 540))


def test_wrapper_rejects_unknown_param():
    _expect_value_error(lambda: shape_morph({"bogus": 1}, 1.0, 960, 540))


def test_neon_glow_param_override_reaches_output():
    svg = neon_glow({"text": "PEN"}, 1.0, 960, 540)
    assert "PEN" in svg


def test_svg_document_wraps_and_parses():
    frag = shape_morph({}, 1.0, 960, 540)
    doc = svg_document(frag, 960, 540)
    root = ET.fromstring(doc)
    assert root.tag.endswith("svg")
    assert root.get("width") == "960" and root.get("height") == "540"
    assert frag in doc


def test_svg_document_background_rect():
    doc = svg_document("<rect/>", 960, 540, background="#ffffff")
    assert 'fill="#ffffff"' in doc
    doc_plain = svg_document("<rect/>", 960, 540)
    assert 'fill="#ffffff"' not in doc_plain


def test_svg_document_rejects_non_string_fragment():
    _expect_value_error(lambda: svg_document(42, 960, 540))


def test_svg_document_rejects_bad_canvas():
    _expect_value_error(lambda: svg_document("<rect/>", 0, 540))
    _expect_value_error(lambda: svg_document("<rect/>", 960, -5))


# --- SMIL animated export (svg-animations study, 2026-12-07) ---------------

def test_animated_export_draw_on_certifies():
    doc = animated_svg_export("draw_on", {}, width=960, height=540)
    root = ET.fromstring(doc)
    assert root.tag.endswith("svg")
    assert root.get("viewBox") == "0 0 960 540"
    report = certify_animated_svg(doc, "draw_on", {}, width=960, height=540)
    assert report["ok"], report["failures"]
    assert report["animates"] == 2  # the default path has two subpaths
    assert report["loop_seamless"] is None


def test_animated_export_draw_on_values_match_measured_lengths():
    doc = animated_svg_export("draw_on", {}, width=960, height=540)
    root = ET.fromstring(doc)
    parents = {c: p for p in root.iter() for c in p}
    anims = [el for el in root.iter() if el.tag.endswith("animate")]
    assert len(anims) == 2
    first, second = anims
    # The two subpath windows tile the 2 s duration with no gap or overlap.
    assert second.get("begin") == first.get("dur")
    total = float(first.get("dur")[:-1]) + float(second.get("dur")[:-1])
    assert abs(total - 2.0) < 0.02  # begin/dur are _fmt-rounded to 2 decimals
    # Every animate starts exactly at its path's measured length + 1 px
    # (the dasharray padding) and ends fully drawn (offset 1).
    for el in anims:
        path = parents[el]
        dash = path.get("stroke-dasharray").split()[0]
        vals = el.get("values").split(";")
        assert vals[0] == dash, f"first value {vals[0]} != measured {dash}"
        assert vals[-1] == "1"
        assert len(vals) == 9
        assert el.get("keyTimes").split(";") == [
            "0", "0.125", "0.25", "0.375", "0.5",
            "0.625", "0.75", "0.875", "1"]


def test_animated_export_draw_on_loop_refused():
    _expect_value_error(lambda: animated_svg_export("draw_on", {}, loop=True))


def test_animated_export_shape_morph_loop_seamless():
    doc = animated_svg_export("shape_morph", {}, width=960, height=540, loop=True)
    report = certify_animated_svg(doc, "shape_morph", {}, width=960, height=540)
    assert report["ok"], report["failures"]
    assert report["loop_seamless"] is True
    root = ET.fromstring(doc)
    anim = next(el for el in root.iter() if el.tag.endswith("animate"))
    assert anim.get("repeatCount") == "indefinite"
    vals = anim.get("values").split(";")
    assert vals[0] == vals[-1]  # returns to the first shape
    assert vals[0] != vals[1]


def test_animated_export_shape_morph_one_shot_freezes():
    doc = animated_svg_export("shape_morph", {}, width=960, height=540, loop=False)
    report = certify_animated_svg(doc, "shape_morph", {}, width=960, height=540)
    assert report["ok"], report["failures"]
    root = ET.fromstring(doc)
    anim = next(el for el in root.iter() if el.tag.endswith("animate"))
    assert anim.get("repeatCount") is None
    assert anim.get("fill") == "freeze"


def test_animated_export_rejects_unsupported_op():
    _expect_value_error(lambda: animated_svg_export("textures", {}))
    _expect_value_error(lambda: certify_animated_svg("<svg/>", "textures", {}))


def test_animated_export_is_deterministic():
    for op, loop in (("draw_on", False), ("shape_morph", True),
                     ("neon_glow", False), ("route_map", False)):
        assert animated_svg_export(op, {}, width=960, height=540, loop=loop) == \
            animated_svg_export(op, {}, width=960, height=540, loop=loop)


# --- SMIL animated export: neon_glow (svg-animations follow-up) -----------

def test_animated_export_neon_glow_certifies():
    doc = animated_svg_export("neon_glow", {}, width=960, height=540)
    root = ET.fromstring(doc)
    assert root.tag.endswith("svg")
    report = certify_animated_svg(doc, "neon_glow", {}, width=960, height=540)
    assert report["ok"], report["failures"]
    assert report["animates"] == 1  # one opacity animate on the lit text
    anim = next(el for el in root.iter() if el.tag.endswith("animate"))
    # Default 2 s at 12 Hz: one sampled value per flicker slot + the end state.
    assert len(anim.get("values").split(";")) == 25
    assert len(anim.get("keyTimes").split(";")) == 25
    assert anim.get("calcMode") == "discrete"  # the value holds for a whole slot
    assert anim.get("begin") == "0s" and anim.get("dur") == "2s"
    # The sign starts dark: at t=0 the power-on flicker has not lit yet.
    assert anim.get("values").split(";")[0] == "0.08"
    # The tube stays fully visible: no animate hangs on the tube text, and
    # the tube element keeps no baked opacity of its own.
    assert doc.count("<animate ") == 1


def test_animated_export_neon_glow_broken_letter():
    doc = animated_svg_export("neon_glow", {"text": "ROSE", "broken_letter": 1},
                              width=960, height=540)
    report = certify_animated_svg(doc, "neon_glow", {"text": "ROSE", "broken_letter": 1},
                                  width=960, height=540)
    assert report["ok"], report["failures"]
    assert report["animates"] == 2  # main text + broken letter tspan
    root = ET.fromstring(doc)
    parents = {c: p for p in root.iter() for c in p}
    anims = [el for el in root.iter() if el.tag.endswith("animate")]
    kinds = sorted(parents[el].tag.rsplit("}", 1)[-1] for el in anims)
    assert kinds == ["text", "tspan"]


def test_animated_export_neon_glow_loop_refused():
    _expect_value_error(lambda: animated_svg_export("neon_glow", {}, loop=True))


def test_certify_rejects_tampered_neon_values():
    doc = animated_svg_export("neon_glow", {}, width=960, height=540)
    root = ET.fromstring(doc)
    anim = next(el for el in root.iter() if el.tag.endswith("animate"))
    vals = anim.get("values").split(";")
    tampered = doc.replace(f'values="{anim.get("values")}"',
                           f'values="{";".join(["1"] + vals[1:])}"', 1)
    assert tampered != doc
    report = certify_animated_svg(tampered, "neon_glow", {}, width=960, height=540)
    assert not report["ok"]
    assert any("neon_glow.values" in f for f in report["failures"])


# --- SMIL animated export: route_map (svg-animations follow-up) ------------

def test_animated_export_route_map_certifies():
    doc = animated_svg_export("route_map", {}, width=960, height=540)
    root = ET.fromstring(doc)
    assert root.tag.endswith("svg")
    report = certify_animated_svg(doc, "route_map", {}, width=960, height=540)
    assert report["ok"], report["failures"]
    # 1 drawn-route dashoffset + 1 marker animateMotion + 2 city fades
    # (3 default stops, first always visible) + 2 pulse animates.
    assert report["animates"] == 6


def test_animated_export_route_map_motion_follows_fragment_head():
    doc = animated_svg_export("route_map", {}, width=960, height=540)
    root = ET.fromstring(doc)
    motion = next(el for el in root.iter() if el.tag.endswith("animateMotion"))
    points = motion.get("keyPoints").split(";")
    assert points[0] == "0" and points[-1] == "1"  # start -> destination
    assert len(points) == 9
    assert motion.get("keyTimes").split(";") == [
        "0", "0.125", "0.25", "0.375", "0.5",
        "0.625", "0.75", "0.875", "1"]
    assert motion.get("begin") == "0s" and motion.get("dur") == "4s"
    mpath = next(ch for ch in motion if ch.tag.endswith("mpath"))
    assert mpath.get("href").endswith("-route")
    # The drawn route starts fully hidden: first dashoffset == dasharray.
    parents = {c: p for p in root.iter() for c in p}
    draw = next(el for el in root.iter()
                if el.tag.endswith("animate")
                and el.get("attributeName") == "stroke-dashoffset")
    path = parents[draw]
    assert draw.get("values").split(";")[0] == path.get("stroke-dasharray").split()[0]
    assert draw.get("values").split(";")[-1] == "1"  # fully drawn at the end
    # The pulse ring keeps the fragment's 1.2 Hz period.
    pulse = next(el for el in root.iter()
                 if el.tag.endswith("animate") and el.get("attributeName") == "r")
    assert pulse.get("dur") == "0.83s" and pulse.get("repeatCount") == "indefinite"


def test_animated_export_route_map_loop_refused():
    _expect_value_error(lambda: animated_svg_export("route_map", {}, loop=True))


def test_certify_rejects_tampered_route_keypoints():
    doc = animated_svg_export("route_map", {}, width=960, height=540)
    root = ET.fromstring(doc)
    motion = next(el for el in root.iter() if el.tag.endswith("animateMotion"))
    pts = motion.get("keyPoints").split(";")
    tampered = doc.replace(f'keyPoints="{motion.get("keyPoints")}"',
                           f'keyPoints="{";".join(["0.5"] + pts[1:])}"', 1)
    assert tampered != doc
    report = certify_animated_svg(tampered, "route_map", {}, width=960, height=540)
    assert not report["ok"]
    assert any("motion_key_points" in f for f in report["failures"])


def test_certify_animate_motion_without_values_is_structural_ok():
    doc = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
           '<path id="p" d="M0 50 L100 50" fill="none" stroke="#000"/>'
           '<g><animateMotion dur="2s" begin="0s" fill="freeze" '
           'keyPoints="0;1" keyTimes="0;1" calcMode="linear">'
           '<mpath href="#p"/></animateMotion>'
           '<circle cx="0" cy="50" r="3" fill="#f00"/></g></svg>')
    report = certify_animated_svg(doc)
    assert report["ok"], report["failures"]
    # ... but an animateMotion with no mpath is refused.
    no_mpath = doc.replace("<mpath href=\"#p\"/>", "")
    report = certify_animated_svg(no_mpath)
    assert not report["ok"]
    assert any("mpath" in f for f in report["failures"])


def test_certify_rejects_tampered_draw_values():
    doc = animated_svg_export("draw_on", {}, width=960, height=540)
    root = ET.fromstring(doc)
    anim = next(el for el in root.iter() if el.tag.endswith("animate"))
    vals = anim.get("values").split(";")
    tampered = doc.replace(f'values="{anim.get("values")}"',
                           f'values="{vals[0]};99999;{";".join(vals[2:])}"', 1)
    assert tampered != doc
    report = certify_animated_svg(tampered, "draw_on", {}, width=960, height=540)
    assert not report["ok"]
    assert any("draw_on[0].values" in f for f in report["failures"])


def test_certify_rejects_script_and_external_href():
    doc = animated_svg_export("draw_on", {}, width=960, height=540)
    with_script = doc.replace("</svg>", "<script>alert(1)</script></svg>")
    report = certify_animated_svg(with_script)
    assert not report["ok"]
    assert any("no_script" in f for f in report["failures"])
    with_href = doc.replace("</svg>", '<a href="https://example.com"><rect/></a></svg>')
    report = certify_animated_svg(with_href)
    assert not report["ok"]
    assert any("no_external_href" in f for f in report["failures"])


def test_certify_morph_command_mismatch():
    doc = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
           '<path d="M0 0 L10 10 L20 0 Z" fill="#c8102e">'
           '<animate attributeName="d" values="M0 0 L10 10 L20 0 Z;M0 0 L10 10 Z" '
           'keyTimes="0;1" dur="2s" fill="freeze"/></path></svg>')
    report = certify_animated_svg(doc)
    assert not report["ok"]
    assert any("morph_commands" in f for f in report["failures"])


def test_certify_rejects_unparseable_svg():
    _expect_value_error(lambda: certify_animated_svg("<svg><oops"))


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
