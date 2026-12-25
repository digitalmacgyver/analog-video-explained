"""Layout grid for Appendix B3 (S-Video): where every panel sits, and the axes panels share.

Same frame, margins, title and caption band as the other videos. The wires
stage is appendix B1's separation stage with its three plots put to a new
use, so that a viewer who has seen that video is on familiar ground: the
same two small screens, the same three boxes on the same time axis.

    Wires stage (acts 1 to 4)                                Side by side (act 5)
    y  3.34  act title                                        act title
    y  2.82  "Picture sent"   brightness, or the guess at it   "One wire, the simple way"     "Two wires"
       +-----------+    +--------------------------------+    +-------------------+   +-------------------+
       | SENT      |    | LANE_TOP                       |    | LEFT              |   | RIGHT             |
       +-----------+    +--------------------------------+    |                   |   |                   |
       "Picture painted" the one wire (the two, added)        |                   |   |                   |
       +-----------+    +--------------------------------+    |                   |   |                   |
       | PAINTED   |    | LANE_MID      (or PLUG, act 4) |    +-------------------+   +-------------------+
       +-----------+    +--------------------------------+      stripes  green magenta   (PAIR_NAMES_Y)
                         color, or the guess at it
                        +--------------------------------+
                        | LANE_LOW                       |
                        +--------------------------------+
    y -3.45  caption                                          caption

The three lanes share one time axis object (`LANE_AXIS`) and one scale of
signal size, so a moment of signal is at the same place across in each and a
ripple is as tall in each. The opening uses chapter 1's screen box and title
block, with a pair of lamps where appendix B1's opening has its own (`CABLE`).
"""

from __future__ import annotations

from . import color_layout as cl
from . import layout, style
from .color_layout import (GLASS_X, GLASS_Y, HEADING_UP, PAINTED, PAINTED_HEADING_Y, PAINTED_PICTURE,  # noqa: F401
                           SENT, SENT_PICTURE, TOP)
from .layout import SAFE_X, Box

# ---- this video's one new color (the rest are the series' and appendix B1's)
GHOST = style.MUTED           # the thin line of what was sent, under a television's guess at it

# ---- the three lanes
LANE_TOP, LANE_MID, LANE_LOW = LANES = (cl.WIRE, cl.BRIGHT, cl.PART)
LANE_AXIS = cl.SEP_AXIS                          # line periods into the sweep -> scene x, for all three
LABEL_X = cl.SEP_LABEL_X                         # right-hand edge of the figures beside a lane
TOP_IRE = cl.ire_axis(LANE_TOP)                  # IRE -> scene y in each lane; an IRE is as tall in all three
MID_IRE = cl.ire_axis(LANE_MID)
LOW_IRE = cl.part_axis(LANE_LOW)                 # the color signal swings about zero, so its zero is the lane's middle
TOP_HEADING_Y = layout.HEADING_Y
MID_HEADING_Y = LANE_MID.top + HEADING_UP
LOW_HEADING_Y = LANE_LOW.top + HEADING_UP

# ---- the plug (act 4), drawn in the middle lane's box, between the two wires
PLUG = LANE_MID
PLUG_X, PLUG_Y = PLUG.center
PLUG_R = 0.60                                    # the round shell
PIN_R = 0.07
# Each pin's place, from the plug's center. The two signals are the upper pair and each one's return is beneath it;
# brightness is on the right, facing the socket (Sony PVM-14L4 operating instructions, p.25). A diagram: the real
# connector's spacing is not copied.
PINS = {"color": (-0.27, 0.15), "bright": (0.27, 0.15), "color_return": (-0.27, -0.14), "bright_return": (0.27, -0.14)}
KEY = Box(PLUG_X - 0.11, PLUG_X + 0.11, PLUG_Y - 0.50, PLUG_Y - 0.30)       # the key that lets the plug in one way round only
PLUG_WORDS_OUT = 0.50                            # from the shell's edge to the words beside it
PLUG_LEADER_GAP = 0.10                           # between the end of a pin's line and its word
PLUG_NAME_Y = PLUG_Y + 0.36                      # baselines: a signal's name,
PLUG_SIZE_Y = PLUG_Y + 0.02                      # its size,
PLUG_RETURN_Y = PLUG_Y - 0.50                    # and its return

# ---- side by side (act 5): two large screens, one picture, two cables
PAIR_GAP = 0.50
PAIR_W = (2 * SAFE_X - PAIR_GAP) / 2
_PAIR_PICTURE_H = (PAIR_W - 2 * GLASS_X) * 3 / 4
PAIR_H = _PAIR_PICTURE_H + 2 * GLASS_Y


def _large(left: float) -> tuple[Box, Box]:
    glass = Box(left, left + PAIR_W, TOP - PAIR_H, TOP)
    return glass, Box(glass.left + GLASS_X, glass.right - GLASS_X, glass.bottom + GLASS_Y, glass.top - GLASS_Y)


LEFT, LEFT_PICTURE = _large(-SAFE_X)
RIGHT, RIGHT_PICTURE = _large(SAFE_X - PAIR_W)
PAIR_NAMES_Y = LEFT.bottom - 0.36                # baseline of the names of the picture's parts, under each screen

# ---- the opening: chapter 1's screen (`layout.CRT`), and two lamps for the cable the picture arrives on
CABLE = cl.SOURCE
CABLE_HEADING_Y = CABLE.top + 0.31
