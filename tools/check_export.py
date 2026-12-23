"""Check a CAD export before you print or send it.

Usage (paths relative to this skill's folder):
    python tools/check_export.py part.stl [more files] [--bed 220x220x250] [--parts 12]

Reads STL (binary or ASCII), 3MF and STEP with the standard library only.
STL and 3MF: size in mm, triangle count, closed and consistently oriented
mesh, shells with inward normals, degenerate triangles, fit on the print bed.
STEP: schema, length unit, solid count against --parts, and a reminder that
STEP can carry data you deleted. Exit code 1 if a file fails.

Limits: two solids touching along an edge show as "not closed"; a STEP part
used several times counts once.
"""
import argparse
import re
import struct
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree

Vec = tuple[float, float, float]
Mesh = tuple[list[Vec], list[tuple[int, int, int]]]
IDENTITY = (1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)


def read_stl(data: bytes) -> tuple[Mesh, list[str]]:
    notes = []
    is_ascii = data[:5].lower() == b"solid" and b"facet" in data[:1000]
    if not is_ascii and len(data) >= 84:
        count = struct.unpack_from("<I", data, 80)[0]
        expected = 84 + 50 * count
        if len(data) >= expected:
            if len(data) > expected:
                notes.append(f"{len(data) - expected} extra bytes after the last triangle")
            tris = [struct.unpack_from("<9f", data, 84 + 50 * i + 12) for i in range(count)]
            return _index([(t[0:3], t[3:6], t[6:9]) for t in tris]), notes
        notes.append(f"binary STL truncated: header says {count} triangles")
    nums = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)
    pts = [tuple(float(v) for v in n) for n in nums]
    return _index([tuple(pts[i:i + 3]) for i in range(0, len(pts) - 2, 3)]), notes


def _index(tris) -> Mesh:
    verts, seen, faces = [], {}, []
    for tri in tris:
        face = []
        for p in tri:
            key = tuple(round(c, 5) for c in p)
            if key not in seen:
                seen[key] = len(verts)
                verts.append(key)
            face.append(seen[key])
        faces.append(tuple(face))
    return verts, faces


def _tag(el) -> str:
    return el.tag.rsplit("}", 1)[-1]


def _matrix(text: str | None) -> tuple:
    return tuple(float(v) for v in text.split()) if text else IDENTITY


def _compose(a: tuple, b: tuple) -> tuple:
    """Apply a then b (3MF row-vector 4x3 matrices)."""
    m = []
    for r in range(4):
        row = a[3 * r:3 * r + 3] + ((1,) if r == 3 else (0,))
        for c in range(3):
            m.append(sum(row[k] * b[3 * k + c] for k in range(3)) + (b[9 + c] if r == 3 else 0))
    return tuple(m)


def _apply(m: tuple, p: Vec) -> Vec:
    x, y, z = p
    return tuple(x * m[c] + y * m[3 + c] + z * m[6 + c] + m[9 + c] for c in range(3))


def read_3mf(path: Path) -> tuple[Mesh, str]:
    objects, roots = {}, []
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".model")]
        if not names:
            raise ValueError("no .model file inside the 3MF")
        for name in names:
            root = ElementTree.fromstring(z.read(name))
            key = "/" + name.lstrip("/")
            roots.append((key, root))
            for obj in root.iter():
                if _tag(obj) == "object":
                    objects[(key, obj.get("id"))] = obj
    main = next(((k, r) for k, r in roots if any(_tag(e) == "build" for e in r)), roots[0])
    unit = main[1].get("unit", "millimeter")
    tris = []

    def emit(key: str, oid: str, m: tuple, depth: int = 0):
        obj = objects.get((key, oid))
        if obj is None or depth > 16:
            return
        for el in obj:
            if _tag(el) == "mesh":
                verts = [_apply(m, (float(v.get("x")), float(v.get("y")), float(v.get("z"))))
                         for v in el.iter() if _tag(v) == "vertex"]
                for t in el.iter():
                    if _tag(t) == "triangle":
                        tris.append(tuple(verts[int(t.get(k))] for k in ("v1", "v2", "v3")))
            elif _tag(el) == "components":
                for c in el:
                    target = next((v for k, v in c.attrib.items() if k.endswith("path")), key)
                    emit(target, c.get("objectid"), _compose(_matrix(c.get("transform")), m), depth + 1)

    for item in main[1].iter():
        if _tag(item) == "item":
            target = next((v for k, v in item.attrib.items() if k.endswith("path")), main[0])
            emit(target, item.get("objectid"), _matrix(item.get("transform")))
    return _index(tris), unit


def _shells(faces) -> list[list[int]]:
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b, c in faces:
        parent[find(b)] = find(a)
        parent[find(c)] = find(a)
    groups = defaultdict(list)
    for i, f in enumerate(faces):
        groups[find(f[0])].append(i)
    return list(groups.values())


def _signed_volume(verts, faces, idx) -> float:
    vol = 0.0
    for i in idx:
        p, q, r = (verts[k] for k in faces[i])
        vol += (p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0])
                + p[2] * (q[0] * r[1] - q[1] * r[0])) / 6
    return vol


def _area2(p, q, r) -> float:
    u = [q[i] - p[i] for i in range(3)]
    v = [r[i] - p[i] for i in range(3)]
    c = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    return sum(x * x for x in c)


def mesh_report(mesh: Mesh, bed: tuple[float, float, float] | None) -> tuple[list[str], list[str]]:
    verts, faces = mesh
    info, problems = [], []
    if not faces:
        return info, ["no triangles found"]
    lo = [min(v[i] for v in verts) for i in range(3)]
    hi = [max(v[i] for v in verts) for i in range(3)]
    size = [h - l for h, l in zip(hi, lo)]
    info.append(f"size {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} mm, {len(faces)} triangles")
    good = [f for f in faces if len(set(f)) == 3]
    if len(good) < len(faces):
        problems.append(f"{len(faces) - len(good)} degenerate triangles (repeated vertex)")
    flat = sum(1 for f in good if _area2(*(verts[k] for k in f)) <= 1e-12)
    if flat:
        info.append(f"{flat} zero-area triangles (slicers usually ignore them)")
    directed = Counter()
    for a, b, c in good:
        for e in ((a, b), (b, c), (c, a)):
            directed[e] += 1
    undirected = Counter()
    for (a, b), n in directed.items():
        undirected[(min(a, b), max(a, b))] += n
    open_edges = sum(1 for n in undirected.values() if n != 2)
    flipped = sum(1 for (a, b), n in directed.items() if n > 1 or directed.get((b, a), 0) != 1)
    if open_edges:
        problems.append(f"mesh not closed: {open_edges} edges not shared by exactly 2 triangles")
    elif flipped:
        problems.append(f"inconsistent orientation: {flipped} edges run the same way in both triangles")
    shells = _shells(good)
    vols = sorted((_signed_volume(verts, good, s) for s in shells), key=abs, reverse=True)
    info.append(f"{len(shells)} shells, volume {sum(vols) / 1000:.2f} cm3")
    if vols and vols[0] < 0:
        problems.append("largest shell has inward normals")
    inward = sum(1 for v in vols[1:] if v < 0)
    if inward:
        info.append(f"{inward} smaller shells point inward: fine for cavities, wrong for separate parts")
    if max(size) < 1:
        problems.append("largest side under 1 mm: exported in metres?")
    if bed and any(s > b for s, b in zip(sorted(size), sorted(bed))):
        problems.append(f"does not fit a {bed[0]:g} x {bed[1]:g} x {bed[2]:g} mm bed in any axis-aligned orientation")
    return info, problems


def step_report(text: str, parts: int | None = None) -> tuple[list[str], list[str]]:
    info, problems = [], []
    schema = re.search(r"FILE_SCHEMA\s*\(\s*\(\s*'([^']+)'", text)
    info.append(f"schema {schema.group(1) if schema else 'unknown'}")
    solids = len(re.findall(r"MANIFOLD_SOLID_BREP|BREP_WITH_VOIDS", text))
    info.append(f"{solids} solid bodies (definitions; a part used twice counts once)")
    converted = re.search(r"CONVERSION_BASED_UNIT\s*\(\s*'([^']+)'[^;]*?\)\s*LENGTH_UNIT|"
                          r"LENGTH_UNIT\s*\(\s*\)[^;]*?CONVERSION_BASED_UNIT\s*\(\s*'([^']+)'", text)
    if converted:
        problems.append(f"length unit is {converted.group(1) or converted.group(2)}, not mm: check the scale on import")
    elif re.search(r"SI_UNIT\s*\(\s*\.MILLI\.\s*,\s*\.METRE\.\s*\)", text):
        info.append("length unit mm")
    elif "SI_UNIT" in text:
        problems.append("length unit is not mm: check the scale on import")
    if not solids:
        problems.append("no solid body: surfaces only, or an empty export")
    elif parts and solids < parts:
        problems.append(f"{solids} solids for {parts} parts: some parts are missing (mesh or sculpted parts are often left out of STEP)")
    info.append("reminder: STEP can keep data from parts you deleted; send STL or 3MF for confidential work")
    return info, problems


def check(path: Path, bed, parts=None) -> bool:
    ext = path.suffix.lower()
    notes = []
    try:
        if ext == ".stl":
            mesh, notes = read_stl(path.read_bytes())
            info, problems = mesh_report(mesh, bed)
        elif ext == ".3mf":
            mesh, unit = read_3mf(path)
            info, problems = mesh_report(mesh, bed)
            info.insert(0, f"unit {unit}")
            if unit != "millimeter":
                problems.append(f"unit is {unit}, not millimeter")
        elif ext in (".step", ".stp"):
            info, problems = step_report(path.read_text(encoding="utf-8", errors="replace"), parts)
        else:
            info, problems = [], [f"unsupported extension {ext}"]
    except (OSError, ValueError, zipfile.BadZipFile, ElementTree.ParseError, struct.error) as e:
        info, problems = [], [f"cannot read: {e}"]
    print(f"{path.name}: {'FAIL' if problems else 'ok'}")
    for line in notes + info:
        print(f"  {line}")
    for line in problems:
        print(f"  ! {line}")
    return not problems


def parse_bed(text: str, ap: argparse.ArgumentParser) -> tuple[float, float, float]:
    try:
        bed = tuple(float(v) for v in text.lower().split("x"))
    except ValueError:
        bed = ()
    if len(bed) != 3 or min(bed) <= 0:
        ap.error("--bed needs three positive numbers in mm, e.g. 220x220x250")
    return bed


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--bed", help="print volume in mm, e.g. 220x220x250")
    ap.add_argument("--parts", type=int, help="distinct parts expected in a STEP file")
    args = ap.parse_args(argv)
    bed = parse_bed(args.bed, ap) if args.bed else None
    results = [check(f, bed, args.parts) for f in args.files]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
