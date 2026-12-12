"""Tests for white_rose.pathtrace (render.pathtrace)."""
import math
import struct

import pytest

from white_rose import pathtrace as pt


def test_vec_math():
    assert pt.vadd((1, 2, 3), (4, 5, 6)) == (5, 7, 9)
    assert pt.vdot((1, 0, 0), (0, 1, 0)) == 0
    assert pt.vcross((1, 0, 0), (0, 1, 0)) == (0, 0, 1)
    assert pt.vunit((0, 3, 0)) == (0, 1, 0)
    with pytest.raises(ValueError):
        pt.vunit((0, 0, 0))


def test_sphere_and_plane_hits():
    # head-on sphere: nearest root in front, far root when starting inside
    assert pt.hit_sphere((0, 0, -1), 0.5, (0, 0, 0), (0, 0, -1)) == pytest.approx(0.5)
    assert pt.hit_sphere((0, 0, 0), 1.0, (0, 0, 0), (0, 0, -1)) == pytest.approx(1.0)
    assert pt.hit_sphere((0, 0, 1), 0.5, (0, 0, 0), (0, 0, -1)) is None  # behind
    assert pt.hit_sphere((2, 0, -1), 0.5, (0, 0, 0), (0, 0, -1)) is None  # miss
    assert pt.hit_plane((0, -0.5, 0), (0, 1, 0), (0, 0, 0), (0, -1, 0)) == pytest.approx(0.5)
    assert pt.hit_plane((0, -0.5, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)) is None


def test_reflect_refract_schlick():
    assert pt.reflect((1, -1, 0), (0, 1, 0)) == (1, 1, 0)
    # straight through glass: direction unchanged
    bent = pt.refract((0, 0, -1), (0, 0, 1), 1 / 1.5)
    assert bent == pytest.approx((0, 0, -1))
    # glancing incidence reflects more than head-on
    assert pt.schlick_reflectance(0.0, 1 / 1.5) > pt.schlick_reflectance(1.0, 1 / 1.5)
    assert 0.0 < pt.schlick_reflectance(1.0, 1 / 1.5) < 0.1


def test_demo_scene_covers_materials():
    scene = pt.demo_scene()
    kinds = {o["material"]["kind"] for o in scene["objects"]}
    assert kinds == {"lambertian", "metal", "dielectric"}
    assert {o["type"] for o in scene["objects"]} == {"sphere", "plane"}


def test_render_is_deterministic_and_shaped():
    a = pt.render_scene(pt.demo_scene(), width=32, height=18, samples=4, seed=7)
    b = pt.render_scene(pt.demo_scene(), width=32, height=18, samples=4, seed=7)
    c = pt.render_scene(pt.demo_scene(), width=32, height=18, samples=4, seed=8)
    assert a["png_bytes"] == b["png_bytes"]
    assert a["png_bytes"] != c["png_bytes"]
    assert a["stats"]["primary_rays"] == 32 * 18 * 4
    assert a["stats"]["bounces"] > 0
    assert 0.0 < a["stats"]["mean_luminance"] < 1.0
    assert len(a["pixels"]) == 18 and len(a["pixels"][0]) == 32


def test_png_and_ppm_output(tmp_path):
    out = tmp_path / "demo.png"
    result = pt.render_scene(pt.demo_scene(), width=16, height=9, samples=2,
                             seed=1, out_path=out)
    data = out.read_bytes()
    assert result["path"] == str(out)
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (16, 9)
    ppm = pt.ppm_text(result["pixels"], 16, 9)
    assert ppm.startswith("P3\n16 9\n255\n")
    assert len(ppm.split()) == 4 + 16 * 9 * 3


def test_gamma_brightens_midtones():
    # linear 0.25 encodes to ~0.5 in gamma-2 space, not 0.25
    assert pt._to_byte(0.25) == pytest.approx(128, abs=2)
    assert pt._to_byte(0.0) == 0
    assert pt._to_byte(2.0) == 255


def test_validation_rejects_bad_input():
    with pytest.raises(ValueError):
        pt.render_scene({"objects": []})
    with pytest.raises(ValueError):
        pt.render_scene(pt.demo_scene(), width=0)
    bad = pt.demo_scene()
    bad["objects"][0]["material"] = {"kind": "mirror-magic"}
    with pytest.raises(ValueError):
        pt.render_scene(bad, width=8, height=8, samples=1)
    bad2 = pt.demo_scene()
    bad2["camera"]["lookat"] = bad2["camera"]["lookfrom"]
    with pytest.raises(ValueError):
        pt.render_scene(bad2, width=8, height=8, samples=1)
