"""bom.csv is what make_bom.py writes, and the quantities follow the model."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "bom"))

from make_bom import render, rows  # noqa: E402


def test_file_is_up_to_date():
    assert (ROOT / "bom" / "bom.csv").read_text() == render()


def test_38_switches_and_8_screws_from_each_side():
    n = {r["description"]: r["quantity"] for r in rows()}
    assert n["Kailh Choc v1 (PG1350) switch"] == 38
    assert n["M2 x 4 countersunk screw"] == n["M2 x 8 countersunk screw"] == 8
