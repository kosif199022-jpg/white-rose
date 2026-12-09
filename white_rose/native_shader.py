"""Bundled GLSL art compiled and rasterized by an isolated headless OpenGL ES worker."""
import ctypes as c
import hashlib
import json
from pathlib import Path
import sys


VERTEX = b"""
attribute vec2 point;
void main() { gl_Position = vec4(point, 0.0, 1.0); }
"""
NOCTURNE = b"""
precision highp float;
uniform vec2 resolution;
uniform float clock_phase;
float hash21(vec2 p) {
    return fract(sin(dot(p, vec2(127.1,311.7))) * 43758.5453);
}
void main() {
    vec2 uv = gl_FragCoord.xy / resolution;
    vec2 p = vec2(uv.x - .70, uv.y - .63);
    p.x *= resolution.x / resolution.y;
    vec3 sky = mix(vec3(.12,.20,.31), vec3(.018,.034,.082), smoothstep(.29,1.,uv.y));
    float moon = 1. - smoothstep(.047,.051,length(p));
    sky += vec3(.23,.13,.065) * exp(-17.0*length(p));
    vec2 cell = uv*vec2(64.,100.);
    float a = hash21(floor(cell));
    float star = (1.-smoothstep(.04,.20,length(fract(cell)-.5))) * step(.973,a);
    sky += star*(.29+.16*sin(clock_phase+a*31.))*vec3(.8,.92,1.);
    sky = mix(sky, vec3(1.,.83,.59), moon);
    float ridge = .353 + .029*sin(uv.x*9. + .7) + .012*cos(uv.x*21.);
    vec3 water = mix(vec3(.025,.048,.093),vec3(.067,.19,.24),uv.y/.36);
    float ripple = .5+.5*sin(uv.y*273. + 1.7*sin(uv.x*20.+clock_phase*2.) + clock_phase*6.);
    float channel = exp(-abs(uv.x-.70+.045*sin(uv.y*30.+clock_phase))/max(.025,.042+(.36-uv.y)*.30));
    water += vec3(.71,.47,.27)*channel*pow(ripple,11.)*(.28+uv.y);
    vec3 land = vec3(.024,.055,.099);
    float bank = ridge-.028-.016*cos(uv.x*4.);
    vec3 finalColor = mix(water,land,smoothstep(bank-.003,bank+.001,uv.y));
    finalColor = mix(finalColor,sky,smoothstep(ridge-.002,ridge+.002,uv.y));
    gl_FragColor = vec4(finalColor,1.);
}
"""


def _egl(width,height):
    """Return a surfaceless, offscreen EGL context; fail rather than substitute pixels."""
    try:
        egl=c.CDLL("libEGL.so.1")
        gl=c.CDLL("libGLESv2.so.2")
        ptr, integer, enum=c.c_void_p,c.c_int,c.c_uint
        ip=c.POINTER(integer)
        get=bind(egl,"eglGetPlatformDisplay",ptr,enum,ptr,ip)
        initialize=bind(egl,"eglInitialize",enum,ptr,ip,ip)
        choose=bind(egl,"eglChooseConfig",enum,ptr,ip,c.POINTER(ptr),integer,ip)
        pbuffer=bind(egl,"eglCreatePbufferSurface",ptr,ptr,ptr,ip)
        context=bind(egl,"eglCreateContext",ptr,ptr,ptr,ptr,ip)
        make=bind(egl,"eglMakeCurrent",enum,ptr,ptr,ptr,ptr)
        api=bind(egl,"eglBindAPI",enum,enum)
        display=get(0x31DD,None,None)  # Mesa surfaceless platform
        if not display or not initialize(display,None,None) or not api(0x30A0):
            raise ValueError("EGL initialization failed")
        config=ptr()
        count=integer()
        attrs=(integer*13)(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038)
        if not choose(display,attrs,c.byref(config),1,c.byref(count)) or count.value!=1:
            raise ValueError("no RGBA8 ES2 pbuffer config")
        surface=pbuffer(display,config,(integer*5)(0x3057,width,0x3056,height,0x3038))
        ctx=context(display,config,None,(integer*3)(0x3098,2,0x3038))
        if not surface or not ctx or not make(display,surface,surface,ctx):
            raise ValueError("no current EGL context")
        return gl
    except (AttributeError,OSError,ValueError) as exc:
        raise ValueError("headless EGL unavailable: "+str(exc)) from exc


def bind(lib,name,result,*arguments):
    fn=getattr(lib,name)
    fn.restype=result
    fn.argtypes=arguments
    return fn


def pixels(width,height,frames,out):
    gl=_egl(width,height)
    uint,i,f,ptr,string=c.c_uint,c.c_int,c.c_float,c.c_void_p,c.c_char_p
    def fn(name,result,*args):
        return bind(gl,"gl"+name,result,*args)
    def compile_(kind,code):
        shader=fn("CreateShader",uint,uint)(kind)
        src=string(code)
        fn("ShaderSource",None,uint,i,c.POINTER(string),ptr)(shader,1,c.byref(src),None)
        fn("CompileShader",None,uint)(shader)
        check=fn("GetShaderiv",None,uint,uint,c.POINTER(i))
        ok=i()
        check(shader,0x8B81,c.byref(ok))
        if not ok.value:
            raise ValueError("bundled GLSL compilation failed")
        return shader
    program=fn("CreateProgram",uint)()
    attach=fn("AttachShader",None,uint,uint)
    attach(program,compile_(0x8B31,VERTEX))
    attach(program,compile_(0x8B30,NOCTURNE))
    fn("BindAttribLocation",None,uint,uint,string)(program,0,b"point")
    fn("LinkProgram",None,uint)(program)
    ok=i()
    fn("GetProgramiv",None,uint,uint,c.POINTER(i))(program,0x8B82,c.byref(ok))
    if not ok.value:
        raise ValueError("bundled GLSL link failed")
    fn("UseProgram",None,uint)(program)
    fn("Viewport",None,i,i,i,i)(0,0,width,height)
    fn("Disable",None,uint)(0x0BD0) # Dither
    location=fn("GetUniformLocation",i,uint,string)
    phase=location(program,b"clock_phase")
    fn("Uniform2f",None,i,f,f)(location(program,b"resolution"),width,height)
    set_phase=fn("Uniform1f",None,i,f)
    geom=(f*6)(-1,-1,3,-1,-1,3)
    fn("VertexAttribPointer",None,uint,i,uint,c.c_ubyte,i,ptr)(0,2,0x1406,0,0,geom)
    fn("EnableVertexAttribArray",None,uint)(0)
    draw=fn("DrawArrays",None,uint,i,i)
    read=fn("ReadPixels",None,i,i,i,i,uint,uint,ptr)
    err=fn("GetError",uint)
    if err():
        raise ValueError("unexpected OpenGL state during shader initialization")
    rgba=c.create_string_buffer(width*height*4)
    seen=set()
    # Keep OpenGL's bottom-up RGB ordering and flip it at video encoding.
    with Path(out).open("xb") as stream:
        for frame in range(frames):
            set_phase(phase,6.28318530718*frame/frames)
            draw(4,0,3)
            read(0,0,width,height,0x1908,0x1401,rgba)
            if err():
                raise ValueError("OpenGL shader readback failed")
            v=rgba.raw
            rgb=bytearray(width*height*3)
            rgb[0::3],rgb[1::3],rgb[2::3]=v[0::4],v[1::4],v[2::4]
            stream.write(rgb)
            seen.add(hashlib.sha256(rgb).hexdigest())
    gl_string=fn("GetString",string,uint)
    return {"gl_version":gl_string(0x1F02).decode("ascii",errors="replace"),
            "gl_renderer":gl_string(0x1F01).decode("ascii",errors="replace"),
            "distinct_raw_frames":len(seen),"frames":frames,
            "shader_sha256":hashlib.sha256(VERTEX+NOCTURNE).hexdigest()}


def render(spec, dest, *, width, height, frames, fps, ff):
    from tempfile import TemporaryDirectory
    from .local_edit import run_tool
    if spec!={"preset":"nocturne"}:
        raise ValueError("shader needs the bundled shader preset nocturne, not custom code")
    if not sys.platform.startswith("linux"):
        raise ValueError("headless EGL unavailable: requires a Linux EGL/OpenGL ES host")
    if width*height*frames > 42_000_000:
        raise ValueError("shader shot exceeds pixel render budget")
    with TemporaryDirectory(prefix="shader-",dir=Path(dest).parent) as folder:
        raw=Path(folder)/"frames.rgb"
        note=run_tool(sys.executable,["-I",str(Path(__file__).resolve()),
              str(width),str(height),str(frames),str(raw)],stdout=True,timeout=50)
        evidence=json.loads(note)
        if raw.stat().st_size != width*height*frames*3 or evidence["distinct_raw_frames"]<2:
            raise ValueError("native shader pixel evidence incomplete")
        run_tool(ff,["-v","error","-nostdin","-f","rawvideo","-pixel_format","rgb24",
                 "-video_size",f"{width}x{height}","-framerate",str(fps),"-i",str(raw),
                 "-frames:v",str(frames),"-vf","vflip","-an","-c:v","libx264","-threads","2",
                 "-pix_fmt","yuv420p","-crf","17",str(dest)],timeout=55)
    return {**evidence,"preset":"nocturne","width":width,"height":height}


if __name__=="__main__":
    try:
        w,h,n=map(int,sys.argv[1:4])
        if not (64<=w<=1080 and 64<=h<=1920 and 12<=n<=96 and w*h*n<=42_000_000):
            raise ValueError("out-of-bounds shader worker request")
        print(json.dumps(pixels(w,h,n,sys.argv[4])))
    except ValueError as e:
        sys.exit(str(e))
