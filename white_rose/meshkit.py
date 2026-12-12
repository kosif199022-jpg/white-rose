"""عدّة رياضيات ثلاثية الأبعاد ومشّات (three.meshkit).

إعادة تنفيذ أصلية بمكتبة بايثون القياسية فقط، مستوحاة من دراسة
جزئية (PARTIAL) لفصول مختارة من كتاب Dunn وParberry
«3D Math Primer for Graphics and Game Development» المنشور
لقراءة مجانية على gamemath.com (النص محمي بحقوق النشر؛
لم يُنسخ أي نص أو كود — قواعد بكلماتنا وكود أصلي، انظر
rules/three-3d-math.md في مجلد عمل الكتب). المعادلات نفسها
رياضيات عامة معروفة (ضرب نقطي/اتجاهي، كواترنيونات،
Möller–Trumbore 1997) أعيد اشتقاقها وكتابتها هنا.

الفرق عن القدرات القريبة (تحقّق 2026-12-12): ``rig_motion``
هيكل ثنائي الأبعاد بحلّ عكسي 2D، و``film.rigbridge`` عقد
تبادل عظام/فتحات ثنائي الأبعاد، و``film.threegate`` بوابات
مخرج فيلم (لا علاقة لها بالثلاثي الأبعاد رغم الاسم)؛ لا شيء
قبلها أعطى متجهات/مصفوفات/كواترنيونات ومشّات ثلاثية حقيقية.

اتفاقيات ثابتة (موثقة حتى لا تُخمَّن):
- فضاء أيمن اليد: +x يمين، +y أعلى، +z نحو المشاهد.
- الكاميرا تنظر نحو ‎-z‎ في فضائها (اتفاق OpenGL).
- المصفوفات 4×4 مخزنة صفوفًا (row-major) وتعمل على متجه
  عمودي: ‎p' = M · p‎. تركيب ‎A @ B‎ يطبّق B أولًا ثم A.
- إحداثيات NDC بعد القسمة على w في المجال [-1, 1]³.
- المشّ قاموس: {"vertices": [[x,y,z],...], "faces": [[i,j,k],...]}
  بوجوه مثلثة وفهارس تبدأ من صفر.

حد صريح: عدّة حسابية محلية صغيرة — لا محرك عرض، لا GPU،
لا فيزياء؛ التصيير الإثباتي سلكي (wireframe) بكتابة PNG يدوية.
"""

import math
import struct
import zlib

EPS = 1e-9


def _num(v, name="value"):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"{name} must be a number")
    v = float(v)
    if not math.isfinite(v):
        raise ValueError(f"{name} must be finite")
    return v


def _vec3(v, name="vector"):
    if isinstance(v, Vec3):
        return v
    try:
        items = list(v)
    except TypeError:
        raise ValueError(f"{name} must be a 3-sequence") from None
    if len(items) != 3:
        raise ValueError(f"{name} must have exactly 3 components")
    return Vec3(_num(items[0], name), _num(items[1], name),
                _num(items[2], name))


class Vec3:
    """متجه/نقطة ثلاثية؛ العمليات ترجع Vec3 جديدة (لا تعديل)."""

    __slots__ = ("x", "y", "z")

    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x, self.y, self.z = _num(x, "x"), _num(y, "y"), _num(z, "z")

    def __iter__(self):
        return iter((self.x, self.y, self.z))

    def __repr__(self):
        return f"Vec3({self.x!r}, {self.y!r}, {self.z!r})"

    def __eq__(self, other):
        return isinstance(other, Vec3) and tuple(self) == tuple(other)

    def __add__(self, o):
        o = _vec3(o)
        return Vec3(self.x + o.x, self.y + o.y, self.z + o.z)

    def __sub__(self, o):
        o = _vec3(o)
        return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)

    def __neg__(self):
        return Vec3(-self.x, -self.y, -self.z)

    def __mul__(self, s):
        s = _num(s, "scale")
        return Vec3(self.x * s, self.y * s, self.z * s)

    __rmul__ = __mul__

    def dot(self, o):
        o = _vec3(o)
        return self.x * o.x + self.y * o.y + self.z * o.z

    def cross(self, o):
        o = _vec3(o)
        return Vec3(self.y * o.z - self.z * o.y,
                    self.z * o.x - self.x * o.z,
                    self.x * o.y - self.y * o.x)

    def length(self):
        return math.sqrt(self.dot(self))

    def normalized(self):
        n = self.length()
        if n < EPS:
            raise ValueError("cannot normalize a near-zero vector")
        return self * (1.0 / n)

    def lerp(self, o, t):
        o = _vec3(o)
        t = _num(t, "t")
        return self + (o - self) * t

    def to_list(self):
        return [self.x, self.y, self.z]


class Mat4:
    """مصفوفة 4×4 صفوفًا؛ ‎(A @ B)‎ يطبّق B ثم A على متجه عمودي."""

    __slots__ = ("m",)

    def __init__(self, rows):
        rows = [list(r) for r in rows]
        if len(rows) != 4 or any(len(r) != 4 for r in rows):
            raise ValueError("Mat4 needs 4 rows of 4 numbers")
        self.m = tuple(tuple(_num(v, "matrix entry") for v in r)
                       for r in rows)

    @classmethod
    def identity(cls):
        return cls([[1, 0, 0, 0], [0, 1, 0, 0],
                    [0, 0, 1, 0], [0, 0, 0, 1]])

    @classmethod
    def translation(cls, t):
        t = _vec3(t, "translation")
        return cls([[1, 0, 0, t.x], [0, 1, 0, t.y],
                    [0, 0, 1, t.z], [0, 0, 0, 1]])

    @classmethod
    def scaling(cls, s):
        if isinstance(s, (int, float)):
            sx = sy = sz = _num(s, "scale")
        else:
            v = _vec3(s, "scale")
            sx, sy, sz = v.x, v.y, v.z
        return cls([[sx, 0, 0, 0], [0, sy, 0, 0],
                    [0, 0, sz, 0], [0, 0, 0, 1]])

    @classmethod
    def rotation_x(cls, angle_rad):
        c, s = math.cos(_num(angle_rad, "angle")), math.sin(angle_rad)
        return cls([[1, 0, 0, 0], [0, c, -s, 0],
                    [0, s, c, 0], [0, 0, 0, 1]])

    @classmethod
    def rotation_y(cls, angle_rad):
        c, s = math.cos(_num(angle_rad, "angle")), math.sin(angle_rad)
        return cls([[c, 0, s, 0], [0, 1, 0, 0],
                    [-s, 0, c, 0], [0, 0, 0, 1]])

    @classmethod
    def rotation_z(cls, angle_rad):
        c, s = math.cos(_num(angle_rad, "angle")), math.sin(angle_rad)
        return cls([[c, -s, 0, 0], [s, c, 0, 0],
                    [0, 0, 1, 0], [0, 0, 0, 1]])

    @classmethod
    def rotation_axis_angle(cls, axis, angle_rad):
        # صيغة Rodrigues مكتوبة كمصفوفة.
        n = _vec3(axis, "axis").normalized()
        a = _num(angle_rad, "angle")
        c, s, t = math.cos(a), math.sin(a), 1.0 - math.cos(a)
        x, y, z = n.x, n.y, n.z
        return cls([
            [t * x * x + c, t * x * y - s * z, t * x * z + s * y, 0],
            [t * x * y + s * z, t * y * y + c, t * y * z - s * x, 0],
            [t * x * z - s * y, t * y * z + s * x, t * z * z + c, 0],
            [0, 0, 0, 1]])

    @classmethod
    def look_at(cls, eye, target, up=(0.0, 1.0, 0.0)):
        """مصفوفة رؤية: تنقل العالم إلى فضاء كاميرا تنظر نحو -z."""
        eye, target = _vec3(eye, "eye"), _vec3(target, "target")
        forward = (target - eye).normalized()
        right = forward.cross(_vec3(up, "up")).normalized()
        true_up = right.cross(forward)
        return cls([
            [right.x, right.y, right.z, -right.dot(eye)],
            [true_up.x, true_up.y, true_up.z, -true_up.dot(eye)],
            [-forward.x, -forward.y, -forward.z, forward.dot(eye)],
            [0, 0, 0, 1]])

    @classmethod
    def perspective(cls, fov_y_rad, aspect, near, far):
        fov, aspect = _num(fov_y_rad, "fov"), _num(aspect, "aspect")
        near, far = _num(near, "near"), _num(far, "far")
        if not 0 < fov < math.pi:
            raise ValueError("fov must be in (0, pi)")
        if aspect <= 0 or near <= 0 or far <= near:
            raise ValueError("need aspect>0 and 0<near<far")
        f = 1.0 / math.tan(fov / 2.0)
        return cls([
            [f / aspect, 0, 0, 0],
            [0, f, 0, 0],
            [0, 0, (far + near) / (near - far),
             2 * far * near / (near - far)],
            [0, 0, -1, 0]])

    @classmethod
    def orthographic(cls, left, right, bottom, top, near, far):
        left, right = _num(left, "left"), _num(right, "right")
        bottom, top = _num(bottom, "bottom"), _num(top, "top")
        near, far = _num(near, "near"), _num(far, "far")
        if right == left or top == bottom or far == near:
            raise ValueError("degenerate orthographic frustum")
        return cls([
            [2 / (right - left), 0, 0, -(right + left) / (right - left)],
            [0, 2 / (top - bottom), 0, -(top + bottom) / (top - bottom)],
            [0, 0, -2 / (far - near), -(far + near) / (far - near)],
            [0, 0, 0, 1]])

    def __matmul__(self, other):
        if not isinstance(other, Mat4):
            raise ValueError("Mat4 @ expects Mat4")
        a, b = self.m, other.m
        return Mat4([[sum(a[i][k] * b[k][j] for k in range(4))
                      for j in range(4)] for i in range(4)])

    def transpose(self):
        return Mat4([[self.m[j][i] for j in range(4)] for i in range(4)])

    def determinant(self):
        m = self.m

        def det3(a):
            return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
                    - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
                    + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))

        total = 0.0
        for j in range(4):
            minor = [[m[i][k] for k in range(4) if k != j]
                     for i in range(1, 4)]
            total += ((-1) ** j) * m[0][j] * det3(minor)
        return total

    def inverse(self):
        # حذف غاوس-جوردان بمحور جزئي؛ يرفض المصفوفة الشاذة.
        n = 4
        aug = [list(self.m[i]) + [1.0 if i == j else 0.0
                                  for j in range(n)] for i in range(n)]
        for col in range(n):
            pivot = max(range(col, n), key=lambda r: abs(aug[r][col]))
            if abs(aug[pivot][col]) < 1e-12:
                raise ValueError("matrix is singular")
            aug[col], aug[pivot] = aug[pivot], aug[col]
            d = aug[col][col]
            aug[col] = [v / d for v in aug[col]]
            for r in range(n):
                if r != col and aug[r][col] != 0.0:
                    f = aug[r][col]
                    aug[r] = [v - f * p for v, p in zip(aug[r], aug[col])]
        return Mat4([row[n:] for row in aug])

    def transform_point(self, p):
        """نقطة (w=1) مع قسمة منظور عند الحاجة."""
        p = _vec3(p, "point")
        m = self.m
        x = m[0][0] * p.x + m[0][1] * p.y + m[0][2] * p.z + m[0][3]
        y = m[1][0] * p.x + m[1][1] * p.y + m[1][2] * p.z + m[1][3]
        z = m[2][0] * p.x + m[2][1] * p.y + m[2][2] * p.z + m[2][3]
        w = m[3][0] * p.x + m[3][1] * p.y + m[3][2] * p.z + m[3][3]
        if abs(w) < EPS:
            raise ValueError("point maps to w=0 (at infinity)")
        return Vec3(x / w, y / w, z / w)

    def transform_direction(self, v):
        """اتجاه (w=0): لا إزاحة ولا قسمة."""
        v = _vec3(v, "direction")
        m = self.m
        return Vec3(m[0][0] * v.x + m[0][1] * v.y + m[0][2] * v.z,
                    m[1][0] * v.x + m[1][1] * v.y + m[1][2] * v.z,
                    m[2][0] * v.x + m[2][1] * v.y + m[2][2] * v.z)

    def to_list(self):
        return [list(r) for r in self.m]


class Quaternion:
    """كواترنيون (w, x, y, z) لدوران بلا قفل محاور (gimbal lock)."""

    __slots__ = ("w", "x", "y", "z")

    def __init__(self, w=1.0, x=0.0, y=0.0, z=0.0):
        self.w, self.x = _num(w, "w"), _num(x, "x")
        self.y, self.z = _num(y, "y"), _num(z, "z")

    @classmethod
    def from_axis_angle(cls, axis, angle_rad):
        n = _vec3(axis, "axis").normalized()
        half = _num(angle_rad, "angle") / 2.0
        s = math.sin(half)
        return cls(math.cos(half), n.x * s, n.y * s, n.z * s)

    def __mul__(self, o):
        if not isinstance(o, Quaternion):
            raise ValueError("Quaternion * expects Quaternion")
        return Quaternion(
            self.w * o.w - self.x * o.x - self.y * o.y - self.z * o.z,
            self.w * o.x + self.x * o.w + self.y * o.z - self.z * o.y,
            self.w * o.y - self.x * o.z + self.y * o.w + self.z * o.x,
            self.w * o.z + self.x * o.y - self.y * o.x + self.z * o.w)

    def conjugate(self):
        return Quaternion(self.w, -self.x, -self.y, -self.z)

    def norm(self):
        return math.sqrt(self.w ** 2 + self.x ** 2
                         + self.y ** 2 + self.z ** 2)

    def normalized(self):
        n = self.norm()
        if n < EPS:
            raise ValueError("cannot normalize a near-zero quaternion")
        return Quaternion(self.w / n, self.x / n, self.y / n, self.z / n)

    def inverse(self):
        n2 = self.norm() ** 2
        if n2 < EPS:
            raise ValueError("cannot invert a near-zero quaternion")
        c = self.conjugate()
        return Quaternion(c.w / n2, c.x / n2, c.y / n2, c.z / n2)

    def rotate(self, v):
        v = _vec3(v)
        q = self.normalized()
        u = Vec3(q.x, q.y, q.z)
        # v' = v + 2w(u×v) + 2u×(u×v)
        return v + u.cross(v) * (2 * q.w) + u.cross(u.cross(v)) * 2

    def to_mat4(self):
        q = self.normalized()
        w, x, y, z = q.w, q.x, q.y, q.z
        return Mat4([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w),
             2 * (x * z + y * w), 0],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z),
             2 * (y * z - x * w), 0],
            [2 * (x * z - y * w), 2 * (y * z + x * w),
             1 - 2 * (x * x + y * y), 0],
            [0, 0, 0, 1]])

    def slerp(self, o, t):
        """استيفاء كروي بأقصر قوس؛ q و‎-q‎ نفس الدوران."""
        if not isinstance(o, Quaternion):
            raise ValueError("slerp expects Quaternion")
        t = _num(t, "t")
        a, b = self.normalized(), o.normalized()
        dot = a.w * b.w + a.x * b.x + a.y * b.y + a.z * b.z
        if dot < 0:
            b = Quaternion(-b.w, -b.x, -b.y, -b.z)
            dot = -dot
        if dot > 0.9995:  # قريبان: استيفاء خطي مُطبَّع يكفي
            return Quaternion(
                a.w + t * (b.w - a.w), a.x + t * (b.x - a.x),
                a.y + t * (b.y - a.y), a.z + t * (b.z - a.z)).normalized()
        theta = math.acos(min(1.0, dot))
        s = math.sin(theta)
        wa, wb = math.sin((1 - t) * theta) / s, math.sin(t * theta) / s
        return Quaternion(wa * a.w + wb * b.w, wa * a.x + wb * b.x,
                          wa * a.y + wb * b.y, wa * a.z + wb * b.z)

    def to_list(self):
        return [self.w, self.x, self.y, self.z]


def project_point(point, mvp, width, height):
    """نقطة عالم → {ndc, screen:[x,y], depth, visible}."""
    width, height = _num(width, "width"), _num(height, "height")
    if width <= 0 or height <= 0:
        raise ValueError("width/height must be positive")
    ndc = mvp.transform_point(point)
    return {"ndc": ndc.to_list(),
            "screen": [(ndc.x + 1) / 2 * width,
                       (1 - ndc.y) / 2 * height],
            "depth": ndc.z,
            "visible": all(-1 <= c <= 1 for c in ndc)}


# ---------------------------------------------------------------- meshes

def _validate_mesh(mesh):
    if not isinstance(mesh, dict):
        raise ValueError("mesh must be a dict {vertices, faces}")
    verts = [_vec3(v, "vertex") for v in mesh.get("vertices", [])]
    if not verts:
        raise ValueError("mesh needs at least one vertex")
    faces = []
    for f in mesh.get("faces", []):
        idx = list(f)
        if len(idx) != 3:
            raise ValueError("faces must be triangles (3 indices)")
        for i in idx:
            if isinstance(i, bool) or not isinstance(i, int):
                raise ValueError("face indices must be ints")
            if not 0 <= i < len(verts):
                raise ValueError("face index out of range")
        if len(set(idx)) != 3:
            raise ValueError("degenerate face (repeated index)")
        faces.append(idx)
    return verts, faces


def _mesh_dict(verts, faces):
    return {"vertices": [v.to_list() for v in verts],
            "faces": [list(f) for f in faces]}


def mesh_transform(mesh, matrix):
    if not isinstance(matrix, Mat4):
        raise ValueError("matrix must be a Mat4")
    verts, faces = _validate_mesh(mesh)
    return _mesh_dict([matrix.transform_point(v) for v in verts], faces)


def face_normals(mesh):
    verts, faces = _validate_mesh(mesh)
    out = []
    for a, b, c in faces:
        n = (verts[b] - verts[a]).cross(verts[c] - verts[a])
        out.append(n.normalized().to_list() if n.length() > EPS
                   else [0.0, 0.0, 0.0])
    return out


def vertex_normals(mesh):
    """متوسط مرجّح بمساحة الوجوه المجاورة ثم تطبيع."""
    verts, faces = _validate_mesh(mesh)
    acc = [Vec3() for _ in verts]
    for a, b, c in faces:
        n = (verts[b] - verts[a]).cross(verts[c] - verts[a])
        for i in (a, b, c):
            acc[i] = acc[i] + n
    return [n.normalized().to_list() if n.length() > EPS
            else [0.0, 0.0, 0.0] for n in acc]


def bounding_box(mesh):
    verts, _ = _validate_mesh(mesh)
    lo = [min(v.x for v in verts), min(v.y for v in verts),
          min(v.z for v in verts)]
    hi = [max(v.x for v in verts), max(v.y for v in verts),
          max(v.z for v in verts)]
    return {"min": lo, "max": hi,
            "center": [(a + b) / 2 for a, b in zip(lo, hi)],
            "size": [b - a for a, b in zip(lo, hi)]}


def bounding_sphere(mesh):
    """مركز صندوق الإحاطة ونصف قطر يغطي كل الرؤوس (محافظ)."""
    verts, _ = _validate_mesh(mesh)
    center = _vec3(bounding_box(mesh)["center"])
    radius = max((v - center).length() for v in verts)
    return {"center": center.to_list(), "radius": radius}


def subdivide(mesh, levels=1, project_radius=None):
    """تقسيم منتصف الحافة: كل مثلث → 4، مع مشاركة المنتصفات."""
    verts, faces = _validate_mesh(mesh)
    if isinstance(levels, bool) or not isinstance(levels, int) \
            or not 0 <= levels <= 6:
        raise ValueError("levels must be an int in [0, 6]")
    radius = None if project_radius is None else _num(
        project_radius, "project_radius")
    for _ in range(levels):
        cache = {}

        def midpoint(i, j):
            key = (min(i, j), max(i, j))
            if key not in cache:
                m = (verts[i] + verts[j]) * 0.5
                if radius is not None:
                    m = m.normalized() * radius
                cache[key] = len(verts)
                verts.append(m)
            return cache[key]

        new_faces = []
        for a, b, c in faces:
            ab, bc, ca = midpoint(a, b), midpoint(b, c), midpoint(c, a)
            new_faces += [[a, ab, ca], [ab, b, bc],
                          [ca, bc, c], [ab, bc, ca]]
        faces = new_faces
    return _mesh_dict(verts, faces)


def cube_mesh(size=2.0):
    h = _num(size, "size") / 2.0
    if h <= 0:
        raise ValueError("size must be positive")
    v = [[-h, -h, -h], [h, -h, -h], [h, h, -h], [-h, h, -h],
         [-h, -h, h], [h, -h, h], [h, h, h], [-h, h, h]]
    f = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7],
         [0, 1, 5], [0, 5, 4], [2, 3, 7], [2, 7, 6],
         [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]]
    return {"vertices": v, "faces": f}


def icosahedron_mesh(radius=1.0):
    r = _num(radius, "radius")
    if r <= 0:
        raise ValueError("radius must be positive")
    t = (1.0 + math.sqrt(5.0)) / 2.0
    raw = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0),
           (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
           (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    verts = [(_vec3(p).normalized() * r).to_list() for p in raw]
    faces = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
             [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
             [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
             [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
    return {"vertices": verts, "faces": faces}


def icosphere_mesh(radius=1.0, levels=1):
    return subdivide(icosahedron_mesh(radius), levels,
                     project_radius=_num(radius, "radius"))


def obj_export(mesh, name="meshkit"):
    verts, faces = _validate_mesh(mesh)
    lines = [f"# white-rose meshkit: {name}", f"o {name}"]
    lines += [f"v {v.x:.6f} {v.y:.6f} {v.z:.6f}" for v in verts]
    lines += [f"f {a + 1} {b + 1} {c + 1}" for a, b, c in faces]
    return "\n".join(lines) + "\n"


def obj_import(text):
    """قراءة OBJ: رؤوس v ووجوه f (تدعم a/b/c وسالب ومضلعات)."""
    if not isinstance(text, str):
        raise ValueError("obj_import expects text")
    verts, faces = [], []
    for raw in text.splitlines():
        parts = raw.split()
        if not parts:
            continue
        if parts[0] == "v" and len(parts) >= 4:
            verts.append([_num(float(parts[1]), "v"),
                          _num(float(parts[2]), "v"),
                          _num(float(parts[3]), "v")])
        elif parts[0] == "f" and len(parts) >= 4:
            idx = []
            for tok in parts[1:]:
                n = int(tok.split("/")[0])
                idx.append(n - 1 if n > 0 else len(verts) + n)
            for k in range(1, len(idx) - 1):  # مروحة للمضلع
                faces.append([idx[0], idx[k], idx[k + 1]])
    mesh = {"vertices": verts, "faces": faces}
    _validate_mesh(mesh)
    return mesh


# ------------------------------------------------------------------- rays

def ray_triangle(origin, direction, a, b, c, cull_backface=False):
    """Möller–Trumbore: يرجع {t, u, v, point} أو None."""
    o, d = _vec3(origin, "origin"), _vec3(direction, "direction")
    a, b, c = _vec3(a, "a"), _vec3(b, "b"), _vec3(c, "c")
    e1, e2 = b - a, c - a
    p = d.cross(e2)
    det = e1.dot(p)
    if cull_backface:
        if det < EPS:
            return None
    elif abs(det) < EPS:
        return None
    inv = 1.0 / det
    tv = o - a
    u = tv.dot(p) * inv
    if u < -EPS or u > 1 + EPS:
        return None
    q = tv.cross(e1)
    v = d.dot(q) * inv
    if v < -EPS or u + v > 1 + EPS:
        return None
    t = e2.dot(q) * inv
    if t < EPS:
        return None
    return {"t": t, "u": u, "v": v, "point": (o + d * t).to_list()}


def ray_mesh(origin, direction, mesh):
    """أقرب تقاطع شعاع مع مشّ، أو None."""
    verts, faces = _validate_mesh(mesh)
    best = None
    for fi, (a, b, c) in enumerate(faces):
        hit = ray_triangle(origin, direction,
                           verts[a], verts[b], verts[c])
        if hit and (best is None or hit["t"] < best["t"]):
            best = {**hit, "face": fi}
    return best


# -------------------------------------------------------------- rig / skin

def two_bone_ik(root, target, length1, length2, pole=(0.0, 0.0, 1.0)):
    """حلّ عكسي لعظمتين بقانون جيب التمام؛ الهدف يُقصّ للمدى.

    يرجع {root, joint, end, reached, distance}. اتجاه الانحناء
    نحو pole. هذا 3D حقيقي، بخلاف rig_motion الثنائي الأبعاد.
    """
    root, target = _vec3(root, "root"), _vec3(target, "target")
    l1, l2 = _num(length1, "length1"), _num(length2, "length2")
    if l1 <= 0 or l2 <= 0:
        raise ValueError("bone lengths must be positive")
    to = target - root
    dist = to.length()
    if dist < EPS:
        raise ValueError("target coincides with root")
    reach = min(dist, l1 + l2 - EPS)
    reach = max(reach, abs(l1 - l2) + EPS)
    direction = to * (1.0 / dist)
    # مسافة المفصل على محور الهدف من قانون جيب التمام
    x = (l1 * l1 - l2 * l2 + reach * reach) / (2 * reach)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    pole_v = _vec3(pole, "pole")
    bend = pole_v - direction * pole_v.dot(direction)
    if bend.length() < EPS:  # pole موازٍ: اختر أي عمودي ثابت
        seed = Vec3(0, 1, 0) if abs(direction.y) < 0.9 else Vec3(1, 0, 0)
        bend = seed - direction * seed.dot(direction)
    bend = bend.normalized()
    joint = root + direction * x + bend * h
    end = root + direction * reach
    return {"root": root.to_list(), "joint": joint.to_list(),
            "end": end.to_list(), "reached": dist <= l1 + l2,
            "distance": dist}


def linear_blend_skin(vertices, weights, bone_matrices):
    """مزج خطي: كل رأس مجموع مرجّح لتحويلات العظام.

    weights: لكل رأس قائمة [bone_index, weight]؛ تُطبَّع الأوزان.
    """
    verts = [_vec3(v, "vertex") for v in vertices]
    if len(weights) != len(verts):
        raise ValueError("weights must match vertices count")
    out = []
    for v, ws in zip(verts, weights):
        total = sum(_num(w, "weight") for _, w in ws)
        if total <= EPS:
            raise ValueError("weights must sum to a positive value")
        acc = Vec3()
        for bone, w in ws:
            if not 0 <= bone < len(bone_matrices):
                raise ValueError("bone index out of range")
            acc = acc + bone_matrices[bone].transform_point(v) * (w / total)
        out.append(acc.to_list())
    return out


# ------------------------------------------------------------ proof render

def _png_bytes(width, height, rows_rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows_rgb)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height,
                                         8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def render_wireframe_png(mesh, width=640, height=640, mvp=None):
    """تصيير سلكي إثباتي: إسقاط منظور وخطوط Bresenham، PNG يدوي."""
    verts, faces = _validate_mesh(mesh)
    if mvp is None:
        view = Mat4.look_at((2.6, 1.8, 3.4), (0, 0, 0))
        proj = Mat4.perspective(math.radians(42), width / height,
                                0.1, 100.0)
        mvp = proj @ view
    pts = []
    for v in verts:
        p = project_point(v, mvp, width, height)
        pts.append(p["screen"])
    pixels = [[(18, 20, 28)] * width for _ in range(height)]

    def plot(x, y, shade):
        if 0 <= x < width and 0 <= y < height:
            pixels[y][x] = (shade, shade, min(255, shade + 40))

    def line(p, q, shade):
        x0, y0, x1, y1 = int(p[0]), int(p[1]), int(q[0]), int(q[1])
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            plot(x0, y0, shade)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    normals = face_normals(mesh)
    light = Vec3(0.4, 0.7, 0.6).normalized()
    edges = set()
    for fi, (a, b, c) in enumerate(faces):
        shade = int(70 + 170 * max(0.0, _vec3(normals[fi]).dot(light)))
        for i, j in ((a, b), (b, c), (c, a)):
            key = (min(i, j), max(i, j))
            if key not in edges:
                edges.add(key)
                line(pts[i], pts[j], shade)
    rows = [b"".join(bytes(px) for px in row) for row in pixels]
    return _png_bytes(width, height, rows)


def mesh_summary(mesh):
    verts, faces = _validate_mesh(mesh)
    return {"vertices": len(verts), "faces": len(faces),
            "bounding_box": bounding_box(mesh),
            "bounding_sphere": bounding_sphere(mesh)}


def meshkit_demo():
    """إثبات صغير حتمي: كرة مقسّمة + شعاع + IK + جلد."""
    sphere = icosphere_mesh(1.0, levels=2)
    hit = ray_mesh((0, 0, 4), (0, 0, -1), sphere)
    ik = two_bone_ik((0, 0, 0), (1.2, 0.6, 0), 1.0, 1.0,
                     pole=(0, 0, 1))
    skinned = linear_blend_skin(
        [[1, 0, 0]], [[[0, 0.5], [1, 0.5]]],
        [Mat4.identity(), Mat4.rotation_z(math.pi / 2)])
    return {"summary": mesh_summary(sphere), "ray_hit": hit,
            "ik": ik, "skinned_vertex": skinned[0]}


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("meshkit needs a dict payload")
    if payload.get("demo", True) and not payload.get("mesh"):
        return {"capability": "three.meshkit", "demo": meshkit_demo()}
    mesh = payload["mesh"]
    result = {"capability": "three.meshkit",
              "vertices": len(mesh["vertices"]), "faces": len(mesh["faces"]),
              "bounds": bounding_box(mesh), "sphere": bounding_sphere(mesh)}
    if payload.get("subdivide"):
        sub = subdivide(mesh, levels=int(payload["subdivide"]))
        result["subdivided"] = {"vertices": len(sub["vertices"]),
                                "faces": len(sub["faces"])}
    if payload.get("obj"):
        result["obj"] = obj_export(mesh)
    return result


HANDLERS = {"three.meshkit": _handler}
INFO = {"three.meshkit": (
    "عدّة رياضيات ومشّات ثلاثية الأبعاد محلية بمكتبة قياسية فقط: متجهات ومصفوفات 4×4 وكواترنيونات مع slerp، إسقاط منظور وعمودي وكاميرا look_at، تحويل مشّات ونواظم وحدود إحاطة وتقسيم منتصف وكرة icosphere، استيراد/تصدير OBJ، تقاطع شعاع-مثلث، حلّ عكسي لعظمتين ثلاثي الأبعاد ومزج جلد خطي، وتصيير سلكي PNG إثباتي",
    "mesh{vertices,faces}?, subdivide?, obj?, demo?")}
