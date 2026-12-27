"""The printed case of the TOTEM: top with switch plate, bottom, tented bottom.

One half is two parts. All of them share the **half frame** of
:mod:`.layout`: Z = 0 is the underside of the circuit board, +Z up. The top
spans z -2 to 10.5, the bottom z -2.2 to -0.5 with lips that close the port
openings, the tented bottom goes down to z -6.7.

``side`` mirrors a half, ``connection`` picks the openings:

* ``BLE``: power switch, no cable between the halves
* ``USB``: TRRS jack, no power switch
* ``TRX``: both
"""

from __future__ import annotations

import math

from cadbuildr.foundation import Part, make_anchor
from cadbuildr.foundation.interfaces import PlaneFace, ScrewHole
from cadbuildr.foundation.library import OneOf, part
from cadbuildr.keyboards import CHOC_V1, PlateCutout

from .geometry import (
    across,
    box,
    chain,
    cone_cuts,
    cylinders,
    flare,
    loop,
    mirrored,
    place,
    prism,
    prism_x,
    prism_y,
    ring,
    rounded,
    slot,
    upright,
)
from .layout import THUMBS, by_name, cell_edge, keys

SIDES = ("left", "right")
CONNECTIONS = ("BLE", "USB", "TRX")
CASE_COLOR = "#2b2b2e"

# ── Plan: the electronics rectangle, and offsets shared by every outline ─────
WEST, EAST = -54.491, 58.152  # the bottom plate around the circuit board
SOUTH, NORTH = -53.428, 21.513
TAB_TOP = 25.67  # back edge of the tab around the upper middle key
FIT = 0.5  # bottom plate to the pocket of the top
WALL = 1.5
KEYCAP_GAP = 0.5  # key cell to the keycap opening
OUTSIDE = FIT + WALL  # bottom plate to the outer face
CORNER_R = 1.5
TAB_R = 0.5  # corners around the middle, outer and thumb keys

# ── Levels ───────────────────────────────────────────────────────────────────
TOP_Z = 10.5
RIM_Z = -2.0
PLATE = (1.7, 3.65)  # switch plate, underside and upper face
CLIP_Z = 2.45  # the switch clips grip the plate above this level
CEILING_Z = 9.0  # the component bays under the top face
FLOOR = (-2.2, -0.5)  # bottom plate
TENT_Z = -6.7
SCREW_SEAT_Z = FLOOR[0] + 0.2  # the lower screw heads sit a little below the face

# ── Switches ─────────────────────────────────────────────────────────────────
SWITCH_HOLE = CHOC_V1.body
SWITCH_WELL = 16.0
STEM_R, SIDE_PIN_R, SIDE_PIN_X = 1.95, 0.95, 5.5
STEM_Z = -1.6  # relief for the pins under the circuit board
CONTACTS = ((0.0, 5.9), (5.0, 3.7))  # the two switch pins, key frame
BOARD_TOP_Z = PLATE[1] - CHOC_V1.plate_z  # the switches hold the circuit board

# ── Fasteners: four M2 standoffs, screwed from both sides ────────────────────
POSTS = ((-50.829, -49.846), (-28.129, 18.468), (46.071, 18.468), (54.371, -40.832))
STANDOFF_HOLE_R = 1.6
POST_R = 3.1
SCREW_R, SCREW_HEAD_R = 1.0, 2.15

# ── Openings in the walls (left half; the right one is the mirror image) ─────
USB_C = dict(y=(8.068, 15.068), r=1.2, flare=0.5, z_top=4.98, z_bottom=3.81)
POWER = dict(x=(-21.33, -18.63), r=(3.3, 0.3), z_top=2.745, z_bottom=1.945)
RESET = dict(x=(36.67, 39.07), r=(2.7, 0.5), z_top=4.65, z_bottom=3.65)
RESET_BODY = (34.02, 41.72)  # the button behind the wall
TRRS = dict(x=53.07, z=4.15, r=2.7, flare=0.5)

# The bottom's lips fill these gaps in the walls of the top: the parting line
# passes through the ports. (from, to, level of the parting line, end radius)
LIP_GAP = 0.2
WEST_LIP = (-0.732, 4.195)  # from y, level
BATTERY_LIP = (-13.429, 2.15)  # to x, level
JACK_LIP = (13.47, EAST, 3.95)  # from x, to x, level
LIP_R = 1.8
TONGUES = ((-52.69, -25.43, 2.15), (16.07, 33.17, 3.95), (42.57, 55.57, 3.95))
TONGUE = (0.6, 0.7)  # width, height

# ── Underside ────────────────────────────────────────────────────────────────
FOOT_R, FOOT_DEPTH = 4.5, 0.4
FEET = ((-50.49, 17.51), (-42.99, -47.43), (45.65, -40.83), (52.15, 11.51))
TENT_FEET = ((-49.49, 16.51), (-42.99, -47.5), (-7.54, -47.5),
             (51.69, -30.57), (51.69, -5.17))  # fmt: skip
# Room for the inner corner of the controller: x, y, radius
CONTROLLER_CORNER = (-45.0, -32.76, 2.17, 6.0, 2.66)
SOLDER_Z = -1.2  # relief for the solder joints of the jack, button and board
RESET_PINS = ((35.37, 19.82), (40.37, 19.82))
RESET_TABS = ((34.37, 17.32), (41.37, 17.32))
JACK_PINS = ((50.97, 9.67), (55.17, 11.17), (55.17, 15.17), (55.17, 18.17))

# Folding laptop risers: (centre, angle) of the two recesses.
RISER = (58.3, 16.4, 4.0)  # length, width, corner radius
RISER_Z = -2.6
RISER_FLARE = 0.5
RISER_GATE = 13.0  # the end where the foot folds out through the wall
RISERS = (((27.255, 11.487), 0.0, 1), ((30.71, -44.70), -30.0, -1))
SOCKET_FLOOR_Z = -3.2
PAD_ANGLE = 21.1  # underside of the outer key, flat on the desk when tented
PAD_DEPTH = 0.3
PAD_GROW = 1.0


# ── Outlines ─────────────────────────────────────────────────────────────────
def walls(grow: float) -> tuple:
    """West, south, east and north lines of the electronics rectangle."""
    return (
        upright(WEST - grow),
        across(SOUTH - grow),
        upright(EAST + grow),
        across(NORTH + grow),
    )


def thumb_curve(grow: float) -> list:
    """The curved front under the thumb keys: one arc between two keys, tangent
    to the bottom edge of both. The last vertex starts the straight end."""
    from .layout import CELL

    pts = [k.at(0.0, -(CELL[1] + grow)) for k in THUMBS]
    out = []
    for a, b, p in zip(THUMBS, THUMBS[1:], pts):
        out.append((*p, math.tan(math.radians(b.angle - a.angle) / 4)))
    return out + [pts[-1]]


def case_outline(grow: float) -> list:
    """The plan of a half: electronics rectangle, middle and outer key tabs and
    the thumb cluster, all moved outward by ``grow`` from the bottom plate."""
    k = by_name()
    west, south, east, north = walls(grow)
    e = lambda name, side: cell_edge(k[name], side, grow)  # noqa: E731
    right = chain(
        e("thumb_out", "bottom"), e("thumb_out", "right"), e("thumb_out", "top"),
        east, north,
        e("middle_+1", "right"), across(TAB_TOP + grow), e("middle_+1", "left"),
        north, west,
        e("outer_+0", "top"), e("outer_+0", "left"), e("outer_+0", "bottom"),
        west, south,
        e("thumb_in", "left"), e("thumb_in", "bottom"),
    )  # fmt: skip
    return right + thumb_curve(grow)


# corners of ``case_outline`` in order, by the radius of the outer face
_OUTER_RADII = {
    0: TAB_R, 1: TAB_R, 3: CORNER_R, 5: TAB_R, 6: TAB_R, 8: CORNER_R,
    10: TAB_R, 11: TAB_R, 13: CORNER_R, 15: TAB_R,
}  # fmt: skip


def outer_outline() -> list:
    return rounded(case_outline(OUTSIDE), _OUTER_RADII)


def keycap_opening() -> list:
    """The opening of the top face around the keycaps, open towards the thumbs."""
    k = by_name()
    e = lambda name, side: cell_edge(k[name], side, KEYCAP_GAP)  # noqa: E731
    far = 90.0
    thumb_left = cell_edge(k["thumb_in"], "left", OUTSIDE)
    thumb_back = cell_edge(k["thumb_in"], "top", OUTSIDE + KEYCAP_GAP)
    return loop(
        across(-far), upright(far),
        cell_edge(k["thumb_out"], "top", OUTSIDE),
        e("inner_+1", "right"), e("inner_+1", "top"),
        e("index_+1", "right"), e("index_+1", "top"),
        e("middle_+1", "right"), e("middle_+1", "top"), e("middle_+1", "left"),
        e("ring_+1", "top"), e("ring_+1", "left"),
        e("pinky_+1", "top"), e("pinky_+1", "left"),
        e("outer_+0", "top"), e("outer_+0", "left"), e("outer_+0", "bottom"),
        e("pinky_-1", "left"), e("pinky_-1", "bottom"), e("pinky_-1", "right"),
        e("ring_-1", "bottom"), e("ring_-1", "right"),
        e("middle_-1", "bottom"), e("index_-1", "left"),
        thumb_back, thumb_left,
    )  # fmt: skip


def component_bays() -> dict:
    """The four hollows under the top face, one wall away from the keycaps."""
    k = by_name()
    west, south, east, north = walls(FIT)
    grow = KEYCAP_GAP + WALL
    e = lambda name, side: cell_edge(k[name], side, grow)  # noqa: E731
    return {
        "controller": loop(
            west, e("outer_+0", "top"), e("pinky_+1", "left"), e("pinky_+1", "top"),
            e("ring_+1", "left"), e("ring_+1", "top"), e("middle_+1", "left"), north,
        ),
        "jack": loop(
            north, e("middle_+1", "right"), e("index_+1", "top"),
            e("index_+1", "right"), e("inner_+1", "top"), e("inner_+1", "right"),
            cell_edge(k["thumb_out"], "top", OUTSIDE + WALL), east,
        ),
        "battery": loop(
            south, cell_edge(k["thumb_in"], "left", OUTSIDE + 1.0),
            across(-33.418), upright(6.691), e("middle_-1", "bottom"),
            e("ring_-1", "right"), e("ring_-1", "bottom"), across(-37.528),
            upright(-23.285), e("pinky_-1", "bottom"),
        ),
        "corner": loop(
            west, south, e("pinky_-1", "left"), e("outer_+0", "bottom")
        ),
    }  # fmt: skip


def socket_outline() -> list:
    """The opening for a hot-swap socket and its solder tabs, in the key frame.

    Two lobes, one around each switch pin, stepped where they meet."""
    (ax, ay), (bx, by) = CONTACTS
    lobe_l, lobe_r, half = 2.88, 2.72, 2.86  # lobe reach left / right, half depth
    tab, tab_out = 1.366, 1.655  # solder tab half depth, reach past the lobe
    x0, x1 = ax - lobe_l, bx + lobe_r
    return rounded(
        [
            (1.75, by - half), (x1, by - half),
            (x1, by - tab), (x1 + tab_out, by - tab),
            (x1 + tab_out, by + tab), (x1, by + tab),
            (x1, by + half), (2.75, by + half),
            (2.35, ay + half), (x0, ay + half),
            (x0, ay + tab), (x0 - tab_out, ay + tab),
            (x0 - tab_out, ay - tab), (x0, ay - tab),
            (x0, ay - tab - 0.05), (-1.45, ay - half), (1.2, ay - half),
        ],
        {1: 1.2, 6: 1.0, 7: 0.6, 8: 1.0, 9: 1.3, 16: 0.6, 0: 0.6},
    )  # fmt: skip


# ── Features shared by the parts ─────────────────────────────────────────────
def riser_outline(grow: float = 0.0) -> list:
    length, width, r = RISER
    w, d = length / 2 + grow, width / 2 + grow
    return rounded(box(-w, w, -d, d), r + grow)


def cut_ports(p: Part, side: int, connection: str, level: str) -> None:
    """Cut the port openings; ``level`` is ``z_top`` or ``z_bottom``: the two
    halves of a port are cut around axes a little apart, to clear the parting
    line."""
    face_y, face_x = NORTH + OUTSIDE, WEST - OUTSIDE
    inner_y = NORTH + FIT
    # USB-C: a slot, flared at the outer face
    z, (y0, y1), r, f = USB_C[level], USB_C["y"], USB_C["r"], USB_C["flare"]
    prism_x(p, slot(y0, y1, z, r), face_x - 1, WEST - FIT + 0.01, side, cut=True)
    prism_x(p, slot(y0, y1, z, r + f / 2), face_x - 1, face_x + f, side, cut=True)
    # Reset button: a finger dish, a slot, the space of the button body
    z, (x0, x1), (r0, r1) = RESET[level], RESET["x"], RESET["r"]
    flare(p, p.xz(), slot(x0, x1, z, r0), -face_y, slot(x0, x1, z, r1), 0.4 - face_y, side)
    prism_y(p, slot(x0, x1, z, r1), inner_y - 0.01, face_y - 0.39, side, cut=True)
    b0, b1 = (4.0, 6.15) if level == "z_top" else (2.15, 4.2)
    prism_y(p, box(*RESET_BODY, b0, b1), inner_y - 0.01, inner_y + 0.6, side, cut=True)
    if connection in ("BLE", "TRX"):
        z, (x0, x1), (r0, r1) = POWER[level], POWER["x"], POWER["r"]
        flare(p, p.xz(), slot(x0, x1, z, r0), -face_y, slot(x0, x1, z, r1), -inner_y, side)
    if connection in ("USB", "TRX"):
        x, z, r, f = TRRS["x"], TRRS["z"], TRRS["r"], TRRS["flare"]
        prism_y(p, ring(x, z, r), inner_y - 0.01, face_y + 1, side, cut=True)
        flare(p, p.xz(), ring(x, z, r + f), -face_y, ring(x, z, r), f - face_y, side)


def cut_screws(p: Part, side: int, z_face: float) -> None:
    """Countersunk M2 screws from below, heads sunk to the bottom plate."""
    z0, z1 = FLOOR
    cylinders(p, POSTS, SCREW_R, z0 - 0.01, z1 + 0.01, side, cut=True)
    cylinders(p, POSTS, SCREW_HEAD_R, z_face - 0.01, SCREW_SEAT_Z, side, cut=True)
    cone_cuts(p, POSTS, SCREW_HEAD_R, SCREW_SEAT_Z, SCREW_R, -0.677, side)


def add_lips(p: Part, side: int) -> None:
    """The walls of the bottom that rise to the parting line of the ports."""
    z0, z1 = FLOOR
    x0, y1 = WEST - OUTSIDE, NORTH + OUTSIDE
    west_y, west_z = WEST_LIP
    battery_x, battery_z = BATTERY_LIP
    jack_x0, jack_x1, jack_z = JACK_LIP
    inside = 0.1  # overlap with the bottom plate
    corner = [
        (battery_x, y1), (x0, y1), (x0, west_y),
    ]  # fmt: skip
    foot = rounded(
        corner + [(WEST + inside, west_y), (WEST + inside, NORTH - inside),
                  (battery_x, NORTH - inside)], {1: CORNER_R}
    )  # fmt: skip
    wall_x, wall_y = WEST - FIT, NORTH + FIT
    wall = rounded(
        corner + [(wall_x, west_y), (wall_x, wall_y), (battery_x, wall_y)], {1: CORNER_R}
    )
    prism(p, foot, z0, z1, side)
    prism(p, wall, z1 - 0.1, battery_z, side)
    prism(p, box(x0, wall_x, west_y, NORTH + 0.386), battery_z - 0.1, west_z, side)
    prism(p, box(jack_x0, jack_x1, NORTH - inside, y1), z0, z1, side)
    prism(p, box(jack_x0, jack_x1, wall_y, y1), z1 - 0.1, jack_z, side)
    # a 45 degree foot inside, where the walls stand on the plate
    prism_y(p, [(wall_x, z1), (WEST, z1), (wall_x, z1 + FIT)], west_y, wall_y, side)
    for a, b in ((wall_x, battery_x), (jack_x0, jack_x1)):
        prism_x(p, [(NORTH, z1), (wall_y, z1), (wall_y, z1 + FIT)], a, b, side)
    # round the lower... upper ends, so that a lip slides into its gap
    r = LIP_R
    for y, z, turn, axis in (
        (west_y, west_z, 1, "x"), (battery_x, battery_z, -1, "y"),
        (jack_x0, jack_z, 1, "y"), (jack_x1, jack_z, -1, "y"),
    ):  # fmt: skip
        bulge = math.tan(math.pi / 8)
        far = -turn * 0.5
        if turn > 0:
            pts = [(y + far, z - r), (y, z - r, -bulge), (y + r, z), (y + r, z + 0.5), (y + far, z + 0.5)]
        else:
            pts = [(y + far, z + 0.5), (y - r, z + 0.5), (y - r, z, -bulge), (y, z - r), (y + far, z - r)]
        if axis == "x":
            prism_x(p, pts, x0 - 1, wall_x + 0.01, side, cut=True)
        else:
            prism_y(p, pts, wall_y - 0.01, y1 + 1, side, cut=True)
    # grooves for the tongues of the top
    width, height = TONGUE[0] + 0.3, TONGUE[1]
    for a, b, z in TONGUES:
        prism(p, box(a - 0.3, b + 0.3, wall_y - 0.01, wall_y + width), z - height, z + 1, side, cut=True)


def add_bottom_plate(p: Part, side: int, connection: str, z_face: float) -> None:
    """Everything the flat and the tented bottom share."""
    z0, z1 = FLOOR
    prism(p, case_outline(0.0), z0 - (0.1 if z_face < z0 else 0.0), z1, side)
    add_lips(p, side)
    cut_ports(p, side, connection, "z_bottom")
    # the button's solder side needs a little more room in the lip
    wall_y = NORTH + FIT
    prism(p, box(37.07, 38.67, wall_y - 0.01, wall_y + 0.6), 1.45, 4.0, side, cut=True)
    cut_screws(p, side, z_face)
    pins = [k.at(dx, 0.0) for k in keys() for dx in (-SIDE_PIN_X, SIDE_PIN_X)]
    cylinders(p, [(k.x, k.y) for k in keys()], STEM_R, STEM_Z, z1 + 0.01, side, cut=True)
    cylinders(p, pins, SIDE_PIN_R, STEM_Z, z1 + 0.01, side, cut=True)
    cylinders(p, RESET_PINS, 0.5, SOLDER_Z, z1 + 0.01, side, cut=True)
    cylinders(p, RESET_TABS, 0.65, SOLDER_Z, z1 + 0.01, side, cut=True)
    for x, y in JACK_PINS:
        pin = place(slot(-0.25, 0.25, 0.0, 0.5), x, y, 90.0)
        prism(p, pin, SOLDER_Z, z1 + 0.01, side, cut=True)


def cut_sockets(p: Part, side: int, z0: float) -> None:
    """Room for the hot-swap sockets. A switch is not mirrored: in the half
    frame its pins lie on the other side of the key in the right half."""
    outline = socket_outline()
    if side < 0:
        outline = mirrored(outline)
    for k in keys():
        prism(p, place(outline, k.x, k.y, k.angle), z0, FLOOR[1] + 0.01, side, cut=True)
    cut_loose_corners(p, side)


def cut_loose_corners(p: Part, side: int) -> None:
    """On two keys the socket opening reaches the edge of the bottom plate; the
    corner it would leave loose is cut away."""
    corner = box(CONTACTS[0][0], 12.0, CONTACTS[1][1] + 1.366, 12.0)
    if side < 0:
        corner = mirrored(corner)
    z0, z1 = FLOOR
    for name in ("middle_+1", "thumb_out" if side > 0 else "outer_+0"):
        k = by_name()[name]
        prism(p, place(corner, k.x, k.y, k.angle), z0 - 0.01, z1 + 0.01, side, cut=True)


def _setup(side: str, connection: str) -> int:
    if side not in SIDES:
        raise ValueError(f"side {side!r}: pick one of {SIDES}")
    if connection not in CONNECTIONS:
        raise ValueError(f"connection {connection!r}: pick one of {CONNECTIONS}")
    return 1 if side == "left" else -1


# ── Parts ────────────────────────────────────────────────────────────────────
@part(
    category="TOTEM/Printed parts",
    name="Case top",
    bom={"procurement": "make", "material": "Printed plastic", "designation": "TOTEM case top"},
)
class CaseTop(Part):
    """Top of a half with the switch plate, bays for the electronics and four
    standoff posts.

    Args:
        side: left or right half.
        connection: BLE (power switch), USB (TRRS jack) or TRX (both).
        standoff_d: outside diameter of the standoffs' holes.
    """

    def __init__(
        self,
        side: OneOf[SIDES] = "left",
        connection: OneOf[CONNECTIONS] = "BLE",
        standoff_d: float = 2 * STANDOFF_HOLE_R,
    ):
        super().__init__()
        s = _setup(side, connection)
        self.side, self.connection = side, connection
        z_plate, z_deck = PLATE
        prism(self, outer_outline(), RIM_Z, TOP_Z, s)
        prism(self, case_outline(FIT), RIM_Z - 0.01, z_plate, s, cut=True)
        for bay in component_bays().values():
            prism(self, bay, z_plate - 0.01, CEILING_Z, s, cut=True)
        x0, x1, y0, y1, r = CONTROLLER_CORNER
        corner = rounded(box(x0, x1, y0, y1), {1: r})
        prism(self, corner, z_plate - 0.01, CEILING_Z, s, cut=True)
        prism(self, box(33.82, 41.92, 15.898, 17.0), z_plate - 0.01, CEILING_Z, s, cut=True)
        cylinders(self, POSTS, max(POST_R, standoff_d / 2 + 1.5), z_plate, CEILING_Z + 0.1, s)
        self._cable_reliefs(s)
        prism(self, keycap_opening(), z_deck, TOP_Z + 0.01, s, cut=True)
        self._switch_plate(s)
        cylinders(self, POSTS, standoff_d / 2, z_plate - 0.01, CEILING_Z, s, cut=True)
        cylinders(self, POSTS, SCREW_R, CEILING_Z - 0.01, TOP_Z + 0.01, s, cut=True)
        cone_cuts(self, POSTS, SCREW_R, TOP_Z - 1.323, SCREW_HEAD_R, TOP_Z, s)
        self._parting_line(s)
        cut_ports(self, s, connection, "z_top")
        self.paint(CASE_COLOR)
        self.add_interface(
            PlaneFace(name="rim"),
            self.add_anchor(make_anchor("rim", (0.0, 0.0, RIM_Z), z_down=True)),
        )
        for i, (x, y) in enumerate(POSTS):
            grip = ScrewHole(size="M2", depth=TOP_Z - CEILING_Z)
            under = make_anchor(f"standoff_{i}", (s * x, y, CEILING_Z), z_down=True)
            self.add_interface(grip, self.add_anchor(under), group="standoffs")
            head = make_anchor(f"screw_{i}", (s * x, y, TOP_Z))
            self.add_interface(grip, self.add_anchor(head), group="screws")
        self.add_interface(
            PlaneFace(name="board"),
            self.add_anchor(make_anchor("board", (0.0, 0.0, BOARD_TOP_Z), z_down=True)),
        )
        for k in keys():
            a = math.radians(s * k.angle)
            at = make_anchor(f"key_{k.name}", (s * k.x, k.y, z_deck),
                             z_axis=(0, 0, 1), x_axis=(math.cos(a), math.sin(a), 0))  # fmt: skip
            self.add_interface(PlateCutout(family=CHOC_V1.family), self.add_anchor(at))

    def _switch_plate(self, s):
        for k in keys():
            for size, z0, z1 in (
                (SWITCH_WELL, PLATE[0] - 0.01, CLIP_Z),
                (SWITCH_HOLE, CLIP_Z - 0.01, PLATE[1] + 0.01),
            ):
                h = size / 2
                prism(self, place(box(-h, h, -h, h), k.x, k.y, k.angle), z0, z1, s, cut=True)

    def _cable_reliefs(self, s):
        """Two shallow channels in the underside of the plate, for the wires."""
        k = by_name()
        battery = rounded(box(0.846, 7.896, -33.418, -26.807), {2: 1.02, 3: 1.02})
        prism(self, battery, PLATE[0] - 0.01, 3.1, s, cut=True)
        outer = loop(
            upright(WEST - FIT), cell_edge(k["outer_+0"], "top", 0.0),
            cell_edge(k["pinky_+1"], "left", OUTSIDE), cell_edge(k["outer_+0"], "top", OUTSIDE),
        )  # fmt: skip
        prism(self, outer, PLATE[0] - 0.01, 3.2, s, cut=True)

    def _parting_line(self, s):
        """Open the walls where the lips of the bottom come up."""
        x0, y1 = WEST - OUTSIDE, NORTH + OUTSIDE
        wall_x, wall_y = WEST - FIT, NORTH + FIT
        r, g = LIP_R + LIP_GAP, LIP_GAP
        low = RIM_Z - 1
        y, z = WEST_LIP[0] - g, WEST_LIP[1] + g
        b = -math.tan(math.pi / 8)
        prism_x(self, [(y, low), (NORTH + 0.8, low), (NORTH + 0.8, z), (y + r, z, -b), (y, z - r)],
                x0 - 1, wall_x, s, cut=True)  # fmt: skip
        x, z = BATTERY_LIP[0] + g, BATTERY_LIP[1] + g
        prism_y(self, [(x0 - 1, low), (x, low), (x, z - r, -b), (x - r, z), (x0 - 1, z)],
                wall_y, y1 + 1, s, cut=True)  # fmt: skip
        a, c, z = JACK_LIP[0] - g, JACK_LIP[1] + g, JACK_LIP[2] + g
        prism_y(self, [(a, low), (c, low), (c, z - r, -b), (c - r, z), (a + r, z, -b), (a, z - r)],
                wall_y, y1 + 1, s, cut=True)  # fmt: skip
        width, height = TONGUE
        for t0, t1, z in TONGUES:
            prism(self, box(t0, t1, wall_y, wall_y + width), z + g - height, z + g + 0.1, s)


@part(
    category="TOTEM/Printed parts",
    name="Case bottom",
    bom={"procurement": "make", "material": "Printed plastic", "designation": "TOTEM case bottom"},
)
class CaseBottom(Part):
    """Flat bottom of a half, open under every hot-swap socket.

    Args:
        side: left or right half.
        connection: BLE (power switch), USB (TRRS jack) or TRX (both).
    """

    def __init__(
        self,
        side: OneOf[SIDES] = "left",
        connection: OneOf[CONNECTIONS] = "BLE",
    ):
        super().__init__()
        s = _setup(side, connection)
        self.side, self.connection = side, connection
        z0 = FLOOR[0]
        add_bottom_plate(self, s, connection, z0)
        cut_sockets(self, s, z0 - 0.01)
        cylinders(self, FEET, FOOT_R, z0 - 0.01, z0 + FOOT_DEPTH, s, cut=True)
        self.paint(CASE_COLOR)
        _bottom_anchors(self, s, FEET, z0)


@part(
    category="TOTEM/Printed parts",
    name="Tented case bottom",
    bom={"procurement": "make", "material": "Printed plastic", "designation": "TOTEM tented bottom"},
)
class TentedBottom(Part):
    """Bottom with two recesses for folding laptop risers, which tilt the half
    by 13 or 20 degrees. Fits the same tops as :class:`CaseBottom`.

    Args:
        side: left or right half.
        connection: BLE (power switch), USB (TRRS jack) or TRX (both).
    """

    def __init__(
        self,
        side: OneOf[SIDES] = "left",
        connection: OneOf[CONNECTIONS] = "BLE",
    ):
        super().__init__()
        s = _setup(side, connection)
        self.side, self.connection = side, connection
        prism(self, outer_outline(), TENT_Z, FLOOR[0], s)
        add_bottom_plate(self, s, connection, TENT_Z)
        cut_sockets(self, s, SOCKET_FLOOR_Z)
        for (x, y), angle, up in RISERS:
            self._riser(s, x, y, angle, up)
        self._desk_pad(s)
        cylinders(self, TENT_FEET, FOOT_R, TENT_Z - 0.01, TENT_Z + FOOT_DEPTH, s, cut=True)
        self.paint(CASE_COLOR)
        _bottom_anchors(self, s, TENT_FEET, TENT_Z)
        for i, ((x, y), angle, up) in enumerate(RISERS):
            a = math.radians(angle)
            at = make_anchor(f"riser_{i}", (s * x, y, RISER_Z), z_axis=(0, 0, -1),
                             x_axis=(s * math.cos(a), math.sin(a), 0))  # fmt: skip
            self.add_interface(PlaneFace(name="riser"), self.add_anchor(at), group="risers")

    def _riser(self, s, x, y, angle, up):
        """One recess; the foot folds out over the wall on the ``up`` side."""
        length, width, _ = RISER
        z = RISER_Z - RISER_FLARE
        full, small = riser_outline(), riser_outline(-RISER_FLARE)
        prism(self, place(full, x, y, angle), TENT_Z - 0.01, z, s, cut=True)
        flare(self, self.xy(), place(full, x, y, angle), z, place(small, x, y, angle), RISER_Z, s)
        x1 = length / 2
        far = sorted((0.0, up * (width / 2 + 12.0)))
        gate = box(x1 - RISER_GATE, x1, *far)
        # the gate stops at the wall it leaves through
        prism(self, place(gate, x, y, angle), TENT_Z - 0.01, z, s, cut=True)
        inner = box(x1 - RISER_GATE + RISER_FLARE, x1 - RISER_FLARE, *far)
        prism(self, place(inner, x, y, angle), z - 0.01, RISER_Z, s, cut=True)

    def _desk_pad(self, s):
        """Tilt the underside of the outer key so that it lies on the desk."""
        x0 = WEST - OUTSIDE
        rise = math.tan(math.radians(PAD_ANGLE))
        far = 14.0
        wedge = [(x0, TENT_Z), (x0 - far, TENT_Z + far * rise), (x0 - far, TENT_Z - 1), (x0, TENT_Z - 1)]
        k = by_name()["outer_+0"]
        y0, y1 = k.y - 16, k.y + 16
        prism_y(self, wedge, y0, y1, s, cut=True)


def _bottom_anchors(p: Part, s: int, feet, z_face: float) -> None:
    p.add_interface(
        PlaneFace(name="desk"),
        p.add_anchor(make_anchor("desk", (0.0, 0.0, z_face), z_down=True)),
    )
    p.add_anchor(make_anchor("plate", (0.0, 0.0, FLOOR[1])))
    p.add_interface(
        PlaneFace(name="rim"), p.add_anchor(make_anchor("rim", (0.0, 0.0, RIM_Z)))
    )
    for i, (x, y) in enumerate(feet):
        at = make_anchor(f"foot_{i}", (s * x, y, z_face + FOOT_DEPTH), z_down=True)
        p.add_interface(PlaneFace(name="foot"), p.add_anchor(at), group="feet")
    for i, (x, y) in enumerate(POSTS):
        at = make_anchor(f"screw_{i}", (s * x, y, SCREW_SEAT_Z), z_down=True)
        hole = ScrewHole(size="M2", depth=FLOOR[1] - SCREW_SEAT_Z)
        p.add_interface(hole, p.add_anchor(at), group="screws")
