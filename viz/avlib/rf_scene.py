"""What the videos about radio share: an act with a stage of radio panels on it (appendices C and D).

`ActScene` is the shared engine (`avlib.scene.ActScene`) with the helpers
appendix C's acts are written in: a stage whose plots begin a sweep as the
first caption arrives, stills that avoid lines of vertical sync, and panels
or parts of a map that come and go while the clock runs. A new video about
carriers and bands starts from it. The settings it reads are `lines` and
`cycles` (`town`).
"""

from __future__ import annotations

from . import rf, scene
from . import rf_layout as rl


class ActScene(scene.ActScene):
    """An act of this appendix: the shared engine (`avlib.scene.ActScene`) with a stage of radio panels on it.

    Lengths of things that happen (a carrier taking up its signal, a tuner
    sliding, a band being cut) are given in seconds and turned into line
    periods at the speed the model is running, so they look the same however
    fast it runs.
    """

    NEAR_END = 0.85               # how far through a line a still is taken, so that the plots show most of a line
    NOTICE = 0.6                  # seconds between the words about a change arriving and the change beginning
    SLIDE = 3.0                   # seconds for the tuner's window to slide from one slot to another
    SOUND = 5.0                   # seconds for the slowest part of the toy sound to come round

    scan = None                   # the scan the stage's signals keep to, if they have vertical sync in them
    opens_on = 0                  # the line of the picture an act opens on (chosen so its landmarks fall on ordinary lines)

    def stage_of(self, panels: dict, period: float = 1.0, clock: float | None = None, hidden=()) -> scene.PanelStage:
        """Put panels on stage. Unless told otherwise the clock starts so the plots begin a sweep as the first caption arrives."""
        clock = 2 * rl.LINES + self.opens_on - self.lead_in if clock is None else clock
        return self.use_stage(scene.PanelStage(panels, period=period, clock=clock, hidden=hidden))

    @property
    def clock(self) -> float:
        return self.stage.clock.get_value()

    def lines(self, seconds: float) -> float:
        """Line periods that go by in `seconds` at the speed the model is running."""
        return seconds * self.speed

    def sweep(self, *changes, until: float | None = None) -> float:
        """Let the caption be read, then run on until the line being drawn is nearly done (and at least as far as `until`).

        A line that is all vertical sync is passed over, so that a still
        shows an ordinary line of picture next to the plots' moving head.
        """
        scan, ok = self.scan, None
        if scan is not None:
            ok = lambda t: not (bool(scan.in_vsync(t - 0.05)) or bool(scan.in_vsync(t - self.NEAR_END + 0.05)))  # noqa: E731
        return self.watch(*changes, phase=self.NEAR_END, every=1.0, until=until, ok=ok)

    def reveal(self, panel, setter, seconds: float = 0.8) -> scene.Change:
        """Bring in a part of a panel that has a setter of its own (0 hidden, 1 fully drawn) while the clock runs."""
        return scene.Change(panel.dynamic, setter, seconds)

    def swap(self, leaving, arriving, seconds: float = 1.4) -> list[scene.Change]:
        """One set of panels makes way for another in the same place while the clock runs.

        The first set is gone before the second begins to arrive, so the
        words of one are never drawn over the words of the other.
        """
        def out(panel, start):
            return scene.Change(panel.static, lambda a: panel.set_presence(start * max(0.0, 1 - 2 * a)), seconds)

        def come(panel):
            return scene.Change(panel.static, lambda a: panel.set_presence(max(0.0, 2 * a - 1)), seconds)

        return [*(out(panel, panel.presence) for panel in leaving), *(come(panel) for panel in arriving)]

    def bring(self, chart, key: str, seconds: float = 0.8) -> scene.Change:
        """Bring in one keyed part of a map while the clock runs."""
        return scene.Change(chart.dynamic, lambda a: chart.show(key, a), seconds)

    def town(self) -> list:
        return rf.town(self.s.lines, self.s.cycles)

    def sound(self) -> rf.Sound:
        return rf.Sound(period=self.lines(self.SOUND))
