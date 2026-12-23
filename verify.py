"""Verify the original Vortex 92 lesson offline using only Python's standard library."""

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
import struct
import sys
from zipfile import ZipFile


SIZE = 1_449_428
DIGEST = "fd8c3b959422e1174e637a89eac140f51456dd0ad116a43c18259833ca624649"
GAP = "01-Vortex-gap.stl"
PATCHED = "02-Vortex-patched.stl"
FACET = struct.Struct("<12x9f2x")  # Skip stored normal and attribute bytes.


def load_faces(data):
    count = struct.unpack_from("<I", data, 80)[0]
    if len(data) != 84 + FACET.size * count:
        raise ValueError("Invalid binary STL record count.")
    faces = Counter()
    for xyz in FACET.iter_unpack(memoryview(data)[84:]):
        # Sorting removes winding and starting-corner differences. Keep duplicates.
        face = tuple(sorted((xyz[:3], xyz[3:6], xyz[6:])))
        faces[face] += 1
    return faces


def boundary(faces):
    # Each face is sorted, so the two endpoints of each edge are also sorted.
    uses = Counter(edge for face in faces.elements() for edge in combinations(face, 2))
    return {edge for edge, count in uses.items() if count == 1}


def area(face):
    a, b, c = face
    u, v, w = (x - y for x, y in zip(b, a))
    p, q, r = (x - y for x, y in zip(c, a))
    return sqrt((v*r - w*q)**2 + (w*p - u*r)**2 + (u*q - v*p)**2) / 2


def verify(path):
    with path.open("rb") as stream:
        raw = stream.read(SIZE + 1)
    if len(raw) != SIZE:
        raise ValueError(f"Expected the original {SIZE:,}-byte ZIP.")
    digest = sha256(raw).hexdigest()
    if digest != DIGEST:
        raise ValueError("SHA-256 mismatch. Use the original ZIP without repacking it.")
    # Only parse the exact bytes checked above. Never extract files to disk.
    with ZipFile(BytesIO(raw)) as archive:
        before = load_faces(archive.read(GAP))
        after = load_faces(archive.read(PATCHED))

    added = after - before
    removed = before - after
    counts = (sum(before.values()), sum(after.values()))
    if counts != (41915, 41916) or sum(added.values()) != 1 or removed:
        raise ValueError("Expected one additional triangle and no removed triangles.")
    triangle = next(iter(added))
    old_edges, new_edges = boundary(before), boundary(after)
    matches = old_edges == set(combinations(triangle, 2))
    if len(old_edges) != 3 or new_edges or not matches:
        raise ValueError("Boundary change does not match the patch.")
    area_mm2 = area(triangle)
    if abs(area_mm2 - 30.33005) > 0.0001:
        raise ValueError("The patch area differs from the archived reference.")
    return {
        "archive_bytes": len(raw),
        "archive_sha256": digest,
        "mm_per_stl_unit": 1,
        "meshes": {
            GAP: {"triangles": counts[0], "boundary_edges": len(old_edges)},
            PATCHED: {"triangles": counts[1], "boundary_edges": len(new_edges)},
        },
        "triangles_added": sum(added.values()),
        "triangles_removed": sum(removed.values()),
        "patch_vertices_mm": triangle,
        "patch_area_mm2": round(area_mm2, 8),
        "original_boundary_equals_patch_edges": matches,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Path to vortex-92-repair.zip")
    args = parser.parse_args()
    try:
        report = verify(args.archive)
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
