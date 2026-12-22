"""Small drawing helpers shared by the panels."""

from __future__ import annotations

import numpy as np
from manim import Group, Line, Polygon, RoundedRectangle, ValueTracker, VGroup, VMobject

from . import style
from .layout import Box
from .qa import LintItem


def stroke(px: float) -> float:
    """Manim stroke width that draws about `px` pixels wide at 1080p."""
    return px / 1.35


def path(color: str, px: float, opacity: float = 1.0, fill: float = 0.0) -> VMobject:
    """An empty curve, to be given points on every refresh."""
    return VMobject(stroke_color=color, stroke_width=stroke(px), stroke_opacity=opacity,
                    fill_color=color, fill_opacity=fill)


def set_polyline(curve: VMobject, xs, ys) -> None:
    """Make the curve a polyline through the points, or empty if there are fewer than two."""
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    if xs.size < 2:
        curve.clear_points()
        return
    curve.set_points_as_corners(np.column_stack([xs, ys, np.zeros(xs.size)]))


def _lines(p0: np.ndarray, p1: np.ndarray) -> np.ndarray:
    """Bezier points for straight segments p0[i] -> p1[i], each its own sub-path."""
    thirds = np.array([0.0, 1 / 3, 2 / 3, 1.0])[None, :, None]
    xy = p0[:, None, :] + (p1 - p0)[:, None, :] * thirds
    return np.concatenate([xy, np.zeros((*xy.shape[:2], 1))], axis=2).reshape(-1, 3)


def set_segments(curve: VMobject, segments) -> None:
    """Make the curve a set of separate straight segments [((x0, y0), (x1, y1)), ...]."""
    seg = np.asarray(segments, dtype=float).reshape(-1, 2, 2)
    if len(seg) == 0:
        curve.clear_points()
        return
    curve.set_points(_lines(seg[:, 0], seg[:, 1]))


def set_rects(curve: VMobject, rects) -> None:
    """Make the curve a set of separate filled rectangles [(x0, x1, y0, y1), ...]."""
    r = np.asarray(rects, dtype=float).reshape(-1, 4)
    if len(r) == 0:
        curve.clear_points()
        return
    corners = np.stack([r[:, [0, 2]], r[:, [1, 2]], r[:, [1, 3]], r[:, [0, 3]]], axis=1)      # (n, 4, 2)
    starts = corners.reshape(-1, 2)
    ends = np.roll(corners, -1, axis=1).reshape(-1, 2)
    curve.set_points(_lines(starts, ends))


def set_polygons(curve: VMobject, polygons) -> None:
    """Make the curve a set of separate filled polygons, each a list of (x, y) corners."""
    starts, ends = [], []
    for corners in polygons:
        corners = np.asarray(corners, dtype=float).reshape(-1, 2)
        if len(corners) >= 3:
            starts.append(corners)
            ends.append(np.roll(corners, -1, axis=0))
    if not starts:
        curve.clear_points()
        return
    curve.set_points(_lines(np.vstack(starts), np.vstack(ends)))


def frame(box: Box, radius: float = 0.06, fill: str = style.SURFACE, edge: str = style.PANEL,
          px: float = 1.5, fill_opacity: float = 1.0) -> RoundedRectangle:
    """A panel outline filling a layout box."""
    rect = RoundedRectangle(corner_radius=min(radius, box.width / 2, box.height / 2), width=box.width,
                            height=box.height, fill_color=fill, fill_opacity=fill_opacity,
                            stroke_color=edge, stroke_width=stroke(px))
    return rect.move_to([box.cx, box.cy, 0.0])


def arrow(tail, tip, color: str = style.MUTED, px: float = 2.0, head: float = 0.11) -> VGroup:
    """A straight arrow from `tail` to `tip` (scene x, y) with a filled head; the two ends are kept on it."""
    tail, tip = np.array([*tail, 0.0], dtype=float), np.array([*tip, 0.0], dtype=float)
    along = (tip - tail) / np.linalg.norm(tip - tail)
    across = np.array([-along[1], along[0], 0.0])
    neck = tip - head * along
    mark = VGroup(Line(tail, neck, stroke_color=color, stroke_width=stroke(px)),
                  Polygon(tip, neck + head / 2 * across, neck - head / 2 * across, fill_color=color, fill_opacity=1.0,
                          stroke_width=0))
    mark.tail, mark.tip = tail[:2], tip[:2]
    return mark


class Panel:
    """Base for the panels: fixed parts, parts redrawn each frame, and what the lint should check.

    `alpha` scales the opacity of the redrawn parts, so a scene can fade a
    panel in while it is already running. `speed` is how fast the clock is
    running, in line periods a second, as the stage last told the panel (0
    until one has): a panel that would flash if drawn as it is at speed uses
    it to hold or blur what it draws.
    """

    name = "panel"
    speed = 0.0

    def __init__(self):
        self.static = VGroup()
        self.dynamic = Group()
        self.alpha = ValueTracker(1.0)
        self._lint: list[LintItem] = []
        self._full: dict[int, tuple] = {}      # each fixed part's own opacities, at full presence

    @property
    def presence(self) -> float:
        return self.alpha.get_value()

    def set_presence(self, value: float) -> None:
        """How strongly the panel shows: 0 is hidden, 1 is fully drawn.

        The fixed parts change at once; the redrawn parts follow on the next
        refresh. A hidden panel is left out of the layout lint.
        """
        value = float(np.clip(value, 0.0, 1.0))
        was = self.alpha.get_value()
        for part in self.static.family_members_with_points():
            if id(part) not in self._full:
                if was <= 0:
                    raise RuntimeError("a part was added to a hidden panel; add parts before hiding it")
                self._full[id(part)] = (part.get_fill_opacity() / was, part.get_stroke_opacity() / was)
            fill, edge = self._full[id(part)]
            part.set_fill(opacity=fill * value, family=False)
            part.set_stroke(opacity=edge * value, family=False)
        self.alpha.set_value(value)

    def _add_text(self, tag: str, text, inside: str | None = None):
        self.static.add(text)
        self._lint.append(LintItem(f"{self.name}:{tag}", text, "text", inside))
        return text

    def _add_mark(self, tag: str, shape, inside: str | None = None):
        self.static.add(shape)
        self._lint.append(LintItem(f"{self.name}:{tag}", shape, "mark", inside))
        return shape

    def _add_frame(self, tag: str, shape):
        self.static.add(shape)
        self._lint.append(LintItem(f"{self.name}:{tag}", shape, "panel"))
        return shape

    def lint_items(self) -> list[LintItem]:
        return list(self._lint)

    def refresh(self, tau: float) -> None:
        raise NotImplementedError
