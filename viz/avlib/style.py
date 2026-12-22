"""House style: palette, type scale, and the one way to make and place a label.

Colours carry one meaning each. Text is Noto Sans, never smaller than
MIN_FONT, and is placed by its baseline so neighbouring labels sit level
whatever letters they contain.
"""

from __future__ import annotations

import numpy as np
from manim import Text

# ---- palette -----------------------------------------------------------------
BG = "#0B0E13"          # the frame
SURFACE = "#121821"     # inside a panel
PANEL = "#3A4658"       # panel outlines and guide lines
TEXT = "#E8EDF2"
MUTED = "#9AA7B4"
SIGNAL = "#FFB000"      # the incoming signal
HDEF = "#7DD3FC"        # horizontal sweep
VDEF = "#FF7B72"        # vertical sweep
FIELD1 = "#9BE564"      # first field
FIELD2 = "#B794F6"      # second field
PHOSPHOR = "#EAF4FF"    # the glow on the screen
STEADY = "#66FFBF"      # the signal a time base corrector sends on

# ---- type --------------------------------------------------------------------
FONT = "Noto Sans"
MIN_FONT = 18           # cap height 24 px at 1080p
SIZE_TITLE = 18
SIZE_LABEL = 20
SIZE_HEADING = 22
SIZE_CAPTION = 24

# Letters with a flat foot exactly on the baseline; round letters dip a hair below it.
_FLAT_FOOT = set("ABDEFHIKLMNPRTXZhiklmnrxz1247")
_HANGS_BELOW = set("gjpqyQ,;()[]{}|/\\$@_")


def label(text: str, size: float = SIZE_LABEL, color: str = TEXT, weight: str = "NORMAL") -> Text:
    """A text label in the house font. Refuses sizes below MIN_FONT."""
    if size < MIN_FONT:
        raise ValueError(f"font size {size} is below the minimum of {MIN_FONT}")
    # Ligatures off keeps one glyph per character, which baseline_y relies on.
    return Text(text, font=FONT, font_size=size, color=color, weight=weight, disable_ligatures=True)


def baseline_y(text: Text) -> float:
    """The y of the line the letters sit on."""
    # Manim keeps one glyph per character, spaces included, but its `text` attribute drops the
    # spaces; `original_text` is the string the glyphs actually line up with.
    written = text.original_text
    if len(written) != len(text.submobjects):
        raise ValueError(f"cannot match the letters of {written!r} to its glyphs; is disable_ligatures on?")
    glyphs = [(ch, g) for ch, g in zip(written, text.submobjects) if not ch.isspace() and g.has_points()]
    for wanted in (lambda ch: ch in _FLAT_FOOT, lambda ch: ch not in _HANGS_BELOW):
        feet = [g.get_bottom()[1] for ch, g in glyphs if wanted(ch)]
        if feet:
            return float(np.median(feet))
    return float(text.get_bottom()[1])


def put(text: Text, x: float, y: float, anchor: str = "left") -> Text:
    """Move a label so its baseline is at y and its left edge, centre or right edge is at x."""
    edges = {"left": text.get_left, "center": text.get_center, "right": text.get_right}
    if anchor not in edges:
        raise ValueError(f"anchor must be left, center or right (got {anchor!r})")
    text.shift([x - edges[anchor]()[0], y - baseline_y(text), 0.0])
    return text


# ---- colour checks -----------------------------------------------------------

def _linear_rgb(colour: str) -> np.ndarray:
    c = colour.lstrip("#")
    srgb = np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def contrast_ratio(fg: str, bg: str) -> float:
    """WCAG 2 contrast ratio between two colours, 1 (none) to 21 (black on white)."""
    weights = np.array([0.2126, 0.7152, 0.0722])
    a, b = sorted((float(weights @ _linear_rgb(fg)), float(weights @ _linear_rgb(bg))), reverse=True)
    return (a + 0.05) / (b + 0.05)


# Simulation of complete colour-vision deficiencies, applied to linear RGB
# (Machado, Oliveira and Fernandes 2009, severity 1.0).
_CVD = {
    "normal": np.eye(3),
    "protan": np.array([[0.152286, 1.052583, -0.204868],
                        [0.114503, 0.786281, 0.099216],
                        [-0.003882, -0.048116, 1.051998]]),
    "deutan": np.array([[0.367322, 0.860646, -0.227968],
                        [0.280085, 0.672501, 0.047413],
                        [-0.011820, 0.042940, 0.968881]]),
    "tritan": np.array([[1.255528, -0.076749, -0.178779],
                        [-0.078411, 0.930809, 0.147602],
                        [0.004733, 0.691367, 0.303900]]),
}
_RGB_TO_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                        [0.2126729, 0.7151522, 0.0721750],
                        [0.0193339, 0.1191920, 0.9503041]])
_WHITE_XYZ = _RGB_TO_XYZ @ np.ones(3)


def _lab(linear_rgb: np.ndarray) -> np.ndarray:
    t = (_RGB_TO_XYZ @ np.clip(linear_rgb, 0.0, 1.0)) / _WHITE_XYZ
    f = np.where(t > (6 / 29) ** 3, np.cbrt(t), t / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def cvd_distance(a: str, b: str, kinds=("normal", "protan", "deutan", "tritan")) -> float:
    """How far apart two colours look (CIELAB distance), for the kind of vision that separates them least."""
    return float(min(np.linalg.norm(_lab(_CVD[k] @ _linear_rgb(a)) - _lab(_CVD[k] @ _linear_rgb(b))) for k in kinds))
