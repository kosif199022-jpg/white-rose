def smooth(x)
 u=x.clamp(0.0,1.0)
 u*u*(3-2*u)
end
(0...92).map do |i|
 t=i/91.0
 jaw=smooth((t-0.16)/0.32)-0.57*smooth((t-0.68)/0.31)
 [t,smooth(t),jaw,0.5-0.5*Math.cos(t*2*Math::PI)].join(" ")
end.join("\n")
