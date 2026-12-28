"""Offline, short-range contact shading for the exploded Forester.

Run by build.py with the Python environment described in the project README.
We keep the illumination low-frequency and local so opening the hood or
pulling out a part does not leave large shadows on unrelated objects.
"""
from pathlib import Path
import sys

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh


def raycast(vertices, faces, normals, samples=36):
    scene = rtcore_scene.EmbreeScene()
    surface = TriangleMesh(scene, vertices, faces)
    origins = vertices + normals * .0017
    ao = np.zeros(len(origins), np.float32)
    for i in range(samples):
        # Cosine-weighted hemisphere from the sum of two unit vectors.
        phi = np.pi * (3.0 - np.sqrt(5.0)) * i
        z = 2 * (i + .5) / samples - 1
        r = np.sqrt(1 - z*z)
        d = normals + np.array([np.cos(phi)*r, np.sin(phi)*r, z], np.float32)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1.e-7)
        dist = scene.run(origins, d, query='DISTANCE')
        short = np.exp(-np.minimum(dist, 3) * 16)
        middle = np.exp(-np.minimum(dist, 3) * 4.0)
        ao += .66 * short + .34 * middle
    # Smooth within a patch only, preserving the separation between pieces.
    ao /= samples
    for _ in range(2):
        src = np.ravel(faces)
        near = np.ravel(np.roll(faces, 1, axis=1))
        count = np.bincount(src, minlength=len(ao))
        neighbor = np.bincount(src, weights=ao[near], minlength=len(ao))
        ao = (neighbor + ao * 7)/(count + 7)
    return np.clip(1.0 - .85*ao, .21, 1.0).astype(np.float32)


if __name__ == '__main__':
    inputs = np.load(sys.argv[1])
    result = raycast(inputs['vertices'], inputs['faces'], inputs['normals'])
    np.save(sys.argv[2], result)

