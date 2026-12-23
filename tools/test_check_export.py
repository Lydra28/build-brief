"""Tests: python -m unittest discover -s tools"""
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_export as ce  # noqa: E402

# A 10 mm cube, 12 triangles, normals outward.
V = [(0, 0, 0), (10, 0, 0), (10, 10, 0), (0, 10, 0), (0, 0, 10), (10, 0, 10), (10, 10, 10), (0, 10, 10)]
F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
     (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]


NS = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
NSP = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
MESH = ("<mesh><vertices>" + "".join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in V)
        + "</vertices><triangles>" + "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F)
        + "</triangles></mesh>")


def binary_stl(faces):
    out = b"\0" * 80 + struct.pack("<I", len(faces))
    for f in faces:
        out += struct.pack("<3f", 0, 0, 0) + b"".join(struct.pack("<3f", *V[i]) for i in f) + b"\0\0"
    return out


class MeshTests(unittest.TestCase):
    def test_closed_cube_passes(self):
        info, problems = ce.mesh_report(ce.read_stl(binary_stl(F))[0], None)
        self.assertEqual(problems, [])
        self.assertIn("size 10.0 x 10.0 x 10.0 mm, 12 triangles", info)
        self.assertIn("1 shells, volume 1.00 cm3", info)

    def test_missing_face_is_open(self):
        _, problems = ce.mesh_report(ce.read_stl(binary_stl(F[:-1]))[0], None)
        self.assertTrue(any("not closed" in p for p in problems))

    def test_inverted_normals(self):
        flipped = [(a, c, b) for a, b, c in F]
        _, problems = ce.mesh_report(ce.read_stl(binary_stl(flipped))[0], None)
        self.assertIn("largest shell has inward normals", problems)

    def test_one_flipped_triangle(self):
        faces = [(0, 1, 2)] + F[1:]
        _, problems = ce.mesh_report(ce.read_stl(binary_stl(faces))[0], None)
        self.assertTrue(any("inconsistent orientation" in p for p in problems))

    def test_extra_byte_still_binary(self):
        mesh, notes = ce.read_stl(binary_stl(F) + b"\0")
        self.assertEqual(len(mesh[1]), 12)
        self.assertIn("1 extra bytes after the last triangle", notes)

    def test_bed_too_small(self):
        _, problems = ce.mesh_report(ce.read_stl(binary_stl(F))[0], (5, 5, 5))
        self.assertTrue(any("does not fit" in p for p in problems))

    def test_ascii_stl(self):
        lines = ["solid c"] + [f"facet normal 0 0 0\nouter loop\n" + "".join(
            f"vertex {V[i][0]} {V[i][1]} {V[i][2]}\n" for i in f) + "endloop\nendfacet" for f in F] + ["endsolid c"]
        _, problems = ce.mesh_report(ce.read_stl("\n".join(lines).encode())[0], None)
        self.assertEqual(problems, [])

    def _write_3mf(self, d, files):
        p = Path(d) / "c.3mf"
        with zipfile.ZipFile(p, "w") as z:
            for name, xml in files.items():
                z.writestr(name, xml)
        return p

    def test_3mf_unit(self):
        xml = (f'<model unit="inch" xmlns="{NS}"><resources><object id="1">{MESH}</object></resources>'
               '<build><item objectid="1"/></build></model>')
        with tempfile.TemporaryDirectory() as d:
            (mesh, unit) = ce.read_3mf(self._write_3mf(d, {"3D/3dmodel.model": xml}))
        self.assertEqual(unit, "inch")
        self.assertEqual(len(mesh[1]), 12)

    def test_3mf_components_in_other_file_with_transforms(self):
        part = f'<model unit="millimeter" xmlns="{NS}"><resources><object id="7">{MESH}</object></resources></model>'
        root = (f'<model unit="millimeter" xmlns="{NS}" xmlns:p="{NSP}"><resources><object id="1"><components>'
                '<component p:path="/3D/Objects/part.model" objectid="7"/>'
                '<component p:path="/3D/Objects/part.model" objectid="7" transform="1 0 0 0 1 0 0 0 1 500 0 0"/>'
                '</components></object></resources><build><item objectid="1"/></build></model>')
        with tempfile.TemporaryDirectory() as d:
            p = self._write_3mf(d, {"3D/3dmodel.model": root, "3D/Objects/part.model": part})
            mesh, _ = ce.read_3mf(p)
        info, problems = ce.mesh_report(mesh, None)
        self.assertEqual(problems, [])
        self.assertIn("size 510.0 x 10.0 x 10.0 mm, 24 triangles", info)

    def test_bad_zip_does_not_crash(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.3mf"
            p.write_bytes(b"not a zip")
            self.assertFalse(ce.check(p, None))


class StepTests(unittest.TestCase):
    def test_mm_solid(self):
        text = ("FILE_SCHEMA(('AP242_MANAGED_MODEL_BASED_3D_ENGINEERING_MIM_LF'));\n"
                "#1=(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.));\n#2=MANIFOLD_SOLID_BREP('',#3);")
        info, problems = ce.step_report(text)
        self.assertEqual(problems, [])
        self.assertIn("length unit mm", info)

    def test_missing_solids(self):
        text = "FILE_SCHEMA(('AP214'));SI_UNIT(.MILLI.,.METRE.);MANIFOLD_SOLID_BREP;MANIFOLD_SOLID_BREP"
        _, problems = ce.step_report(text, parts=14)
        self.assertTrue(any("2 solids for 14 parts" in p for p in problems))

    def test_inch_step_with_si_base(self):
        text = ("FILE_SCHEMA(('AP214'));#1=(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.));"
                "#2=(CONVERSION_BASED_UNIT('INCH',#3)LENGTH_UNIT()NAMED_UNIT(#4));#5=MANIFOLD_SOLID_BREP('',#6);")
        _, problems = ce.step_report(text)
        self.assertTrue(any("INCH" in p for p in problems))

    def test_no_solid(self):
        _, problems = ce.step_report("FILE_SCHEMA(('AP214'));SI_UNIT($,.METRE.)")
        self.assertEqual(len(problems), 2)


if __name__ == "__main__":
    unittest.main()
