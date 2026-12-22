#!/usr/bin/env python3
"""How a CRT draws an NTSC picture: a staged explainer animation (Manim).

A scaled-down television (9 lines instead of 525, one line every two seconds
instead of 15,734 a second) is built up one idea at a time until every part
runs at once: the screen, the two sweeps that steer the beam, the incoming
signal, and a table of the lines received. It ends by speeding back up to a
steady picture. The picture never stops moving while it is on screen: captions
change over it.

USAGE
    ./venv/bin/python viz/crt_illustration.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature. Odd, from 5 to 63. Default 9.
                     Each of the two fields gets N/2 lines; the screen shows N-1 rows.
    --hz F           Horizontal rate: lines drawn per second of video. Any number
                     greater than zero, fractions allowed. Default 0.5 (a line
                     every two seconds).
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     the first cut's reading time. Default 1.5; 1.0 is brisk, 2.0 is
                     leisurely. Any number greater than zero. For comparing cuts:
                     the file name carries the pace, so they can sit side by side.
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
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    --poster TAU     Write a single PNG of the full layout with the clock at TAU
                     line periods, then stop.
    -h, --help       Show this text.

OUTPUT
    DIR/crt_illustration[_PART][_linesN][_hzF][_paceF][_QUALITY].mp4
                                            PART is hook, act1 ... act6 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat
    DIR/<same name>_poster_tauTAU.png       with --poster

EXAMPLES
    ./venv/bin/python viz/crt_illustration.py                    # the whole video, 1080p60
    ./venv/bin/python viz/crt_illustration.py --quality draft    # a quick look
    ./venv/bin/python viz/crt_illustration.py --pace 1 --quality medium    # a brisker cut, to compare
    ./venv/bin/python viz/crt_illustration.py --act capstone --lines 13 --hz 0.25
    ./venv/bin/python viz/crt_illustration.py --poster 12.5

Design, storyboard and sources: viz/crt_illustration_project_plan.md
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import (FadeIn, FadeOut, Rectangle, Scene, UpdateFromAlphaFunc, config, linear, smooth,  # noqa: E402
                   squish_rate_func, tempconfig)

from avlib import layout, ntsc, overlay, qa, style  # noqa: E402
from avlib.charts import AlignedTrace  # noqa: E402
from avlib.crt import exposure_for  # noqa: E402
from avlib.raster import AS, FieldLoop, LineLoop, MiniRaster, ParkedDot, Switched  # noqa: E402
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
VIDEO_TITLE = "How a television draws a picture"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Part 1"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
MID_SWEEP = AS + 0.6          # how far through a line the dot is when a still is taken: well across, and lit
CAPTION_OUT, CAPTION_IN = 0.2, 0.3   # seconds to fade a caption out, and the next one in
CURTAIN = 0.6                 # seconds for an act to fade in or out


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


def _positive(name: str):
    """An argument type: a finite number greater than zero."""
    def parse(text: str) -> float:
        message = f"{name} must be a finite number greater than zero (got {text!r})"
        try:
            value = float(text)
        except ValueError:
            raise argparse.ArgumentTypeError(message) from None
        if not (math.isfinite(value) and value > 0):
            raise argparse.ArgumentTypeError(message)
        return value
    return parse


def _count(name: str):
    """An argument type: a whole number, 1 or more."""
    def parse(text: str) -> int:
        message = f"{name} must be a whole number, 1 or more (got {text!r})"
        try:
            value = int(text)
        except ValueError:
            raise argparse.ArgumentTypeError(message) from None
        if value < 1:
            raise argparse.ArgumentTypeError(message)
        return value
    return parse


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
    parser.add_argument("--hz", type=_positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=_positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=_count("frames"), default=2)
    parser.add_argument("--jobs", type=_count("jobs"), default=1)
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
    hz = "" if args.hz == DEFAULT_HZ else f"_hz{args.hz:g}"
    pace = "" if args.pace == DEFAULT_PACE else f"_pace{args.pace:g}"
    quality = "" if args.quality == "high" else f"_{args.quality}"
    return f"{NAME}{part}{lines}{hz}{pace}{quality}"


# ------------------------------------------------------------------- scenes

@dataclass
class Settings:
    lines: int
    hz: float
    pace: float
    frames: int
    out: Path
    stem: str


SETTINGS: Settings | None = None      # set by render_act before a scene is built


@dataclass
class Change:
    """Something that eases from 0 to 1 over `seconds` while other things carry on.

    `step(a)` applies the change at progress a; `mobject` is what has to be
    redrawn while it happens.
    """
    mobject: object
    step: object
    seconds: float = 0.8


def reading_time(text: str, pace: float = 1.0) -> float:
    """Seconds a caption must stay up: time to read it, never less than three, all stretched by the pace."""
    return pace * max(3.0, 1.2 + len(text) / 17)


def round_to_two_figures(value: float) -> str:
    """15734 -> '16,000': a number as one would say it."""
    digits = math.floor(math.log10(abs(value))) - 1
    return f"{round(value, -digits):,.0f}" if digits >= 0 else f"{round(value, -digits):g}"


class ActScene(Scene):
    """Shared machinery for the acts: one stage, one clock, captions, beats and stills.

    The clock never stands still while the stage can be seen. Captions,
    curtains and cards come and go over a running picture; the only time the
    clock waits is while a card hides the stage completely. So an act is
    written as things to say and moments of the model to run on to (`say`,
    `watch`, `run_on`), and every wait is a stretch of the model running.

    Two settings stretch an act. `hz` is how fast the model runs, in lines
    per second. `pace` multiplies how long each sentence and each card stays
    up. Neither is assumed anywhere: an act asks for moments of the model
    ("the next time the dot is mid-line") rather than for fixed times.

    Time is kept on the video's frame grid: every stretch is rounded so that
    the total so far is a whole number of frames, which keeps motion even
    across the joins between animations and makes durations exact.
    """

    act = ""
    title = ""

    def setup(self):
        self.s = SETTINGS
        self.fps = float(config.frame_rate)
        self.pace = float(self.s.pace)
        self.speed = float(self.s.hz)     # lines of signal per second of video, right now
        self.stage: Stage | None = None
        self.beats: list[dict] = []
        self.captions: list[dict] = []
        self.cards: list[dict] = []
        self._caption = None
        self._caption_text = None     # as written: Manim's own copy drops the spaces
        self._caption_since = 0.0
        self._title = None
        self._card = None
        self._covered = False         # a card hides the stage: the one time the clock may wait
        self._due = 0.0               # seconds of video asked for so far
        self._frames_done = 0
        shutil.rmtree(self.s.out / "stills" / self.s.stem, ignore_errors=True)    # no stills left over from an earlier run

    # -- building

    def make_stage(self, model, panels=ALL_PANELS, t_start: float = 0.0, clock: float | None = None,
                   **options) -> Stage:
        """Build the stage, with the clock at `clock` (default: t_start, a dark screen)."""
        self.stage = Stage(model, hz=self.s.hz, panels=panels, t_start=t_start, clock=clock, **options)
        self.set_speed(self.s.hz)
        self.add(*self.stage.mobjects())
        if self.title:
            self._title = overlay.act_title(self.title)
            self.add(self._title)
        return self.stage

    def set_speed(self, lines_per_second: float) -> None:
        """Run the clock at this speed from now on. Too fast to follow, the screen is drawn as a camera would record it."""
        self.speed = float(lines_per_second)
        self.stage.exposure.set_value(exposure_for(self.speed / self.fps))
        self.stage.refresh()

    @property
    def lead_in(self) -> float:
        """How far the clock runs between an act's first frame and its first caption being up, in line periods."""
        return (CURTAIN + CAPTION_IN) * self.speed

    def _curtain(self, start: float, end: float) -> None:
        curtain = Rectangle(width=layout.FRAME_W + 1, height=layout.FRAME_H + 1, fill_color=style.BG,
                            fill_opacity=start, stroke_width=0)
        self.add(curtain)
        self._roll(CURTAIN, curtain.animate(rate_func=linear).set_fill(opacity=end))
        if end == 0:
            self.remove(curtain)

    def open(self) -> None:
        """Fade the act in from the background colour, already running."""
        self._curtain(1.0, 0.0)

    def close(self) -> None:
        """Let the last caption be read, then fade the act out, still running."""
        self._settle_caption()
        self._curtain(0.0, 1.0)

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

    def _animations(self, changes, length: float) -> list:
        out = []
        for change in changes:
            ease = squish_rate_func(smooth, 0.0, min(1.0, change.seconds / length))
            out.append(UpdateFromAlphaFunc(change.mobject, lambda _m, a, step=change.step: step(a), rate_func=ease))
        return out

    def _roll(self, seconds: float, *animations, changes=()) -> None:
        """Let `seconds` of video go by while these things happen. The clock runs on unless a card hides the stage."""
        length = self._span(seconds)
        playing = [*animations, *self._animations(changes, length)]
        if self.stage is not None and not self._covered:
            playing.insert(0, self.stage.clock.animate(rate_func=linear).increment_value(length * self.speed))
        if playing:
            self.play(*playing, run_time=length - 1e-9)
        else:
            self.wait(length + 1e-9, frozen_frame=True)

    def run(self, lines: float, *changes: Change) -> None:
        """Let the model clock advance by exactly `lines` line periods at the speed it is running at."""
        if lines < 1e-9 and not changes:
            return
        length = self._span(lines / self.speed)
        self.play(self.stage.clock.animate(rate_func=linear).increment_value(lines),
                  *self._animations(changes, length), run_time=length - 1e-9)

    def run_to(self, tau: float, *changes: Change) -> None:
        """Let the clock run on to `tau`."""
        lines = tau - self.stage.clock.get_value()
        if lines < -1e-6:
            raise ValueError(f"the clock is at {self.stage.clock.get_value():g}, already past {tau:g}")
        self.run(lines, *changes)

    def _moment(self, earliest: float, phase: float | None, every: float | None, ok) -> float:
        """The first moment at or after `earliest` when the clock is at `phase` within each `every` line periods."""
        if phase is None:
            return earliest
        every = self.stage.model.period if every is None else every
        target = earliest + max(0.0, (phase - earliest + 1e-6) % every - 1e-6)
        for _ in range(10_000):
            if ok is None or ok(target):
                return target
            target += every
        raise ValueError(f"the model never reaches phase {phase:g} at a moment that passes the check")

    def run_on(self, phase: float, *changes: Change, every: float | None = None, lines: float = 0.0, ok=None) -> float:
        """Let the clock run on to a landmark of the model, and return the time it is reached.

        The landmark is the next moment, at least `lines` line periods from
        now, when the clock is at `phase` within each `every` line periods
        (default: one repeat of the model) and `ok(time)`, if given, is true.
        """
        target = self._moment(self.stage.clock.get_value() + lines, phase, every, ok)
        self.run_to(target, *changes)
        return target

    def watch(self, *changes: Change, phase: float | None = None, every: float | None = None, lines: float = 0.0,
              ok=None) -> float:
        """Let the clock run while the caption is read, and return the time reached.

        It runs for what is left of the caption's reading time and for at
        least `lines` line periods, then on to the landmark as in `run_on`.
        """
        need = (self._reading_left() + 0.5 / self.fps) * self.speed if self._caption is not None else 0.0
        target = self._moment(self.stage.clock.get_value() + max(lines, need), phase, every, ok)
        self.run_to(target, *changes)
        return target

    def linger(self, seconds: float, *changes: Change) -> None:
        """Stay on what is showing for `seconds`, stretched by the pace. The clock runs on unless a card hides the stage."""
        self._roll(seconds * self.pace, changes=changes)

    def line_after(self, seconds: float = 0.0) -> float:
        """The first line to start at least `seconds` after the next caption can be up.

        For timing the thing a caption is about to announce: say the caption,
        and that line arrives just after it.
        """
        wait = self._reading_left() + CAPTION_OUT + CAPTION_IN + seconds
        return float(math.ceil(self.stage.clock.get_value() + wait * self.speed))

    def drive(self, seconds: float, speed_from: float, speed_to: float, on_speed=None, land_on: float | None = None) -> None:
        """Advance the clock for `seconds` while its speed slides between two values (lines per second).

        The speed changes by the same factor every second, and the screen's
        exposure follows it, so a picture too fast to follow is drawn as a
        camera would see it. The clock carries on at `speed_to` afterwards.

        `land_on` makes the drive end with the clock at that time within a
        picture, by moving its starting point. Use it only when the drive
        starts too fast to follow: a steady picture looks the same wherever
        in the picture the clock happens to be.
        """
        length = self._span(seconds)
        start = self.stage.clock.get_value()
        k = math.log(speed_to / speed_from)
        if land_on is not None:
            start += (land_on - start - self.drive_lines(length, speed_from, speed_to)) % self.stage.model.period

        def step(_mobject, a):
            lines = speed_from * length * (a if k == 0 else math.expm1(k * a) / k)
            speed = speed_from * math.exp(k * a)
            self.stage.clock.set_value(start + lines)
            self.stage.exposure.set_value(exposure_for(speed / self.fps))
            if on_speed:
                on_speed(speed)

        self.play(UpdateFromAlphaFunc(self.stage.clock, step, rate_func=linear), run_time=length - 1e-9)
        self.set_speed(speed_to)

    @staticmethod
    def drive_lines(seconds: float, speed_from: float, speed_to: float) -> float:
        """How far the clock moves during such a drive."""
        k = math.log(speed_to / speed_from)
        return speed_from * seconds * (1.0 if k == 0 else math.expm1(k) / k)

    def fade(self, panel, to: float = 1.0, seconds: float = 0.8) -> Change:
        """Bring a panel in (or take it out) while the clock runs."""
        start = panel.presence
        return Change(panel.static, lambda a: panel.set_presence(start + (to - start) * a), seconds)

    # -- cards

    def card_in(self, card, seconds: float = 0.6) -> None:
        """Lay a card over the stage, showing its first layer. Once it has arrived the clock waits behind it.

        The card covers the caption band as well, so the caption that is up
        is first given its full reading time and then leaves as the card
        arrives. Captions said while the card is up are drawn on top of it.
        """
        self._settle_caption()
        leaving = [] if self._caption is None else [FadeOut(self._caption)]
        self._caption = self._caption_text = None
        self._card = card
        card.shown = 1
        self.cards.append({"in": round(self.now, 4), "out": None})
        self._roll(seconds, FadeIn(card.backdrop), FadeIn(card.layers[0]), *leaving)
        self._covered = True

    def card_more(self, seconds: float = 0.6) -> None:
        """Bring in the card's next layer."""
        card = self._card
        self._roll(seconds, FadeIn(card.layers[card.shown]))
        card.shown += 1

    def card_out(self, seconds: float = 0.6) -> None:
        """Take the card away, and with it the caption said over it once that has been read. The clock runs again."""
        self._settle_caption()
        leaving = [] if self._caption is None else [FadeOut(self._caption)]
        self._caption = self._caption_text = None
        card, self._card = self._card, None
        self._covered = False
        self._roll(seconds, FadeOut(card.backdrop), *(FadeOut(layer) for layer in card.layers[:card.shown]), *leaving)
        self.cards[-1]["out"] = round(self.now, 4)

    # -- words

    def _reading_left(self) -> float:
        """Seconds the caption that is up still needs before it may go."""
        if self._caption is None:
            return 0.0
        return max(0.0, reading_time(self._caption_text, self.pace) - (self.now - self._caption_since))

    def _settle_caption(self) -> None:
        """Before a caption goes: make sure it has been up long enough to read, and note when it went."""
        if self._caption is None:
            return
        left = self._reading_left()
        if left > 1e-6:
            self._roll(left + 0.5 / self.fps)      # half a frame more, so rounding to whole frames never cuts it short
        self.captions[-1]["end"] = round(self.now, 4)

    def say(self, text: str | None) -> None:
        """Replace the caption. The picture carries on underneath while the words change."""
        if self._caption is not None:
            self._settle_caption()
            self._roll(CAPTION_OUT, FadeOut(self._caption))
        self._caption, self._caption_text = (overlay.caption(text), text) if text else (None, None)
        if self._caption is not None:
            self._roll(CAPTION_IN, FadeIn(self._caption))
            self._caption_since = self.now
            self.captions.append({"text": text, "start": round(self.now, 4), "end": None})

    # -- record

    def beat(self, name: str) -> None:
        """Mark a story beat: note the time and keep a still. It takes no time, so nothing pauses for it."""
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        still = self.s.out / "stills" / self.s.stem / f"{len(self.beats) + 1:02d}_{slug}.png"
        still.parent.mkdir(parents=True, exist_ok=True)
        self.renderer.update_frame(self, ignore_skipping=True)
        self.renderer.camera.get_image().convert("RGB").save(still)
        self.beats.append({
            "name": name, "seconds": round(self.now, 4),
            "clock": None if self.stage is None else round(self.stage.clock.get_value(), 6),
            "caption": self._caption_text,
            "still": str(still.relative_to(self.s.out)),
            "lint": self.lint(),
        })

    def lint(self) -> list[str]:
        """Layout problems in what is on screen now: the card if one is up, else the stage and title; and the caption."""
        if self._card is not None:
            items = self._card.lint_items()
        else:
            items = [] if self.stage is None else self.stage.lint_items()
            if self._title is not None:
                items.append(qa.LintItem("title", self._title, "text"))
        if self._caption is not None:
            items.append(qa.LintItem("caption", self._caption, "text"))
        return qa.lint(items)

    def tear_down(self):
        if self.captions and self.captions[-1]["end"] is None:
            self.captions[-1]["end"] = round(self.now, 4)
        record = {"name": self.s.stem, "act": self.act, "title": self.title, "lines": self.s.lines, "hz": self.s.hz,
                  "pace": self.s.pace, "fps": self.fps, "seconds": round(self.now, 4), "captions": self.captions,
                  "cards": self.cards, "beats": self.beats}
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
        for number in range(1, self.s.frames + 1):
            for field in (1, 2):
                self.run(half)
                self.beat(f"frame {number} field {field} done")


class Hook(ActScene):
    """A steady picture, slowed down until it turns out to be one moving dot."""

    act = "hook"
    STEADY, SLOWING = 4.0, 9.0    # seconds of steady picture, and of slowing down; the pace stretches both
    LINES_AFTER = 4.0             # lines of the slowed-down dot to show at the least
    FIRST_LINE = 1.0              # the slow-down ends as the first line of a picture begins
    DOT_AT = 0.65                 # the act ends with the dot this far through a line: lit, and clear of the edges

    def construct(self):
        model = MiniRaster(self.s.lines)
        fast, slow = ntsc.FH_HZ, self.s.hz            # a real set's line rate, and ours
        scale = overlay.SpeedScale(slow, fast)
        name = overlay.VideoTitle(VIDEO_TITLE, VIDEO_SUBTITLE)
        self.make_stage(model, panels=("crt",), t_start=-math.inf, clock=self.FIRST_LINE, extras=[scale, name])
        self.set_speed(fast)
        self.open()
        self.say("This is a television picture. A tiny one, drawn very fast.")
        self.linger(self.STEADY)
        self.beat("steady picture")
        self.say(f"Slow it down about {round_to_two_figures(fast / slow)} times...")
        self.drive(self.SLOWING * self.pace, fast, slow, on_speed=scale.set, land_on=self.FIRST_LINE)
        self.beat("slowed down")
        self.say("...and it turns out to be one moving dot.")
        # Carry on to a moment when the dot is part-way along a line and lit.
        self.watch(phase=self.DOT_AT, every=1.0, lines=self.LINES_AFTER, ok=lambda t: bool(model.beam_on(t)))
        self.beat("one moving dot")
        self.close()


class Act1(ActScene):
    """Brightness follows voltage: a dot that stays put while a voltage rises and falls."""

    act = "1"
    title = "1 \u00b7 Voltage in, brightness out"
    CYCLE = 5.6                   # seconds for the voltage to rise and fall once, before the pace stretches it

    def construct(self):
        rows = self.s.lines - 1
        cycle = self.CYCLE * self.pace * self.s.hz    # the same, in line periods: one caption to each rise and fall
        model = ParkedDot(rows=rows, row=rows // 2 - 1, period=cycle)
        stage = self.make_stage(model, panels=("crt", "signal"), signal_window=cycle)
        self.open()
        self.say("A video signal is a voltage that changes over time.")
        self.run_on(cycle / 2)
        self.beat("voltage high")
        self.watch(phase=0.0)
        self.say("Higher voltage, brighter dot. Lower voltage, darker dot.")
        self.run_on(cycle / 2)
        self.beat("bright dot")
        self.watch(phase=0.0)
        self.say("Engineers count it in IRE units: near 0 is black, 100 is white.")
        guides = [stage.signal.guides[ire] for ire in (ntsc.IRE_WHITE, ntsc.IRE_BLANK)]
        brighten = Change(stage.signal.static, lambda a: [g.set_fill(color=style.TEXT if a > 0.5 else style.MUTED)
                                                         for g in guides], 0.4)
        self.run_on(cycle / 2, brighten)
        self.beat("ire scale")
        self.watch(phase=0.0)
        self.close()


class Act2(ActScene):
    """When becomes where: the dot sweeps while the voltage climbs, and leaves a stripe."""

    act = "2"
    title = "2 \u00b7 When becomes where"
    SEEN = 3.0                    # sweeps to show under each caption at the least

    def construct(self):
        rows = self.s.lines - 1
        model = LineLoop(rows=rows, row=rows // 2 - 1, sync=False, burst=False)
        aligned = AlignedTrace(model, layout.row_axis(rows), drop_to=layout.H_GAUGE.top)
        aligned.set_presence(0.0)
        stage = self.make_stage(model, panels=("crt", "signal", "h_gauge"), t_start=AS, hidden=("h_gauge",),
                                extras=[aligned])
        self.open()
        self.say("Now sweep the dot from left to right while the voltage climbs.")
        self.watch(self.fade(stage.h_gauge), phase=MID_SWEEP, every=1.0, lines=self.SEEN)
        self.beat("sweeping")
        self.say("The screen keeps glowing briefly where the dot has been.")
        self.watch(phase=MID_SWEEP, every=1.0, lines=self.SEEN)
        self.beat("glow")
        self.say("Earlier in the signal lands further left. Later lands further right.")
        self.watch(self.fade(aligned), phase=MID_SWEEP, every=1.0, lines=self.SEEN)
        self.beat("when is where")
        self.say("Timing decides position. Hold on to that idea.")
        self.watch(lines=self.SEEN)
        self.close()


class Act3(ActScene):
    """Going back: the sync pulse, the dark return trip, the gap between lines, the sawtooth."""

    act = "3"
    title = "3 \u00b7 Getting back"
    SEEN = 3.0                    # sweeps to show under each caption at the least
    NOTICE = 0.8                  # seconds between a caption arriving and the thing it announces first appearing

    def construct(self):
        rows = self.s.lines - 1
        row = rows // 2 - 1
        # The signal gains its sync pulse, then its colorburst, as the captions reach them.
        model = Switched([(-math.inf, LineLoop(rows, row, sync=False, burst=False))])
        aligned = AlignedTrace(model, layout.row_axis(rows), drop_to=layout.H_GAUGE.top)
        stage = self.make_stage(model, panels=("crt", "signal", "h_gauge", "h_history"), t_start=AS,
                                hidden=("h_history",), extras=[aligned])
        self.open()
        self.say("At the right edge the dot has to get back. How does it know when?")
        self.watch(phase=0.75, every=1.0, lines=self.SEEN)
        self.beat("how does it know")
        model.add(self.line_after(self.NOTICE), LineLoop(rows, row, burst=False))
        self.say("The signal tells it: a sharp dip below black, the sync pulse.")
        self.watch(phase=MID_SWEEP, every=1.0, lines=self.SEEN)
        self.beat("sync pulse")
        self.say("The dot is switched off for the trip back, so nothing is drawn.")
        self.watch(phase=0.05, every=1.0, lines=self.SEEN)       # part-way back, inside the sync pulse
        self.beat("beam off")
        burst_from = self.line_after(self.NOTICE)
        model.add(burst_from, LineLoop(rows, row))
        self.say("Now look closely at the gap between one line and the next.")
        before, after = overlay.BlankingCard.SPAN
        gap = next(g for g in (burst_from, burst_from + 1.0) if stage.signal.holds(g + before, g + after))
        stage.signal.look_at(gap + before, gap + after)
        self.run_to(gap + 0.6)                                   # that gap has just been drawn, colorburst and all
        self.linger(1.4, Change(stage.signal.look, stage.signal.show_look, 0.4))
        self.beat("where to look")
        self.card_in(overlay.BlankingCard())
        stage.signal.show_look(0.0)
        self.linger(1.5)
        self.say("The dip is the sync pulse. The flat steps beside it are called porches.")
        self.card_more()
        self.linger(3.0)
        self.beat("porches")
        self.say("The ripple is the colorburst: a reference the television uses for color.")
        self.card_more()
        self.linger(3.0)
        self.beat("colorburst")
        self.card_out()
        self.say("Plot the dot's sideways position over time and you get a sawtooth.")
        self.watch(self.fade(aligned, 0.0, 0.5), self.fade(stage.h_history), phase=MID_SWEEP, every=1.0, lines=4.0)
        self.beat("sawtooth")
        self.close()


class Act4(ActScene):
    """Stacking lines: the vertical sweep, one row per line, and vertical sync.

    The first field is drawn over and over (`FieldLoop`), so the rows, the
    gaps between them and the trip back to the top can each be pointed out
    while they keep happening. The second field waits for the next act.
    """

    act = "4"
    title = "4 \u00b7 Stacking lines"

    def construct(self):
        model = FieldLoop(self.s.lines)
        half = self.s.lines // 2
        first = 2.0 if half >= 3 else 1.0                    # with lines to spare, the first words arrive with one stripe drawn
        still_at = first + MID_SWEEP                         # stills: the dot well along that same line of a later pass
        stage = self.make_stage(model, t_start=1.0, clock=first - self.lead_in, color_by_field=False,
                                hidden=("v_gauge", "v_history", "table"), v_span=model.period + 0.5,
                                panels=("crt", "signal", "h_gauge", "h_history", "v_gauge", "v_history", "table"))
        self.open()
        self.say("One stripe is not a picture. A second, slower sweep moves the dot down.")
        self.watch(self.fade(stage.v_gauge), self.fade(stage.v_history), phase=still_at)
        self.beat("moving down")
        self.say("Each line of signal becomes one row of the picture. Notice the gaps.")
        self.watch(self.fade(stage.table), phase=still_at)
        self.beat("rows")
        self.say("At the bottom a much longer dip arrives: vertical sync. Back to the top.")
        self.run_on(0.5)                                     # the dot half-way back up, switched off, in the long dip
        self.beat("vertical sync")
        self.watch()
        self.close()


class Act5(ActScene):
    """Two passes: the second field fills the gaps, and why it lands there."""

    act = "5"
    title = "5 \u00b7 Two passes"

    def construct(self):
        lines = self.s.lines
        model = MiniRaster(lines)
        half = lines // 2
        # The first words arrive as the first pass is drawing its last, half, line.
        stage = self.make_stage(model, t_start=1.0, clock=half - self.lead_in, color_by_field=False, hidden=("status",))
        self.open()
        self.say("The first pass skipped every other row. The second pass fills them in.")
        self.watch(phase=lines - 0.3)                        # the end of the second pass
        self.beat("second pass")
        self.say("Each pass is called a field. Two fields make one complete picture.")
        tint = Change(stage.table.static, stage.table.color_rows, 0.8)
        self.watch(self.fade(stage.status), tint, phase=half + 0.3)
        self.beat("fields")
        self.say("Two quick half-pictures flicker less than one slow full one.")
        self.watch(phase=lines - 0.2)
        self.beat("less flicker")
        self.run_on(0.0)                                     # a picture is complete
        self.card_in(overlay.InterlaceCard(model))
        self.say("On a real screen the dot sinks steadily, so every row slopes a little.")
        self.card_more()
        self.linger(3.0)
        self.beat("first pass path")
        self.say(f"A field is {half}\u00bd lines long, so the next one starts half-way along a line...")
        self.card_more()
        self.linger(3.0)
        self.say("...so field 2's rows land half-way between field 1's rows: in the gaps.")
        self.linger(3.0)
        self.beat("in the gaps")
        self.card_out()
        self.close()


class Act6(ActScene):
    """The whole machine at once, the toy beside the real thing, and back up to full speed."""

    act = "6"
    title = "6 \u00b7 The whole machine"
    SPEEDING_UP = 7.0             # seconds, before the pace stretches it

    def construct(self):
        lines = self.s.lines
        fast, slow = ntsc.FH_HZ, self.s.hz
        scale = overlay.SpeedScale(slow, fast)
        scale.set(slow)
        scale.set_presence(0.0)
        stage = self.make_stage(MiniRaster(lines), extras=[scale])
        self.open()
        self.say("Signal in. Two sweeps steering. One dot painting.")
        self.watch(phase=lines - 0.4)                        # a whole picture, nearly done
        self.beat("first picture")
        self.say("Watch one thing at a time: the dot, the two sweeps, the signal, the rows.")
        self.watch(phase=lines - 0.4)
        self.beat("second picture")
        self.run_on(0.0)
        self.card_in(overlay.NumbersCard(lines, self.s.hz))
        self.say("A real television does the same, with more lines and far faster.")
        self.linger(6.0)
        self.beat("the real numbers")
        self.card_out()
        self.say("Now speed it back up, and the dot becomes a picture again.")
        others = [panel for name, panel in stage.panels.items() if name != "crt"]
        self.linger(1.0, *(self.fade(panel, 0.0) for panel in others))
        self.linger(0.8, self.fade(scale))
        self.drive(self.SPEEDING_UP * self.pace, slow, fast, on_speed=scale.set)
        self.beat("a picture again")
        self.say("It all depends on exact timing. Next: what happens when the timing slips.")
        self.watch()
        self.beat("ending")
        self.close()


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4,
                                   "5": Act5, "6": Act6}
ALL_ACTS = ("hook", "1", "2", "3", "4", "5", "6")


# ---------------------------------------------------------------- rendering

def render_act(act: str, args: argparse.Namespace, out: Path) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    global SETTINGS
    width, height, fps = QUALITIES[args.quality]
    stem = output_stem(args, act)
    SETTINGS = Settings(args.lines, args.hz, args.pace, args.frames, out, stem)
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


def render_side_by_side(args: argparse.Namespace, out: Path, acts) -> list[str]:
    """Render acts `args.jobs` at a time, each in its own process and media folder. Returns the failures."""
    def one(act: str):
        command = [sys.executable, str(Path(__file__).resolve()), "--act", act, "--lines", str(args.lines),
                   "--hz", repr(args.hz), "--pace", repr(args.pace), "--frames", str(args.frames),
                   "--quality", args.quality, "--out", str(out),
                   "--media-dir", str(Path(args.media_dir) / f"job_{act}")]
        return act, subprocess.run(command + (["--stills-only"] if args.stills_only else []),
                                   capture_output=True, text=True)

    failures = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for act, done in pool.map(one, acts):
            if done.returncode == 0:
                print(done.stdout.strip(), flush=True)
            else:
                reason = (done.stderr.strip().splitlines() or ["no message"])[-1]
                failures.append(f"act {act} failed (exit status {done.returncode}): {reason}")
    return failures


def join(videos, final) -> Path:
    """Join videos of the same format end to end, without re-encoding."""
    final = Path(final)
    listing = final.parent / (final.stem + ".parts.txt")
    quoted = [str(Path(v).resolve()).replace("'", "'\\''") for v in videos]
    listing.write_text("".join(f"file '{name}'\n" for name in quoted), encoding="utf-8")
    try:
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
                        "-c", "copy", str(final)], check=True)
    finally:
        listing.unlink(missing_ok=True)
    return final


def write_combined_beats(args: argparse.Namespace, out: Path, acts) -> Path:
    """One beats file for the whole video: each act's captions and beats, on the joined video's clock."""
    start, combined = 0.0, []
    for act in acts:
        record = json.loads((out / "beats" / f"{output_stem(args, act)}.json").read_text(encoding="utf-8"))
        for entry in record["captions"]:
            entry["start"], entry["end"] = round(entry["start"] + start, 4), round(entry["end"] + start, 4)
        for entry in record["cards"]:
            entry["in"], entry["out"] = round(entry["in"] + start, 4), round(entry["out"] + start, 4)
        for entry in record["beats"]:
            entry["seconds"] = round(entry["seconds"] + start, 4)
        combined.append({"act": record["act"], "title": record["title"], "start": round(start, 4),
                         "seconds": record["seconds"], "captions": record["captions"], "cards": record["cards"],
                         "beats": record["beats"]})
        start += record["seconds"]
    path = out / "beats" / f"{output_stem(args)}.json"
    path.write_text(json.dumps({"name": output_stem(args), "lines": args.lines, "hz": args.hz, "pace": args.pace,
                                "seconds": round(start, 4), "acts": combined}, indent=1), encoding="utf-8")
    return path


def layout_problems(record: Path) -> list[str]:
    """What the layout check found, read from a beats file (one act's or the whole video's): a line per problem."""
    found = json.loads(Path(record).read_text(encoding="utf-8"))
    problems = []
    for act in found.get("acts", [found]):
        name = act["act"] if act["act"] in ("hook", "capstone") else f"act {act['act']}"
        for beat in act["beats"]:
            problems += [f'{name}, "{beat["name"]}": {problem}' for problem in beat["lint"]]
    return problems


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
        with tempfile.TemporaryFile(dir=folder):         # its own name each time: several jobs may check at once
            pass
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
    videos = []
    if args.act == "all" and args.jobs > 1:
        failures = render_side_by_side(args, out, acts)
        if failures:
            print("error: " + "; ".join(failures), file=sys.stderr)
            return 1
        videos = [out / f"{output_stem(args, act)}.mp4" for act in acts]
    else:
        for act in acts:
            video = render_act(act, args, out)
            videos.append(video)
            print(video if video else out / "stills" / output_stem(args, act), flush=True)
    record = out / "beats" / f"{output_stem(args)}.json"
    if args.act == "all":
        print(write_combined_beats(args, out, acts))
    problems = layout_problems(record)
    if problems:                            # the files are written all the same: say so, and say where to look
        print("warning: the layout check found problems; look at these stills before using the result:\n  "
              + "\n  ".join(problems), file=sys.stderr)
    if args.act == "all":
        if not args.stills_only:
            try:
                print(join(videos, out / f"{output_stem(args)}.mp4"))
            except (OSError, subprocess.CalledProcessError) as exc:
                print(f"error: could not join the acts into one video: {exc}", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
