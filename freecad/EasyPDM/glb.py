# A light GLB of a shape for EasyPDM's 3D view (attachment role "mesh", EasyPDM 26.12.1 and later).
#
# The browser never reads the STEP: tessellating it there is what made EasyPDM's old preview
# cost megabytes of OpenCascade per user. FreeCAD has the model open, so it tessellates it here,
# once, and the server quantizes the result (GlbQuantizer.cs) before anyone downloads it.
#
# Written by hand rather than with FreeCAD's glTF export: that goes through the document's
# objects, and the same kind of export (Part.export) silently drops Assembly and Link objects --
# the reason the STEP is made from the combined shape too (see _upload_step_attachment).
#
# Every face is tessellated on its own, so its vertices are not shared with its neighbours: the
# normals averaged inside a face make a cylinder look round, while the edge between two faces stays
# sharp, as in CAD. The coarseness follows the model's size (a chord of 1/2000 of its diagonal),
# so a screw and a frame both come out at a few thousand to a few hundred thousand triangles.

import json
import math
import struct
from array import array

CHORD_OF_DIAGONAL = 1 / 2000
MIN_CHORD_MM = 0.01


def _normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    return (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)


def _face_flipped(face, points, triangles):
    """True when the tessellation's triangles face away from the face's outward normal -- which
    happens for faces whose orientation is reversed in the solid. Decided on the largest triangle,
    against the surface normal at its centre."""
    best, best_area = None, 0.0
    for t in triangles:
        n = _normal(points[t[0]], points[t[1]], points[t[2]])
        area = n[0] * n[0] + n[1] * n[1] + n[2] * n[2]
        if area > best_area:
            best, best_area = (t, n), area
    if best is None:
        return False
    t, n = best
    centre = [sum(points[i][k] for i in t) / 3 for k in range(3)]
    try:
        import FreeCAD as App
        u, v = face.Surface.parameter(App.Vector(*centre))
        surface_normal = face.normalAt(u, v)
    except Exception:
        return False
    return n[0] * surface_normal.x + n[1] * surface_normal.y + n[2] * surface_normal.z < 0


def write_glb(shape, path):
    """Writes `shape` as a GLB to `path`; returns the number of triangles (0: nothing written)."""
    diagonal = shape.BoundBox.DiagonalLength if shape.BoundBox.isValid() else 0
    chord = max(diagonal * CHORD_OF_DIAGONAL, MIN_CHORD_MM)

    positions = array("f")
    normals = array("f")
    indices = array("I")
    lo = [math.inf] * 3
    hi = [-math.inf] * 3

    for face in shape.Faces:
        try:
            vectors, triangles = face.tessellate(chord)
        # Audited: a face OpenCascade cannot tessellate is left out of the light preview model,
        # the rest of the shape is still drawn (added nosec B112)
        except Exception:  # nosec B112
            continue
        if not triangles:
            continue
        points = [(p.x, p.y, p.z) for p in vectors]
        if _face_flipped(face, points, triangles):
            triangles = [(a, c, b) for a, b, c in triangles]

        # Area-weighted vertex normals, inside this face only.
        sums = [[0.0, 0.0, 0.0] for _ in points]
        for a, b, c in triangles:
            n = _normal(points[a], points[b], points[c])
            for i in (a, b, c):
                s = sums[i]
                s[0] += n[0]
                s[1] += n[1]
                s[2] += n[2]

        base = len(positions) // 3
        for p, s in zip(points, sums):
            length = math.sqrt(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]) or 1.0
            positions.extend(p)
            normals.extend((s[0] / length, s[1] / length, s[2] / length))
            for k in range(3):
                lo[k] = min(lo[k], p[k])
                hi[k] = max(hi[k], p[k])
        for a, b, c in triangles:
            indices.extend((base + a, base + b, base + c))

    if not indices:
        return 0

    for a in (positions, normals, indices):
        if a.itemsize != 4:
            raise RuntimeError("array item size is not 4 bytes")
    import sys
    if sys.byteorder != "little":
        positions.byteswap()
        normals.byteswap()
        indices.byteswap()

    pos_bytes = positions.tobytes()
    nor_bytes = normals.tobytes()
    ind_bytes = indices.tobytes()
    count = len(positions) // 3
    gltf = {
        "asset": {"version": "2.0", "generator": "EasyPDM for FreeCAD"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        # FreeCAD is Z-up in millimetres, glTF Y-up in metres.
        "nodes": [{"mesh": 0, "rotation": [-math.sqrt(0.5), 0, 0, math.sqrt(0.5)], "scale": [0.001, 0.001, 0.001]}],
        "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.82, 0.85, 1], "metallicFactor": 0.1, "roughnessFactor": 0.6}}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
        "buffers": [{"byteLength": len(pos_bytes) + len(nor_bytes) + len(ind_bytes)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": len(pos_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos_bytes), "byteLength": len(nor_bytes), "target": 34962},
            {"buffer": 0, "byteOffset": len(pos_bytes) + len(nor_bytes), "byteLength": len(ind_bytes), "target": 34963},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": count, "type": "VEC3", "min": lo, "max": hi},
            {"bufferView": 1, "componentType": 5126, "count": count, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5125, "count": len(indices), "type": "SCALAR"},
        ],
    }
    text = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    text += b" " * (-len(text) % 4)
    binary = pos_bytes + nor_bytes + ind_bytes
    binary += b"\0" * (-len(binary) % 4)
    total = 12 + 8 + len(text) + 8 + len(binary)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(text), 0x4E4F534A))
        f.write(text)
        f.write(struct.pack("<II", len(binary), 0x004E4942))
        f.write(binary)
    return len(indices) // 3
