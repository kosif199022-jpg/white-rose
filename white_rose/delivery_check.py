"""فحص تسليم ملف فيديو قبل التسليم: قِس ثم احكم.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة
نموذج FFmpeg Skill v4 — kajisho5/ffmpeg-skill، MIT
(41 أداة Python stdlib فوق ffmpeg/ffprobe): سير العمل
الثابت probe ← edit ← check ← verify، وفحص تسليم
بأهداف قابلة للقياس، والفشل يرجّع الملف مع سبب مكتوب
لا حذف. لا نسخ حرفي ولا استيراد؛ الأوامر هنا مبنية
من الصفر على ffprobe/ffmpeg المتاحين محليًا.

القواعد (كلها مقيسة لا انطباع):

* الأبعاد ومعدل الإطارات والمدة والكودك — مقابل هدف
  صريح يقدّمه المتصل؛ بلا هدف يُقاس الموجود ويُبلَّغ.
* الصوت: موجود أم لا؛ ولو موجود يُقاس الـ loudness
  المدمج والـ true peak بـ loudnorm أحادي المسار.
* أول إطار ليس أسود (blackdetect على أول ثانيتين)،
  وأطول صمت في الصوت ≤ ثانيتين (silencedetect).
* أهداف التسليم الافتراضية: H.264، و-14 LUFS ±1،
  و true peak ≤ -1 dBTP — أرقام FFmpeg Skill v4
  نفسها، لا اجتهاد.

المكتبة القياسية فقط + استدعاء ffmpeg/ffprobe عبر
``subprocess`` بمهلة، وكل فشل خارجي خطأ واضح لا
ادعاء.
"""

from fractions import Fraction
import json
import math
import subprocess

DEFAULT_TARGET = {"codec": "h264", "loudness_lufs": -14.0,
                  "loudness_tol": 1.0, "true_peak_dbtp": -1.0,
                  "max_silence_s": 2.0}
_FFPROBE_TIMEOUT_S = 30
_FFMPEG_TIMEOUT_S = 120


def _run(cmd, timeout):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("delivery_check: %s is not on PATH"
                         % cmd[0]) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("delivery_check: %s timed out" % cmd[0]) from exc
    return done


def _probe(path):
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(path)],
                _FFPROBE_TIMEOUT_S)
    if done.returncode != 0:
        raise ValueError("delivery_check: ffprobe failed on %s: %s"
                         % (path, done.stderr.strip()[:200]))
    try:
        return json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("delivery_check: ffprobe output is not JSON"
                         ) from exc


def _loudnorm(path):
    """قياس loudness أحادي المسار؛ None لو بلا صوت أو فشل القياس."""
    done = _run(["ffmpeg", "-v", "info", "-i", str(path), "-vn",
                 "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                _FFMPEG_TIMEOUT_S)
    text = done.stderr or ""
    start = text.rfind("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        data = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    try:
        return {"input_i": float(data["input_i"]),
                "input_tp": float(data["input_tp"]),
                "input_lra": float(data["input_lra"])}
    except (KeyError, TypeError, ValueError):
        return None


def _detect(path, flag, filt, key):
    """شغّل كاشف ffmpeg وارجع مدده (blackdetect فيديو، silencedetect صوت)."""
    done = _run(["ffmpeg", "-v", "info", "-i", str(path),
                 flag, filt, "-f", "null", "-"], _FFMPEG_TIMEOUT_S)
    spans = []
    for line in (done.stderr or "").splitlines():
        if key not in line:
            continue
        try:
            tail = line.split(key, 1)[1]
            parts = dict(p.split("=", 1) for p in tail.split()
                         if "=" in p)
            spans.append((float(parts.get("black_start",
                                         parts.get("silence_start", 0))),
                          float(parts.get("black_duration",
                                          parts.get("silence_duration",
                                                    0)))))
        except (ValueError, KeyError):
            continue
    return spans


def _stream_edges(stream):
    """Use integer stream ticks; never substitute the overall file duration."""
    try:
        time_base = Fraction(stream["time_base"])
        start = int(stream["start_pts"])
        length = int(stream["duration_ts"])
        if time_base <= 0 or length <= 0:
            return None
        return start*time_base, (start+length)*time_base
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None


def delivery_check_plan(path, target=None):
    """افحص ملف فيديو محليًا؛ الهدف اختياري لكنه يثبّت الحكم."""
    if not isinstance(path, str) or not path:
        raise ValueError("delivery_check: path must be a file path")
    # الافتراضيات + ما قدّمه المتصل فقط؛ None تعني الافتراضي.
    merged = dict(DEFAULT_TARGET)
    if isinstance(target, dict):
        merged.update({k: v for k, v in target.items() if v is not None})
    target = merged
    edge_limit = target.get("av_edge_tolerance_s")
    if edge_limit is not None:
        if (type(edge_limit) not in (int, float) or not 0 <= edge_limit <= 5
                or not math.isfinite(edge_limit)):
            raise ValueError("av_edge_tolerance_s must be a finite number between 0 and 5")
        edge_limit = Fraction(str(edge_limit))
    info = _probe(path)
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"),
                 None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"),
                 None)
    if video is None:
        raise ValueError("delivery_check: no video stream in %s" % path)
    try:
        duration = float(fmt.get("duration", 0) or 0)
        width = int(video.get("width", 0))
        height = int(video.get("height", 0))
        num, den = video.get("avg_frame_rate", "0/1").split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("delivery_check: unreadable video stream "
                         "metadata") from exc
    measured = {"path": str(path), "duration_s": round(duration, 3),
                "width": width, "height": height,
                "fps": round(fps, 3),
                "codec": str(video.get("codec_name", "")),
                "audio": bool(audio)}
    findings = []

    def _finding(code, severity, message, measured_v=None, target_v=None):
        findings.append({"code": code, "severity": severity,
                         "message": message, "measured": measured_v,
                         "target": target_v})

    if edge_limit is not None:
        video_edges = _stream_edges(video)
        audio_edges = _stream_edges(audio) if audio is not None else None
        measured["av_edges"] = None
        if audio is None:
            _finding("av-audio-missing", "error", "فحص حواف الصوت يتطلب مسارًا صوتيًا")
        elif video_edges is None or audio_edges is None:
            _finding("av-edges-unmeasured", "error",
                     "لا توجد أزمنة مسارات كافية للتحقق من بداية ونهاية الصوت")
        else:
            v0, v1 = video_edges
            a0, a1 = audio_edges
            start, end = a0-v0, a1-v1
            def seconds(value):
                return round(float(value), 6)
            measured["av_edges"] = {
                "method": "ffprobe_stream_ticks",
                "video_start_s": seconds(v0), "video_end_s": seconds(v1),
                "audio_start_s": seconds(a0), "audio_end_s": seconds(a1),
                "start_offset_s": seconds(start), "end_offset_s": seconds(end),
            }
            for name, label, offset in (("start", "بداية", start), ("end", "نهاية", end)):
                if abs(offset) > edge_limit:
                    _finding(f"av-{name}-offset", "error",
                             f"فرق {label} الصوت عن الصورة {float(offset):+.3f} ثانية",
                             seconds(offset), float(edge_limit))

    if target.get("duration_s") is not None:
        if abs(duration - float(target["duration_s"])) > 0.1:
            _finding("duration-mismatch", "error",
                     "المدة %.3f ثانية لا تطابق الهدف %.3f"
                     % (duration, float(target["duration_s"])),
                     duration, float(target["duration_s"]))
    if target.get("width") is not None and width != int(target["width"]):
        _finding("width-mismatch", "error",
                 "العرض %d لا يطابق الهدف %d"
                 % (width, int(target["width"])), width,
                 int(target["width"]))
    if target.get("height") is not None and height != int(target["height"]):
        _finding("height-mismatch", "error",
                 "الارتفاع %d لا يطابق الهدف %d"
                 % (height, int(target["height"])), height,
                 int(target["height"]))
    if target.get("fps") is not None and abs(fps - float(target["fps"])) > 0.01:
        _finding("fps-mismatch", "error",
                 "معدل الإطارات %.3f لا يطابق الهدف %.3f"
                 % (fps, float(target["fps"])), fps, float(target["fps"]))
    if video.get("codec_name") != target.get("codec", "h264"):
        _finding("codec-mismatch", "error",
                 "الكودك %s لا يطابق الهدف %s"
                 % (video.get("codec_name"), target.get("codec", "h264")),
                 video.get("codec_name"), target.get("codec", "h264"))
    blacks = _detect(path, "-vf",
                     "blackdetect=d=0.1:pic_th=0.98:pix_th=0.10",
                     "black_start")
    measured["black_spans"] = [{"start": round(s, 3),
                                "duration": round(d, 3)} for s, d in blacks]
    if blacks and blacks[0][0] < 0.05:
        _finding("black-first-frame", "error",
                 "الإطار الأول أسود (%.2f ثانية)" % blacks[0][1],
                 blacks[0][1], 0.0)
    if audio is None:
        measured["loudness"] = None
        _finding("no-audio", "warning",
                 "لا يوجد مسار صوتي؛ فحص الـ loudness متخطّى",
                 None, None)
    else:
        loud = _loudnorm(path)
        measured["loudness"] = loud
        if loud is None:
            _finding("loudness-unmeasured", "warning",
                     "تعذّر قياس الـ loudness؛ لم يُحكم عليه",
                     None, None)
        else:
            want = float(target.get("loudness_lufs", -14.0))
            tol = float(target.get("loudness_tol", 1.0))
            if abs(loud["input_i"] - want) > tol:
                _finding("loudness-off", "error",
                         "الـ loudness %.1f LUFS بعيد عن الهدف %.1f ±%.1f"
                         % (loud["input_i"], want, tol),
                         loud["input_i"], want)
            peak = float(target.get("true_peak_dbtp", -1.0))
            if loud["input_tp"] > peak:
                _finding("true-peak-high", "error",
                         "الـ true peak %.1f dBTP فوق الحد %.1f"
                         % (loud["input_tp"], peak),
                         loud["input_tp"], peak)
        silences = _detect(path, "-af", "silencedetect=noise=-50dB:d=0.5",
                           "silence_start")
        measured["silence_spans"] = [{"start": round(s, 3),
                                      "duration": round(d, 3)}
                                     for s, d in silences]
        longest = max((d for _, d in silences), default=0.0)
        if longest > float(target.get("max_silence_s", 2.0)):
            _finding("long-silence", "warning",
                     "أطول صمت %.2f ثانية يتجاوز %.1f"
                     % (longest, float(target.get("max_silence_s", 2.0))),
                     longest, float(target.get("max_silence_s", 2.0)))
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"capability": "edit.delivery_check", "measured": measured,
            "target": {k: target[k] for k in sorted(target)},
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def delivery_check_report(plan):
    """تقرير كامل: قياسات + نتائج + نص."""
    result = dict(plan)
    result["text"] = delivery_check_text(plan)
    return result


def delivery_check_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    m = plan["measured"]
    lines = ["فحص التسليم %s: %.2f ث، %dx%d @ %.2f fps، %s، %s — %s"
             % (m["path"], m["duration_s"], m["width"], m["height"],
                m["fps"], m["codec"],
                "مع صوت" if m["audio"] else "بلا صوت",
                "يُسلَّم" if plan["ok"] else "ممنوع التسليم")]
    if m.get("loudness") is not None:
        lines.append("الـ loudness %.1f LUFS، true peak %.1f dBTP"
                     % (m["loudness"]["input_i"],
                        m["loudness"]["input_tp"]))
    for f in plan["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _delivery_handler(payload):
    if not isinstance(payload, dict) or "path" not in payload:
        raise ValueError("delivery_check needs {'path': ...}")
    return delivery_check_report(delivery_check_plan(
        payload["path"], payload.get("target")))


HANDLERS = {"edit.delivery_check": _delivery_handler}
INFO = {
    "edit.delivery_check": ("افحص ملف MP4 قبل التسليم — أبعاد وإطارات "
                            "وصوت و loudness", "path, target?"),
}
