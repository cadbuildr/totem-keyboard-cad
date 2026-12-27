"""Every printed part builds, is one closed body and has the expected size."""

import pytest
from _geom import mesh, solid

from totem_keyboard import CaseBottom, CaseTop, TentedBottom
from totem_keyboard.case import FLOOR, POSTS, RIM_Z, TENT_Z, TOP_Z, WEST_LIP

VARIANTS = [
    (cls, side, connection)
    for cls in (CaseTop, CaseBottom, TentedBottom)
    for side in ("left", "right")
    for connection in ("BLE", "USB", "TRX")
]
# overall sizes of the published files, mm
SIZES = {
    CaseTop: (133.1, 99.0, TOP_Z - RIM_Z),
    TentedBottom: (133.1, 99.0, WEST_LIP[1] - TENT_Z),
}
FLAT_WIDTH = {"left": 125.1, "right": 127.2}


@pytest.fixture(scope="module")
def built():
    return {v: mesh(v[0](side=v[1], connection=v[2])) for v in VARIANTS}


@pytest.mark.parametrize("v", VARIANTS, ids=lambda v: f"{v[0].__name__}-{v[1]}-{v[2]}")
def test_closed_single_body_of_the_expected_size(built, v):
    m = built[v]
    assert m.is_watertight and m.volume > 0
    assert len(solid(m).decompose()) == 1
    size = SIZES.get(v[0]) or (FLAT_WIDTH[v[1]], 94.5, WEST_LIP[1] - FLOOR[0])
    assert m.extents == pytest.approx(size, abs=0.15)


@pytest.mark.parametrize("bottom", (CaseBottom, TentedBottom))
@pytest.mark.parametrize("side", ("left", "right"))
@pytest.mark.parametrize("connection", ("BLE", "USB", "TRX"))
def test_top_and_bottom_close_without_overlap(built, bottom, side, connection):
    top = solid(built[CaseTop, side, connection])
    low = solid(built[bottom, side, connection])
    assert (top ^ low).volume() < 0.5


def test_halves_share_their_screw_positions():
    for i, (x, y) in enumerate(POSTS):
        for side, s in (("left", 1), ("right", -1)):
            for part, name in (
                (CaseTop(side=side), f"standoff_{i}"),
                (CaseBottom(side=side), f"screw_{i}"),
            ):
                at = part.anchor(name).frame.position
                assert list(at)[:2] == pytest.approx([s * x, y])


def test_wider_standoffs_only_widen_the_posts():
    plain, wide = mesh(CaseTop()), mesh(CaseTop(standoff_d=4.0))
    assert wide.is_watertight
    assert wide.extents == pytest.approx(plain.extents, abs=0.01)


@pytest.mark.parametrize("bad", ({"side": "up"}, {"connection": "WIFI"}))
def test_unknown_options_are_refused(bad):
    with pytest.raises(ValueError):
        CaseTop(**bad)
