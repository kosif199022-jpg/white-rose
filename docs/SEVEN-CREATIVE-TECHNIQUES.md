# Seven creative techniques in one White Rose production

Run the original ink-and-lantern demo with Python (Pillow/NumPy), FFmpeg,
ffprobe and an existing Blender install. The program does not install
anything, load an external scene, open a server, or contact a remote agent.

```bash
python examples/creative-seven/make_score.py score.wav
python -m white_rose.creative_seven score.wav ink-and-lantern.mp4 > creative-receipt.json
```

Swap the demo score for a rights-cleared four-second 24 kHz 16-bit PCM WAV.
An onset between film frames 12 and 35 drives the seal contact and the spark.
A weak or absent onset fails instead of silently inventing a beat. This is
event sync, not automatic detection of musical tempo across a whole song.

| Study source (Living Pen fixed commit) | What is executed in this production | What is not bundled |
|---|---|---|
| [Lemo Opuscar](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/lemo-opuscar.md) | A seeded procedural paper, ink ridges, negative space and one accent hue. | No upstream textures, films, or style files. |
| [Manim](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/external/manim-motion.md) | Persistent artwork elements, bounded smoothstep and staggered reveals. | Not a Manim runtime or its full scene API. |
| [PixelFX](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/pixelfx.md) | Contact-anchored deterministic sparks via White Rose's existing additive spark renderer; ends before the hold. | No upstream effect bank, JavaScript, or Patch Pixel font. |
| [Librosa](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/librosa.md) | Positive log spectral flux and local peak suppression drive the actual impact frame. | NumPy implementation, not Librosa runtime or full feature set. |
| [Video ShotCraft](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/video-shotcraft.md) | An explicit one-second image hold before the cut, without changing the audio timeline. | No upstream Remotion templates. |
| [Blender MCP](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/blender-mcp.md) | A named camera plan runs in the local native Blender renderer and yields a checked 3D shot. | No MCP socket, arbitrary Python, or external plugin. |
| [React Three Rapier](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/react-three-rapier.md) | Fixed 240 Hz simulation with circle-floor collider, separate appearance and nonpenetrating rebound. | Not the React stack or Rapier engine; single plane only. |

These are independently implemented uses of the seven lessons and existing
White Rose helpers. They do not imply complete migration of seven external
products. The receipt distinguishes the native Blender render and the other
techniques and records contact, spark interval, hold, and frame counts.
