"""A software rasterizer: triangles to pixels, with a depth buffer and shading."""
import math
import struct
import zlib
from geometry import *


class Image:
    def __init__(self, width, height, background=(16, 14, 28)):
        self.width, self.height = width, height
        self.pixels = bytearray(background * (width * height))
        self.depth = [float("inf")] * (width * height)

    def set(self, x, y, colour, z=None):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        at = y * self.width + x
        if z is not None:
            # The depth buffer: a pixel is only painted if nothing nearer is there.
            if z >= self.depth[at]:
                return False
            self.depth[at] = z
        self.pixels[at * 3:at * 3 + 3] = bytes(colour)
        return True

    def get(self, x, y):
        at = (y * self.width + x) * 3
        return tuple(self.pixels[at:at + 3])

    def line(self, x0, y0, x1, y1, colour):
        """Bresenham: a straight line drawn with whole numbers only."""
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        error = dx + dy
        while True:
            self.set(x0, y0, colour)
            if x0 == x1 and y0 == y1:
                return
            twice = 2 * error
            if twice >= dy:
                error += dy
                x0 += sx
            if twice <= dx:
                error += dx
                y0 += sy

    def triangle(self, a, b, c, colour):
        """Fills a triangle, keeping the nearest surface at every pixel."""
        low_x = max(0, int(min(a[0], b[0], c[0])))
        high_x = min(self.width - 1, int(max(a[0], b[0], c[0])) + 1)
        low_y = max(0, int(min(a[1], b[1], c[1])))
        high_y = min(self.height - 1, int(max(a[1], b[1], c[1])) + 1)
        area = edge(a, b, c)
        if abs(area) < 1e-9:
            return 0                      # A triangle seen edge on has no pixels.
        painted = 0
        for y in range(low_y, high_y + 1):
            for x in range(low_x, high_x + 1):
                p = (x + 0.5, y + 0.5)
                # How far the point is into the triangle, from each side.
                w0, w1, w2 = edge(b, c, p) / area, edge(c, a, p) / area, edge(a, b, p) / area
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                z = w0 * a[2] + w1 * b[2] + w2 * c[2]
                if self.set(x, y, colour, z):
                    painted += 1
        return painted

    def save_png(self, path):
        """Writes a real PNG, with nothing imported but zlib."""
        rows = bytearray()
        for y in range(self.height):
            rows.append(0)                # Each row starts with its filter byte.
            start = y * self.width * 3
            rows += self.pixels[start:start + self.width * 3]

        def block(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 2, 0, 0, 0)
        with open(path, "wb") as f:
            f.write(b"\x89PNG\r\n\x1a\n")
            f.write(block(b"IHDR", header))
            f.write(block(b"IDAT", zlib.compress(bytes(rows), 6)))
            f.write(block(b"IEND", b""))


def edge(a, b, p):
    """Which side of the line a-b the point p is on, and how far."""
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def shade(colour, amount):
    return tuple(max(0, min(255, int(c * amount))) for c in colour)


class Mesh:
    def __init__(self, points, faces, colour=(200, 120, 90)):
        self.points, self.faces, self.colour = points, faces, colour


def cube(size=1.0, colour=(210, 130, 90)):
    s = size / 2
    points = [(x * s, y * s, z * s)
              for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    faces = [(0, 1, 3), (0, 3, 2),      # left
             (4, 7, 5), (4, 6, 7),      # right
             (0, 4, 5), (0, 5, 1),      # bottom
             (2, 3, 7), (2, 7, 6),      # top
             (0, 2, 6), (0, 6, 4),      # back
             (1, 5, 7), (1, 7, 3)]      # front
    return Mesh(points, faces, colour)


def sphere(radius=1.0, rings=12, around=16, colour=(90, 150, 210)):
    points, faces = [], []
    for i in range(rings + 1):
        theta = math.pi * i / rings
        for j in range(around):
            phi = 2 * math.pi * j / around
            points.append((radius * math.sin(theta) * math.cos(phi),
                           radius * math.cos(theta),
                           radius * math.sin(theta) * math.sin(phi)))
    for i in range(rings):
        for j in range(around):
            a = i * around + j
            b = i * around + (j + 1) % around
            c = (i + 1) * around + j
            d = (i + 1) * around + (j + 1) % around
            faces.append((a, b, c))
            faces.append((b, d, c))
    return Mesh(points, faces, colour)


def ground(size=6.0, colour=(70, 80, 70)):
    s = size / 2
    points = [(-s, 0, -s), (s, 0, -s), (s, 0, s), (-s, 0, s)]
    return Mesh(points, [(0, 2, 1), (0, 3, 2)], colour)


class Scene:
    def __init__(self, width=480, height=320):
        self.width, self.height = width, height
        self.things = []                       # (mesh, its own matrix)
        self.light = normalise((-0.4, 0.9, 0.5))
        self.eye = (3.2, 2.4, 4.2)
        self.target = (0, 0.4, 0)
        self.back_faces_dropped = 0
        self.triangles_drawn = 0

    def add(self, mesh, matrix=None):
        self.things.append((mesh, matrix or identity()))

    def render(self, wireframe=False):
        image = Image(self.width, self.height)
        camera = look_at(self.eye, self.target)
        lens = perspective(50, self.width / self.height, 0.1, 50)
        self.back_faces_dropped = self.triangles_drawn = 0

        for mesh, model in self.things:
            full = multiply(lens, multiply(camera, model))
            for face in mesh.faces:
                world = [apply(model, mesh.points[i]) for i in face]
                normal = cross(sub(world[1], world[0]), sub(world[2], world[0]))
                if length(normal) < 1e-12:
                    continue
                normal = normalise(normal)
                # A face pointing away from the camera is never seen, so it is
                # dropped before any pixel work. This is most of the saving.
                if dot(normal, sub(self.eye, world[0])) <= 0:
                    self.back_faces_dropped += 1
                    continue
                flat = [apply(full, mesh.points[i]) for i in face]
                if any(p[2] < -1 or p[2] > 1 for p in flat):
                    continue               # Behind the camera or too far away.
                screen = [to_screen(p, self.width, self.height) for p in flat]
                light = 0.25 + 0.75 * max(0.0, dot(normal, self.light))
                colour = shade(mesh.colour, light)
                if wireframe:
                    for i in range(3):
                        image.line(screen[i][0], screen[i][1],
                                   screen[(i + 1) % 3][0], screen[(i + 1) % 3][1],
                                   (235, 230, 245))
                    self.triangles_drawn += 1
                elif image.triangle(*screen, colour):
                    self.triangles_drawn += 1
        return image
