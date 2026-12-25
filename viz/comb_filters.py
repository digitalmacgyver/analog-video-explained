#!/usr/bin/env python3
"""Comb filters: how a television tells color from fine detail by comparing lines, and pictures (Manim).

Appendix B2 of the series. Appendix B1 ended with a television that takes the
color out of the signal the simple way: whatever is fast is color. Fine
stripes are fast too, so it paints them in color that was never sent, and it
leaves dots where two colors meet. The signal was built with a clue in it:
the ripple that carries the color is upside down on the next line, and again
at the same spot one picture later. Whatever is the same in both is picture;
whatever turned over is color. The acts climb the ladder of televisions that
use the clue: one that compares each line with the line before, one that
leans on whichever neighboring line is more alike, one that compares with
the picture before, and one that chooses among them spot by spot. Each
mends a fault of the one before, and each fault comes out of the model.
Nothing stops moving while it is on screen: captions change over it.

USAGE
    ./venv/bin/python viz/comb_filters.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 15 to 63.
                     Default 15. More lines make the slow acts longer: the lines
                     at a patch's edge come round less often.
    --hz F           Lines drawn per second of video while one line is being worked
                     on. Any number greater than zero, fractions allowed. Default 0.5
                     (a line every two seconds). Whole pictures are always compared at
                     two pictures a second.
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --ripples F      Ripples to a line. A whole number and a half, from 34.5 to 60.5,
                     so that the ripple turns over from one line to the next as the
                     real one does. Default 36.5 (the real signal has 227.5).
    --step F         Acts 4 and 5: how far the patches of color slide from one picture
                     to the next, as a share of the picture's width. More than 0, at
                     most 0.1. Default 0.08.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     act 5's map and picture running with no captions, for looping.
    --frames K       Pictures to show in the capstone. Default 10: the patches slide
                     once across and back.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/comb_filters
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/comb_filters[_PART][_linesN][_hzF][_paceF][_ripplesF][_stepF][_QUALITY].mp4
                                            PART is hook, act1 ... act5 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/comb_filters.py                              # the whole video, 1080p60
    ./venv/bin/python viz/comb_filters.py --quality draft              # a quick look
    ./venv/bin/python viz/comb_filters.py --act 2 --stills-only --quality medium
                                                                       # one act's stills, in seconds
    ./venv/bin/python viz/comb_filters.py --act 4 --step 0.04 --quality medium   # slower movement
    ./venv/bin/python viz/comb_filters.py --act capstone --frames 20

Design, storyboard and sources: viz/comb_filters_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))

from avlib import color, comb, overlay, production, scene  # noqa: E402
from avlib import comb_panels as kp  # noqa: E402
from avlib.color import SimpleSeparator  # noqa: E402
from avlib.color_scene import ActScene  # noqa: E402
from avlib.comb import AdaptiveComb, Comb2D, FrameComb, LineComb, MovingSignal  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.raster import phase_of_x  # noqa: E402
from avlib.scene import CAPTION_IN, CAPTION_OUT, Change, reading_time  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/comb_filters"
NAME = "comb_filters"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "capstone")
VIDEO_TITLE = "Color and brightness: comb filters"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Appendix B2"
MIN_LINES = comb.MIN_ROWS + 1  # fewer, and a patch of color has no line inside it in each field
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_LINES = 15
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see two lines being compared
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"ripples": color.CYCLES, "step": comb.STEP}      # how big each thing is unless told otherwise
PICTURES = 2.0                # pictures a second while whole pictures are compared: see `fast_speed`
REAL_RIPPLES = "227\u00bd"    # to a line in the real signal: SMPTE 170M-2004, p.8
REAL_LINES = 525              # to a picture: SMPTE 170M-2004, p.8
PLOTS = ("two", "sum", "difference", "mirror")            # a comb's arithmetic: the panels `comb_panels` makes
NEIGHBOR = "the neighbor most like it"
EARLIER = "the same line one picture before"


def fast_speed(lines: int, hz: float) -> float:
    """Lines a second while whole pictures are compared: two pictures a second, whatever --hz is.

    Two, because of what a screen run fast does to the eye. Each point of a
    screen brightens when the dot repaints it and fades until it returns, and
    a comb's fault can change from one picture to the next: both happen once
    a picture. Nothing may flash more than three times a second, and at two
    pictures a second nothing does. The sweep of the dot can still be seen,
    so a picture that a comb gets exactly right does not stand still. A
    faster --hz does not raise it: that would be a way to make a cut that
    flashes.
    """
    return PICTURES * lines


def still_signal(lines: int, ripples: float) -> MovingSignal:
    """Appendix B1's last picture, the same on every row: fine stripes, and green against magenta."""
    return MovingSignal(lines, comb.still_film(color.detail(ripples), lines - 1), ripples)


def patch_signal(lines: int, ripples: float, lean: float = 0.0, path=(0.0,)) -> MovingSignal:
    """That picture with its patches of color cut short; the stripes may lean, and the patches may slide."""
    return MovingSignal(lines, comb.patch_film(ripples, lines - 1, lean=lean, path=path), ripples)


# ---------------------------------------------------------------- arguments

def ripples(text: str) -> float:
    """An argument type: ripples to a line, a whole number and a half within the range the toy can show."""
    low, high = color.MIN_CYCLES, color.MAX_CYCLES
    message = f"ripples must be a whole number and a half, from {low:g} to {high:g} (got {text!r})"
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if not (math.isfinite(value) and low <= value <= high and (2 * value) % 2 == 1):
        raise argparse.ArgumentTypeError(message)
    return value


def picture_lines(text: str) -> int:
    """An argument type: lines per frame, odd, with room for a patch of color that has lines inside it."""
    message = f"lines must be an odd whole number, from {MIN_LINES} to {MAX_LINES} (got {text!r})"
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if not MIN_LINES <= value <= MAX_LINES or value % 2 == 0:
        raise argparse.ArgumentTypeError(message)
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="comb_filters.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=picture_lines, default=DEFAULT_LINES)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--ripples", type=ripples, default=SIZES["ripples"])
    parser.add_argument("--step", type=production.between("step", 0.0, comb.MOST_STEP), default=SIZES["step"])
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=production.count("frames"), default=len(comb.slide()))
    parser.add_argument("--jobs", type=production.count("jobs"), default=1)
    parser.add_argument("--quality", choices=tuple(QUALITIES), default="high")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--media-dir", default="media")
    parser.add_argument("--stills-only", action="store_true")
    return parser


def parse_args(argv=None) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def output_stem(args: argparse.Namespace, act: str | None = None) -> str:
    """File name (without extension) for an act rendered with these settings."""
    act = args.act if act is None else act
    part = "" if act == "all" else f"_{act}" if act in ("hook", "capstone") else f"_act{act}"
    lines = "" if args.lines == DEFAULT_LINES else f"_lines{args.lines}"
    hz = "" if args.hz == DEFAULT_HZ else f"_hz{args.hz:g}"
    pace = "" if args.pace == DEFAULT_PACE else f"_pace{args.pace:g}"
    sizes = "".join(f"_{name}{getattr(args, name):g}" for name, usual in SIZES.items() if getattr(args, name) != usual)
    quality = "" if args.quality == "high" else f"_{args.quality}"
    return f"{NAME}{part}{lines}{hz}{pace}{sizes}{quality}"


# ------------------------------------------------------------------- scenes

class CombAct(ActScene):
    """An act of this video. Each has a `build`, which makes its signal, its combs and its panels from the settings.

    What `build` returns says, besides, which panels show a comb at work on
    one line (`slow`) and which show whole pictures side by side (`fast`,
    and `also` for any that share their place). The test of flash safety
    builds the same panels and runs the fast ones as the act does.
    """

    SPEEDING_UP = 2.0             # seconds from walking pace to whole pictures, before the pace stretches it
    HAND_OVER = 1.6               # seconds for one stage's panels to leave and the next one's to arrive
    IN_PATCH = 0.85               # of the picture's width: where the dot is, inside a patch of color, for a still of the ripple
    PICTURE_DONE = 0.25           # of a line before a picture ends: where stills of whole pictures are taken

    @staticmethod
    def build(lines: int, ripples: float, step: float) -> SimpleNamespace:
        raise NotImplementedError

    def make(self) -> SimpleNamespace:
        self.built = built = self.build(self.s.lines, self.s.ripples, self.s.step)
        self.signal = built.signal
        return built

    @property
    def fast(self) -> float:
        return fast_speed(self.s.lines, self.s.hz)

    # -- moments of the model that an act asks for

    def before(self, tau: float) -> bool:
        """True on a whole line that a line comb compares with the line before it (a field's first has none)."""
        return self.full_line(tau) and float(self.built.line.compared(tau)) == -1.0

    def kind(self, tau: float) -> str:
        """Where the line that `tau` is in lies against the patches of color.

        "top" and "last" are a patch's first and last lines in a field,
        "inside" those between, "under" and "over" the plain lines just below
        and just above a patch, "plain" any other whole line, and "" a line
        that paints no whole row.
        """
        top, bottom = self.signal.film.patch_rows

        def colored(t: float) -> bool:
            row = self.signal.row_of(t)
            return row is not None and top <= row < bottom

        if not self.full_line(tau):
            return ""
        here, above, below = colored(tau), colored(tau - 1.0), colored(tau + 1.0)
        if here:
            return "top" if not above else "last" if not below else "inside"
        return "under" if above else "over" if below else "plain"

    def top(self, tau: float) -> bool:
        """True on the top line of a patch: the line before is plain (a line comb fails), the line after is alike."""
        return self.kind(tau) == "top"

    def colored(self, tau: float) -> bool:
        return self.kind(tau) in ("top", "inside", "last")

    @property
    def in_patch(self) -> float:
        return float(phase_of_x(self.IN_PATCH))

    @property
    def picture_done(self) -> dict:
        """A landmark for `watch`: the end of a picture, every row of it just painted."""
        lines = self.s.lines
        return {"phase": lines - self.PICTURE_DONE, "every": lines}

    @property
    def sliding(self) -> dict:
        """A landmark for `watch`: the end of a picture in the middle of a slide, out or back."""
        lines = self.s.lines
        return {"phase": comb.STEPS * lines - self.PICTURE_DONE, "every": (comb.STEPS + 1) * lines}

    @property
    def sliding_back(self) -> dict:
        """A landmark for `watch`: the end of a picture in the middle of the slide back, the stripes being uncovered."""
        lines = self.s.lines
        return {"phase": (2 * comb.STEPS + 1) * lines - self.PICTURE_DONE, "every": 2 * (comb.STEPS + 1) * lines}

    # -- where an act starts, so that its first landmarks come without a wait

    def start_on(self, line: int, words: str) -> float:
        """The clock to start at, for the sweep after the first caption (`words`) to end on `line` of the third picture."""
        read = (reading_time(words, self.pace) + 0.5 / self.fps) * self.speed
        margin = min(0.4, 0.25 * self.speed)
        return 2.0 * self.s.lines + line + self.NEAR_END - margin - read - self.lead_in

    def lead_line(self, then: str, ok) -> int:
        """The line an act's first sweep should end on, for the landmark after its next caption (`then`) to come soonest."""
        lines = self.s.lines
        read = (reading_time(then, self.pace) + CAPTION_OUT + CAPTION_IN + 1.0 / self.fps) * self.speed

        def wait(line: int) -> float:
            ready = 2.0 * lines + line + self.NEAR_END + read
            return next(k for k in range(4 * lines) if ok(math.ceil(ready - self.NEAR_END) + k + self.NEAR_END))

        return min((line for line in range(lines) if self.full_line(2.0 * lines + line + 0.5)), key=wait)

    # -- changes of scene

    def swap(self, old: str, new: str) -> list:
        """One comb's arithmetic gives way to another's, in the same boxes."""
        panels = self.stage.panels
        return ([self.fade(panels[f"{part}{old}"], 0.0) for part in PLOTS]
                + [self.fade(panels[f"{part}{new}"]) for part in PLOTS])

    def hand_over(self, old, new, seconds: float) -> list[Change]:
        """The `old` panels leave in the first half of `seconds` and the `new` ones arrive in the second.

        One stretch, played without a pause: the two sets are never on screen
        together, and the stage is never left empty for the clock to run
        unseen (a stretch with nothing on it is a still picture).
        """
        def leave(panel) -> Change:
            start = panel.presence
            return Change(panel.static, lambda a: panel.set_presence(start * max(0.0, 1.0 - 2.0 * a)), seconds)

        def arrive(panel) -> Change:
            return Change(panel.static, lambda a: panel.set_presence(max(0.0, 2.0 * a - 1.0)), seconds)

        return [*(leave(panel) for panel in old), *(arrive(panel) for panel in new)]

    def side_by_side(self) -> None:
        """From one line at walking pace to whole pictures, two of them, at speed."""
        panels, built = self.stage.panels, self.built
        old = [panels[name] for name in built.slow if panels[name].presence > 0]
        self.run(self.HAND_OVER * self.speed, *self.hand_over(old, [panels[name] for name in built.fast], self.HAND_OVER))
        self.drive(self.SPEEDING_UP * self.pace, self.speed, self.fast)


class Hook(CombAct):
    """Where appendix B1 stopped: its last picture, painted the simple way. Then the television is given a comb filter."""

    act = "hook"
    START = "Appendix B1 ended here: false color on fine stripes, and dots where colors meet."
    CURE = "The cure is a comb filter: it compares each line of the signal with its neighbors."

    @staticmethod
    def build(lines, ripples, step=None):
        signal = still_signal(lines, ripples)
        simple, line, switch = SimpleSeparator(signal), LineComb(signal), kp.Moment()
        panels = kp.hook_stage(signal, simple, line, switch, VIDEO_TITLE, VIDEO_SUBTITLE)
        return SimpleNamespace(signal=signal, simple=simple, line=line, switch=switch, panels=panels,
                               slow=(), fast=("crt",), also=())

    def construct(self):
        built = self.make()
        self.stage_of(built.panels, period=self.s.lines, clock=1.0)
        self.set_speed(self.fast)
        self.open()
        self.say(self.START)
        self.watch(**self.picture_done)
        self.beat("where appendix B1 ended")
        built.switch.at = at = self.moment_after(self.NOTICE)
        self.say(self.CURE)
        self.watch(**self.picture_done, until=at + self.s.lines)     # every row painted again since the comb took over
        self.beat("a comb filter")
        self.say("There are several kinds. Each one mends a fault of the one before.")
        self.watch(**self.picture_done)
        self.beat("several kinds")
        self.close()


class Act1(CombAct):
    """The clue: the ripple is upside down on the next line. Add two lines and it cancels; subtract, and the brightness does."""

    act = "1"
    title = "1 \u00b7 The clue in the signal"
    FIRST = "The signal again, a line at a time: this line, drawn over the line before it."

    @staticmethod
    def build(lines, ripples, step=None):
        signal = still_signal(lines, ripples)
        simple, line = SimpleSeparator(signal), LineComb(signal)
        panels = {"sent": kp.sent_screen(signal, line.compared), **kp.comb_panels(signal, line),
                  **kp.pair_panels(signal, simple.rgb, line.rgb, "The simple way", "Comparing each line with the one before")}
        return SimpleNamespace(signal=signal, simple=simple, line=line, panels=panels,
                               slow=("sent", *PLOTS), fast=("left", "right"), also=())

    def construct(self):
        built = self.make()
        stage = self.stage_of(built.panels, period=self.s.lines, clock=self.start_on(2, self.FIRST),
                              hidden=("sum", "difference", "mirror", *built.fast))
        mirror = stage.mirror
        mirror.show_total(0.0)                                  # the sum comes in when the two are added
        ok = self.before
        self.open()
        self.say(self.FIRST)
        self.sweep(ok=ok)
        self.beat("two lines")
        self.say("The two are almost the same. Only the ripple differs: it is upside down.")
        self.watch(self.fade(mirror), phase=self.in_patch, every=1.0, ok=ok)
        self.beat("upside down")
        # "227.5 subcarrier cycles per horizontal line, so subcarrier phase reverses every line": Grass Valley,
        # NTSC Studio Timing, p.24.
        self.say(f"It was built that way: {REAL_RIPPLES} ripples to a line. The odd half turns the next line over.")
        self.sweep(ok=ok)
        self.beat("built in")
        self.say("Add the two lines: the ripples cancel, and what is left is the brightness.")
        self.watch(self.fade(stage.sum), scene.Change(mirror.total, mirror.show_total, 0.8),
                   phase=self.in_patch, every=1.0, ok=ok)
        self.beat("add")
        self.say("Take one from the other: the brightness cancels, and what is left is the color.")
        self.sweep(self.fade(stage.difference), ok=ok)
        self.beat("take away")
        self.say("The fine stripes are the same on both lines, so they are not taken for color.")
        self.sweep(ok=ok)
        self.beat("stripes cancel")
        self.say("Whole pictures, side by side. Comparing lines: no false color, and no dots.")
        self.side_by_side()
        self.watch(**self.picture_done)
        self.beat("side by side")
        self.say("That is a comb filter working one line at a time. Engineers call it a line comb.")
        self.watch(**self.picture_done)
        self.beat("a line comb")
        self.close()


class Act2(CombAct):
    """A picture that changes from top to bottom: the line comb fails at the edges, and a comb that picks its neighbor does not."""

    act = "2"
    title = "2 \u00b7 Where two lines differ"
    HARDER = "A harder picture: the patches of color now have a top edge and a bottom edge."
    EDGE = "At an edge, the line before is not alike: half the ripple stays in the brightness."

    @staticmethod
    def build(lines, ripples, step=None):
        signal = patch_signal(lines, ripples)
        line, two, cure = LineComb(signal), Comb2D(signal), kp.Moment()
        panels = {"sent": kp.sent_screen(signal, lambda tau: (two if tau >= cure.at else line).compared(tau)),
                  **kp.comb_panels(signal, line, tag="1"),
                  **kp.comb_panels(signal, two, tag="2", other_words=NEIGHBOR, added=False),
                  **kp.pair_panels(signal, line.rgb, two.rgb, "A line comb", "Leaning on the neighbor most like it")}
        return SimpleNamespace(signal=signal, line=line, two=two, cure=cure, panels=panels,
                               slow=("sent", *(f"{part}{tag}" for tag in "12" for part in PLOTS)), fast=("left", "right"),
                               also=())

    def construct(self):
        built = self.make()
        start = self.start_on(self.lead_line(self.EDGE, self.top), self.HARDER)
        self.stage_of(built.panels, period=self.s.lines, clock=start,
                      hidden=(*(f"{part}2" for part in PLOTS), *built.fast))
        self.open()
        self.say(self.HARDER)
        self.sweep(ok=self.full_line)
        self.beat("edges")
        # "Uncancelled chroma breaks through onto the luminance signal and causes dots at vertical transitions":
        # Watkinson, The Engineer's Guide to Decoding and Encoding, p.40.
        self.say(self.EDGE)
        self.sweep(ok=self.top)                                   # the top line of a patch: the line before is plain
        self.beat("an edge")
        # "an adaptive filter which selects the line above or the line below for combining with the line of
        # interest": U.S. patent 4,845,547 (reference index, web_comb_filters).
        self.say("The cure: look at the line below as well, and lean on whichever is more alike.")
        built.cure.at = self.clock
        self.sweep(*self.swap("1", "2"), ok=self.top)             # a top line again: now it leans on the line below
        self.beat("the more alike neighbor")
        self.say("Whole pictures. On the left, dots hang along the edges. On the right, none.")
        self.side_by_side()
        self.watch(**self.picture_done)
        self.beat("side by side")
        self.say("It looks up and down as well as along the line. Engineers call it a 2D comb.")
        self.watch(**self.picture_done)
        self.beat("a 2D comb")
        self.close()


class Act3(CombAct):
    """Stripes that lean: no neighboring line is alike. One more place to look: the same line, one picture earlier."""

    act = "3"
    title = "3 \u00b7 Back in time"
    FIRST = "Harder still: fine stripes that lean. Every line now differs from its neighbors."

    @staticmethod
    def build(lines, ripples, step=None):
        signal = patch_signal(lines, ripples, lean=comb.LEAN)
        two, three, back = Comb2D(signal), FrameComb(signal), kp.Moment()
        panels = {"sent": kp.sent_screen(signal, lambda tau: (three if tau >= back.at else two).compared(tau)),
                  **kp.comb_panels(signal, two, tag="2", other_words=NEIGHBOR, added=False),
                  **kp.comb_panels(signal, three, tag="3", other_words=EARLIER),
                  **kp.pair_panels(signal, two.rgb, three.rgb, "A 2D comb", "Comparing with the picture before")}
        return SimpleNamespace(signal=signal, two=two, three=three, back=back, panels=panels,
                               slow=("sent", *(f"{part}{tag}" for tag in "23" for part in PLOTS)), fast=("left", "right"),
                               also=())

    def construct(self):
        built = self.make()
        self.stage_of(built.panels, period=self.s.lines, clock=self.start_on(2, self.FIRST),
                      hidden=(*(f"{part}3" for part in PLOTS), *built.fast))
        self.open()
        self.say(self.FIRST)
        self.sweep(ok=self.full_line)
        self.beat("leaning stripes")
        # "It is necessary to revert to simple Y/C separation when comb mesh failure occurs": Watkinson, p.40.
        self.say("With no neighbor alike, the comb falls back on the simple way: false color again.")
        self.sweep(ok=self.full_line)
        self.beat("no neighbor alike")
        self.say("One more place to look: the same line, one whole picture earlier.")
        built.back.at = self.clock
        self.sweep(*self.swap("2", "3"), ok=self.full_line)
        self.beat("one picture earlier")
        # "With 525 lines per frame, there are 119437.5 subcarrier cycles each frame. This causes subcarrier phase
        # to reverse every frame": Grass Valley, NTSC Studio Timing, p.24.
        self.say(f"A picture has {REAL_LINES} lines, an odd number: so there, too, the ripple is upside down.")
        self.watch(phase=self.in_patch, every=1.0, ok=self.colored)
        self.beat("upside down again")
        # "Frame-comb filtering can actually provide perfect decoding but only if there is no movement": Snell &
        # Wilcox, Composite Decoder white paper, p.5.
        self.say("If nothing has moved, the result is exact: no false color, fine stripes and all.")
        self.side_by_side()
        self.watch(**self.picture_done)
        self.beat("side by side")
        self.say("It looks back in time as well. Engineers call it a 3D comb.")
        self.watch(**self.picture_done)
        self.beat("a 3D comb")
        self.close()


def moving_signal(lines: int, ripples: float, step: float) -> MovingSignal:
    """Leaning stripes, with the patches of color sliding across them and back."""
    return patch_signal(lines, ripples, lean=comb.LEAN, path=comb.slide(step))


class Act4(CombAct):
    """Something moves: this picture and the one before are no longer alike there, and the 3D comb leaves a mess."""

    act = "4"
    title = "4 \u00b7 When something moves"

    @staticmethod
    def build(lines, ripples, step):
        signal = moving_signal(lines, ripples, step)
        three = FrameComb(signal)
        panels = kp.pair_panels(signal, signal.rgb, three.rgb, "Picture sent", "A 3D comb")
        return SimpleNamespace(signal=signal, three=three, panels=panels, slow=(), fast=("left", "right"), also=())

    def construct(self):
        built = self.make()
        self.stage_of(built.panels, period=self.s.lines, clock=2.0 * self.s.lines)
        self.set_speed(self.fast)
        self.open()
        self.say("But pictures move. Here the patches of color slide across the stripes and back.")
        self.watch(**self.sliding)
        self.beat("moving")
        # "Even the slightest image motion will result in cross effects and blur": Watkinson, p.36.
        self.say("Where something has moved, this picture and the one before are not alike.")
        self.watch(**self.sliding)
        self.beat("not alike")
        self.say("There the 3D comb leaves a mess, and the mess follows the movement.")
        self.watch(**self.sliding)
        self.beat("a mess")
        self.close()


class Act5(CombAct):
    """A comb that chooses spot by spot: the picture before where nothing moved, neighboring lines where something did."""

    act = "5"
    title = "5 \u00b7 Spot by spot"
    CARD_WORDS = (
        "2D and 3D count directions: along the line, up and down, and back in time.",
        "Comparing lines and pictures needs every line on time. From tape, see Part 3.",
        "And none of it is needed if brightness and color never share a wire: Appendix B3.",
    )

    @staticmethod
    def build(lines, ripples, step):
        signal = moving_signal(lines, ripples, step)
        three, adaptive = FrameComb(signal), AdaptiveComb(signal)
        panels = {**kp.pair_panels(signal, three.rgb, adaptive.rgb, "A 3D comb", "Choosing spot by spot"),
                  **kp.map_panels(signal, adaptive)}
        return SimpleNamespace(signal=signal, three=three, adaptive=adaptive, panels=panels, slow=(),
                               fast=("left", "right"), also=("map",))

    def construct(self):
        built = self.make()
        stage = self.stage_of(built.panels, period=self.s.lines, clock=2.0 * self.s.lines, hidden=("map", "key"))
        self.set_speed(self.fast)
        self.open()
        # "Each pixel is then individually considered": Snell & Wilcox, Composite Decoder white paper, p.5.
        self.say("So a good comb chooses, spot by spot, which of these ways to trust.")
        self.watch(**self.sliding)
        self.beat("choosing")
        self.say("On the left, now, a map: which way it used at each spot.")
        self.watch(self.fade(stage.left, 0.0), self.fade(stage.map), self.fade(stage.key), **self.sliding)
        self.beat("the map")
        self.say("Where nothing has moved, it compares with the picture before.")
        self.watch(**self.sliding)
        self.beat("still")
        # "The switch between operating modes can be visible in an adaptive filter": Watkinson, p.40.
        self.say("Where something moved: neighboring lines. Failing those: the simple way.")
        self.watch(**self.sliding_back)                           # stripes just uncovered: new, and leaning
        self.beat("moved")
        self.say("It adapts to the picture. Engineers call it an adaptive comb.")
        self.watch(**self.sliding)
        self.beat("an adaptive comb")
        # The names: vhs-decode wiki and ld-analyse's documentation (reference index, decode_projects).
        self.card_in(overlay.TableCard("Four kinds of comb filter", ("It is called",), [
            ("Compare with the line before", "a line comb"),
            ("Lean on the line above or below", "a 2D comb"),
            ("Compare with the picture before", "a 3D comb"),
            ("Choose among them, spot by spot", "an adaptive comb"),
        ]))
        for words, name in zip(self.CARD_WORDS, ("the names", "on time", "two wires")):
            self.say(words)
            self.beat(name)
        self.card_out()
        self.close()


class Capstone(CombAct):
    """Act 5's map and picture with no captions: `frames` pictures of an adaptive comb at work on a moving picture."""

    act = "capstone"
    build = staticmethod(Act5.build)

    def construct(self):
        built = self.make()
        self.stage_of(built.panels, period=self.s.lines, clock=0.0, hidden=("left",))
        self.set_speed(self.fast)
        for picture in range(1, self.s.frames + 1):
            self.run(self.s.lines)
            self.beat(f"picture {picture} done")


ACTS: dict[str, type[CombAct]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4, "5": Act5}
ALL_ACTS = ("hook", "1", "2", "3", "4", "5")


# ---------------------------------------------------------------- rendering

def run_record(args: argparse.Namespace) -> dict:
    """What a timing file says about the run that made it."""
    return {"lines": args.lines, "hz": args.hz, "pace": args.pace, **{name: getattr(args, name) for name in SIZES}}


def render_act(act: str, args: argparse.Namespace, out: Path) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    settings = scene.Settings(out=out, stem=output_stem(args, act), hz=args.hz, pace=args.pace, record=run_record(args),
                              lines=args.lines, frames=args.frames, **{name: getattr(args, name) for name in SIZES})
    return production.render_act(ACTS[act], settings, args.quality, args.media_dir, args.stills_only)


def render_side_by_side(args: argparse.Namespace, out: Path, acts) -> list[str]:
    """Render acts `args.jobs` at a time, each in its own process and media folder. Returns the failures."""
    options = ["--lines", str(args.lines), "--hz", repr(args.hz), "--pace", repr(args.pace), "--frames", str(args.frames),
               *(part for name in SIZES for part in (f"--{name}", repr(getattr(args, name)))),
               "--quality", args.quality, "--out", str(out)]
    return production.render_side_by_side(__file__, acts, args.jobs, options, args.media_dir, args.stills_only)


def main(argv=None) -> int:
    args = parse_args(argv)
    out = Path(args.out)
    problem = production.writable(out)
    if problem:
        print(f"error: cannot write to the output folder {out}: {problem}", file=sys.stderr)
        return 1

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
        print(production.write_combined_beats(out, [output_stem(args, act) for act in acts], output_stem(args),
                                              run_record(args)))
    production.warn_of_layout_problems(record)      # the files are written all the same: say so, and say where to look
    if args.act == "all" and not args.stills_only:
        try:
            print(join(videos, out / f"{output_stem(args)}.mp4"))
        except (OSError, subprocess.CalledProcessError) as exc:
            print(f"error: could not join the acts into one video: {exc}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
