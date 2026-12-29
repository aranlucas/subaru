"""Blender-side export of vertex positions and normals for contact shading."""
import subprocess
import sys
import os
from pathlib import Path
import bpy
import numpy as np


def bake(out):
    python = os.environ.get("FORESTER_PYTHON")
    if not python:
        print("Skipping optional vertex occlusion bake. Set FORESTER_PYTHON to enable.")
        return
    locations, triangles, normals, objects = [], [], [], []
    total = 0
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        data = obj.data
        count = len(data.vertices)
        co = np.empty((count, 3), dtype=np.float32)
        no = np.empty_like(co)
        data.vertices.foreach_get("co", co.ravel())
        data.vertices.foreach_get("normal", no.ravel())
        locations.append(co + np.asarray(obj.location, np.float32))
        normals.append(no)
        faces = np.empty((len(data.loop_triangles), 3), dtype=np.int32)
        material = np.empty(len(faces), dtype=np.int32)
        data.loop_triangles.foreach_get("vertices", faces.ravel())
        data.loop_triangles.foreach_get("material_index", material)
        exclude = ("Side tint", "Windshield", "Rear tint", "Cover lens", "DRL", "Lamp")
        solid = np.array([m.name not in exclude for m in data.materials])
        # Keep inspection lighting under the hood and inside the cabin.
        if not obj.name.startswith(('Rim ','Steel wheel ','Wheel cover ')) and obj.name not in ('Bonnet','Roof panel','Air box lid','Cargo cover','Liftgate',
                            'Front insert L','Front insert R','Front plate bracket',
                            'Lower grille','Grille','Rear reflectors'):
            triangles.append(faces[solid[material]] + total)
        total += count
        # Reuse the triangle indices while they are resident. Only the
        # folded steel inside the gutter gets the additional occlusion.
        painted = None
        if obj.name == 'Rear gate frame':
            steel = np.array([m.name == 'Crystal White Pearl' for m in data.materials])
            painted = np.unique(faces[steel[material]])
        objects.append((obj, painted))
    source = out/'lighting.npz'
    dest = out/'shading.npy'
    np.savez(source, vertices=np.vstack(locations), faces=np.vstack(triangles), normals=np.vstack(normals))
    subprocess.run([python,Path(__file__).with_name('occlusion.py'),source,dest],check=True)
    occlusion = np.load(dest)
    i = 0
    for obj, painted in objects:
        count = len(obj.data.vertices)
        tint = occlusion[i:i+count]
        if obj.name.startswith('Tire '):
            # Tires need an extra wrap of ambient shade inside the wheel arch.
            tint = tint ** 1.35
        elif painted is not None:
            tint[painted] **= 1.85
        elif obj.get('part') in ('headlights','tailLights'):
            tint = tint ** .48
        elif obj.get('part'):
            tint = tint ** .85
        color = np.ones((count,4),dtype=np.float32)
        color[:,:3] *= tint[:,None]
        attribute = obj.data.color_attributes.new(name='Shade',type='BYTE_COLOR',domain='POINT')
        attribute.data.foreach_set('color', color.ravel())
        i += count
    assert i == total
    source.unlink()
    dest.unlink()
