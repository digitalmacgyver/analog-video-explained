"""Layout grid for appendix A: where the panels of its three stages sit, and the axes they share.

Same frame, margins, title and caption band as every chapter, and the same
two columns as chapters 2 and 3 (`avlib/tape_layout.py`): a narrow left
column for what the box has and does, a wide right column for the signal
going through it.

The drifting tape and the steered machine use chapter 3's store stage
(`avlib/tbc_layout.py`) as it is, with one more gauge in the slot chapter 2
kept for the tape's speed.

    y  3.34  act title
    y  2.82  headings
       +-----------+   +------------------------------------------+
       | GLASS     |   | CAME   (pictures off the tape, as blocks) |     pictures stage
       | (PICTURE) |   +------------------------------------------+
       +-----------+    "Waiting in the store"
                       +------------------------------------------+
                  full | LEVEL  (how full the store is)            |
                 empty +------------------------------------------+
        In the store    "Pictures sent on"
        [ GAUGE ]      +------------------------------------------+
         empty  full   | SENT   (same x axis as CAME and LEVEL)    |
                       +------------------------------------------+
                         legend

        The program is +------------------------------------------+
       [ STEPS     ]   | RECORDING (the signal as it was recorded) |     recording stage
       [  (lamps)  ]   +------------------------------------------+
                        "Each line to its place"
                       [ JOINS  (each line's stretch -> its slot)  ]
                        "Redrawn on an even grid"
                       +------------------------------------------+
                       | GRID   (its own axis: lines of the grid)  |
                       +------------------------------------------+
                         legend
    y -3.45  caption
"""

from __future__ import annotations

from . import tape_layout as tl
from . import tbc_layout as bl
from .layout import AxisMap, Box

LEFT, RIGHT = bl.LEFT, bl.RIGHT

# ---- the opening: beside the big screen, the tape's two lamps and under them the store's gauge
HOOK_TAPE_GAP = 0.16                 # between the two lamps
HOOK_TAPE = Box(tl.SOURCE.left, tl.SOURCE.right, -1.45, 0.35)
HOOK_GAUGE = Box(tl.SOURCE.left, tl.SOURCE.right, -2.47, -2.23)     # the slot; its heading sits above, its words below

# ---- the store stage, as chapter 3's, with one more gauge
MACHINE_SPEED = tl.TAPE_SPEED        # the slot; its heading sits above, its words below

# ---- pictures stage: whole pictures in, how full the store is, whole pictures out, on one axis
PICTURES = 6.0                       # pictures of the beat across the three of them
PICTURE_AXIS = AxisMap(0.0, PICTURES, RIGHT.left + tl.TRACE_PAD, RIGHT.right - tl.TRACE_PAD)
STRIP = 1.10                         # how tall a strip of pictures is
HEADING_UP = 0.20                    # from a box's top to its heading's baseline
CAME = Box(RIGHT.left, RIGHT.right, tl.TOP - STRIP, tl.TOP)
LEVEL_HEADING_Y = 1.04
LEVEL = Box(RIGHT.left, RIGHT.right, -0.56, LEVEL_HEADING_Y - HEADING_UP)
SENT_HEADING_Y = -1.04
SENT = Box(RIGHT.left, RIGHT.right, SENT_HEADING_Y - HEADING_UP - STRIP, SENT_HEADING_Y - HEADING_UP)
LEGEND_Y = tl.LEGEND_Y
LEVEL_LABEL_X = tl.IRE_LABEL_X       # right-hand edge of "full" and "empty" beside the level plot
PICTURE_GAUGE = tl.TAPE_SPEED        # the store's gauge sits in the lower slot here, clear of those two words

# ---- recording stage: the recording, each line's way to its place, the grid
RECORDING = bl.IN
JOINS_HEADING_Y = bl.SHELF_HEADING_Y
JOINS = bl.SHELF
GRID_HEADING_Y = bl.OUT_HEADING_Y
GRID = bl.OUT
GRID_LINES = 4                       # lines of the grid across, and lines the program takes at a time
RECORDED = 6.25                      # line periods of recording across: those lines as they came, and a little over
BEFORE = 0.2                         # of them come before the first line's sync pulse, so its mark is clear of the frame
RECORDING_AXIS = AxisMap(0.0, RECORDED, RIGHT.left + tl.TRACE_PAD, RIGHT.right - tl.TRACE_PAD)
GRID_AXIS = AxisMap(0.0, float(GRID_LINES), RIGHT.left + tl.TRACE_PAD, RIGHT.right - tl.TRACE_PAD)
STEPS = Box(LEFT.left, LEFT.right, tl.TOP - 2.0, tl.TOP)      # what the program is doing: two lamps

# ---- the ladder card: one row a rung; where each column's left edge is
LADDER_X = (-6.10, -2.95, 0.15, 3.50)
LADDER_TOP = 1.45                    # baseline of the first rung's main line
LADDER_PITCH = 1.08                  # from one rung to the next
LADDER_SUB = 0.36                    # from a rung's main line down to its second line
