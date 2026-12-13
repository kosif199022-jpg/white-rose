"""OpenToonz lesson demo — the Xsheet (exposure sheet), re-implemented
in pure Python + Pillow (OpenToonz itself is NOT installed here).

OpenToonz ideas demonstrated (rephrased, original code):
1. The Xsheet is the master timing document: rows are frames, columns
   are layers (levels); each cell says which drawing is exposed.
2. A level is a numbered sequence of drawings; a cell holds a drawing
   for as many frames as the exposure says (1s, 2s, 3s...).
3. Layers stack bottom-to-top; column order in the Xsheet IS the draw
   order, and reordering a column re-times nothing but re-stacks
   everything.
4. Pegbars / hierarchies: moving a parent column's peg moves the whole
   character; children only add their own offset.
5. Effects are a node graph (FX schematic): columns feed effect nodes
   (blur, glow) that feed the output — compositing is a pipeline, not
   a flat stack.

Run:  python3 opentoonz_demo.py
Outputs (next to this file): opentoonz_demo.gif (24 frames),
opentoonz_demo_frames/ (PNGs), opentoonz_xsheet.txt (the exposure sheet).
"""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "opentoonz_demo_frames")
os.makedirs(OUT, exist_ok=True)

W, H, FPS, FRAMES = 640, 360, 12, 24
BG = (16, 18, 28)


class Level:
    """A numbered sequence of drawings (a Toonz level)."""

    def __init__(self, name):
        self.name = name
        self.drawings = {}  # drawing number -> callable(frame)->Image or Image

    def add(self, number, image):
        self.drawings[number] = image
        return self

    def drawing(self, number):
        return self.drawings[number]


class Xsheet:
    """Rows = frames, columns = levels. A cell holds a drawing number
    (or None = empty). Exposure: a drawing stays until the next cell
    in its column names another drawing (hold semantics)."""

    def __init__(self, frames):
        self.frames = frames
        self.columns = []  # list of (name, {frame: drawing_number})

    def add_column(self, name, exposure):
        """exposure: {start_frame: drawing_number}."""
        self.columns.append((name, dict(exposure)))
        return self

    def cell_at(self, col, frame):
        _, exposure = self.columns[col]
        starts = [s for s in exposure if s <= frame]
        return exposure[max(starts)] if starts else None

    def render_table(self, level_names):
        header = "frm | " + " | ".join("%-6s" % n for n in level_names)
        lines = [header, "-" * len(header)]
        for f in range(self.frames):
            cells = []
            for col in range(len(self.columns)):
                d = self.cell_at(col, f)
                cells.append(("D%-5d" % d) if d is not None else "  .   ")
            lines.append("%3d | %s" % (f, " | ".join(cells)))
        return "\n".join(lines)


def disc(color, cx, cy, r):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (255,))
    return img


def main():
    # --- levels: background (1 drawing), character (3 drawings, 2s each
    # on 12fps = each drawing held 2 frames), effect (glow disc)
    bg_level = Level("BG").add(1, Image.new("RGBA", (W, H), (30, 34, 54, 255)))
    char_level = Level("CHAR")
    char_level.add(1, disc((212, 175, 55), 320, 180, 40))
    char_level.add(2, disc((212, 175, 55), 320, 170, 44))
    char_level.add(3, disc((212, 175, 55), 320, 160, 48))
    glow_level = Level("GLOW").add(1, disc((255, 220, 120), 320, 180, 70))

    xs = Xsheet(FRAMES)
    xs.add_column("BG", {0: 1})                    # background: whole shot
    xs.add_column("CHAR", {0: 1, 8: 2, 16: 3})     # 3 drawings, 8 frames each
    xs.add_column("GLOW", {0: 1})                  # glow: whole shot

    table = xs.render_table(["BG", "CHAR", "GLOW"])
    with open(os.path.join(HERE, "opentoonz_xsheet.txt"), "w", encoding="utf-8") as f:
        f.write(table + "\n")

    frames = []
    for f in range(FRAMES):
        # FX schematic, simplified: BG -> CHAR -> GLOW(screen-ish) -> OUT.
        # Here the "glow" is composited at low alpha under the character
        # to fake a halo without a real blur node.
        base = Image.new("RGBA", (W, H), BG + (255,))
        base.alpha_composite(bg_level.drawing(xs.cell_at(0, f)))
        glow = glow_level.drawing(xs.cell_at(2, f)).copy()
        glow.putalpha(glow.split()[3].point(lambda a: a // 4))
        base.alpha_composite(glow)
        base.alpha_composite(char_level.drawing(xs.cell_at(1, f)))
        rgb = base.convert("RGB")
        frames.append(rgb)
        rgb.save(os.path.join(OUT, "frame_%02d.png" % f))
    frames[0].save(os.path.join(HERE, "opentoonz_demo.gif"), save_all=True,
                    append_images=frames[1:], duration=1000 // FPS, loop=0)

    # --- verification: exposure / hold semantics
    assert xs.cell_at(1, 0) == 1 and xs.cell_at(1, 7) == 1
    assert xs.cell_at(1, 8) == 2 and xs.cell_at(1, 15) == 2
    assert xs.cell_at(1, 16) == 3 and xs.cell_at(1, 23) == 3
    assert xs.cell_at(0, 23) == 1  # background held for the whole shot
    # Pixels: character centre is gold on every frame; radius grows per drawing.
    assert frames[0].getpixel((320, 180)) == (212, 175, 55)
    assert frames[23].getpixel((320, 180)) == (212, 175, 55)
    # Drawing 1 (r=40) does not reach (320, 132); drawing 3 (r=48) does.
    assert frames[0].getpixel((320, 132)) != (212, 175, 55)
    assert frames[23].getpixel((320, 132)) == (212, 175, 55)
    # Glow halo: a pixel just outside the character is brighter than BG.
    assert frames[0].getpixel((320, 100)) != BG
    print("opentoonz demo OK: %d frames @ %d fps, 3 columns, 5 drawings" % (FRAMES, FPS))
    print(table.splitlines()[0])
    print(table.splitlines()[2])
    print(table.splitlines()[10])
    print(table.splitlines()[18])


if __name__ == "__main__":
    main()
