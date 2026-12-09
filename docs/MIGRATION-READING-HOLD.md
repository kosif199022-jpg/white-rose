# Reading hold: an executable Living Pen lesson

[Video Shotcraft rule 7](https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md) recommends giving the viewer a pause to
read information after it settles. White Rose can now render the pause inside
an authored shot instead of only listing the advice.

Set `reading_hold_frames` on a pro production shot (or storyboard binding):
```json
{"kind":"ink","source":"ink.json","frames":48,"reading_hold_frames":16}
```

At 16 fps the first 32 frames render the movement and the last 16 repeat its
final visual. The cut remains where authored; the audio and cue timestamps
continue at normal speed. A pre-existing clip uses its first 32 frames at the
project rate; the last moving frame becomes the still. Generated clips reach
their endpoint before the hold; a pixel recipe must specify the moving frame
count (32 in this example). A hold may last up to two seconds. Durations of at
least one second count as meeting the recommendation; shorter creative
choices are supported and flagged as shorter in the receipt.

An outgoing dip or moving brightness pulse would break the still, so projects
combining those with a reading hold reject the combination rather than
silently changing the reading time. An incoming dip can run entirely before
the held anchor. Placement and timing of authored overlay captions remain
independent. Receipts record the lesson, anchor, frame window and duration.
The final MP4 uses lossy compression, not exact per-pixel repetition.
