"""Meshes from the castiron kernel, and the volume two of them share."""

from itertools import combinations

import castiron
import manifold3d as mf
import numpy as np
import trimesh


def _trimesh(data):
    for digits in (None, 5, 4, 3):
        m = trimesh.Trimesh(
            np.array(data["vertices"], float).reshape(-1, 3),
            np.array(data["triangles"], int).reshape(-1, 3),
            process=False,
        )
        if digits is not None:
            m.merge_vertices(digits_vertex=digits)
        if m.is_watertight:
            break
    return m


def mesh(part):
    data = list(castiron.compile_meshes(part))
    assert len(data) == 1, "one body per part"
    return _trimesh(data[0])


def solid(m):
    return mf.Manifold(
        mf.Mesh(np.array(m.vertices, np.float32), np.array(m.faces, np.uint32))
    )


def _owners(assembly):
    """For every body, in mesh order, the part or board of the half it belongs to."""
    for child in reversed(assembly.components):
        name = child.name.value
        if name.startswith("TOT-W"):  # a harness: one owner per cable
            for run in reversed(child.components):
                yield from [run.name.value.split(", ")[-1]] * len(list(_owners(run)))
            continue
        nested = list(_owners(child)) if hasattr(child, "components") else [None]
        yield from [name] * len(nested)


def bodies(assembly) -> dict:
    """The meshes of each named part where it stands. A populated board is a list
    of bodies: the bare board and each component."""
    data = list(castiron.compile_meshes(assembly))
    names = list(_owners(assembly))
    assert len(names) == len(data)
    out = {}
    for name, d in zip(names, data):
        out.setdefault(name, []).append(_trimesh(d))
    return out


def moved(meshes, *offset) -> list:
    out = [m.copy() for m in meshes]
    for m in out:
        m.apply_translation(offset)
    return out


def box(meshes):
    return np.min([m.bounds[0] for m in meshes], axis=0), np.max([m.bounds[1] for m in meshes], axis=0)


def _near(a, b) -> bool:
    (lo_a, hi_a), (lo_b, hi_b) = box(a), box(b)
    return bool((np.minimum(hi_a, hi_b) - np.maximum(lo_a, lo_b) > 1e-3).all())


def clashes(parts: dict, floor=0.02) -> dict:
    """Every pair of parts that shares more than ``floor`` mm3, with the volume.
    Surfaces in contact, such as a screw head in its countersink, share less."""
    solids, found = {}, {}

    def of(name):
        if name not in solids:
            solids[name] = [(m, solid(m)) for m in parts[name]]
        return solids[name]

    for a, b in combinations(sorted(parts), 2):
        if not _near(parts[a], parts[b]):
            continue
        volume = sum(
            (sa ^ sb).volume() for ma, sa in of(a) for mb, sb in of(b) if _near([ma], [mb])
        )
        if volume > floor:
            found[a, b] = round(volume, 3)
    return found
