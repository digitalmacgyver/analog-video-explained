"""What the videos about color share: an act built round one `ColorSignal` (appendices B1, B2 and B3).

`ActScene` is the shared engine (`avlib.scene.ActScene`) with appendix B1's
two stages on it: one line of a picture with what a television paints from
it (`line_stage`), and a whole picture with what a television's attempt at
taking the signal apart makes of it (`separation_stage`). A new video about
color starts from it. The settings it reads are `lines` and `ripples`.
"""

from __future__ import annotations

import math

from . import color, scene
from . import color_panels as cp
from .color import ColorSignal, SimpleSeparator
from .raster import AE, AS

AFTERGLOW = 0.5               # of a point's glow is left when the dot returns: a whole picture stays in view


class ActScene(scene.ActScene):
    """An act of this video: the shared engine (`avlib.scene.ActScene`) round one `ColorSignal`."""

    NEAR_END = 0.93               # how far through a sweep of a plot a still is taken, so that most of the line is drawn
    NOTICE = 0.6                  # seconds between the words that announce a change arriving and the change, at the least

    def stage_of(self, panels: dict, period: float, clock: float = 0.0, hidden=()) -> scene.PanelStage:
        return self.use_stage(scene.PanelStage(panels, period=period, clock=clock, hidden=hidden))

    @property
    def clock(self) -> float:
        return self.stage.clock.get_value()

    def line_stage(self, picture, below: str, names=True, hidden=()) -> scene.PanelStage:
        """Put one line of `picture` on stage: its signal, the row a color television paints, and one panel below.

        The clock starts so that the plot begins a sweep as the act's first caption arrives.
        """
        self.signal = ColorSignal.line(picture, self.s.ripples)
        return self.stage_of(cp.line_stage(self.signal, below, names), period=1.0, clock=2.0 - self.lead_in, hidden=hidden)

    def separation_stage(self, clock: float, hidden=()) -> scene.PanelStage:
        """Put the picture that defeats a simple television on stage, with what such a television makes of it."""
        lines, cycles = self.s.lines, self.s.ripples
        self.signal = ColorSignal.raster(lines, color.detail(cycles), cycles, afterglow=AFTERGLOW)
        self.apart = SimpleSeparator(self.signal)
        return self.stage_of(cp.separation_stage(self.signal, self.apart), period=lines, clock=clock, hidden=hidden)

    def sweep(self, *changes, until: float | None = None, ok=None) -> float:
        """Let the caption be read, then run on until the plot's sweep is nearly across (and at least as far as `until`)."""
        return self.watch(*changes, phase=self.NEAR_END, every=1.0, until=until, ok=ok)

    def full_line(self, tau: float) -> bool:
        """True if the line that `tau` is in paints a whole row (not vertical sync, nor one of the two half lines)."""
        scan, line = self.signal.scan, math.floor(tau)
        return all(bool(scan.beam_on(line + phase)) for phase in (AS + 0.01, 0.5, AE - 0.01))
