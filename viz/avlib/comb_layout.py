"""Layout grid for Appendix B2 (comb filters): where every panel sits, and this video's own colors.

Same frame, margins, title and caption band as every chapter. The grid is
appendix B1's (`avlib/color_layout.py`), with one new stage.

    Comb stage (the arithmetic, at walking pace)            Pair stage (the pay-off, two pictures a second)
    y  3.34  act title                                       act title
    y  2.82  "Picture sent"   "This line, and the line before"     "The simple way"         "Comparing each line ..."
       +-----------+    +------------------------+          +----------------------+ +----------------------+
       | SENT      |    | TWO                    |          |                      | |                      |
       +-----------+    +------------------------+          | LEFT                 | | RIGHT                |
       "The two, up close"  "Add the two: taken as brightness"  |                  | |                      |
       +-----------+    +------------------------+          +----------------------+ +----------------------+
       | MIRROR    |    | SUM                    |            the key to a map (KEY_ROWS), under LEFT
       +-----------+    +------------------------+
                        "Take one from the other: taken as color"
                        +------------------------+
                        | DIFFERENCE             |
                        +------------------------+           (TWO, SUM and DIFFERENCE are on `color_layout.SEP_AXIS`)
    y -3.45  caption                                         caption

The opening uses chapter 1's screen box and title block, with a pair of
lamps where appendix B1's opening has its own.
"""

from __future__ import annotations

from . import color_layout as cl
from .color_layout import BOTTOM, GLASS_X, GLASS_Y, SAFE_X, TOP, TRACE_PAD
from .layout import AxisMap, Box

# ---- this video's colors (the rest are the series' and appendix B1's)
OTHER_LINE = "#2DD4BF"        # the line (or the picture) a comb compares this line with
WAYS = {"picture": "#3F5FA8",  # on the map: what a comb leaned on at each spot. The picture before,
        "lines": "#5CC489",    # the lines above and below,
        "simple": "#FBE14B"}   # or the simple way

# ---- comb stage: appendix B1's separation stage, with a close-up where its second screen was
TWO, SUM, DIFFERENCE = cl.WIRE, cl.BRIGHT, cl.PART
MIRROR = cl.PAINTED
MIRROR_HEADING_Y = cl.PAINTED_HEADING_Y
MIRROR_FROM, MIRROR_TO = -0.3, 1.8                      # cycles of the television's own ripple across the close-up
MIRROR_AXIS = AxisMap(MIRROR_FROM, MIRROR_TO, MIRROR.left + TRACE_PAD, MIRROR.right - TRACE_PAD)
MIRROR_IRE = AxisMap(-45.0, 120.0, MIRROR.bottom + 0.10, MIRROR.top - 0.10)       # sync tip to the crest of a ripple on white

# ---- pair stage: two large screens side by side
PAIR_GAP = 0.36
_PAIR_W = (2 * SAFE_X - PAIR_GAP) / 2
_PAIR_H = (_PAIR_W - 2 * GLASS_X) * 3 / 4 + 2 * GLASS_Y


def _inside(glass: Box) -> Box:
    return Box(glass.left + GLASS_X, glass.right - GLASS_X, glass.bottom + GLASS_Y, glass.top - GLASS_Y)


LEFT = Box(-SAFE_X, -SAFE_X + _PAIR_W, TOP - _PAIR_H, TOP)
RIGHT = Box(SAFE_X - _PAIR_W, SAFE_X, TOP - _PAIR_H, TOP)
LEFT_PICTURE, RIGHT_PICTURE = _inside(LEFT), _inside(RIGHT)
KEY_ROWS = (LEFT.bottom - 0.40, LEFT.bottom - 0.76)     # baselines of the two rows of a key under the left screen
KEY_SWATCH = 0.20                                       # the side of a key's patch of color
assert KEY_ROWS[-1] - 0.10 > BOTTOM
