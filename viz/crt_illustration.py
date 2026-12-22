#!/usr/bin/env python3
"""How a CRT draws an NTSC picture: a staged explainer animation (Manim).

A scaled-down television (9 lines instead of 525, one line per second instead
of 15,734) is built up one idea at a time and ends with every part running at
once: the screen, the two sweeps that steer the beam, the incoming signal, and
a table of the lines received.

USAGE
    ./venv/bin/python viz/crt_illustration.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature. Odd, from 5 to 63. Default 9.
                     Each of the two fields gets N/2 lines; the screen shows N-1 rows.
    --hz F           Horizontal rate: lines drawn per second of video. Any number
                     greater than zero, fractions allowed. Default 1.0.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5, 6 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     the full layout running with no captions, for looping.
    --frames K       Complete frames to draw in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/simple_cvbs_signals
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    --poster TAU     Write a single PNG of the full layout with the clock at TAU
                     line periods, then stop.
    -h, --help       Show this text.

OUTPUT
    DIR/crt_illustration[_actN][_linesN][_hzF][_QUALITY].mp4
    DIR/stills/<same name>/NN_<beat>.png    one still per beat
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/crt_illustration.py                    # the whole video, 1080p60
    ./venv/bin/python viz/crt_illustration.py --quality draft    # a quick look
    ./venv/bin/python viz/crt_illustration.py --act capstone --lines 13 --hz 0.5
    ./venv/bin/python viz/crt_illustration.py --poster 12.5

Design, storyboard and sources: viz/crt_illustration_project_plan.md
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import FadeIn, FadeOut, Scene, config, linear, tempconfig  # noqa: E402

from avlib import overlay, qa, style  # noqa: E402
from avlib.raster import MiniRaster  # noqa: E402
from avlib.stage import ALL_PANELS, Stage  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/simple_cvbs_signals"
NAME = "crt_illustration"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "6", "capstone")
QUALITIES = {                 # width, height, frames per second
    "draft": (854, 480, 15),
    "low": (854, 480, 30),
    "medium": (1280, 720, 30),
    "high": (1920, 1080, 60),
    "4k": (3840, 2160, 60),
}
MAX_LINES = 63                # beyond this a row is only a few pixels tall
BLUR_ABOVE = 0.25             # lines per video frame beyond which the beam cannot be followed
CAPTION_FADE = 0.4            # seconds


# ---------------------------------------------------------------- arguments

def _lines(text: str) -> int:
    message = f"lines must be an odd whole number, 5 or more and at most {MAX_LINES} (got {text!r})"
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if value < 5 or value > MAX_LINES or value % 2 == 0:
        raise argparse.ArgumentTypeError(message)
    return value


def _hz(text: str) -> float:
    message = f"hz must be a finite number greater than zero (got {text!r})"
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError(message)
    return value


def _frames(text: str) -> int:
    message = f"frames must be a whole number, 1 or more (got {text!r})"
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if value < 1:
        raise argparse.ArgumentTypeError(message)
    return value


def _tau(text: str) -> float:
    message = f"poster must be a finite number, a clock value in line periods (got {text!r})"
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if not math.isfinite(value):
        raise argparse.ArgumentTypeError(message)
    return value


class _PrintHeader(argparse.Action):
    """--help prints this file's header, word for word."""

    def __call__(self, parser, namespace, values, option_string=None):
        print(__doc__.strip())
        parser.exit(0)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="crt_illustration.py", add_help=False)
    parser.add_argument("-h", "--help", action=_PrintHeader, nargs=0)
    parser.add_argument("--lines", type=_lines, default=9)
    parser.add_argument("--hz", type=_hz, default=1.0)
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=_frames, default=2)
    parser.add_argument("--quality", choices=tuple(QUALITIES), default="high")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--media-dir", default="media")
    parser.add_argument("--stills-only", action="store_true")
    parser.add_argument("--poster", type=_tau, default=None)
    return parser


def parse_args(argv=None) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def output_stem(args: argparse.Namespace, act: str | None = None) -> str:
    """File name (without extension) for an act rendered with these settings."""
    act = args.act if act is None else act
    part = "" if act == "all" else f"_{act}" if act in ("hook", "capstone") else f"_act{act}"
    lines = "" if args.lines == 9 else f"_lines{args.lines}"
    hz = "" if args.hz == 1.0 else f"_hz{args.hz:g}"
    quality = "" if args.quality == "high" else f"_{args.quality}"
    return f"{NAME}{part}{lines}{hz}{quality}"


# ------------------------------------------------------------------- scenes

@dataclass
class Settings:
    lines: int
    hz: float
    frames: int
    out: Path
    stem: str
    stills_only: bool


SETTINGS: Settings | None = None      # set by render_act before a scene is built


class ActScene(Scene):
    """Shared machinery for the acts: one stage, one clock, captions, beats and stills.

    Time is kept on the video's frame grid: every run and hold is rounded so
    that the total so far is a whole number of frames, which keeps motion
    even across the joins between animations and makes durations exact.
    """

    act = ""
    title = ""

    def setup(self):
        self.s = SETTINGS
        self.fps = float(config.frame_rate)
        self.stage: Stage | None = None
        self.beats: list[dict] = []
        self._caption = None
        self._title = None
        self._due = 0.0               # seconds of video asked for so far
        self._frames_done = 0

    # -- building

    def make_stage(self, model, panels=ALL_PANELS, t_start: float = 0.0, **options) -> Stage:
        self.stage = Stage(model, hz=self.s.hz, panels=panels, t_start=t_start, **options)
        per_frame = self.s.hz / self.fps
        if per_frame > BLUR_ABOVE:    # too fast to follow a dot: show the screen as a camera would
            self.stage.exposure.set_value(per_frame)
        self.add(*self.stage.mobjects())
        if self.title:
            self._title = overlay.act_title(self.title)
            self.add(self._title)
        return self.stage

    # -- time

    def _span(self, seconds: float) -> float:
        """Round a duration so the running total lands on a frame, and return the rounded length."""
        self._due += seconds
        frames = max(1, round(self._due * self.fps) - self._frames_done)
        self._frames_done += frames
        return frames / self.fps

    @property
    def now(self) -> float:
        return self._frames_done / self.fps

    def run(self, lines: float, *animations) -> None:
        """Let the model clock advance by `lines` line periods at the chosen rate."""
        length = self._span(self.stage.seconds(lines))
        self.play(self.stage.clock.animate(rate_func=linear).increment_value(lines), *animations,
                  run_time=length - 1e-9)

    def hold(self, seconds: float) -> None:
        """Freeze everything for a moment."""
        self.wait(self._span(seconds) + 1e-9, frozen_frame=True)

    # -- words

    def say(self, text: str | None) -> None:
        """Replace the caption. Takes CAPTION_FADE seconds; the clock stands still meanwhile."""
        changes = []
        if self._caption is not None:
            changes.append(FadeOut(self._caption))
        self._caption = overlay.caption(text) if text else None
        if self._caption is not None:
            changes.append(FadeIn(self._caption))
        if changes:
            self.play(*changes, run_time=self._span(CAPTION_FADE) - 1e-9)

    # -- record

    def beat(self, name: str) -> None:
        """Mark the end of a story beat: note the time and keep a still."""
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        still = self.s.out / "stills" / self.s.stem / f"{len(self.beats) + 1:02d}_{slug}.png"
        still.parent.mkdir(parents=True, exist_ok=True)
        self.renderer.update_frame(self, ignore_skipping=True)
        self.renderer.camera.get_image().convert("RGB").save(still)
        self.beats.append({
            "name": name, "seconds": round(self.now, 4),
            "clock": None if self.stage is None else round(self.stage.clock.get_value(), 6),
            "caption": None if self._caption is None else self._caption.text,
            "still": str(still.relative_to(self.s.out)),
        })

    def lint(self) -> list[str]:
        """Layout problems in what is on screen now (stage, title and current caption)."""
        items = [] if self.stage is None else self.stage.lint_items()
        if self._title is not None:
            items.append(qa.LintItem("title", self._title, "text"))
        if self._caption is not None:
            items.append(qa.LintItem("caption", self._caption, "text"))
        return qa.lint(items)

    def tear_down(self):
        record = {"name": self.s.stem, "act": self.act, "lines": self.s.lines, "hz": self.s.hz, "fps": self.fps,
                  "seconds": round(self.now, 4), "beats": self.beats}
        path = self.s.out / "beats" / f"{self.s.stem}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=1), encoding="utf-8")
        super().tear_down()


class Capstone(ActScene):
    """The whole machine with no captions: `frames` complete frames from a dark screen."""

    act = "capstone"

    def construct(self):
        stage = self.make_stage(MiniRaster(self.s.lines))
        half = stage.model.period / 2
        for frame in range(1, self.s.frames + 1):
            for field in (1, 2):
                self.run(half)
                self.beat(f"frame {frame} field {field} done")


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone}
ALL_ACTS = ("hook", "1", "2", "3", "4", "5", "6")


# ---------------------------------------------------------------- rendering

def render_act(act: str, args: argparse.Namespace, out: Path) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    global SETTINGS
    width, height, fps = QUALITIES[args.quality]
    stem = output_stem(args, act)
    SETTINGS = Settings(args.lines, args.hz, args.frames, out, stem, args.stills_only)
    settings = {
        "pixel_width": width, "pixel_height": height, "frame_rate": fps, "media_dir": str(args.media_dir),
        "background_color": style.BG, "output_file": stem, "disable_caching": True, "verbosity": "ERROR",
        "progress_bar": "display" if sys.stderr.isatty() else "none",
        "write_to_movie": not args.stills_only, "save_last_frame": args.stills_only,
    }
    with tempconfig(settings):
        scene = ACTS[act]()
        scene.render()
        if args.stills_only:
            return None
        movie = Path(scene.renderer.file_writer.movie_file_path)
        partial = Path(config.media_dir) / "videos" / movie.parent.name / "partial_movie_files" / type(scene).__name__
    final = out / f"{stem}.mp4"
    shutil.move(str(movie), final)
    shutil.rmtree(partial, ignore_errors=True)      # the working pieces are as big as the result
    return final


def write_poster(args: argparse.Namespace, out: Path) -> Path:
    width, height, _ = QUALITIES[args.quality]
    with tempconfig({"pixel_width": width, "pixel_height": height, "media_dir": str(args.media_dir)}):
        stage = Stage(MiniRaster(args.lines), hz=args.hz)
        stage.seek(args.poster)
        return qa.render_still(stage.mobjects(), out / f"{output_stem(args)}_poster_tau{args.poster:g}.png",
                               pixel_height=height, pixel_width=width)


def _writable(folder: Path) -> str | None:
    """Return None if files can be created in `folder` (creating it if need be), else the reason."""
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / ".write_test"
        probe.write_text("")
        probe.unlink()
    except OSError as exc:
        return exc.strerror or str(exc)
    return None


def main(argv=None) -> int:
    args = parse_args(argv)
    out = Path(args.out)
    problem = _writable(out)
    if problem:
        print(f"error: cannot write to the output folder {out}: {problem}", file=sys.stderr)
        return 1

    if args.poster is not None:
        print(write_poster(args, out))
        return 0

    acts = ALL_ACTS if args.act == "all" else (args.act,)
    missing = [a for a in acts if a not in ACTS]
    if missing:
        print(f"error: act {missing[0]} is not built yet", file=sys.stderr)
        return 1
    for act in acts:
        video = render_act(act, args, out)
        print(video if video else out / "stills" / output_stem(args, act))
    return 0


if __name__ == "__main__":
    sys.exit(main())
