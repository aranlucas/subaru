"""Check the opening hood on the finished Blender model, including its hinges."""

from math import degrees
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


FIXED = [
    "Cowl", "Windshield", "Front wipers", "Engine cradle", "Grille", "Front bumper",
    "Air inlet and duct", "Air box lid", "Fuse box lid", "Engine cover",
    *[part + " " + hand for hand in ("L", "R")
      for part in ("LED headlight", "Light guide", "Headlight cover", "Fender")],
]


def triangles(obj):
    # Respect Blender's triangulation of the concave fork in the latch.
    mesh = obj.data
    mesh.calc_loop_triangles()
    return [tuple(tri.vertices) for tri in mesh.loop_triangles]


def check_hood():
    scene = bpy.context.scene
    original = scene.frame_current
    try:
        scene.frame_set(1)
        hood = scene.objects["Bonnet"]
        pivot = hood.matrix_world.translation
        x, y, z = hood["axis"]
        axis = Vector((x, -z, y))
        travel = hood["swing"]
        skin = [v.co.copy() for v in hood.data.vertices]
        faces = triangles(hood)
        points, fixed, names = [], [], []
        for name in FIXED:
            obj = scene.objects[name]
            offset = len(points)
            matrix = obj.matrix_world
            points.extend(matrix @ v.co - pivot for v in obj.data.vertices)
            for a, b, c in triangles(obj):
                fixed.append((offset + a, offset + b, offset + c))
                names.append(name)
        body = BVHTree.FromPolygons(points, fixed, all_triangles=True)
        # Sample more densely until the striker leaves the pocket.
        steps = round(degrees(travel) * 4)
        angles = [travel * i / (steps * 10) for i in range(80)]
        angles.extend(travel * i / steps for i in range(8, steps + 1))
        for angle in angles:
            rotate = Matrix.Rotation(angle, 3, axis)
            moving = BVHTree.FromPolygons([rotate @ p for p in skin], faces, all_triangles=True)
            hits = moving.overlap(body)
            if hits:
                parts = sorted({names[j] for _, j in hits})
                raise AssertionError(f"Hood touches {parts} at {degrees(angle):.3f} degrees")
        return dict(poses=len(angles), travel=round(degrees(travel), 3), fixed_parts=len(FIXED))
    finally:
        scene.frame_set(original)


if __name__ == "__main__":
    print(check_hood())
