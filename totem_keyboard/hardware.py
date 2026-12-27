"""The parts that go into the case.

Switches, sockets, keycaps and the bare board come from ``cadbuildr-keyboards``,
the controllers from ``cadbuildr-vendor-seeed``, the TRRS jack
and the round standoffs from ``cadbuildr-electronics``, the screws from
``cadbuildr-stdlib``.

Drawn here are the parts no library has: the reset button and the power switch,
from their makers' drawings, and three parts sold without a maker's name: battery,
rubber foot, laptop riser. ``bom/bom.csv`` names the class of every part.

Frame of a part drawn here: Z = 0 is the face it is mounted on, +Z up; anchor
``seat`` lies on that face. The button and the switch point to +Y.
"""

from __future__ import annotations

import math

from cadbuildr.electronics import RoundStandoff
from cadbuildr.electronics.components import AudioJack
from cadbuildr.electronics.interfaces import ConnectorPort
from cadbuildr.foundation import Part, make_anchor
from cadbuildr.foundation.interfaces import PlaneFace
from cadbuildr.foundation.library import OneOf, part
from cadbuildr.keyboards import (
    ChocHotswapSocket,
    ChocV1Switch,
    KeyboardBoard,
    KeyPosition,
    MBKKeycap,
    Mount,
)
from cadbuildr.stdlib.fasteners import CountersunkSlottedScrew
from cadbuildr.vendors.seeed import XIAORP2040, XIAOnRF52840

from .case import NORTH, POSTS, RESET_PINS, RESET_TABS, SIDES, WEST, case_outline
from .geometry import box, cylinders, mirrored, prism, rounded
from .layout import keys

BOARD_T = 1.6
# Components on the board: centre in the half frame, and the turn of the part.
CONTROLLER = (WEST + 10.5, 11.568, 90.0)  # USB-C towards the outer side
JACK = (53.07, NORTH - AudioJack.L / 2, 180.0)
RESET = (37.87, 19.82, 0.0)
POWER = (-19.98, 20.0, 0.0)
BATTERY = (-11.3, -45.7, 0.0)
BATTERY_PADS = {"plus": (1.87, -27.83), "minus": (6.87, -27.83)}


def _block(p, width, depth, z0, z1, x=0.0, y=0.0):
    prism(p, box(x - width / 2, x + width / 2, y - depth / 2, y + depth / 2), z0, z1)


def _bought(name, designation):
    return part(
        category="TOTEM/Bought parts",
        name=name,
        bom={"procurement": "buy", "designation": designation},
    )


class _Bought(Part):
    COLOR = "#8a8d91"

    def __init__(self):
        super().__init__()
        self.build()
        self.paint(self.COLOR)
        self.add_interface(
            PlaneFace(name="seat"),
            self.add_anchor(make_anchor("seat", (0.0, 0.0, 0.0), z_down=True)),
        )


@_bought("Reset button", "Alps Alpine SKHLLCA010 push button")
class ResetButton(_Bought):
    """Alps Alpine SKHL series, horizontal type: 7.3 x 4.3 mm body, 3 x 1.6 mm
    stem 2.5 mm above the board and 3.72 mm in front of the pins, terminals 2.5 mm
    long.

    From https://nonprod.docs.rs-online.com/c3be/0900766b80371c95.pdf. The depth
    of the body and its height over the board are scaled off the drawing; the
    snap-in legs are drawn straight. Origin between the two pins."""

    def build(self):
        _block(self, 7.3, 5.7, 0.7, 4.3, y=-0.5)
        _block(self, 1.28, 0.32, 0.0, 0.8, y=2.19)
        _block(self, 3.35, 0.5, 1.52, 3.48, y=2.45)
        _block(self, 3.0, 1.4, 1.7, 3.3, y=3.02)
        for x in (-2.5, 2.5):
            _block(self, 0.5, 0.3, -2.5, 0.8, x=x)
        for x in (-3.5, 3.5):
            _block(self, 0.3, 1.0, -2.5, 0.8, x=x, y=-2.5)


@_bought("Power switch", "Shou Han MSK12C02 slide switch")
class PowerSwitch(_Bought):
    """Shou Han MSK12C02: 2.8 mm deep, 1.4 mm high, 1.6 mm lever travel.

    From https://cdn.shopify.com/s/files/1/0227/9171/6941/files/MSK12C02.pdf. The
    6.7 mm body and the lever are measured on a model; the lever is in the middle
    of its travel. The solder tabs are left out."""

    def build(self):
        _block(self, 6.7, 2.8, 0.0, 1.4)
        _block(self, 1.5, 2.7, 0.2, 1.2, y=2.7)


@_bought("Battery", "3.7 V LiPo cell with protection, 22 x 15 x 7.5 mm at most")
class Battery(_Bought):
    """The largest cell the build guide allows. Its two wires leave beside one
    corner, at the ports ``plus`` and ``minus``.

    Args:
        side: the half it lies in: the cell for the right half is turned over.
    """

    COLOR = "#b9bcc0"
    LEADS = {"plus": 7.1, "minus": 9.1}  # X of the wires in the left half
    LEAD_Z = 0.7

    def __init__(self, side: OneOf[SIDES] = "left"):
        self.hand = 1 if side == "left" else -1
        super().__init__()
        for name, x in self.LEADS.items():
            at = make_anchor(name, (self.hand * x, 7.5, self.LEAD_Z), z_axis=(0, 1, 0))
            self.add_interface(ConnectorPort(kind="solder"), self.add_anchor(at), group="leads")

    def build(self):
        _block(self, 22.0, 15.0, 0.0, 7.5)


@_bought("Rubber foot", "Adhesive rubber foot, 8.5 mm")
class RubberFoot(_Bought):
    """8.5 mm across (build guide); 2 mm high is an estimate."""

    COLOR = "#3a3a3c"

    def build(self):
        cylinders(self, [(0.0, 0.0)], 4.25, 0.0, 2.0)


@_bought("Laptop riser", "Adhesive folding laptop riser, 58 x 16 mm at most")
class LaptopRiser(_Bought):
    """Folded flat, a little smaller than its recess in the tented bottom. No
    maker is named: the leg that folds out is not drawn. Stuck on by ``seat``."""

    LENGTH, WIDTH, HEIGHT = 57.0, 15.0, 3.6

    def build(self):
        w, d = self.LENGTH / 2, self.WIDTH / 2
        prism(self, rounded(box(-w, w, -d, d), 3.5), 0.0, self.HEIGHT)


#: Parts drawn in this project because no library has them.
DRAWN_HERE = (ResetButton, PowerSwitch, Battery, RubberFoot, LaptopRiser)


def circuit_board(side: str = "left") -> KeyboardBoard:
    """The bare board of a half, with an anchor for each component on it. Its
    outline is the bottom plate of the case."""
    s = 1 if side == "left" else -1
    outline = case_outline(0.0)
    board = KeyboardBoard(
        keys=[KeyPosition(k.name, s * k.x, k.y, s * k.angle) for k in keys()],
        outline=mirrored(outline) if s < 0 else outline,
        mounts=[Mount(s * x, y, d=3.2) for x, y in POSTS],
        thickness=BOARD_T,
        hotswap=True,
    )
    for holes, radius in ((RESET_PINS, 0.5), (RESET_TABS, 0.65)):
        cylinders(board, holes, radius, -0.01, BOARD_T + 0.01, s, cut=True)
    for name, (x, y, turn) in dict(
        controller=CONTROLLER, jack=JACK, reset=RESET, power=POWER, battery=BATTERY
    ).items():
        a = math.radians(s * turn)
        at = make_anchor(name, (s * x, y, BOARD_T), z_axis=(0, 0, 1),
                         x_axis=(math.cos(a), math.sin(a), 0))  # fmt: skip
        board.add_interface(PlaneFace(name=name), board.add_anchor(at))
    # a wire lies on the board and comes to its pad from the battery
    for name, (x, y) in BATTERY_PADS.items():
        at = make_anchor(f"pad_{name}", (s * x, y, BOARD_T + Battery.LEAD_Z), z_axis=(0, -1, 0))
        board.add_interface(ConnectorPort(kind="solder-pads"), board.add_anchor(at), group="pads")
    return board


# Screw lengths. A 6 mm screw from both sides leaves the lower one 1 mm of
# thread in the 6 mm standoff, because it starts 5 mm below it.
SCREW_TOP, SCREW_BOTTOM = 4, 8


def screw(length: int) -> CountersunkSlottedScrew:
    """M2 countersunk, without the modelled thread."""
    return CountersunkSlottedScrew("M2", length, with_thread=False)


def standoff() -> RoundStandoff:
    """The 6 mm round standoff that hangs in the posts of the top."""
    return RoundStandoff("M2", 6, d=3.0)


__all__ = [
    "AudioJack",
    "Battery",
    "ChocHotswapSocket",
    "ChocV1Switch",
    "DRAWN_HERE",
    "MBKKeycap",
    "LaptopRiser",
    "PowerSwitch",
    "ResetButton",
    "RubberFoot",
    "SCREW_BOTTOM",
    "SCREW_TOP",
    "XIAORP2040",
    "XIAOnRF52840",
    "circuit_board",
    "screw",
    "standoff",
]
