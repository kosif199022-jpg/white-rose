"""Measure a finished soundtrack and apply bounded uniform gain before AAC."""
import json
import math
from pathlib import Path
import subprocess
import tempfile

CODEC_MARGIN_DB = 0.75


def options(value):
    if not isinstance(value,dict) or set(value)-{"target_lufs","max_true_peak_dbtp"}:
        raise ValueError("audio_master needs only target_lufs and max_true_peak_dbtp")
    result={"target_lufs":value.get("target_lufs",-16),
            "max_true_peak_dbtp":value.get("max_true_peak_dbtp",-1.5)}
    for key,low,high in (("target_lufs",-23.,-12.),("max_true_peak_dbtp",-6.,-1.)):
        x=result[key]
        if type(x) not in (int,float) or not low<=x<=high:
            raise ValueError(f"audio_master {key} must be between {low} and {high}")
        result[key]=float(x)
    return result


def measure(ff, filename, *, duration=None):
    """Read measured EBU values, never FFmpeg's predicted normalized output."""
    is_wave=duration is not None
    filters=(f"apad,atrim=duration={duration:.9f}," if is_wave else "")+"loudnorm=print_format=json"
    args=[ff,"-hide_banner","-nostats","-nostdin","-v","info","-protocol_whitelist","file",
          "-f","wav" if is_wave else "mov","-i",str(filename),"-map","0:a:0",
          "-vn","-sn","-dn","-af",filters,"-f","null","-"]
    with tempfile.TemporaryFile() as log:
        try:
            run=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                               stderr=log,timeout=35,check=False,cwd=Path(filename).parent)
        except subprocess.TimeoutExpired as exc:
            raise ValueError("audio_master measurement timed out") from exc
        log.seek(max(0,log.tell()-4096))
        text=log.read().decode("utf-8",errors="replace")
    try:
        if run.returncode:
            raise ValueError
        data=json.loads(text[text.rindex("{"):text.rindex("}")+1])
        lufs,peak=(float(data[k]) for k in ("input_i","input_tp"))
        if not (math.isfinite(lufs) and math.isfinite(peak)):
            raise ValueError
    except (KeyError,TypeError,ValueError) as exc:
        raise ValueError("audio_master needs a measurable, non-silent soundtrack") from exc
    return {"lufs":lufs,"true_peak_dbtp":peak}


def decision(spec, before):
    requested=spec["target_lufs"]-before["lufs"]
    headroom=spec["max_true_peak_dbtp"]-CODEC_MARGIN_DB-before["true_peak_dbtp"]
    gain=round(min(requested,headroom,24.),3)
    if gain < -24.:
        raise ValueError("audio_master gain exceeds the 24 dB safety limit")
    limit=("true_peak_headroom" if headroom<min(requested,24.)
           else "gain_limit" if requested>24. else None)
    return {"applied_gain_db":gain,"requested_gain_db":round(requested,3),"limited_by":limit,
            "codec_margin_db":CODEC_MARGIN_DB}


def finish(spec, before, action, after):
    if after["true_peak_dbtp"]>spec["max_true_peak_dbtp"]+.05:
        raise ValueError("audio_master exported AAC exceeds the requested true-peak ceiling")
    return {"settings":spec,"before":before,"after_aac":after,**action,
            "within_one_lu":abs(after["lufs"]-spec["target_lufs"])<=1.}
