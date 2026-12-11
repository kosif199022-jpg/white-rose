# Preview what a LensBlock camera sees

```sh
python -m white_rose.lensblock_view scene.json shot.png --at 1.5 --size 640 360
```

Use the LensBlock compiler scene fields: `title`, `objects`, `cameras`,
`nodes`, `edges`, `duration_s`, and optional `captions`. The time selects the
declared active camera and its interpolated keyframe. The new PNG draws
size-coded actors, props, and sets from that camera on a rule-of-thirds grid.
The JSON proof reports camera, subject, and each projected center and radius.

This is a visual blocking check, not a three-dimensional render: objects are
drawn as approximate sphere silhouettes sorted by center depth. The preview
takes FOV as vertical, assumes world Y-up with no roll, and omits proxies behind
or intersecting the near plane. A purely vertical camera axis is unsupported.
Subject framing warnings do not suppress a valid preview. Captions are not
burned in, and existing images are not overwritten.
