"""Layout grid for the tape chapter: where every panel sits, and the axes panels share.

Same frame, margins, title and caption band as chapter 1 (`avlib/layout.py`).
A narrow left column holds the machine's own parts (the drum, and the two
speeds); the wide right column holds what the act is about.

    y  3.34  act title
    y  2.82  headings
       +-----------+   +------------------------------------------+
       | DRUM      |   | SCOPE_M  (signal, one stripe per sweep)   |     machine stage
       +-----------+   +------------------------------------------+
        Drum speed      "Tape, laid flat"
        [ gauge ]      +------------------------------------------+
        Tape speed     | TAPE  (stripes, the head's path, ticks)   |
        [ gauge ]      +------------------------------------------+

       +-----------+   [ RULER  (the stripes in a straight row)    ]     timing stage
       | DRUM      |    "Signal off the tape"
       +-----------+   +------------------------------------------+
        Drum speed     | SCOPE_T  (same x axis as the ruler)       |
        [ gauge ]      +------------------------------------------+
        Tape speed       legend
        [ gauge ]
    y -3.45  caption

The screen stage (the opening and the last act) uses chapter 1's own boxes.
"""

from __future__ import annotations

from .layout import (CAPTION_BAND, CRT, HEADING_Y, LINES_CELLS, PICTURE, SAFE_X, SIGNAL_PLOT, STATUS,  # noqa: F401
                     SUBHEADING_Y, AxisMap, Box)

TOP, BOTTOM = 2.62, -2.92            # the panels' top and bottom, as in chapter 1
LEFT_COLUMN = Box(-SAFE_X, -3.75, BOTTOM, TOP)
RIGHT_COLUMN = Box(-2.75, SAFE_X, BOTTOM, TOP)
IRE_LABEL_X = RIGHT_COLUMN.left - 0.14      # right-hand edge of the figures beside a signal plot
TRACE_PAD = 0.10                     # a trace never runs along a frame's edge

# ---- left column: the machine's own parts
DRUM = Box(LEFT_COLUMN.left, LEFT_COLUMN.right, 0.35, TOP)
GAUGE_W = LEFT_COLUMN.width
DRUM_SPEED = Box(LEFT_COLUMN.left, LEFT_COLUMN.right, -0.68, -0.44)     # the slot; its heading sits above, its figures below
TAPE_SPEED = Box(LEFT_COLUMN.left, LEFT_COLUMN.right, -2.12, -1.88)
GAUGE_HEADING_UP = 0.26              # from a slot's top to its heading's baseline
GAUGE_FIGURES_DOWN = 0.40            # from a slot's bottom to its figures' baseline

# ---- machine stage
SCOPE_M = Box(RIGHT_COLUMN.left, RIGHT_COLUMN.right, 0.35, TOP)
TAPE_HEADING_Y = -0.02
TAPE = Box(RIGHT_COLUMN.left, RIGHT_COLUMN.right, BOTTOM, -0.22)
# Inside the tape panel: the tape itself, its control-track lane along the bottom edge, and the picture stripes above.
BAND = Box(TAPE.left, TAPE.right, TAPE.bottom + 0.44, TAPE.top - 0.20)
LANE = Box(BAND.left, BAND.right, BAND.bottom, BAND.bottom + 0.30)
VIDEO = Box(BAND.left, BAND.right, LANE.top + 0.06, BAND.top - 0.06)
PITCH = 0.62                         # how far the tape creeps in one head pass: the width of a stripe along the tape
SCAN_RUN = 3.2                       # how far along the tape the head travels in one pass
SCAN_X0 = TAPE.cx - SCAN_RUN / 2 - 0.9      # where the head meets the bottom of the picture stripes
CONTROL_HEAD_X = SCAN_X0 + 8 * PITCH        # the fixed head that reads the control track (a whole number of turns downstream)
STRIPE_GAP = 0.07                    # dark line left between neighbouring stripes

# ---- timing stage
RULER = Box(RIGHT_COLUMN.left, RIGHT_COLUMN.right, 1.62, TOP)
SCOPE_T_HEADING_Y = 1.14
SCOPE_T = Box(RIGHT_COLUMN.left, RIGHT_COLUMN.right, -2.36, 0.94)
LEGEND_Y = -2.80                     # baseline of the legend under the timing plot
RULER_LINES = 3.0                    # line lengths across the ruler, and line periods across the plot under it
RULER_AXIS = AxisMap(0.0, RULER_LINES, RULER.left + TRACE_PAD, RULER.right - TRACE_PAD)

# ---- act 1: a signal written onto tape passing a fixed head
WRITE_LEVEL = Box(-SAFE_X + 0.55, -SAFE_X + 0.83, 0.35, TOP)       # the signal right now, as a level in a slot
WRITE_HEAD_X = -3.9                  # where the head sits along the tape
WRITE_PLOT = Box(WRITE_HEAD_X, SAFE_X, 0.35, TOP)                  # what the tape holds, plotted above the tape itself
WRITE_TAPE = Box(-SAFE_X, SAFE_X, -1.22, -0.30)
WRITE_SPEED = Box(WRITE_HEAD_X, WRITE_HEAD_X + 4.2, -2.30, -2.06)  # the tape-speed slot

# ---- screen stage: chapter 1's screen and signal plot; a chart level with the screen's rows; and a column of chips
ARRIVALS = LINES_CELLS               # when each row's line arrived: same rows as the screen, same height
VERDICT = STATUS                     # late, on time or early: one chip lit at a time
SOURCE = Box(0.95, 4.45, -1.95, 0.05)       # the opening: where the picture is coming from


def ire_axis(box: Box) -> AxisMap:
    """Signal level in IRE -> scene y, for a signal plot filling `box`."""
    return AxisMap(-40.0, 100.0, box.bottom + 0.16, box.top - 0.14)


def time_axis(box: Box, window: float) -> AxisMap:
    """Line periods into the window -> scene x, for a signal plot filling `box` and `window` line periods wide."""
    return AxisMap(0.0, window, box.left + TRACE_PAD, box.right - TRACE_PAD)
