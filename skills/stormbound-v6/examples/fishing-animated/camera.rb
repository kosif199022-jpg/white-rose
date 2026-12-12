# Ruby: camera curves for 4 shots, 120 frames each at 30 fps
require 'json'
def ease(u) = u * u * (3 - 2 * u)
def noise(t, seed) = [1.0, 0.53, 0.29].each_with_index.sum { |a, k| a * Math.sin(t * (1.7 + 2.3 * k + seed) + seed * 3.1 + k) }
shots = []
# zoom: 1 = full frame of the oversized plate; pan in fraction of spare margin (-1..1)
spec = [
  { z0: 1.00, z1: 1.10, px0: 0.0, px1: -0.15, py0: 0.25, py1: -0.05, shake: 0.0 },  # establishing push-in
  { z0: 1.02, z1: 1.12, px0: 0.10, px1: 0.0, py0: 0.10, py1: -0.30, shake: 0.0 },   # angler, dolly to face
  { z0: 1.06, z1: 1.12, px0: -0.2, px1: 0.1, py0: 0.0, py1: -0.1, shake: 1.0 },    # fight, handheld
  { z0: 1.00, z1: 1.14, px0: 0.0, px1: 0.0, py0: 0.2, py1: -0.25, shake: 0.25 }    # catch, push to face
]
spec.each_with_index do |s, i|
  frames = (0...120).map do |f|
    u = ease(f / 119.0); t = f / 30.0
    sh = s[:shake]
    { zoom: s[:z0] + (s[:z1] - s[:z0]) * u,
      px: s[:px0] + (s[:px1] - s[:px0]) * u + sh * 0.06 * noise(t * 2.2, i + 1),
      py: s[:py0] + (s[:py1] - s[:py0]) * u + sh * 0.05 * noise(t * 2.6, i + 7),
      rot: sh * 0.5 * noise(t * 1.4, i + 3) }
  end
  shots << frames
end
puts JSON.generate({ tool: "ruby #{RUBY_VERSION}", fps: 30, shots: shots })
