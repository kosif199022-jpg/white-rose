---
name: motion-mesh-director
description: Render real 3D battles with Blender or direct fantasy action triptychs (مواجهات خيالية) with timed impacts and synthesized audio. Build, animate, or replace shots in code-driven 2.5D projected textured-mesh films using a C++17 perspective-correct rasterizer, deterministic SHA-256-locked motion curves, physics-based spray/contact effects, two-joint finger chains (IK + springs), visibility-aware finger skin weights, FABRIK chains and Verlet hair/scarf strands, ground lock against moving plates, bit-exact audio, and strict cadence/temporal Director QA with contact sheets, plus contact-slip, second-angle, 3D-proxy clearance, flash-rate and seek-determinism gates and an HTML event board. Use when the user asks to animate 2D artwork or stills into 2.5D video, replace a shot in an existing clip while keeping original audio, rig facial/body motion on textured meshes, or run cadence, temporal cut, contact, clearance and motion QA on rendered animation (فيلم 2.5D، تحريك شبكة خامات، استبدال لقطة، فحص جودة الحركة والإطارات، طرد من السما، ستورمباوند).
---

# Motion Mesh Director

Build reproducible 2.5D projected textured-mesh animation and shot-replacement pipelines with deterministic motion curves, C++17 perspective-correct rasterization, bit-exact audio preservation, and fail-closed Director QA.

## Blender 3D • مواجهات ثلاثية الأبعاد

إذا طلب المستخدم مجسمات أو حركة فعلية فاختر scripts/arena3d بدل مسار الخامات. يخص وصف 2.5D أدناه المسار القديم فقط. استخدم Blender 4.3.2 وCycles على المعالج وFFmpeg وFFprobe وPython 3.12 مع numpy 2.3.5 وscipy 1.17.0 وopencv-python-headless 5.1.0.95 وpyxel 3.0.6. شغل من مجلد إخراج فارغ مع تفعيل البيئة.

```sh
sh "$ROOT/scripts/arena3d/build.sh"
```

عدّل المجسمات والحركة في arena.py. استخدم cameras.py لإضافة منظور عكسي وآخر واسع، ثم insert.py لمشهد قفزة الحوت واقتراب الأسد. افتح Arena-3D.blend واضغط مسافة للتشغيل. راجع 49 و133 و217 من زاويتين باستخدام angles.py. يتحقق من العظام وتغيّر مواضعها ويكتب geometry.json. يجمع finish.py الإطارات بعد تقليل التشويش ويولّد صوتاً أصلياً ويكتب Angles.jpg. راجع audit.json بعد التصدير.

المشهد مستقل ومبني هندسيًا بلا صور خارجية. ثماني عظام منفردة للأطراف وتحويلات للأجزاء الأخرى. التوقيت مضبوط يدويًا، فلا تستنتج محاكاة تصادم أو استعادة ثلاثية الأبعاد للوجه. غيّر مواضع الملامح وتناسب الجسم من الكود وفق المرجع. افحص تلاقي اليد والخصم من كاميرتين قبل اعتماد كل تعديل.

## When to Use

- Animating illustrated artwork, character sheets, or painted plates into multi-shot 2.5D video (e.g., 1920x1080 at 24 or 48 fps) using projected textured meshes.
- Replacing a specific shot range inside an existing video while preserving the original audio bitstream byte-for-byte.
- Authoring deterministic motion tables (gait, Bezier limb paths, neck rotation, damped-spring secondary motion, ballistic bounce contacts, micro-breathing) locked by SHA-256.
- Running strict Director QA (FFprobe format and PTS cadence, OpenCV temporal/frozen-frame/cut detection, audio bitstream SHA-256, and a 4x5 visual contact sheet).

## Core Architecture and Honesty Rules

- Declare the true method in every QA report and handoff (`"2.5D projected textured mesh, not fully modelled 3D"`). Never claim full 3D character modelling or lip-sync when driving textured mesh regions. Per-finger chains from `scripts/finger_rig.py` may be called "independent two-joint finger chains on the texture mesh", never a modelled 3D hand or skeleton. The v3 gates do not change this: `visible_weights.py` is a 2D texture-mesh rig, and sphere proxies in `clearance.py` are stand-ins, not hand geometry.
- Separate **executed** stages from **reused** assets (inherited textures, pre-computed motion curves, source shots, or stream-copied audio) so provenance stays transparent.
- Fail closed on any QA violation: wrong frame count, non-zero `first_pts`, cadence error, A/V edge drift > 25 ms, frozen adjacent frames (`min_diff == 0`), missed planned cuts, audio bitstream mismatch, or any v3 gate that exits 1 (contact slip, second-angle disagreement, proxy overlap, stretch above budget, flash rate, seek mismatch). A missing marker or a missing view is a failure, never a pass.

## Steps

### 1. Plan Shots, Cuts, and Provenance

Define the shot table up front: target resolution, exact rational FPS (e.g., `24` or `48`), total frame count, planned cut frame indices, and (for shot replacement) `new_shot_frames_inclusive`. Record which stages will be newly executed and which source assets or shots will be reused.

### 2. Generate and Lock Motion Curves

Author deterministic motion tables decoupled from the renderer (see `references/motion-patterns.md` for exact formulas and invariants):

- **Walk / gait**: 24-frame cycle with strict left/right symmetry (`abs(left + right) < 1e-8`) and world-space foot anchoring during stance to prevent foot sliding.
- **Limb paths**: 101-sample Bezier stride (`[0,0]` to `[1,0]`, monotonic x) and anticipation-overshoot lift curves.
- **Secondary & contact physics**: Damped-spring recoil on impact timestamps, delayed thumb wrap after finger curl, seeded micro-jitter/breathing across all frames, and exact zero-gap contact frames (`gap == 0`) synchronized with flashes and audio onsets.
- **Independent finger chains**: Mark knuckle, PIP and tip per finger on the texture in normalized UV, then run `scripts/finger_rig.py rig.json --out fingers.json` (`--example` prints a working rig). It solves the cup pose with analytic two-bone IK (bone lengths preserved to 1e-9), animates each finger with a damped spring, rolls the fingers in order (little finger first), delays the thumb, and opens the hand slightly on each impact. Apply with `finger_warp(x, y, chains, aspect)` in the facial/hand deformation step.
- **Visibility-aware finger weights (v3)**: When fingers touch or sit close, skin the hand region with `scripts/visible_weights.py` instead of plain distance falloff. A bone only pulls a vertex when the straight line between them stays inside the alpha mask, so a finger never follows its neighbour's bone across the gap. `rigidity(V, T, Q)` is the anti-stretch gate (budget 0.08; 0 = rigid), and `forbid` regions prove a bone has ~0 weight where it must not pull.
- **Long chains and secondary motion (v3)**: `scripts/chain_kit.py` gives `fabrik` for N-joint chains (spine, tail, arm with wrist; bone lengths preserved), `critically_damped_follow` (closed form, so 24 and 48 fps renders match) and a Verlet `Strand` with pins and circle colliders for hair, scarves and straps. Bake the output into curve files and hash them like every other curve.
- **Ground lock on moving plates**: World-z foot anchoring is not enough when a screen-space actor is composited over a plate that dollies or pans. Wrap the plate projection as `cam_point(n, x, y)` (drop decorative ripple or shake) and use `scripts/ground_lock.py` (`GroundLock.apply` on the actor mesh, reflection and splash points). `slip_report` measures slip before and after, in pixels, against ground coordinates.
- **Airborne droplet spray**: Use `scripts/splash_sheet.py` (`crown()` + `project_spray()`) for renderer- and FPS-independent ballistic droplets with drag and exposure streaks.

Validate curve invariants (lengths, finiteness, symmetry, monotonicity, exact contact frames) and lock all curve files with `sha256sum <files> > curves.sha256`. If specialized polyglot runtimes (Tonyu2, pMetaPost/upMetaPost, Nadesiko3, Ruby WASM, TypeScript, Pyxel) are absent in the runtime environment, generate identical tables in Python or reuse the checksum-verified data files rather than blocking.

### 3. Compile the C++17 Mesh Rasterizer

Compile `scripts/mesh.cpp` into a shared library at runtime so perspective-correct `1/z` barycentric warping and bilinear texture sampling run at native speed:

```sh
g++ -O3 -std=c++17 -shared -fPIC scripts/mesh.cpp -o /tmp/mesh.so
```

Load `draw(src, dst, verts, src_w, src_h, dst_w, dst_h, nx, ny)` via Python `ctypes`. Always pass contiguous `uint8` RGB buffers and contiguous `float32` `(ny, nx, 3)` vertex arrays `(U, V, Z)` with `Z > 0`.

### 4. Rig, Composite, and Encode

- **Body separation**: Cut moving limbs and upper body into polygon-masked pieces with soft edge feathering (`GaussianBlur(~0.86)`) and rasterize both texture and mask through the same projected mesh.
- **Facial & hand deformation**: Apply localized super-Gaussian (`G`) and Gaussian (`ball`) displacement fields in normalized UV space before projection; composite procedural curved-lid blinks in source texture space before rasterization.
- **Lighting & atmosphere**: Add depth-cued parallax, skin-albedo-masked bounce light, soft ground reflections, rain/ripple/particle overlays, and flash transitions. Couple near rain to the camera pan (`x -= dx * (0.6 + depth)`, wrapped modulo 1) and tint streaks inside each shot's key light (`lit = exp(-d^2/r^2)`), so rain reads as part of the world.
- **Fast preview pass**: Support a `TEST=1` keyframe mode that renders ~20-30 key frames at `480x270` before running the full-resolution encode.
- **Encoding & audio**: Pipe raw `rgb24` frames into FFmpeg with an explicit BT.709 conversion and tags: `-vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset slow -profile:v high -crf 16 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv`, then mux with `-movflags +faststart`. For shot replacement, always mux the original audio with `-c:a copy` so the AAC bitstream remains bit-exact; for original films, synthesize stereo 48 kHz WAV aligned to exact impact/step timestamps and encode AAC at 320k (owner delivery standard for generated or mixed tracks).

### 5. Run Director QA and Visual Review

Run `scripts/director_qa.py` on every final render. It verifies stream specs, error-free decode, per-frame PTS cadence, audio bitstream SHA-256, OpenCV frozen-frame and planned-cut detection, curve checksums, and generates a `4x5` contact sheet (`review.jpg`):

```sh
python3 scripts/director_qa.py output.mp4 \
  --frames 384 --fps 24 --width 1920 --height 1080 \
  --planned-cuts 48,96,132,204,240,312 \
  --curves-sha256 curves.sha256 \
  --executed "C++ rasterizer,Python/OpenCV compositing,FFmpeg,Director QA" \
  --reused "Source character plates,Original audio stream-copied" \
  --review-out review.jpg --out director-qa.json
```

For shot replacement, also pass `--source-audio-video source.mp4 --new-shot-range START,END`.

- `--masked-cut FRAME:LO-HI` declares a planned cut hidden under a planned flash or whiteout (StarParcel: `132:126-138`). It passes only when spikes are seen on both sides of the cut inside the window. Never use it to silence a real missed cut.
- `--require-bt709` fails the build if the colour tags are missing.
- Cross-check with the White Rose engines: `scripts/whiterose_qa.py` holds the owner's `video_cadence.check` and `temporal_review.review/decode` (PTS cadence against the stream time base, flash, freeze and planned-cut events). If a White Rose checkout exists, run its package directly and confirm the two give identical results.
- `scripts/mmd_kit/` adds stdlib gates: `qa_gates.audio_stream_copy_proof` (packet-for-packet hash identity), `container` (faststart, full decode), `framemd5`, black and flat frames; `mesh_director_edl.edl_validate` (EDL tiles the frames exactly, canonical hash), `critique_board` (safe area, dead time, reading time, WCAG contrast), `mesh_preflight`; `motion_kit` (closed-form seekable springs, Penner eases, squash and stretch, anticipation, jerk metric, cage Jacobian fold check, beat snap).
- **Contact and clearance gates (v3)**, each a JSON job, exit 1 on failure, `--example` prints a working job (formats and thresholds in `references/v3-tools.md`):
  - `scripts/contact_track.py`: hand/prop contact slip from marker tracks. With a `direction` marker the expected offset rotates and scales with the hand. Reports `max_error`, `worst_frame`, `slip_ranges`, `missing_ranges`.
  - `scripts/two_view.py`: second-angle test. Per-bone angles from a front and a side reading must agree: warn > 5°, fail > 10°, RMS ≤ 3°.
  - `scripts/clearance.py`: 3D sphere proxies (min gap, worst frame, overlap ranges, sub-steps for fast moves) and screen-space silhouette overlap on two alpha-mask sequences.
- **Review gates (v3)** in `scripts/review_tools.py`: `flash_rate` (at most 3 flashes in any second, WCAG 2.3.1-style) for every flash, whiteout or strobe; `seek_gate` (a frame rendered forward, in reverse and cold must be byte-identical) before any parallel or partial re-render; `event_board` writes an offline HTML page with before/at/after thumbnails for every event flagged by `whiterose_qa.py` or `director_qa.py`. Open the board next to `review.jpg`.
- Contact QA: report the ground-lock slip (`max_slip_px_unlocked` vs `max_slip_px_locked`, budget 1.5 px) and the finger close order next to the cadence and temporal blocks.

Always inspect `review.jpg` visually (using `view_file`) before declaring success. Automated metrics verify timing and decoding, but only visual review confirms expressions, eyelid closure, lighting wrap, and clean occlusion.

## Gotchas

- **Foot sliding**: Never animate walking legs purely in screen space; anchor the stance foot to world `z` during contact and advance only during swing.
- **Hidden frozen frames**: Even 1 duplicate frame breaks perceived smoothness; require `minimum_adjacent_mean_abs_diff_480x270 > 0` across the entire clip.
- **Audio re-encode drift**: Re-encoding AAC during shot replacement introduces encoder priming delay and breaks A/V edges; always use `-c:a copy` and verify `audio_sha256`.
- **Inverted triangles in `mesh.cpp`**: `draw()` culls triangles with `D <= 0`. Keep grid vertices ordered left-to-right, top-to-bottom without folding mesh edges over themselves.
- **Plate slip**: A foot locked in the actor's own world space still slides if the plate under it moves; measure against the plate with `ground_lock.py` (StarParcel V5: 10.03 px, V6: 0.86 px).
- **Wrong colour matrix**: Piping `rgb24` into libx264 without `scale=out_color_matrix=bt709` converts with BT.601 coefficients. Adding only BT.709 tags then mislabels the colours and shifts reds and greens. Convert and tag together.
- **Flash-masked cuts**: A cut placed under a full white pulse has no visible edge at its frame, so cut detectors report the pulse edges (e.g. 130 and 135) as unplanned cuts. Declare it with `--masked-cut` instead of lowering thresholds.
- **IK bend sign**: For a near-straight finger, the wrong `bend` sign makes the knuckle drop while the tip rises (a claw). Check that the knuckle and PIP deltas have the same sign, and mirror the landmarks for a left-pointing hand.
- **Finger stretching**: Neighbouring fingers share one mesh, so strong curls stretch the skin or background between them. Use `visible_weights.py` and keep `rigidity` under budget; with the older `finger_warp` keep the PIP under ~0.6 rad. Either way view a close-up contact sheet of the hand.
- **Mask gaps for visibility**: Visibility weights need a real gap in the alpha mask (at least one pixel wide). Fingers painted as one fused blob have no gap, so the weights fall back to plain distance behaviour there. Cut the mask first.
- **Second-angle inputs**: `two_view.py` compares readings; it cannot invent a side view. On a flat painted plate with no side reading, say the second-angle test was not run rather than feeding it the same view twice.
- **Proxy passes**: A sphere-proxy pass means the proxies missed each other on the sampled frames. Confirm on the event board or contact sheet before calling a contact clean.
- **Overclaiming capability**: Keep `visual_review_required: true` in every QA JSON and report exact limits (e.g., texture-region finger bend vs. independent skeletal joints).

## Known Limits (state these in handoffs)

- **Covered since v3**: visibility-aware finger weights, the second-angle agreement test, hand/prop contact slip, and 3D proxy clearance.
- **Still not covered**: a modelled 3D hand with real bones and skin (needs Blender or similar). Never claim it. Perspective is not corrected in `two_view.py` track mode (it assumes two orthographic views). `flash_rate` screens mean luminance only (no flash area, no saturated-red test) and is not a medical certificate. Marker tracks for `contact_track.py` come from the rig or a tracker you supply; the tool does not track pixels.

## Bundled Resources

| Path | Purpose |
|---|---|
| `scripts/mesh.cpp` | C++17 perspective-correct textured-mesh rasterizer (ctypes) |
| `scripts/splash_sheet.py` | Ballistic droplet crowns and exposure streaks |
| `scripts/finger_rig.py` | Two-joint finger chains: IK cup pose, spring roll, `finger_warp` skinning |
| `scripts/ground_lock.py` | Plate-relative ground lock and slip report |
| `scripts/visible_weights.py` | Visibility-aware skin weights, `grid_mesh`, `skin`, `rigidity` gate |
| `scripts/chain_kit.py` | `fabrik`, `critically_damped_follow`, Verlet `Strand` with colliders |
| `scripts/contact_track.py` | Hand/prop contact slip audit in a rotating contact frame |
| `scripts/two_view.py` | Second-angle bone agreement gate (5° / 10° / RMS 3°) |
| `scripts/clearance.py` | 3D sphere-proxy clearance and silhouette overlap audit |
| `scripts/review_tools.py` | Flash rate, seek determinism, HTML event board |
| `scripts/director_qa.py` | Fail-closed Director QA (format, cadence, audio hash, temporal, masked cuts, BT.709, curves, review sheet) |
| `scripts/whiterose_qa.py` | White Rose cadence and temporal review engines (owner code, white-rose@29a171e) |
| `scripts/mmd_kit/` | Stdlib motion math, QA gates and mesh/director/EDL contracts |
| `references/motion-patterns.md` | Curve contracts, rig formulas, QA schema |
| `references/v6-field-report.md` | What the StarParcel V6 builds measured, and where each idea came from |
| `references/v3-tools.md` | v3 tools: what each checks, thresholds, JSON job formats, idea source |
| `CHANGELOG.md` | Version history |
| `tests/test_skill.py`, `tests/test_v3.py` | 56 tests (`python3 -m unittest discover -s tests`) |

## V4 • ثلاث مواجهات متزامنة

استخدم هذا المسار لتجربة مبارزة من لوحتين خاصتين بالمستخدم. ابدأ من صورتين طوليتين 1024×1536 في كل منهما ثلاثة مشاهد عريضة متساوية بلا حدود. ضع البطل على اليسار والخصم على اليمين. في اللوحة الأولى رتّب التنين والحوت والأسد. في الثانية رتّب شحن القبضة وذيل الحوت ثم السلام. لا ترفع الصور إلى مستودع الأكواد. اضبط مواضع القبضة والعين ونهاية شعاع الضوء في scripts/duel.py إذا اختلفت الخامات. لا تفترض استخراجًا تلقائيًا للمفاصل.

شغّل في مجلد عمل مستقل مع Python 3.12 وNumPy 2.3.5 وSciPy 1.17.0 وopencv-python-headless 5.1.0.95 وg++17 وFFmpeg مع libx264 وAAC وFFprobe. استخدم مسارًا جديدًا للمخرجات لأن التصدير يستبدل الملفات. عيّن ROOT لمجلد الحزمة.

```sh
python "$ROOT/scripts/duel.py" fights.png bridges.png Trials.mp4
python "$ROOT/scripts/director_qa.py" Trials.mp4 --frames 288 --fps 24 --width 1280 --height 640 --planned-cuts 32,48,92,124,172,190,236 --require-bt709 --review-out contact.jpg --out qa.json
```

راجع Trials.mp4.json لاختبار الوميض وثبات ترتيب الرسم لعشر عينات. راجع لوحة الصور والمواضع قبل وبعد 66 و146 و218. سجّل أي اختراق أو انزلاق بصري منفصلًا. يستخدم المرفق سلسلة FABRIK تقريبية. يظل الاشتباك بالضوء معتمدًا على نقاط محددة يدويًا. لا تفترض تماسًا جسديًا أو نموذجًا كاملًا. يتبع الصوت نفس جدول الاصطدام ويولَّد محليًا. استخدم 24 إطارًا في الثانية مع هذه التوقيتات. حرّك القطع وأحداث الصوت معًا عند تغيير المدة.
