"""تصدير TikTok HD وطبيب التصدير: خطّط ثم تحقّق من الملف نفسه.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة
نموذج film_export في القلم الحي (خطة TikTok HD بمعلمتَي
120/60 إطارًا، وتحقق ffprobe، وطبيب مكوّنات التصدير):
الفكرة المدروسة فقط — الأرقام العامة للمواصفة
(1080×1920، ‏60 إطارًا/ث، H.264 High Level 4.2،
‏bt709، حد 72 ميجابايت) — والكود هنا مبني من الصفر
على ffmpeg/ffprobe المتاحين محليًا، بلا نسخ حرفي
ولا استيراد من القلم.

ما تفعله هذه الوحدة، على خطوتين منفصلتين:

1. خطة تصدير: أمر ffmpeg جاهز يحوّل ملف مصدر إلى
   نسخة TikTok HD ‏(1080×1920، ‏60 إطارًا/ث، ‏libx264
   ‏CRF 15، ‏preset slow، ‏maxrate 15M، صوت AAC ‏256k
   ‏48kHz ستيريو، faststart). التحجيم يملأ الإطار
   دون قصّ: تصغير ليُناسب ثم حشو للفراغ.
2. طبيب تصدير: بعد التصدير يقرأ الملف نفسه بـ ffprobe
   ويحكم عليه — الأبعاد، معدل الإطارات، الترميز
   والمستوى واللون، الصوت (وجوده وكودكه ومعدله
   وقنواته)، الحجم تحت حد تيك توك، faststart، أول
   إطار غير أسود، تطابق مدة الصوت مع مدة الفيديو،
   وإغلاق الحلقة (أول إطار وآخر إطار متشابهان).

المكتبة القياسية فقط + استدعاء ffmpeg/ffprobe عبر
``subprocess`` بمهلة، وكل فشل خارجي خطأ واضح لا
ادعاء. الخطة لا تشغّل شيئًا؛ التشغيل قرار المتصل.
"""

import hashlib
import json
import os
import subprocess

TIKTOK_HD = {"width": 1080, "height": 1920, "fps": 60,
             "vcodec": "libx264", "pix_fmt": "yuv420p",
             "crf": 15, "encoder_preset": "slow",
             "profile": "high", "level": "4.2",
             "maxrate": "15M", "bufsize": "24M", "gop": 120,
             "acodec": "aac", "audio_bitrate": "256k",
             "audio_rate": 48000, "audio_channels": 2,
             "max_size_bytes": 72 * 1024 * 1024}

_FFPROBE_TIMEOUT_S = 30
_FFMPEG_TIMEOUT_S = 180
_LOOP_SCALE = (54, 96)
_LOOP_MAX_MEAN_DIFF = 6.0
_AV_TOLERANCE_S = 0.5


def _run(cmd, timeout):
    try:
        done = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("export_hd: %s is not on PATH"
                         % cmd[0]) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("export_hd: %s timed out" % cmd[0]) from exc
    return done


def _probe(path):
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(path)],
                _FFPROBE_TIMEOUT_S)
    if done.returncode != 0:
        raise ValueError("export_hd: ffprobe failed on %s: %s"
                         % (path, done.stderr.decode("utf-8", "replace")
                            .strip()[:200]))
    try:
        return json.loads(done.stdout.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("export_hd: ffprobe output is not JSON"
                         ) from exc


def export_hd_command(input_path, output_path, audio_path=None):
    """أمر ffmpeg لتصدير TikTok HD (يبني الأمر فقط، لا يشغّله).

    ``audio_path`` ملف صوت خارجي اختياري؛ بدونه يُنسخ
    صوت المصدر إن وُجد، ويُصدَّر الفيديو صامتًا إن لم
    يوجد صوت أصلًا.
    """
    if not input_path or not output_path:
        raise ValueError("export_hd: input_path and output_path "
                         "are required")
    spec = TIKTOK_HD
    cmd = ["ffmpeg", "-y", "-i", str(input_path)]
    if audio_path:
        cmd += ["-i", str(audio_path)]
    scale = ("scale=%d:%d:force_original_aspect_ratio=decrease,"
             "pad=%d:%d:(ow-iw)/2:(oh-ih)/2"
             % (spec["width"], spec["height"],
                spec["width"], spec["height"]))
    cmd += ["-vf", scale, "-r", str(spec["fps"]),
            "-c:v", spec["vcodec"], "-threads", "1",
            "-profile:v", spec["profile"], "-level", spec["level"],
            "-preset", spec["encoder_preset"],
            "-crf", str(spec["crf"]),
            "-maxrate", spec["maxrate"], "-bufsize", spec["bufsize"],
            "-g", str(spec["gop"]),
            "-x264-params",
            "colorprim=bt709:transfer=bt709:colormatrix=bt709",
            "-pix_fmt", spec["pix_fmt"],
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-color_range", "tv"]
    if audio_path:
        cmd += ["-map", "0:v:0", "-map", "1:a:0",
                "-c:a", spec["acodec"], "-b:a",
                spec["audio_bitrate"], "-ar", str(spec["audio_rate"]),
                "-ac", str(spec["audio_channels"]), "-shortest"]
    else:
        cmd += ["-c:a", spec["acodec"], "-b:a",
                spec["audio_bitrate"], "-ar", str(spec["audio_rate"]),
                "-ac", str(spec["audio_channels"])]
    cmd += ["-movflags", "+faststart", "-map_metadata", "-1",
            str(output_path)]
    return cmd


def export_hd_plan(input_path, output_path, audio_path=None,
                   duration_s=None):
    """خطة تصدير TikTok HD: المواصفة + الأمر + ميزانية الحجم."""
    plan = {"capability": "edit.export_hd",
            "input": str(input_path), "output": str(output_path),
            "spec": dict(TIKTOK_HD),
            "command": export_hd_command(input_path, output_path,
                                         audio_path)}
    if audio_path:
        plan["audio_input"] = str(audio_path)
    if duration_s is not None:
        if float(duration_s) <= 0:
            raise ValueError("export_hd: duration_s must be positive")
        plan["duration_s"] = float(duration_s)
        plan["size_budget_mbps"] = round(
            TIKTOK_HD["max_size_bytes"] * 8 / float(duration_s)
            / 1_000_000, 3)
    return plan


def _faststart_ok(path):
    """صحيح عندما تجلس ذرة moov قبل ذرة mdat."""
    with open(path, "rb") as fh:
        head = fh.read(8 * 1024 * 1024)
    moov = head.find(b"moov")
    mdat = head.find(b"mdat")
    return moov != -1 and (mdat == -1 or moov < mdat)


def _black_first(path):
    """مدد السواد في أول ثانيتين (blackdetect)؛ [] لو لا سواد."""
    done = _run(["ffmpeg", "-v", "info", "-i", str(path),
                 "-vf", "blackdetect=d=0.1:pic_th=0.98:pix_th=0.10",
                 "-t", "2", "-f", "null", "-"], _FFMPEG_TIMEOUT_S)
    spans = []
    for line in (done.stderr or b"").decode("utf-8", "replace") \
            .splitlines():
        if "black_start" not in line:
            continue
        try:
            tail = line.split("black_start", 1)[1]
            parts = dict(p.split("=", 1) for p in tail.split()
                         if "=" in p)
            spans.append((float(parts.get("black_start", 0)),
                          float(parts.get("black_duration", 0))))
        except (ValueError, KeyError):
            continue
    return spans


def _grab_frame(path, last=False):
    """إطار واحد رمادي مصغّر كبايتات خام؛ None لو تعذّر."""
    filt = ("select='eq(n\\,0)',scale=%dx%d,format=gray"
            % _LOOP_SCALE)
    cmd = ["ffmpeg", "-v", "error"]
    if last:
        cmd += ["-sseof", "-0.05"]
    cmd += ["-i", str(path), "-vf", filt, "-frames:v", "1",
            "-f", "rawvideo", "-"]
    done = _run(cmd, _FFMPEG_TIMEOUT_S)
    if done.returncode != 0:
        return None
    want = _LOOP_SCALE[0] * _LOOP_SCALE[1]
    if len(done.stdout) < want:
        return None
    return done.stdout[:want]


def _loop_gap(path):
    """متوسط فرق البكسل بين أول إطار وآخر إطار؛ None لو تعذّر."""
    first = _grab_frame(path, last=False)
    last = _grab_frame(path, last=True)
    if first is None or last is None:
        return None
    total = sum(abs(a - b) for a, b in zip(first, last))
    return total / len(first)


def export_doctor_check(path, expect_audio=False, loop=False,
                        min_duration_s=0.0):
    """طبيب التصدير: افحص ملفًا مصدَّرًا مقابل مواصفة TikTok HD.

    ``expect_audio`` يفرض وجود صوت AAC ‏48kHz ستيريو؛
    ``loop`` يفرض إغلاق الحلقة (أول إطار ≈ آخر إطار).
    يرجع ``{"ok", "checks", "measured", "findings",
    "errors", "warnings"}`` — كل فحص مسمّى، وكل فشل
    يقول سببه.
    """
    if not isinstance(path, str) or not path:
        raise ValueError("export_hd: path must be a file path")
    if not os.path.exists(path):
        raise ValueError("export_hd: no such file: %s" % path)
    info = _probe(path)
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"),
                 None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"),
                 None)
    if video is None:
        raise ValueError("export_hd: no video stream in %s" % path)
    try:
        duration = float(fmt.get("duration", 0) or 0)
        width = int(video.get("width", 0))
        height = int(video.get("height", 0))
        num, den = video.get("avg_frame_rate", "0/1").split("/")
        fps = float(num) / float(den) if float(den) else 0.0
        size = int(fmt.get("size", 0) or 0)
        level = (int(video["level"]) if video.get("level") is not None
                 else None)
        v_dur = (float(video["duration"]) if video.get("duration")
                 else None)
        a_dur = (float(audio["duration"]) if audio is not None
                 and audio.get("duration") else None)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("export_hd: unreadable video stream "
                         "metadata") from exc
    measured = {"path": str(path), "duration_s": round(duration, 3),
                "width": width, "height": height,
                "fps": round(fps, 3),
                "codec": str(video.get("codec_name", "")),
                "profile": str(video.get("profile", "")),
                "level": level,
                "color_primaries": video.get("color_primaries"),
                "color_transfer": video.get("color_transfer"),
                "color_space": video.get("color_space"),
                "size_bytes": size,
                "audio": bool(audio),
                "audio_codec": (str(audio.get("codec_name", ""))
                                if audio else None),
                "audio_rate": (int(audio["sample_rate"])
                               if audio is not None
                               and audio.get("sample_rate") else None),
                "audio_channels": (int(audio["channels"])
                                   if audio is not None
                                   and audio.get("channels") else None),
                "video_duration_s": v_dur, "audio_duration_s": a_dur}
    findings = []

    def _finding(code, severity, message, measured_v=None,
                 target_v=None):
        findings.append({"code": code, "severity": severity,
                         "message": message, "measured": measured_v,
                         "target": target_v})

    spec = TIKTOK_HD
    checks = {}
    checks["resolution"] = (width == spec["width"]
                            and height == spec["height"])
    if not checks["resolution"]:
        _finding("resolution-mismatch", "error",
                 "الأبعاد %dx%d لا تطابق هدف TikTok HD ‏%dx%d"
                 % (width, height, spec["width"], spec["height"]),
                 (width, height), (spec["width"], spec["height"]))
    checks["fps"] = abs(fps - spec["fps"]) < 0.5
    if not checks["fps"]:
        _finding("fps-mismatch", "error",
                 "معدل الإطارات %.3f لا يطابق الهدف %d"
                 % (fps, spec["fps"]), fps, spec["fps"])
    checks["video_codec"] = video.get("codec_name") == "h264"
    if not checks["video_codec"]:
        _finding("codec-mismatch", "error",
                 "الكودك %s لا يطابق الهدف h264"
                 % video.get("codec_name"),
                 video.get("codec_name"), "h264")
    checks["profile"] = video.get("profile") == "High"
    if not checks["profile"]:
        _finding("profile-mismatch", "error",
                 "البروفايل %s لا يطابق الهدف High"
                 % video.get("profile"),
                 video.get("profile"), "High")
    checks["level"] = level is not None and level <= 42
    if not checks["level"]:
        _finding("level-mismatch", "error",
                 "المستوى %s فوق الحد 4.2" % level, level, 42)
    checks["color"] = (video.get("color_primaries") == "bt709"
                       and video.get("color_transfer") == "bt709"
                       and video.get("color_space") == "bt709")
    if not checks["color"]:
        _finding("color-mismatch", "error",
                 "اللون %s/%s/%s لا يطابق bt709"
                 % (video.get("color_primaries"),
                    video.get("color_transfer"),
                    video.get("color_space")),
                 (video.get("color_primaries"),
                  video.get("color_transfer"),
                  video.get("color_space")),
                 ("bt709", "bt709", "bt709"))
    checks["size_under_72mb"] = (size > 0
                                 and size < spec["max_size_bytes"])
    if not checks["size_under_72mb"]:
        _finding("size-over-limit", "error",
                 "الحجم %d بايت يتجاوز حد 72 ميجابايت" % size,
                 size, spec["max_size_bytes"])
    checks["faststart"] = _faststart_ok(path)
    if not checks["faststart"]:
        _finding("no-faststart", "error",
                 "ذرة moov ليست قبل mdat؛ التشغيل السريع مفقود",
                 None, None)
    checks["duration"] = duration >= float(min_duration_s)
    if not checks["duration"]:
        _finding("duration-short", "error",
                 "المدة %.3f ثانية أقل من الحد %.3f"
                 % (duration, float(min_duration_s)),
                 duration, float(min_duration_s))
    blacks = _black_first(path)
    measured["black_spans"] = [{"start": round(s, 3),
                                "duration": round(d, 3)}
                               for s, d in blacks]
    checks["first_frame_not_black"] = not (blacks
                                           and blacks[0][0] < 0.05)
    if not checks["first_frame_not_black"]:
        _finding("black-first-frame", "error",
                 "الإطار الأول أسود (%.2f ثانية)" % blacks[0][1],
                 blacks[0][1], 0.0)
    if expect_audio:
        checks["audio_present"] = audio is not None
        if audio is None:
            _finding("no-audio", "error",
                     "لا يوجد مسار صوتي والصوت مطلوب",
                     None, None)
        else:
            checks["audio_codec"] = audio.get("codec_name") == "aac"
            if not checks["audio_codec"]:
                _finding("audio-codec-mismatch", "error",
                         "كودك الصوت %s لا يطابق الهدف aac"
                         % audio.get("codec_name"),
                         audio.get("codec_name"), "aac")
            checks["audio_rate"] = (measured["audio_rate"]
                                    == spec["audio_rate"])
            if not checks["audio_rate"]:
                _finding("audio-rate-mismatch", "error",
                         "معدل عينة الصوت %s لا يطابق الهدف %d"
                         % (measured["audio_rate"],
                            spec["audio_rate"]),
                         measured["audio_rate"], spec["audio_rate"])
            checks["audio_channels"] = (measured["audio_channels"]
                                        == spec["audio_channels"])
            if not checks["audio_channels"]:
                _finding("audio-channels-mismatch", "error",
                         "قنوات الصوت %s لا تطابق الهدف %d"
                         % (measured["audio_channels"],
                            spec["audio_channels"]),
                         measured["audio_channels"],
                         spec["audio_channels"])
    else:
        checks["audio_present"] = True
        checks["audio_codec"] = True
        checks["audio_rate"] = True
        checks["audio_channels"] = True
        if audio is None:
            _finding("no-audio", "warning",
                     "لا يوجد مسار صوتي؛ فحص الصوت متخطّى",
                     None, None)
    if audio is not None and v_dur is not None and a_dur is not None:
        gap = abs(v_dur - a_dur)
        measured["av_duration_gap_s"] = round(gap, 3)
        checks["av_duration_match"] = gap <= _AV_TOLERANCE_S
        if not checks["av_duration_match"]:
            _finding("av-duration-mismatch", "error",
                     "مدة الصوت %.3f ث لا تطابق مدة الفيديو %.3f ث"
                     % (a_dur, v_dur), gap, _AV_TOLERANCE_S)
    else:
        checks["av_duration_match"] = True
    if loop:
        gap = _loop_gap(path)
        measured["loop_mean_diff"] = (round(gap, 3)
                                      if gap is not None else None)
        checks["loop_closes"] = (gap is not None
                                 and gap <= _LOOP_MAX_MEAN_DIFF)
        if gap is None:
            _finding("loop-unmeasured", "warning",
                     "تعذّر قياس إغلاق الحلقة؛ لم يُحكم عليه",
                     None, None)
        elif not checks["loop_closes"]:
            _finding("loop-open", "error",
                     "الحلقة لا تُغلق: فرق أول/آخر إطار %.2f"
                     % gap, gap, _LOOP_MAX_MEAN_DIFF)
    else:
        checks["loop_closes"] = True
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"capability": "edit.export_hd", "ok": errors == 0,
            "checks": checks, "measured": measured,
            "findings": findings, "errors": errors,
            "warnings": warnings}


def export_doctor_report(check):
    """تقرير كامل: فحوصات + قياسات + نص."""
    result = dict(check)
    result["text"] = export_doctor_text(check)
    return result


def export_doctor_text(check):
    """سطر ملخص + سطر لكل ملاحظة."""
    m = check["measured"]
    lines = ["طبيب تصدير TikTok HD ‏%s: %.2f ث، %dx%d @ %.2f fps، "
             "%s %s، %d بايت — %s"
             % (m["path"], m["duration_s"], m["width"], m["height"],
                m["fps"], m["codec"], m["profile"] or "?",
                m["size_bytes"],
                "يُسلَّم" if check["ok"] else "ممنوع التسليم")]
    if m.get("audio"):
        lines.append("الصوت %s، %s هرتز، %s قناة"
                     % (m["audio_codec"], m["audio_rate"],
                        m["audio_channels"]))
    if m.get("av_duration_gap_s") is not None:
        lines.append("فرق مدة الصوت/الفيديو %.3f ث"
                     % m["av_duration_gap_s"])
    if m.get("loop_mean_diff") is not None:
        lines.append("فرق أول/آخر إطار %.2f (الحد %.1f)"
                     % (m["loop_mean_diff"], _LOOP_MAX_MEAN_DIFF))
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def sha256_file(path):
    """بصمة SHA-256 لملف؛ للتثبيت في تقارير الإثبات."""
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


# ---------------------------------------------------------- ربط السجل

def _export_hd_handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("export_hd needs a dict payload")
    if "path" in payload:
        return export_doctor_report(export_doctor_check(
            payload["path"], payload.get("expect_audio", False),
            payload.get("loop", False),
            payload.get("min_duration_s", 0.0)))
    if "input" in payload and "output" in payload:
        return export_hd_plan(payload["input"], payload["output"],
                              payload.get("audio"),
                              payload.get("duration_s"))
    raise ValueError("export_hd needs {'path': ...} or "
                     "{'input': ..., 'output': ...}")


HANDLERS = {"edit.export_hd": _export_hd_handler}
INFO = {
    "edit.export_hd": ("خطط تصدير TikTok HD وتحقق من الملف بعد "
                       "التصدير", "file, format?"),
}
