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
| [Librosa](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/librosa.md) | Positive log spectral flux and local peak suppression drive the actual impact frame. | Local NumPy by default; optional native Librosa below. |
| [Video ShotCraft](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/video-shotcraft.md) | An explicit one-second image hold before the cut, without changing the audio timeline. | No upstream Remotion templates. |
| [Blender MCP](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/blender-mcp.md) | A named camera plan runs in the local native Blender renderer and yields a checked 3D shot. | No MCP socket, arbitrary Python, or external plugin. |
| [React Three Rapier](https://github.com/kosif199022-jpg/living-pen/blob/e323f0ec01dc607a36abb565c5958f035e995b41/teach/repos/react-three-rapier.md) | Fixed 240 Hz simulation with circle-floor collider, separate appearance and nonpenetrating rebound. | Local single-plane solver by default; optional native Rapier below, no React wrapper. |

These are independently implemented uses of the seven lessons and existing
White Rose helpers. They do not imply complete migration of seven external
products. The receipt distinguishes the native Blender render and the other
techniques and records contact, spark interval, hold, and frame counts.

## Optional native Rapier physics

The default pure-Python collider still works with no Node install. To actually
run the original Rapier WASM engine, explicitly supply its reviewed
`rapier.cjs`. The [official Apache-2.0 npm package](https://www.npmjs.com/package/@dimforge/rapier3d-compat/v/0.19.2)
is pinned to 0.19.2. Obtain the package from npm, check its package integrity
against the [official release metadata](https://registry.npmjs.org/@dimforge%2frapier3d-compat/0.19.2),
then extract `package/rapier.cjs`. The production process accepts only SHA256
`84b8a4425c8930a627451178c1bb01586ba6c47d93f6f25c80f7af0ca7f1760f`
and verifies it again before execution. It will not auto-install or silently
fall back if you request native mode and provide a bad runtime.

```bash
python -m white_rose.creative_seven score.wav native-rapier.mp4 \
  --rapier-runtime /path/to/rapier.cjs > native-receipt.json
```

The native worker varies only the initial launch velocity so the engine's
first actual collider event aligns with the measured onset; it does not move
any recorded event or drawn frame afterwards. It passes sampled WASM positions
to the ink renderer and records engine, version, first native contact and
maximum floor penetration. This is the native Rapier engine, **not** the React
Three Fiber/React wrapper. The module is not bundled in this repository.

## Optional native Librosa onset analysis

Run with an existing isolated Python environment containing the verified
[Librosa 0.11.0 release](https://pypi.org/project/librosa/0.11.0/). The
`--onset-engine librosa` flag uses Librosa's
[onset strength function](https://librosa.org/doc/0.11.0/generated/librosa.onset.onset_strength.html)
and its peak picker on the real WAV samples. The receipt records the decoded
sample position, the mapped film frame, and the strength of each candidate
in the shot's impact window. The chosen frame drives motion and sparks.
Missing Librosa, an incompatible version or silence stops this opt-in mode
rather than picking an invented time or changing engines. No download or
audio transformation occurs in the analysis backend.

```bash
python -m white_rose.creative_seven score.wav native-audio.mp4 --onset-engine librosa
```

You can combine this flag with `--rapier-runtime` from the section above.
This is onset analysis for a four-second scene, not automated beat tracking
for an entire song.

For the tested Linux x86_64 CPython 3.12 environment, the [runtime lock](../runtime_profiles/librosa/linux-cp312.lock)
pins the official PyPI wheel hashes. Use it in a separate environment,
with `pip install --only-binary=:all: --require-hashes -r runtime_profiles/librosa/linux-cp312.lock`.
Keep Numba's cache separate from other environments, e.g.
`export NUMBA_CACHE_DIR="$PWD/.venv/librosa-cache"`.
