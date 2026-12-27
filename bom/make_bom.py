"""Write bom/bom.csv: one keyboard, both halves.

Wireless with flat bottoms is the base; the lines that belong to another build
say so in ``variant``. Quantities follow the key table and the screw posts::

    python bom/make_bom.py
"""

import csv
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from totem_keyboard.case import FEET, POSTS, RISERS, TENT_FEET  # noqa: E402
from totem_keyboard.layout import keys  # noqa: E402

COLUMNS = ["find_number", "part_number", "description", "quantity", "unit", "make",
           "material", "variant", "notes"]  # fmt: skip
KEYS, SCREWS = 2 * len(keys()), 2 * len(POSTS)
RESIN = "printed plastic"
LINES = [
    ("Case top, left and right", 2, "make", RESIN, "all", "CaseTop"),
    ("Case bottom, left and right", 2, "make", RESIN, "flat", "CaseBottom"),
    ("Tented bottom, left and right", 2, "make", RESIN, "tented", "TentedBottom"),
    ("TOTEM circuit board 1.6 mm", 2, "buy", "", "all", "cadbuildr.keyboards.KeyboardBoard, bare; made from the original project's files"),
    ("Kailh Choc v1 (PG1350) switch", KEYS, "buy", "", "all", "cadbuildr.keyboards.ChocV1Switch"),
    ("MBK keycap 1u, or another 1u cap for Choc v1", KEYS, "buy", "", "all", "cadbuildr.keyboards.MBKKeycap; 18 x 17 mm key pitch"),
    ("Kailh Choc hot-swap socket", KEYS, "buy", "", "all", "cadbuildr.keyboards.ChocHotswapSocket; optional"),
    ("1N4148W diode SOD-123", KEYS, "buy", "", "all", "cadbuildr.electronics CatalogPart(1N4148W); not in the 3D model"),
    ("Seeed XIAO nRF52840", 2, "buy", "", "BLE", "cadbuildr.vendors.seeed.XIAOnRF52840; also for a build with both openings"),
    ("Seeed XIAO RP2040", 2, "buy", "", "USB", "cadbuildr.vendors.seeed.XIAORP2040"),
    ("Alps SKHLLCA010 push button", 2, "buy", "", "all", "reset; drawn in this project from the Alps Alpine data sheet"),
    ("MSK12C02 slide switch", 2, "buy", "", "BLE", "power; drawn in this project from the Shou Han data sheet"),
    ("LiPo cell 3.7 V, 22 x 15 x 7.5 mm at most", 2, "buy", "", "BLE", "no maker named; drawn in this project at its largest size"),
    ("PJ320A TRRS jack", 2, "buy", "", "USB", "cadbuildr.electronics.components.AudioJack"),
    ("TRRS cable, 3.5 mm plugs, 300 mm or longer", 1, "buy", "", "USB", "cadbuildr.electronics.cables trrs-cable; length chosen here for halves 240 mm apart"),
    ("USB-C cable", 1, "buy", "", "all", "cadbuildr.electronics.cables usb-c-cable; to the computer, or to charge; the plug and a short end are in the 3D model of the wired build"),
    ("Silicone wire 28 AWG, red, 20 mm", 2, "buy", "", "BLE", "cadbuildr.electronics.cables silicone-1c-awg28; comes with the battery, shorten it; section chosen here"),
    ("Silicone wire 28 AWG, black, 20 mm", 2, "buy", "", "BLE", "cadbuildr.electronics.cables silicone-1c-awg28; comes with the battery, shorten it; section chosen here"),
    ("M2 x 6 round standoff, threaded through", SCREWS, "buy", "", "all", "cadbuildr.electronics.RoundStandoff(M2, 6); up to 3.2 mm outside"),
    ("M2 x 4 countersunk screw", SCREWS, "buy", "", "all", "cadbuildr.stdlib CountersunkSlottedScrew(M2, 4); from above; length chosen here, the build guide lists M2 x 6"),
    ("M2 x 8 countersunk screw", SCREWS, "buy", "", "all", "cadbuildr.stdlib CountersunkSlottedScrew(M2, 8); from below; length chosen here, the build guide lists M2 x 6"),
    ("Rubber foot 8.5 mm", 2 * len(FEET), "buy", "", "flat", "no maker named, drawn in this project"),
    ("Rubber foot 8.5 mm", 2 * len(TENT_FEET), "buy", "", "tented", "no maker named, drawn in this project"),
    ("Folding laptop riser", 2 * len(RISERS), "buy", "", "tented", "58 x 16 mm recess, adhesive; no maker named, drawn in this project folded flat"),
]


def rows() -> list[dict]:
    out, count = [], {"make": 0, "buy": 0}
    for i, (text, qty, make, material, variant, note) in enumerate(LINES, start=1):
        count[make] += 1
        number = f"TOT-{1 if make == 'make' else 2}{count[make]:02d}"
        values = (i, number, text, qty, "ea", make, material, variant, note)
        out.append(dict(zip(COLUMNS, values)))
    return out


def render() -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows())
    return buf.getvalue()


if __name__ == "__main__":
    (ROOT / "bom" / "bom.csv").write_text(render())
    print("wrote bom/bom.csv")
