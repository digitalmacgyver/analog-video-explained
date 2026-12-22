"""Quality checks: a layout lint, and stills and contact sheets for looking at.

The lint catches the failures that are cheap to catch mechanically: text that
is too small, anything outside the safe frame, labels that collide, labels
that cross a panel edge. It does not replace looking at the picture.
"""

from __future__ import annotations

import itertools
import subprocess
from dataclasses import dataclass
from pathlib import Path

from . import layout, style
from .layout import Box

TEXT_PAD = 0.03          # labels must keep at least this much clear air between them (per side)
CAP_PX_PER_SIZE = 1.34   # cap height in pixels at 1080p, per unit of font size


@dataclass(frozen=True)
class LintItem:
    name: str
    mobject: object
    kind: str                 # "text", "panel", or "mark": a small drawn sign that is set like a label
    panel: str | None = None  # name of the panel this item belongs inside, if any


def bbox(mobject, pad: float = 0.0) -> Box:
    return Box(mobject.get_left()[0] - pad, mobject.get_right()[0] + pad,
               mobject.get_bottom()[1] - pad, mobject.get_top()[1] + pad)


def lint(items, pixel_height: int = 1080) -> list[str]:
    """Return a list of layout problems; empty means clean."""
    items = list(items)
    problems = []
    safe = Box(-layout.SAFE_X, layout.SAFE_X, -layout.SAFE_Y, layout.SAFE_Y)
    boxes = {item.name: bbox(item.mobject) for item in items}
    texts = [item for item in items if item.kind == "text"]
    labels = [item for item in items if item.kind in ("text", "mark")]
    panels = [item for item in items if item.kind == "panel"]

    for item in items:
        if not safe.contains(boxes[item.name]):
            problems.append(f"{item.name}: outside the safe frame")
    for text in texts:
        size = text.mobject.font_size
        if size < style.MIN_FONT - 0.01:
            cap = size * CAP_PX_PER_SIZE * pixel_height / 1080
            problems.append(f"{text.name}: text too small (font size {size:.1f}, capitals {cap:.0f} px; "
                            f"minimum is {style.MIN_FONT})")
    for a, b in itertools.combinations(labels, 2):
        if bbox(a.mobject, TEXT_PAD).overlaps(bbox(b.mobject, TEXT_PAD)):
            problems.append(f"{a.name} and {b.name}: labels overlap")
    for text in labels:
        for panel in panels:
            if text.panel == panel.name:
                if not boxes[panel.name].contains(boxes[text.name]):
                    problems.append(f"{text.name}: crosses the edge of its panel {panel.name}")
            elif boxes[text.name].overlaps(boxes[panel.name]):
                problems.append(f"{text.name}: overlaps panel {panel.name}")
    for a, b in itertools.combinations(panels, 2):
        if boxes[a.name].overlaps(boxes[b.name]) and a.panel != b.name and b.panel != a.name:
            problems.append(f"{a.name} and {b.name}: panels overlap")
    return problems


def render_still(mobjects, path, pixel_height: int = 1080, pixel_width: int | None = None) -> Path:
    """Draw mobjects as they are now into a PNG, without running a scene."""
    from manim.camera.camera import Camera

    camera = Camera(pixel_height=pixel_height, pixel_width=pixel_width or round(pixel_height * 16 / 9),
                    frame_height=layout.FRAME_H, frame_width=layout.FRAME_W, background_color=style.BG)
    camera.capture_mobjects(list(mobjects))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    camera.get_image().convert("RGB").save(path)
    return path


def extract_stills(video, times, out_dir) -> list[Path]:
    """Pull one frame from a video at each time (seconds)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stills = []
    for i, t in enumerate(times):
        out = out_dir / f"still_{i:02d}_{t:07.2f}s.png"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", str(video),
                        "-frames:v", "1", str(out)], check=True)
        stills.append(out)
    return stills


def contact_sheet(stills, out, columns: int = 3, labels=None, cell_width: int | None = None) -> Path:
    """Tile stills into one image, each under a caption strip, for reading at a glance."""
    from PIL import Image, ImageDraw, ImageFont

    stills = [Path(s) for s in stills]
    labels = list(labels) if labels is not None else [s.stem for s in stills]
    images = [Image.open(s).convert("RGB") for s in stills]
    if cell_width:
        images = [im.resize((cell_width, round(im.height * cell_width / im.width)), Image.LANCZOS) for im in images]
    w, h = images[0].size
    strip = max(22, w // 22)
    try:
        font_file = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans"], capture_output=True, text=True).stdout
        font = ImageFont.truetype(font_file, int(strip * 0.62))
    except OSError:
        font = ImageFont.load_default()
    rows = -(-len(images) // columns)
    sheet = Image.new("RGB", (columns * w, rows * (h + strip)), "#20242B")
    draw = ImageDraw.Draw(sheet)
    for i, (im, text) in enumerate(zip(images, labels)):
        x, y = (i % columns) * w, (i // columns) * (h + strip)
        draw.text((x + 8, y + strip * 0.12), str(text), fill="#E8EDF2", font=font)
        sheet.paste(im, (x, y + strip))
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    return out
