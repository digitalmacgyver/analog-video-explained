"""Layout grid for Appendix B1 (color): where every panel sits, the axes panels share, and this video's own colors.

Same frame, margins, title and caption band as chapters 1 to 3.

    Line stage (acts 1, 2, 3, 5)                          Separation stage (act 4)
    y  3.34  act title                                     act title
    y  2.82  "Signal on the wire"                          "Picture sent"    "Signal on the wire"
       +----------------------------------------------+    +-----------+    +------------------------+
       | PLOT  one line across (LINE_AXIS)             |    | SENT      |    | WIRE                   |
       +----------------------------------------------+    +-----------+    +------------------------+
       "A color television paints"                         "Picture painted" "Taken as brightness"
               [ COLOR_ROW, on the plot's own axis    ]    +-----------+    +------------------------+
                 white  yellow  cyan  ...   (NAMES_Y)      | PAINTED   |    | BRIGHT                 |
       "A black-and-white television paints"               +-----------+    +------------------------+
               [ MONO_ROW                             ]                     "Taken as color"
          or   "The ripple, up close"   legend                              +------------------------+
       +----------------------------------------------+                    | PART                   |
       | CLOSE  names, a band of color, two ripples    |                    +------------------------+
       +----------------------------------------------+                     (all three on SEP_AXIS; BIG, the painted
                                                                             picture again, takes their place at speed)
    y -3.45  caption                                       caption

The opening uses chapter 1's screen box and title block, with a pair of
lamps where chapter 2's opening has its own (`tape_layout.SOURCE`).
"""

from __future__ import annotations

from . import style
from .layout import HEADING_Y, SAFE_X, SUBHEADING_Y, AxisMap, Box  # noqa: F401
from .raster import AE, AS
from .tape_layout import BOTTOM, SOURCE, TOP, TRACE_PAD, ire_axis, time_axis  # noqa: F401

# ---- this video's colors (the rest are the series': `avlib/style.py`)
COLOR_PART = "#E879F9"        # what a television takes as color
BRIGHT_PART = style.TEXT      # what it takes as brightness
OWN_RIPPLE = "#B9C4CF"        # the steady ripple a television keeps going itself

HEAD_ROOM = 0.47              # between two stacked panels when the lower one has a heading
HEADING_UP = 0.14             # from a panel's top to its heading's baseline

# ---- line stage: one line of signal, and under it, on the same axis, what it paints
PLOT = Box(-5.66, SAFE_X, 0.95, TOP)
LINE_AXIS = time_axis(PLOT, 1.0)                 # line periods into the sweep -> scene x
PLOT_IRE = ire_axis(PLOT)
IRE_LABEL_X = PLOT.left - 0.14                   # right-hand edge of the figures beside the plot

ROW_X = AxisMap(0.0, 1.0, LINE_AXIS(AS), LINE_AXIS(AE))       # picture x -> scene x: each moment of signal is over what it paints
ROW_MARGIN = SAFE_X - ROW_X(1.0)                 # glass beyond the picture at each end: room for the dot's overshoot
ROW_INSET = 0.08                                 # glass above and below the picture
ROW_HEIGHT = 0.70


def _row(top: float) -> tuple[Box, Box]:
    glass = Box(ROW_X(0.0) - ROW_MARGIN, SAFE_X, top - ROW_HEIGHT, top)
    return glass, Box(ROW_X(0.0), ROW_X(1.0), glass.bottom + ROW_INSET, glass.top - ROW_INSET)


COLOR_HEADING_Y = SUBHEADING_Y
COLOR_ROW, COLOR_PICTURE = _row(COLOR_HEADING_Y - HEADING_UP)
NAMES_Y = COLOR_ROW.bottom - 0.30                # baseline of the bars' names
MONO_HEADING_Y = -1.50
MONO_ROW, MONO_PICTURE = _row(MONO_HEADING_Y - HEADING_UP)


def strip_axis(picture: Box) -> AxisMap:
    """Row number -> scene y for a screen one row tall."""
    return AxisMap(-0.5, 0.5, picture.top, picture.bottom)


# ---- the close-up of the ripple (acts 3 and 5), in the black-and-white row's place
CLOSE_HEADING_Y = -1.12
CLOSE = Box(PLOT.left, SAFE_X, BOTTOM, CLOSE_HEADING_Y - 0.16)
CLOSE_FROM, CLOSE_TO = -0.3, 1.3                 # cycles of the television's own ripple shown; its crests are at 0 and 1
CLOSE_AXIS = AxisMap(CLOSE_FROM, CLOSE_TO, CLOSE.left + TRACE_PAD, CLOSE.right - TRACE_PAD)
CLOSE_NAMES_Y = CLOSE.top - 0.33                 # baseline of the color names
CLOSE_BAND = Box(CLOSE_AXIS(0.0), CLOSE_AXIS(1.0), CLOSE.top - 0.56, CLOSE.top - 0.42)       # from one crest to the next
CLOSE_WAVE_Y = CLOSE.bottom + 0.52               # the middle line of the two ripples
CLOSE_IRE = PLOT_IRE.scale                       # an IRE is as tall here as in the plot above

# ---- separation stage: two small screens, and three plots on one axis
GLASS_X, GLASS_Y = 0.22, 0.165                   # glass round a picture, as chapter 1's screen has
SCREEN_W = 3.10
_PICTURE_H = (SCREEN_W - 2 * GLASS_X) * 3 / 4
SCREEN_H = _PICTURE_H + 2 * GLASS_Y


def _screen(bottom: float) -> tuple[Box, Box]:
    glass = Box(-SAFE_X, -SAFE_X + SCREEN_W, bottom, bottom + SCREEN_H)
    return glass, Box(glass.left + GLASS_X, glass.right - GLASS_X, glass.bottom + GLASS_Y, glass.top - GLASS_Y)


SENT, SENT_PICTURE = _screen(TOP - SCREEN_H)
PAINTED, PAINTED_PICTURE = _screen(BOTTOM)
PAINTED_HEADING_Y = PAINTED.top + HEADING_UP

PLOT_H = (TOP - BOTTOM - 2 * HEAD_ROOM) / 3
SEP_LEFT = -2.30
WIRE = Box(SEP_LEFT, SAFE_X, TOP - PLOT_H, TOP)
BRIGHT = Box(SEP_LEFT, SAFE_X, WIRE.bottom - HEAD_ROOM - PLOT_H, WIRE.bottom - HEAD_ROOM)
PART = Box(SEP_LEFT, SAFE_X, BOTTOM, BOTTOM + PLOT_H)
SEP_AXIS = time_axis(WIRE, 1.0)                  # line periods into the sweep -> scene x, for all three
SEP_LABEL_X = SEP_LEFT - 0.14

# The painted picture again, large, in the plots' place: for when the clock runs too fast for a plot to be read.
_BIG_W = (TOP - BOTTOM - 2 * GLASS_Y) * 4 / 3 + 2 * GLASS_X
BIG = Box((SEP_LEFT + SAFE_X - _BIG_W) / 2, (SEP_LEFT + SAFE_X + _BIG_W) / 2, BOTTOM, TOP)
BIG_PICTURE = Box(BIG.left + GLASS_X, BIG.right - GLASS_X, BIG.bottom + GLASS_Y, BIG.top - GLASS_Y)


def screen_axes(picture: Box, rows: int) -> tuple[AxisMap, AxisMap]:
    """(picture x -> scene x, row number -> scene y) for a screen whose picture fills `picture`."""
    return AxisMap(0.0, 1.0, picture.left, picture.right), AxisMap(-0.5, rows - 0.5, picture.top, picture.bottom)


def part_axis(box: Box) -> AxisMap:
    """IRE about zero -> scene y for a plot of the color part: zero in the middle, an IRE as tall as in `ire_axis(box)`."""
    scale = ire_axis(box).scale
    return AxisMap(-70.0, 70.0, box.cy - 70.0 * scale, box.cy + 70.0 * scale)
