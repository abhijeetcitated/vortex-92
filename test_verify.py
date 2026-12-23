import json
from pathlib import Path
import struct
import tempfile
import unittest

from verify import boundary, load_faces, verify


def stl(*triangles):
    return bytes(80) + struct.pack("<I", len(triangles)) + b"".join(
        struct.pack("<12x9f2x", *(v for point in triangle for v in point))
        for triangle in triangles
    )


class GeometryTests(unittest.TestCase):
    def test_winding_and_duplicates(self):
        a, b, c = (0, 0, 0), (1, 0, 0), (0, 2, 0)
        one = load_faces(stl((a, b, c)))
        self.assertEqual(one, load_faces(stl((c, b, a))))
        self.assertEqual(3, len(boundary(one)))
        self.assertEqual(one + one, load_faces(stl((a, b, c), (b, c, a))))

    def test_shared_edge(self):
        a, b, c, d = (0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)
        edges = boundary(load_faces(stl((a, b, c), (b, c, d))))
        self.assertEqual(len(edges), 4)
        self.assertNotIn(tuple(sorted((b, c))), edges)

    def test_reject_changed_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "invalid.zip"
            for n in (12, 1449428):
                f.write_bytes(bytes(n))
                with self.assertRaises(ValueError):
                    verify(f)

    def test_paired_meshes(self):
        here = Path(__file__).resolve().parent
        source = here / "vortex-92-repair.zip"
        if not source.is_file():
            self.skipTest("Download the original practice ZIP for this test")
        expected = json.loads((here / "results.json").read_text(encoding="utf8"))
        self.assertEqual(expected, json.loads(json.dumps(verify(source))))
