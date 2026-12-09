# Check edits against the exported rhythm

[Living Pen Video Shotcraft rule 11](https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md) distinguishes measured rhythm
from guessed rhythm. White Rose can audit authored cut positions against
evidence of beats in the exported soundtrack.

Set `"beat_cut_review": {"bpm": 120, "tolerance_frames": 1}` in a production
project. Omit `bpm` to request estimation. The tolerance is 0–3 frames and
defaults to 1. The receipt reports each interior cut's nearest onset-supported
grid point and signed frame offset (positive means late). It reports no cuts,
no audio or insufficient rhythmic support separately. The requested BPM is
only a candidate; the audio still needs repeated onsets. The audit doesn't
move cuts, re-encode audio, or claim musical approval.

Automatic tempo estimates are approximate on difficult tracks. A reported
offset is useful for reviewing the edit, not a requirement to shift a
deliberately offbeat cut. No Living Pen library is required to run it.
