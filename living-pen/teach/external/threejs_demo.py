"""
threejs_demo.py — Minimal software 3D pipeline in the spirit of three.js.

ORIGINAL CODE written for the Living Pen teaching lesson on three.js.
It re-implements the IDEAS (scene graph, cameras, materials/lights,
BufferGeometry, shaders as two stages, animation loop, raycasting,
frustum culling, instancing, draw-call counting) in plain Python +
Pillow. No three.js code was copied and no three.js code is embedded.

Run:  python3 threejs_demo.py
Out:  threejs-demo.png  (800x600, three frames of a rotating cube scene)
"""

import math
from PIL import Image, ImageDraw

# ---------------------------------------------------------------- math ----
def vec3(x=0.0, y=0.0, z=0.0):
    return (float(x), float(y), float(z))

def vadd(a, b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def vsub(a, b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def vscale(a, s): return (a[0]*s, a[1]*s, a[2]*s)
def vdot(a, b): return a[0]*b[0] + a[1]*b[1] + a[2]*b[2]
def vcross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def vlen(a): return math.sqrt(vdot(a, a))
def vnorm(a):
    l = vlen(a)
    return (a[0]/l, a[1]/l, a[2]/l) if l > 0 else (0.0, 0.0, 0.0)

class Mat4:
    """Row-major 4x4 matrix, column-vector convention:  p' = M @ p."""

    def __init__(self, rows=None):
        self.m = rows or [[1.0 if i == j else 0.0 for j in range(4)]
                          for i in range(4)]

    @staticmethod
    def identity():
        return Mat4()

    @staticmethod
    def translation(x, y, z):
        m = Mat4.identity()
        m.m[0][3], m.m[1][3], m.m[2][3] = x, y, z
        return m

    @staticmethod
    def scale(x, y, z):
        m = Mat4.identity()
        m.m[0][0], m.m[1][1], m.m[2][2] = x, y, z
        return m

    @staticmethod
    def rot_x(a):
        c, s = math.cos(a), math.sin(a)
        m = Mat4.identity()
        m.m[1][1], m.m[1][2], m.m[2][1], m.m[2][2] = c, -s, s, c
        return m

    @staticmethod
    def rot_y(a):
        c, s = math.cos(a), math.sin(a)
        m = Mat4.identity()
        m.m[0][0], m.m[0][2], m.m[2][0], m.m[2][2] = c, s, -s, c
        return m

    @staticmethod
    def rot_z(a):
        c, s = math.cos(a), math.sin(a)
        m = Mat4.identity()
        m.m[0][0], m.m[0][1], m.m[1][0], m.m[1][1] = c, -s, s, c
        return m

    @staticmethod
    def perspective(fov_deg, aspect, near, far):
        """OpenGL-style perspective matrix (three.js PerspectiveCamera)."""
        f = 1.0 / math.tan(math.radians(fov_deg) / 2.0)
        m = Mat4([[0.0]*4 for _ in range(4)])
        m.m[0][0] = f / aspect
        m.m[1][1] = f
        m.m[2][2] = (far + near) / (near - far)
        m.m[2][3] = (2.0 * far * near) / (near - far)
        m.m[3][2] = -1.0
        return m

    @staticmethod
    def look_at(eye, target, up=(0.0, 1.0, 0.0)):
        """View matrix: camera looks down its local -Z axis."""
        z = vnorm(vsub(eye, target))          # camera backward axis
        x = vnorm(vcross(up, z))
        y = vcross(z, x)
        m = Mat4([[0.0]*4 for _ in range(4)])
        m.m[0][0], m.m[0][1], m.m[0][2] = x
        m.m[1][0], m.m[1][1], m.m[1][2] = y
        m.m[2][0], m.m[2][1], m.m[2][2] = z
        m.m[0][3] = -vdot(x, eye)
        m.m[1][3] = -vdot(y, eye)
        m.m[2][3] = -vdot(z, eye)
        m.m[3][3] = 1.0
        return m

    def __matmul__(self, other):
        out = [[0.0]*4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                out[i][j] = sum(self.m[i][k] * other.m[k][j] for k in range(4))
        return Mat4(out)

    def apply_point(self, p):
        x, y, z = p
        w = self.m[3][0]*x + self.m[3][1]*y + self.m[3][2]*z + self.m[3][3]
        return (
            (self.m[0][0]*x + self.m[0][1]*y + self.m[0][2]*z + self.m[0][3]) / w,
            (self.m[1][0]*x + self.m[1][1]*y + self.m[1][2]*z + self.m[1][3]) / w,
            (self.m[2][0]*x + self.m[2][1]*y + self.m[2][2]*z + self.m[2][3]) / w,
        )

    def apply_dir(self, d):
        """Transform a direction (no translation, no perspective divide)."""
        x, y, z = d
        return (
            self.m[0][0]*x + self.m[0][1]*y + self.m[0][2]*z,
            self.m[1][0]*x + self.m[1][1]*y + self.m[1][2]*z,
            self.m[2][0]*x + self.m[2][1]*y + self.m[2][2]*z,
        )

# ------------------------------------------------------- scene graph ----
class Object3D:
    """Base node: position / rotation (Euler, radians) / scale, like
    three.js Object3D — but the stored rotation is converted to a matrix
    here; three.js stores a quaternion internally (see lesson rule 4)."""

    def __init__(self, name=""):
        self.name = name
        self.position = vec3()
        self.rotation = vec3()          # euler radians (x, y, z)
        self.scale = vec3(1, 1, 1)
        self.parent = None
        self.children = []
        self.visible = True
        self.frustum_culled = True
        self.matrix = Mat4.identity()
        self.matrix_world = Mat4.identity()
        self.matrix_auto_update = True

    def add(self, child):
        child.parent = self
        self.children.append(child)
        return self

    def update_matrix(self):
        t = Mat4.translation(*self.position)
        r = Mat4.rot_z(self.rotation[2]) @ Mat4.rot_y(self.rotation[1]) \
            @ Mat4.rot_x(self.rotation[0])
        s = Mat4.scale(*self.scale)
        self.matrix = t @ r @ s

    def update_matrix_world(self, parent_world=None):
        if self.matrix_auto_update:
            self.update_matrix()
        self.matrix_world = (parent_world @ self.matrix) if parent_world \
            else self.matrix
        for c in self.children:
            c.update_matrix_world(self.matrix_world)

    def traverse(self, fn):
        fn(self)
        for c in self.children:
            c.traverse(fn)

class Scene(Object3D):
    def __init__(self):
        super().__init__("scene")
        self.lights = []

    def add_light(self, light):
        self.lights.append(light)
        return self

# ---------------------------------------------------------- geometry ----
class BufferGeometry:
    """Attribute buffers + index, like three.js BufferGeometry."""

    def __init__(self):
        self.attributes = {}   # name -> flat list of floats
        self.index = None      # list of ints, 3 per triangle
        self.bounding_sphere = None  # (center, radius)

    def set_attribute(self, name, values):
        self.attributes[name] = list(values)
        return self

    def set_index(self, indices):
        self.index = list(indices)
        return self

    def compute_bounding_sphere(self):
        pos = self.attributes["position"]
        n = len(pos) // 3
        cx = sum(pos[i*3] for i in range(n)) / n
        cy = sum(pos[i*3+1] for i in range(n)) / n
        cz = sum(pos[i*3+2] for i in range(n)) / n
        r = max(vlen(vsub((pos[i*3], pos[i*3+1], pos[i*3+2]),
                          (cx, cy, cz))) for i in range(n))
        self.bounding_sphere = ((cx, cy, cz), r)
        return self.bounding_sphere

    def compute_vertex_normals(self):
        """Average face normals per vertex (indexed geometry)."""
        pos = self.attributes["position"]
        nverts = len(pos) // 3
        normals = [0.0] * (nverts * 3)
        for t in range(0, len(self.index), 3):
            ia, ib, ic = self.index[t:t+3]
            a = (pos[ia*3], pos[ia*3+1], pos[ia*3+2])
            b = (pos[ib*3], pos[ib*3+1], pos[ib*3+2])
            c = (pos[ic*3], pos[ic*3+1], pos[ic*3+2])
            fn = vnorm(vcross(vsub(b, a), vsub(c, a)))
            for iv in (ia, ib, ic):
                normals[iv*3] += fn[0]
                normals[iv*3+1] += fn[1]
                normals[iv*3+2] += fn[2]
        out = []
        for i in range(nverts):
            n = vnorm((normals[i*3], normals[i*3+1], normals[i*3+2]))
            out.extend(n)
        self.attributes["normal"] = out
        return self

    @staticmethod
    def box(w=1.0, h=1.0, d=1.0):
        """Unit box, 24 vertices (4 per face, so each face has its own
        flat normals) and 36 indices — the same layout idea as
        three.js BoxGeometry, rebuilt from scratch."""
        x, y, z = w/2, h/2, d/2
        faces = [
            # (normal, 4 corners, counter-clockwise seen from outside)
            ((0, 0, 1),  [(-x,-y, z), ( x,-y, z), ( x, y, z), (-x, y, z)]),
            ((0, 0,-1),  [( x,-y,-z), (-x,-y,-z), (-x, y,-z), ( x, y,-z)]),
            ((0, 1, 0),  [(-x, y, z), ( x, y, z), ( x, y,-z), (-x, y,-z)]),
            ((0,-1, 0),  [(-x,-y,-z), ( x,-y,-z), ( x,-y, z), (-x,-y, z)]),
            ((1, 0, 0),  [( x,-y, z), ( x,-y,-z), ( x, y,-z), ( x, y, z)]),
            ((-1,0, 0),  [(-x,-y,-z), (-x,-y, z), (-x, y, z), (-x, y,-z)]),
        ]
        g = BufferGeometry()
        pos, nor, idx = [], [], []
        for n, corners in faces:
            base = len(pos) // 3
            for p in corners:
                pos.extend(p)
                nor.extend(n)
            idx.extend([base, base+1, base+2, base, base+2, base+3])
        g.set_attribute("position", pos).set_attribute("normal", nor)
        g.set_index(idx).compute_bounding_sphere()
        return g

    @staticmethod
    def plane(w=1.0, d=1.0):
        g = BufferGeometry()
        x, z = w/2, d/2
        g.set_attribute("position", [-x,0,-z,  x,0,-z,  x,0,z,  -x,0,z])
        g.set_attribute("normal", [0,1,0]*4)
        # winding chosen so the face normal is +Y (cross product of the
        # first triangle's edges points up): (0,2,1) and (0,3,2)
        g.set_index([0, 2, 1, 0, 3, 2])
        g.compute_bounding_sphere()
        return g

# ---------------------------------------------------------- materials ---
class Material:
    def __init__(self, color=(1.0, 1.0, 1.0)):
        self.color = color
        self.transparent = False

class MeshBasicMaterial(Material):
    """Unlit: colour only (three.js MeshBasicMaterial)."""
    def shade(self, normal, view_dir, light_dir, lights):
        return self.color

class MeshLambertMaterial(Material):
    """Diffuse only: colour * (ambient + max(0, N.L) * light).
    Shading itself lives in Renderer.shade (the fragment stage)."""
    pass

class MeshStandardMaterial(Material):
    """PBR-flavoured: metalness/roughness drive a diffuse + Blinn-Phong
    specular split (a teaching simplification of the real BRDF)."""
    def __init__(self, color=(1.0, 1.0, 1.0), metalness=0.0, roughness=1.0):
        super().__init__(color)
        self.metalness = metalness
        self.roughness = roughness

# -------------------------------------------------------------- lights --
class Light:
    def __init__(self, kind, color=(1.0, 1.0, 1.0), intensity=1.0):
        self.kind = kind
        self.color = color
        self.intensity = intensity

class AmbientLight(Light):
    def __init__(self, intensity=0.25):
        super().__init__("ambient", intensity=intensity)

class DirectionalLight(Light):
    def __init__(self, direction=(0.5, -1.0, 0.3), intensity=1.0):
        super().__init__("directional", intensity=intensity)
        self.direction = vnorm(direction)   # direction the light travels

class PointLight(Light):
    def __init__(self, position=(0, 3, 2), intensity=0.6):
        super().__init__("point", intensity=intensity)
        self.position = position

# -------------------------------------------------------------- camera --
class PerspectiveCamera(Object3D):
    def __init__(self, fov=75.0, aspect=4/3, near=0.1, far=1000.0):
        super().__init__("camera")
        self.fov, self.aspect, self.near, self.far = fov, aspect, near, far
        self.projection_matrix = Mat4.perspective(fov, aspect, near, far)

    def view_matrix(self):
        # camera looks at the origin from its position by default
        target = vadd(self.position, (0, 0, -1))
        return Mat4.look_at(self.position, target, (0, 1, 0))

# --------------------------------------------------------------- mesh ---
class Mesh(Object3D):
    def __init__(self, geometry, material, name="mesh"):
        super().__init__(name)
        self.geometry = geometry
        self.material = material

class InstancedMesh(Object3D):
    """One geometry + one material, many instance matrices, ONE draw
    call — the three.js InstancedMesh idea, rebuilt from scratch."""
    def __init__(self, geometry, material, count, name="instanced"):
        super().__init__(name)
        self.geometry = geometry
        self.material = material
        self.count = count
        self.instance_matrices = [Mat4.identity() for _ in range(count)]

    def set_matrix_at(self, index, matrix):
        self.instance_matrices[index] = matrix

# ----------------------------------------------------------- raycaster --
def ray_triangle(origin, direction, a, b, c):
    """Moller-Trumbore. Returns distance t or None (back faces culled,
    like three.js Mesh raycast with FrontSide)."""
    e1 = vsub(b, a)
    e2 = vsub(c, a)
    p = vcross(direction, e2)
    det = vdot(e1, p)
    if det < 1e-9:
        # parallel, or a back face (three.js FrontSide raycast behaviour)
        return None
    inv = 1.0 / det
    tvec = vsub(origin, a)
    u = vdot(tvec, p) * inv
    if u < 0.0 or u > 1.0:
        return None
    q = vcross(tvec, e1)
    v = vdot(direction, q) * inv
    if v < 0.0 or u + v > 1.0:
        return None
    t = vdot(e2, q) * inv
    return t if t > 0 else None

class Raycaster:
    def __init__(self):
        self.origin = vec3()
        self.direction = vec3(0, 0, -1)
        self.near, self.far = 0.0, float("inf")

    def set_from_camera(self, ndc, camera):
        """ndc: (x, y) in [-1, 1]. Unprojects through the camera, exactly
        the idea of three.js Raycaster.setFromCamera (perspective case)."""
        # clip-space point on the near plane, unprojected by hand:
        # view-space ray = inverse(projection) applied to (ndc.x, ndc.y, -1)
        f = 1.0 / math.tan(math.radians(camera.fov) / 2.0)
        vx = ndc[0] * camera.aspect / f
        vy = ndc[1] / f
        view_dir = vnorm((vx, vy, -1.0))
        # camera looks down -Z, unrotated here: world dir == view dir
        self.origin = camera.position
        self.direction = view_dir
        return self

    def intersect_object(self, mesh, recursive=True):
        """Returns hits sorted by distance (closest first)."""
        hits = []
        self._intersect(mesh, hits)
        if recursive:
            for c in mesh.children:
                self._intersect(c, hits)
        hits.sort(key=lambda h: h["distance"])
        return hits

    def _intersect(self, obj, hits):
        if not isinstance(obj, Mesh) or not obj.visible:
            return
        g = obj.geometry
        pos = g.attributes["position"]
        for t in range(0, len(g.index), 3):
            tri = []
            for k in range(3):
                vi = g.index[t+k]
                local = (pos[vi*3], pos[vi*3+1], pos[vi*3+2])
                tri.append(obj.matrix_world.apply_point(local))
            dist = ray_triangle(self.origin, self.direction, *tri)
            if dist is not None and self.near <= dist <= self.far:
                hits.append({"distance": dist,
                             "point": vadd(self.origin,
                                           vscale(self.direction, dist)),
                             "object": obj})

# ----------------------------------------------------------- renderer ---
class SoftwareRenderer:
    """Software rasterizer: vertex stage (model-view-projection) +
    fragment stage (flat shading) + depth buffer. Counts draw calls,
    culled objects and triangles, like renderer.info."""

    def __init__(self, width=800, height=600):
        self.width, self.height = width, height
        self.draw_calls = 0
        self.triangles_drawn = 0
        self.culled = 0
        self.background = (16, 18, 28)

    def _project(self, world_point, view_proj):
        clip = view_proj.apply_point(world_point)
        # clip coords are already divided by w in apply_point
        sx = (clip[0] + 1.0) * 0.5 * self.width
        sy = (1.0 - clip[1]) * 0.5 * self.height
        return sx, sy, clip[2]

    def _in_frustum(self, mesh, view_proj):
        """Bounding-sphere test against the NDC cube [-1,1]^3."""
        if not mesh.frustum_culled or mesh.geometry.bounding_sphere is None:
            return True
        center, radius = mesh.geometry.bounding_sphere
        wc = mesh.matrix_world.apply_point(center)
        # approximate world radius (uniform scale only in this demo)
        ws = max(abs(mesh.matrix_world.m[0][0]),
                 abs(mesh.matrix_world.m[1][1]),
                 abs(mesh.matrix_world.m[2][2]))
        wr = radius * ws
        ndc = view_proj.apply_point(wc)
        # sphere centre must be inside the NDC cube expanded by its radius
        margin = wr * 0.6
        return (-1.0 - margin <= ndc[0] <= 1.0 + margin and
                -1.0 - margin <= ndc[1] <= 1.0 + margin and
                -1.0 <= ndc[2] <= 1.0 + margin)

    def shade(self, material, normal_w, point_w, camera_pos, lights):
        """Fragment stage: Lambert diffuse + Blinn-Phong specular split
        for the standard material; unlit for basic."""
        if isinstance(material, MeshBasicMaterial):
            return material.color
        col = [0.0, 0.0, 0.0]
        for l in lights:
            if l.kind == "ambient":
                for i in range(3):
                    col[i] += material.color[i] * l.intensity * 0.35
            elif l.kind == "directional":
                n_dot_l = max(0.0, vdot(normal_w, vscale(l.direction, -1.0)))
                for i in range(3):
                    col[i] += material.color[i] * l.intensity * n_dot_l
            elif l.kind == "point":
                to_light = vnorm(vsub(l.position, point_w))
                n_dot_l = max(0.0, vdot(normal_w, to_light))
                d2 = max(1.0, vdot(vsub(l.position, point_w),
                                   vsub(l.position, point_w)))
                for i in range(3):
                    col[i] += material.color[i] * l.intensity * n_dot_l / d2
        if isinstance(material, MeshStandardMaterial):
            # specular: roughness widens the lobe, metalness tints it
            view = vnorm(vsub(camera_pos, point_w))
            half = None
            spec = 0.0
            for l in lights:
                if l.kind == "directional":
                    half = vnorm(vadd(view, vscale(l.direction, -1.0)))
                    ndh = max(0.0, vdot(normal_w, half))
                    shin = max(1.0, (1.0 - material.roughness) * 64.0)
                    spec += (ndh ** shin) * l.intensity
            tint = [material.color[i] * material.metalness +
                    (1.0 - material.metalness) * 0.9 for i in range(3)]
            for i in range(3):
                col[i] += spec * tint[i] * 0.5
        return tuple(min(1.0, max(0.0, c)) for c in col)

    def _rasterize(self, draw, zbuf, p0, p1, p2, color):
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = p0, p1, p2
        # backface culling: signed screen area. Screen y grows downward,
        # so a front-facing triangle (CCW in world, seen from outside)
        # has NEGATIVE signed screen area; cull the positive ones.
        area = (x1 - x0) * (y2 - y0) - (y1 - y0) * (x2 - x0)
        if area >= 0:
            return
        minx = max(0, int(min(x0, x1, x2)))
        maxx = min(self.width - 1, int(max(x0, x1, x2)) + 1)
        miny = max(0, int(min(y0, y1, y2)))
        maxy = min(self.height - 1, int(max(y0, y1, y2)) + 1)
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                # barycentric weights
                w0 = ((x1 - px) * (y2 - py) - (y1 - py) * (x2 - px)) / area
                w1 = ((x2 - px) * (y0 - py) - (y2 - py) * (x0 - px)) / area
                w2 = 1.0 - w0 - w1
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                z = w0 * z0 + w1 * z1 + w2 * z2
                if z < zbuf[py][px]:
                    zbuf[py][px] = z
                    draw.point((px, py), fill=color)

    def render(self, scene, camera):
        scene.update_matrix_world()
        camera.update_matrix_world()
        view = camera.view_matrix()
        view_proj = camera.projection_matrix @ view
        img = Image.new("RGB", (self.width, self.height), self.background)
        draw = ImageDraw.Draw(img)
        zbuf = [[float("inf")] * self.width for _ in range(self.height)]
        self.draw_calls = 0
        self.triangles_drawn = 0
        self.culled = 0

        meshes = []
        scene.traverse(lambda o: meshes.append(o)
                       if isinstance(o, (Mesh, InstancedMesh)) else None)

        for obj in meshes:
            if not obj.visible:
                continue
            if not self._in_frustum(obj, view_proj):
                self.culled += 1
                continue
            self.draw_calls += 1
            instances = ([obj.matrix_world] if isinstance(obj, Mesh)
                         else [obj.matrix_world @ m
                               for m in obj.instance_matrices])
            for inst in instances:
                self._draw_mesh(draw, zbuf, obj, inst, view_proj,
                                camera.position, scene.lights)
        return img

    def _draw_mesh(self, draw, zbuf, obj, model, view_proj,
                   camera_pos, lights):
        g = obj.geometry
        pos = g.attributes["position"]
        nor = g.attributes.get("normal")
        mvp = view_proj @ model
        world_pts, screen_pts, normals_w = [], [], []
        for i in range(len(pos) // 3):
            local = (pos[i*3], pos[i*3+1], pos[i*3+2])
            world_pts.append(model.apply_point(local))
            screen_pts.append(self._project(world_pts[-1], view_proj))
            if nor:
                normals_w.append(vnorm(model.apply_dir(
                    (nor[i*3], nor[i*3+1], nor[i*3+2]))))
        for t in range(0, len(g.index), 3):
            ia, ib, ic = g.index[t:t+3]
            # face normal in world space (flat shading)
            fn = vnorm(vcross(vsub(world_pts[ib], world_pts[ia]),
                               vsub(world_pts[ic], world_pts[ia])))
            centre = vscale(vadd(vadd(world_pts[ia], world_pts[ib]),
                                  world_pts[ic]), 1.0/3.0)
            col = self.shade(obj.material, fn, centre, camera_pos, lights)
            rgb = tuple(int(c * 255) for c in col)
            self._rasterize(draw, zbuf,
                            screen_pts[ia], screen_pts[ib], screen_pts[ic],
                            rgb)
            self.triangles_drawn += 1

# ------------------------------------------------------ animation loop --
class AnimationLoop:
    """setAnimationLoop idea: a callback run once per frame, with the
    elapsed time in seconds; the demo drives it by hand."""

    def __init__(self, renderer, scene, camera):
        self.renderer = renderer
        self.scene = scene
        self.camera = camera
        self.frames = []

    def run(self, callback, n_frames, dt=1.0/60.0):
        for i in range(n_frames):
            t = i * dt
            callback(t)
            self.frames.append(self.renderer.render(self.scene, self.camera))
        return self.frames

# ------------------------------------------------------------- checks ---
def main():
    # --- scene: the README's "scene, camera, renderer" trio -----------
    scene = Scene()
    camera = PerspectiveCamera(fov=60, aspect=800/600, near=0.1, far=50)
    camera.position = vec3(0, 1.2, 6.0)
    renderer = SoftwareRenderer(800, 600)

    scene.add_light(AmbientLight(intensity=0.4))
    scene.add_light(DirectionalLight(direction=(0.5, -1.0, -0.4),
                                     intensity=1.2))
    scene.add_light(PointLight(position=(2.5, 3.0, 2.0), intensity=0.5))

    # --- cube: geometry + material = mesh ------------------------------
    cube_geo = BufferGeometry.box(1.6, 1.6, 1.6)
    cube_mat = MeshStandardMaterial(color=(0.85, 0.25, 0.20),
                                    metalness=0.35, roughness=0.45)
    cube = Mesh(cube_geo, cube_mat, name="cube")
    cube.position = vec3(0, 0.4, 0)
    scene.add(cube)

    # --- a child of the cube: world matrix = parent x local ------------
    small = Mesh(BufferGeometry.box(0.5, 0.5, 0.5),
                 MeshBasicMaterial(color=(0.2, 0.7, 0.9)), name="child")
    small.position = vec3(1.4, 0.0, 0.0)
    cube.add(small)

    # --- ground plane (kept fully in front of the camera: a software
    # rasterizer without near-plane clipping would flip triangles that
    # cross behind the camera, so the plane is centred at z=-2) ---------
    ground = Mesh(BufferGeometry.plane(10, 10),
                  MeshLambertMaterial(color=(0.35, 0.45, 0.30)),
                  name="ground")
    ground.position = vec3(0, -1.2, -2)
    scene.add(ground)

    # --- instanced pillars: 12 copies, ONE draw call -------------------
    pillars = InstancedMesh(BufferGeometry.box(0.45, 1.8, 0.45),
                            MeshStandardMaterial(color=(0.85, 0.75, 0.35),
                                                 metalness=0.6,
                                                 roughness=0.3),
                            count=12, name="pillars")
    for i in range(12):
        ang = i * (2 * math.pi / 12)
        m = (Mat4.translation(4.2 * math.cos(ang), -0.3,
                              4.2 * math.sin(ang))
             @ Mat4.rot_y(ang))
        pillars.set_matrix_at(i, m)
    scene.add(pillars)

    # --- an object far outside the frustum: must be culled --------------
    far_away = Mesh(BufferGeometry.box(1, 1, 1),
                    MeshBasicMaterial(color=(1, 1, 1)), name="far")
    far_away.position = vec3(60, 0, 0)
    scene.add(far_away)

    # ============================ ASSERTIONS ============================
    # 1. perspective matrix: f = 1/tan(fov/2); m[0][0] = f/aspect
    f = 1.0 / math.tan(math.radians(60) / 2.0)
    assert abs(camera.projection_matrix.m[0][0] - f / (800/600)) < 1e-9
    assert abs(camera.projection_matrix.m[1][1] - f) < 1e-9
    assert camera.projection_matrix.m[3][2] == -1.0
    print(f"projection: m00={camera.projection_matrix.m[0][0]:.4f} "
          f"m11={f:.4f} (fov 60, aspect 4:3)")

    # 2. world matrix of a child = parent world x child local
    scene.update_matrix_world()
    child_world_pos = small.matrix_world.apply_point((0, 0, 0))
    assert abs(child_world_pos[0] - 1.4) < 1e-9, child_world_pos
    assert abs(child_world_pos[1] - 0.4) < 1e-9, child_world_pos
    print(f"child world position: {child_world_pos} (parent 0,0.4,0 + "
          f"local 1.4,0,0)")

    # 3. box geometry: indexed, 24 verts / 36 indices / 12 triangles
    assert len(cube_geo.attributes["position"]) // 3 == 24
    assert len(cube_geo.index) == 36
    print(f"box geometry: {len(cube_geo.attributes['position'])//3} "
          f"vertices, {len(cube_geo.index)//3} triangles (indexed)")

    # 4. raycast from screen centre hits the cube before the ground
    rc = Raycaster().set_from_camera((0.0, 0.0), camera)
    hits = rc.intersect_object(scene)
    names = [h["object"].name for h in hits]
    assert names and names[0] == "cube", names
    assert hits[0]["distance"] < 6.0, hits[0]["distance"]
    print(f"raycast centre: first hit {names[0]} at "
          f"distance {hits[0]['distance']:.3f}; "
          f"{len(hits)} hits total (sorted closest-first)")

    # 5. raycast off to the side misses the cube entirely
    rc2 = Raycaster().set_from_camera((0.95, 0.9), camera)
    hits2 = [h for h in rc2.intersect_object(scene)
             if h["object"].name == "cube"]
    assert not hits2, "side ray should miss the cube"
    print("raycast corner (0.95, 0.9): no cube hit (miss, as expected)")

    # 6. animation loop: rotate the cube, render 3 frames, save a strip
    loop = AnimationLoop(renderer, scene, camera)

    def animate(t):
        cube.rotation = (t * 0.6, t * 1.2, 0.0)

    frames = loop.run(animate, n_frames=3)
    # draw-call accounting on the last frame:
    # cube + child + ground + pillars(1 call for 12 instances) = 4
    assert renderer.draw_calls == 4, renderer.draw_calls
    assert renderer.culled == 1, renderer.culled  # the far-away box
    assert renderer.triangles_drawn > 100, renderer.triangles_drawn
    print(f"render stats: draw_calls={renderer.draw_calls} "
          f"(instanced pillars count as 1), culled={renderer.culled}, "
          f"triangles={renderer.triangles_drawn}")

    # 7. the picture is not empty: the cube's front face (centre of the
    #    frame, slightly below middle) is red, and the three frames
    #    differ (the cube really rotates)
    px = frames[-1].getpixel((400, 380))
    assert px[0] > 100 and px[0] > px[1] and px[0] > px[2], px
    diff = sum(1 for a, b in zip(frames[0].getdata(), frames[-1].getdata())
               if a != b)
    assert diff > 1000, diff
    print(f"pixel (400,380): {px} (red cube face); "
          f"frames 0 vs 2 differ in {diff} pixels (rotation visible)")

    # --- save a 3-frame strip -------------------------------------------
    strip = Image.new("RGB", (800 * 3, 600), (0, 0, 0))
    for i, fr in enumerate(frames):
        strip.paste(fr, (800 * i, 0))
    strip.save("threejs-demo.png")
    print("saved threejs-demo.png (2400x600, 3 frames)")
    print("checks passed")


if __name__ == "__main__":
    main()
