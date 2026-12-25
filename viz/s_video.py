#!/usr/bin/env python3
"""S-Video: brightness and color kept on two wires, so that a television never has to guess them apart (Manim).

Appendix B3 of the series. A color picture starts out as two signals: how
bright, and a ripple that says which color. To travel on one wire the two are
added together, and the television at the far end has to guess them apart
again; appendix B1 showed the two ways its simple guess goes wrong. The acts
show the adding itself, the guess beside what was sent, and then the other
way: a cable with a wire for each, the plug it ends in, and the same picture
painted both ways side by side. They end with what two wires cannot do: undo
an adding that has already been done. The ripple is drawn far fatter than the
real one so it can be seen. Nothing stops moving while it is on screen:
captions change over it.

USAGE
    ./venv/bin/python viz/s_video.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 5 to 63.
                     Default 9.
    --hz F           Lines drawn per second of video in the acts with plots (1 to 4).
                     Any number greater than zero, fractions allowed. Default 0.5 (a
                     line every two seconds). No screen is ever run at more than two
                     pictures a second, whatever is asked for: faster than that, a
                     picture being repainted in a different color would flash.
    --pace F         How long each sentence and idea stays up, as a multiple of bare
                     reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --ripples F      Ripples to a line. A whole number and a half, from 34.5 to 60.5,
                     so that the ripple turns over from one line to the next as the
                     real one does. Default 36.5 (the real signal has 227.5).
    --picture F      Act 5 and the capstone: seconds the two large screens take to
                     paint one picture. 0.5 or more, at most 60. Default 4. (They are
                     never slower than --hz lines a second.)
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     act 5's two screens running with no captions, for looping.
    --frames K       Pictures to show in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/s_video
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/s_video[_PART][_linesN][_hzF][_paceF][_ripplesF][_pictureF][_QUALITY].mp4
                                            PART is hook, act1 ... act5 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/s_video.py                                 # the whole video, 1080p60
    ./venv/bin/python viz/s_video.py --quality draft                 # a quick look
    ./venv/bin/python viz/s_video.py --act 3 --stills-only --quality medium
                                                                     # one act's stills, in seconds
    ./venv/bin/python viz/s_video.py --act 5 --picture 8 --quality medium     # the two screens, more slowly
    ./venv/bin/python viz/s_video.py --act capstone --frames 4

Design, storyboard and sources: viz/s_video_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from avlib import color, color_scene, production, scene, svideo  # noqa: E402
from avlib import svideo_panels as sp  # noqa: E402
from avlib.color import ColorSignal, SimpleSeparator, TwoWires  # noqa: E402
from avlib.color_scene import AFTERGLOW  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.scene import reading_time  # noqa: E402,F401
from avlib.svideo import Feed, Mix, Pair, Rewired  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/s_video"
NAME = "s_video"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "capstone")
VIDEO_TITLE = "Color and brightness: S-Video"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Appendix B3"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see each signal being written
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"ripples": color.CYCLES, "picture": 4.0}    # how big each thing is unless told otherwise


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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="s_video.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--ripples", type=ripples, default=SIZES["ripples"])
    parser.add_argument("--picture", type=production.between("picture", 0.5, 60.0, low_ok=True), default=SIZES["picture"])
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=production.count("frames"), default=2)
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
    lines = "" if args.lines == 9 else f"_lines{args.lines}"
    hz = "" if args.hz == DEFAULT_HZ else f"_hz{args.hz:g}"
    pace = "" if args.pace == DEFAULT_PACE else f"_pace{args.pace:g}"
    sizes = "".join(f"_{name}{getattr(args, name):g}" for name, usual in SIZES.items() if getattr(args, name) != usual)
    quality = "" if args.quality == "high" else f"_{args.quality}"
    return f"{NAME}{part}{lines}{hz}{pace}{sizes}{quality}"


# ------------------------------------------------------------------- scenes

class ActScene(color_scene.ActScene):
    """An act of this video: appendix B1's engine round one picture, with this video's two stages on it.

    `wires` is the stage of acts 1 to 4 (the picture sent and painted, and
    three lanes of signal); `pair` is act 5's (one picture on two large
    screens). No stage is run at more than `svideo_panels.FASTEST` pictures a
    second, whatever `--hz` asks for.
    """

    DOT_AT = 0.6                  # stills of a screen running fast are taken with the dot this far through a line, and lit

    def calm(self, lines_per_second: float) -> float:
        """The speed to run at: the one asked for, unless a picture repainted that often would flash."""
        return min(float(lines_per_second), sp.FASTEST * self.s.lines)

    def picture(self, afterglow: float = AFTERGLOW) -> ColorSignal:
        """The picture every act of this video is about: fine stripes, and green against magenta (appendix B1's)."""
        lines, cycles = self.s.lines, self.s.ripples
        self.signal = ColorSignal.raster(lines, color.detail(cycles), cycles, afterglow=afterglow)
        return self.signal

    def lit(self, tau: float) -> bool:
        return bool(self.signal.scan.beam_on(tau))

    def wires(self, hidden, joined: bool = True, two_wires: bool = False, first: int | None = None,
              **names) -> scene.PanelStage:
        """Put the wires stage on, the television fed by one wire (the simple way) or by two.

        The clock starts so that the plots begin a sweep of a whole line as
        the act's first caption arrives, with every row of the screens
        already painted. `first` is which line of the picture that is: unless
        told, the second field's first whole line.
        """
        lines, signal = self.s.lines, self.picture()
        self.pair_of_signals = Pair(signal)
        self.mix = Mix(self.pair_of_signals, joined=joined)
        self.feed = Feed(TwoWires(signal) if two_wires else SimpleSeparator(signal), "two" if two_wires else "one")
        self.speed = self.calm(self.s.hz)
        first = lines // 2 + 2 if first is None else first
        stage = self.stage_of(sp.wires_stage(signal, self.feed, self.mix, **names), period=lines,
                              clock=2 * lines + first - self.lead_in, hidden=hidden)
        self.set_speed(self.calm(self.s.hz))
        return stage

    def pair(self, hidden=("late",)) -> scene.PanelStage:
        """Put the two large screens on: one wire and the simple way on the left, whatever `self.feed` hands over on the right."""
        lines, signal = self.s.lines, self.picture()
        self.simple = SimpleSeparator(signal)
        self.feed = Feed(TwoWires(signal), "two")
        stage = self.stage_of(sp.pair_stage(signal, self.simple, self.feed), period=lines, clock=2.0 * lines, hidden=hidden)
        self.set_speed(self.calm(max(self.s.hz, lines / self.s.picture)))
        return stage

    def whole_lines(self, earliest: float, run: int = 1) -> float:
        """The first line at or after `earliest` to begin `run` lines in a row that each paint a whole row.

        A picture with no run that long gives the start of the longest it has.
        """
        first = math.ceil(earliest - 1e-9)
        for want in range(run, 0, -1):
            for at in range(first, first + self.s.lines):
                if all(self.full_line(at + n) for n in range(want)):
                    return float(at)
        raise ValueError("no line of this picture paints a whole row")

    def hold_until(self, at: float) -> None:
        """Keep the caption that is up until its successor would arrive just in time to announce a change at `at`."""
        due = at - (scene.CAPTION_OUT + scene.CAPTION_IN + self.NOTICE) * self.speed
        if due > self.clock:
            self.run_to(due)

    def look(self, until: float | None = None, *changes) -> float:
        """Let the caption be read over the screens, then run on until the dot is lit and part of the way along a line."""
        return self.watch(*changes, phase=self.DOT_AT, every=1.0, ok=self.lit, until=until)


class Capstone(ActScene):
    """Act 5's stage with no captions: `frames` pictures painted side by side, from one wire and from two."""

    act = "capstone"

    def construct(self):
        self.pair()
        for picture in range(1, self.s.frames + 1):
            self.run(self.s.lines)
            self.beat(f"picture {picture} done")


class Hook(ActScene):
    """What appendix B1 showed: a television painting color that was never sent. Then the same picture, down the other cable.

    The screen runs slowly enough for the dot to be seen at work (at full
    speed a steady picture is a still picture, and nothing on screen would
    move), and fast enough that the dot's trips back to the top, a line and a
    bit with nothing lit, are over before they can be taken for a pause.
    """

    act = "hook"
    SPEED = 8.0                   # lines a second, unless --hz asks for more
    GLOW = 0.8                    # of a row's light is left when the dot comes round again: a steady picture, gently swept
    GONE = "The same picture, down a different cable. The false color has gone."

    def construct(self):
        signal = self.picture(afterglow=self.GLOW)
        self.feed = feed = Feed(SimpleSeparator(signal), "one")
        self.stage_of(sp.hook_stage(signal, feed, VIDEO_TITLE, VIDEO_SUBTITLE), period=signal.scan.period, clock=1.0)
        self.set_speed(self.calm(max(self.s.hz, self.SPEED)))
        self.open()
        self.say("Appendix B1 showed this: a television painting color that was never sent.")
        self.look()
        self.beat("false color")
        self.change_at = at = self.moment_after(self.NOTICE)
        feed.change(at, TwoWires(signal), "two")
        self.say(self.GONE)
        self.look(until=at + signal.scan.period)                # on until every row has been painted again since
        self.beat("a different cable")
        self.say("The cable is S-Video. It keeps brightness and color on two wires, not one.")
        self.look()
        self.beat("two wires not one")
        self.close()


class Act1(ActScene):
    """The two signals a color picture starts out as, each in a lane of its own; then the two sliding together into their sum."""

    act = "1"
    title = "1 \u00b7 Added together"
    ADDED = "To travel on one wire, the two are added together."
    SLIDE = 3.0                   # seconds the two take to slide together, at the least; never less than two lines
    ARRIVING = (0.35, 0.75)       # of the way through the slide: when the middle lane's frame starts and ends coming in

    def construct(self):
        # The plots begin on the picture's last line: at the default settings that brings the third caption up just
        # as a run of whole lines is about to begin, so nothing has to be held for the slide.
        stage = self.wires(hidden=("painted", "taken_bright", "taken_col", "plug", "one", "col"), joined=False,
                           first=self.s.lines - 1)
        mix, full = self.mix, self.full_line
        self.open()
        self.say("A color picture starts out as two signals. One says how bright.")
        self.sweep(ok=full)
        self.beat("how bright")
        self.say("The other is the color: a ripple, with a short burst to time it by.")
        self.sweep(self.fade(stage.col), ok=full)
        self.beat("the color")
        # The slide is over whole lines, and so is the line written after it, wherever the picture has that many in
        # a row: two signals sliding together across a line of vertical sync would be no picture of anything.
        over = max(2.0, self.SLIDE * self.speed)
        at = self.whole_lines(self.moment_after(self.NOTICE), math.ceil(over) + 1)
        self.hold_until(at)
        mix.join(at, over)
        self.say(self.ADDED)
        start, end = self.ARRIVING                              # the lane is all there before the two have landed in it
        self.run_to(at + start * over)
        arriving = self.fade(stage.one, seconds=(end - start) * over / self.speed)
        self.sweep(arriving, until=mix.done, ok=full)           # most of a line written since the two became one
        self.beat("added together")
        # "The same as the modulated chrominance signal of the composite video signal": IEC 60933-5:1992, abstract.
        self.say("That sum is the signal of parts 1 to 3 and Appendix B1: composite video.")
        self.sweep(ok=full)
        self.beat("composite video")
        self.close()


class Act2(ActScene):
    """The far end has only the sum, and guesses: what it takes as brightness and as color, each over a thin line of what was sent."""

    act = "2"
    title = "2 \u00b7 Guessed apart"

    def construct(self):
        stage = self.wires(hidden=("painted", "taken_bright", "taken_col", "plug"))
        full = self.full_line
        self.open()
        self.say("The far end is handed only the sum. The two it was made from are gone.")
        self.sweep(self.fade(stage.bright, 0.0), self.fade(stage.col, 0.0), ok=full)
        self.beat("only the sum")
        self.say("The television must guess them apart: slow changes as brightness, fast as color.")
        self.sweep(self.fade(stage.taken_bright), self.fade(stage.taken_col), ok=full)
        self.beat("guessed apart")
        self.say("Fine stripes are fast too. They are taken as color: false color.")
        self.sweep(self.fade(stage.painted), ok=full)
        self.beat("false color")
        # "The dots are quite apparent at color-bar transitions": Ennes, Television Broadcasting, p.167.
        self.say("And where two colors meet, ripple is left in the brightness: dots.")
        self.sweep(ok=full)
        self.beat("dots")
        self.close()


class Act3(ActScene):
    """The adding was only ever for the one wire. A cable has room for two: the sum goes, and so does the guessing."""

    act = "3"
    title = "3 \u00b7 Two wires"
    NEVER = "A cable between two boxes has room for two wires. So never add them."
    GOING = 0.6                   # seconds the sum and the guesses take to go, ending as the cable changes

    def construct(self):
        stage = self.wires(hidden=("bright", "col", "plug"), top=sp.WIRE_1, low=sp.WIRE_2)
        signal, feed, full = self.signal, self.feed, self.full_line
        self.open()
        self.say("The two were only added to fit on one wire, or one channel on the air.")
        self.sweep(ok=full)
        self.beat("only for the one wire")
        self.change_at = at = self.whole_lines(self.moment_after(self.NOTICE))
        feed.change(at, TwoWires(signal), "two")
        self.say(self.NEVER)
        # The sum and the guesses go as the change arrives, and the two wires come in its place: no empty stage between.
        going = [self.fade(panel, 0.0, self.GOING) for panel in (stage.one, stage.taken_bright, stage.taken_col)]
        self.run_to(max(self.clock, at - self.GOING * self.speed))
        self.run_to(at, *going)
        self.sweep(self.fade(stage.bright), self.fade(stage.col), ok=full)
        self.beat("two wires")
        # "Y: luminance + blanking + sync", and the color signal with its burst: IEC 60933-5:1992, abstract; Sony
        # PVM-14L4 operating instructions (2001), p.25.
        self.say("One carries brightness and the sync pulses. The other, the color and its burst.")
        self.sweep(ok=full)
        self.beat("a wire each")
        # "Eliminating the interference between the two signals, which tends to occur in a composite video signal":
        # Sony PVM-14L4 operating instructions (2001), p.5.
        self.say("The television has nothing to pull apart: no guess, no false color, no dots.")
        self.sweep(until=at + self.s.lines, ok=full)            # on until every row has been painted from two wires
        self.beat("nothing to pull apart")
        self.close()


class Act4(ActScene):
    """The plug the cable ends in, between the two signals it carries: four pins, the letters on equipment, the two sizes."""

    act = "4"
    title = "4 \u00b7 The plug"
    SIZES = (f"Brightness spans one volt, sync pulse to white. The color's burst is "
             f"{svideo.BURST_VOLTS:.3f} volt.")

    def construct(self):
        stage = self.wires(hidden=("taken_bright", "taken_col", "one", "plug"), two_wires=True, top=sp.WIRE_1, low=sp.WIRE_2)
        full = self.full_line
        self.open()
        # Four pins, a signal and its ground for each: Sony PVM-14L4 operating instructions (2001), p.25.
        self.say("The plug has four pins: each signal has one, and one more for its return.")
        self.sweep(self.fade(stage.plug), ok=full)
        self.beat("four pins")
        self.say("On equipment the two are lettered Y, for brightness, and C, for color.")
        self.sweep(ok=full)
        self.beat("y and c")
        # "1 Vp-p, sync negative, 75 ohms" and "286 mVp-p (NTSC)": the same manual, p.25.
        self.say(self.SIZES)
        self.sweep(ok=full)
        self.beat("the sizes")
        self.say("Color is still a ripple timed against its burst. Timing matters as much as ever.")
        self.sweep(ok=full)
        self.beat("still a ripple")
        self.close()


class Act5(ActScene):
    """One picture, two cables, side by side; then what two wires cannot do, and where they earn their keep."""

    act = "5"
    title = "5 \u00b7 Side by side"
    FIRST = "Now feed the right-hand set a picture that was on one wire first."
    PAYS = "It pays where the two are already apart: a video recorder's tape. See Appendix D."

    def renamed(self, at: float, old, new, whole_picture: bool = True) -> None:
        """Run on through a change of the right-hand screen's feed at `at`, its name changing with it."""
        self.run_to(at, self.fade(old, 0.0, 0.4))
        self.look(at + self.s.lines if whole_picture else None, self.fade(new, seconds=0.5))

    def construct(self):
        stage = self.pair()
        signal, feed = self.signal, self.feed
        self.open()
        self.say("The same picture, sent both ways. Left: one wire, and the simple guess.")
        self.look()
        self.beat("one wire")
        self.say("Right: two wires. No false color, no dots, and the fine stripes stay fine.")
        self.look()
        self.beat("two wires")
        self.late_at = at = self.moment_after(self.NOTICE)
        feed.change(at, Rewired(self.simple), "late")
        self.say(self.FIRST)
        self.renamed(at, stage.two, stage.late)                 # on until every row has been painted from it
        self.beat("one wire first")
        # A recorder that separates, records and mixes again, "repeated separation and mixing": US patent 4,922,331.
        self.say("The damage is already in it. Two wires cannot undo an adding already done.")
        self.look()
        self.beat("cannot undo")
        self.back_at = at = self.moment_after(self.NOTICE)
        feed.change(at, TwoWires(signal), "two")
        # The recorder keeps the two apart on its tape: Ampex, Videotape Recording (1986), p.90; JVC HR-S3800U instructions.
        self.say(self.PAYS)
        self.renamed(at, stage.late, stage.two)
        self.beat("where it pays")
        self.say("Brightness on one wire, color on another, and nothing to guess: S-Video.")
        self.look()
        self.beat("s video")
        self.close()


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4, "5": Act5}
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
