"""Words laid over the stage: the caption line and the act title."""

from __future__ import annotations

from . import layout, style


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
