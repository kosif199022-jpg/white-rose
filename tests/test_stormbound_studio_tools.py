"""Tests for the Stormbound V6 studio tools: plate_motion, delivery_report, scene_ar, package_project.

Run: PYTHONPATH=. python tests/test_stormbound_studio_tools.py
Uses a synthetic plate only (no real media).
"""
import json, os, subprocess, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "skills", "stormbound-v6", "scripts")
sys.path.insert(0, SCRIPTS)

import numpy as np  # noqa: E402

try:
    import cv2  # noqa: F401
    HAVE_CV2 = True
except ImportError:
    HAVE_CV2 = False

import delivery_report  # noqa: E402
import scene_ar  # noqa: E402


def synthetic_project(d):
    import cv2
    img = np.zeros((400, 240, 3), np.uint8)
    img[:200] = (200, 150, 90)
    img[200:] = (120, 80, 40)
    cv2.circle(img, (120, 120), 30, (40, 200, 250), -1)
    cv2.ellipse(img, (120, 300), (14, 7), 0, 0, 360, (250, 250, 250), -1)  # an "eye"
    cv2.circle(img, (120, 300), 4, (20, 20, 20), -1)
    cv2.imwrite(os.path.join(d, "plate.png"), img)
    spec = {"size": [120, 200], "fps": 10, "over": 1.1,
            "shots": [{"plate": "plate.png", "frames": 6, "camera": {"zoom": [1, 1.05]},
                       "masks": {"water": {"poly": [[[0, 200], [240, 200], [240, 400], [0, 400]]], "blur": 4}},
                       "deform": [{"op": "water", "mask": "water", "y0": 200, "y1": 400, "amp": 2},
                                  {"op": "blink", "c": [120, 300], "r": [14, 7], "frames": [3]}],
                       "track": {"eye": [120, 300]}},
                      {"plate": "plate.png", "frames": 6, "camera": {"zoom": [1.05, 1.0], "shake": 1.0},
                       "overlays": [{"op": "glow", "at": [120, 120], "r": 30, "a": 0.3}]}],
            "transitions": [{"at": 6, "type": "dissolve", "frames": 4}]}
    with open(os.path.join(d, "spec.json"), "w") as fh:
        json.dump(spec, fh)
    return os.path.join(d, "spec.json")


def test_plate_motion_deterministic_and_blink():
    if not HAVE_CV2:
        print("skip: opencv missing")
        return
    import plate_motion as pm
    with tempfile.TemporaryDirectory() as d:
        spec = pm.load_spec(synthetic_project(d))
        assert pm.validate(spec) == [], pm.validate(spec)
        film = pm.Film(spec)
        a, b = film.frame(2), film.frame(2)
        assert a.shape == (200, 120, 3) and (a == b).all(), "frame must be a pure function of its index"
        # blink: at frame 3 the dark pupil row is covered by lid skin and no row folds
        sh = film.shot(0)
        dx, dy = sh.fields(3, 3)
        col = 120
        src = sh.YY[:, col] - dy[:, col]
        assert np.all(np.diff(src) >= -1e-3), "blink mapping must be monotonic (regression: eye fold rings)"
        assert sh.shade is not None and sh.shade.min() < 0.9, "lash line expected while closing"
        # dissolve frame differs from both neighbours
        assert not (film.frame(5) == film.frame(4)).all()


def test_plate_motion_validate_catches_errors():
    if not HAVE_CV2:
        return
    import plate_motion as pm
    with tempfile.TemporaryDirectory() as d:
        p = synthetic_project(d)
        s = json.load(open(p))
        s["shots"][0]["deform"].append({"op": "teleport"})
        s["shots"][0]["deform"].append({"op": "sway", "mask": "nope", "base_y": 1, "height": 1, "amp": 1})
        s["transitions"].append({"at": 3, "type": "wipe"})
        json.dump(s, open(p, "w"))
        errs = pm.validate(pm.load_spec(p))
        joined = " ".join(errs)
        assert "teleport" in joined and "nope" in joined and "wipe" in joined and "boundary" in joined, errs


def test_value_forms():
    import plate_motion as pm
    spec = {"fps": 10, "_curves": {"body": {"frames": [{"breath": 0.5}] * 5}}}
    assert pm.val(spec, {"curve": "breath", "scale": 2}, 3, 3, 5) == 1.0
    assert abs(pm.val(spec, {"ramp": [0, 10]}, 0, 4, 5) - 10) < 1e-9
    assert abs(pm.val(spec, {"arch": [-10, 0.5]}, 0, 1, 5) - (-10 * np.sin(np.pi * 0.5))) < 1e-9
    assert pm.val(spec, [1, 2, {"sin": [0, 1, 0]}], 0, 0, 5) == 3.0
    assert pm.val(spec, {"pulse": [10], "scale": 1}, 0, 0, 5) == 0.0


def test_delivery_report_requires_evidence():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "curve.json"), "w").write("[1,2,3]")
        man = {"result": {"width": 1080, "height": 1920, "fps": 30, "frames": 30, "duration": 1},
               "tools": [{"name": "Ruby", "group": "jp", "role": "camera", "version": "3.3", "artifact": "curve.json"},
                         {"name": "Tonyu2", "group": "jp", "role": "gait"},
                         {"name": "Lua", "group": "world", "role": "wings", "version": "5.4", "artifact": "missing.json"}]}
        text, used, demoted = delivery_report.build(man, d)
        assert [t["name"] for t in used] == ["Ruby"]
        assert {x["name"] for x in demoted} == {"Tonyu2", "Lua"}
        assert "لم تُستخدم" in text and "Tonyu2" in text.split("لم تُستخدم")[1]
        assert "Tonyu2" not in text.split("اشتغلت فعلًا")[1].split("لم تُستخدم")[0]


def test_scene_ar_parses_owner_example():
    text = """مشهد "الوردة البيضاء"
المكان غابة
الوقت الغروب
الطقس مطر خفيف
الشخصية محمود
    امشِ ٥ خطوات
    انظر إلى الأرض
    التقط الوردة باليد اليمنى
    ابتسم
الكاميرا
    اقترب تدريجيا
    در حول الشخصية 90 درجة
الإضاءة
    ذهبية ناعمة
المدة 15 ثانية
الجودة 4K"""
    p = scene_ar.parse(text)
    assert p["title"] == "الوردة البيضاء" and p["time"]["tag"] == "sunset"
    assert p["weather"]["tag"] == "rain" and p["weather"]["strength"] == "light"
    acts = p["characters"][0]["actions"]
    assert acts[0]["class"] == "walk" and acts[0]["units"] == 5  # Arabic-Indic digits
    assert abs(acts[-1]["to"] - 15.0) < 0.02
    assert p["camera"][1]["class"] == "orbit" and p["camera"][1]["degrees"] == 90
    assert p["size"]["wh"] == [3840, 2160] and p["light"][0]["warm"]
    assert p["can_render_now"] is False and any("skeletal" in b for b in p["blocked"])
    assert all(a["words"] for a in acts), "original words must be kept"


def test_package_refuses_fonts_and_media():
    import package_project
    with tempfile.TemporaryDirectory() as d:
        proj = os.path.join(d, "p")
        os.makedirs(proj)
        for n, c in (("spec.json", "{}"), ("x.ttf", "font"), ("face.png", "img"), ("settings.json", "{}")):
            open(os.path.join(proj, n), "w").write(c)
        out = os.path.join(d, "o.zip")
        package_project.main(["x", proj, out])
        names = zipfile.ZipFile(out).namelist()
        assert "spec.json" in names and "SHA256SUMS" in names and "run.sh" in names and "setup.sh" in names
        assert "x.ttf" not in names and "face.png" not in names and "settings.json" not in names


def test_nadesiko_counter_regression():
    """「対象」 stays 0 inside 「AからBまで繰り返す」; a named counter must be used."""
    import jp_runtime
    exe = jp_runtime.which_nako()
    if not exe:
        print("skip: nadesiko not installed")
        return
    with tempfile.TemporaryDirectory() as d:
        s = os.path.join(d, "t.nako3")
        open(s, "w", encoding="utf-8").write("iを0から2まで繰り返す\n  iを表示\nここまで\n")
        out = subprocess.run([exe, s], capture_output=True, text=True, timeout=60).stdout.split()
        assert out == ["0", "1", "2"], out


if __name__ == "__main__":
    fails = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e))
    sys.exit(1 if fails else 0)
