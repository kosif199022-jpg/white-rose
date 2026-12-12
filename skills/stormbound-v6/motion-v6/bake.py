from sources import optics,rain,alloy
import numpy as np,json
d=rain.marshall_palmer(470,12,seed=17)
g=optics.lamp_glow((301,301),(150,150),39,.45)
r=rain.ripple(np.linspace(0,.45,200)[None,:],0)
rings=np.stack([rain.ripple(np.linspace(0,.45,200),n/24,speed=.47,wavelength=.055) for n in range(17)])
np.savez('physics.npz',speed=rain.terminal_velocity(d),halo=g,rings=rings,reflect=optics.fresnel_exact(.22),fog=[optics.beer_lambert(n/24,.19) for n in range(96)])
chapters=['المشي تحت المطر','رفع الصندوق','توهج القفل','ظهور النجمة','الدهشة','الابتسامة','هبوط النجمة على الكف وتحولها إلى فراشات','عودة الفراشات إلى الكوخ']
data={'scenes':[dict(frame=n,shot=x,tags=alloy.terms(x)) for n,x in zip([0,48,96,132,204,240,312,432],chapters)],'optics':optics.selftest(),'rain':rain.selftest()}
json.dump(data,open('scenes.json','w'),ensure_ascii=False,indent=2)
