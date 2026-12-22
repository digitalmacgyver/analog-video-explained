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
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from manim import tempconfig  # noqa: E402

from avlib import layout, ntsc, overlay, production, qa, scene, style  # noqa: E402
from avlib.charts import AlignedTrace  # noqa: E402
from avlib.production import QUALITIES, join, layout_problems  # noqa: E402,F401
from avlib.raster import AS, FieldLoop, LineLoop, MiniRaster, ParkedDot, Switched  # noqa: E402
from avlib.scene import Change, reading_time  # noqa: E402,F401
from avlib.stage import ALL_PANELS, Stage  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/simple_cvbs_signals"
NAME = "crt_illustration"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "6", "capstone")
VIDEO_TITLE = "How a television draws a picture"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Part 1"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
MID_SWEEP = AS + 0.6          # how far through a line the dot is when a still is taken: well across, and lit


# ---------------------------------------------------------------- arguments

def _tau(text: str) -> float:
    message = f"poster must be a finite number, a clock value in line periods (got {text!r})"
    try:
        value = float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(message) from None
    if not math.isfinite(value):
        raise argparse.ArgumentTypeError(message)
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="crt_illustration.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--act", choices=ACT_CHOICES, default="all")
    parser.add_argument("--frames", type=production.count("frames"), default=2)
    parser.add_argument("--jobs", type=production.count("jobs"), default=1)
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

def round_to_two_figures(value: float) -> str:
    """15734 -> '16,000': a number as one would say it."""
    digits = math.floor(math.log10(abs(value))) - 1
    return f"{round(value, -digits):,.0f}" if digits >= 0 else f"{round(value, -digits):g}"


class ActScene(scene.ActScene):
    """An act of this chapter: the shared engine (`avlib.scene.ActScene`) on chapter 1's stage."""

    def make_stage(self, model, panels=ALL_PANELS, t_start: float = 0.0, clock: float | None = None,
                   **options) -> Stage:
        """Build the stage, with the clock at `clock` (default: t_start, a dark screen)."""
        return self.use_stage(Stage(model, hz=self.s.hz, panels=panels, t_start=t_start, clock=clock, **options))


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

def run_record(args: argparse.Namespace) -> dict:
    """What a timing file says about the run that made it."""
    return {"lines": args.lines, "hz": args.hz, "pace": args.pace}


def render_act(act: str, args: argparse.Namespace, out: Path) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    settings = scene.Settings(out=out, stem=output_stem(args, act), hz=args.hz, pace=args.pace, record=run_record(args),
                              lines=args.lines, frames=args.frames)
    return production.render_act(ACTS[act], settings, args.quality, args.media_dir, args.stills_only)


def render_side_by_side(args: argparse.Namespace, out: Path, acts) -> list[str]:
    """Render acts `args.jobs` at a time, each in its own process and media folder. Returns the failures."""
    options = ["--lines", str(args.lines), "--hz", repr(args.hz), "--pace", repr(args.pace), "--frames", str(args.frames),
               "--quality", args.quality, "--out", str(out)]
    return production.render_side_by_side(__file__, acts, args.jobs, options, args.media_dir, args.stills_only)


def write_combined_beats(args: argparse.Namespace, out: Path, acts) -> Path:
    """One timing file for the whole video: each act's captions and beats, on the joined video's clock."""
    return production.write_combined_beats(out, [output_stem(args, act) for act in acts], output_stem(args), run_record(args))


def write_poster(args: argparse.Namespace, out: Path) -> Path:
    width, height, _ = QUALITIES[args.quality]
    with tempconfig({"pixel_width": width, "pixel_height": height, "media_dir": str(args.media_dir)}):
        stage = Stage(MiniRaster(args.lines), hz=args.hz)
        stage.seek(args.poster)
        return qa.render_still(stage.mobjects(), out / f"{output_stem(args)}_poster_tau{args.poster:g}.png",
                               pixel_height=height, pixel_width=width)


_writable = production.writable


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
    production.warn_of_layout_problems(record)      # the files are written all the same: say so, and say where to look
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
