"""Both halves on the desk, wireless, with their battery wires."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from totem_keyboard import Keyboard

show(Keyboard(connection="BLE"))
