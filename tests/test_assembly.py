"""The assembled halves: nothing shares volume, keys at rest and pressed."""

import pytest
from _geom import bodies, box, clashes, moved, solid

from totem_keyboard import Half
from totem_keyboard.case import FEET, POSTS, RISERS, TENT_FEET
from totem_keyboard.hardware import SCREW_BOTTOM, SCREW_TOP
from totem_keyboard.layout import keys

HALVES = [
    (side, connection, bottom)
    for side in ("left", "right")
    for connection in ("BLE", "USB", "TRX")
    for bottom in ("flat", "tented")
]


@pytest.fixture(scope="module")
def half():
    built = {}

    def get(side="left", connection="BLE", bottom="flat", pressed=0.0):
        at = side, connection, bottom, pressed
        if at not in built:
            built[at] = bodies(
                Half(side=side, connection=connection, bottom=bottom, pressed=pressed)
            )
        return built[at]

    return get


def thread_pairs():
    """A screw and its standoff share the thread, which is not drawn."""
    return {(f"screw_{end}_{i}", f"standoff_{i}") for end in ("top", "bottom") for i in range(4)}


def faults(parts):
    return {k: v for k, v in clashes(parts).items() if k not in thread_pairs()}


@pytest.mark.parametrize("at", HALVES, ids="-".join)
def test_nothing_shares_volume(half, at):
    assert faults(half(*at)) == {}


@pytest.mark.parametrize("side", ("left", "right"))
def test_pressed_keys_stay_clear(half, side):
    assert faults(half(side, "TRX", "flat", 3.0)) == {}


@pytest.mark.parametrize(
    "name, offset",
    (("controller", (0, 0, 3)), ("switch_middle_+0", (1, 0, 0)), ("socket_middle_+0", (0, 1.5, 0)),
     ("cap_middle_+0", (3, 0, 0)), ("jack", (0, 0, 4)), ("screw_top_0", (0, 1, 0))),
)  # fmt: skip
def test_a_part_moved_on_purpose_is_found(half, name, offset):
    parts = dict(half("left", "TRX"))
    parts[name] = moved(parts[name], *offset)
    assert any(name in pair for pair in faults(parts))


@pytest.mark.parametrize("side", ("left", "right"))
def test_every_key_has_its_switch_cap_and_socket(half, side):
    parts, s = half(side), 1 if side == "left" else -1
    for k in keys():
        for kind in ("switch", "cap"):
            lo, hi = box(parts[f"{kind}_{k.name}"])
            assert ((lo + hi) / 2)[:2] == pytest.approx((s * k.x, k.y), abs=0.6)
        assert f"socket_{k.name}" in parts


@pytest.mark.parametrize("at", HALVES, ids="-".join)
def test_every_fastener_is_there(half, at):
    parts = half(*at)
    n = lambda kind: sum(name.startswith(kind + "_") for name in parts)  # noqa: E731
    tented = at[2] == "tented"
    assert n("standoff") == n("screw_top") == n("screw_bottom") == len(POSTS)
    assert n("foot") == len(TENT_FEET if tented else FEET)
    assert n("riser") == (len(RISERS) if tented else 0)


@pytest.mark.parametrize("bottom", ("flat", "tented"))
def test_screws_hold_and_do_not_meet(half, bottom):
    parts = half("left", "BLE", bottom)
    for i in range(len(POSTS)):
        top, low, post = (parts[f"{n}_{i}"][0] for n in ("screw_top", "screw_bottom", "standoff"))
        z0, z1 = post.bounds[:, 2]
        # at least one diameter of thread in the brass, from each side
        assert z1 - top.bounds[0, 2] >= 2.0 and low.bounds[1, 2] - z0 >= 2.0
        assert top.bounds[0, 2] - low.bounds[1, 2] >= 0.3
        assert top.extents[2] == pytest.approx(SCREW_TOP, abs=0.01)
        assert low.extents[2] == pytest.approx(SCREW_BOTTOM, abs=0.01)
        assert (solid(top) ^ solid(post)).volume() > 1.0


def test_screw_heads_are_flush(half):
    parts = half("left", "BLE", "flat")
    for i in range(len(POSTS)):
        assert parts[f"screw_top_{i}"][0].bounds[1, 2] <= parts["top"][0].bounds[1, 2] + 0.02
        assert parts[f"screw_bottom_{i}"][0].bounds[0, 2] >= parts["bottom"][0].bounds[0, 2]
