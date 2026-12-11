#!/usr/bin/env python3
"""Living Pen Pro demo: writes a brush sheet and the sample drawing (PNG, ORA, SVG) to examples/output/."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from living_pen.pro import brushes, document  # noqa: E402


def brush_sheet():
    names = list(brushes.BRUSHES)
    ops = []
    for i, name in enumerate(names):
        y = 40 + i * 44
        if name in ("eraser", "smudge"):                 # these need paint to act on
            ops.append(dict(op="stroke", brush="marker", size=14, color=[190, 60, 80], points=[[40, y], [760, y]]))
        ops.append(dict(op="stroke", brush=name, color=[28, 26, 34], pressure=[0.2, 0.6, 1.0, 0.6, 0.2],
                        points=[[40, y], [220, y - 16], [400, y + 16], [580, y - 14], [760, y]]))
    return dict(width=800, height=40 + len(names) * 44, seed=3, paper=dict(preset="hot_press"), layers=[dict(ops=ops)])


def main():
    out = ROOT / "examples" / "output"
    out.mkdir(parents=True, exist_ok=True)
    (out / "pro_brush_sheet.png").write_bytes(document.export(brush_sheet(), "png"))
    sample = document.sample()
    for fmt in ("png", "ora", "svg"):
        (out / f"pro_sample.{fmt}").write_bytes(document.export(sample, fmt))
    print("wrote", ", ".join(sorted(p.name for p in out.glob("pro_*"))))


if __name__ == "__main__":
    main()
