"""Layout grid for the color-under appendix: where every panel of its stages sits, and the axes panels share.

Same frame, margins, title, caption band and two columns as appendix C
(`avlib/rf_layout.py`): a narrow left column for small televisions, a gauge
or a diagram, a wide right column for what the act is about.

    y  3.34  act title
    y  2.82  headings
       carrier stage (act 1)                        map stage (acts 2 to 4)
       [ TV ]    +---------------------------+      +---------+  +---------------------------+
                 | DIRECT   (signal plot)    |      | GLASS   |  | SIGNAL_MAP                |
                 +---------------------------+      | (rl's)  |  +---------------------------+
        Carrier   "The carrier on the tape"         +---------+   "On the tape"
        speed    +---------------------------+       heading     +---------------------------+
        [gauge]  | CARRIER  (wave)           |         |         | TAPE_MAP                  |
                 +---------------------------+       [box]       |                           |
                  "Read back ..."                     | |        +---------------------------+
       [ TV ]    +---------------------------+     two names      0   1   2   3 ...  megahertz
                 | READ     (signal plot)    |                    slower                 faster
                 +---------------------------+
    y -3.45  caption

The three plots of the carrier stage are two line periods wide on appendix
E's own time axis (`AXIS`), so a moment of the signal, of the carrier and of
what is read back are one above another. The two maps share one megahertz
axis (`MHZ_AXIS`), so a place in the signal is directly above the same place
on the tape.
"""

from __future__ import annotations

from . import layout
from . import rf_layout as rl
from .layout import AxisMap, Box

LEFT, RIGHT = rl.LEFT, rl.RIGHT
TOP, BOTTOM = rl.TOP, rl.BOTTOM
HEADING_UP = rl.HEADING_UP                   # from a panel's top to its heading's baseline
LABEL_X = rl.LABEL_X                         # right-hand edge of the figures beside a signal plot
LINES = rl.LINES                             # line periods across every plot against time
AXIS = rl.AXIS                               # appendix C's time axis, shared by this appendix's plots

# ---- carrier stage: three plots, one above another, on the one time axis
ROW_GAP = 0.62                               # from one plot's bottom to the next one's top: room for a heading
ROW_TALL = (TOP - BOTTOM - 2 * ROW_GAP) / 3
ROWS = tuple(Box(RIGHT.left, RIGHT.right, TOP - i * (ROW_TALL + ROW_GAP) - ROW_TALL, TOP - i * (ROW_TALL + ROW_GAP))
             for i in range(3))
DIRECT, CARRIER, READ = ROWS                 # the signal recorded as it is; the carrier on the tape; what is read from its speed
ROW_HEADINGS = tuple(box.top + HEADING_UP for box in ROWS)
PATCH_INSET = 0.03                           # the shading over the weak patch stops this far inside a plot's frame

# A small television beside the first plot and one beside the last, each as tall as its plot.
SCREEN_MARGIN = 0.13                         # from the glass to the picture, all round


def glass_beside(row: Box) -> Box:
    """The glass of a small television in the left column, level with `row` and as tall."""
    width = (row.height - 2 * SCREEN_MARGIN) * 4 / 3 + 2 * SCREEN_MARGIN
    return Box(LEFT.left, LEFT.left + width, row.bottom, row.top)


def picture_in(glass: Box) -> Box:
    """The picture area inside a small television's glass."""
    return Box(glass.left + SCREEN_MARGIN, glass.right - SCREEN_MARGIN, glass.bottom + SCREEN_MARGIN,
               glass.top - SCREEN_MARGIN)


GLASS_DIRECT, GLASS_READ = glass_beside(DIRECT), glass_beside(READ)
SPEED = Box(LEFT.left, LEFT.right, CARRIER.cy - 0.12, CARRIER.cy + 0.12)        # the slot of the carrier-speed gauge

# ---- map stage: the picture signal's map, and under it the tape's, on one megahertz axis
MHZ_END = 8.2                                # the fast end of both maps, in megahertz: a little past all a home tape holds
MHZ_AXIS = AxisMap(0.0, MHZ_END, RIGHT.left, RIGHT.right)      # megahertz -> scene x: nothing is slower than no wiggle at all
SIGNAL_MAP = Box(RIGHT.left, RIGHT.right, 1.22, TOP)
MAP_GAP = 0.74                               # between the maps: room for a bracket under the first and the second's heading
TAPE_HEADING_Y = SIGNAL_MAP.bottom - MAP_GAP + HEADING_UP
TAPE_MAP = Box(RIGHT.left, RIGHT.right, -1.98, SIGNAL_MAP.bottom - MAP_GAP)
SIGNAL_FLOOR, SIGNAL_HEADROOM = 0.20, 0.18   # inside the signal's map: under the line its bands stand on, and over the tallest
TAPE_FLOOR, TAPE_HEADROOM = 0.24, 0.50       # inside the tape's map: headroom is where the carrier's name sits
RULER_TICK = 0.08                            # length of the ruler's ticks, down from the tape map's bottom
RULER_Y = TAPE_MAP.bottom - 0.36             # baseline of the ruler's figures
ENDS_Y = RULER_Y - 0.40                      # baseline of "slower" and "faster", and of what a megahertz is
RULER_MARKS = tuple(range(9))                # whole megahertz that get a tick and a figure

# The left column of the map stage: appendix C's small television, and under it the box that takes the signal apart.
GLASS, PICTURE = rl.GLASS, rl.PICTURE
PARTS_HEADING_Y = 0.16
PARTS = Box(LEFT.left, LEFT.right, -2.50, -0.06)               # the diagram's room
PARTS_BOX_TALL, PARTS_BOX_WIDE = 0.62, 1.70
STEM, FORK = 0.55, 0.55                      # length of the single wire, and of each of the pair
WIRE_LABEL = 0.34                            # from the far end of one of the pair to the baseline of its name
WIRE_NAME = 0.20                             # from the baseline of a name over a wire down to the wire's near end
WIRE_GAP = 0.015                             # a wire stops this far short of the box's edge: a hair, so the lint sees two things

# ---- the opening: chapter 1's screen, and beside it the map of what its signal is made of
HOOK_MAP = rl.HOOK_PLOT
HOOK_HEADING_Y = rl.HOOK_HEADING_Y
HOOK_AXIS = AxisMap(0.0, 4.9, HOOK_MAP.left, HOOK_MAP.right)
HOOK_ENDS_Y = HOOK_MAP.bottom - 0.36


def row_axis(picture: Box, rows: int) -> AxisMap:
    """Row number (0 = top row, at its center) -> scene y, for a screen whose picture area is `picture`."""
    return AxisMap(-0.5, rows - 0.5, picture.top, picture.bottom)


def x_axis(picture: Box) -> AxisMap:
    """The dot's x (0 = left edge of the picture, 1 = right edge) -> scene x."""
    return AxisMap(0.0, 1.0, picture.left, picture.right)


assert layout.CAPTION_BAND.top < ENDS_Y - 0.10 and PARTS.top < GLASS.bottom
