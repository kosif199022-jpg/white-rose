# Optional rhythm-snapped clip cuts

[Living Pen Video Shotcraft rule 11](https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md) can now be applied before
the actual edit. With `"beat_cut_snap":{"bpm":120,"max_shift_frames":3}`,
White Rose checks the supplied audio for repeated onset-backed beats, then
picks a playable set of internal cut times. Omit `bpm` to estimate it.

Use 2–6 explicit `clip` shots with single-video source clips that have frame
counts at the project FPS, supplied WAV or M4A audio, and no captions, holds,
or dips. If a clip cannot extend, the original cut is a candidate. Shifts are
limited to 1–6 frames, default 3, and shots stay at least 12 frames. The full
project length and source audio timing do not change. The source files are
never edited. No reliable rhythm means no cuts are moved.

The receipt shows original and new cut positions. The final exported
soundtrack is checked; a moved cut must be within one frame of a supported
beat or the output is not published. This is opt-in, not a requirement to
move any deliberately offbeat cut.
