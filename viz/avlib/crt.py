"""The screen: phosphor glow as one image, and a marker for the beam."""

from __future__ import annotations

import numpy as np
from manim import Circle, ImageMobject, VGroup, config
from manim.constants import RESAMPLING_ALGORITHMS

from . import layout, style
from .draw import Panel, frame, stroke

GLASS = "#020304"           # the unlit screen
BEZEL = "#4A586C"
ROW_FLAT, ROW_EDGE = 0.37, 0.45   # a row glows fully to 0.37 of its pitch from centre, and is dark by 0.45
MARKER_FULL, MARKER_GONE = 0.25, 0.5   # exposure (lines) up to which the beam marker shows, and by which it has gone
HOLD_FROM, HOLD_BY = 1.0, 2.5          # repaints a second from which a screen begins to hold its glow, and by which it holds a whole picture


def exposure_for(lines_per_frame: float) -> float:
    """The shutter time to draw the screen with when the clock moves this far per video frame.

    At speeds where the dot can be followed the screen is drawn as it is at
    one instant (0). From a quarter of a line per frame upward it is drawn as
    a camera would record it over that frame. In between, one blends into the other.
    """
    return float(lines_per_frame * np.clip((lines_per_frame - 0.05) / 0.20, 0.0, 1.0))


def held(exposure: float, lines_per_second: float, period: float) -> float:
    """The shutter time to draw a screen with so that it never flashes faster than is safe to watch.

    Every point of a screen flashes once each time the dot repaints it:
    bright as it is painted, dim again before the dot returns. Up to
    `HOLD_FROM` repaints a second that is drawn as it is. More than three
    flashes a second over a large part of the frame is a risk to viewers
    with photosensitive epilepsy (WCAG 2.x, criterion 2.3.1), so by
    `HOLD_BY` repaints a second the screen is drawn as an eye that cannot
    follow it sees it: the glow of one whole repeat averaged, a steady
    picture. In between the average lengthens smoothly. `exposure` is the
    camera's shutter (`exposure_for`); it is never shortened. `period` is the
    screen's repeat, in line periods.
    """
    rate = lines_per_second / period
    a = float(np.clip((rate - HOLD_FROM) / (HOLD_BY - HOLD_FROM), 0.0, 1.0))
    return max(float(exposure), period * a * a * (3.0 - 2.0 * a))


def _rgb(colour: str) -> np.ndarray:
    c = colour.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


class CRTScreen(Panel):
    """Draws `model.phosphor` into the picture area and marks where the beam is.

    The marker is a ring that is always visible, so the beam can be followed
    even while it is switched off; a bright core and halo appear inside it
    while the beam is on, scaled by the brightness being painted.
    """

    name = "crt"

    def __init__(self, model, x_map, y_map, t_start: float = 0.0, glass: layout.Box = layout.CRT,
                 picture: layout.Box = layout.PICTURE):
        super().__init__()
        self.model, self.x_map, self.y_map, self.t_start = model, x_map, y_map, t_start
        self.beam_lit = False
        pic = picture                 # `x_map` and `y_map` must be the maps of this picture area

        self.glass = self._add_frame("glass", frame(glass, radius=0.2, fill=GLASS, edge=BEZEL, px=3.0))

        ppu = config.pixel_height / config.frame_height
        self._w, self._h = int(round(pic.width * ppu)), int(round(pic.height * ppu))
        across = (np.arange(self._h) + 0.5) / self._h * model.rows          # pixel rows, in screen-row units
        self._row_of = np.clip(np.floor(across).astype(int), 0, model.rows - 1)
        fall = np.clip((ROW_EDGE - np.abs(across - self._row_of - 0.5)) / (ROW_EDGE - ROW_FLAT), 0.0, 1.0)
        self._band = (fall * fall * (3 - 2 * fall))[:, None]                # smooth step at each edge
        self._glass, self._glow = _rgb(GLASS), _rgb(style.PHOSPHOR)

        self.image = ImageMobject(np.zeros((self._h, self._w, 4), dtype=np.uint8))
        self.image.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        self.image.stretch_to_fit_width(pic.width).stretch_to_fit_height(pic.height).move_to([pic.cx, pic.cy, 0])

        self._halo = [Circle(radius=r, stroke_width=0, fill_color=style.PHOSPHOR, fill_opacity=0) for r in (0.17, 0.11)]
        self._core = Circle(radius=0.055, stroke_width=0, fill_color="#FFFFFF", fill_opacity=0)
        self._ring = Circle(radius=0.085, stroke_color=style.MUTED, stroke_width=stroke(2.0), fill_opacity=0)
        self.spot = VGroup(*self._halo, self._core, self._ring)
        self.dynamic.add(self.image, self.spot)

    def shutter(self, exposure: float) -> float:
        """The shutter time the glow is averaged over: the camera's, or longer where the screen would flash (`held`)."""
        return held(exposure, self.lines_per_second, self.model.period)

    def refresh(self, tau: float, exposure: float = 0.0) -> None:
        model, alpha = self.model, self.alpha.get_value()
        glow = model.phosphor(tau, self._w, t_start=self.t_start, exposure=self.shutter(exposure))
        # A camera's exposure averages the fading glow, which dims it. This gain brings the
        # freshest paint back to its true brightness, like a camera set for the scene.
        shutter = min(self.shutter(exposure), model.period)
        gain = shutter / (model.persistence * (1 - float(model.decay(shutter)))) if shutter > 0 else 1.0
        lit = np.clip(glow * gain, 0.0, 1.0)[self._row_of, :] * self._band
        pixels = np.empty((self._h, self._w, 4), dtype=np.uint8)
        pixels[..., :3] = np.clip(self._glass + (self._glow - self._glass) * lit[..., None], 0, 255)
        pixels[..., 3] = int(round(255 * alpha))
        self.image.pixel_array = pixels

        self.spot.move_to([self.x_map(float(model.beam_x(tau))), self.y_map(float(model.beam_y(tau))), 0.0])
        self.beam_lit = bool(model.beam_on(tau))
        # Too fast to follow: the marker fades out and the screen is left to speak for itself.
        followable = float(np.clip((MARKER_GONE - exposure) / (MARKER_GONE - MARKER_FULL), 0.0, 1.0))
        power = (0.25 + 0.75 * float(model.luma(tau))) * followable if self.beam_lit else 0.0
        self._halo[0].set_fill(opacity=0.10 * power * alpha)
        self._halo[1].set_fill(opacity=0.28 * power * alpha)
        self._core.set_fill(opacity=power * alpha)
        self._ring.set_stroke(color=style.PHOSPHOR if self.beam_lit else style.MUTED,
                              opacity=(0.9 if self.beam_lit else 0.75) * alpha * followable)
