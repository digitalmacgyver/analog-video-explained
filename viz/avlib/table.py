"""The lines table (one received line per screen row) and the status chips."""

from __future__ import annotations

import numpy as np
from manim import Circle, RoundedRectangle, interpolate_color, ManimColor

from . import layout, ntsc, style
from .draw import Panel, frame, path, set_polyline, set_rects, stroke
from .layout import AxisMap, Box
from .qa import LintItem

GHOST = 0.18                # a finished line never fades below this, so the table is never blank
MIN_LABEL_PITCH = 0.26      # row numbers closer together than this are thinned out


class LinesTable(Panel):
    """One cell per screen row, showing the line of signal that painted it.

    Cells are level with the screen's rows and share the signal panel's left
    slot horizontally, so a sync tip here sits directly under a sync tip
    there. Each line draws itself as it arrives and then fades with the same
    decay as the phosphor.
    """

    name = "table"

    def __init__(self, box: Box, model, time_axis: AxisMap, row_axis: AxisMap, t_start: float = 0.0,
                 color_by_field: bool = True):
        super().__init__()
        self.box, self.model, self.time_axis, self.row_axis, self.t_start = box, model, time_axis, row_axis, t_start
        self.pitch = abs(row_axis(1) - row_axis(0))
        self.active_row: int | None = None
        self._opacity: dict[int, float] = {}
        self._add_frame("cells", frame(box, radius=0.04))
        for row in range(1, model.rows):                     # hairlines between rows
            y = row_axis(row - 0.5)
            self.static.add(path(style.PANEL, 1.0, opacity=0.5).set_points_as_corners(
                [[box.left, y, 0], [box.right, y, 0]]))

        field_of = {s.row: s.field for s in model.row_spans()}
        step = int(np.ceil(MIN_LABEL_PITCH / self.pitch))
        size = style.SIZE_LABEL if self.pitch >= 0.30 else style.MIN_FONT
        self.row_labels = {}
        self._field_color = {}
        for row in range(step - 1, model.rows, step):
            self._field_color[row] = style.FIELD1 if field_of.get(row) == 1 else style.FIELD2
            tag = style.label(str(row + 1), size=size, color=style.MUTED)
            style.put(tag, layout.GUTTER.right - 0.10, self.row_y(row), anchor="right")
            tag.shift([0, -tag.height / 2, 0])
            self.row_labels[row] = self._add_text(f"row{row + 1}", tag)
        self.color_rows(color_by_field)

        self.highlight = RoundedRectangle(corner_radius=0.03, width=box.width, height=self.pitch * 0.94,
                                          fill_color=style.SIGNAL, fill_opacity=0, stroke_width=0)
        self.dynamic.add(self.highlight)
        self.sparks, self._bursts = {}, {}
        for row in range(model.rows):
            self._bursts[row] = path(style.SIGNAL, 0, fill=0.5)
            self.sparks[row] = path(style.SIGNAL, 2.2)
            self.dynamic.add(self._bursts[row], self.sparks[row])

    def row_y(self, row: int) -> float:
        return float(self.row_axis(row))

    def color_rows(self, amount: float | bool) -> None:
        """Colour the row numbers by the field that paints them: 0 is plain, 1 is fully coloured."""
        for row, tag in self.row_labels.items():
            tag.set_fill(color=interpolate_color(ManimColor(style.MUTED), ManimColor(self._field_color[row]),
                                                 float(amount)))

    def _cell_axis(self, row: int) -> AxisMap:
        y, reach = self.row_y(row), 0.36 * self.pitch
        return AxisMap(ntsc.IRE_SYNC, ntsc.IRE_WHITE, y - reach, y + reach)

    def spark_opacity(self, row: int) -> float:
        return self._opacity.get(row, 0.0)

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        self.active_row = None
        for row, visit in self.model.latest_pass(tau).items():
            spark, bursts = self.sparks[row], self._bursts[row]
            if visit.slot0 < self.t_start:                   # this row's line has not arrived yet
                spark.clear_points()
                bursts.clear_points()
                self._opacity[row] = 0.0
                continue
            end = visit.slot0 + 1.0
            arriving = tau < end
            axis = self._cell_axis(row)
            times, values = self.model.waveform_vertices(visit.slot0, min(tau, end))
            set_polyline(spark, self.time_axis(times - visit.slot0), axis(values))
            lo, hi = axis(-ntsc.IRE_BURST_PEAK), axis(ntsc.IRE_BURST_PEAK)
            set_rects(bursts, [(self.time_axis(max(a, visit.slot0) - visit.slot0),
                                self.time_axis(min(b, tau, end) - visit.slot0), lo, hi)
                               for a, b in self.model.burst_spans(visit.slot0, min(tau, end))
                               if min(b, tau, end) > max(a, visit.slot0)])
            if arriving:
                self.active_row = row
                opacity = 1.0
            else:
                opacity = GHOST + (1 - GHOST) * float(self.model.decay(tau - end))
            self._opacity[row] = opacity
            spark.set_stroke(opacity=opacity * alpha)
            bursts.set_fill(opacity=0.5 * opacity * alpha)
        if self.active_row is None:
            self.highlight.set_fill(opacity=0)
        else:
            self.highlight.move_to([self.box.cx, self.row_y(self.active_row), 0]).set_fill(opacity=0.13 * alpha)


class Chip:
    """A labelled indicator that is either lit or dim."""

    def __init__(self, box: Box, title: str, note: str, color: str):
        self.color, self.lit = color, False
        self.plate = frame(box, radius=0.12)
        self.lamp = Circle(radius=0.09, stroke_color=style.MUTED, stroke_width=stroke(1.5), fill_color=color,
                           fill_opacity=0).move_to([box.left + 0.26, box.cy, 0])
        self.title = style.put(style.label(title, size=style.SIZE_LABEL, color=style.MUTED),
                               box.left + 0.50, box.cy + 0.05)
        self.note = style.put(style.label(note, size=style.MIN_FONT, color=style.MUTED), box.left + 0.50, box.cy - 0.27)

    def set_lit(self, lit: bool, alpha: float = 1.0) -> None:
        self.lit = lit
        self.plate.set_fill(color=self.color if lit else style.SURFACE, opacity=(0.20 if lit else 1.0) * alpha)
        self.plate.set_stroke(color=self.color if lit else style.PANEL, opacity=alpha)
        self.lamp.set_fill(opacity=alpha if lit else 0).set_stroke(color=self.color if lit else style.MUTED,
                                                                   opacity=alpha)
        self.title.set_fill(color=style.TEXT if lit else style.MUTED, opacity=alpha)
        self.note.set_fill(opacity=alpha)


class StatusColumn(Panel):
    """What is happening now: field 1 being drawn, field 2 being drawn, or vertical sync. One chip is lit at a time.

    The chips are spread over the full height of the box, which is the height
    of the lines table beside it.
    """

    name = "status"
    CHIP_HEIGHT = 0.82

    def __init__(self, box: Box, model):
        super().__init__()
        self.box, self.model = box, model
        by_field = {1: [], 2: []}
        for s in model.row_spans():
            by_field[s.field].append(s.row + 1)

        def rows_note(field: int) -> str:
            rows = sorted(by_field[field])
            if len(rows) <= 4:
                return "rows " + ", ".join(str(r) for r in rows)
            return "even rows" if rows[0] % 2 == 0 else "odd rows"

        specs = [("field1", "Field 1", rows_note(1), style.FIELD1), ("field2", "Field 2", rows_note(2), style.FIELD2),
                 ("vsync", "Vertical sync", "back to the top", style.VDEF)]
        self.chips = {}
        pitch = (box.height - self.CHIP_HEIGHT) / (len(specs) - 1)
        for i, (key, title, note, color) in enumerate(specs):
            top = box.top - i * pitch
            chip = Chip(Box(box.left, box.right, top - self.CHIP_HEIGHT, top), title, note, color)
            self.chips[key] = chip
            # Chips change colour when lit, so they are redrawn with the moving parts.
            self.dynamic.add(chip.plate, chip.lamp, chip.title, chip.note)
            self._lint.append(LintItem(f"status:{key}", chip.plate, "panel"))
            self._lint.append(LintItem(f"status:{key}:title", chip.title, "text", f"status:{key}"))
            self._lint.append(LintItem(f"status:{key}:note", chip.note, "text", f"status:{key}"))

    def refresh(self, tau: float) -> None:
        alpha = self.alpha.get_value()
        vsync = bool(self.model.in_vsync(tau))              # nothing is drawn during vertical sync
        field = 0 if vsync else int(self.model.field(tau))
        self.chips["field1"].set_lit(field == 1, alpha)
        self.chips["field2"].set_lit(field == 2, alpha)
        self.chips["vsync"].set_lit(vsync, alpha)
