"""إعادة ترميز متقدمة لملف فيديو موجود: كودك/CRF/معدل بت/دقة/إطارات
مع حفظ الصوت أو إعادة ترميزه، وتقرير probe قبل/بعد متحقق منه.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من جرد خطة النقل
(``docs/ALL-REPOS-TRANSFER-PLAN.md``) للفجوة المتبقية في
kosif-tool — «إعادة ترميز متقدمة» — دراسة للفكرة فقط، والكود
هنا مبني من الصفر على ffmpeg/ffprobe المتاحين محليًا، بلا نسخ
حرفي ولا استيراد من أي ريبو قديم.

ما الذي يغطيه الموجود فعلًا — ولماذا هذه الوحدة فجوة حقيقية:

* ``film_render`` يجمّع إطارات PNG إلى MP4 صامت بإعدادات ثابتة
  (libx264 CRF 18) — لا يعيد ترميز ملف فيديو موجود أصلًا.
* ``reel_render`` ينسخ الصوت stream-copy فقط — لا يعيد ترميز
  فيديو ولا صوتًا من ملف موجود.
* ``delivery_check`` يقيس ويحكم فقط — لا يرمّز شيئًا.
* ``aac_preserve`` ينسخ حزم AAC كما هي — لا إعادة ترميز.
* ``export_hd`` وصفة ثابتة واحدة (TikTok HD ‏1080×1920، ‏60fps،
  CRF 15، ‏AAC ‏256k) تبني الأمر فقط ولا تشغّله — لا خيارات
  كودك/CRF/دقة/معدل بت، ولا تقرير قبل/بعد.
* ``local_edit`` و``burn_captions`` و``japan_pixel`` ترميزات
  داخلية بإعدادات ثابتة لخطوط أنابيبها الخاصة.

هذه الوحدة هي الأولى التي تأخذ ملف فيديو قائمًا وتعيد ترميزه
بخيارات يختارها المتصل: كودك فيديو (libx264/libx265/libvpx-vp9)،
أو CRF أو معدل بت ثابت، أو preset، أو حد maxrate، أو دقة
هدف (ملاءمة fit بلا قصّ أو ملء fill مع حشو)، أو معدل إطارات،
وصوت: نسخ كما هو (copy) أو إعادة ترميز AAC بخيارات أو إسقاطه.
بعد الترميز يُفحص المخرج بـ ffprobe ويُتحقق أن كل خيار مطلوب
تحقق فعلًا — والفشل يرفض المخرج بخطأ واضح لا ادعاء.

المكتبة القياسية فقط + استدعاء ffmpeg/ffprobe عبر ``subprocess``
بمهلة. هاش الـ demo على بيانات التقرير (الـ probe قبل/بعد +
الخيارات المطلوبة + نتائج التحقق) لا على بايتات MP4، لأنها قد
تختلف بين إصدارات ffmpeg.
"""

import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

REENCODE_KIND = "white-rose-reencode/1"
CAPABILITY = "edit.reencode"

# كودك الفيديو ← (اسم الكودك في الـ probe، أدنى CRF، أقصى CRF،
# CRF الافتراضي).
_VIDEO_CODECS = {"libx264": ("h264", 0, 51, 23),
                 "libx265": ("hevc", 0, 51, 28),
                 "libvpx-vp9": ("vp9", 0, 63, 32)}
_PRESETS = ("ultrafast", "superfast", "veryfast", "faster", "fast",
            "medium", "slow", "slower", "veryslow")
_DEFAULT_PRESET = "medium"
_DEFAULT_AUDIO_BITRATE = "128k"
_BITRATE_RE = re.compile(r"^\d+(\.\d+)?[kM]$")

_FFMPEG_TIMEOUT_S = 180
_FFPROBE_TIMEOUT_S = 30
_ENCODERS_CACHE = None


def _run(cmd, timeout, what):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("reencode: %s is not on PATH" % cmd[0]
                         ) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("reencode: %s timed out" % what) from exc
    if done.returncode != 0:
        raise ValueError("reencode: %s failed: %s"
                         % (what, done.stderr.strip()[:300]))
    return done


def _available_encoders():
    """أسماء المشفّرات المتاحة في ffmpeg المحلي (تُقرأ مرة واحدة)."""
    global _ENCODERS_CACHE
    if _ENCODERS_CACHE is not None:
        return _ENCODERS_CACHE
    if shutil.which("ffmpeg") is None:
        raise ValueError("reencode: ffmpeg is not on PATH")
    done = _run(["ffmpeg", "-hide_banner", "-encoders"],
                _FFPROBE_TIMEOUT_S, "ffmpeg -encoders")
    names = set()
    for line in done.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].startswith("V"):
            names.add(parts[1])
        elif len(parts) >= 2 and parts[0].startswith("A"):
            names.add(parts[1])
    _ENCODERS_CACHE = names
    return names


def _rate(value, what):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or float(value) <= 0:
        raise ValueError("reencode: %s must be a positive number"
                         % what)
    return float(value)


def _int_option(value, what, low, high):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("reencode: %s must be an integer" % what)
    if not low <= value <= high:
        raise ValueError("reencode: %s must be %d..%d"
                         % (what, low, high))
    return value


def _bitrate(value, what):
    if not isinstance(value, str) or not _BITRATE_RE.match(
            value.strip()):
        raise ValueError("reencode: %s %r must look like '1500k' or "
                         "'2M'" % (what, value))
    return value.strip()


def _even(value, what):
    value = _int_option(value, what, 2, 3840)
    if value % 2:
        raise ValueError("reencode: %s must be even (yuv420p), got %d"
                         % (what, value))
    return value


def _round_even(number):
    """أقرب عدد زوجي (ffmpeg scale مع ‎-2‎ يقرّب للزوجي الأقرب)."""
    return max(2, int(round(number / 2.0)) * 2)


def probe_media(path):
    """افحص ملف وسائط بـ ffprobe؛ يعيد وصفًا موحّدًا.

    فيديو واحد إجباري؛ الصوت اختياري (None إن لم يوجد).
    الأرقام العشرية تُقرَّب لـ 3 خانات لتثبيت التقارير.
    """
    if not isinstance(path, (str, Path)) or not str(path):
        raise ValueError("reencode: source must be a file path")
    source = Path(path)
    if not source.is_file():
        raise ValueError("reencode: no such file: %s" % path)
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(source)],
                _FFPROBE_TIMEOUT_S, "ffprobe")
    try:
        data = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("reencode: ffprobe output is not JSON"
                         ) from exc
    streams = data.get("streams") or []
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video) != 1:
        raise ValueError("reencode: expected exactly 1 video stream "
                         "in %s, got %d" % (path, len(video)))
    if len(audio) > 1:
        raise ValueError("reencode: expected at most 1 audio stream "
                         "in %s, got %d" % (path, len(audio)))
    stream = video[0]
    try:
        num, den = (stream.get("avg_frame_rate") or "0/1").split("/")
        fps = float(num) / float(den) if float(den) else 0.0
        width = int(stream.get("width", 0))
        height = int(stream.get("height", 0))
        frames = int(stream.get("nb_frames") or 0)
        v_dur = (float(stream["duration"])
                 if stream.get("duration") else None)
    except (TypeError, ValueError, ZeroDivisionError) as exc:
        raise ValueError("reencode: unreadable video stream "
                         "metadata") from exc
    fmt = data.get("format") or {}
    duration = v_dur
    if duration is None:
        try:
            duration = float(fmt.get("duration") or 0)
        except (TypeError, ValueError):
            duration = 0.0
    out = {"path": str(source), "format": fmt.get("format_name"),
           "duration_s": round(duration, 3),
           "size_bytes": int(fmt.get("size") or 0),
           "video": {"codec": stream.get("codec_name"),
                     "width": width, "height": height,
                     "fps": round(fps, 3), "frames": frames,
                     "duration_s": round(duration, 3),
                     "pix_fmt": stream.get("pix_fmt"),
                     "profile": stream.get("profile")},
           "audio": None}
    if audio:
        stream = audio[0]
        try:
            a_dur = (float(stream["duration"])
                     if stream.get("duration") else duration)
            rate = int(stream.get("sample_rate") or 0)
            channels = int(stream.get("channels") or 0)
        except (TypeError, ValueError) as exc:
            raise ValueError("reencode: unreadable audio stream "
                             "metadata") from exc
        out["audio"] = {"codec": stream.get("codec_name"),
                        "sample_rate": rate, "channels": channels,
                        "duration_s": round(a_dur, 3)}
    return out


def audio_payload_sha256(path):
    """هاش حمولة الصوت كما هي (بلا فك ترميز): ``ffmpeg -f hash``
    على بتات الصوت المنسوخة. مطابق بين المصدر والمخرج iff
    نُسخ الصوت stream-copy دون أي تغيير."""
    done = _run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel",
                 "error", "-i", str(path), "-map", "0:a:0",
                 "-c", "copy", "-f", "hash", "-hash", "sha256", "-"],
                _FFPROBE_TIMEOUT_S, "ffmpeg audio hash")
    text = done.stdout.strip()
    if not text.startswith("SHA256="):
        raise ValueError("reencode: audio hash failed for %s: %r"
                         % (path, text[:100]))
    return text[len("SHA256="):].strip().lower()


def _scale_filter(source_video, width, height, mode):
    """مرشح تحجيم ffmpeg + الأبعاد المتوقعة بعد الترميز.

    ``mode``: ‏"fit" (ملاءمة داخل الهدف بلا قصّ — الأبعاد
    الناتجة قد تختلف عن المطلوب) أو "fill" (ملاءمة + حشو
    أسود للأبعاد المطلوبة بالضبط). بُعد واحد فقط ← الآخر
    ‎-2‎ (يحفظ النسبة، زوجي). بلا أبعاد ← لا مرشح.
    """
    src_w = source_video["width"]
    src_h = source_video["height"]
    if width is None and height is None:
        return None, (src_w, src_h)
    if width is not None and height is None:
        return ("scale=%d:-2" % width,
                (width, _round_even(src_h * width / src_w)))
    if height is not None and width is None:
        return ("scale=-2:%d" % height,
                (_round_even(src_w * height / src_h), height))
    if mode == "fill":
        return ("scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2"
                % (width, height, width, height), (width, height))
    factor = min(width / src_w, height / src_h)
    out_w = max(2, int(src_w * factor // 2) * 2)
    out_h = max(2, int(src_h * factor // 2) * 2)
    return ("scale=%d:%d" % (out_w, out_h), (out_w, out_h))


def _normalize_options(options, source_probe):
    """خيارات المتصل ← خيارات موحّدة؛ خطأ صريح على أي خيار خاطئ."""
    if options is None:
        options = {}
    if not isinstance(options, dict):
        raise ValueError("reencode: options must be a dict")
    codec = str(options.get("video_codec", "libx264")).strip()
    if codec not in _VIDEO_CODECS:
        raise ValueError("reencode: video_codec must be one of %s, "
                         "got %r" % (sorted(_VIDEO_CODECS), codec))
    _, crf_low, crf_high, crf_default = _VIDEO_CODECS[codec]
    crf = options.get("crf")
    bitrate = options.get("video_bitrate")
    if crf is not None and bitrate is not None:
        raise ValueError("reencode: choose either crf or "
                         "video_bitrate, not both")
    if crf is None and bitrate is None:
        crf = crf_default
    if crf is not None:
        crf = _int_option(crf, "crf", crf_low, crf_high)
    if bitrate is not None:
        bitrate = _bitrate(bitrate, "video_bitrate")
    maxrate = options.get("maxrate")
    bufsize = options.get("bufsize")
    if maxrate is not None:
        maxrate = _bitrate(maxrate, "maxrate")
    if bufsize is not None:
        bufsize = _bitrate(bufsize, "bufsize")
    if maxrate is not None and bufsize is None:
        # حد أقصى بلا bufsize لا يعمل في ffmpeg؛ الافتراضي ضعف الحد.
        num = float(maxrate[:-1])
        bufsize = "%gk" % (num * 2) if maxrate.endswith("k") \
            else "%gM" % (num * 2)
    preset = options.get("preset", _DEFAULT_PRESET)
    cpu_used = options.get("cpu_used")
    if codec == "libvpx-vp9":
        if "preset" in options:
            raise ValueError("reencode: preset is for libx264/libx265 "
                             "only — use cpu_used 0..5 for libvpx-vp9")
        cpu_used = _int_option(
            2 if cpu_used is None else cpu_used, "cpu_used", 0, 5)
        preset = None
    else:
        if cpu_used is not None:
            raise ValueError("reencode: cpu_used is for libvpx-vp9 "
                             "only — use preset for %s" % codec)
        preset = str(preset).strip()
        if preset not in _PRESETS:
            raise ValueError("reencode: preset must be one of %s, "
                             "got %r" % (list(_PRESETS), preset))
    width = options.get("width")
    height = options.get("height")
    if width is not None:
        width = _even(width, "width")
    if height is not None:
        height = _even(height, "height")
    mode = str(options.get("resize_mode", "fit")).strip().lower()
    if mode not in ("fit", "fill"):
        raise ValueError("reencode: resize_mode must be 'fit' or "
                         "'fill', got %r" % mode)
    if mode == "fill" and (width is None or height is None):
        raise ValueError("reencode: resize_mode 'fill' needs both "
                         "width and height")
    fps = options.get("fps")
    if fps is not None:
        fps = _int_option(fps, "fps", 1, 60)
    audio_mode = str(options.get("audio", "copy")).strip().lower()
    if audio_mode not in ("copy", "aac", "none"):
        raise ValueError("reencode: audio must be 'copy', 'aac' or "
                         "'none', got %r" % audio_mode)
    if audio_mode == "aac" and source_probe["audio"] is None:
        raise ValueError("reencode: audio 'aac' requested but the "
                         "source has no audio stream")
    audio_bitrate = options.get("audio_bitrate", _DEFAULT_AUDIO_BITRATE)
    audio_rate = options.get("audio_rate")
    audio_channels = options.get("audio_channels")
    if audio_mode == "aac":
        audio_bitrate = _bitrate(audio_bitrate, "audio_bitrate")
        if audio_rate is not None:
            audio_rate = _int_option(audio_rate, "audio_rate",
                                     8000, 192000)
        if audio_channels is not None:
            audio_channels = _int_option(audio_channels,
                                         "audio_channels", 1, 2)
    faststart = options.get("faststart", True)
    if not isinstance(faststart, bool):
        raise ValueError("reencode: faststart must be true/false")
    scale, expected = _scale_filter(source_probe["video"], width,
                                    height, mode)
    return {"video_codec": codec,
            "codec_name": _VIDEO_CODECS[codec][0],
            "crf": crf, "video_bitrate": bitrate,
            "maxrate": maxrate, "bufsize": bufsize,
            "preset": preset, "cpu_used": cpu_used,
            "width": width, "height": height, "resize_mode": mode,
            "scale_filter": scale, "expected_width": expected[0],
            "expected_height": expected[1],
            "fps": fps, "audio": audio_mode,
            "audio_bitrate": audio_bitrate if audio_mode == "aac"
            else None,
            "audio_rate": audio_rate if audio_mode == "aac" else None,
            "audio_channels": audio_channels if audio_mode == "aac"
            else None,
            "faststart": faststart}


def reencode_plan(source, output, options=None):
    """خطة إعادة ترميز موحّدة: probe المصدر + خيارات موحّدة.

    ``source`` ملف فيديو موجود (فيديو واحد إجباري)؛ ``output``
    ملف ‎.mp4‎ جديد لا يوجد بعد. الخطة لا تشغّل شيئًا.
    """
    if not isinstance(source, (str, Path)) or not str(source):
        raise ValueError("reencode: source must be a file path")
    if not isinstance(output, (str, Path)) or not str(output):
        raise ValueError("reencode: output must be a file path")
    out = Path(output)
    if out.suffix.lower() != ".mp4":
        raise ValueError("reencode: output must be an .mp4 file, "
                         "got %r" % str(output))
    if out.exists():
        raise ValueError("reencode: output %s already exists" % out)
    before = probe_media(source)
    opts = _normalize_options(options, before)
    return {"kind": REENCODE_KIND, "capability": CAPABILITY,
            "source": str(source), "output": str(out),
            "before": before, "options": opts,
            "source_has_audio": before["audio"] is not None}


# اسم قصير للباني نفسه.
plan = reencode_plan


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != REENCODE_KIND
            or "before" not in plan or "options" not in plan):
        raise ValueError("not a reencode_plan dict")


def reencode_check(plan):
    """افحص خطة إعادة ترميز؛ الأخطاء تمنع التشغيل.

    مشفّر الفيديو المطلوب غير متاح في ffmpeg المحلي خطأ؛
    صوت copy بلا صوت مصدر تحذير (المخرج فيديو فقط)؛
    إعادة ترميز VP9 بطيئة نسبيًا تحذير.
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    encoders = _available_encoders()
    codec = plan["options"]["video_codec"]
    if codec not in encoders:
        add("encoder-missing", "error",
            "encoder %s is not available in local ffmpeg"
            % codec, "pick another video_codec")
    if plan["options"]["audio"] == "aac" \
            and "aac" not in encoders:
        add("aac-encoder-missing", "error",
            "AAC encoder is not available in local ffmpeg",
            "use audio 'copy' or 'none'")
    if plan["options"]["audio"] == "copy" \
            and not plan["source_has_audio"]:
        add("copy-no-source-audio", "warning",
            "audio 'copy' requested but the source has no audio — "
            "the output will be video-only",
            "use audio 'none' to silence this warning")
    if codec == "libvpx-vp9":
        add("vp9-slow", "warning",
            "VP9 encodes slower than H.264/H.265 on CPU-only "
            "machines", "use libx264 for speed")
    if plan["options"]["crf"] is not None \
            and plan["options"]["crf"] <= 10:
        add("crf-near-lossless", "warning",
            "CRF %d is near-lossless — expect a large output file"
            % plan["options"]["crf"],
            "raise crf for a smaller file")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def reencode_command(plan):
    """أمر ffmpeg الكامل للخطة (يبني الأمر فقط، لا يشغّله)."""
    _require_plan(plan)
    opts = plan["options"]
    src = plan["source"]
    out = plan["output"]
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
           "-y", "-i", src]
    filters = []
    if opts["scale_filter"] is not None:
        filters.append(opts["scale_filter"])
    if opts["fps"] is not None:
        # مرشح fps لا خيار ‎-r‎: ‎-r‎ كمخرج يمدّ الذيل بتقريب
        # الطوابع الزمنية (40 إطارًا @20fps ← 22 إطارًا @10fps
        # بمدة 2.2ث)؛ المرشح يسقط الإطارات حتميًا (20 إطارًا/2.0ث).
        filters.append("fps=%d" % opts["fps"])
    if filters:
        cmd += ["-vf", ",".join(filters)]
    cmd += ["-map", "0:v:0", "-c:v", opts["video_codec"],
            "-pix_fmt", "yuv420p", "-threads", "1"]
    if opts["video_codec"] == "libvpx-vp9":
        cmd += ["-deadline", "good", "-cpu-used",
                str(opts["cpu_used"])]
        if opts["crf"] is not None:
            cmd += ["-b:v", "0", "-crf", str(opts["crf"])]
    else:
        cmd += ["-preset", opts["preset"]]
        if opts["crf"] is not None:
            cmd += ["-crf", str(opts["crf"])]
    if opts["video_bitrate"] is not None:
        cmd += ["-b:v", opts["video_bitrate"]]
    if opts["maxrate"] is not None:
        cmd += ["-maxrate", opts["maxrate"], "-bufsize",
                opts["bufsize"]]
    if plan["source_has_audio"]:
        cmd += ["-map", "0:a:0"]
    if opts["audio"] == "copy" and plan["source_has_audio"]:
        cmd += ["-c:a", "copy"]
    elif opts["audio"] == "aac":
        cmd += ["-c:a", "aac", "-b:a", opts["audio_bitrate"]]
        if opts["audio_rate"] is not None:
            cmd += ["-ar", str(opts["audio_rate"])]
        if opts["audio_channels"] is not None:
            cmd += ["-ac", str(opts["audio_channels"])]
    else:
        cmd += ["-an"]
    if opts["faststart"]:
        cmd += ["-movflags", "+faststart"]
    cmd += ["-map_metadata", "-1", out]
    return cmd


def _verify(plan, after, source_audio_hash=None):
    """تحقق أن المخرج يطابق الخيارات المطلوبة فعلًا.

    كل فحص مسمّى؛ أي فشل يرفض المخرج (fail closed).
    """
    opts = plan["options"]
    before = plan["before"]
    checks = {}
    findings = []

    def check(name, passed, message):
        checks[name] = bool(passed)
        if not passed:
            findings.append({"code": "verify-" + name,
                             "severity": "error", "message": message,
                             "hint": "the encoder did not honour "
                                     "the requested option"})

    video = after["video"]
    check("video_codec", video["codec"] == opts["codec_name"],
          "output codec %s, expected %s"
          % (video["codec"], opts["codec_name"]))
    if opts["width"] is not None and opts["height"] is not None:
        check("resolution",
              (video["width"], video["height"])
              == (opts["expected_width"], opts["expected_height"]),
              "output %dx%d, expected %dx%d"
              % (video["width"], video["height"],
                 opts["expected_width"], opts["expected_height"]))
    elif opts["width"] is not None:
        check("resolution",
              video["width"] == opts["width"]
              and abs(video["height"] - opts["expected_height"]) <= 2,
              "output %dx%d, expected width %d and height ~%d"
              % (video["width"], video["height"], opts["width"],
                 opts["expected_height"]))
    elif opts["height"] is not None:
        check("resolution",
              video["height"] == opts["height"]
              and abs(video["width"] - opts["expected_width"]) <= 2,
              "output %dx%d, expected height %d and width ~%d"
              % (video["width"], video["height"], opts["height"],
                 opts["expected_width"]))
    else:
        check("resolution",
              (video["width"], video["height"])
              == (before["video"]["width"], before["video"]["height"]),
              "output %dx%d, expected source %dx%d"
              % (video["width"], video["height"],
                 before["video"]["width"], before["video"]["height"]))
    want_fps = opts["fps"] if opts["fps"] is not None \
        else before["video"]["fps"]
    check("fps", abs(video["fps"] - want_fps) <= 0.5,
          "output fps %.3f, expected %.3f" % (video["fps"], want_fps))
    check("duration",
          abs(after["duration_s"] - before["duration_s"]) <= 0.15,
          "output duration %.3fs, source %.3fs"
          % (after["duration_s"], before["duration_s"]))
    audio = after["audio"]
    if opts["audio"] == "none" or not plan["source_has_audio"]:
        check("audio", audio is None,
              "output has an audio stream but none was requested")
    elif opts["audio"] == "copy":
        check("audio", audio is not None
              and audio["codec"] == before["audio"]["codec"],
              "output audio codec %s, expected copied %s"
              % (audio["codec"] if audio else None,
                 before["audio"]["codec"]))
        if source_audio_hash is not None and audio is not None:
            out_hash = audio_payload_sha256(plan["output"])
            check("audio_payload", out_hash == source_audio_hash,
                  "audio payload changed — stream-copy proof failed")
    elif opts["audio"] == "aac":
        check("audio", audio is not None and audio["codec"] == "aac",
              "output audio codec %s, expected aac"
              % (audio["codec"] if audio else None))
        if opts["audio_rate"] is not None and audio is not None:
            check("audio_rate",
                  audio["sample_rate"] == opts["audio_rate"],
                  "output audio rate %d, expected %d"
                  % (audio["sample_rate"], opts["audio_rate"]))
        if opts["audio_channels"] is not None and audio is not None:
            check("audio_channels",
                  audio["channels"] == opts["audio_channels"],
                  "output audio channels %d, expected %d"
                  % (audio["channels"], opts["audio_channels"]))
    return {"checks": checks, "findings": findings,
            "ok": all(checks.values())}


def _hashable_probe(probe):
    """نسخة probe بلا مسار/حجم — ما يدخل في هاش التقرير الحتمي."""
    out = {"format": probe.get("format"),
           "duration_s": probe["duration_s"],
           "video": dict(probe["video"]),
           "audio": (dict(probe["audio"])
                     if probe["audio"] is not None else None)}
    return out


def report_sha256(before, after, options, checks):
    """هاش حتمي لبيانات التقرير (probe قبل/بعد + الخيارات +
    نتائج التحقق) — لا يُحسب على بايتات MP4."""
    payload = {"kind": REENCODE_KIND,
               "before": _hashable_probe(before),
               "after": _hashable_probe(after),
               "options": {k: v for k, v in options.items()
                           if k != "scale_filter"},
               "checks": checks}
    blob = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def reencode(source, output, options=None):
    """خط الأنابيب الكامل: probe قبل ← ترميز ← probe بعد ← تحقق.

    يعيد تقريرًا فيه الخطة والأمر والـ probe قبل/بعد ونتائج
    التحقق وهاش بيانات التقرير الحتمي. أي فشل في التحقق
    يرفع ValueError ويرفض المخرج.
    """
    built = reencode_plan(source, output, options)
    check = reencode_check(built)
    if not check["ok"]:
        raise ValueError("reencode: plan failed check: %s"
                         % "; ".join(f["message"]
                                     for f in check["findings"]
                                     if f["severity"] == "error"))
    cmd = reencode_command(built)
    source_hash = None
    if built["options"]["audio"] == "copy" \
            and built["source_has_audio"]:
        source_hash = audio_payload_sha256(source)
    _run(cmd, _FFMPEG_TIMEOUT_S, "ffmpeg reencode")
    after = probe_media(output)
    verified = _verify(built, after, source_hash)
    if not verified["ok"]:
        raise ValueError("reencode: output verification failed: %s"
                         % "; ".join(f["message"]
                                     for f in verified["findings"]))
    result = {"capability": CAPABILITY, "kind": REENCODE_KIND,
              "source": built["source"], "output": built["output"],
              "options": built["options"],
              "command": cmd,
              "before": built["before"], "after": after,
              "checks": verified["checks"],
              "check_findings": check["findings"],
              "verify_findings": verified["findings"],
              "ok": True}
    if source_hash is not None:
        result["source_audio_payload_sha256"] = source_hash
        result["output_audio_payload_sha256"] = \
            audio_payload_sha256(output)
    result["report_sha256"] = report_sha256(
        built["before"], after, built["options"], verified["checks"])
    result["text"] = reencode_text(result)
    return result


def reencode_report(plan):
    """تقرير الخطة: probe المصدر + الخيارات + الأمر + ملاحظات."""
    _require_plan(plan)
    check = reencode_check(plan)
    result = {"capability": CAPABILITY, "kind": REENCODE_KIND,
              "source": plan["source"], "output": plan["output"],
              "before": plan["before"], "options": plan["options"],
              "command": reencode_command(plan),
              "errors": check["errors"], "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"]}
    result["text"] = reencode_text(result)
    return result


def reencode_text(result):
    """سطر ملخص + سطر لكل ملاحظة."""
    before = result["before"]
    opts = result["options"]
    bv = before["video"]
    lines = ["إعادة ترميز %s: %dx%d @ %.2f fps، %s، %s ث — %s "
             "CRF %s — صوت %s"
             % (before["path"], bv["width"], bv["height"], bv["fps"],
                bv["codec"], before["duration_s"],
                opts["video_codec"],
                opts["crf"] if opts["crf"] is not None
                else "bitrate " + str(opts["video_bitrate"]),
                opts["audio"])]
    after = result.get("after")
    if after is not None:
        av = after["video"]
        lines.append("المخرج %s: %dx%d @ %.2f fps، %s، %s ث — %s"
                     % (after["path"], av["width"], av["height"],
                        av["fps"], av["codec"], after["duration_s"],
                        "كل الفحوصات ناجحة"
                        if result.get("ok") else "فشل التحقق"))
    for f in result.get("findings", []) + \
            result.get("verify_findings", []):
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- ربط السجل

def _reencode_handler(payload):
    if not isinstance(payload, dict) or "source" not in payload \
            or "output" not in payload:
        raise ValueError("reencode needs {'source': ..., "
                         "'output': ..., 'options': ...?}")
    return reencode(payload["source"], payload["output"],
                    payload.get("options"))


HANDLERS = {CAPABILITY: _reencode_handler}
INFO = {
    CAPABILITY: ("أعد ترميز ملف فيديو موجود: كودك/CRF/معدل بت/دقة/"
                 "إطارات، مع حفظ الصوت أو إعادة ترميزه، وتقرير "
                 "probe قبل/بعد متحقق منه",
                 "source, output, options?"),
}
