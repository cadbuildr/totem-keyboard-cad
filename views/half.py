"""The left half, wireless, with everything in it."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from totem_keyboard import Half

show(Half(side="left", connection="BLE"))
