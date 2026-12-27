"""The right half on the tented bottom."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from totem_keyboard import Half

show(Half(side="right", connection="BLE", bottom="tented"))
