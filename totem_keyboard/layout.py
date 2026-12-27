"""The key layout: one table that places every key of a half.

Plate openings, wells, socket pockets, the case outline and the tenting bottom
all read this table, so moving a column moves everything with it.

**Half frame** (left half, seen from above): X to the right, Y away from the
typist, origin at the home key of the middle column. The right half is the same
frame mirrored in X. Angles are counter-clockwise.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

KEY_PITCH = 17.0  # row spacing of low profile 1u keys
COLUMN_PITCH = 18.0  # column spacing of low profile 1u keys


@dataclass(frozen=True)
class Column:
    """A finger column: ``x``, ``y`` is its home key, ``splay`` its rotation."""

    name: str
    x: float
    y: float
    splay: float = 0.0
    rows: tuple = (1, 0, -1)  # up from the home key


@dataclass(frozen=True)
class Key:
    name: str
    x: float
    y: float
    angle: float = 0.0

    def at(self, dx: float, dy: float) -> tuple:
        """The point (dx, dy) of the key's own frame, in the half frame."""
        a = math.radians(self.angle)
        c, s = math.cos(a), math.sin(a)
        return (self.x + c * dx - s * dy, self.y + s * dx + c * dy)


# Stagger is the ``y`` of each home key, splay its ``splay``.
COLUMNS = (
    Column("outer", -53.977, -37.921, 10.0, rows=(0,)),
    Column("pinky", -37.827, -25.571, 10.0),
    Column("ring", -19.413, -10.237, 4.0),
    Column("middle", 0.0, 0.0),
    Column("index", COLUMN_PITCH, -8.436),
    Column("inner", 2 * COLUMN_PITCH, -11.157),
)
THUMBS = (
    Key("thumb_in", 12.974, -46.146, 0.0),
    Key("thumb_mid", 32.898, -48.921, -15.0),
    Key("thumb_out", 51.348, -56.596, -30.0),
)


def column_keys(column: Column) -> list:
    base = Key(column.name, column.x, column.y, column.splay)
    out = []
    for row in column.rows:
        x, y = base.at(0.0, row * KEY_PITCH)
        out.append(replace(base, name=f"{column.name}_{row:+d}", x=x, y=y))
    return out


def keys(columns=COLUMNS, thumbs=THUMBS) -> list:
    """Every key of a half, finger columns first."""
    return [k for c in columns for k in column_keys(c)] + list(thumbs)


# ── The cell every key takes in the case ─────────────────────────────────────
CELL = (COLUMN_PITCH / 2 + 0.25, KEY_PITCH / 2 + 0.25)  # half width, half depth


def cell_edge(key: Key, side: str, grow: float = 0.0):
    """One side of a key's cell, moved outward by ``grow``: an endless line.

    ``side`` is ``left``, ``right``, ``top`` (away from the typist) or
    ``bottom``. The case outline and all its walls are made of these lines."""
    from .geometry import Edge

    w, d = CELL[0] + grow, CELL[1] + grow
    point, turn = {
        "left": ((-w, 0.0), 90.0),
        "right": ((w, 0.0), 90.0),
        "top": ((0.0, d), 0.0),
        "bottom": ((0.0, -d), 0.0),
    }[side]
    return Edge(key.at(*point), key.angle + turn)


def by_name() -> dict:
    """``{name: Key}``: ``middle_+1`` is the key above the middle home key."""
    return {k.name: k for k in keys()}
