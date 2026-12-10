"""Write the project's original four-second score, no outside audio."""
import math
import struct
import sys
import wave
from pathlib import Path


def make(path):
    rate=24000
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"))
        values=bytearray(rate*4*2)
        for i in range(rate*4):
            t=i/rate
            bed=.025*math.sin(2*math.pi*130.81*t)*min(1,t/.3,(4-t)/.25)
            note=0.
            for at,hz in ((1,880),(3,523.25)):
                d=t-at
                if 0<=d<.27:
                    note+=.46*min(1,d/.0015)*math.exp(-14*d)*(math.sin(2*math.pi*hz*d)+
                                                                .22*math.sin(2*math.pi*3*hz*d))
            struct.pack_into("<h",values,i*2,round(32767*(bed+note)))
        f.writeframes(values)


if __name__=="__main__":
    make(Path(sys.argv[1]))
