"""عرض palette_lab: يولّد شريط PNG + بيان JSON لكل أسلوب ريلز.

التشغيل:
    python3 demo_palette_lab.py

المخرجات:
    ~/workspace/living-pen-build/engine/film_demo_out/palette_lab/
        <style>.png   شريط ألوان كل أسلوب
        palettes.json بيان كل اللوحات مع ألوان النص المقروءة
"""

import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from palette_lab import (
    REEL_DEFAULTS,
    export_palette_json,
    export_png_strip,
    pick_text_color,
    reel_palette,
)

OUT_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "film_demo_out",
    "palette_lab",
)


def _sha256(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = {"styles": {}}
    for style, spec in REEL_DEFAULTS.items():
        palette = reel_palette(style, count=5)
        png_name = f"{style}.png"
        png_path = os.path.join(OUT_DIR, png_name)
        export_png_strip(palette, png_path, width=900, height=120)
        manifest["styles"][style] = {
            "base": spec["base"],
            "scheme": spec["scheme"],
            "colors": palette,
            "text_colors": {c: pick_text_color(c) for c in palette},
            "png": png_name,
            "png_sha256": _sha256(png_path),
        }
        print(f"[ok] {style}: {palette} -> {png_name}")

    json_path = os.path.join(OUT_DIR, "palettes.json")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
    print(f"[ok] palettes.json -> {json_path}")
    print(f"[ok] sha256(palettes.json) = {_sha256(json_path)}")
    print(f"[done] {len(REEL_DEFAULTS)} palettes in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
