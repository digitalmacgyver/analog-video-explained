"""Layout grid for the broadcast appendix: where every panel of its stages sits, and the axes panels share.

Same frame, margins, title and caption band as chapter 1, and the same two
columns as chapters 2 and 3 (`avlib/tape_layout.py`): a narrow left column
for labels, a gauge or a small television, a wide right column for what the
act is about. Rows of the right column:

    y  3.34  act title
    y  2.82  headings
       wave stage (act 1)      air stage (act 2)                 map stage (act 3)        receiver stage (act 4)
       +----------------+      +--------+     +-------------+    +-------------------+    +-------------------+
       | SIGNAL         |      | STRIPS |  or | DIAL        |    | DIAL              |    | DIAL              |
       +----------------+      | (three)|     +-------------+    +-------------------+    +-------------------+
        "The carrier"          |        |      2  3  4  5  6       2  3  4  5  6            2  3  4  5  6
       +----------------+      |        |     +-------------+     "Inside channel 4"      +-------------------+
       | CARRIER        |      +--------+     | MIDDLE      |    +-------------------+    | MIDDLE            |
       | (same time     |                     +-------------+    | MAP               |    +-------------------+
       |  axis)         |      +---------------------------+     |                   |    +-------------------+
       +----------------+      | LOWER                     |     +-------------------+    | LOWER             |
         notes                 +---------------------------+       4.5 MHz, 6 MHz         +-------------------+
    y -3.45  caption

Every plot against time in the right column is two line periods wide on one
axis (`AXIS`). The dial is in megahertz (`DIAL_AXIS`), and so is the map of
one channel, measured from the channel's lower edge (`MAP_AXIS`).
"""

from __future__ import annotations

from . import layout
from . import tape_layout as tl
from .layout import AxisMap, Box

LEFT, RIGHT = tl.LEFT_COLUMN, tl.RIGHT_COLUMN
TOP, BOTTOM = tl.TOP, tl.BOTTOM
HEADING_UP = layout.HEADING_Y - TOP          # from a panel's top to its heading's baseline: 0.20
PAD = tl.TRACE_PAD                           # a trace never runs along a frame's edge
LABEL_X = tl.IRE_LABEL_X                     # right-hand edge of the figures and words beside a plot

LINES = 2.0                                  # line periods across every plot against time
AXIS = AxisMap(0.0, LINES, RIGHT.left + PAD, RIGHT.right - PAD)

# ---- wave stage: the picture signal, and under it the carrier it rides on
SIGNAL = Box(RIGHT.left, RIGHT.right, 1.04, TOP)
CARRIER_HEADING_Y = 0.62
CARRIER = Box(RIGHT.left, RIGHT.right, -2.36, CARRIER_HEADING_Y - HEADING_UP)
NOTES_Y = tl.LEGEND_Y                        # baseline of the notes under the carrier
STRENGTH = Box(LEFT.left, LEFT.right, CARRIER.cy - 0.12, CARRIER.cy + 0.12)     # the slot of the strength gauge

# ---- the rows shared by the air, map and receiver stages
DIAL = Box(RIGHT.left, RIGHT.right, 1.72, TOP)
DIAL_NUMBERS_Y = DIAL.bottom - 0.32          # baseline of the channel numbers under the dial
WINDOW_RISE, WINDOW_DROP = 0.04, 0.10        # the tuner's window reaches this far above the dial and below its numbers
MIDDLE_HEADING_Y = 0.94
MIDDLE = Box(RIGHT.left, RIGHT.right, -0.42, MIDDLE_HEADING_Y - HEADING_UP)
LOWER_HEADING_Y = -0.84
LOWER = Box(RIGHT.left, RIGHT.right, BOTTOM, LOWER_HEADING_Y - HEADING_UP)
DIAL_AXIS = AxisMap(50.0, 92.0, RIGHT.left, RIGHT.right)        # megahertz: room either side of channels 2 to 6

# ---- air stage: three stations' carriers, one above another, where the dial and the middle row will be
STRIP_GAP = 0.14
_STRIP = (TOP - MIDDLE.bottom - 2 * STRIP_GAP) / 3
STRIPS = tuple(Box(RIGHT.left, RIGHT.right, TOP - i * (_STRIP + STRIP_GAP) - _STRIP, TOP - i * (_STRIP + STRIP_GAP))
               for i in range(3))

# ---- map stage: one channel, enlarged
MAP = Box(RIGHT.left, RIGHT.right, -1.62, MIDDLE.top)
MAP_AXIS = AxisMap(-2.4, 6.6, RIGHT.left + PAD, RIGHT.right - PAD)      # megahertz above the channel's lower edge
MAP_FLOOR = 0.24                             # inside the map, below the line its marks stand on
MAP_HEADROOM = 0.50                          # inside the map, above the tallest mark: where the carriers' labels sit
LABEL_UP = 0.14                              # from the top of the tallest mark to the baseline of those labels
BRACKET_DROP = 0.18                          # from the map's bottom (or the note above) to a measuring bracket's rail
BRACKET_TEXT = 0.36                          # from a bracket's rail to the baseline of its figure
BRACKET_PITCH = 0.60                         # from one bracket's rail to the next one's
GLOSS_Y = MAP.bottom - BRACKET_DROP - BRACKET_TEXT       # baseline of the first line of the note in the left column

# ---- receiver stage: a small television and the sound, in the left column
GLASS_MARGIN = 0.16                          # from the glass to the picture, all round
GLASS = Box(LEFT.left, LEFT.right, TOP - ((LEFT.width - 2 * GLASS_MARGIN) * 3 / 4 + 2 * GLASS_MARGIN), TOP)
PICTURE = Box(GLASS.left + GLASS_MARGIN, GLASS.right - GLASS_MARGIN, GLASS.bottom + GLASS_MARGIN, GLASS.top - GLASS_MARGIN)
X_AXIS = AxisMap(0.0, 1.0, PICTURE.left, PICTURE.right)         # the dot's x -> scene x on the small screen
SOUND = Box(LEFT.left, LEFT.right, -2.36, LOWER.top)            # level with the picture signal that comes out beside it
SOUND_AXIS = AxisMap(0.0, LINES, SOUND.left + PAD, SOUND.right - PAD)

# ---- the opening: chapter 1's screen, and beside it the signal on its way there
HOOK_PLOT = Box(0.95, layout.SAFE_X, -2.20, layout.CRT.top - 0.52)
HOOK_HEADING_Y = HOOK_PLOT.top + HEADING_UP
HOOK_AXIS = AxisMap(0.0, LINES, HOOK_PLOT.left + PAD, HOOK_PLOT.right - PAD)
HOOK_LABEL_X = HOOK_PLOT.left - 0.14


def row_axis(rows: int) -> AxisMap:
    """Row number (0 = top row, at its centre) -> scene y, on the small screen."""
    return AxisMap(-0.5, rows - 0.5, PICTURE.top, PICTURE.bottom)


def ire_axis(box: Box) -> AxisMap:
    """Signal level in IRE -> scene y, for a signal plot filling `box` (as the other chapters' plots)."""
    return tl.ire_axis(box)
