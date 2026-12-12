"""Verify left/right routing and polarity against a time-aligned stereo reference."""
import argparse
import json
from math import sqrt
from pathlib import Path
from struct import iter_unpack
import wave

_CHANNELS = ("left", "right")
_MIN_MATCH = .90
_MIN_MARGIN = .10


def _format(track):
    rate = track.getframerate()
    n = track.getnframes()
    if (track.getnchannels() != 2 or track.getsampwidth() != 2
            or track.getcomptype() != "NONE" or not 8000 <= rate <= 96000):
        raise ValueError("expected stereo PCM16 WAV at 8–96 kHz")
    if not rate//4 <= n <= 60*rate:
        raise ValueError("analyze a 0.25–60 second excerpt")
    return rate, n


def _correlation(n, a, b, aa, bb, ab):
    left, right = n*aa-a*a, n*bb-b*b
    if not left or not right:
        return None
    return max(-1.0, min(1.0, (n*ab-a*b)/sqrt(left*right)))


def _matrix(a, b, n):
    sums, squares, xy = [0]*4, [0]*4, [0]*5
    for start in range(0, n, 8192):
        count = min(n-start, 8192)
        raw_a, raw_b = a.readframes(count), b.readframes(count)
        if len(raw_a) != count*4 or len(raw_b) != count*4:
            raise ValueError("truncated stereo PCM frames")
        for (x,y),(u,v) in zip(iter_unpack("<hh", raw_a), iter_unpack("<hh", raw_b)):
            sums[0] += x
            sums[1] += y
            sums[2] += u
            sums[3] += v
            squares[0] += x*x
            squares[1] += y*y
            squares[2] += u*u
            squares[3] += v*v
            xy[0] += x*u
            xy[1] += x*v
            xy[2] += y*u
            xy[3] += y*v
            xy[4] += x*y

    def corr(i, j, k):
        return _correlation(n, sums[i], sums[j], squares[i], squares[j], xy[k])

    return [[corr(0,2,0), corr(0,3,1)], [corr(1,2,2), corr(1,3,3)]], corr(0,1,4)


def audit(reference, output):
    try:
        with wave.open(str(reference), "rb") as a, wave.open(str(output), "rb") as b:
            rate, n = _format(a)
            if (rate, n) != _format(b):
                raise ValueError("choose aligned excerpts of the same rate and length")
            matrix, ref = _matrix(a, b, n)
    except (wave.Error, EOFError, OSError) as exc:
        raise ValueError("expected readable stereo PCM16 WAV files") from exc

    def display(x):
        return None if x is None else round(x, 6)

    report = {"schema": "white-rose.stereo-map.v1", "sample_rate": rate, "frames": n,
              "reference_lr_correlation": display(ref),
              "reference_rows_output_columns": [[display(x) for x in row] for row in matrix],
              "passed": None, "mapping": None, "inverted_output": []}
    if ref is None or abs(ref) >= .95:
        return dict(report, status="ambiguous_reference")
    if any(x is None for row in matrix for x in row):
        return dict(report, status="inconclusive_output")
    direct = (matrix[0][0],matrix[1][1])
    swapped = (matrix[1][0],matrix[0][1])
    a, b = [sum(map(abs, pair))/2 for pair in (direct,swapped)]
    use_swap = b > a
    best = swapped if use_swap else direct
    if min(map(abs,best)) < _MIN_MATCH or abs(a-b) < _MIN_MARGIN:
        return dict(report, status="inconclusive_output")
    inverted = [channel for channel, value in zip(_CHANNELS,best) if value < 0]
    return dict(report, status="match" if not use_swap and not inverted else "routing_changed",
                passed=not use_swap and not inverted,
                mapping=dict(zip(_CHANNELS, reversed(_CHANNELS) if use_swap else _CHANNELS)),
                inverted_output=inverted)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        result = audit(args.reference, args.output)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, allow_nan=False))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
