# Rasterizer

A 3D renderer written from nothing: no OpenGL, no numpy, no image library. Points become
triangles, triangles become pixels, and the result is written as a real PNG by hand.

```
python3 draw.py            # renders scene.png and wireframe.png
python3 -m unittest -v     # the tests
```

![the rendered scene](scene.png)

## The pipeline, which is the whole subject

1. **Model matrix.** Each shape is built around the origin, then moved, turned and scaled
   into the world.
2. **View matrix.** The camera cannot move, so the world moves instead. `look_at` puts the
   camera at the origin looking down -z.
3. **Projection.** The only step that is not a rigid move. It divides by depth, which is
   what makes far things small.
4. **Back-face culling.** A face pointing away from the camera is never seen. Dropping it
   here removes more than half the triangles before any pixel work.
5. **Rasterising.** For each pixel inside the triangle, the three edge functions say how
   far in it is, and those same numbers interpolate the depth.
6. **Depth buffer.** A pixel is painted only when nothing nearer has been painted there,
   so the shapes can be drawn in any order.
7. **Shading.** The angle between the surface and the light gives the brightness.

## The PNG is written by hand

`save_png` builds the file itself: the signature, the IHDR block, the pixel rows each with
their filter byte, compressed with zlib, and the CRC of every block. About twenty lines,
and the result opens in any viewer. A test unpacks the file again and checks a pixel
survived the trip.

## A bug the tests caught

The first sphere was built inside out: its triangles were wound the wrong way round, so
every normal pointed inward and the lighting came out backwards. The test
`test_every_face_of_the_sphere_points_outward` checks that each face's front side points
away from the centre, which is the kind of thing that is obvious in a picture and invisible
in the code.

## Tests

Thirty-two tests: vector and matrix rules (a full turn returns to the start, rotation keeps
lengths, the order of matrices matters), the camera (what it looks at lands in the middle,
far things come out smaller), the shapes (every face outward, every sphere point on the
sphere), the pixels (the nearer surface wins whichever is drawn first, a triangle fills
about its own area, a triangle seen edge on paints nothing), and the scene as a whole.

## Limits

Flat shading, one light, no textures, no clipping against the sides of the screen, and
pure Python, so it renders in a fraction of a second at this size and would crawl at a
real resolution. A graphics card does the same arithmetic on thousands of pixels at once.

MIT license.
