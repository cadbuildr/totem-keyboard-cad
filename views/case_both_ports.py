"""The top with openings for the power switch and the TRRS jack."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cadbuildr.foundation import show

from totem_keyboard import CaseTop

show(CaseTop(side="left", connection="TRX"))
