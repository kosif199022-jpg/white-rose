"""Authored narration windows automate gain on a separate PCM music stem."""
from array import array
import hashlib
from pathlib import Path
import sys
import wave

from . import local_edit

RATE = 48_000
MAX_SAMPLES = 20 * RATE


def _int(v, label, low, high):
    if type(v) is not int or not low <= v <= high:
        raise ValueError(f"sound_mix {label} must be in [{low}, {high}]")
    return v


def _gain(v, label):
    if type(v) not in (int,float) or not 0 < v <= .95:
        raise ValueError(f"sound_mix {label} must be greater than 0 and at most .95")
    return float(v)


def _header(w):
    channels,depth,rate,num,kind,_ = w.getparams()
    if (channels not in (1,2) or depth != 2 or rate != RATE or kind != "NONE"
            or not 1 <= num <= MAX_SAMPLES):
        raise ValueError("sound_mix uses mono/stereo 48 kHz PCM16 WAV, up to 20 seconds")
    return channels,num


def prepare(spec, root, frames, fps):
    required={"voice","music","speech_ms"}
    optional={"attack_ms","release_ms","duck_db","voice_gain","music_gain"}
    if not isinstance(spec,dict) or not required <= spec.keys() <= required|optional:
        raise ValueError("sound_mix requires voice, music, speech_ms and only documented mix settings")
    voice=local_edit.input_file(spec["voice"],root,{".wav"})
    music=local_edit.input_file(spec["music"],root,{".wav"})
    if voice == music:
        raise ValueError("sound_mix requires two distinct stems")
    count=round(frames*RATE/fps)
    attack=_int(spec.get("attack_ms",120),"attack_ms",20,1000)*48
    release=_int(spec.get("release_ms",240),"release_ms",20,1500)*48
    duck=_int(spec.get("duck_db",-14),"duck_db",-30,-3)
    vg=_gain(spec.get("voice_gain",.65),"voice_gain")
    mg=_gain(spec.get("music_gain",.25),"music_gain")
    if vg+mg > .98:
        raise ValueError("sound_mix needs headroom: voice_gain + music_gain must not exceed .98")
    try:
        with wave.open(voice,"rb") as w:
            vc,vn=_header(w)
        with wave.open(music,"rb") as w:
            mc,mn=_header(w)
    except (EOFError,wave.Error) as exc:
        raise ValueError("invalid PCM WAV for sound_mix") from exc
    if vc != mc or not vn <= count == mn:
        raise ValueError("sound_mix needs matching channels, music length equal to video and voice no longer than video")
    authored=spec["speech_ms"]
    if not isinstance(authored,list) or not 1<=len(authored)<=120:
        raise ValueError("sound_mix needs 1–120 authored speech windows")
    windows=[]
    previous=0
    for pair in authored:
        if not isinstance(pair,list) or len(pair)!=2:
            raise ValueError("sound_mix speech_ms entries must be [start_ms,end_ms]")
        a,b=(_int(x,"speech boundary",0,vn//48)*48 for x in pair)
        if not previous <= a < b:
            raise ValueError("sound_mix speech windows must be sorted and disjoint")
        if windows and a-windows[-1][1] <= attack+release:
            windows[-1]=(windows[-1][0],b)
        else:
            windows.append((a,b))
        previous=b
    return dict(voice=voice,music=music,channels=vc,samples=count,voice_samples=vn,
                windows=windows,authored=authored,attack=attack,release=release,duck=duck,
                voice_gain=vg,music_gain=mg)


def _read(path, expected):
    try:
        with wave.open(path,"rb") as w:
            if _header(w)!=expected:
                raise ValueError("sound_mix input WAV was changed")
            raw=w.readframes(expected[1])
    except (wave.Error,EOFError) as exc:
        raise ValueError("invalid PCM WAV for sound_mix") from exc
    if len(raw)!=expected[0]*expected[1]*2:
        raise ValueError("truncated sound_mix WAV")
    pcm=array("h");pcm.frombytes(raw)
    if sys.byteorder!="little":pcm.byteswap()
    return pcm,hashlib.sha256(raw).hexdigest()


def mix(plan,target):
    ch,n,vn=plan["channels"],plan["samples"],plan["voice_samples"]
    voice,vsha=_read(plan["voice"],(ch,vn))
    music,msha=_read(plan["music"],(ch,n))
    windows=plan["windows"]
    attack,release=plan["attack"],plan["release"]
    depth=1-10**(plan["duck"]/20)
    vg,mg=plan["voice_gain"],plan["music_gain"]
    idx=0
    for i in range(n):
        while idx<len(windows) and i>=windows[idx][1]+release:
            idx+=1
        q=0.
        if idx<len(windows):
            a,b=windows[idx]
            if i>=a-attack:
                if i<a:q=(i-a+attack)/attack
                elif i<b:q=1.
                else:q=1-(i-b)/release
        mb=mg*(1-depth*q*q*(3-2*q))
        offset=i*ch
        for c in range(ch):
            j=offset+c
            music[j]=round((voice[j]*vg if i<vn else 0.)+music[j]*mb)
    if sys.byteorder!="little":music.byteswap()
    raw=music.tobytes()
    with Path(target).open("xb") as f, wave.open(f,"wb") as w:
        w.setparams((ch,2,RATE,0,"NONE","not compressed"))
        w.writeframes(raw)
    return {"type":"voice_over_music_duck","sample_rate":RATE,"sample_count":n,"channels":ch,
            "speech_windows_ms":plan["authored"],
            "merged_duck_sample_ranges":[list(p) for p in windows],
            "attack_ms":attack//48,"release_ms":release//48,"duck_db":plan["duck"],
            "voice_gain":vg,"music_gain":mg,"input_voice_pcm_sha256":vsha,
            "input_music_pcm_sha256":msha,"mix_pcm_sha256":hashlib.sha256(raw).hexdigest(),
            "preserves_original_audio_packets":False}
