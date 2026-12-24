"""Renders a small scene twice, filled and as a wireframe, and saves both."""
import time
from geometry import multiply, rotation_y, translation, scaling
from render import Scene, cube, sphere, ground


def build():
    scene = Scene(600, 400)
    scene.add(ground())
    scene.add(cube(1.4), multiply(translation(-1.1, 0.7, 0),
                                  rotation_y(0.6)))
    scene.add(sphere(0.8, 14, 20), translation(0.9, 0.8, 0.3))
    scene.add(cube(0.6, (150, 190, 120)), multiply(translation(0.3, 0.3, 1.8),
                                                   rotation_y(-0.4)))
    return scene


def main():
    scene = build()
    faces = sum(len(mesh.faces) for mesh, _ in scene.things)
    for name, wire in (("scene.png", False), ("wireframe.png", True)):
        start = time.perf_counter()
        image = scene.render(wireframe=wire)
        image.save_png(name)
        print(f"{name}: {scene.width}x{scene.height}, {time.perf_counter() - start:.2f} s")
        print(f"  {faces} triangles in the scene, "
              f"{scene.back_faces_dropped} facing away and dropped, "
              f"{scene.triangles_drawn} drawn")
    print("\nDropping the faces that point away removes about half the work before")
    print("a single pixel is touched. The depth buffer does the rest: a pixel is")
    print("painted only when nothing nearer has already been painted there.")


if __name__ == "__main__":
    main()
