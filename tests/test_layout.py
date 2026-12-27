"""The key table: 19 keys a half, stagger and splay as written (no kernel)."""

import math

import pytest

from totem_keyboard.geometry import mirrored, rounded
from totem_keyboard.layout import KEY_PITCH, by_name, keys


def test_nineteen_keys_a_half_with_unique_names():
    assert len(keys()) == len(by_name()) == 19


def test_keys_of_a_column_are_one_pitch_apart():
    k = by_name()
    for column in ("pinky", "ring", "middle", "index", "inner"):
        for low, high in ((-1, 0), (0, 1)):
            a, b = k[f"{column}_{low:+d}"], k[f"{column}_{high:+d}"]
            assert math.hypot(b.x - a.x, b.y - a.y) == pytest.approx(KEY_PITCH)
            assert a.angle == b.angle


def test_fillet_bulges_to_the_outside_of_a_corner():
    square = [(0, 0), (10, 0), (10, 10), (0, 10)]
    assert all(p[2] > 0 for p in rounded(square, 1.0) if len(p) == 3)


def test_mirroring_twice_gives_the_outline_back():
    outline = [(0, 0), (4, 0, 0.3), (4, 3), (0, 3, -0.2)]
    twice = mirrored(mirrored(outline))
    assert [(p[0], p[1]) for p in twice] == [(p[0], p[1]) for p in outline]
    assert [p[2] for p in twice] == [0.0, 0.3, 0.0, -0.2]
