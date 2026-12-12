"""Find stereo soundtrack windows that lose energy when folded to mono."""
import argparse
import json
import math
from pathlib import Path
from struct import iter_unpack
import wave


def audit(path, *, window_ms=100, loss_db=6, quiet_dbfs=-60):
    if type(window_ms) is not int or not 50 <= window_ms <= 2000:
        raise ValueError("window must be 50–2000 ms")
    if type(loss_db) not in (int, float) or not 3.1 <= loss_db <= 60:
        raise ValueError("loss limit must be 3.1–60 dB")
    if type(quiet_dbfs) not in (int, float) or not -100 <= quiet_dbfs <= -20:
        raise ValueError("quiet floor must be -100 to -20 dBFS")

    windows, ranges = [], []
    active = 0
    try:
        with wave.open(str(path), "rb") as track:
            rate, total = track.getframerate(), track.getnframes()
            if (track.getnchannels() != 2 or track.getsampwidth() != 2
                    or not 8000 <= rate <= 96000 or track.getcomptype() != "NONE"):
                raise ValueError("expected a stereo PCM16 WAV at 8–96 kHz")
            if not 1 <= total <= rate * 600:
                raise ValueError("expected at least one sample and at most 600 seconds")
            start, i = 0, 1
            while start < total:
                end = min(i * rate * window_ms // 1000, total)
                count = end-start
                raw = track.readframes(count)
                if len(raw) != count * 4:
                    raise ValueError("truncated stereo PCM frames")
                stereo, folded = 0, 0
                for left, right in iter_unpack("<hh", raw):
                    stereo += left*left + right*right
                    folded += (left+right)**2
                level = 10*math.log10(stereo / (2*count*32768**2)) if stereo else None
                change = 10*math.log10(folded / (2*stereo)) if stereo and folded else None
                if level is None or level < quiet_dbfs:
                    status = "quiet"
                else:
                    active += 1
                    status = ("cancelled" if change is None else
                              "loss" if change < -loss_db else "ok")
                if status in ("cancelled", "loss"):
                    if ranges and ranges[-1][1] == start:
                        ranges[-1][1] = end
                    else:
                        ranges.append([start, end])
                windows.append({"start_sample": start, "end_sample": end, "status": status,
                                "stereo_rms_dbfs": None if level is None else round(level, 4),
                                "fold_change_db": None if change is None else round(change, 4)})
                start, i = end, i+1
    except (wave.Error, EOFError, OSError) as exc:
        raise ValueError("expected a readable stereo PCM16 WAV") from exc

    return {"schema": "white-rose.mono-review.v1",
            "passed": None if not active else not ranges,
            "status": "inconclusive_quiet" if not active else ("loss" if ranges else "pass"),
            "sample_rate": rate, "samples_per_channel": total, "window_ms": window_ms,
            "loss_limit_db": loss_db, "quiet_floor_dbfs": quiet_dbfs,
            "active_windows": active, "loss_ranges_samples": ranges, "windows": windows}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wave", type=Path)
    parser.add_argument("--window-ms", type=int, default=100)
    parser.add_argument("--loss-db", type=float, default=6)
    parser.add_argument("--quiet-dbfs", type=float, default=-60)
    args = parser.parse_args(argv)
    try:
        report = audit(args.wave, window_ms=args.window_ms, loss_db=args.loss_db,
                       quiet_dbfs=args.quiet_dbfs)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(report, allow_nan=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
