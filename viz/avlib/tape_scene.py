"""What the scripts of the tape chapters share: an act built round one `Deck`, the everyday wobble, the television's stage.

Chapter 2 (`viz/helical_scan.py`) ends at a television fed from a wobbling
tape, and chapter 3 (`viz/time_base_corrector.py`) begins there; so the
wobble, that stage and the small things an act needs to work with them live
here, once.
"""

from __future__ import annotations

import math

import numpy as np

from . import layout, ntsc, scene, style
from . import tape_panels as tp
from .charts import DeflectionGauge, StripChart
from .crt import CRTScreen
from .tape import Deck, SteadyTV

AFTERGLOW = 0.3              # of a point's glow is left when the dot returns: these chapters' screens keep a whole picture
#                              in view, because their subject is the shape of the picture, not the moving dot

# The "real machine" wobble: two slow swings, the second twice as quick and half as big.
WOBBLE_SHARES = (2 / 3, 1 / 3)       # how the largest error is split between them
WOBBLE_ROLL = (0.55, 0.85)           # times a second each one's bend rolls through the picture at full speed
WOBBLE_PHASE = -math.pi / 3          # where in its swing the first is as a field begins: late at the top, early at the bottom


def wobble_parts(amount: float, field: float, start: float) -> list[tuple[float, float, float]]:
    """The "real machine" wobble beginning at `start`: swings for `Deck.wobble` that never add up to more than `amount`.

    Each swing is locked almost to the field rate: a shade faster than a
    whole number of swings to a field. So at full speed the bend they put in
    the picture rolls slowly through it (`WOBBLE_ROLL` times a second), and
    slowed down it hardly moves. They begin in step with the fields, so the
    bend has the same shape whenever it starts.
    """
    parts = []
    for swings, (share, roll) in enumerate(zip(WOBBLE_SHARES, WOBBLE_ROLL), start=1):
        period = field / (swings + roll * field / ntsc.FH_HZ)
        phase = swings * (2 * math.pi * (start % field) / field + WOBBLE_PHASE)
        parts.append((share * amount, period, phase))
    return parts


def screen_panels(tv: SteadyTV, signal_heading: str = "Signal off the tape") -> dict:
    """Part 1's television fed from the tape: screen, its own sweep, the signal, when each row's line arrived, and a verdict."""
    sweep = StripChart("h_history", layout.H_HISTORY, tv, layout.X_AXIS, "x", style.HDEF, 3.0, (0.0, 1.0), -math.inf)
    sweep._add_text("heading0", style.put(style.label("The television's sweep", size=style.SIZE_HEADING),
                                          layout.H_HISTORY.left, layout.HEADING_Y))
    sweep.add_time_note(layout.H_HISTORY.right, layout.HEADING_Y, "right")
    return {
        "crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
        "h_gauge": DeflectionGauge("h_gauge", layout.H_GAUGE, layout.X_AXIS, "x", style.HDEF, tv.beam_x, (0.0, 1.0)),
        "h_history": sweep,
        "signal": tp.OffTapeTrace(layout.SIGNAL_PLOT, tv, layout.TIME_AXIS, layout.IRE_AXIS, window=2, t_start=-math.inf,
                                  ghost=tv.raster, beat=True, heading=signal_heading),
        "starts": tp.LineStarts(tv), "verdict": tp.verdict_column(tv),
    }


class ActScene(scene.ActScene):
    """An act of a tape chapter: the shared engine (`avlib.scene.ActScene`) round one `Deck`."""

    def setup(self):
        super().setup()
        self.field = self.s.lines / 2                           # lines on one stripe
        self.deck = Deck(self.field)

    def stage_of(self, panels: dict, period: float, clock: float = 0.0, hidden=()) -> scene.PanelStage:
        return self.use_stage(scene.PanelStage(panels, period=period, clock=clock, hidden=hidden))

    @property
    def clock(self) -> float:
        return self.stage.clock.get_value()

    def most_bent(self, tv: SteadyTV, earliest: float, within: float = 2.0) -> float:
        """A moment from `earliest` on, within `within` seconds of it, when the picture is about as bent as it gets."""
        step = tv.period * max(1.0, round(self.speed / tv.period / 20))        # whole pictures, about twenty looks a second
        times = earliest + step * np.arange(int(within * self.speed / step) + 1)
        bends = [tv.bend(float(t)) for t in times]
        return float(times[next(i for i, bend in enumerate(bends) if bend >= 0.9 * max(bends))])
