"""كل لغات البرمجة في الوردة كقدرات (render.languages / render.language_layers).

الوردة تحمل 23 عاملًا أصليًا بلغات مختلفة تحت ``white_rose/workers``
(JavaScript وC وC++ وPerl وTcl وRuby وGo وRust وBash وAWK وJava وPython وjq
وTypeScript وLua وFennel وNadesiko وMETAFONT وMetaPost وPostScript وFortran وPHP وSQL). كانت
متاحة من خط الإنتاج فقط؛ هنا تصير قدرات يطلبها أي وكيل ذكاء عبر
``python -m white_rose run`` أو أداة MCP ``white_rose_run``.

- ``render.languages``: حالة كل لغة (البرنامج موجود أم لا)، و``test: true``
  يشغّل عامل كل لغة متاحة فعلًا ويعيد عدد الخطوط وبصمتها، فلا تُسمّى لغة
  «تعمل» إلا بعد تشغيلها.
- ``render.language_layers``: يبني مشهد رسم من 1–8 طبقات بلغات مختلفة
  وبذور، ويكتب ``scene.json`` ثم فيلم MP4 مرسوم إن طُلب ووُجد FFmpeg.

حد صريح: لا يثبّت أي مترجم أو مفسّر ولا ينزّل شيئًا، ويشغّل فقط العمال
المشحونة مع الوردة، لا كود المستخدم. Fennel وNadesiko يحتاجان ملفًا شخصيًا
اختياريًا موثّقًا في docs/MIGRATION-FENNEL-LAYER.md.
"""

import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from . import language_layers as _ll

CAPABILITY_STATES = "render.languages"
CAPABILITY_LAYERS = "render.language_layers"


def _out_dir(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("out_dir must be a folder path")
    out = Path(value).expanduser().resolve()
    if out.exists():
        if not out.is_dir() or any(out.iterdir()):
            raise ValueError("out_dir must be a new or empty folder; nothing is overwritten")
    else:
        out.mkdir(parents=True)
    return out


def states(payload):
    if not isinstance(payload, dict) or set(payload) - {"test", "languages", "seed"}:
        raise ValueError("payload accepts test?, languages[]?, seed?")
    test = payload.get("test", False)
    if not isinstance(test, bool):
        raise ValueError("test must be true or false")
    wanted = payload.get("languages")
    if wanted is not None and (not isinstance(wanted, list) or not wanted
                               or any(x not in _ll.WORKERS for x in wanted)):
        raise ValueError("languages must list bundled languages: " + ", ".join(_ll.WORKERS))
    seed = payload.get("seed", 11)
    if type(seed) is not int or not 0 <= seed <= 2**31 - 1:
        raise ValueError("seed must be a non-negative integer")
    rows = []
    for row in _ll.runtime_states():
        if wanted and row["language"] not in wanted:
            continue
        row = dict(row, worker=_ll.WORKERS[row["language"]][1])
        if test and row["state"] == "detected_not_tested":
            try:
                with tempfile.TemporaryDirectory(prefix="wr-lang-") as tmp:
                    _, report = _ll.make_scene({"width": 180, "height": 320, "layers": [
                        {"language": row["language"], "seed": seed}]}, tmp)
                row.update(state="tested_ok", strokes=report[0]["strokes"],
                           stroke_sha256=report[0]["stroke_sha256"])
            except (ValueError, OSError, subprocess.TimeoutExpired) as error:
                row.update(state="failed", error=str(error)[:300])
        if row["state"] not in ("tested_ok", "detected_not_tested"):
            hint = _ll.HOST_BIN.get(row["language"])
            if hint:
                row["host_variable"] = hint
                row["help"] = "docs/LANGUAGES.md"
            if row["language"] in ("nadesiko", "fennel"):
                row["profile_variable"] = (_ll.NADESIKO_ENV if row["language"] == "nadesiko"
                                           else _ll.FENNEL_ENV)
        rows.append(row)
    counts = {}
    for row in rows:
        counts[row["state"]] = counts.get(row["state"], 0) + 1
    return {"languages": rows, "total": len(rows), "counts": counts,
            "tested": test,
            "note": ("only rows marked tested_ok ran on this machine" if test else
                     "detected_not_tested means the program exists; run with test: true to prove it"),
            "next": "render.language_layers builds a drawing from several languages"}


def layers(payload):
    allowed = {"scene", "out_dir", "fps", "frames", "mp4"}
    if not isinstance(payload, dict) or set(payload) - allowed or "scene" not in payload:
        raise ValueError("payload needs scene; optional out_dir, fps, frames, mp4")
    mp4 = payload.get("mp4", False)
    if not isinstance(mp4, bool):
        raise ValueError("mp4 must be true or false")
    fps = payload.get("fps", 20)
    frames = payload.get("frames", 40)
    if type(fps) is not int or not 12 <= fps <= 30:
        raise ValueError("fps must be an integer 12..30")
    if type(frames) is not int or not 2 <= frames <= 120:
        raise ValueError("frames must be an integer 2..120")
    if mp4 and "out_dir" not in payload:
        raise ValueError("mp4 needs out_dir")
    out = _out_dir(payload["out_dir"]) if "out_dir" in payload else None
    with tempfile.TemporaryDirectory(prefix="wr-langscene-") as tmp:
        scene, reports = _ll.make_scene(payload["scene"], tmp)
    canonical = json.dumps(scene, sort_keys=True, separators=(",", ":")).encode()
    result = {"workers": reports, "strokes": len(scene["strokes"]),
              "size": [scene["width"], scene["height"]],
              "scene_sha256": hashlib.sha256(canonical).hexdigest()}
    if out is not None:
        scene_path = out / "scene.json"
        scene_path.write_text(json.dumps(scene), encoding="utf-8")
        result["scene"] = str(scene_path)
        if mp4:
            from . import local_draw
            src = out / "draw.json"
            src.write_text(json.dumps(dict(scene, fps=fps, frames=frames)), encoding="utf-8")
            dest = out / "language_layers.mp4"
            proof = local_draw.render(src, dest)
            result["mp4"] = str(dest)
            result["render"] = {k: v for k, v in proof.items() if isinstance(v, (int, float, str, bool))}
    return result


HANDLERS = {CAPABILITY_STATES: states, CAPABILITY_LAYERS: layers}
INFO = {
    CAPABILITY_STATES: ("حالة كل لغات البرمجة المسجّلة في الوردة، واختبار حقيقي اختياري يشغّل عامل كل لغة متاحة ويعيد بصمة خطوطه",
                        "test?, languages[]?, seed?"),
    CAPABILITY_LAYERS: ("رسم من طبقات بلغات برمجة مختلفة (1–8 لغات ببذور ونوافذ زمنية) إلى scene.json وفيلم MP4 مرسوم اختياري",
                        "scene{width, height, background?, layers[{language, seed, window?}]}, out_dir?, fps?, frames?, mp4?"),
}
