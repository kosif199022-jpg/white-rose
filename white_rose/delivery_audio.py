"""Review mono playback and optional stereo routing directly from a local MP4 or MOV."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import wave

from . import mono_review, stereo_map

_MAX_FILE = 1 << 30
_MAX_DECODE = 240_000_000


def align_tail(reference, decoded, scratch, allowed_tail):
    """Copy exactly the declared reference length, only when explicitly allowed."""
    if type(allowed_tail) is not int or not 0 <= allowed_tail <= 4096:
        raise ValueError("tail padding allowance must be 0–4096 samples")
    try:
        with wave.open(str(reference), "rb") as a, wave.open(str(decoded), "rb") as b:
            rate, n = stereo_map._format(a)
            if rate != b.getframerate():
                raise ValueError("reference and export must share a sample rate")
            if b.getnchannels() != 2 or b.getsampwidth() != 2 or b.getcomptype() != "NONE":
                raise ValueError("decoded audio must be stereo PCM16")
            delta = b.getnframes()-n
            if delta < 0:
                raise ValueError("export is shorter than the reference")
            if delta > allowed_tail:
                raise ValueError("export exceeds the explicit tail padding allowance")
            if delta == 0:
                return decoded, 0
            with wave.open(str(scratch), "wb") as out:
                out.setparams((2, 2, rate, 0, "NONE", "not compressed"))
                for start in range(0, n, 8192):
                    count = min(8192, n-start)
                    block = b.readframes(count)
                    if len(block) != count*4:
                        raise ValueError("truncated decoded WAV")
                    out.writeframesraw(block)
            if len(b.readframes(delta)) != delta*4:
                raise ValueError("truncated decoded WAV tail")
    except (OSError, wave.Error, EOFError) as exc:
        raise ValueError("reference and export must be readable WAV files") from exc
    return scratch, delta


def check_wav(decoded, reference, scratch, allowed_tail):
    if reference is None and allowed_tail:
        raise ValueError("tail allowance requires a reference")
    path, tail = (decoded,0) if reference is None else align_tail(reference,decoded,scratch,allowed_tail)
    mono = mono_review.audit(path)
    stereo = stereo_map.audit(reference,path) if reference is not None else None
    return {"schema":"white-rose.delivery-audio.v1",
            "passed":mono["passed"] is True and (stereo is None or stereo["passed"] is True),
            "ignored_tail_samples":tail, "mono":mono, "stereo_reference":stereo}


def check(video, *, reference=None, allowed_tail=0):
    video = Path(video)
    if (video.suffix.lower() not in (".mp4", ".mov") or not video.is_file()
            or not 0 < video.stat().st_size <= _MAX_FILE):
        raise ValueError("expected a local MP4 or MOV no larger than 1 GiB")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("FFmpeg is required")
    with TemporaryDirectory(prefix="white-rose-audio-") as directory:
        decoded = Path(directory)/"decoded.wav"
        args = [ffmpeg, "-nostdin", "-v", "error", "-xerror",
                "-protocol_whitelist", "file", "-f", "mov", "-enable_drefs", "0",
                "-i", str(video.resolve()), "-map", "0:a:0", "-vn", "-sn", "-dn",
                "-fs", str(_MAX_DECODE), "-c:a", "pcm_s16le", str(decoded)]
        try:
            run = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL, check=False, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise ValueError("could not decode the first audio stream within the review limit") from exc
        if run.returncode or not decoded.is_file():
            raise ValueError("could not decode the first audio stream from the video")
        if decoded.stat().st_size >= _MAX_DECODE:
            raise ValueError("decoded audio exceeded the review limit")
        return check_wav(decoded, reference, Path(directory)/"aligned.wav", allowed_tail)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--reference", type=Path)
    p.add_argument("--allow-tail-samples", type=int, default=0)
    opts = p.parse_args(argv)
    try:
        report = check(opts.video, reference=opts.reference, allowed_tail=opts.allow_tail_samples)
    except (ValueError, OSError) as exc:
        p.error(str(exc))
    print(json.dumps(report, allow_nan=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
