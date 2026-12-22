"""The stage: builds the panels around one model and one clock, and keeps them in step."""

from __future__ import annotations

from typing import Iterable

from manim import Group, ValueTracker, VGroup

from . import layout, style
from .charts import DeflectionGauge, ScopeTrace, StripChart
from .crt import CRTScreen
from .draw import Panel, path, set_polyline
from .qa import LintItem
from .raster import ScanModel
from .table import LinesTable, StatusColumn

ALL_PANELS = ("crt", "h_gauge", "h_history", "v_gauge", "v_history", "signal", "table", "status")

HEADINGS = {
    "h_history": [("Horizontal sweep", layout.H_HISTORY.left, layout.HEADING_Y)],
    "v_history": [("Vertical", layout.V_HISTORY.left, layout.SUBHEADING_Y + 0.68),
                  ("sweep", layout.V_HISTORY.left, layout.SUBHEADING_Y + 0.34)],
    "signal": [("Incoming signal", layout.SIGNAL_PLOT.left, layout.HEADING_Y)],
    "table": [("Lines", layout.LINES_CELLS.left, layout.SUBHEADING_Y)],
    "status": [("Right now", layout.STATUS.left, layout.SUBHEADING_Y)],
}
SIGNAL_UNIT_NOTE = "voltage, in IRE units"
TIME_NOTES = {      # where each history plot says which way time runs: x, baseline, and which edge of the note x is
    "h_history": (layout.H_HISTORY.right, layout.HEADING_Y, "right"),
    "v_history": (layout.V_HISTORY.left, layout.SUBHEADING_Y, "left"),
}


class Stage:
    """All the panels for one model, drawn from one clock.

    `clock` holds tau, the model time in line periods. Everything on screen
    is a function of it: set it (or animate it) and call `refresh`, which the
    stage also installs as an updater so Manim redraws the moving parts on
    every frame. `exposure` (line periods) blurs the screen over that much
    time, for showing the picture at speed.
    """

    def __init__(self, model: ScanModel, hz: float = 1.0, panels: Iterable[str] = ALL_PANELS,
                 t_start: float = 0.0, color_by_field: bool = True, h_span: float = 3.0,
                 hidden: Iterable[str] = (), extras: Iterable[Panel] = (), signal_window: float | None = None,
                 clock: float | None = None, v_span: float | None = None):
        if not hz > 0:
            raise ValueError(f"hz must be greater than zero (got {hz!r})")
        panels, hidden, extras = tuple(panels), tuple(hidden), tuple(extras)
        unknown = [name for name in panels if name not in ALL_PANELS]
        if unknown:
            raise ValueError(f"unknown panel {unknown[0]!r}; choose from {', '.join(ALL_PANELS)}")
        absent = [name for name in hidden if name not in panels]
        if absent:
            raise ValueError(f"cannot hide {absent[0]!r}: it is not one of this stage's panels")
        self.model, self.hz, self.t_start = model, float(hz), t_start
        self.clock = ValueTracker(t_start if clock is None else clock)
        self.exposure = ValueTracker(0.0)
        self.lines_per_second = 0.0           # how fast the clock is running; every panel is told
        self.x_map = layout.X_AXIS
        self.y_map = layout.row_axis(model.rows)
        x_extent, y_extent = (0.0, 1.0), (-0.5, model.rows - 0.5)

        self.crt = self.h_gauge = self.h_history = self.v_gauge = self.v_history = None
        self.signal = self.table = self.status = None
        if "crt" in panels:
            self.crt = CRTScreen(model, self.x_map, self.y_map, t_start)
        if "h_gauge" in panels:
            self.h_gauge = DeflectionGauge("h_gauge", layout.H_GAUGE, self.x_map, "x", style.HDEF, model.beam_x, x_extent)
        if "h_history" in panels:
            self.h_history = StripChart("h_history", layout.H_HISTORY, model, self.x_map, "x", style.HDEF, h_span,
                                        x_extent, t_start)
        if "v_gauge" in panels:
            self.v_gauge = DeflectionGauge("v_gauge", layout.V_GAUGE, self.y_map, "y", style.VDEF, model.beam_y, y_extent)
        if "v_history" in panels:
            if v_span is None:                              # one field and a line more
                v_span = max(model.period / 2 + 1.0, 4.0)
            self.v_history = StripChart("v_history", layout.V_HISTORY, model, self.y_map, "y", style.VDEF,
                                        v_span, y_extent, t_start)
        if "signal" in panels:
            if signal_window is None:                       # two lines side by side, the left one over the table
                self.signal = ScopeTrace(layout.SIGNAL_PLOT, model, layout.TIME_AXIS, layout.IRE_AXIS, t_start=t_start)
            else:                                           # one sweep of the plot is `signal_window` line periods
                across = layout.AxisMap(0.0, signal_window, layout.SLOT_A.left, layout.SLOT_B.right)
                self.signal = ScopeTrace(layout.SIGNAL_PLOT, model, across, layout.IRE_AXIS, window=signal_window,
                                         t_start=t_start, dividers=False)
        if "table" in panels:
            self.table = LinesTable(layout.LINES_CELLS, model, layout.TIME_AXIS, self.y_map, t_start, color_by_field)
        if "status" in panels:
            self.status = StatusColumn(layout.STATUS, model)

        self.panels = {name: getattr(self, name) for name in ALL_PANELS if getattr(self, name) is not None}
        self.extras = extras
        for name, panel in self.panels.items():
            for i, (text, x, y) in enumerate(HEADINGS.get(name, [])):
                panel._add_text(f"heading{i}", style.put(style.label(text, size=style.SIZE_HEADING), x, y))
            if name in TIME_NOTES:
                panel.add_time_note(*TIME_NOTES[name])
            if name == "signal":
                note = style.label(SIGNAL_UNIT_NOTE, size=style.MIN_FONT, color=style.MUTED)
                panel._add_text("unit", style.put(note, layout.SIGNAL_PLOT.right, layout.HEADING_Y, anchor="right"))
        for name in hidden:
            self.panels[name].set_presence(0.0)

        # Thin lines tying each gauge's marker to the beam.
        self.guides = {}
        if self.crt is not None:
            for key, panel, color in (("h", self.h_gauge, style.HDEF), ("v", self.v_gauge, style.VDEF)):
                if panel is not None:
                    self.guides[key] = path(color, 1.3)
        self.guide_opacity = 0.35

        self.static = VGroup(*(p.static for p in (*self.panels.values(), *extras)))
        order = [n for n in ("table", "status", "signal", "h_history", "v_history", "h_gauge", "v_gauge") if n in self.panels]
        parts = [self.panels[n].dynamic for n in order] + [extra.dynamic for extra in extras]
        if self.crt is not None:
            # The screen's image first, then the guides, then the beam marker on top of both.
            parts = [self.crt.image, *parts, *self.guides.values(), self.crt.spot]
        self.dynamic = Group(*parts)
        self.dynamic.add_updater(lambda _mobject, _dt=0: self.refresh())
        self.refresh()

    @property
    def period(self) -> float:
        """One repeat of the model, in line periods: the default spacing of an act's landmarks."""
        return self.model.period

    def mobjects(self) -> list:
        """What to add to a scene, in drawing order: the fixed parts, then the moving parts."""
        return [self.static, self.dynamic]

    def seconds(self, lines: float) -> float:
        """How long `lines` line periods take on screen."""
        return lines / self.hz

    def seek(self, tau: float) -> None:
        self.clock.set_value(tau)
        self.refresh()

    def refresh(self) -> None:
        tau = self.clock.get_value()
        for name, panel in self.panels.items():
            panel.lines_per_second = self.lines_per_second
            if name == "crt":
                panel.refresh(tau, exposure=self.exposure.get_value())
            else:
                panel.refresh(tau)
        for extra in self.extras:
            extra.lines_per_second = self.lines_per_second
            extra.refresh(tau)
        if self.guides:
            x, y, _ = self.crt.spot.get_center()
            alpha = self.guide_opacity * self.crt.alpha.get_value()
            if "h" in self.guides:
                set_polyline(self.guides["h"], [x, x], [layout.H_GAUGE.bottom, y + 0.085])
                self.guides["h"].set_stroke(opacity=alpha * self.h_gauge.alpha.get_value())
            if "v" in self.guides:
                set_polyline(self.guides["v"], [layout.V_GAUGE.right, x - 0.085], [y, y])
                self.guides["v"].set_stroke(opacity=alpha * self.v_gauge.alpha.get_value())

    def lint_items(self) -> list[LintItem]:
        """What the layout lint should check now: everything belonging to panels that are showing."""
        items = []
        for panel in (*self.panels.values(), *self.extras):
            if panel.presence > 0:
                items += panel.lint_items()
        return items
