def smooth(x)
 u=x.clamp(0.0,1.0)
 u*u*(3-2*u)
end
(0...92).map do |i|
 t=i/91.0
 jaw=smooth((t-0.16)/0.32)-0.57*smooth((t-0.68)/0.31)
 sec=t*71/24
 wrist=[1.25,1.75,2.0].zip([1,0.37,0.14]).sum do |event,power|
  dt=[sec-event,0].max
  power*Math.exp(-6*dt)*Math.sin(17*dt)
 end
 [t,smooth(t),jaw,wrist,smooth((sec-1.27)/0.58),smooth((sec-1.39)/0.74)].join(" ")
end.join("\n")
