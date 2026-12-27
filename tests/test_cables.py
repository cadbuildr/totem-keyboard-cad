"""Cables: each version has its own, both ends seated, nothing in their way."""

import csv
from pathlib import Path

import pytest
from _geom import bodies, box, clashes, moved
from test_assembly import faults

from totem_keyboard import Half, Keyboard
from totem_keyboard.hardware import BATTERY_PADS, BOARD_T

BOM = Path(__file__).resolve().parent.parent / "bom" / "bom.csv"
OWN = {
    ("left", "BLE"): {"BATTERY-PLUS", "BATTERY-MINUS"},
    ("right", "BLE"): {"BATTERY-PLUS", "BATTERY-MINUS"},
    ("left", "TRX"): {"BATTERY-PLUS", "BATTERY-MINUS"},
    ("right", "TRX"): {"BATTERY-PLUS", "BATTERY-MINUS"},
    ("left", "USB"): {"USB-C"},
    ("right", "USB"): set(),
}


def runs(half):
    return {r.name: r for h in half.harnesses for r in h.runs}


@pytest.mark.parametrize("at", OWN, ids="-".join)
@pytest.mark.parametrize("bottom", ("flat", "tented"))
def test_each_half_has_its_own_cables_and_they_touch_nothing(at, bottom):
    half = Half(side=at[0], connection=at[1], bottom=bottom)
    parts = bodies(half)
    assert set(runs(half)) == OWN[at] == {n for n in parts if n.isupper()}
    assert [f for h in half.harnesses for f in h.findings()] == []
    assert faults(parts) == {}


def test_cables_can_be_left_out():
    assert not [n for n in bodies(Half(cables=False)) if n.isupper()]
    assert Keyboard(cables=False).harnesses == []


@pytest.mark.parametrize("side", ("left", "right"))
def test_battery_wires_end_on_the_battery_and_on_their_pads(side):
    half, s = Half(side=side), 1 if side == "left" else -1
    parts = bodies(half)
    for name, (x, y) in BATTERY_PADS.items():
        lo, hi = box(parts[f"BATTERY-{name.upper()}"])
        assert hi[1] == pytest.approx(y, abs=0.05)
        assert lo[1] == pytest.approx(box(parts["battery"])[1][1], abs=0.05)
        pad = half.board.anchor(f"pad_{name}").frame.position
        assert list(pad)[:2] == pytest.approx([s * x, y]) and pad[2] > BOARD_T
        assert 10 <= runs(half)[f"BATTERY-{name.upper()}"].cut_length <= 20


def test_a_cable_moved_on_purpose_is_found():
    parts = bodies(Half(connection="BLE"))
    parts["BATTERY-PLUS"] = moved(parts["BATTERY-PLUS"], 0, 0, -0.5)
    assert any("BATTERY-PLUS" in pair for pair in clashes(parts))


def test_the_trrs_cable_joins_the_halves():
    pair = Keyboard(connection="USB")
    (run,) = runs(pair).values()
    assert [p.kind for p in run.resolved.plugs] == ["audio-3.5"] * 2
    assert pair.harnesses[0].findings() == []
    assert run.section.stock_length(run.cut_length) == 300.0
    parts = bodies(pair)
    assert set(parts) == {"left", "right", "TRRS"}
    assert clashes(parts) == {}


def test_the_bom_lists_every_cable():
    rows = {r["description"]: int(r["quantity"]) for r in csv.DictReader(BOM.open())}
    assert rows["TRRS cable, 3.5 mm plugs, 300 mm or longer"] == 1
    assert rows["USB-C cable"] == 1
    assert rows["Silicone wire 28 AWG, red, 20 mm"] == 2
    assert rows["Silicone wire 28 AWG, black, 20 mm"] == 2
