"""Display meshes: reads a robot maker's display mesh, and writes it as STL files, one for each colour.

Part of the simulation, and common to every robot. A robot maker draws each link twice: a
plain mesh that is used for collisions, and a display mesh with the link's real
shape and colours. Universal Robots gives the display mesh as a Collada file
(.dae), with several colours in one file. MuJoCo and the page's 3D view read
STL files, and an STL file has no colour, so each colour becomes one STL file.
"""

import collada
import numpy as np


def coloured_parts(dae_file):
    """Return the parts of a Collada file, one for each colour.

    The result is {(red, green, blue, alpha): corners}, where corners is an array (n, 3, 3):
    n triangles, the 3 corners of each, and the x, y, z of each corner in metres.
    """
    file = collada.Collada(str(dae_file))
    if file.assetInfo.unitmeter != 1 or file.assetInfo.upaxis != "Z_UP":
        raise ValueError(f"{dae_file} is not in metres with z up, which this tool expects")
    parts = {}
    for shape in file.scene.objects("geometry"):  # each shape of the file, already moved to its place in the file
        for surface in shape.primitives():
            if isinstance(surface, collada.lineset.BoundLineSet):
                continue  # a line, which has no surface
            if not isinstance(surface, collada.triangleset.BoundTriangleSet):
                surface = surface.triangleset()  # polygons, cut into triangles
            colour = tuple(float(part) for part in surface.material.effect.diffuse)
            parts.setdefault(colour, []).append(surface.vertex[surface.vertex_index])
    return {colour: np.concatenate(corners) for colour, corners in parts.items()}


def write_stl(stl_file, corners):
    """Write triangles as a binary STL file. corners is an array (n, 3, 3), as coloured_parts() gives it."""
    triangles = np.zeros(len(corners), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("unused", "<u2")])
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])  # the direction each triangle faces
    triangles["normal"] = normal / np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    triangles["corners"] = corners
    with open(stl_file, "wb") as file:
        file.write(bytes(80))                          # the heading, which no program reads
        file.write(np.uint32(len(corners)).tobytes())  # how many triangles follow
        file.write(triangles.tobytes())
