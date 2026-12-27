"""Drawing helpers: outlines built from edges, and prisms along the three axes.

An outline is a list of ``(x, y)`` or ``(x, y, bulge)`` vertices, counter-
clockwise. The bulge belongs to the edge that leaves the vertex:
``tan(sweep / 4)``, positive counter-clockwise (the DXF polyline convention).

Every function that adds to a part takes ``side``: +1 draws the left half as
written, -1 its mirror image in X.
"""

from __future__ import annotations

import math

from cadbuildr.foundation import (
    Circle,
    CompactPolygon,
    Extrusion,
    Loft,
    Point,
    Sketch,
)


class Edge:
    """An endless straight line through ``point`` at ``angle`` degrees."""

    def __init__(self, point, angle):
        self.point = point
        a = math.radians(angle)
        self.dir = (math.cos(a), math.sin(a))

    def meet(self, other) -> tuple:
        (x1, y1), (dx1, dy1) = self.point, self.dir
        (x2, y2), (dx2, dy2) = other.point, other.dir
        det = dx1 * dy2 - dy1 * dx2
        t = ((x2 - x1) * dy2 - (y2 - y1) * dx2) / det
        return (x1 + t * dx1, y1 + t * dy1)


def across(y: float) -> Edge:
    """The line at height ``y``, parallel to X."""
    return Edge((0.0, y), 0.0)


def upright(x: float) -> Edge:
    """The line at ``x``, parallel to Y."""
    return Edge((x, 0.0), 90.0)


def chain(*edges) -> list:
    """The vertices where each edge meets the next one (an open chain)."""
    return [a.meet(b) for a, b in zip(edges, edges[1:])]


def loop(*edges) -> list:
    """The closed outline bounded by ``edges``, in order."""
    return chain(*edges, edges[0])


def rounded(points, radii) -> list:
    """The outline with vertex ``i`` filleted by ``radii[i]`` (dict or number).

    Vertices that already start an arc are left as they are."""
    if not isinstance(radii, dict):
        radii = {i: radii for i in range(len(points))}
    out = []
    n = len(points)
    for i, p in enumerate(points):
        r = radii.get(i, 0.0)
        if r <= 0 or len(p) == 3:
            out.append(p)
            continue
        a, b = points[i - 1], points[(i + 1) % n]
        ux, uy = a[0] - p[0], a[1] - p[1]
        vx, vy = b[0] - p[0], b[1] - p[1]
        lu, lv = math.hypot(ux, uy), math.hypot(vx, vy)
        ux, uy, vx, vy = ux / lu, uy / lu, vx / lv, vy / lv
        inner = math.acos(max(-1.0, min(1.0, ux * vx + uy * vy)))
        cut = r / math.tan(inner / 2)
        turn = 1.0 if (-ux * vy + uy * vx) > 0 else -1.0
        out.append(
            (p[0] + ux * cut, p[1] + uy * cut, turn * math.tan((math.pi - inner) / 4))
        )
        out.append((p[0] + vx * cut, p[1] + vy * cut))
    return out


def box(x0, x1, y0, y1) -> list:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def slot(x0, x1, y, r) -> list:
    """A round-ended slot: end centres at ``x0`` and ``x1``, radius ``r``."""
    return [(x0, y - r), (x1, y - r, 1.0), (x1, y + r), (x0, y + r, 1.0)]


def ring(x, y, r) -> list:
    """A circle, as four quarter arcs."""
    q = math.tan(math.pi / 8)
    return [(x + r, y, q), (x, y + r, q), (x - r, y, q), (x, y - r, q)]


def place(points, x, y, angle=0.0) -> list:
    """The outline turned by ``angle`` degrees, then moved to (x, y)."""
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    return [(x + c * p[0] - s * p[1], y + s * p[0] + c * p[1], *p[2:]) for p in points]


def mirrored(points) -> list:
    """The outline mirrored in X, still counter-clockwise."""
    n = len(points)
    bulges = [p[2] if len(p) == 3 else 0.0 for p in points]
    # walking backwards, the edge leaving vertex i is the one that arrived at it
    return [(-points[i][0], points[i][1], bulges[i - 1]) for i in range(n - 1, -1, -1)]


def _shape(plane, points, side):
    pts = mirrored(points) if side < 0 else points
    return CompactPolygon.from_points(Sketch(plane), pts)


def prism(part, points, z0, z1, side=1, cut=False):
    """Extrude an (x, y) outline between two levels."""
    part.add_operation(
        Extrusion(_shape(part.xy(), points, side), start=z0, end=z1, cut=cut)
    )


def prism_y(part, points, y0, y1, side=1, cut=False):
    """Extrude an (x, z) outline between two Y positions."""
    # the XZ sketch plane looks along -Y
    part.add_operation(
        Extrusion(_shape(part.xz(), points, side), start=-y1, end=-y0, cut=cut)
    )


def prism_x(part, points, x0, x1, side=1, cut=False):
    """Extrude a (y, z) outline between two X positions."""
    a, b = (x0, x1) if side > 0 else (-x1, -x0)
    part.add_operation(
        Extrusion(_shape(part.yz(), points, 1), start=a, end=b, cut=cut)
    )


def cylinders(part, centres, r, z0, z1, side=1, cut=False):
    """One cylinder (or bore) of radius ``r`` per centre."""
    for x, y in centres:
        part.add_operation(
            Extrusion(
                Circle(Point(Sketch(part.xy()), side * x, y), r),
                start=z0,
                end=z1,
                cut=cut,
            )
        )


def cone_cuts(part, centres, r0, z0, r1, z1, side=1):
    """Conical cuts from radius ``r0`` at ``z0`` to ``r1`` at ``z1``."""
    for x, y in centres:
        rings = [
            Circle(Point(Sketch(part.xy().get_parallel_plane(z)), side * x, y), r)
            for r, z in ((r0, z0), (r1, z1))
        ]
        part.add_operation(Loft(rings, ruled=True, cut=True))


def flare(part, plane, outline0, d0, outline1, d1, side=1):
    """Cut the ruled solid between two outlines on planes parallel to ``plane``."""
    shapes = [
        _shape(plane.get_parallel_plane(d), pts, side)
        for pts, d in ((outline0, d0), (outline1, d1))
    ]
    part.add_operation(Loft(shapes, ruled=True, cut=True))
