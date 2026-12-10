# Open an edit-ready drawing from White Rose

```bash
python -m white_rose.stroke_ora examples/stroke_ir/feather.json feather.ora --width 360 --height 540
```

Each pressure-rendered pen-down span becomes its own cropped, positioned PNG
layer. The paper is a separate bottom layer. Use `--transparent` to omit it
and `--at 1.2` to export only what's visible 1.2 seconds into the drawing.
Without a time, the shot is exported after the last stroke. The archive is a
raster snapshot, not editable vectors or an animation. Keep the stroke JSON
to edit timing or pressure.

The exporter derives both the layers and the flattened preview from the same
stroke compiler, rather than asking users for pre-rendered PNGs. It extends
the timed-ink path in White Rose at `0d55eef71dfd0f3770eaa6e927223b4c80902fbc`
and uses the official OpenRaster [file layout](https://www.openraster.org/baseline/file-layout-spec.html)
and [layer stack](https://www.openraster.org/baseline/layer-stack-spec.html).
