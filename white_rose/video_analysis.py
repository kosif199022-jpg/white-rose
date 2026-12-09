"""تحليل فيديو تلقائيًا: أخذ عينات إطارات، كشف قطعات، وملخص حركة وسطوع.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
kosif-one (kosif199022-jpg/kosif-one @ 2529473f — ملف
``tools/kosif-mimic/scripts/mm_analyze.py`` و``tools/kosif-one/
scripts/plan.py``: تحليل الصور والفيديو التلقائي — نموذج
فقط، لا نسخ حرفي ولا استيراد):

المدخل
------
مسار ملف فيديو محلي (أي صيغة يفكّها ffmpeg)، مع:

* ``sample_fps``: عدد الإطارات المأخوذة في الثانية (افتراضي 2.0).
* ``cut_threshold``: عتبة القطع (افتراضي 0.35) على مقياس 0–1.

الخرج
-----
خطة ``video_analysis_plan`` ثم تقرير ``video_analysis_report``
(والدالة المختصرة ``analyze_video`` تعيد التقرير مباشرة):

* ``frames``: لكل إطار مأخوذ زمنه ``t`` وسطوعه وتشبعه
  (من ``shot_analysis`` — تحليل الإطار الواحد يعيد
  استخدامها) وفرق الهستوجرام مع الإطار السابق
  ``hist_diff`` وقفزة السطوع ``brightness_jump`` ودرجة
  القطع ``cut_score`` وعلامة ``is_cut``.
* ``segments``: مقطع لكل مشهد بين قطعتين: ``start`` و``end``
  و``duration`` و``frame_count`` و``brightness_mean``
  (متوسط سطوع إطاراته) و``motion_index`` (متوسط فرق
  الهستوجرام بين إطاراته المتتالية: 0.0 لمشهد ساكن تمامًا).
* ``summary``: عدد المقاطع ``segment_count`` وعدد القطعات
  ``cut_count`` والمدة الكلية ``total_duration`` وأطول مقطع
  ``longest_segment_s`` وأقصر مقطع ``shortest_segment_s``
  ومتوسط السطوع المرجّح بالمدة ``mean_brightness`` وعدد
  الإطارات المأخوذة ``frames_sampled``.

كشف القطعات
-----------
هستوجرام إضاءة BT.601 من 32 خانة لكل إطار (بعد تصغيره
إلى 160 بكسل كحد أقصى)؛ فرق الهستوجرام = نصف مجموع
الفروق المطلقة بين الهستوجرامين المطبَّعين (0–1)،
وقفزة السطوع = |فرق متوسطي السطوع| / 255؛ درجة القطع
= الأكبر بينهما، والقطع عند تجاوز ``cut_threshold``.

القيود
------
* يحتاج ffmpeg وffprobe على PATH (المتاحان محليًا 8.1.2)؛
  غيابهما أو فشلهما خطأ واضح لا ادعاء.
* ملف غير موجود يرفض بـ ``FileNotFoundError`` واضح؛
  ملف ليس فيديو يرفض بـ ``ValueError`` واضح.
* التحليل إحصائي على الإطارات المأخوذة: لا كشف وجوه
  ولا قراءة محتوى — لا يُستنتج موضوع المشاهد.
* فيديوهات الاختبار والـ demo تركيبية فقط (مصادر lavfi
  المولّدة بـ ffmpeg: ألوان ثابتة و``testsrc2``)، بلا أي
  وسائط حقيقية.
* أرقام السطوع بعد فكّ ترميز yuv420p تقريبية (±بضع
  درجات)؛ الاختبارات تستخدم هوامش لا مساواة صارمة.

طريقة القبول
-----------
``python3 -m unittest tests.test_video_analysis -v`` من جذر
المستودع؛ كل الاختبارات تمر، و``examples/video_analysis_demo.json``
حتمي (نفس sha256 عند التشغيل مرتين).
"""

import io
import json
import os
import shutil
import subprocess
import tempfile

from PIL import Image

from . import shot_analysis

VIDEO_ANALYSIS_KIND = "white-rose-video-analysis/1"
CAPABILITY = "visual.video_analysis"

DEFAULT_SAMPLE_FPS = 2.0
DEFAULT_CUT_THRESHOLD = 0.35
HIST_BINS = 32
_MAX_HIST_DIM = 160  # أكبر بعد قبل حساب الهستوجرام

_FFPROBE_TIMEOUT_S = 30
_FFMPEG_TIMEOUT_S = 120

# عتبات بوابات المقاطع (أرقام الوردة، كأختها في shot_analysis).
SEGMENT_TOO_DARK_MEAN = 25.0
SEGMENT_BLOWN_MEAN = 235.0


def _run(cmd, timeout):
    """شغّل أمرًا خارجيًا؛ غيابه أو مهلته خطأ واضح."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("video_analysis: %s is not on PATH"
                         % cmd[0]) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("video_analysis: %s timed out"
                         % cmd[0]) from exc


def _probe(path):
    """مدة الفيديو وأبعاده بـ ffprobe؛ بلا مسار فيديو خطأ واضح."""
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(path)],
                _FFPROBE_TIMEOUT_S)
    if done.returncode != 0:
        raise ValueError("video_analysis: ffprobe failed on %s: %s"
                         % (path, done.stderr.strip()[:200]))
    try:
        info = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("video_analysis: ffprobe output is not JSON"
                         ) from exc
    streams = info.get("streams", [])
    video = next((s for s in streams
                  if s.get("codec_type") == "video"), None)
    if video is None:
        raise ValueError("video_analysis: no video stream in %s" % path)
    fmt = info.get("format", {})
    try:
        duration = float(fmt.get("duration", 0) or 0)
    except (TypeError, ValueError) as exc:
        raise ValueError("video_analysis: bad duration from ffprobe "
                         "for %s" % path) from exc
    if duration <= 0:
        raise ValueError("video_analysis: zero duration for %s" % path)
    return {"duration": duration,
            "width": int(video.get("width") or 0),
            "height": int(video.get("height") or 0),
            "codec": video.get("codec_name", "")}


def _sample_frames(path, sample_fps, tmpdir):
    """أخذ عينات إطارات PNG بـ ffmpeg؛ يعيد [(t, png_bytes)] مرتبة."""
    pattern = os.path.join(tmpdir, "frame_%06d.png")
    done = _run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel",
                 "error", "-i", str(path), "-vf",
                 "fps=%.6f" % sample_fps, "-f", "image2",
                 "-vcodec", "png", pattern], _FFMPEG_TIMEOUT_S)
    if done.returncode != 0:
        raise ValueError("video_analysis: ffmpeg sampling failed on "
                         "%s: %s" % (path, done.stderr.strip()[:200]))
    names = sorted(n for n in os.listdir(tmpdir)
                   if n.startswith("frame_") and n.endswith(".png"))
    if not names:
        raise ValueError("video_analysis: no frames sampled from %s"
                         % path)
    frames = []
    for idx, name in enumerate(names):
        with open(os.path.join(tmpdir, name), "rb") as fh:
            frames.append((round(idx / sample_fps, 4), fh.read()))
    return frames


def _histogram(png_bytes):
    """هستوجرام إضاءة BT.601 مطبَّع من 32 خانة لإطار PNG."""
    image = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    width, height = image.size
    longest = max(width, height)
    if longest > _MAX_HIST_DIM:
        scale = _MAX_HIST_DIM / float(longest)
        image = image.resize((max(1, round(width * scale)),
                              max(1, round(height * scale))),
                             Image.LANCZOS)
    hist = [0] * HIST_BINS
    for r, g, b in image.getdata():
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        hist[min(HIST_BINS - 1, int(lum / 256.0 * HIST_BINS))] += 1
    total = float(sum(hist)) or 1.0
    return [h / total for h in hist]


def _hist_diff(hist_a, hist_b):
    """نصف مجموع الفروق المطلقة بين هستوجرامين مطبَّعين (0–1)."""
    return 0.5 * sum(abs(a - b) for a, b in zip(hist_a, hist_b))


def video_analysis_plan(path, sample_fps=DEFAULT_SAMPLE_FPS,
                        cut_threshold=DEFAULT_CUT_THRESHOLD):
    """حلّل ملف فيديو إلى خطة: إطارات + مقاطع + ملخص (قاموس لـ JSON)."""
    if not isinstance(path, str) or not path:
        raise ValueError("video_analysis: path must be a file path")
    if not os.path.isfile(path):
        raise FileNotFoundError("video_analysis: file not found: %s"
                                % path)
    if sample_fps is None or float(sample_fps) <= 0:
        raise ValueError("video_analysis: sample_fps must be > 0")
    sample_fps = float(sample_fps)
    if cut_threshold is None or not 0.0 < float(cut_threshold) <= 1.0:
        raise ValueError("video_analysis: cut_threshold must be "
                         "in (0, 1]")
    cut_threshold = float(cut_threshold)

    info = _probe(path)
    duration = info["duration"]
    with tempfile.TemporaryDirectory(prefix="video_analysis_") as tmpdir:
        sampled = _sample_frames(path, sample_fps, tmpdir)

    frames = []
    prev_hist = None
    prev_brightness = None
    for t, png_bytes in sampled:
        # تحليل الإطار الواحد يعيد استخدام shot_analysis.
        shot = shot_analysis.shot_analysis_plan(png_bytes)
        hist = _histogram(png_bytes)
        brightness = shot["brightness_mean"]
        if prev_hist is None:
            hist_diff = 0.0
            bright_jump = 0.0
        else:
            hist_diff = _hist_diff(prev_hist, hist)
            bright_jump = abs(brightness - prev_brightness) / 255.0
        cut_score = max(hist_diff, bright_jump)
        frames.append({"t": t,
                       "brightness_mean": brightness,
                       "saturation_mean": shot["saturation_mean"],
                       "hist_diff": round(hist_diff, 4),
                       "brightness_jump": round(bright_jump, 4),
                       "cut_score": round(cut_score, 4),
                       "is_cut": bool(cut_score > cut_threshold)})
        prev_hist, prev_brightness = hist, brightness

    # المقاطع: قطع عند كل إطار is_cut (زمنه بداية المقطع الجديد).
    cut_times = [f["t"] for f in frames if f["is_cut"]]
    bounds = [0.0] + cut_times + [round(duration, 2)]
    segments = []
    for idx in range(len(bounds) - 1):
        start, end = bounds[idx], bounds[idx + 1]
        seg_frames = [f for f in frames if start <= f["t"] < end
                      or (idx == len(bounds) - 2 and f["t"] == end)]
        if not seg_frames:
            seg_frames = [f for f in frames if f["t"] == start]
        seg_brightness = (sum(f["brightness_mean"] for f in seg_frames)
                          / len(seg_frames))
        diffs = [f["hist_diff"] for f in seg_frames[1:]]
        motion = sum(diffs) / len(diffs) if diffs else 0.0
        segments.append({"index": idx,
                         "start": round(start, 2),
                         "end": round(end, 2),
                         "duration": round(end - start, 2),
                         "frame_count": len(seg_frames),
                         "brightness_mean": round(seg_brightness, 2),
                         "motion_index": round(motion, 4)})

    total = sum(s["duration"] for s in segments)
    mean_brightness = (sum(s["brightness_mean"] * s["duration"]
                           for s in segments) / total) if total else 0.0
    summary = {"segment_count": len(segments),
               "cut_count": len(cut_times),
               "cut_times": [round(t, 2) for t in cut_times],
               "total_duration": round(duration, 2),
               "longest_segment_s": round(
                   max(s["duration"] for s in segments), 2),
               "shortest_segment_s": round(
                   min(s["duration"] for s in segments), 2),
               "mean_brightness": round(mean_brightness, 2),
               "frames_sampled": len(frames),
               "sample_fps": sample_fps,
               "cut_threshold": cut_threshold}

    return {"kind": VIDEO_ANALYSIS_KIND,
            "capability": CAPABILITY,
            "path": os.path.basename(str(path)),
            "width": info["width"], "height": info["height"],
            "codec": info["codec"],
            "frames": frames,
            "segments": segments,
            "summary": summary}


def _require_plan(plan):
    if (not isinstance(plan, dict)
            or plan.get("kind") != VIDEO_ANALYSIS_KIND
            or "segments" not in plan
            or "summary" not in plan):
        raise ValueError("not a video_analysis_plan dict")


def video_analysis_check(plan):
    """افحص خطة تحليل فيديو؛ تحذيرات المقاطع المظلمة/المحروقة.

    لا أخطاء هنا — التحليل نفسه لا يفشل إن كان الفيديو صالحًا.
    """
    _require_plan(plan)
    findings = []

    def add(code, message, hint):
        findings.append({"code": code, "severity": "warning",
                         "message": message, "hint": hint})

    for seg in plan["segments"]:
        mean = seg["brightness_mean"]
        if mean < SEGMENT_TOO_DARK_MEAN:
            add("segment-dark",
                "segment %d (%.1fs–%.1fs) is very dark (mean "
                "brightness %.1f < %.0f)"
                % (seg["index"], seg["start"], seg["end"], mean,
                   SEGMENT_TOO_DARK_MEAN),
                "brighten the scene or re-shoot with more light")
        if mean > SEGMENT_BLOWN_MEAN:
            add("segment-blown",
                "segment %d (%.1fs–%.1fs) is blown out (mean "
                "brightness %.1f > %.0f)"
                % (seg["index"], seg["start"], seg["end"], mean,
                   SEGMENT_BLOWN_MEAN),
                "reduce exposure; highlights carry no detail")
    return {"ok": True, "errors": 0,
            "warnings": len(findings), "findings": findings}


def video_analysis_report(plan):
    """تقرير الخطة: مقاطع + ملخص + ملاحظات، جاهز لـ JSON."""
    _require_plan(plan)
    check = video_analysis_check(plan)
    result = {"capability": CAPABILITY,
              "kind": VIDEO_ANALYSIS_KIND,
              "path": plan["path"],
              "width": plan["width"], "height": plan["height"],
              "codec": plan["codec"],
              "frames": plan["frames"],
              "segments": plan["segments"],
              "summary": plan["summary"],
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = video_analysis_text(plan)
    return result


def video_analysis_text(plan):
    """سطور ملخصة: سطر للمقاطع وسطر لكل ملاحظة."""
    _require_plan(plan)
    check = video_analysis_check(plan)
    summary = plan["summary"]
    lines = ["فيديو %s: %d مقطعًا، %d قطعة، مدة %.1fs، سطوع %.1f، "
             "أطول مقطع %.1fs، أقصر مقطع %.1fs"
             % (plan["path"], summary["segment_count"],
                summary["cut_count"], summary["total_duration"],
                summary["mean_brightness"],
                summary["longest_segment_s"],
                summary["shortest_segment_s"])]
    for seg in plan["segments"]:
        lines.append("مقطع %d: %.1fs–%.1fs (%.1fs)، سطوع %.1f، حركة %.3f"
                     % (seg["index"], seg["start"], seg["end"],
                        seg["duration"], seg["brightness_mean"],
                        seg["motion_index"]))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def analyze_video(path, sample_fps=DEFAULT_SAMPLE_FPS,
                  cut_threshold=DEFAULT_CUT_THRESHOLD):
    """حلّل ملف فيديو وأعد التقرير الكامل (إطارات + مقاطع + ملخص)."""
    return video_analysis_report(
        video_analysis_plan(path, sample_fps, cut_threshold))


# ---------------------------------------------------------- ربط السجل

def _video_analysis_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("video_analysis needs a dict payload")
    if "path" not in payload:
        raise ValueError("video_analysis needs {'path': ...}")
    return analyze_video(payload["path"],
                         payload.get("sample_fps", DEFAULT_SAMPLE_FPS),
                         payload.get("cut_threshold",
                                     DEFAULT_CUT_THRESHOLD))


HANDLERS = {CAPABILITY: _video_analysis_handler}
INFO = {
    CAPABILITY: ("حلّل فيديو تلقائيًا: عينات إطارات عبر ffmpeg، "
                 "كشف قطعات بفرق الهستوجرام/السطوع، وملخص حركة "
                 "وسطوع لكل مقطع", "path"),
}


if __name__ == "__main__":  # pragma: no cover - أداة سطر أوامر خفيفة
    import sys
    if len(sys.argv) < 2:
        print("usage: python -m white_rose.video_analysis <video>",
              file=sys.stderr)
        raise SystemExit(2)
    print(json.dumps(analyze_video(sys.argv[1]), ensure_ascii=False,
                     indent=2, sort_keys=True))
