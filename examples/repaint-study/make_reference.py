"""Build a small original landscape chart to evaluate editable-stroke fitting."""
from pathlib import Path
from PIL import Image, ImageDraw
im=Image.new("RGB",(120,144),"#ece0c8")
g=ImageDraw.Draw(im)
g.ellipse((65,21,103,59),fill="#bd5946")
g.polygon([(0,120),(44,43),(106,120)],fill="#52766b")
g.polygon([(0,120),(26,86),(54,120)],fill="#699185")
g.polygon([(35,120),(79,66),(120,119),(120,133),(35,133)],fill="#214e58")
g.rectangle((0,124,119,139),fill="#386f74")
g.line((57,132,88,132),fill="#cfba92",width=2)
g.line((21,136,47,136),fill="#cfba92",width=1)
im.save(Path(__file__).with_name("reference.png"))
