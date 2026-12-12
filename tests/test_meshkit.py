"""اختبارات three.meshkit — عدّة 3D أصلية بمكتبة قياسية فقط."""
import math
import unittest

from white_rose import meshkit as mk


class VecMatTest(unittest.TestCase):
    def test_vec_ops(self):
        a, b = mk.Vec3(1, 2, 3), mk.Vec3(4, -5, 6)
        self.assertEqual(a.dot(b), 12)
        self.assertEqual(a.cross(mk.Vec3(0, 1, 0)).to_list(),
                         [-3.0, 0.0, 1.0])
        self.assertAlmostEqual(mk.Vec3(3, 4, 0).length(), 5)
        with self.assertRaises(ValueError):
            mk.Vec3(0, 0, 0).normalized()

    def test_rotation_and_compose_order(self):
        rz = mk.Mat4.rotation_z(math.pi / 2)
        p = rz.transform_point((1, 0, 0))
        self.assertAlmostEqual(p.x, 0, places=9)
        self.assertAlmostEqual(p.y, 1, places=9)
        # (T @ R) يدوّر أولًا ثم ينقل
        m = mk.Mat4.translation((10, 0, 0)) @ rz
        p = m.transform_point((1, 0, 0))
        self.assertAlmostEqual(p.x, 10, places=9)
        self.assertAlmostEqual(p.y, 1, places=9)
        # الاتجاه لا يتأثر بالإزاحة
        d = mk.Mat4.translation((5, 5, 5)).transform_direction((1, 0, 0))
        self.assertEqual(d.to_list(), [1.0, 0.0, 0.0])

    def test_inverse_and_determinant(self):
        m = (mk.Mat4.translation((1, 2, 3))
             @ mk.Mat4.rotation_y(0.7) @ mk.Mat4.scaling((2, 1, 3)))
        ident = m @ m.inverse()
        for i in range(4):
            for j in range(4):
                self.assertAlmostEqual(ident.m[i][j],
                                       1.0 if i == j else 0.0, places=9)
        self.assertAlmostEqual(m.determinant(), 6.0, places=9)
        with self.assertRaises(ValueError):
            mk.Mat4.scaling((1, 0, 1)).inverse()

    def test_axis_angle_matches_quaternion(self):
        axis, ang = (1, 2, 3), 1.1
        pm = mk.Mat4.rotation_axis_angle(axis, ang).transform_point((0, 1, 0))
        pq = mk.Quaternion.from_axis_angle(axis, ang).rotate((0, 1, 0))
        for a, b in zip(pm, pq):
            self.assertAlmostEqual(a, b, places=9)

    def test_projection(self):
        proj = mk.Mat4.perspective(math.radians(90), 1.0, 1.0, 11.0)
        near = proj.transform_point((0, 0, -1))
        far = proj.transform_point((0, 0, -11))
        self.assertAlmostEqual(near.z, -1, places=9)
        self.assertAlmostEqual(far.z, 1, places=9)
        ortho = mk.Mat4.orthographic(-2, 2, -1, 1, 0.1, 10)
        p = ortho.transform_point((2, 1, -0.1))
        self.assertAlmostEqual(p.x, 1, places=9)
        self.assertAlmostEqual(p.y, 1, places=9)
        self.assertAlmostEqual(p.z, -1, places=9)
        view = mk.Mat4.look_at((0, 0, 5), (0, 0, 0))
        self.assertEqual(view.transform_point((0, 0, 0)).to_list(),
                         [0.0, 0.0, -5.0])


class QuaternionTest(unittest.TestCase):
    def test_slerp_halfway_and_short_arc(self):
        q0 = mk.Quaternion()
        q1 = mk.Quaternion.from_axis_angle((0, 0, 1), math.pi)
        mid = q0.slerp(q1, 0.5).rotate((1, 0, 0))
        self.assertAlmostEqual(mid.x, 0, places=9)
        self.assertAlmostEqual(mid.y, 1, places=9)
        neg = mk.Quaternion(-q1.w, -q1.x, -q1.y, -q1.z)
        self.assertAlmostEqual(q0.slerp(neg, 1.0).rotate((1, 0, 0)).x,
                               -1, places=9)

    def test_inverse_undoes_rotation(self):
        q = mk.Quaternion.from_axis_angle((0.3, -1, 2), 2.0)
        v = q.inverse().rotate(q.rotate((1, 2, 3)))
        for a, b in zip(v, (1, 2, 3)):
            self.assertAlmostEqual(a, b, places=9)


class MeshTest(unittest.TestCase):
    def test_cube_normals_and_bounds(self):
        cube = mk.cube_mesh(2.0)
        self.assertEqual(len(cube["faces"]), 12)
        for n in mk.face_normals(cube):
            self.assertAlmostEqual(math.sqrt(sum(c * c for c in n)), 1)
        bb = mk.bounding_box(cube)
        self.assertEqual(bb["min"], [-1.0, -1.0, -1.0])
        self.assertAlmostEqual(mk.bounding_sphere(cube)["radius"],
                               math.sqrt(3))

    def test_subdivide_and_icosphere(self):
        s1 = mk.icosphere_mesh(1.0, levels=1)
        self.assertEqual(len(s1["faces"]), 80)
        for v in s1["vertices"]:
            self.assertAlmostEqual(math.sqrt(sum(c * c for c in v)), 1,
                                   places=9)
        s2 = mk.subdivide(s1, 1, project_radius=1.0)
        self.assertEqual(len(s2["faces"]), 320)

    def test_obj_roundtrip_and_polygon(self):
        cube = mk.cube_mesh(2.0)
        back = mk.obj_import(mk.obj_export(cube))
        self.assertEqual(back["faces"], cube["faces"])
        self.assertEqual(back["vertices"], cube["vertices"])
        quad = mk.obj_import("v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 0\n"
                             "f 1/1 2/2 3/3 4/4\n")
        self.assertEqual(len(quad["faces"]), 2)

    def test_ray_triangle_and_mesh(self):
        hit = mk.ray_triangle((0.25, 0.25, 1), (0, 0, -1),
                              (0, 0, 0), (1, 0, 0), (0, 1, 0))
        self.assertAlmostEqual(hit["t"], 1.0)
        self.assertAlmostEqual(hit["u"] + hit["v"], 0.5)
        self.assertIsNone(mk.ray_triangle((2, 2, 1), (0, 0, -1),
                                          (0, 0, 0), (1, 0, 0), (0, 1, 0)))
        sphere_hit = mk.ray_mesh((0, 0, 4), (0, 0, -1),
                                 mk.icosphere_mesh(1.0, 2))
        self.assertAlmostEqual(sphere_hit["t"], 3.0, delta=0.05)

    def test_invalid_mesh_rejected(self):
        with self.assertRaises(ValueError):
            mk.face_normals({"vertices": [[0, 0, 0]], "faces": [[0, 0, 0]]})
        with self.assertRaises(ValueError):
            mk.mesh_transform(mk.cube_mesh(), "not-a-matrix")


class RigSkinTest(unittest.TestCase):
    def test_two_bone_ik_reaches_and_clamps(self):
        r = mk.two_bone_ik((0, 0, 0), (1.2, 0.6, 0), 1.0, 1.0,
                           pole=(0, 0, 1))
        self.assertTrue(r["reached"])
        joint, end = mk.Vec3(*r["joint"]), mk.Vec3(*r["end"])
        self.assertAlmostEqual(joint.length(), 1.0, places=9)
        self.assertAlmostEqual((end - joint).length(), 1.0, places=9)
        self.assertGreater(joint.z, 0)  # ينحني نحو pole
        far = mk.two_bone_ik((0, 0, 0), (10, 0, 0), 1.0, 1.0)
        self.assertFalse(far["reached"])
        self.assertAlmostEqual(mk.Vec3(*far["end"]).length(), 2.0,
                               delta=1e-6)

    def test_linear_blend_skin(self):
        out = mk.linear_blend_skin(
            [[1, 0, 0]], [[[0, 1], [1, 1]]],
            [mk.Mat4.identity(), mk.Mat4.rotation_z(math.pi / 2)])
        self.assertAlmostEqual(out[0][0], 0.5, places=9)
        self.assertAlmostEqual(out[0][1], 0.5, places=9)


class ProofTest(unittest.TestCase):
    def test_wireframe_png_and_demo(self):
        png = mk.render_wireframe_png(mk.icosphere_mesh(1.0, 2),
                                      320, 320)
        self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertGreater(len(png), 1000)
        demo = mk.meshkit_demo()
        self.assertEqual(demo["summary"]["faces"], 320)
        self.assertIsNotNone(demo["ray_hit"])


if __name__ == "__main__":
    unittest.main()
