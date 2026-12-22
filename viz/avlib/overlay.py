"""Words laid over the stage: the caption line and the act title."""

from __future__ import annotations

import math

import numpy as np
from manim import Circle, Rectangle, VGroup

from . import layout, ntsc, style
from .draw import Panel, frame, path, set_polyline, set_segments, stroke
from .layout import AxisMap, Box
from .qa import LintItem
from .raster import AE, AS, LineLoop


def caption(text: str):
    """One line across the bottom of the frame. Refuses text too long to fit at caption size."""
    line = style.label(text, size=style.SIZE_CAPTION)
    room = layout.CAPTION_BAND.width - 0.2
    if line.width > room:
        raise ValueError(f"caption too long ({line.width:.1f} units wide, {room:.1f} available): {text!r}")
    return style.put(line, 0.0, layout.CAPTION_Y, anchor="center")


def act_title(text: str):
    """A quiet label at the top left saying which part of the story this is."""
    return style.put(style.label(text, size=style.SIZE_TITLE, color=style.MUTED), -layout.SAFE_X, layout.TITLE_Y)


SIZE_VIDEO_TITLE = 40


class VideoTitle(Panel):
    """The video's name and a line under it, in the space above the screen. Used once, in the hook."""

    name = "video_title"

    def __init__(self, title: str, subtitle: str):
        super().__init__()
        self._add_text("title", style.put(style.label(title, size=SIZE_VIDEO_TITLE), layout.CRT.left, 1.95))
        self._add_text("subtitle", style.put(style.label(subtitle, size=style.SIZE_CAPTION, color=style.MUTED),
                                             layout.CRT.left, 1.35))

    def refresh(self, tau: float) -> None:
        pass


class SpeedScale(Panel):
    """A fixed scale of drawing speed, slow at the left and a real television at the right, with a marker.

    The scale is logarithmic, so the marker moves evenly while the speed
    changes by the same factor each second.
    """

    name = "speed"

    def __init__(self, slow: float, fast: float, box: Box = Box(0.95, 5.85, -1.25, -0.97)):
        super().__init__()
        self.box = box
        self.axis = AxisMap(math.log10(slow), math.log10(fast), box.left + box.height / 2, box.right - box.height / 2)
        self._add_frame("slot", frame(box, radius=box.height / 2))
        self._add_text("heading", style.put(style.label("Lines drawn each second", size=style.SIZE_HEADING),
                                            box.left, box.top + 0.22))
        ends = (("slow", f"{slow:.3g}", "slowed down", box.left, "left"),
                ("fast", f"{fast:,.0f}", "a real television", box.right, "right"))
        for key, figure, note, x, anchor in ends:
            self._add_text(key, style.put(style.label(figure, size=style.SIZE_HEADING), x, box.bottom - 0.44, anchor=anchor))
            self._add_text(f"{key}_note", style.put(style.label(note, size=style.MIN_FONT, color=style.MUTED),
                                                    x, box.bottom - 0.80, anchor=anchor))
        self.marker = Circle(radius=0.09, fill_color=style.TEXT, fill_opacity=1, stroke_color=style.BG,
                             stroke_width=stroke(1.5))
        self.dynamic.add(self.marker)
        self.set(fast)

    def set(self, lines_per_second: float) -> None:
        x = float(np.clip(self.axis(math.log10(lines_per_second)), self.axis.p0, self.axis.p1))
        self.marker.move_to([x, self.box.cy, 0])

    def refresh(self, tau: float) -> None:          # speed is not a function of the clock; the scene sets it
        alpha = self.alpha.get_value()
        self.marker.set_fill(opacity=alpha).set_stroke(opacity=alpha)


# ---------------------------------------------------------------------- cards

class Card:
    """An aside that takes over the frame: a backdrop hiding the stage, then layers that come in one at a time."""

    name = "card"
    DIM = 1.0                      # how much of the stage the backdrop hides

    def __init__(self):
        self.backdrop = Rectangle(width=layout.FRAME_W + 1, height=layout.FRAME_H + 1, fill_color=style.BG,
                                  fill_opacity=self.DIM, stroke_width=0)
        self.layers: list[VGroup] = []
        self.shown = 0             # how many layers are on screen
        self._lint: list[tuple[int, LintItem]] = []

    def _layer(self, index: int) -> VGroup:
        while len(self.layers) <= index:
            self.layers.append(VGroup())
        return self.layers[index]

    def _text(self, layer: int, tag: str, text, inside: str | None = None):
        self._layer(layer).add(text)
        self._lint.append((layer, LintItem(f"{self.name}:{tag}", text, "text", inside)))
        return text

    def _frame(self, layer: int, tag: str, shape):
        self._layer(layer).add(shape)
        self._lint.append((layer, LintItem(f"{self.name}:{tag}", shape, "panel")))
        return shape

    def _draw(self, layer: int, *shapes) -> None:
        self._layer(layer).add(*shapes)

    def lint_items(self, shown: int | None = None) -> list[LintItem]:
        """Items of the layers on screen (or of the first `shown` layers)."""
        shown = self.shown if shown is None else shown
        return [item for layer, item in self._lint if layer < shown]


def _segment(x0, y0, x1, y1, color=style.MUTED, px=1.5, opacity=1.0):
    return path(color, px, opacity=opacity).set_points_as_corners([[x0, y0, 0], [x1, y1, 0]])


def _bracket(x0: float, x1: float, y: float, color=style.MUTED, tick: float = 0.10):
    """A flat bracket under a stretch of a plot: |_____|"""
    shape = path(color, 1.8)
    shape.set_points_as_corners([[x0, y + tick, 0], [x0, y, 0], [x1, y, 0], [x1, y + tick, 0]])
    return shape


class BlankingCard(Card):
    """The gap between two lines, enlarged: front porch, sync pulse, colorburst, back porch.

    Drawn from the same line model as everything else. The colorburst is
    shown as its real nine cycles (SMPTE 170M: it starts 19 cycles after the
    sync edge, at 227.5 cycles per line).
    """

    name = "blanking"
    PLOT = Box(-4.59, 5.21, -1.25, 1.95)       # with its scale figures on the left, centred on the frame
    SPAN = (-0.10, 0.22)           # line periods shown either side of the sync edge
    HEADING = "The gap between two lines"

    def __init__(self):
        super().__init__()
        plot, line = self.PLOT, LineLoop()
        self.t_axis = t_axis = AxisMap(self.SPAN[0], self.SPAN[1], plot.left + 0.15, plot.right - 0.15)
        self.v_axis = v_axis = AxisMap(ntsc.IRE_SYNC, ntsc.IRE_WHITE, plot.bottom + 0.45, plot.top - 0.30)
        front, sync_end, burst0, burst1 = AE - 1.0, ntsc.SYNC_END, ntsc.BURST_START, ntsc.BURST_END

        # Layer 0: the plot itself.
        self._text(0, "heading", style.put(style.label(self.HEADING, size=style.SIZE_CAPTION), plot.left, plot.top + 0.28))
        self._frame(0, "plot", frame(plot))
        for ire, text in ((ntsc.IRE_WHITE, "100"), (ntsc.IRE_BLANK, "0"), (ntsc.IRE_SYNC, "\u221240")):
            y = v_axis(ire)
            self._draw(0, _segment(plot.left, y, plot.right, y, color=style.PANEL, px=1.2, opacity=0.9))
            tag = style.put(style.label(text, size=style.MIN_FONT, color=style.MUTED), plot.left - 0.12, y, anchor="right")
            self._text(0, f"ire{text}", tag.shift([0, -tag.height / 2, 0]))
        times, values = line.waveform_vertices(1.0 + self.SPAN[0], 1.0 + self.SPAN[1])
        self.trace = path(style.SIGNAL, 3.0)
        set_polyline(self.trace, t_axis(times - 1.0), v_axis(values))
        ripple_t = np.linspace(burst0, burst1, ntsc.BURST_CYCLES * 32 + 1)
        ripple = -ntsc.IRE_BURST_PEAK * np.sin(2 * np.pi * ntsc.CYCLES_PER_LINE * ripple_t)
        self.burst = path(style.SIGNAL, 2.4)
        set_polyline(self.burst, t_axis(ripple_t), v_axis(ripple))
        self._draw(0, self.trace, self.burst)
        note_y = v_axis(48.0)
        self._text(0, "before", style.put(style.label("one line ends", size=style.SIZE_LABEL, color=style.MUTED),
                                          plot.left + 0.30, note_y), "blanking:plot")
        self._text(0, "after", style.put(style.label("the next begins", size=style.SIZE_LABEL, color=style.MUTED),
                                         plot.right - 0.25, note_y, anchor="right"), "blanking:plot")

        # Layer 1: the sync pulse and the porches either side of it.
        rail, text_y = plot.bottom - 0.20, plot.bottom - 0.68
        self.spans = {"front porch": (front, 0.0), "sync pulse": (0.0, sync_end), "back porch": (sync_end, AS)}
        for edge in (front, 0.0, sync_end, AS):
            x = t_axis(edge)
            self._draw(1, _segment(x, rail + 0.10, x, plot.top - 0.06, color=style.MUTED, px=1.0, opacity=0.35))
        for name, (a, b) in self.spans.items():
            self._draw(1, _bracket(t_axis(a), t_axis(b), rail))
            middle = (t_axis(a) + t_axis(b)) / 2
            for i, word in enumerate(name.split() if name == "front porch" else [name]):
                tag = style.put(style.label(word, size=style.SIZE_LABEL), middle, text_y - 0.34 * i, anchor="center")
                self._text(1, f"{name.replace(' ', '_')}{i}", tag)

        # Layer 2: the colorburst.
        tag = style.put(style.label("colorburst", size=style.SIZE_LABEL), (t_axis(burst0) + t_axis(burst1)) / 2, note_y,
                        anchor="center")
        self._text(2, "colorburst", tag, "blanking:plot")
        self._draw(2, _bracket(t_axis(burst0), t_axis(burst1), v_axis(34.0), tick=-0.10))


class InterlaceCard(Card):
    """Why the second field lands in the gaps: the real, steadily sinking path of the beam.

    The lines come from the same raster model as the screen, but with the
    beam sinking steadily (two row steps per line) from the end of each
    vertical sync, as in a real set, instead of in steps.
    """

    name = "interlace"
    SCREEN = Box(-2.8, 2.8, -2.75, 1.45)
    HEADING = "How the second field finds the gaps"

    def __init__(self, model):
        super().__init__()
        screen = self.SCREEN
        pic = Box(screen.left + 0.25, screen.right - 0.25, screen.bottom + 0.22, screen.top - 0.22)
        self.x_axis = x_axis = AxisMap(0.0, 1.0, pic.left, pic.right)
        self.step = step = pic.height / (model.lines - 2)           # one row step
        sweep_starts = {1: 1.0, 2: model.lines // 2 + 1.5}          # when each field's vertical sync ends

        self._frame(0, "screen", frame(screen, radius=0.2, fill="#020304", edge="#4A586C", px=3.0))
        self._text(0, "heading", style.put(style.label(self.HEADING, size=style.SIZE_CAPTION), screen.left, screen.top + 1.0))

        self.lines = {1: [], 2: []}
        for span in model.row_spans():
            top = sweep_starts[span.field]
            self.lines[span.field].append(((x_axis(span.x0), pic.top - 2 * step * (span.t0 - top)),
                                           (x_axis(span.x1), pic.top - 2 * step * (span.t1 - top))))
        tag_y = screen.top + 0.30
        words = {1: "Field 1 starts", 2: "Field 2 starts"}
        for field, color in ((1, style.FIELD1), (2, style.FIELD2)):
            strokes = path(color, 4.0)
            set_segments(strokes, self.lines[field])
            x, y = self.lines[field][0][0]
            dot = Circle(radius=0.075, fill_color=color, fill_opacity=1, stroke_color=style.BG, stroke_width=stroke(1.5))
            tag = style.put(style.label(words[field], size=style.SIZE_LABEL, color=color), x - 0.06, tag_y)
            self._text(field, f"start{field}", tag)
            self._draw(field, strokes, _segment(x, tag_y - 0.10, x, y, color=color, px=1.5, opacity=0.8),
                       dot.move_to([x, y, 0]))


class NumbersCard(Card):
    """The toy next to the real thing. Real figures are SMPTE 170M-2004 (see avlib/ntsc.py)."""

    name = "numbers"
    HEADING = "The toy and the real thing"
    LABEL_X, TOY_X, REAL_X = -5.55, 0.35, 3.625      # the block is centred on the frame
    TOP, PITCH = 1.40, 0.72

    def __init__(self, lines: int, hz: float):
        super().__init__()

        def seconds(value: float) -> str:
            halves = round(value * 2)
            if abs(value * 2 - halves) < 1e-9 and halves % 2:          # 4.5 is written 4½, like the line counts
                return f"{halves // 2 or ''}\u00bd second" + ("" if halves == 1 else "s")
            return f"{value:.3g} second" + ("" if value == 1 else "s")

        rows = [
            ("Lines in one complete picture", f"{lines}", f"{ntsc.LINES_PER_FRAME}"),
            # One line of each field is vertical sync in the toy; 20 lines of each field are blanked in NTSC.
            ("Lines with no picture in them", "2", f"{2 * ntsc.VBLANK_LINES_PER_FIELD}"),
            ("Lines in each field", f"{lines // 2}\u00bd", f"{ntsc.LINES_PER_FRAME // 2}\u00bd"),
            ("Lines drawn each second", f"{hz:g}", f"{ntsc.FH_HZ:,.0f}"),
            ("Time to draw one line", seconds(1 / hz), f"{ntsc.LINE_US:.0f} millionths of a second"),
            ("Time for one field", seconds(lines / 2 / hz), f"1/{ntsc.FIELD_HZ:.0f} of a second"),
        ]
        self.rows = rows
        self._text(0, "heading", style.put(style.label(self.HEADING, size=style.SIZE_CAPTION), self.LABEL_X, self.TOP + 1.2))
        head_y = self.TOP + self.PITCH
        self._text(0, "toy", style.put(style.label("This toy", size=style.SIZE_HEADING, color=style.MUTED),
                                       self.TOY_X, head_y, anchor="center"))
        self._text(0, "real", style.put(style.label("A real television", size=style.SIZE_HEADING, color=style.MUTED),
                                        self.REAL_X, head_y, anchor="center"))
        for i, (what, toy, real) in enumerate(rows):
            y = self.TOP - i * self.PITCH
            self._draw(0, _segment(self.LABEL_X, y + 0.46, -self.LABEL_X, y + 0.46, color=style.PANEL, px=1.2))
            self._text(0, f"what{i}", style.put(style.label(what, size=style.SIZE_HEADING, color=style.MUTED), self.LABEL_X, y))
            self._text(0, f"toy{i}", style.put(style.label(toy, size=style.SIZE_CAPTION), self.TOY_X, y, anchor="center"))
            self._text(0, f"real{i}", style.put(style.label(real, size=style.SIZE_CAPTION), self.REAL_X, y, anchor="center"))


class TableCard(Card):
    """A heading, column heads and rows of figures: for putting the toy next to the real thing.

    `heads` names the columns of figures; each row is the thing measured
    followed by one figure for each column. The block is centred on the
    frame, as `NumbersCard` is.
    """

    name = "table"
    LABEL_X, PITCH = -5.55, 0.72
    COLUMNS = {1: (3.0,), 2: (0.35, 3.625)}          # where each column of figures is centred

    def __init__(self, heading: str, heads, rows, xs=None):
        super().__init__()
        heads, rows = tuple(heads), [tuple(row) for row in rows]
        xs = self.COLUMNS[len(heads)] if xs is None else tuple(xs)
        for row in rows:
            if len(row) != len(heads) + 1:
                raise ValueError(f"each row needs a name and {len(heads)} values (got {row!r})")
        self.rows = rows
        top = -0.4 + (len(rows) - 1) * self.PITCH / 2
        self._text(0, "heading", style.put(style.label(heading, size=style.SIZE_CAPTION), self.LABEL_X, top + 1.2))
        for j, (head, x) in enumerate(zip(heads, xs)):
            self._text(0, f"head{j}", style.put(style.label(head, size=style.SIZE_HEADING, color=style.MUTED),
                                               x, top + self.PITCH, anchor="center"))
        for i, (what, *figures) in enumerate(rows):
            y = top - i * self.PITCH
            self._draw(0, _segment(self.LABEL_X, y + 0.46, -self.LABEL_X, y + 0.46, color=style.PANEL, px=1.2))
            self._text(0, f"what{i}", style.put(style.label(what, size=style.SIZE_HEADING, color=style.MUTED), self.LABEL_X, y))
            for j, (figure, x) in enumerate(zip(figures, xs)):
                self._text(0, f"figure{i}_{j}", style.put(style.label(figure, size=style.SIZE_CAPTION), x, y, anchor="center"))
