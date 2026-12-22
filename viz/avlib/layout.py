"""The layout grid: where every panel sits, and the axes panels share.

All positions are in Manim units for a 16:9 frame 8 units tall (135 pixels per
unit at 1080p). Each coordinate is written once; panels that must line up are
derived from one another, never typed twice.

    y  3.34  act title
    y  2.82  panel headings
       +-----------------------+ g +--------------------------------------+
       | H_HISTORY             | u | SIGNAL_PLOT  [ SLOT_A | SLOT_B ]     |
       +-----------------------+ t +--------------------------------------+
       [ H_GAUGE               ] t   "Lines"            "Now drawing"
    V_HISTORY V_GAUGE  CRT       e   LINES_CELLS        STATUS
                     (PICTURE)   r   (under SLOT_A)
    y -3.45  caption
"""

from __future__ import annotations

from dataclasses import dataclass

FRAME_W = 16 * 8 / 9
FRAME_H = 8.0
SAFE_X = 0.45 * FRAME_W          # 5% margin left and right
SAFE_Y = 0.45 * FRAME_H          # 5% margin top and bottom
PX_PER_UNIT = 1080 / FRAME_H     # at 1080p


@dataclass(frozen=True)
class Box:
    left: float
    right: float
    bottom: float
    top: float

    @property
    def width(self) -> float:
        return self.right - self.left

    @property
    def height(self) -> float:
        return self.top - self.bottom

    @property
    def cx(self) -> float:
        return (self.left + self.right) / 2

    @property
    def cy(self) -> float:
        return (self.bottom + self.top) / 2

    @property
    def center(self) -> tuple[float, float]:
        return (self.cx, self.cy)

    def overlaps(self, other: "Box") -> bool:
        """True if the two boxes share area. Touching edges do not count."""
        return (self.left < other.right and other.left < self.right
                and self.bottom < other.top and other.bottom < self.top)

    def contains(self, other: "Box", slack: float = 1e-6) -> bool:
        return (self.left - slack <= other.left and other.right <= self.right + slack
                and self.bottom - slack <= other.bottom and other.top <= self.top + slack)


class AxisMap:
    """A straight-line map from a value to a position on screen.

    Panels that share an axis hold the same AxisMap, so equal values land at
    equal positions.
    """

    def __init__(self, v0: float, v1: float, p0: float, p1: float):
        self.v0, self.v1, self.p0, self.p1 = float(v0), float(v1), float(p0), float(p1)
        self.scale = (self.p1 - self.p0) / (self.v1 - self.v0)

    def __call__(self, v):
        return self.p0 + (v - self.v0) * self.scale

    def inverse(self, p):
        return self.v0 + (p - self.p0) / self.scale


GAP = 0.12                        # between neighbouring panels
GAUGE = 0.28                      # thickness of a deflection gauge

# The screen: glass face, and the picture area the raster fills inside it. The
# margin leaves room for the beam's small overshoot past the picture's edge.
CRT = Box(-4.72, -0.32, -2.92, 0.38)
PICTURE = Box(CRT.left + 0.22, CRT.right - 0.22, CRT.bottom + 0.165, CRT.top - 0.165)

H_GAUGE = Box(CRT.left, CRT.right, CRT.top + GAP, CRT.top + GAP + GAUGE)
H_HISTORY = Box(CRT.left, CRT.right, H_GAUGE.top + GAP, 2.62)
V_GAUGE = Box(CRT.left - GAP - GAUGE, CRT.left - GAP, CRT.bottom, CRT.top)
V_HISTORY = Box(-SAFE_X, V_GAUGE.left - GAP, CRT.bottom, CRT.top)

# Between the two halves: row numbers (level with the picture rows) and IRE labels.
GUTTER = Box(CRT.right + 0.14, CRT.right + 0.74, PICTURE.bottom, H_HISTORY.top)

# The signal plot holds two line periods side by side. The slots are where the
# trace is drawn; they sit TRACE_PAD inside the frame so a trace never runs
# along the frame's edge. The table's cells are the left slot, framed the same way.
TRACE_PAD = 0.10
SIGNAL_PLOT = Box(GUTTER.right + 0.10, SAFE_X, H_HISTORY.bottom, H_HISTORY.top)
SLOT_A = Box(SIGNAL_PLOT.left + TRACE_PAD, SIGNAL_PLOT.cx, SIGNAL_PLOT.bottom, SIGNAL_PLOT.top)
SLOT_B = Box(SIGNAL_PLOT.cx, SIGNAL_PLOT.right - TRACE_PAD, SIGNAL_PLOT.bottom, SIGNAL_PLOT.top)
LINES_CELLS = Box(SIGNAL_PLOT.left, SLOT_A.right + TRACE_PAD, PICTURE.bottom, PICTURE.top)
STATUS = Box(LINES_CELLS.right + 0.34, SAFE_X, PICTURE.bottom, PICTURE.top)

CAPTION_BAND = Box(-SAFE_X, SAFE_X, -SAFE_Y, -3.06)

# Text baselines.
TITLE_Y = 3.34                    # act title
HEADING_Y = 2.82                  # headings over the top row of panels
SUBHEADING_Y = 0.52               # headings over the table and the status column
CAPTION_Y = -3.45

# Shared axes.
X_AXIS = AxisMap(0.0, 1.0, PICTURE.left, PICTURE.right)            # beam x -> scene x
TIME_AXIS = AxisMap(0.0, 1.0, SLOT_A.left, SLOT_A.right)           # line periods into the window -> scene x
IRE_AXIS = AxisMap(-40.0, 100.0, SIGNAL_PLOT.bottom + 0.16, SIGNAL_PLOT.top - 0.14)


def row_axis(rows: int) -> AxisMap:
    """Row number (0 = top row, at its centre) -> scene y, for a screen of `rows` rows."""
    return AxisMap(-0.5, rows - 0.5, PICTURE.top, PICTURE.bottom)
