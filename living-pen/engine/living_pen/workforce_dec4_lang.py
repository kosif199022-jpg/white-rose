"""Native Raku and Vala geometry for bounded Living Pen workforce fixtures."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

from .language_workers import _environment

NAMES = ("Raku", "Vala")
VERSION = "2024.09 (Rakudo/MoarVM)"
_PINS = {
    "usr/bin/rakudo": "0f128ae00e158fc77333989c4ccb8447f9e14519cb5313b30e5c2e9ac29b45b0",
    "usr/lib/moar/libmoar.so": "06f3e12d4a6f0e428e625cf0cd3f4784c1abfa5d31fc297be0b122d7914d9a86",
    "usr/lib/perl6/runtime/rakudo.moarvm": "e04c691e939732f782912b070d624027c655c718991e5fb40c0176de30fdc838",
}
# The two fixed cubic segments generate a closed leaf; no user code, source
# string interpolation, network, or module installation occurs in a probe.
_SOURCE = r'''
my @parts = ((12,69,31,9,75,13,88,38), (88,38,75,78,37,96,12,69));
my @points;
for @parts.kv -> $part, @c {
    for ($part ?? 1 !! 0)..16 -> $i {
        my $j = 16 - $i;
        my @w = ($j**3, 3*$i*$j**2, 3*$i**2*$j, $i**3);
        my @xy = gather for 0,1 -> $axis {
            my $num = [+] gather for ^4 -> $k { take @w[$k] * @c[2*$k+$axis] * 1000; }
            take ($num+2048) div 4096;
        }
        @points.push('[' ~ @xy.join(',') ~ ']');
    }
}
say '[' ~ @points.join(',') ~ ']';
'''
_CURVES = (
    ((12, 69), (31, 9), (75, 13), (88, 38)),
    ((88, 38), (75, 78), (37, 96), (12, 69)),
)


def validate(raw):
    if len(raw) > 4096:
        raise ValueError("oversized Raku geometry")
    points = json.loads(raw)
    if (not isinstance(points, list) or len(points) != 33 or any(
        not isinstance(p, list) or len(p) != 2
        or any(type(v) is not int or not 0 <= v <= 100000 for v in p)
        for p in points
    )):
        raise ValueError("malformed Raku leaf")
    expected = []
    for part, curve in enumerate(_CURVES):
        for i in range(bool(part), 17):
            t = i / 16
            q = [list(p) for p in curve]
            while len(q) > 1:
                q = [[a + (b-a)*t for a,b in zip(p0,p1)] for p0,p1 in zip(q,q[1:])]
            expected.append([int(1000*v + .5) for v in q[0]])
    if points != expected:
        raise ValueError("Raku geometry differs from the independent De Casteljau oracle")
    return [[v/100000 for v in p] for p in points]


def geometry(name, root, profiles):
    if name == "Vala":
        return _vala(root, profiles)
    if name != "Raku":
        raise ValueError("unknown fixed language fixture")
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("Raku requires the trusted Linux raku-native profile")
    distro = Path(profiles).resolve() / "raku-native"
    for relpath, digest in _PINS.items():
        p = distro / relpath
        if not p.is_file():
            raise FileNotFoundError("missing Debian trixie Rakudo/MoarVM profile")
        if p.stat().st_size > 40_000_000 or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("unpinned Raku runtime file: " + relpath)
    env = _environment()
    env.update(RAKUDO_HOME=str(distro / "usr/lib/perl6"),
               NQP_HOME=str(distro / "usr/share/nqp"),
               LD_LIBRARY_PATH=":".join(str(distro / p) for p in
                                        ("usr/lib/moar", "usr/lib/x86_64-linux-gnu")))
    source=Path(root).absolute() / "fixed-leaf.raku"
    with source.open("x", encoding="ascii") as f:
        f.write(_SOURCE)
    args = [str(distro / "usr/bin/rakudo")]
    options = dict(cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=25, check=True)
    version = subprocess.run(args + ["--version"], **options).stdout.decode("utf-8")
    if "v2024.09." not in version or "MoarVM version 2024.09." not in version:
        raise ValueError("unexpected Rakudo/MoarVM version")
    raw = subprocess.run(args + [str(source)], **options).stdout
    return validate(raw), dict(executed=name,version=VERSION,backend="native-rakudo-main",
                               points=33,geometry_sha256=hashlib.sha256(raw).hexdigest(),fallback=False)


_VALA_SOURCE = r'''
int main () {
    stdout.printf ("[");
    for (int i = 0; i <= 64; i++) {
        double theta = 2 * Math.PI * i / 64.0;
        double radius = 24 + 12 * Math.cos (5 * theta);
        if (i != 0) stdout.printf (",");
        stdout.printf ("[%d,%d]",
            (int) Math.round (1000 * (50 + radius * Math.cos (theta))),
            (int) Math.round (1000 * (50 + radius * Math.sin (theta))));
    }
    stdout.printf ("]\n");
    return 0;
}
'''
_VALA_VERSION = "0.56.18"
_VALA_PINS = {
    "usr/bin/valac-0.56": "8aaef3f05e5d185ed058a844c0cd9ed2af1eec342222474099f1ebe555f316c1",
    "usr/lib/x86_64-linux-gnu/libvala-0.56.so.0": "1d2d97202d64e663654fbb4a0514b50e0d0775b392563c0837e8c9be62557359",
    "usr/lib/x86_64-linux-gnu/vala-0.56/libvalaccodegen.so": "b9cf82b772056e7ef3486bc46741949af735fe151dc48b21d936355b484f97bc",
}


def validate_vala(raw):
    if len(raw)>4096:
        raise ValueError("oversized Vala geometry")
    points = json.loads(raw)
    if (not isinstance(points,list) or len(points)!=65 or any(
        not isinstance(p,list) or len(p)!=2
        or any(type(v) is not int or not 0 <= v <= 100000 for v in p)
        for p in points
    )):
        raise ValueError("malformed Vala rosette")
    # Use the Chebyshev polynomial oracle instead of the fixture's cos(5*t).
    for i,p in enumerate(points):
        t = math.tau*i/64
        c = math.cos(t)
        radius = 24+12*((16*c*c-20)*c*c+5)*c
        expected = [int(1000*(50+radius*v)+.5) for v in (c,math.sin(t))]
        if p != expected:
            raise ValueError("Vala geometry differs from the independent Chebyshev oracle")
    if points[0] != points[-1]:
        raise ValueError("Vala rosette did not close")
    return [[v/100000 for v in p] for p in points]


def _vala(root, profiles):
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("Vala requires the trusted Linux vala-native profile")
    distro = Path(profiles).resolve()/"vala-native"
    for relpath, digest in _VALA_PINS.items():
        p=distro/relpath
        if not p.is_file():
            raise FileNotFoundError("missing Debian trixie Vala compiler profile")
        if p.stat().st_size>20_000_000 or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
            raise ValueError("unpinned Vala runtime file: "+relpath)
    bindir=distro/"usr/bin"
    lib=distro/"usr/lib/x86_64-linux-gnu"
    vapi=distro/"usr/share/vala-0.56/vapi"
    include=distro/"usr/include/glib-2.0"
    include_arch=lib/"glib-2.0/include"
    if not all(p.is_file() for p in (vapi/"glib-2.0.vapi",include/"glib.h",
                                     include_arch/"glibconfig.h",lib/"libglib-2.0.so.0")):
        raise FileNotFoundError("missing optional Vala VAPI or GLib developer profile")
    cc=shutil.which("gcc")
    if cc is None:
        raise FileNotFoundError("GCC is required to compile native Vala-generated C")
    env=_environment()
    env["LD_LIBRARY_PATH"]=f"{lib}:{lib/'vala-0.56'}"
    source=Path(root).absolute()/"fixed-rosette.vala"
    with source.open("x",encoding="ascii") as f:
        f.write(_VALA_SOURCE)
    out=source.with_suffix("")
    valac=str(bindir/"valac-0.56")
    options=dict(cwd=root,env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=40,check=True)
    version=subprocess.run([valac,"--version"],**options).stdout.decode("utf-8").strip()
    if version!="Vala "+_VALA_VERSION:
        raise ValueError("unexpected Vala version")
    subprocess.run([valac,"--vapidir="+str(vapi),"-C",source.name],**options)
    subprocess.run([str(Path(cc).resolve()),"-std=c11","-O2","-I"+str(include),"-I"+str(include_arch),
                    str(source.with_suffix(".c")),str(lib/"libglib-2.0.so.0"),"-lm","-o",str(out)],**options)
    raw=subprocess.run([str(out)],**options).stdout
    return validate_vala(raw),dict(executed="Vala",version=_VALA_VERSION,backend="native-vala-generated-c",
                                   points=65,geometry_sha256=hashlib.sha256(raw).hexdigest(),fallback=False)
