# TOTEM keyboard case

Parametric Python CAD of the printed case of **TOTEM**, the 38-key split
keyboard by GEIST: tops, bottoms and tented bottoms, left and right, wireless or
wired. It follows version 0.8, and assembles with its switches, keycaps and
electronics.

![The keyboard with its cables](preview.png)

[Project page](https://cadbuildr--totem-keyboard.cadbuildr.io/) ·
[Turn it around in 3D](https://hub.cadbuildr.com/projects/cadbuildr/totem-keyboard) ·
[Original project](https://github.com/GEIGEIGEIST/TOTEM)

> An independent remake, not made or endorsed by the TOTEM authors.

## Install

You need [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/cadbuildr/totem-keyboard-cad && cd totem-keyboard-cad
uv sync
uv run pytest
```

## Use

```python
from cadbuildr.foundation import show
from totem_keyboard import CaseBottom, CaseTop, Half, Keyboard, TentedBottom

show(Half(side="left", connection="BLE"))          # a half with everything in it
show(Half(side="right", bottom="tented", pressed=3))
show(Keyboard(connection="USB"))                   # both halves and their cables
show(Half(cables=False))                           # without the cables
show(CaseTop(side="left", connection="BLE"))       # power switch
show(CaseTop(side="right", connection="TRX"))      # power switch and TRRS jack
show(CaseTop(standoff_d=3.6))                      # wider standoffs
show(CaseBottom(side="left", connection="USB"))    # TRRS jack
show(TentedBottom(side="left", connection="TRX"))  # for folding laptop risers
```

| `connection` | Openings |
|---|---|
| `BLE` | USB-C, reset, power switch |
| `USB` | USB-C, reset, TRRS jack |
| `TRX` | USB-C, reset, power switch, TRRS jack |

## How it is built

`layout.py` holds one table: five columns with their stagger and splay, three
thumb keys. Each key takes a cell of 18.5 x 17.5 mm, and the edges of these
cells, moved outward by a named offset, make the bottom plate, the pocket of the
top, the outer face, the keycap opening and the bays for the electronics.

```
totem_keyboard/
  layout.py      key table and cells
  geometry.py    outlines from edges, prisms, ruled cuts
  case.py        CaseTop, CaseBottom, TentedBottom
  hardware.py    the parts that go into the case, and the bare board
  assembly.py    Half: one half with everything in it; Keyboard: both
views/           the 3D views
bom/             bom.csv, written by make_bom.py
site/            the project page
requirements/    what the case has to do, and how that is checked
```

Frame of a half: millimetres, origin at the middle home key, Z = 0 at the
underside of the circuit board, Z up. The right half is the mirror image in X,
except for the socket openings: a switch has only one hand.

To move a column, change its row in `COLUMNS`; walls, bays and openings follow.
The circuit board does not: a new key position needs a new board.

## Bought parts

`bom/bom.csv` names the library class of every bought part.

| Part | Class |
|---|---|
| Kailh Choc v1 switch, hot-swap socket, MBK keycap, bare board | `cadbuildr.keyboards` |
| Seeed XIAO nRF52840 and RP2040 | `cadbuildr.vendors.seeed` |
| TRRS jack, M2 round standoff | `cadbuildr.electronics` |
| M2 countersunk screws | `cadbuildr.stdlib` |

The reset button and the power switch are simple bodies drawn from their makers'
data sheets. The battery, the rubber feet and the folding risers have no maker in
the parts list; they are plain bodies too, the risers folded flat.

In the model the switches clip into the plate and hold the circuit board, which
puts its underside 0.15 mm lower than Z = 0.

## Screws

Four 6 mm standoffs hang in the posts of each top. Screw them in from above with
M2 x 4 countersunk screws and close the bottom with M2 x 8. The build guide lists
M2 x 6 for both; from below that leaves about 1 mm of thread in the standoff, so
the two lengths are chosen here: 2.5 and 3 mm of thread.

## Cables

- **Wired:** a TRRS cable between the halves and a USB-C cable from the left half
  to the computer, drawn as its plug and a short end.
- **Wireless:** two wires in each half, from the battery to the pads of the
  board. Shorten them to about 20 mm. The power switch sits on the board and has
  no wires. A USB-C cable charges the battery; it is not drawn.

Never plug in the TRRS cable while a battery is connected: the build guide warns
that it can damage the controllers.

Routes, wire section and the TRRS cable length are chosen here.

## Simplified

- The diodes are not modelled.
- The board is a bare plate with the outline of the bottom plate, without its
  tracks.
- The generic TRRS jack stands for the PJ320A; keycap height is an estimate.
- The countersunk screws have no modelled thread.

## Not remade

- The TOTEM artwork engraved on the top and under the tented bottom.
- The shallow recess of the pad under the outer key of the tented bottom.
- Four closed hollows inside the published tented bottoms.
- The anti-slip sheet under the outer key of the tented bottom.

## Not tested

No part has been printed, and nothing has been tried with a real circuit board.
Print one half first.

## Credits and licence

TOTEM is designed by [GEIST](https://github.com/GEIGEIGEIST/TOTEM), Copyright
(c) 2022, CERN-OHL-P-2.0. Its README credits Freya and Bubbleology for help with
the case; Bert Plasschaert contributed the tented bottoms. Sizes are measured
from the files at commit `410e566dd47466c0b69279f0d4b3646998c663d4`; no original
file is bundled. This remake is licensed under CERN-OHL-P-2.0 too; see
[LICENSE](LICENSE) and [NOTICE](NOTICE).
