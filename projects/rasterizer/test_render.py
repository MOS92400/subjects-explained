import math
import os
import tempfile
import unittest
import zlib
from geometry import *
from render import *


class Vectors(unittest.TestCase):
    def test_the_basics(self):
        self.assertEqual(add((1, 2, 3), (4, 5, 6)), (5, 7, 9))
        self.assertEqual(sub((4, 5, 6), (1, 2, 3)), (3, 3, 3))
        self.assertEqual(dot((1, 0, 0), (0, 1, 0)), 0)
        self.assertEqual(cross((1, 0, 0), (0, 1, 0)), (0, 0, 1))
        self.assertAlmostEqual(length((3, 4, 0)), 5)

    def test_a_normalised_vector_has_length_one(self):
        self.assertAlmostEqual(length(normalise((3, 4, 12))), 1)

    def test_a_vector_of_nothing_has_no_direction(self):
        with self.assertRaises(ValueError):
            normalise((0, 0, 0))

    def test_the_cross_product_is_square_to_both(self):
        a, b = (1, 2, 3), (4, 1, 0)
        n = cross(a, b)
        self.assertAlmostEqual(dot(n, a), 0)
        self.assertAlmostEqual(dot(n, b), 0)


class Matrices(unittest.TestCase):
    def test_the_identity_changes_nothing(self):
        self.assertEqual(apply(identity(), (3, -2, 7)), (3, -2, 7))

    def test_moving_then_moving_back(self):
        there = translation(2, 3, 4)
        back = translation(-2, -3, -4)
        point = apply(multiply(back, there), (1, 1, 1))
        for got, want in zip(point, (1, 1, 1)):
            self.assertAlmostEqual(got, want)

    def test_a_full_turn_comes_back_to_the_start(self):
        point = apply(rotation_y(2 * math.pi), (1, 2, 3))
        for got, want in zip(point, (1, 2, 3)):
            self.assertAlmostEqual(got, want)

    def test_a_quarter_turn_moves_x_onto_z(self):
        x, y, z = apply(rotation_y(math.pi / 2), (1, 0, 0))
        self.assertAlmostEqual(x, 0)
        self.assertAlmostEqual(z, -1)

    def test_rotation_keeps_lengths(self):
        for turn in (rotation_x(0.7), rotation_y(-1.3)):
            self.assertAlmostEqual(length(apply(turn, (1, 2, 2))), 3)

    def test_the_order_of_matrices_matters(self):
        a = multiply(translation(1, 0, 0), scaling(2))
        b = multiply(scaling(2), translation(1, 0, 0))
        self.assertNotEqual(apply(a, (1, 0, 0)), apply(b, (1, 0, 0)))


class Camera(unittest.TestCase):
    def test_the_camera_puts_itself_at_the_origin(self):
        view = look_at((0, 0, 5), (0, 0, 0))
        for got, want in zip(apply(view, (0, 0, 5)), (0, 0, 0)):
            self.assertAlmostEqual(got, want)

    def test_what_the_camera_looks_at_lands_in_the_middle(self):
        view = look_at((2, 3, 6), (0, 1, 0))
        x, y, _ = apply(view, (0, 1, 0))
        self.assertAlmostEqual(x, 0)
        self.assertAlmostEqual(y, 0)

    def test_far_things_come_out_smaller(self):
        lens = perspective(60, 1.5, 0.1, 100)
        near = apply(lens, (1, 0, -2))
        far = apply(lens, (1, 0, -8))
        self.assertLess(abs(far[0]), abs(near[0]))

    def test_impossible_lenses_are_refused(self):
        with self.assertRaises(ValueError):
            perspective(0, 1, 0.1, 10)
        with self.assertRaises(ValueError):
            perspective(60, 1, 5, 1)

    def test_the_screen_corners(self):
        self.assertEqual(to_screen((-1, 1, 0), 100, 80)[:2], (0.0, 0.0))
        self.assertEqual(to_screen((1, -1, 0), 100, 80)[:2], (100.0, 80.0))
        self.assertEqual(to_screen((0, 0, 0), 100, 80)[:2], (50.0, 40.0))


class Shapes(unittest.TestCase):
    def outward(self, mesh, centre=(0, 0, 0)):
        """Counts faces whose front side points at the inside of the shape."""
        wrong = 0
        for face in mesh.faces:
            p = [mesh.points[i] for i in face]
            n = cross(sub(p[1], p[0]), sub(p[2], p[0]))
            if length(n) < 1e-12:
                continue
            middle = sub(scale(add(add(p[0], p[1]), p[2]), 1 / 3), centre)
            if dot(n, middle) < 0:
                wrong += 1
        return wrong

    def test_every_face_of_the_cube_points_outward(self):
        self.assertEqual(self.outward(cube(2)), 0)

    def test_every_face_of_the_sphere_points_outward(self):
        # This is the test that caught the first version: the sphere was built
        # inside out, so it was lit as if the light were behind the surface.
        self.assertEqual(self.outward(sphere(1, 8, 12)), 0)

    def test_the_sphere_points_are_all_on_the_sphere(self):
        for p in sphere(2.5, 6, 8).points:
            self.assertAlmostEqual(length(p), 2.5, places=6)

    def test_the_shapes_have_the_faces_they_should(self):
        self.assertEqual(len(cube().faces), 12)        # two triangles a side
        self.assertEqual(len(sphere(1, 5, 7).faces), 70)
        self.assertEqual(len(ground().faces), 2)


class Pixels(unittest.TestCase):
    def test_a_new_image_is_the_background_colour(self):
        image = Image(4, 3, (10, 20, 30))
        self.assertEqual(image.get(0, 0), (10, 20, 30))
        self.assertEqual(image.get(3, 2), (10, 20, 30))

    def test_drawing_outside_the_image_is_ignored(self):
        image = Image(4, 3)
        self.assertFalse(image.set(-1, 0, (255, 0, 0)))
        self.assertFalse(image.set(0, 99, (255, 0, 0)))
        self.assertTrue(image.set(1, 1, (255, 0, 0)))

    def test_the_nearer_surface_wins_whichever_is_drawn_first(self):
        image = Image(3, 3)
        image.set(1, 1, (255, 0, 0), z=0.5)
        image.set(1, 1, (0, 255, 0), z=0.9)       # farther away: refused
        self.assertEqual(image.get(1, 1), (255, 0, 0))
        image.set(1, 1, (0, 0, 255), z=0.1)       # nearer: painted
        self.assertEqual(image.get(1, 1), (0, 0, 255))

    def test_a_line_reaches_both_of_its_ends(self):
        image = Image(20, 20)
        image.line(2, 2, 17, 11, (255, 255, 255))
        self.assertEqual(image.get(2, 2), (255, 255, 255))
        self.assertEqual(image.get(17, 11), (255, 255, 255))

    def test_a_triangle_fills_about_its_own_area(self):
        image = Image(60, 60)
        painted = image.triangle((5, 5, 0.5), (45, 5, 0.5), (5, 45, 0.5), (255, 255, 255))
        self.assertAlmostEqual(painted, 40 * 40 / 2, delta=100)

    def test_a_triangle_seen_edge_on_paints_nothing(self):
        image = Image(20, 20)
        self.assertEqual(image.triangle((1, 1, 0), (5, 5, 0), (9, 9, 0), (255, 0, 0)), 0)

    def test_a_point_outside_is_not_painted(self):
        image = Image(40, 40)
        image.triangle((2, 2, 0.5), (12, 2, 0.5), (2, 12, 0.5), (255, 255, 255))
        self.assertEqual(image.get(30, 30), (16, 14, 28))

    def test_shading_stays_between_black_and_white(self):
        self.assertEqual(shade((100, 100, 100), 0), (0, 0, 0))
        self.assertEqual(shade((100, 100, 100), 10), (255, 255, 255))
        self.assertEqual(shade((100, 200, 50), 0.5), (50, 100, 25))


class Files(unittest.TestCase):
    def test_the_png_is_a_real_png(self):
        image = Image(8, 6)
        image.set(3, 3, (255, 0, 0))
        path = os.path.join(tempfile.mkdtemp(), "out.png")
        image.save_png(path)
        data = open(path, "rb").read()
        self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertIn(b"IHDR", data[:20])
        self.assertTrue(data.endswith(b"IEND\xaeB`\x82"))
        # Unpack it again and check one pixel survived the trip.
        start = data.index(b"IDAT") + 4
        end = data.index(b"IEND") - 4
        rows = zlib.decompress(data[start:end])
        at = 3 * (8 * 3 + 1) + 1 + 3 * 3
        self.assertEqual(tuple(rows[at:at + 3]), (255, 0, 0))


class WholeScene(unittest.TestCase):
    def test_a_scene_draws_something_and_drops_the_hidden_faces(self):
        scene = Scene(120, 90)
        scene.add(cube(1.5))
        image = scene.render()
        self.assertGreater(scene.triangles_drawn, 0)
        self.assertGreater(scene.back_faces_dropped, 0)
        self.assertEqual(scene.triangles_drawn + scene.back_faces_dropped, 12)
        middle = image.get(60, 45)
        self.assertNotEqual(middle, (16, 14, 28))     # the cube is in the way

    def test_half_a_cube_faces_away_from_any_camera(self):
        scene = Scene(80, 60)
        scene.add(cube())
        scene.render()
        self.assertEqual(scene.back_faces_dropped, 6)

    def test_a_nearer_shape_hides_the_one_behind_it(self):
        scene = Scene(120, 90)
        scene.eye = (0, 0, 5)
        scene.target = (0, 0, 0)
        scene.add(cube(1.0, (255, 0, 0)))
        scene.add(cube(1.0, (0, 255, 0)), translation(0, 0, -3))
        image = scene.render()
        self.assertEqual(image.get(60, 45)[0] > image.get(60, 45)[1], True)

    def test_the_wireframe_draws_the_same_triangles(self):
        scene = Scene(100, 80)
        scene.add(sphere(1, 6, 8))
        scene.render()
        filled = scene.triangles_drawn
        scene.render(wireframe=True)
        self.assertAlmostEqual(scene.triangles_drawn, filled, delta=4)


if __name__ == "__main__":
    unittest.main()
