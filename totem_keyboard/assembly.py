"""One half of the keyboard with everything in it, and both halves together."""

from __future__ import annotations

from cadbuildr.electronics.cables import End, Harness
from cadbuildr.foundation import Assembly
from cadbuildr.foundation.compute_functions import tf_in_component
from cadbuildr.foundation.interfaces import PlaneFace
from cadbuildr.foundation.library import OneOf, assembly
from cadbuildr.foundation.math_utils import quaternion_rotate_vector

from .case import CONNECTIONS, SIDES, CaseBottom, CaseTop, TentedBottom
from .hardware import (
    SCREW_BOTTOM,
    SCREW_TOP,
    AudioJack,
    Battery,
    ChocHotswapSocket,
    ChocV1Switch,
    LaptopRiser,
    MBKKeycap,
    PowerSwitch,
    ResetButton,
    RubberFoot,
    XIAORP2040,
    XIAOnRF52840,
    circuit_board,
    screw,
    standoff,
)

USB_TAIL = 60.0  # from the mouth of the port to the end that is drawn
LINK_REACH = 50.0  # how far the TRRS cable goes behind the halves
BOTTOMS = {"flat": CaseBottom, "tented": TentedBottom}


@assembly(category="TOTEM", name="TOTEM half")
class Half(Assembly):
    """A half of the keyboard, assembled in the half frame.

    The switches clip into the top and hold the circuit board; the board carries
    the sockets, the controller, the button and, by connection, the power switch
    with its battery or the TRRS jack.

    Args:
        side: left or right half.
        connection: BLE (XIAO nRF52840), USB (XIAO RP2040) or TRX (XIAO nRF52840).
        bottom: flat or tented.
        pressed: how far every key is pushed down, 0 to 3 mm.
        cables: draw the cables: the battery wires of a half with a battery, a
            short end of the USB-C cable in the left wired half.
    """

    def __init__(
        self,
        side: OneOf[SIDES] = "left",
        connection: OneOf[CONNECTIONS] = "BLE",
        bottom: OneOf[list(BOTTOMS)] = "flat",
        pressed: float = 0.0,
        cables: bool = True,
    ):
        super().__init__()
        if bottom not in BOTTOMS:
            raise ValueError(f"bottom {bottom!r}: pick one of {list(BOTTOMS)}")
        lower = BOTTOMS[bottom]
        options = dict(side=side, connection=connection)
        self.top = self._name("top", CaseTop(**options))
        self.ground(self.top)
        self.bottom = self._mate("bottom", lower(**options), "rim", self.top, "rim")
        self.board = self._mate("board", circuit_board(side), "top", self.top, "board")
        for key in self.board.keys:
            switch = self._mate(f"switch_{key.name}", ChocV1Switch(pressed), "plate",
                                self.top, f"key_{key.name}")  # fmt: skip
            self._mate(f"cap_{key.name}", MBKKeycap(), "stem", switch, "cap")
            self._mate(f"socket_{key.name}", ChocHotswapSocket(), "board",
                       self.board, f"socket_{key.name}")  # fmt: skip
        xiao = XIAORP2040() if connection == "USB" else XIAOnRF52840()
        self.controller = self._mate("controller", xiao, "bottom", self.board, "controller")
        self._mate("reset", ResetButton(), "seat", self.board, "reset")
        if connection in ("BLE", "TRX"):
            self._mate("power", PowerSwitch(), "seat", self.board, "power")
            self.battery = self._mate("battery", Battery(side), "seat", self.board, "battery")
        if connection in ("USB", "TRX"):
            self.jack = AudioJack()
            self.jack.add_interface(PlaneFace(name="jack"), self.jack.anchor("seat"))
            self._mate("jack", self.jack, "seat", self.board, "jack")
        self._fill("standoff", standoff, "top", self.top, "standoffs")
        self._fill("screw_top", lambda: screw(SCREW_TOP), "head_seat", self.top, "screws")
        self._fill("screw_bottom", lambda: screw(SCREW_BOTTOM), "head_seat", self.bottom, "screws")
        self._fill("foot", RubberFoot, "seat", self.bottom, "feet")
        if bottom == "tented":
            self._fill("riser", LaptopRiser, "seat", self.bottom, "risers")
        self.harnesses = []
        if cables and connection != "USB":
            self._battery_wires()
        if cables and connection == "USB" and side == "left":
            self._usb_tail()

    def _battery_wires(self):
        """Two wires from the cell to the pads of the board; both climb
        past the wall of the bay before they turn into the channel of the top."""
        harness = Harness("TOT-W1 BATTERY WIRES")
        for name, color, lead, last in (
            ("plus", "#c0392b", 5.8, 2.8), ("minus", "#1b1b1b", 4.8, 3.2)
        ):  # fmt: skip
            cell, pad = self.battery.interface(name), self.board.interface(f"pad_{name}")
            harness.run(
                f"BATTERY-{name.upper()}", "silicone-1c-awg28",
                End(cell, label="BATTERY", lead=1.0), End(pad, label=f"BOARD {name}", lead=last),
                via=[self._ahead(cell, lead)],
                bend_radius=3.6, color=color,
            )  # fmt: skip
        self._wire(harness)

    def _usb_tail(self):
        """The plug and a short end of the cable to the computer."""
        harness = Harness("TOT-W2 USB CABLE")
        port = self.controller.interface("port_J-USB")
        x, y, z = tf_in_component(port.anchor.frame, self)[0]
        end = (float(x) - USB_TAIL, float(y), float(z))
        harness.run("USB-C", "usb-c-cable", End(port, label="CONTROLLER"),
                    End((end, (1.0, 0.0, 0.0)), connector=None, label="COMPUTER"))  # fmt: skip
        self._wire(harness)

    def _ahead(self, end, distance):
        """The point of the half straight in front of a wire's end."""
        at, turn = tf_in_component(end.anchor.frame, self)
        out = quaternion_rotate_vector(list(turn), [0.0, 0.0, float(distance)])
        return tuple(float(a) + float(b) for a, b in zip(at, out))

    def _wire(self, harness):
        harness.build(self)
        self.harnesses.append(harness)

    @staticmethod
    def _name(name, part):
        part.name.value = name
        return part

    def _mate(self, name, part, own, to, at):
        """Connect two named interfaces."""
        self.connect(self._name(name, part).interface(own), to.interface(at))
        return part

    def _fill(self, name, make, own, to, group):
        """One part on every interface of a group."""
        for i, at in enumerate(to.group(group)):
            self.connect(self._name(f"{name}_{i}", make()).interface(own), at)


@assembly(category="TOTEM", name="TOTEM keyboard")
class Keyboard(Assembly):
    """Both halves on the desk. The wired ones are joined by a TRRS cable.

    Args:
        connection: BLE or USB. TRX halves are used one way or the other, and the
            TRRS cable must not be plugged in while a battery is connected.
        bottom: flat or tented.
        gap: distance between the middle home keys of the halves.
        pressed: how far every key is pushed down, 0 to 3 mm.
        cables: draw the cables.
    """

    def __init__(
        self,
        connection: OneOf[["BLE", "USB"]] = "USB",
        bottom: OneOf[list(BOTTOMS)] = "flat",
        gap: float = 240.0,
        pressed: float = 0.0,
        cables: bool = True,
    ):
        super().__init__()
        if gap < 150.0:
            raise ValueError(f"gap {gap}: the halves need 150 mm or more")
        options = dict(connection=connection, bottom=bottom, pressed=pressed, cables=cables)
        self.left, self.right = Half(side="left", **options), Half(side="right", **options)
        for name, half, x in (("left", self.left, -gap / 2), ("right", self.right, gap / 2)):
            half.name.value = name
            half.translate_x(x)
            self.add_component(half)
        self.harnesses = []
        if cables and connection == "USB":
            self._link()

    def _link(self):
        harness = Harness("TOT-W3 TRRS CABLE")
        ports = [half.jack.interface("port") for half in (self.left, self.right)]
        (x0, y, z), (x1, _, _) = (tf_in_component(p.anchor.frame, self)[0] for p in ports)
        harness.run(
            "TRRS", "trrs-cable",
            End(ports[0], label="LEFT HALF"), End(ports[1], label="RIGHT HALF"),
            via=[(x0, y + LINK_REACH, z), (x1, y + LINK_REACH, z)],
        )  # fmt: skip
        harness.build(self)
        self.harnesses.append(harness)


__all__ = ["BOTTOMS", "Half", "Keyboard"]
