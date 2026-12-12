"""Opt-in White Rose artwork from the reviewed Living Pen PhysX trajectory.

See docs/PHYSX-ART.md for attribution, licence and limitations.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


PHYSX_PINNED = {
    "physx-js-webidl.mjs": (
        4848848, "ac2baef9bbd359163c69a343238345e74968cab291419ee173103932c5374a55"
    ),
    "physx-js-webidl.wasm": (
        5407752, "f3f658feb6ebd2bccb32c155509f0178abd946538912b07cfa165f9ca4472108"
    ),
}
PHYSX_SCRIPT = "import {readFile} from 'node:fs/promises';\nimport {createContext, SourceTextModule} from 'node:vm';\nconst wrapper = await readFile(new URL('./vendor/physx-js-webidl.mjs', import.meta.url),'utf8');\nconst wasmBinary = await readFile(new URL('./vendor/physx-js-webidl.wasm', import.meta.url));\nconst host = createContext({window: {}, URL, TextDecoder, TextEncoder});\nconst module = new SourceTextModule(wrapper, {context:host});\nawait module.link(() => { throw Error('Unexpected dependency'); });\nawait module.evaluate();\nconst p = await module.namespace.default({wasmBinary,locateFile: () => 'file:///physx-js-webidl.wasm'});\nconst version = p.PHYSICS_VERSION;\nconst versionString = [24,16,8].map(n => (version >>> n) & 255).join('.');\nif (versionString !== '5.12.0') throw Error('Unexpected PhysX engine');\nconst foundation = p.CreateFoundation(version, new p.PxDefaultAllocator(), new p.PxDefaultErrorCallback());\nconst scale = new p.PxTolerancesScale();\nconst core = p.CreatePhysics(version, foundation, scale);\nconst desc = new p.PxSceneDesc(scale);\ndesc.set_gravity(new p.PxVec3(0,-9.81,0));\ndesc.set_cpuDispatcher(p.DefaultCpuDispatcherCreate(0));\ndesc.set_filterShader(p.DefaultFilterShader());\nconst stage = core.createScene(desc);\nconst flags = new p.PxShapeFlags(p.PxShapeFlagEnum.eSIMULATION_SHAPE | p.PxShapeFlagEnum.eSCENE_QUERY_SHAPE);\nconst mat = core.createMaterial(0,0,.8);\nconst pose = (x,y) => {\n  const t = new p.PxTransform(p.PxIDENTITYEnum.PxIdentity);\n  t.set_p(new p.PxVec3(x,y,0));\n  return t;\n};\nfunction attach(actor, geometry) {\n  const shape = core.createShape(geometry,mat,true,flags);\n  shape.setSimulationFilterData(new p.PxFilterData(1,1,0,0));\n  if (!actor.attachShape(shape)) throw Error('Could not attach shape');\n}\nconst floor = core.createRigidStatic(pose(0,-.5));\nattach(floor, new p.PxBoxGeometry(30,.5,5));\nstage.addActor(floor);\nconst bead = core.createRigidDynamic(pose(-3,3.5));\nattach(bead, new p.PxSphereGeometry(.3));\nbead.setLinearVelocity(new p.PxVec3(2,0,0));\nstage.addActor(bead);\nconst points = [];\nfor (let step=0; step<=144; step++) {\n  const v = bead.getGlobalPose().get_p();\n  points.push([v.get_x(), v.get_y()]);\n  if (step !== 144) {\n    stage.simulate(1/60);\n    if (!stage.fetchResults(true)) throw Error('Simulation did not complete');\n  }\n}\nconsole.log(JSON.stringify({version:versionString,points}));\n"


def validate_physics(raw):
    if not 0 < len(raw) <= 10000:
        raise ValueError("Invalid PhysX output length")
    result = json.loads(raw)
    if not isinstance(result, dict) or result.get("version") != "5.12.0":
        raise ValueError("Unexpected PhysX WASM engine version")
    rows = result.get("points")
    if not isinstance(rows, list) or len(rows) != 145:
        raise ValueError("Expected 145 PhysX samples")
    for i, row in enumerate(rows):
        if not isinstance(row, list) or len(row) != 2 or any(
            type(v) not in (int, float) or not -8 <= v <= 8 or not math.isfinite(v) for v in row
        ):
            raise ValueError("Invalid PhysX coordinate")
        x, y = row
        if abs(x - (-3 + 2*i/60)) > .001 or not .28 <= y <= 3.51:
            raise ValueError("PhysX horizontal or contact bounds mismatch")
        if i < 48 and abs(y - (3.5 - 9.81*i*(i+1)/(2*60**2))) > .001:
            raise ValueError("PhysX pre-impact gravity mismatch")
    h = [y for x, y in rows]
    contacts = [i for i in range(1, 144) if h[i] < h[i-1] and h[i] < h[i+1] and h[i] < .37]
    if len(contacts) != 2 or contacts[0] != 48 or not 125 <= contacts[1] <= 135:
        raise ValueError("Expected two measured PhysX contacts")
    peak = max(h[contacts[0]:contacts[1]])
    if not 2.3 < peak < 2.5 or h[contacts[1]+1] <= h[contacts[1]]:
        raise ValueError("PhysX restitution mismatch")
    return [[round(.08 + (x+3)/4.8*.84, 9), round(.90 - y*.23, 9)] for x, y in rows], contacts


def physics(root, extension_profiles):
    name = 'PhysX'
    if extension_profiles is None:
        raise FileNotFoundError("PhysX needs an optional pinned dec11-physx profile")
    node = shutil.which("node")
    if node is None:
        raise FileNotFoundError("Node.js is required for PhysX WASM")
    working = Path(root) / "physx"
    working.mkdir()
    staged = working / "vendor"
    staged.mkdir()
    profile = Path(extension_profiles).resolve() / "dec11-physx"
    if profile.is_symlink():
        raise ValueError("PhysX profile must not be a symlink")
    for filename, (size, digest) in PHYSX_PINNED.items():
        source = profile / filename
        if source.is_symlink() or not source.is_file():
            raise FileNotFoundError("Expected regular pinned PhysX asset: " + filename)
        with source.open("rb") as handle:
            data = handle.read(size+1)
        if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("PhysX asset SHA-256 mismatch: " + filename)
        (staged / filename).write_bytes(data)
    script = working / "probe.mjs"
    script.write_bytes(PHYSX_SCRIPT.encode('utf-8'))
    result = subprocess.run(
        [node, "--disable-warning=ExperimentalWarning", "--experimental-vm-modules", str(script)],
        cwd=working, env=dict(PATH=os.defpath, LANG='C', LC_ALL='C'), check=True, capture_output=True, timeout=10,
    )
    if result.stderr:
        raise ValueError("PhysX probe emitted diagnostics")
    points, contacts = validate_physics(result.stdout)
    return [points], dict(
        executed=name, version="PhysX 5.12.0 via physx-js-webidl 2.9.1",
        backend="Original PhysX engine compiled to WASM; Node host, not a native OS build",
        engine_executed=True, runtime_kind='wasm', fallback=False, points=len(points), contacts=contacts, samples_per_second=60,
        source_url='https://github.com/fabmax/physx-js-webidl', stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
        wasm_sha256=PHYSX_PINNED["physx-js-webidl.wasm"][1],
    )



def render_svg(strokes):
    ink = []
    for path in strokes:
        pts = " ".join(f"{x*480+16:.3f},{y*480+16:.3f}" for x, y in path)
        ink.append(f'<polyline points="{pts}"/>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'
        '<rect width="512" height="512" fill="#101927"/>'
        '<g fill="none" stroke="#f6c786" stroke-width="2.8" stroke-linejoin="round" '
        'stroke-linecap="round">' + "".join(ink) + '</g></svg>'
    )


def artwork(profiles, output):
    if output.suffix.lower() != ".svg":
        raise ValueError("choose a new .svg output")
    if output.exists():
        raise FileExistsError("refusing to overwrite an output file")
    with tempfile.TemporaryDirectory(prefix="white-rose-geometry-") as scratch:
        strokes, receipt = physics(Path(scratch), profiles)
    with output.open("x", encoding="utf-8", newline="\n") as f:
        f.write(render_svg(strokes))
    return receipt


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        report = artwork(args.profiles, args.output)
    except (OSError, ValueError, subprocess.SubprocessError) as ex:
        parser.exit(2, f"{ex}\n")
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
