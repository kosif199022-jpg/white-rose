# Camera anticipation as an actual 2D move

[Living Pen Video Shotcraft rule 5](https://github.com/kosif199022-jpg/living-pen/blob/715b1cc20ac8b69e0d5b54ecbd67f4d5ed856bf0/teach/repos/video-shotcraft.md) describes an opposing move
before the main camera action. White Rose implements that idea as a two-phase
smoothstep crop in local drawings. It does not import Living Pen.

On a drawing with two camera keyframes add `"anticipation":{"frames":8,"ratio":0.16}`
to `camera_2d`. During the first 8 frames the camera reaches a point opposite
the final move, at 16% of the total vector; it then resumes the original move
and reaches the unchanged final box. Orientation, aspect ratio, duration,
and the audio timeline are unchanged. Duration is capped at a third of the
shot (and 18 frames). The ratio is 0.025–0.20. Unsupported easing, extra
keyframes, negligible motion and a preparatory crop that leaves the canvas
are rejected explicitly. The frame and crop are recorded in the receipt.

Run the example with Pillow and FFmpeg:
```sh
python -m white_rose.produce examples/camera-anticipation/project.json camera.mp4
```
