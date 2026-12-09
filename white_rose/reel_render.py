"""رندر فعلي لريل كامل: خطة reel_assemble ← إطارات film_render
← MP4 + صوت أصلي stream-copy.

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء، من دراسة نموذج
تجميع/رندر الريل في golden-dragon-alloy-private (دراسة فقط —
لا نسخ حرفي ولا استيراد):

* فكرة النموذج: خطة ريل واحدة (لقطات + صوت + نص + خلفية
  + خاتمة) تُرندر إطارًا إطارًا ثم تُجمَّع فيديو واحدًا مع
  صوته الأصلي كما هو. هذه الوحدة تنفّذ ذلك فوق وحدتي
  الوردة ``reel_assemble`` (الخطة) و``film_render`` (رسم
  الإطارات وتجميع MP4 الصامت) — استدعاء داخلي فقط، لا
  استيراد من أي ريبو قديم.
* الصوت يُنسخ stream-copy (``-c:a copy``) بلا إعادة ترميز:
  كودك الصوت في المخرج مطابق لكودك المصدر، وحمولة الصوت
  (هاش ``ffmpeg -f hash`` لبتات الصوت) مطابقة بايتًا
  بايتًا — لا فك ترميز ولا إعادة ترميز في أي خطوة.
* الخلفيات في خطة reel_assemble أسماء (مثل «فجر وردي»)
  لا ألوان؛ تُحوَّل إلى لون ``#rrggbb`` حتمي من هاش SHA-256
  للاسم نفسه، أو تُستخدَم كما هي إن كانت ``#rrggbb``.
* أسطر النص تُقصُّ على حدود كل لقطة وتُحوَّل إلى عناصر
  نص في film_render بأزمنة محلية للقطة.

الصوت التركيبي للـ demo: ملف WAV نغمة sine يولَّده
``make_sine_wav`` بـ stdlib (wave) فقط — لا وسائط حقيقية
من أي ريبو.

الحدود بصدق: لا GPU، لا motion blur، لا توليد فيديو
بالذكاء الاصطناعي (محظور إقليميًا)، لا Blender، لا حركة
كاميرا — الإطارات ثابتة والعناصر تُكشف فقط بتقدم زمني
داخل اللقطة. بايتات MP4 قد تختلف بين إصدارات ffmpeg،
فهاش الـ demo على بيانات الرندر (الخطة + هاشات الإطارات)
لا على بايتات MP4. الصوت المنسوخ stream-copy يبقى
بنفس كودكه الأصلي (WAV مثلًا يبقى pcm_s16le داخل MP4).
"""

import hashlib
import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

from . import film_render as fr
from . import reel_assemble as ra

REEL_RENDER_KIND = "white-rose-reel-render/1"
CAPABILITY = "render.reel_render"

# افتراضي صغير سريع للرندر المحلي (CPU فقط).
DEFAULT_WIDTH = 240
DEFAULT_HEIGHT = 426
DEFAULT_FPS = 5
MAX_TOTAL_FRAMES = 300  # حد film_render نفسه
_AUDIO_TOL_S = 0.055    # تسامح مطابقة مدة الصوت ومدة الريل

_FFMPEG_TIMEOUT_S = 120
_FFPROBE_TIMEOUT_S = 30

# لوحة احتياطية للقطات بلا اسم خلفية.
_FALLBACK_BACKGROUNDS = ("#0f172a", "#7c2d12", "#134e4a",
                         "#1e3a5f", "#3b0764")


def make_sine_wav(path, duration_s=2.0, freq=440.0,
                  sample_rate=8000, amplitude=0.5):
    """ولّد ملف WAV نغمة sine أحادية (stdlib wave فقط).

    حتمي لنفس المدخلات: نفس عدد العينات ونفس البايتات.
    يعيد مسار الملف ومدته وتردده ومعدل عيناته وهاش بايتاته.
    """
    if isinstance(duration_s, bool) \
            or not isinstance(duration_s, (int, float)) \
            or duration_s <= 0:
        raise ValueError("reel_render: duration_s must be > 0, "
                         "got %r" % (duration_s,))
    if isinstance(freq, bool) or not isinstance(freq, (int, float)) \
            or not 20 <= freq <= 4000:
        raise ValueError("reel_render: freq must be 20..4000 Hz, "
                         "got %r" % (freq,))
    if isinstance(sample_rate, bool) \
            or not isinstance(sample_rate, int) or sample_rate <= 0:
        raise ValueError("reel_render: sample_rate must be a "
                         "positive integer, got %r" % (sample_rate,))
    if isinstance(amplitude, bool) \
            or not isinstance(amplitude, (int, float)) \
            or not 0 < amplitude <= 1.0:
        raise ValueError("reel_render: amplitude must be 0 < a <= 1, "
                         "got %r" % (amplitude,))
    count = int(round(float(duration_s) * sample_rate))
    if count <= 0:
        raise ValueError("reel_render: duration too short for "
                         "sample_rate %d" % sample_rate)
    peak = int(32767 * amplitude)
    frames = b"".join(
        struct.pack("<h", int(peak * math.sin(
            2 * math.pi * freq * i / sample_rate)))
        for i in range(count))
    out = Path(path)
    if out.exists():
        raise ValueError("reel_render: wav output %s already exists"
                         % out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(frames)
    return {"path": str(out), "duration_s": count / sample_rate,
            "freq_hz": float(freq), "sample_rate": sample_rate,
            "channels": 1, "sample_count": count,
            "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}


def _background_color(name, index):
    """اسم خلفية ← لون ``#rrggbb`` حتمي (هاش الاسم، أو كما هو
    إن كان لونًا، أو لون احتياطي من اللوحة حسب ترتيب اللقطة)."""
    if isinstance(name, str) and name.strip():
        text = name.strip()
        if text.startswith("#") and len(text) in (4, 7):
            try:
                fr._parse_color(text, "background")
                hexpart = text.lstrip("#")
                if len(hexpart) == 3:
                    hexpart = "".join(ch * 2 for ch in hexpart)
                return "#" + hexpart.lower()
            except ValueError:
                pass
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        return "#%02x%02x%02x" % (digest[0], digest[1], digest[2])
    return _FALLBACK_BACKGROUNDS[index % len(_FALLBACK_BACKGROUNDS)]


def _derived_color(seed, offset):
    """لون عنصر مشتق حتميًا من نص بذرة (هاش SHA-256)."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return "#%02x%02x%02x" % (digest[offset % 29],
                              digest[(offset + 1) % 29],
                              digest[(offset + 2) % 29])


def _fits(text, size, width):
    """هل يتسع النص تقريبًا في عرض الإطار؟ (تقدير محافظ)."""
    return len(text) * size * 0.6 <= width * 0.95


def _shot_elements(segment, width, height, text_lines, skipped):
    """عناصر film_render للقطة واحدة: دائرة تكشف + خط + نص
    الوصف + أسطر النص المقصوصة على اللقطة."""
    duration = segment["duration"]
    start = segment["start"]
    end = segment["end"]
    elements = [
        {"type": "circle",
         "center": [width // 2, height // 2],
         "radius": min(width, height) // 4,
         "color": _derived_color(segment["id"] + ":circle", 0),
         "fill": True, "start": 0.0, "end": duration},
        {"type": "line",
         "points": [[width // 10, int(height * 0.62)],
                    [width * 9 // 10, int(height * 0.62)]],
         "color": _derived_color(segment["id"] + ":line", 5),
         "width": 3, "start": 0.0, "end": duration},
    ]
    description = (segment.get("description") or "").strip()
    if description:
        size = max(16, width // 10)
        if _fits(description, size, width):
            elements.append({"type": "text", "text": description,
                             "position": [width // 2, int(height * 0.14)],
                             "size": size, "color": "#f8fafc",
                             "start": 0.0, "end": duration})
        else:
            skipped.append({"segment": segment["id"],
                            "kind": "description-too-wide",
                            "text": description})
    text_size = max(16, width // 8)
    for line in text_lines:
        local_start = max(0.0, round(line["start"] - start, 3))
        local_end = min(duration, round(line["end"] - start, 3))
        if local_end <= local_start:
            continue
        if not _fits(line["text"], text_size, width):
            skipped.append({"segment": segment["id"],
                            "kind": "text-too-wide",
                            "text": line["text"]})
            continue
        elements.append({"type": "text", "text": line["text"],
                         "position": [width // 2, int(height * 0.85)],
                         "size": text_size, "color": "#f8fafc",
                         "start": local_start, "end": local_end})
    return elements


def _require_reel_plan(plan):
    if not isinstance(plan, dict):
        raise ValueError("reel_render: plan must be a dict")
    if plan.get("kind") == ra.REEL_ASSEMBLE_KIND:
        if not isinstance(plan.get("segments"), list):
            raise ValueError("reel_render: reel plan has no segments")
        return plan
    if "shots" in plan and "audio" in plan:
        return ra.reel_assemble_plan(plan)
    raise ValueError("reel_render: plan must be a reel_assemble plan "
                     "or a {'shots': [...], 'audio': {...}} payload")


def reel_render_plan(plan, width=DEFAULT_WIDTH,
                     height=DEFAULT_HEIGHT, fps=DEFAULT_FPS):
    """حوّل خطة ريل إلى خطة رندر موحّدة مع خطة فيلم جاهزة.

    ``plan`` خطة reel_assemble (أو الحمولة الخام نفسها
    ``{'shots': [...], 'audio': {...}}``) أو خطة رندر ريل
    مبنية من قبل (يُعاد اشتقاقها من خطة الريل المضمّنة
    بالأبعاد المطلوبة). خطة فارغة بلا لقطات: ``ValueError``
    واضح. الأبعاد زوجية (H.264 yuv420p)، والافتراضي
    240×426 و5 إطارات/ث، وإجمالي الإطارات ≤ 300.
    """
    if isinstance(plan, dict) and plan.get("kind") == REEL_RENDER_KIND:
        reel_plan = plan["reel_plan"]
    else:
        reel_plan = _require_reel_plan(plan)
    segments = reel_plan.get("segments") or []
    if not segments:
        raise ValueError("reel_render: empty reel — at least one "
                         "shot is required")
    if isinstance(width, bool) or not isinstance(width, int) \
            or not 16 <= width <= fr.MAX_WIDTH or width % 2:
        raise ValueError("reel_render: width must be even, 16..%d"
                         % fr.MAX_WIDTH)
    if isinstance(height, bool) or not isinstance(height, int) \
            or not 16 <= height <= fr.MAX_HEIGHT or height % 2:
        raise ValueError("reel_render: height must be even, 16..%d"
                         % fr.MAX_HEIGHT)
    if isinstance(fps, bool) or not isinstance(fps, int) \
            or not fr.MIN_FPS <= fps <= fr.MAX_FPS:
        raise ValueError("reel_render: fps must be %d..%d"
                         % (fr.MIN_FPS, fr.MAX_FPS))
    check = ra.reel_assemble_check(reel_plan)
    if not check["ok"]:
        raise ValueError("reel_render: reel plan failed check: %s"
                         % "; ".join(f["message"] for f in check["findings"]
                                     if f["severity"] == "error"))
    skipped = []
    shots = []
    for i, segment in enumerate(segments):
        background = _background_color(segment.get("background"), i)
        shots.append({
            "label": segment["id"],
            "duration_s": segment["duration"],
            "background": background,
            "elements": _shot_elements(
                segment, width, height,
                reel_plan.get("text_lines") or [], skipped),
        })
    film_plan = fr.film_render_plan({"width": width, "height": height,
                                     "fps": fps, "shots": shots})
    return {"kind": REEL_RENDER_KIND, "capability": CAPABILITY,
            "reel_plan": reel_plan, "film_plan": film_plan,
            "width": width, "height": height, "fps": fps,
            "shot_count": len(shots),
            "segment_count": len(segments),
            "text_line_count": len(reel_plan.get("text_lines") or []),
            "total_frames": film_plan["total_frames"],
            "duration_s": film_plan["duration_s"],
            "audio": reel_plan.get("audio"),
            "skipped_text": skipped}


# اسم قصير للباني نفسه.
plan = reel_render_plan


def _require_plan(plan):
    if (not isinstance(plan, dict) or plan.get("kind") != REEL_RENDER_KIND
            or "film_plan" not in plan or "reel_plan" not in plan):
        raise ValueError("not a reel_render_plan dict")


def reel_render_check(plan):
    """افحص خطة رندر ريل؛ الأخطاء تمنع الرندر والتحذيرات تُسجَّل.

    يمرّر ملاحظات film_render (ومنها: نص عربي بلا خط عربي
    خطأ)، ويضيف: خطة بلا شرائح خطأ، وملف صوت الخطة غير
    موجود على القرص تحذير (الرندر يصمت حينها ما لم يُمرَّر
    صوت صراحةً).
    """
    _require_plan(plan)
    findings = []

    def add(code, severity, message, hint):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint})

    if not plan["reel_plan"].get("segments"):
        add("empty-reel", "error", "reel plan has no segments",
            "give at least one shot")
    film_check = fr.film_render_check(plan["film_plan"])
    for finding in film_check["findings"]:
        add("film-" + finding["code"], finding["severity"],
            finding["message"], finding["hint"])
    audio = plan.get("audio") or {}
    audio_path = audio.get("path")
    if audio_path and not os.path.isfile(audio_path):
        add("audio-file-missing", "warning",
            "plan audio %r is not on disk — the reel will render "
            "silent unless an audio file is passed explicitly"
            % audio_path,
            "pass an existing audio file, or render silent")
    for item in plan.get("skipped_text") or []:
        add("text-skipped", "warning",
            "%s text %r in segment %r did not fit the frame and "
            "was not drawn" % (item["kind"], item["text"],
                               item["segment"]),
            "shorten the text or widen the frame")
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = len(findings) - errors
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings}


def reel_render_report(plan):
    """تقرير الخطة: أعداد + ملاحظات + نص، جاهز لـ JSON."""
    _require_plan(plan)
    check = reel_render_check(plan)
    result = {"capability": CAPABILITY, "kind": REEL_RENDER_KIND,
              "width": plan["width"], "height": plan["height"],
              "fps": plan["fps"], "shot_count": plan["shot_count"],
              "segment_count": plan["segment_count"],
              "text_line_count": plan["text_line_count"],
              "total_frames": plan["total_frames"],
              "duration_s": plan["duration_s"],
              "audio_path": (plan.get("audio") or {}).get("path"),
              "audio_duration_s": (plan.get("audio") or {}).get(
                  "duration"),
              "errors": check["errors"],
              "warnings": check["warnings"],
              "ok": check["ok"], "findings": check["findings"],
              "segments": plan["reel_plan"]["segments"],
              "text_lines": plan["reel_plan"].get("text_lines") or [],
              "skipped_text": plan.get("skipped_text") or []}
    result["text"] = reel_render_text(plan)
    return result


def reel_render_text(plan):
    """سطر ملخص + سطر لكل ملاحظة."""
    _require_plan(plan)
    check = reel_render_check(plan)
    status = ("جاهزة للرندر" if check["ok"]
              else "%d خطأ — ممنوعة الرندر" % check["errors"])
    audio = (plan.get("audio") or {}).get("path")
    audio_note = ("صوت: %s" % audio) if audio else "بلا صوت"
    lines = ["رندر ريل: %dx%d / %d fps / %d لقطة / %d إطار / %s ث — "
             "%s — %s"
             % (plan["width"], plan["height"], plan["fps"],
                plan["shot_count"], plan["total_frames"],
                plan["duration_s"], status, audio_note)]
    for f in check["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------- أدوات ffmpeg

def _run(cmd, timeout, what):
    try:
        done = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout)
    except FileNotFoundError as exc:
        raise ValueError("reel_render: %s is not on PATH" % cmd[0]
                         ) from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("reel_render: %s timed out" % what) from exc
    if done.returncode != 0:
        raise ValueError("reel_render: %s failed: %s"
                         % (what, done.stderr.strip()[:300]))
    return done


def audio_info(path):
    """افحص ملف صوت بـ ffprobe؛ يعيد كودك/عينة/قنوات/مدة."""
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(path)],
                _FFPROBE_TIMEOUT_S, "ffprobe audio")
    try:
        data = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("reel_render: ffprobe output is not JSON"
                         ) from exc
    streams = [s for s in (data.get("streams") or [])
               if s.get("codec_type") == "audio"]
    if len(streams) != 1:
        raise ValueError("reel_render: expected exactly 1 audio "
                         "stream in %s, got %d"
                         % (path, len(streams)))
    stream = streams[0]
    return {"codec": stream.get("codec_name"),
            "sample_rate": int(stream.get("sample_rate") or 0),
            "channels": int(stream.get("channels") or 0),
            "duration_s": float(stream.get("duration")
                                or (data.get("format") or {}).get(
                                    "duration") or 0.0)}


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
        raise ValueError("reel_render: audio hash failed for %s: %r"
                         % (path, text[:100]))
    return text[len("SHA256="):].strip().lower()


def probe_reel_mp4(path):
    """افحص MP4 بـ ffprobe؛ يعيد الفيديو والصوت (إن وُجد)."""
    done = _run(["ffprobe", "-v", "error", "-show_format",
                 "-show_streams", "-of", "json", str(path)],
                _FFPROBE_TIMEOUT_S, "ffprobe")
    try:
        data = json.loads(done.stdout)
    except json.JSONDecodeError as exc:
        raise ValueError("reel_render: ffprobe output is not JSON"
                         ) from exc
    streams = data.get("streams") or []
    video = [s for s in streams if s.get("codec_type") == "video"]
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    if len(video) != 1 or len(streams) not in (1, 2) \
            or len(audio) > 1:
        raise ValueError("reel_render: expected 1 video stream and "
                         "at most 1 audio stream, got %d streams"
                         % len(streams))
    stream = video[0]
    rate = stream.get("r_frame_rate") or "0/1"
    try:
        num, den = rate.split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    video_info = {"codec": stream.get("codec_name"),
                  "width": int(stream.get("width", 0)),
                  "height": int(stream.get("height", 0)),
                  "fps": fps,
                  "frames": int(stream.get("nb_frames") or 0),
                  "duration_s": float(stream.get("duration") or 0.0)}
    audio_info_out = None
    if audio:
        stream = audio[0]
        audio_info_out = {
            "codec": stream.get("codec_name"),
            "sample_rate": int(stream.get("sample_rate") or 0),
            "channels": int(stream.get("channels") or 0),
            "duration_s": float(stream.get("duration") or 0.0)}
    return {"video": video_info, "audio": audio_info_out,
            "duration_s": float((data.get("format") or {}).get(
                "duration") or 0.0),
            "stream_count": len(streams)}


def assemble_reel_mp4(film_plan, frames_dir, out_path,
                      audio_path=None):
    """جمّع الإطارات إلى MP4، ثم انسخ الصوت stream-copy إن وُجد.

    خطوتان: MP4 صامت عبر ``film_render.assemble_mp4``، ثم
    mux ثانٍ ``-c copy`` يضم الصوت الأصلي كما هو. يتحقق
    بـ ffprobe أن الفيديو مطابق للخطة، وأن كودك الصوت في
    المخرج مطابق لكودك المصدر، وأن حمولة الصوت مطابقة
    بايتًا بايتًا (هاش ``-f hash``).
    """
    fr._require_plan(film_plan)
    out = Path(out_path)
    if out.exists():
        raise ValueError("reel_render: output %s already exists" % out)
    if out.suffix.lower() != ".mp4":
        raise ValueError("reel_render: output must be an .mp4 file")
    out.parent.mkdir(parents=True, exist_ok=True)
    source_audio = None
    if audio_path is not None:
        audio_file = Path(audio_path)
        if not audio_file.is_file():
            raise ValueError("reel_render: audio file not found: %s"
                             % audio_path)
        source_audio = audio_info(audio_file)
        if abs(source_audio["duration_s"]
               - film_plan["duration_s"]) > _AUDIO_TOL_S:
            raise ValueError("reel_render: audio lasts %.3fs but the "
                             "reel lasts %.3fs"
                             % (source_audio["duration_s"],
                                film_plan["duration_s"]))
        source_audio["payload_sha256"] = audio_payload_sha256(
            audio_file)
        source_audio["path"] = str(audio_file)
    with tempfile.TemporaryDirectory(
            dir=str(out.parent), prefix=".white-rose-reel-") as tmp:
        silent = Path(tmp) / "silent.mp4"
        fr.assemble_mp4(film_plan, frames_dir, str(silent))
        if source_audio is None:
            os.replace(silent, out)
            probe = probe_reel_mp4(out)
            return {"mp4": str(out), "probe": probe, "audio": None}
        _run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel",
              "error", "-i", str(silent), "-i", str(audio_path),
              "-map", "0:v:0", "-map", "1:a:0", "-c", "copy",
              "-movflags", "+faststart", str(out)],
             _FFMPEG_TIMEOUT_S, "ffmpeg mux audio")
    probe = probe_reel_mp4(out)
    video = probe["video"]
    if (video["codec"], video["width"], video["height"],
            video["frames"]) != ("h264", film_plan["width"],
                                 film_plan["height"],
                                 film_plan["total_frames"]):
        raise ValueError("reel_render: MP4 verify failed — probe "
                         "%s %dx%d %d frames, expected h264 %dx%d "
                         "%d frames"
                         % (video["codec"], video["width"],
                            video["height"], video["frames"],
                            film_plan["width"], film_plan["height"],
                            film_plan["total_frames"]))
    if abs(video["fps"] - film_plan["fps"]) > 0.01:
        raise ValueError("reel_render: MP4 fps %.3f, expected %d"
                         % (video["fps"], film_plan["fps"]))
    if probe["audio"] is None:
        raise ValueError("reel_render: audio stream missing from "
                         "muxed MP4")
    if probe["audio"]["codec"] != source_audio["codec"]:
        raise ValueError("reel_render: audio codec changed in mux: "
                         "%s -> %s (stream-copy must keep the codec)"
                         % (source_audio["codec"],
                            probe["audio"]["codec"]))
    out_payload = audio_payload_sha256(out)
    audio_report = dict(source_audio)
    audio_report["copied"] = True
    audio_report["output_payload_sha256"] = out_payload
    audio_report["payload_match"] = (
        out_payload == source_audio["payload_sha256"])
    if not audio_report["payload_match"]:
        raise ValueError("reel_render: audio payload changed in mux "
                         "— stream-copy proof failed")
    return {"mp4": str(out), "probe": probe, "audio": audio_report}


def render_reel(plan, out_mp4, audio_path=None, width=DEFAULT_WIDTH,
                height=DEFAULT_HEIGHT, fps=DEFAULT_FPS,
                frames_dir=None):
    """خط الأنابيب الكامل: خطة ريل ← إطارات PNG ← MP4 ← صوت
    stream-copy ← تحقق ffprobe.

    ``plan`` خطة reel_assemble أو حمولتها الخام. ``audio_path``
    ملف صوت صراحةً؛ إن لم يُمرَّر يُستخدَم مسار صوت الخطة
    إن كان موجودًا على القرص، وإلا رندر صامت. ``frames_dir``
    مجلد الإطارات (افتراضي ``<اسم المخرج>_frames`` بجانب
    المخرج). يعيد تقريرًا فيه الخطة والإطارات والـ probe
    وإثبات نسخ الصوت وهاش بيانات الرندر الحتمي.
    """
    built = reel_render_plan(plan, width, height, fps)
    check = reel_render_check(built)
    if not check["ok"]:
        raise ValueError("reel_render: plan failed check: %s"
                         % "; ".join(f["message"]
                                     for f in check["findings"]
                                     if f["severity"] == "error"))
    out = Path(out_mp4)
    if out.exists():
        raise ValueError("reel_render: output %s already exists" % out)
    if audio_path is None:
        plan_audio = (built.get("audio") or {}).get("path")
        if plan_audio and os.path.isfile(plan_audio):
            audio_path = plan_audio
    frames = frames_dir or str(out.parent / (out.stem + "_frames"))
    frames_report = fr.render_frames(built["film_plan"], frames)
    assembled = assemble_reel_mp4(built["film_plan"], frames,
                                  out_mp4, audio_path)
    result = reel_render_report(built)
    result["frames"] = frames_report
    result["mp4"] = assembled["mp4"]
    result["probe"] = assembled["probe"]
    result["audio"] = assembled["audio"]
    result["render_data_sha256"] = fr.render_data_hash(
        built["film_plan"], frames_report)
    return result


# ---------------------------------------------------------- ربط السجل

def _reel_render_handler(payload):
    if not isinstance(payload, dict) or "plan" not in payload \
            or "out_mp4" not in payload:
        raise ValueError("reel_render needs {'plan': ..., "
                         "'out_mp4': ...}")
    return render_reel(payload["plan"], payload["out_mp4"],
                       payload.get("audio"),
                       payload.get("width", DEFAULT_WIDTH),
                       payload.get("height", DEFAULT_HEIGHT),
                       payload.get("fps", DEFAULT_FPS),
                       payload.get("frames_dir"))


HANDLERS = {CAPABILITY: _reel_render_handler}
INFO = {
    CAPABILITY: ("رندر ريل كامل فعليًا: خطة reel_assemble ← إطارات "
                 "film_render ← MP4 + صوت أصلي stream-copy "
                 "بلا إعادة ترميز", "plan, out_mp4, audio?, width?, "
                 "height?, fps?, frames_dir?"),
}
