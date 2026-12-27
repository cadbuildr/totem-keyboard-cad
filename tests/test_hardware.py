"""The parts that go into the case are closed and have the sizes it needs."""

import pytest
from _geom import mesh

from totem_keyboard import case
from totem_keyboard.hardware import (
    DRAWN_HERE,
    SCREW_BOTTOM,
    MBKKeycap,
    circuit_board,
    screw,
    standoff,
)
from totem_keyboard.layout import KEY_PITCH, keys


@pytest.mark.parametrize("cls", DRAWN_HERE, ids=lambda c: c.__name__)
def test_parts_drawn_here_are_closed(cls):
    m = mesh(cls())
    assert m.is_watertight and m.volume > 0


def test_standoff_and_screw_fit_the_posts():
    assert mesh(standoff()).extents[0] / 2 < case.STANDOFF_HOLE_R
    assert mesh(screw(SCREW_BOTTOM)).extents[0] / 2 < case.SCREW_HEAD_R


def test_keycaps_fit_the_key_pitch():
    size = mesh(MBKKeycap()).extents
    assert max(size[0], size[1]) < 18.5 and min(size[0], size[1]) < KEY_PITCH


@pytest.mark.parametrize("side", ("left", "right"))
def test_board_has_a_seat_for_every_key(side):
    s = 1 if side == "left" else -1
    board = circuit_board(side)
    assert mesh(board).is_watertight
    for k in keys():
        x, y, _ = board.anchor(f"key_{k.name}").frame.position
        assert (x, y) == pytest.approx((s * k.x, k.y))
