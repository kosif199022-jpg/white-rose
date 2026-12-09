# Wet ink as a production shot
White Rose's independent Living Pen wet-ink study, already available as
`visual.ink_sim`, now renders intermediate simulation states into real MP4
shots. It uses the existing local `InkTank` and does not import Living Pen.

Add this shot to a `mode: "pro"` timeline:
```json
{"kind":"ink","source":"ink.json","frames":48}
```

Example `ink.json`:
```json
{"size":48,"steps":40,"diffusion":0.55,"dt":0.6,
 "drops":[{"x":21,"y":24,"radius":2,"push_x":0.5}],
 "strokes":[{"points":[[14,28],[22,27],[30,20]],"radius":1.2,"amount":0.7}]}
```
Run `python -m white_rose.produce project.json output.mp4`.
Optional `paper` and `pigment` define RGB triples. The pigments are placed
before frame zero; frames show spreading and drift, not pen-tip motion.
The simulator keeps constant exposure for the shot and centers its square
grid on the canvas. Source shots can mix with other shot types, transitions,
local audio and authored captions. Pillow and FFmpeg are required locally.

The receipt records the sampled step of each frame, unique pre-encode
canvases, sequence hash, pigment-mass drift and a final simulation grid hash
that can be matched against `ink_sim_solve`. Normal MP4 encoding is lossy.
This is simulated wet ink, not a physical-fluid or generative video service.
