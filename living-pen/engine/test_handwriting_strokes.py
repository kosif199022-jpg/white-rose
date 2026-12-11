"""Tests for handwriting_strokes (tegaki skeleton-stroke model).

Run: python3 test_handwriting_strokes.py (via the shared runner below).
"""
import hashlib
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_pipeline import stroke_reveal_time_plan
from handwriting_strokes import (
    _ease,
    bundle_to_reveal_rows,
    extract_handwriting_strokes,
    handwriting_check,
    handwriting_frame,
    handwriting_report,
    handwriting_timeline,
    is_arabic_text,
    rasterize_text,
    render_handwriting_frame,
    resolve_font,
    skeletonize,
    trace_skeleton,
)


def _bundle(text="السلام"):
    return extract_handwriting_strokes(text)


def _timeline(bundle=None):
    return handwriting_timeline(bundle or _bundle())


def test_amiri_font_resolves():
    path, name = resolve_font()
    assert os.path.isfile(path)
    assert name.lower().startswith("amiri")


def test_arabic_detected_rtl():
    assert is_arabic_text("السلام") is True
    assert is_arabic_text("Salam") is False
    b = _bundle("السلام")
    assert b["rtl"] is True
    assert b["font"].lower().startswith("amiri")
    assert b["ink_px"] > 5000


def test_arabic_renders_joined():
    # Raqm shaping joins the letters: 6 letters become a handful of
    # connected components, not 6 isolated glyphs.
    rast = rasterize_text("السلام")
    assert rast["ink_px"] > 5000
    b = _bundle("السلام")
    assert 2 <= len(b["strokes"]) <= 40


def test_skeleton_is_thin():
    rast = rasterize_text("السلام")
    skel = skeletonize(rast["bitmap"])
    assert skel.any()
    # A 1px skeleton carries far fewer pixels than the filled glyphs.
    assert skel.sum() < 0.20 * rast["ink_px"]
    assert skel.sum() > 100


def test_trace_endpoints_on_skeleton():
    rast = rasterize_text("السلام")
    skel = skeletonize(rast["bitmap"])
    polys = trace_skeleton(skel)
    assert len(polys) >= 2
    total_len = 0.0
    for poly in polys:
        assert len(poly) >= 2
        for x, y in (poly[0], poly[-1]):
            xi, yi = int(round(x)), int(round(y))
            near = skel[max(0, yi - 1):yi + 2, max(0, xi - 1):xi + 2]
            assert near.any(), "polyline endpoint off the skeleton"
        total_len += sum(float(np.hypot(b[0] - a[0], b[1] - a[1]))
                         for a, b in zip(poly, poly[1:]))
    assert total_len > 0.5 * skel.sum()


def test_widths_in_range():
    b = _bundle()
    for s in b["strokes"]:
        assert len(s["widths"]) == len(s["points"])
        assert min(s["widths"]) >= 1.0
        assert max(s["widths"]) <= b["size"]


def test_rtl_order_arabic_ltr_order_latin():
    b = _bundle("السلام")
    xs = [s["centroid"][0] for s in b["strokes"]]
    assert xs[0] > xs[-1], "Arabic must start at the right"
    latin = _bundle("Salam")
    assert latin["rtl"] is False
    xs = [s["centroid"][0] for s in latin["strokes"]]
    assert xs[0] < xs[-1], "Latin must start at the left"


def test_timeline_monotonic_and_total():
    b = _bundle()
    t = _timeline(b)
    rows = t["strokes"]
    assert len(rows) == len(b["strokes"])
    assert rows[0]["start_s"] >= 0.0
    assert abs(rows[-1]["end_s"] - t["total_s"]) < 1e-9
    for a, bb in zip(rows, rows[1:]):
        assert bb["start_s"] >= a["start_s"]
        assert bb["end_s"] > bb["start_s"]


def test_dot_deferral():
    b = _bundle("بسم")
    dots = [s for s in b["strokes"] if s["kind"] == "dot"]
    assert len(dots) >= 1, "بسم must carry at least one dot stroke"
    t = _timeline(b)
    rows = {r["id"]: r for r in t["strokes"]}
    for d in dots:
        mains = [rows[o["id"]] for o in b["strokes"]
                 if o["kind"] != "dot"
                 and o["word_index"] == d["word_index"]]
        assert rows[d["id"]]["start_s"] >= max(r["end_s"] for r in mains)


def test_frame_pure_function_of_t():
    b = _bundle()
    t = _timeline(b)
    assert handwriting_frame(b, t, 1.0) == handwriting_frame(b, t, 1.0)
    before = handwriting_frame(b, t, -5.0)["progress"]
    assert all(v == 0.0 for v in before.values())
    after = handwriting_frame(b, t, t["total_s"] + 5.0)["progress"]
    assert all(v == 1.0 for v in after.values())


def test_frame_progress_monotonic_in_t():
    b = _bundle()
    t = _timeline(b)
    longest = max(t["strokes"], key=lambda r: r["duration_s"])
    a = handwriting_frame(b, t, longest["start_s"]
                          + 0.25 * longest["duration_s"])["progress"]
    c = handwriting_frame(b, t, longest["start_s"]
                          + 0.75 * longest["duration_s"])["progress"]
    assert 0.0 < a[longest["id"]] < c[longest["id"]] < 1.0


def test_easing_shapes():
    assert _ease("linear", 0.25) == 0.25
    assert _ease("ease-in-out-cubic", 0.25) < 0.25
    assert _ease("ease-in-out-cubic", 0.75) > 0.75
    assert _ease("ease-in-out-cubic", 0.0) == 0.0
    assert _ease("ease-in-out-cubic", 1.0) == 1.0
    try:
        _ease("no-such-easing", 0.5)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown easing did not raise")


def test_empty_text_raises():
    for bad in ("", "   ", "\n"):
        try:
            extract_handwriting_strokes(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("empty text did not raise: %r" % bad)


def test_check_catches_bad_timeline():
    b = _bundle()
    t = _timeline(b)
    assert handwriting_check(b, t)["ok"] is True
    broken = {"strokes": t["strokes"][:1], "total_s": t["total_s"],
              "easing": t["easing"]}
    bad = handwriting_check(b, broken)
    assert bad["ok"] is False
    assert bad["errors"]


def test_determinism():
    b1, b2 = _bundle(), _bundle()
    assert [(s["points"], s["widths"]) for s in b1["strokes"]] == \
           [(s["points"], s["widths"]) for s in b2["strokes"]]
    assert _timeline(b1) == _timeline(b2)


def test_render_frame_determinism_and_blank_start():
    b = _bundle()
    t = _timeline(b)
    a = render_handwriting_frame(b, t, 1.234)
    c = render_handwriting_frame(b, t, 1.234)
    assert hashlib.sha256(np.asarray(a).tobytes()).hexdigest() == \
        hashlib.sha256(np.asarray(c).tobytes()).hexdigest()
    blank = np.asarray(render_handwriting_frame(b, t, -1.0)).mean(axis=2)
    assert (blank < 200).sum() == 0
    done = np.asarray(render_handwriting_frame(b, t, t["total_s"])).mean(axis=2)
    assert (done < 200).sum() > 1000


def test_reveal_rows_tile_frame_budget():
    b = _bundle()
    rows = bundle_to_reveal_rows(b)
    assert len(rows) == len(b["strokes"])
    assert len({r["id"] for r in rows}) == len(rows)
    assert all(r["kind"] == "text" and r["pixels"] > 0 for r in rows)
    plan = stroke_reveal_time_plan(rows, total_frames=96)
    windows = plan["windows"]
    assert windows[0]["start_frame"] == 0
    assert windows[-1]["end_frame"] == 96
    assert all(nxt["start_frame"] == cur["end_frame"]
               for cur, nxt in zip(windows, windows[1:]))


def test_report_is_json_serialisable():
    import json

    b = _bundle()
    t = _timeline(b)
    report = handwriting_report(b, t)
    text = json.dumps(report, ensure_ascii=False)
    assert json.loads(text)["n_strokes"] == len(b["strokes"])
    assert report["check"]["ok"] is True


if __name__ == "__main__":
    import traceback
    names = [n for n in sorted(dir()) if n.startswith("test_")]
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
    print(f"{len(names) - failed}/{len(names)} passed")
    raise SystemExit(1 if failed else 0)
