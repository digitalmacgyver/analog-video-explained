"""Layout grid for the corrector chapter: where every panel of the store stage sits, and the axis its panels share.

Same frame, margins, title and caption band as chapter 1, and the same two
columns as chapter 2 (`avlib/tape_layout.py`): a narrow left column for what
the box has and does, a wide right column for the signal going through it.

    y  3.34  act title
    y  2.82  headings
       +-----------+   +------------------------------------------+
       | GLASS     |   | IN     (signal off the tape)             |
       | (PICTURE) |   +------------------------------------------+
       +-----------+    "Waiting in the store"
        In the store   [ SHELF  (one bar for each line)           ]
        [ GAUGE ]       "Signal sent on"
         empty  full   +------------------------------------------+
                       | OUT    (same x axis as IN and SHELF)     |
                       +------------------------------------------+
                         legend
    y -3.45  caption

The screen stage (the opening, and the first and last acts) is chapter 2's.
"""

from __future__ import annotations

from . import tape_layout as tl
from .layout import AxisMap, Box

LEFT, RIGHT = tl.LEFT_COLUMN, tl.RIGHT_COLUMN

# ---- right column: the signal on its way through, top to bottom
IN = Box(RIGHT.left, RIGHT.right, 1.04, tl.TOP)
SHELF_HEADING_Y = 0.62
SHELF = Box(RIGHT.left, RIGHT.right, -0.14, 0.42)
OUT_HEADING_Y = -0.56
OUT = Box(RIGHT.left, RIGHT.right, IN.bottom - tl.TOP + (OUT_HEADING_Y - 0.20), OUT_HEADING_Y - 0.20)     # as tall as IN
LEGEND_Y = tl.LEGEND_Y
LINES = 3.0                          # line periods across the three of them
AXIS = AxisMap(0.0, LINES, RIGHT.left + tl.TRACE_PAD, RIGHT.right - tl.TRACE_PAD)

# ---- left column: a small television showing what is sent on, and how full the store is
GLASS_MARGIN = 0.16                  # from the glass to the picture, all round
GLASS = Box(LEFT.left, LEFT.right, tl.TOP - ((LEFT.width - 2 * GLASS_MARGIN) * 3 / 4 + 2 * GLASS_MARGIN), tl.TOP)
PICTURE = Box(GLASS.left + GLASS_MARGIN, GLASS.right - GLASS_MARGIN, GLASS.bottom + GLASS_MARGIN, GLASS.top - GLASS_MARGIN)
X_AXIS = AxisMap(0.0, 1.0, PICTURE.left, PICTURE.right)            # beam x -> scene x on the small screen
GAUGE = tl.DRUM_SPEED                # the slot; its heading sits above, its words below


def row_axis(rows: int) -> AxisMap:
    """Row number (0 = top row, at its centre) -> scene y, on the small screen."""
    return AxisMap(-0.5, rows - 0.5, PICTURE.top, PICTURE.bottom)
