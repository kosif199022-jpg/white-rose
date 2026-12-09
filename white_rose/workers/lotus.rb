# Original geometric ink lotus; prints only bounded stroke rows.
seed = Integer(ARGV.fetch(0), 10)
cx = 104 + seed % 8
cy = 231
7.times do |j|
  a = (j - 3) * 0.31
  length = 36 - (j - 3).abs * 4
  points = (0..24).flat_map do |i|
    t = i / 24.0 * Math::PI * 2
    u = Math.sin(t) * 7 * (0.75 + 0.25 * Math.sin(t/2))
    v = -length * (1 - Math.cos(t))/2
    [format('%.3f',cx + u*Math.cos(a)-v*Math.sin(a)),
     format('%.3f',cy + u*Math.sin(a)+v*Math.cos(a))]
  end
  puts [['#bd687e','#d88793','#f0a69d'][j%3],1.65,0.32+j*0.032,0.69+j*0.034,*points].join(' ')
end
5.times do |j|
  rx = 17 + j * 9
  pts = (0..21).flat_map { |i| a = 0.10 + i/21.0 * 3.0; [format('%.3f',cx + Math.cos(a)*rx), format('%.3f',cy+4+j*4+Math.sin(a)*(4+j*1.6))] }
  puts [['#bd7e92','#a36684','#865d78','#675571','#4b526d'][j],1.15,0.48+j*0.041,0.74+j*0.045,*pts].join(' ')
end
