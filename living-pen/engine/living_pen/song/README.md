# محرك موشن الأغاني — Living Pen song engine

Moved from the owner's private repo (2026-12-03, MIT like the rest of this repo). Two ways to make a song reel
with a recurring cast (`living_pen/cast/`, e.g. «الراجل والست»):

## A) Scenes + lyrics word by word (`make.sh`)
1. Words: the reel's own on-screen captions, same dialect and tashkeel — **never lyrics from the web**.
   Times: `living_pen.audio_sync` (`caption_events` → `align_lines`, Whisper optional).
2. Scenes: `scenes.json` (see `scenes.example.json`) → `python3 gen.py scenes.json JOB --ref <couple> --ref <man> --ref <woman>`
   (Higgsfield, **paid: owner's «أيوه» first**; try `--dry-run`), then `python3 poll.py JOB`.
3. `song.json` (see `song.example.json`: shots, lines `[start, end, [[word, onset, gold?], ...]]`, finale).
4. `bash make.sh JOB out.mp4` — node + playwright + ffmpeg; Amiri-Bold.ttf in `JOB/fonts` (OFL, not in git).
   The original audio is muxed with `-c:a copy`, frames cover the whole song.

## B) Exact remake of a still-photo reel (`remake.py`)
1. `motion_measure.measure(ref, mask=caption band)` → `still_photo: true` and `pan_px_s` (if false, the reel really moves: use A).
2. `audio_sync.caption_rows(ref, band, row_bands)` + the words read from `audio_sync.crops(..., approved=True)` → `rows.json`.
3. One new image of the cast in the same place and pose, **3:4** for pan room, character refs first.
4. `PYTHONPATH=engine python3 -m living_pen.song.remake ref.mp4 bg.png rows.json out.mp4 --approve-write`

Lessons live in `living_pen/cast/el_ragel_wel_sit.json` (features drifted when only style refs were sent, etc.).
