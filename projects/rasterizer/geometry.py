"""The math a 3D renderer runs on: vectors, matrices, and the camera.

Every function here is a few lines. The whole of 3D graphics is these pieces
applied in the right order, and that order is the thing worth learning.
"""
import math


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(a, k):
    return tuple(x * k for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def length(a):
    return math.sqrt(dot(a, a))


def normalise(a):
    n = length(a)
    if n == 0:
        raise ValueError("A vector of length zero has no direction.")
    return scale(a, 1 / n)


def identity():
    return tuple(tuple(1.0 if i == j else 0.0 for j in range(4)) for i in range(4))


def multiply(m, n):
    return tuple(tuple(sum(m[i][k] * n[k][j] for k in range(4)) for j in range(4))
                 for i in range(4))


def apply(m, v):
    """Applies a matrix to a point. The fourth number carries the perspective."""
    x, y, z = v
    out = [sum(m[i][j] * c for j, c in enumerate((x, y, z, 1.0))) for i in range(4)]
    w = out[3]
    if abs(w) < 1e-12:
        return tuple(out[:3])
    return (out[0] / w, out[1] / w, out[2] / w)


def translation(x, y, z):
    m = [list(row) for row in identity()]
    m[0][3], m[1][3], m[2][3] = x, y, z
    return tuple(tuple(r) for r in m)


def scaling(x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    m = [list(row) for row in identity()]
    m[0][0], m[1][1], m[2][2] = x, y, z
    return tuple(tuple(r) for r in m)


def rotation_y(angle):
    c, s = math.cos(angle), math.sin(angle)
    m = [list(row) for row in identity()]
    m[0][0], m[0][2], m[2][0], m[2][2] = c, s, -s, c
    return tuple(tuple(r) for r in m)


def rotation_x(angle):
    c, s = math.cos(angle), math.sin(angle)
    m = [list(row) for row in identity()]
    m[1][1], m[1][2], m[2][1], m[2][2] = c, -s, s, c
    return tuple(tuple(r) for r in m)


def look_at(eye, target, up=(0, 1, 0)):
    """Moves the world so that the camera sits at the origin looking down -z."""
    forward = normalise(sub(target, eye))
    right = normalise(cross(forward, up))
    true_up = cross(right, forward)
    return ((right[0], right[1], right[2], -dot(right, eye)),
            (true_up[0], true_up[1], true_up[2], -dot(true_up, eye)),
            (-forward[0], -forward[1], -forward[2], dot(forward, eye)),
            (0.0, 0.0, 0.0, 1.0))


def perspective(fov_degrees, aspect, near, far):
    """Makes far things small. This is the only step that is not a rigid move."""
    if not 0 < fov_degrees < 180:
        raise ValueError("The field of view is between 0 and 180 degrees.")
    if near <= 0 or far <= near:
        raise ValueError("Give 0 < near < far.")
    f = 1 / math.tan(math.radians(fov_degrees) / 2)
    return ((f / aspect, 0, 0, 0),
            (0, f, 0, 0),
            (0, 0, (far + near) / (near - far), 2 * far * near / (near - far)),
            (0, 0, -1, 0))


def to_screen(point, width, height):
    """Turns a point in the cube from -1 to 1 into a pixel position."""
    x, y, z = point
    return ((x + 1) * 0.5 * width, (1 - y) * 0.5 * height, z)
