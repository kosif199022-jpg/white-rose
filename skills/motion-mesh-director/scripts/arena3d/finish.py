"""Master 252 Cycles renders with a synchronized stereo score. Run after arena.py."""
from pathlib import Path
import subprocess as sp, wave,sys
import numpy as np
from scipy.signal import butter,sosfilt
import cv2 as cv
import pyxel
cv.setNumThreads(2)
def music():
 R=48000;t=np.arange(252*2000)/R;g=np.random.default_rng(47)
 def band(a,b):
  return sosfilt(butter(3,[a,b],fs=R,btype='band',output='sos'),g.normal(size=len(t)))
 air=band(800,5500);low=band(43,210);wood=band(300,1300);foam=band(2900,9700)
 pyxel.nseed(71)
 # Coherent wind and sea modulation at 96 Hz, interpolated to 48 kHz.
 swell=np.interp(t,np.arange(1009)/96,[pyxel.noise(i*.057,.43,.86) for i in range(1009)])
 y=.037*air+.12*low+(.12*foam+.35*low)*(1+.68*swell)*np.exp(-((t-4.37)/.24)**2)
 pi=np.pi;sin=np.sin;exp=np.exp
 for n in range(21):
  d=np.maximum(0,t-.5*n)
  note=[38,38,41,45,34,34,41,36,36,43,46,38,38,45,34,34,36,36,38,45,50][n]
  f=440*2**((note-69)/12)
  env=(1-exp(-62*d))*exp(-3.3*d)
  for k in [1,1.5,2,3,4,6,8]:
   y+=.089*env*sin(2*pi*k*d*f+.07*sin(24*d))/k**.45
  y+=.13*exp(-11*d)*sin(2*pi*(52*d-1.9*exp(-24*d)))*(d>0)
  y+=.08*air*exp(-44*d)*(d>0)
 for i,h in enumerate([2,5.5,9]):
  d=t-h;u=np.maximum(0,d)
  v=d+1.16
  y+=.19*wood*exp(-((d+.196)/.126)**2)+.09*air*exp(-((d+.11)/.12)**2)
  y+=(d>=0)*exp(-6*u)*(.88*air+.65*wood+1.8*low+.76*sin(2*pi*(42*u-5*exp(-19*u))))
  y+=.08*exp(-3*u)*sin(2*pi*(880+220*i)*u)
  if i==1:
   y+=.21*foam*exp(-d*d/.63)+.09*sin(2*pi*(191*v+52*v*v)+2*sin(9*v))*exp(-((v-.59)/.48)**2)
  else:
   phase=2*pi*((74-i*8)*v-14*v*v+.29*sin(7*v))
   y+=exp(-((v-.51)/.43)**2)*(.50*low+.18*wood+sum(.047*sin(phase*k+.48*wood) for k in range(1,14)))
  for j in (1.42,.96,.53):
   m=d+j
   y+=.11*exp(-(m/.055)**2)*(sin(2*pi*96*m)+2*wood)
 y*=np.clip((10.5-t)*2.35,0,1)*np.clip(t*14,0,1)
 a=np.stack([y+.023*air,y+.023*np.roll(air,230)],axis=1)
 with wave.open('Score.wav','wb') as out:
  out.setparams((2,2,R,0,'NONE',''));out.writeframes((np.tanh(a*1.47)*24800).astype('<i2').tobytes())
def clean(im):
 mid=cv.medianBlur(im,3)
 den=cv.bilateralFilter(mid,7,56,3)
 den=cv.bilateralFilter(den,5,36,2)
 sharp=cv.addWeighted(den,1.31,cv.GaussianBlur(den,(0,0),2),-.31,0)
 light=cv.subtract(den,(155,155,155,0))
 return cv.addWeighted(sharp,1.035,cv.GaussianBlur(light,(0,0),6),.27,2)
def main():
 music()
 p=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgr24 -s 768x432 -r 24 -i - -i Score.wav -c:v libx264 -preset fast -crf 16 -vf scale=out_color_matrix=bt709 -x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709 -pix_fmt yuv420p -af loudnorm=I=-16:TP=-3.5:LRA=7,aresample=48000 -c:a aac -b:a 192k -movflags faststart ThreeTrials-3D.mp4'.split(),stdin=sp.PIPE)
 for i in range(1,253):
  im=cv.imread('seq/%04d.png'%i)
  if im is None or im.shape!=(432,768,3):raise ValueError(i)
  out=clean(im)
  if i>242:out=cv.convertScaleAbs(out,alpha=(252-i)/10)
  p.stdin.write(out.tobytes())
 p.stdin.close()
 if p.wait():raise RuntimeError('ffmpeg')
 views=[]
 for f in (49,133,217):
  views.append(cv.hconcat([clean(cv.imread(path)) for path in ('seq/%04d.png'%f,'reverse%d.png'%f)]))
 cv.imwrite('Angles.jpg',cv.vconcat(views),[cv.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':main()
