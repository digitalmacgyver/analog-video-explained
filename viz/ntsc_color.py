#!/usr/bin/env python3
"""Color on one wire: how a color picture rides on the black-and-white signal, and why it is hard to get back out (Manim).

Appendix B of the series. Parts 1 to 3 sent one number down the wire at each
moment: how bright. Color television kept that signal exactly as it was and
added a small fast ripple on top of it. How big the ripple is says how
strong the color is; when its crests come, measured against the short burst
of ripple that starts every line, says which color. The acts show that on
part 1's miniature line, then hand the signal to a television that has to
pull the two apart again, and show the two ways the simple method goes
wrong: color that was never sent on fine detail, and dots where two colors
meet. The ripple is drawn far fatter than the real one so it can be seen.
Nothing stops moving while it is on screen: captions change over it.

USAGE
    ./venv/bin/python viz/ntsc_color.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture (the opening and
                     act 4). Odd, from 5 to 63. Default 9.
    --hz F           Lines drawn per second of video. Any number greater than
                     zero, fractions allowed. Default 0.5 (a line every two seconds).
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --ripples F      Ripples to a line. A whole number and a half, from 34.5 to 60.5,
                     so that the ripple turns over from one line to the next as the
                     real one does. Default 36.5 (the real signal has 227.5).
    --slip F         Act 5: how far the ripple slips late and early, in cycles.
                     More than 0, at most 0.25. Default 0.1.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     act 4's stage running with no captions, for looping.
    --frames K       Pictures to show in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/ntsc_color
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/ntsc_color[_PART][_linesN][_hzF][_paceF][_ripplesF][_slipF][_QUALITY].mp4
                                            PART is hook, act1 ... act5 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/ntsc_color.py                              # the whole video, 1080p60
    ./venv/bin/python viz/ntsc_color.py --quality draft              # a quick look
    ./venv/bin/python viz/ntsc_color.py --act 4 --stills-only --quality medium
                                                                     # one act's stills, in seconds
    ./venv/bin/python viz/ntsc_color.py --act 5 --slip 0.2 --quality medium   # a bigger timing error
    ./venv/bin/python viz/ntsc_color.py --act capstone --frames 4

Design, storyboard and sources: viz/ntsc_color_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from avlib import color, overlay, production, scene  # noqa: E402
from avlib import color_panels as cp  # noqa: E402
from avlib.color import BARS, FLAT, STRENGTH, WHEEL, ColorSignal, SimpleSeparator  # noqa: E402
from avlib.production import QUALITIES, join  # noqa: E402
from avlib.raster import AE, AS, phase_of_x  # noqa: E402
from avlib.scene import reading_time  # noqa: E402,F401

DEFAULT_OUT = "/wintmp/analog_video/blog/ntsc_color"
NAME = "ntsc_color"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "capstone")
VIDEO_TITLE = "Color on one wire"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Appendix B"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see the ripple being written
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
SIZES = {"ripples": color.CYCLES, "slip": 0.1}       # how big each thing is unless told otherwise
AFTERGLOW = 0.5               # of a point's glow is left when the dot returns: a whole picture stays in view
REAL_RIPPLES = "227\u00bd"    # to a line in the real signal: SMPTE 170M-2004, p.8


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
    parser = argparse.ArgumentParser(prog="ntsc_color.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--ripples", type=ripples, default=SIZES["ripples"])
    parser.add_argument("--slip", type=production.between("slip", 0.0, 0.25), default=SIZES["slip"])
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


# ------------------------------------------------------------------- stages

class ActScene(scene.ActScene):
    """An act of this video: the shared engine (`avlib.scene.ActScene`) round one `ColorSignal`."""

    NEAR_END = 0.93               # how far through a sweep of a plot a still is taken, so that most of the line is drawn
    NOTICE = 0.6                  # seconds between the words that announce a change arriving and the change, at the least

    def stage_of(self, panels: dict, period: float, clock: float = 0.0, hidden=()) -> scene.PanelStage:
        return self.use_stage(scene.PanelStage(panels, period=period, clock=clock, hidden=hidden))

    @property
    def clock(self) -> float:
        return self.stage.clock.get_value()

    def line_stage(self, picture, below: str, names=True, hidden=()) -> scene.PanelStage:
        """Put one line of `picture` on stage: its signal, the row a color television paints, and one panel below.

        The clock starts so that the plot begins a sweep as the act's first caption arrives.
        """
        self.signal = ColorSignal.line(picture, self.s.ripples)
        return self.stage_of(cp.line_stage(self.signal, below, names), period=1.0, clock=2.0 - self.lead_in, hidden=hidden)

    def separation_stage(self, clock: float, hidden=()) -> scene.PanelStage:
        """Put the picture that defeats a simple television on stage, with what such a television makes of it."""
        lines, cycles = self.s.lines, self.s.ripples
        self.signal = ColorSignal.raster(lines, color.detail(cycles), cycles, afterglow=AFTERGLOW)
        self.apart = SimpleSeparator(self.signal)
        return self.stage_of(cp.separation_stage(self.signal, self.apart), period=lines, clock=clock, hidden=hidden)

    def sweep(self, *changes, until: float | None = None, ok=None) -> float:
        """Let the caption be read, then run on until the plot's sweep is nearly across (and at least as far as `until`)."""
        return self.watch(*changes, phase=self.NEAR_END, every=1.0, until=until, ok=ok)

    def full_line(self, tau: float) -> bool:
        """True if the line that `tau` is in paints a whole row (not vertical sync, nor one of the two half lines)."""
        scan, line = self.signal.scan, math.floor(tau)
        return all(bool(scan.beam_on(line + phase)) for phase in (AS + 0.01, 0.5, AE - 0.01))


class Capstone(ActScene):
    """Act 4's stage with no captions: `frames` pictures of a signal being taken apart the simple way."""

    act = "capstone"

    def construct(self):
        self.separation_stage(clock=0.0, hidden=("big",))
        for picture in range(1, self.s.frames + 1):
            self.run(self.s.lines)
            self.beat(f"picture {picture} done")


class Hook(ActScene):
    """Color bars being painted by part 1's dot, in black and white; then the color comes in, on the same one wire.

    The screen runs slowly enough for the dot to be seen at work (at full speed a steady picture is a still
    picture, and nothing on screen would move), and fast enough that the dot's trips back to the top, a line and
    a bit with nothing lit, are over before they can be taken for a pause.
    """

    act = "hook"
    SPEED = 8.0                   # lines a second, unless --hz asks for more
    GLOW = 0.8                    # of a row's light is left when the dot comes round again: a steady picture, gently swept
    EASE = 1.4                    # seconds for the color to come in
    DOT_AT = 0.6                  # stills are taken with the dot this far through a line, and lit
    WHERE = "A color picture travels on the same one wire. Where does the color fit?"

    def construct(self):
        speed = max(self.s.hz, self.SPEED)
        self.signal = signal = ColorSignal.raster(self.s.lines, BARS, self.s.ripples, afterglow=self.GLOW)
        signal.fade_in(math.inf, 1.0)                           # no color until it is announced
        self.stage_of(cp.hook_stage(signal, VIDEO_TITLE, VIDEO_SUBTITLE), period=signal.scan.period, clock=1.0)
        self.set_speed(speed)
        lit = lambda tau: bool(signal.scan.beam_on(tau))        # noqa: E731
        self.open()
        self.say("Parts 1 to 3 sent one number down the wire at each moment: how bright.")
        self.watch(phase=self.DOT_AT, every=1.0, ok=lit)
        self.beat("how bright")
        self.color_at = at = self.moment_after(self.NOTICE)
        self.color_in = at + self.EASE * speed
        signal.fade_in(at, self.EASE * speed)
        self.say(self.WHERE)
        # On until every row has been painted again since the color was all there.
        self.watch(phase=self.DOT_AT, every=1.0, ok=lit, until=self.color_in + signal.scan.period)
        self.beat("color on the same wire")
        self.say("It rides on top, as a fast ripple. And its timing says which color.")
        self.watch(phase=self.DOT_AT, every=1.0, ok=lit)
        self.beat("a ripple")
        self.close()


class Act1(ActScene):
    """The brightness signal of part 1, left as it was; the ripple added on top; what each kind of television makes of it."""

    act = "1"
    title = "1 \u00b7 A ripple on top"
    ADDED = "That signal was left as it was. Color was added as a small fast ripple on top."
    COMING_IN = 1.2               # seconds for the color to come in, at the least; never less than two lines

    def construct(self):
        stage = self.line_stage(BARS, "mono", hidden=("names",))
        signal = self.signal
        signal.fade_in(math.inf, 1.0)                           # no color until it is announced
        self.open()
        self.say("One line of a picture of bars. The signal says how bright.")
        self.sweep()
        self.beat("brightness")
        over = max(2.0, self.COMING_IN * self.speed)
        self.color_at = at = self.line_after(self.NOTICE)
        signal.fade_in(at, over)
        self.say(self.ADDED)
        self.run_to(at)
        self.sweep(self.fade(stage.names), until=at + over + 1.0)       # a whole line painted since the color was all there
        self.beat("a ripple on top")
        # Color "is added in such a way that it is ignored by a black-and-white receiver": Pritchard, "U.S. color
        # television fundamentals: a review", RCA Engineer (1977), p.73.
        self.say("A black-and-white set ignores the ripple, so the old sets went on working.")
        self.sweep()
        self.beat("old sets still work")
        self.say(f"The real ripple is far finer: {REAL_RIPPLES} to a line. This one is drawn fat, to be seen.")
        self.sweep()
        self.beat("drawn fat")
        self.close()


class Act2(ActScene):
    """How big the ripple is says how strong the color is: one color growing from gray, at one brightness."""

    act = "2"
    title = "2 \u00b7 How big"

    def construct(self):
        self.line_stage(STRENGTH, "mono", names=False)
        self.open()
        self.say("How big the ripple is says how strong the color is.")
        self.sweep()
        self.beat("how big")
        self.say("No ripple is gray. A small ripple is a pale color, a big one a strong color.")
        self.sweep()
        self.beat("pale to strong")
        self.say("The brightness underneath has not changed: the black-and-white row is flat.")
        self.sweep()
        self.beat("brightness unchanged")
        self.close()


class Act3(ActScene):
    """When the crests come says which color: the burst, the television's own ripple, and a ripple that arrives later and later."""

    act = "3"
    title = "3 \u00b7 When"
    BARS_AGAIN = "The color bars again: each bar's ripple has its own size and its own timing."
    LOOK = 0.6                    # ripples of room each side of the burst inside the frame that points it out

    def construct(self):
        stage = self.line_stage(WHEEL, "closeup", names=BARS, hidden=("names", "closeup"))
        signal, plot = self.signal, stage.plot
        start, end = signal.burst_span(0.0)
        plot.look_at(start - self.LOOK / signal.cycles, end + self.LOOK / signal.cycles)
        self.open()
        self.say("Which color? That is in the ripple's timing: when its crests come.")
        self.sweep()
        self.beat("which color")
        # "It is necessary to send a reference subcarrier separately. This is the purpose of the burst": Watkinson,
        # The Engineer's Guide to Decoding and Encoding, p.10.
        self.say("Timing against what? Every line begins with a short burst of bare ripple.")
        self.sweep(scene.Change(plot.look, plot.show_look, 0.6))
        self.beat("the burst")
        self.say("The television keeps a ripple of its own going, in step with that burst.")
        self.sweep(self.fade(stage.closeup))
        self.beat("its own ripple")
        self.say("Up close: across this line, the arriving ripple comes later and later.")
        self.sweep(scene.Change(plot.look, lambda a: plot.show_look(1.0 - a), 0.6))
        self.beat("later and later")
        self.say("Where its crest falls says which color.")
        self.watch(phase=float(phase_of_x(0.45)), every=1.0)
        self.beat("where the crest falls")
        self.bars_at = at = self.line_after(self.NOTICE)
        signal.show(at, BARS)
        self.say(self.BARS_AGAIN)
        self.run_to(at)
        self.watch(self.fade(stage.names), phase=float(phase_of_x(5.5 / 7)), every=1.0, until=at + 1.0)    # the dot is on red
        self.beat("the bars again")
        self.close()


class Act4(ActScene):
    """One signal, and a television that must pull it apart: the simple way, its two failures, and the ways out."""

    act = "4"
    title = "4 \u00b7 Getting it back out"
    PICTURES = 5.0                # pictures a second when it is run fast (and never less than four times --hz)
    SPEEDING_UP = 2.5             # seconds, before the pace stretches it

    def construct(self):
        lines = self.s.lines
        first = lines // 2 + 2                                  # the second field's first whole line
        stage = self.separation_stage(clock=2 * lines + first - self.lead_in, hidden=("painted", "bright", "part", "big"))
        full = self.full_line
        self.open()
        self.say("A new picture: fine stripes, and green against magenta.")
        self.sweep(ok=full)
        self.beat("the picture sent")
        # "Ideal separation is impossible and there is always some crosstalk": Watkinson, p.34.
        self.say("The television is handed one signal. It must pull brightness and color apart.")
        self.sweep(ok=full)
        self.beat("one signal")
        self.say("The simple way: what changes slowly is brightness, and the fast ripple is color.")
        self.sweep(self.fade(stage.bright), self.fade(stage.part), ok=full)
        self.beat("the simple way")
        self.say("But fine stripes are fast too. They are taken for color that was never sent.")
        self.sweep(self.fade(stage.painted), ok=full)
        self.beat("false color")
        # "The dots are quite apparent at color-bar transitions": Ennes, Television Broadcasting, p.167.
        self.say("Where two colors meet, some ripple is left behind in the brightness: dots.")
        self.sweep(ok=full)
        self.beat("dots")
        fast = max(4.0 * self.s.hz, self.PICTURES * lines)
        self.say("Run it faster: the false color shimmers, and the dots flicker.")
        self.linger(0.8, *(self.fade(panel, 0.0) for panel in (stage.wire, stage.bright, stage.part)))
        self.linger(0.8, self.fade(stage.big))
        self.drive(self.SPEEDING_UP * self.pace, self.s.hz, fast)
        self.watch()
        self.linger(2.0)
        self.beat("at speed")
        # A simple filter and its soft picture, Watkinson p.35; line combs, p.38; brightness and color on separate
        # wires, Tektronix, NTSC Video Measurements, p.40.
        self.card_in(overlay.TableCard("Three ways of dealing with it", ("It is called",), [
            ("Smooth away everything fast", "a simple filter"),
            ("Compare each line with the next", "a comb filter"),
            ("Never mix the two: two wires", "S-Video"),
        ]))
        self.say("Smooth away everything fast, and the fine detail goes with the false color.")
        self.beat("a simple filter")
        self.say("Compare each line with its neighbor: a comb filter. That is Appendix C.")
        self.beat("a comb filter")
        self.say("Or never mix the two at all, and use two wires. That is S-Video: Appendix D.")
        self.beat("two wires")
        self.card_out()
        self.close()


class Act5(ActScene):
    """Color is told by timing, so a timing error is a color error: the ripple slips late and early, and the color goes with it."""

    act = "5"
    title = "5 \u00b7 Timing is color"
    SWING = 8.0                   # lines for the slip to go late, early and back, at the least
    QUARTER = 0.65                # of the time its words take to read: how long the ripple takes to slip to its latest
    MID_LINE = 0.6                # where in a line the dot is when the stills of the slip at its worst are taken
    SHARES = {0.05: "a twentieth", 0.1: "a tenth", 0.125: "an eighth", 0.2: "a fifth", 0.25: "a quarter"}

    @classmethod
    def slip_words(cls, slip: float) -> str:
        share = cls.SHARES.get(round(slip, 6), f"{slip:g}")
        return f"Here the ripple arrives {share} of a cycle late, then as far early."

    def construct(self):
        self.line_stage(FLAT, "closeup", names=False)
        signal = self.signal
        self.open()
        self.say("One last thing. Color is told by timing, so a timing error is a color error.")
        self.sweep()
        self.beat("timing is the message")
        self.slip_caption = words = self.slip_words(self.s.slip)
        # The slip is slow enough for its words to be read as it happens. It is at its latest, and at its earliest,
        # with the dot in mid-line, so that the stills taken then show the row being painted in the wrong color.
        least = max(self.SWING / 4, self.QUARTER * (reading_time(words, self.pace) + 1.0) * self.speed)
        quarter = math.ceil(least - self.MID_LINE) + self.MID_LINE
        self.slip_at = at = self.line_after(self.NOTICE)
        signal.slip(at, self.s.slip, 4 * quarter)
        self.say(words)
        self.run_to(at + quarter)
        self.beat("late")
        self.say("Nothing else about the signal changes. Only the color does.")
        self.watch()
        self.beat("only the color")
        # "A signal time-base accuracy of a few nanoseconds": Ennes, Television Broadcasting, p.150.
        self.say("In the real signal, a few billionths of a second is enough to change a color.")
        self.run_on((at + 3 * quarter) % (4 * quarter), every=4 * quarter)     # the next time it is at its earliest
        self.beat("early")
        self.sweep()
        self.beat("a few billionths")
        # "The stability required of the color subcarrier is orders of magnitude greater than an electromechanical
        # servo can deliver": Ampex, Videotape Recording (1986), p.78.
        self.say("No tape machine holds its timing that steady. Color on tape took more tricks.")
        self.sweep()
        self.beat("tape")
        self.say("Brightness, and a ripple whose size and timing are the color: all on one wire.")
        self.sweep()
        self.beat("timing is color")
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
