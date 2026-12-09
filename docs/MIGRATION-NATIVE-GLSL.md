# Native GLSL: Nocturne
Use a shader shot for an original procedural backplate with a golden moon, scattered stars, rolling silhouettes, and an animated reflection. The image comes from a fixed GLSL fragment shader compiled and executed via OpenGL ES, not a Python raster fallback.

```json
{"kind":"shader", "source":"nocturne-shader.json", "frames":84}
```

The project-local `nocturne-shader.json` contains only `{"preset":"nocturne"}`. Explicit timelines support 12–96 motion frames within 42 million pixel-frames. The project supplies the frame rate and canvas. Linux needs a working surfaceless EGL/OpenGL ES backend and FFmpeg/ffprobe. This was proved using the CPU-backed Mesa renderer; no physical GPU is assumed. The receipt records the actual GL renderer/version, shader digest, and number of distinct raw pixel frames. It accepts no custom shader code or paths to DLLs, installs nothing, and does not expose this production runner over MCP.

Try the included example: `python -m white_rose.produce examples/shader-nocturne/production.json nocturne.mp4`.
This separate **native raster route** is not another timed-stroke worker and does not port Living Pen's complete shader suite. It independently applies the same fixed-input/native-execution/readback approach from [Living Pen's pinned shader workforce](https://github.com/kosif199022-jpg/living-pen/blob/66e7ca7872ac763009a977b6e198fbaaaed33e44/engine/living_pen/workforce_b5_shader.py).
