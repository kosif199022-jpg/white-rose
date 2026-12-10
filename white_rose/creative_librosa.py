"""Explicit, optional Librosa onset analysis for a bounded production clock."""
import math

TESTED_VERSION="0.11.0"
HOP=120
FFT=480


def analyze(samples, *, rate, fps, first_frame, last_frame):
    try:
        import librosa
        import numpy as np
    except ImportError as exc:
        raise ValueError("Librosa mode requires librosa 0.11.0 in this Python environment") from exc
    if librosa.__version__!=TESTED_VERSION:
        raise ValueError(f"Librosa mode requires the tested version {TESTED_VERSION}")
    y=np.asarray(samples,dtype=np.float32)
    if (y.ndim!=1 or not FFT*2<=len(y)<=96_000 or not np.all(np.isfinite(y))
            or rate!=24000 or fps!=24 or type(first_frame) is not int
            or type(last_frame) is not int or not 0<=first_frame<=last_frame<96):
        raise ValueError("invalid Librosa sample or film clock")
    # Centered Mel energy and max-filtered spectral flux; analysis only.
    env=librosa.onset.onset_strength(y=y,sr=rate,hop_length=HOP,n_fft=FFT,
                                    n_mels=48,max_size=3,aggregate=np.mean,center=True)
    if not len(env) or not np.all(np.isfinite(env)):
        raise ValueError("Librosa returned an invalid onset envelope")
    if float(env.max())<.8:
        candidates=[]
    else:
        idx=librosa.onset.onset_detect(onset_envelope=env,sr=rate,hop_length=HOP,
            units="frames",normalize=False,pre_max=3,post_max=4,pre_avg=7,post_avg=8,
            delta=max(.8,float(env.max())*.16),wait=8)
        timings=librosa.frames_to_samples(idx,hop_length=HOP)
        candidates=[]
        for i,sample in zip(idx,timings):
            frame=round(int(sample)*fps/rate)
            strength=float(env[i])
            if first_frame<=frame<=last_frame and math.isfinite(strength):
                candidates.append({"sample":int(sample),"frame":frame,"strength":round(strength,6)})
    # Ringing can create redundant peaks in the same short musical event.
    picked=[]
    for q in sorted(candidates,key=lambda p:(-p["strength"],p["sample"])):
        if all(abs(q["frame"]-p["frame"])>=6 for p in picked):
            picked.append(q)
    picked.sort(key=lambda p:p["frame"])
    return {"engine":"librosa","version":TESTED_VERSION,"sample_rate":rate,
            "hop_samples":HOP,"fft_samples":FFT,"ticks":picked}
