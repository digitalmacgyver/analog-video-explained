#!/usr/bin/env python3
"""Why videotape wobbles: helical scan and time base errors, a staged explainer animation (Manim).

Part 2 of the series. A toy video recorder (two heads on a spinning drum, a
9-line picture, half a line read off the tape each second) is built up one
idea at a time: why the head has to spin, the slanted stripes it leaves, one
stripe to a field, staying on the stripe, and how any change in a speed or a
length turns into a line that arrives early or late. It ends back at the
television of part 1, which paints a late line in the wrong place. The
faults are made far bigger than real ones so they can be seen. Nothing stops
moving while it is on screen: captions change over it.

USAGE
    ./venv/bin/python viz/helical_scan.py [options]

OPTIONS
    --lines N        Lines per frame in the miniature picture. Odd, from 5 to 63.
                     Default 9. One stripe on the tape holds one field: N/2 lines.
    --hz F           Lines read off the tape per second of video. Any number greater
                     than zero, fractions allowed. Default 0.5 (a line every two
                     seconds, a stripe every nine).
    --pace F         How long each sentence, card and idea stays up, as a multiple of
                     bare reading time. Default 1.5; 1.0 is brisk, 2.0 is leisurely.
                     Any number greater than zero. The file name carries the pace,
                     so cuts can sit side by side.
    --tape F         Act 4: how fast the tape runs while it runs away, as a multiple
                     of its proper speed. More than 1, at most 4. Default 2 (double).
    --drum F         Act 5: how fast the drum turns while it is slowed, as a fraction
                     of its proper speed. More than 0, less than 1. Default 0.5 (half).
    --stretch F      Act 5: how long the stretched length of tape is, as a multiple of
                     its proper length. More than 1, at most 3. Default 1.5.
    --wobble F       The opening and acts 5 and 6: the most a line is early or late in
                     the "real machine" wobble, in line periods. More than 0, at most
                     0.2. Default 0.12.
    --act NAME       Which part to render: all, hook, 1, 2, 3, 4, 5, 6 or capstone.
                     Default all (every act, joined into one video). "capstone" is
                     the machine playing a tape with no captions, for looping.
    --frames K       Turns of the drum to show in the capstone. Default 2.
    --quality Q      draft (854x480, 15 fps), low (854x480, 30), medium (1280x720, 30),
                     high (1920x1080, 60) or 4k (3840x2160, 60). Default high.
    --out DIR        Where finished files go.
                     Default /wintmp/analog_video/blog/helical_scan_timing
    --media-dir DIR  Manim's working folder. Default ./media. Give each of several
                     simultaneous runs its own.
    --jobs N         With --act all: render N acts at a time, each in its own process
                     and its own folder under the media folder. Default 1.
    --stills-only    Skip the video; write one PNG at the end of every beat instead.
                     Fast, for checking layout.
    -h, --help       Show this text.

OUTPUT
    DIR/helical_scan[_PART][_linesN][_hzF][_paceF][_drumF][_tapeF][_stretchF][_wobbleF][_QUALITY].mp4
                                            PART is hook, act1 ... act6 or capstone; the
                                            other pieces appear only when not the default
    DIR/stills/<same name>/NN_<beat>.png    one still per beat (the folder is emptied first)
    DIR/beats/<same name>.json              caption and time of every beat

EXAMPLES
    ./venv/bin/python viz/helical_scan.py                      # the whole video, 1080p60
    ./venv/bin/python viz/helical_scan.py --quality draft      # a quick look
    ./venv/bin/python viz/helical_scan.py --act 5 --drum 0.7 --stretch 2 --quality medium
                                                               # milder slow drum, harder stretch
    ./venv/bin/python viz/helical_scan.py --pace 1 --quality medium    # a brisker cut, to compare
    ./venv/bin/python viz/helical_scan.py --act capstone --frames 4

Design, storyboard and sources: viz/helical_scan_project_plan.md
"""

from __future__ import annotations

import argparse
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402

from avlib import layout, ntsc, overlay, production, scene, style  # noqa: E402
from avlib import tape_layout as tl  # noqa: E402
from avlib import tape_panels as tp  # noqa: E402
from avlib.charts import DeflectionGauge, StripChart  # noqa: E402
from avlib.crt import CRTScreen  # noqa: E402
from avlib.production import QUALITIES, join, layout_problems  # noqa: E402,F401
from avlib.raster import POST, LineLoop, MiniRaster  # noqa: E402
from avlib.scene import reading_time  # noqa: E402,F401
from avlib.tape import Deck, OffTape, SteadyTV, Writing  # noqa: E402

DEFAULT_OUT = "/wintmp/analog_video/blog/helical_scan_timing"
NAME = "helical_scan"
ACT_CHOICES = ("all", "hook", "1", "2", "3", "4", "5", "6", "capstone")
VIDEO_TITLE = "Why videotape wobbles"
VIDEO_SUBTITLE = "Analog video from the ground up \u00b7 Part 2"
MAX_LINES = 63                # beyond this a row is only a few pixels tall
DEFAULT_HZ = 0.5              # a line every two seconds: slow enough to see what is coming next
DEFAULT_PACE = 1.5            # each sentence stays up half as long again as bare reading time
FAULTS = {"drum": 0.5, "tape": 2.0, "stretch": 1.5, "wobble": 0.12}       # how big each fault is unless told otherwise

# The "real machine" wobble: two slow swings, the second twice as quick and half as big.
WOBBLE_SHARES = (2 / 3, 1 / 3)       # how the largest error is split between them
WOBBLE_ROLL = (0.55, 0.85)           # times a second each one's bend rolls through the picture at full speed
GAUGE_MARGIN = 0.2           # how far a gauge's scale runs beyond the slowest and the fastest thing it has to show
AFTERGLOW = 0.3              # of a point's glow is left when the dot returns: this chapter's screens keep a whole picture
#                              in view, because its subject is the shape of the picture, not the moving dot
WOBBLE_PHASE = -math.pi / 3          # where in its swing the first is as a field begins: late at the top, early at the bottom


# ---------------------------------------------------------------- arguments

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="helical_scan.py", add_help=False)
    parser.add_argument("-h", "--help", action=production.header_action(__doc__), nargs=0)
    parser.add_argument("--lines", type=production.odd_lines(MAX_LINES), default=9)
    parser.add_argument("--hz", type=production.positive("hz"), default=DEFAULT_HZ)
    parser.add_argument("--pace", type=production.positive("pace"), default=DEFAULT_PACE)
    parser.add_argument("--tape", type=production.between("tape", 1.0, 4.0), default=FAULTS["tape"])
    parser.add_argument("--drum", type=production.between("drum", 0.0, 1.0, high_ok=False), default=FAULTS["drum"])
    parser.add_argument("--stretch", type=production.between("stretch", 1.0, 3.0), default=FAULTS["stretch"])
    parser.add_argument("--wobble", type=production.between("wobble", 0.0, 0.2), default=FAULTS["wobble"])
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
    faults = "".join(f"_{name}{getattr(args, name):g}" for name, usual in FAULTS.items() if getattr(args, name) != usual)
    quality = "" if args.quality == "high" else f"_{args.quality}"
    return f"{NAME}{part}{lines}{hz}{pace}{faults}{quality}"


# ------------------------------------------------------------------- stages

def machine_panels(deck: Deck, lines: int, written_from: float | None = None, gauges: bool = False,
                   tape_factor: float | None = None, signal_heading: str = "Signal off the tape") -> dict:
    """The recorder: drum, the tape laid flat, the ticks along its edge, the signal, and (if asked) the two speeds.

    One sweep of the signal plot is one stripe. `written_from` makes it a
    recording being made (see `TapeView`); a tape being recorded has no ticks
    drawn. `tape_factor` is a tape speed to mark on its gauge beside "normal".
    """
    field = lines / 2
    signal = tp.OffTapeTrace(tl.SCOPE_M, OffTape(MiniRaster(lines, picture=POST), deck), tl.time_axis(tl.SCOPE_M, field),
                             tl.ire_axis(tl.SCOPE_M), window=field, t_start=-math.inf, dividers=False,
                             label_x=tl.IRE_LABEL_X, heading=signal_heading)
    panels = {"drum": tp.DrumView(deck), "tape": tp.TapeView(deck, written_from=written_from)}
    if written_from is None:
        panels["control"] = tp.ControlTrack(deck)
    panels["signal"] = signal
    if gauges:
        marks = [(1.0, "normal")] + ([] if tape_factor is None else [(tape_factor, tp.times(tape_factor))])
        top = max(1.25, 1.15 * (tape_factor or 1.0))        # one scale for both, so "normal" is in the same place on each
        panels["drum_speed"] = tp.SpeedGauge("drum_speed", tl.DRUM_SPEED, "Drum speed", deck.drum.at, top, [(1.0, "normal")])
        panels["tape_speed"] = tp.SpeedGauge("tape_speed", tl.TAPE_SPEED, "Tape speed", deck.tape.at, top, marks)
    return panels


def timing_panels(deck: Deck, drum_factor: float, stretch_factor: float) -> dict:
    """One stripe laid out straight over the signal read from it, on one axis, with the drum and the two things that go wrong.

    The recording is the same line over and over, so the faint "on time"
    trace and the marks of the steady beat stand still while the live trace
    slips against them.
    """
    recording = LineLoop(picture=POST)
    signal = tp.OffTapeTrace(tl.SCOPE_T, OffTape(recording, deck), tl.RULER_AXIS, tl.ire_axis(tl.SCOPE_T),
                             window=tl.RULER_LINES, t_start=-math.inf, dividers=False, label_x=tl.IRE_LABEL_X,
                             ghost=recording, beat=True, legend_y=tl.LEGEND_Y, heading_y=tl.SCOPE_T_HEADING_Y)
    # One scale for both gauges, so "normal" is in the same place on each. The drum's gauge shows how fast the head is
    # really moving, so that it quivers when the small everyday errors come in.
    scale = {"bottom": min(drum_factor, 1.0) - GAUGE_MARGIN, "top": max(stretch_factor, 1.0) + GAUGE_MARGIN}
    return {
        "drum": tp.DrumView(deck), "ruler": tp.StripeRuler(deck, recording), "signal": signal,
        "drum_speed": tp.SpeedGauge("drum_speed", tl.DRUM_SPEED, "Drum speed", deck.head_speed,
                                    marks=[(1.0, "normal"), (drum_factor, tp.times(drum_factor))], **scale),
        "tape_length": tp.SpeedGauge("tape_length", tl.TAPE_SPEED, "Tape length", deck.stretched,
                                     marks=[(1.0, "normal"), (stretch_factor, tp.times(stretch_factor))], **scale),
    }


def screen_panels(tv: SteadyTV) -> dict:
    """Part 1's television fed from the tape: screen, its own sweep, the signal, when each row's line arrived, and a verdict."""
    sweep = StripChart("h_history", layout.H_HISTORY, tv, layout.X_AXIS, "x", style.HDEF, 3.0, (0.0, 1.0), -math.inf)
    sweep._add_text("heading0", style.put(style.label("The television's sweep", size=style.SIZE_HEADING),
                                          layout.H_HISTORY.left, layout.HEADING_Y))
    sweep.add_time_note(layout.H_HISTORY.right, layout.HEADING_Y, "right")
    return {
        "crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
        "h_gauge": DeflectionGauge("h_gauge", layout.H_GAUGE, layout.X_AXIS, "x", style.HDEF, tv.beam_x, (0.0, 1.0)),
        "h_history": sweep,
        "signal": tp.OffTapeTrace(layout.SIGNAL_PLOT, tv, layout.TIME_AXIS, layout.IRE_AXIS, window=2, t_start=-math.inf,
                                  ghost=tv.raster, beat=True),
        "starts": tp.LineStarts(tv), "verdict": tp.verdict_column(tv),
    }


def wobble_parts(amount: float, field: float, start: float) -> list[tuple[float, float, float]]:
    """The "real machine" wobble beginning at `start`: swings for `Deck.wobble` that never add up to more than `amount`.

    Each swing is locked almost to the field rate: a shade faster than a
    whole number of swings to a field. So at full speed the bend they put in
    the picture rolls slowly through it (`WOBBLE_ROLL` times a second), and
    slowed down it hardly moves. They begin in step with the fields, so the
    bend has the same shape whenever it starts.
    """
    parts = []
    for swings, (share, roll) in enumerate(zip(WOBBLE_SHARES, WOBBLE_ROLL), start=1):
        period = field / (swings + roll * field / ntsc.FH_HZ)
        phase = swings * (2 * math.pi * (start % field) / field + WOBBLE_PHASE)
        parts.append((share * amount, period, phase))
    return parts


def lines_until_between(field: float, factor: float, ramp: float) -> float:
    """Line periods from the tape starting to speed up to `factor` until the head is half-way between two stripes."""
    gain = factor - 1.0
    if gain * ramp >= field:                                    # it gets there while still speeding up
        return math.sqrt(field * ramp / gain)
    return ramp / 2 + field / (2 * gain)


# ------------------------------------------------------------------- scenes

class ActScene(scene.ActScene):
    """An act of this chapter: the shared engine (`avlib.scene.ActScene`) on the tape chapter's panels, round one `Deck`."""

    def setup(self):
        super().setup()
        self.field = self.s.lines / 2                           # lines on one stripe
        self.deck = Deck(self.field)

    def stage_of(self, panels: dict, period: float, clock: float = 0.0, hidden=()) -> scene.PanelStage:
        return self.use_stage(scene.PanelStage(panels, period=period, clock=clock, hidden=hidden))

    @property
    def clock(self) -> float:
        return self.stage.clock.get_value()

    def most_bent(self, tv: SteadyTV, earliest: float, within: float = 2.0) -> float:
        """A moment from `earliest` on, within `within` seconds of it, when the picture is about as bent as it gets."""
        step = tv.period * max(1.0, round(self.speed / tv.period / 20))        # whole pictures, about twenty looks a second
        times = earliest + step * np.arange(int(within * self.speed / step) + 1)
        bends = [tv.bend(float(t)) for t in times]
        return float(times[next(i for i, bend in enumerate(bends) if bend >= 0.9 * max(bends))])


class Capstone(ActScene):
    """The machine playing a tape, nothing wrong and no captions: `frames` turns of the drum. It loops."""

    act = "capstone"

    def construct(self):
        self.stage_of(machine_panels(self.deck, self.s.lines, gauges=True), period=self.s.lines)
        for turn in range(1, self.s.frames + 1):
            for head in tp.HEAD_NAMES:
                self.run(self.field)
                self.beat(f"turn {turn} {head} done")


class Hook(ActScene):
    """The same picture twice at full speed: straight from a camera, rock steady; off a tape, wobbling."""

    act = "hook"
    STEADY = 3.0                  # seconds of steady picture at the least; the pace stretches it
    EASE = 0.8                    # seconds for the wobble to come in
    SOURCES = [("camera", "A camera", "live, as it happens", style.TEXT),
               ("tape", "A videotape", "played back later", style.TEXT)]

    def construct(self):
        fast = ntsc.FH_HZ
        raster = MiniRaster(self.s.lines, picture=POST, afterglow=AFTERGLOW)
        self.tv = tv = SteadyTV(raster, self.deck)
        switched = [math.inf]                                   # when the picture starts to come from the tape
        source = tp.ChipColumn("source", tl.SOURCE, "The picture comes from", self.SOURCES,
                               lambda tau: "tape" if tau >= switched[0] else "camera", heading_y=tl.SOURCE.top + 0.31)
        self.stage_of({"crt": CRTScreen(tv, layout.X_AXIS, layout.row_axis(tv.rows), -math.inf),
                       "video_title": overlay.VideoTitle(VIDEO_TITLE, VIDEO_SUBTITLE), "source": source},
                      period=raster.period, clock=1.0)
        self.set_speed(fast)
        self.open()
        self.say("A television picture, as in part 1: steady as a rock.")
        self.linger(self.STEADY)
        self.beat("steady picture")
        switched[0] = start = self.moment_after(0.4)
        self.deck.wobble(start, wobble_parts(self.s.wobble, self.field, start), ramp=self.EASE * fast)
        self.say("The same picture played back from a videotape: it wobbles.")
        self.run_to(self.most_bent(tv, start + (self.EASE + 0.6) * fast))
        self.beat("wobbling")
        self.say("Nothing is wrong with the picture. What slips is its timing.")
        self.watch()
        self.beat("its timing slips")
        self.close()


class Act1(ActScene):
    """Why the head spins: marks on a tape, a signal too fast for them, and the miles of tape it would take.

    This act has no lines in it, so it does not follow `--hz`: the sound
    swings, and the tape passes, at the same rates per second whatever the
    line rate is.
    """

    act = "1"
    title = "1 \u00b7 Why the head spins"
    SWINGS, TAPE = 0.25, 0.15     # the sound: swings a second; and lengths of tape passing the head a second
    FASTER = 12.0                 # how many times faster the video signal is here, and then the tape
    DOUBLING = 1.6                # seconds each takes to double as it speeds up: slowly enough to watch the marks shrink
    NOTICE = 0.6                  # seconds between a caption arriving and the change it announces beginning
    SETTLED = 2.0                 # seconds to watch after a change is complete, at the least

    def climb(self, rate, at: float, base: float) -> float:
        """Slide `rate` up from `base` to `FASTER` times it, doubling at a steady pace. Returns when it gets there."""
        factor = 1.0
        while factor < self.FASTER:
            reach = min(2 * factor, self.FASTER)
            until = at + self.DOUBLING * math.log2(reach / factor) * self.s.hz
            rate.ramp(at, until, reach * base)
            factor, at = reach, until
        return at

    def construct(self):
        hz = self.s.hz
        writing = Writing(pitch=self.SWINGS / hz, speed=self.TAPE / hz, since=0.0)
        gauge = tp.SpeedGauge("tape_speed", tl.WRITE_SPEED, "Tape speed", lambda tau: hz * writing.tape.at(tau) / self.TAPE,
                              top=self.FASTER, bottom=1.0, log=True,
                              marks=[(1.0, "as for sound", "left"), (self.FASTER, f"{self.FASTER:g} times faster", "right")])
        swing = hz / self.SWINGS                                # one rise and fall of the sound, in line periods
        stage = self.stage_of({"writing": tp.WritingStrip(writing), "tape_speed": gauge}, period=swing,
                              hidden=("tape_speed",))
        self.open()
        self.say("To record sound, a tape slides past a magnetic head, which leaves marks on it.")
        self.watch(phase=0.25 * swing)                          # the signal at a peak
        self.beat("recording sound")
        self.say("Each rise and fall of the signal becomes one mark along the tape.")
        self.watch(phase=0.25 * swing)
        self.beat("one mark each")
        done = self.climb(writing.pitch, self.moment_after(self.NOTICE), self.SWINGS / hz)
        self.say("Video changes far faster than sound. A faster signal makes smaller marks...")
        self.watch(until=done + self.SETTLED * hz)
        self.beat("smaller marks")
        self.say("...and a head can only make marks so small. Below that, they blur away.")
        self.watch()
        self.beat("blurred away")
        done = self.climb(writing.tape, self.moment_after(self.NOTICE), self.TAPE / hz)
        self.say("Run the tape faster and the marks stretch out again. But that takes miles of tape.")
        self.watch(self.fade(stage.tape_speed), until=done + self.SETTLED * hz)
        self.beat("faster tape")
        # Ampex, "Videotape Recording" (1986), Table 1, p.15.
        self.card_in(overlay.TableCard("How fast must the tape pass the head?", ("Each second",), [
            ("Sound, on an audio cassette", "1\u215e inches"),
            ("Video, on a home video recorder", "220 inches"),
        ]))
        self.say("At that speed an hour of video would need about twelve miles of tape.")
        self.linger(6.0)
        self.beat("the real numbers")
        self.card_out()
        self.say("So a video recorder moves the head instead: it spins, and the tape just creeps.")
        self.watch()
        self.beat("move the head")
        self.close()


class Act2(ActScene):
    """A slanted stripe: two heads on a drum, the tape wrapped on a slant, and stripes laid side by side."""

    act = "2"
    title = "2 \u00b7 A slanted stripe"

    def construct(self):
        lines, field = self.s.lines, self.field
        panels = machine_panels(self.deck, lines, written_from=math.inf, signal_heading="Signal to record")
        stage = self.stage_of(panels, period=lines, clock=2 * lines - self.lead_in, hidden=("tape",))
        self.open()
        self.say("A video recorder's heads ride on a spinning drum. This one has two.")
        self.watch(phase=0.55 * field, every=field)             # a head a little past the middle of the front
        self.beat("two heads")
        self.say("The tape wraps halfway around the drum, on a slant.")
        self.watch(self.fade(stage.tape), phase=0.3 * field, every=field)
        self.beat("wrapped on a slant")
        start = field * math.ceil(self.moment_after(1.0) / field)       # the first whole sweep after the words arrive
        stage.tape.written_from = start
        self.say("So each head sweeps a long, slanted stripe across the tape.")
        self.watch(until=start + 0.8 * field)
        self.beat("first stripe")
        self.say("The tape creeps along slowly, so the next stripe lands beside the last.")
        self.watch(phase=0.5 * field, every=field, until=start + 2.4 * field)
        self.beat("side by side")
        self.say("As one head leaves the tape, the other arrives. Nothing is missed.")
        self.watch(phase=0.12 * field, every=field)             # just after one has handed over to the other
        self.beat("taking turns")
        self.close()


class Act3(ActScene):
    """One stripe, one field: playback, distance along the stripe as time, the ticks, and the real numbers."""

    act = "3"
    title = "3 \u00b7 One stripe, one field"

    def construct(self):
        lines, field = self.s.lines, self.field
        stage = self.stage_of(machine_panels(self.deck, lines), period=lines, clock=2 * lines - self.lead_in,
                              hidden=("control",))
        self.open()
        self.say("To play the tape back, the heads trace the same stripes and read the signal off.")
        self.watch(phase=0.6 * field, every=field)
        self.beat("playing back")
        self.say("One sweep of a head is one stripe, and one stripe holds one field of the picture.")
        self.watch(phase=0.93 * field, every=field)             # a whole field nearly drawn in the plot
        self.beat("one field")
        self.say("Along a stripe, distance is time: a little further along is a little later.")
        self.watch(phase=0.5 * field, every=field)
        self.beat("distance is time")
        self.say("Ticks along the tape's edge keep count: one tick for every turn of the drum.")
        self.watch(self.fade(stage.control), phase=0.0)         # a tick is under its head as head A starts a stripe
        self.beat("ticks")
        slant = math.degrees(math.atan2(tl.VIDEO.height, tl.SCAN_RUN - tl.PITCH))
        # Ampex, "Videotape Recording" (1986), pp.99-100: two heads, a field to a stripe, 30 turns a second.
        # The slant of a VHS stripe is from "Video Signal Dropouts", p.10.
        self.card_in(overlay.TableCard("The toy and the real thing", ("This toy", "A home video recorder"), [
            ("Heads on the drum", "2", "2"),
            ("Lines on one stripe", f"{lines // 2}\u00bd", f"{ntsc.LINES_PER_FRAME // 2}\u00bd"),
            ("Time for one turn of the drum", f"{lines / self.s.hz:.3g} seconds", "1/30 of a second"),
            ("Slant of a stripe", f"about {slant:.0f}\u00b0", "about 6\u00b0"),
        ]))
        self.say("A real recorder works the same way, only finer and far faster.")
        self.linger(6.0)
        self.beat("the real numbers")
        self.card_out()
        self.close()


class Act4(ActScene):
    """Staying on the stripe: the tape runs away, the head cuts across stripes, and the machine pulls it back."""

    act = "4"
    title = "4 \u00b7 Staying on the stripe"
    RAMP = 1.0                    # line periods the tape takes to change speed
    NOTICE = 1.0                  # seconds between a caption arriving and the thing it describes

    def construct(self):
        lines, field, factor, deck = self.s.lines, self.field, self.s.tape, self.deck
        self.stage_of(machine_panels(deck, lines, gauges=True, tape_factor=factor), period=lines,
                      clock=2 * lines - self.lead_in)
        self.open()
        self.say("Everything depends on the head staying on its stripe. Watch the tape speed up.")
        # The tape speeds up in time for the head to be half-way between two stripes just after the next words arrive.
        lead = lines_until_between(field, factor, self.RAMP)
        start = max(self.after(self.NOTICE), self.moment_after(self.NOTICE) - lead)
        deck.tape.ramp(start, start + self.RAMP, factor)
        self.say("The head now cuts across the stripes. The signal breaks up at every crossing.")
        self.run_to(start + lead)
        self.beat("between stripes")
        # ...and slows again a moment after the words that explain it, as soon as that leaves the head on a stripe.
        back = deck.settle_tape(self.moment_after(self.NOTICE), ramp=self.RAMP)
        self.say("The machine watches those ticks and trims the tape speed to match.")
        self.watch(until=back + 0.3 * field)
        self.beat("back in step")
        self.say("It catches slow drifts like this one. Small, quick slips get through.")
        self.watch(lines=0.5 * field)
        self.beat("quick slips get through")
        self.close()


class Act5(ActScene):
    """Distance becomes time: a slow drum, a stretched tape, and the small errors no machine is free of.

    Each of the two big faults is sized to cost a whole number of windows of
    the plot, so that when it is over the head on the ruler and the plot
    under it are in step again and the next thing can be shown from a clean
    start. One window is enough at the default settings; run the toy faster
    or leave the words up longer and a fault costs more windows, so that it
    is never over before the caption that describes it has been read.
    """

    act = "5"
    title = "5 \u00b7 Distance becomes time"
    NOTICE = 0.5                  # seconds between a caption arriving and the fault it announces, at the least
    RAMP = 1.0                    # line periods the drum takes to slow down, and to speed up again

    def cost(self, text: str, each_line: float, free: float = 0.0) -> float:
        """How many lines late a fault must leave the signal to outlast the caption `text`: whole windows, one at the least.

        `each_line` is how far the signal falls behind in each line period
        the fault lasts, and `free` is how many line periods of the fault
        cost nothing (a ramp). The fault starts `NOTICE` seconds after the
        caption is up, or later.
        """
        needed = (scene.reading_time(text, self.pace) - self.NOTICE) * self.speed - free     # line periods at the least
        return tl.RULER_LINES * max(1, math.ceil(needed * each_line / tl.RULER_LINES - 1e-9))

    def construct(self):
        deck, window = self.deck, tl.RULER_LINES
        stage = self.stage_of(timing_panels(deck, self.s.drum, self.s.stretch), period=1.0,
                              clock=2 * window - self.lead_in, hidden=("tape_length",))
        self.open()
        self.say("Lay one stripe out straight. The head reads along it at a steady speed.")
        self.watch(phase=0.6, lines=2.0)
        self.beat("laid out straight")
        self.say("Each line should begin exactly on a steady beat. Right now it does.")
        self.watch(phase=0.08, lines=2.0)                       # a line has just begun, right on its mark
        self.beat("on the beat")

        words = "Slow the drum, and the head takes longer over each line. Every line arrives late."
        start = window * math.ceil(self.moment_after(self.NOTICE) / window)     # as the head starts across the ruler
        over = deck.slow_drum(start, self.s.drum, back_in_step=self.cost(words, 1.0 - self.s.drum, free=self.RAMP),
                              ramp=self.RAMP)
        self.say(words)
        self.run_to(max(self.clock, start + 0.85 * window))     # before the plot wraps: the head plainly behind its pen
        self.beat("slow drum")
        self.watch(until=over - 0.5 * self.speed)
        self.say("Back at full speed, the lines fit the beat again.")
        self.watch(phase=0.6, until=over)
        self.beat("back on the beat")

        words = "Stretch the tape and the same thing happens: a longer line takes longer to read."
        late = float(deck.lag(over))                            # whole windows, by now
        first = window * math.ceil((self.moment_after(self.NOTICE) - late) / window)   # the recorded line the stretch begins at
        reached = float(deck.time_of(first))
        left = deck.stretch_patch(first, self.s.stretch, back_in_step=self.cost(words, 1.0 - 1.0 / self.s.stretch))
        self.say(words)
        self.run_to(max(self.clock, (reached + left) / 2), self.fade(stage.tape_length))
        self.beat("stretched tape")
        self.watch(phase=0.6, until=left)
        self.beat("on the beat again")

        start = self.moment_after(self.NOTICE)
        deck.wobble(start, wobble_parts(self.s.wobble, self.field, start), ramp=1.0)
        self.say("No machine holds its speeds perfectly, and tape stretches a little as it is pulled.")
        self.watch(until=start + 1.0 + 0.5 * self.field)
        self.beat("never perfect")
        self.say("So every line arrives a little early or a little late. That is a time base error.")
        self.watch(until=start + 1.1 + self.field)              # a whole field of it has gone by
        self.beat("time base error")
        self.close()


class Act6(ActScene):
    """What the television does: its own steady sweep puts a late line in the wrong place, and at speed that is a wobble."""

    act = "6"
    title = "6 \u00b7 What the television does"
    SPEEDING_UP = 7.0             # seconds, before the pace stretches it
    NOTICE = 2.0                  # seconds between the words about late lines arriving and the first late line
    DONE = 0.02                   # line periods before a picture ends: every row has been painted, none has begun again

    def construct(self):
        lines, fast, slow = self.s.lines, ntsc.FH_HZ, self.s.hz
        self.tv = tv = SteadyTV(MiniRaster(lines, picture=POST, afterglow=AFTERGLOW), self.deck)
        scale = overlay.SpeedScale(slow, fast)
        scale.set(slow)
        stage = self.stage_of({**screen_panels(tv), "speed": scale}, period=lines, clock=lines - self.lead_in,
                              hidden=("starts", "verdict", "speed"))
        self.open()
        self.say("Back to the television from part 1. Its sweep keeps a steady beat of its own.")
        self.watch(phase=lines - self.DONE)
        self.beat("perfect timing")
        # Part 1 said the sync pulse tells the dot when to go back. This is why a late line is not simply drawn late.
        self.say("Sync pulses steer that beat, but only slowly. It cannot jump for one late line.")
        self.watch()
        start = self.moment_after(self.NOTICE)
        self.deck.wobble(start, wobble_parts(self.s.wobble, self.field, start), ramp=1.0)
        self.say("A line that arrives late is painted too far to the right. An early one, to the left.")
        self.watch(self.fade(stage.starts), self.fade(stage.verdict), phase=0.6, every=1.0, until=start + 1.0 + 0.6 * lines)
        self.beat("late and early")
        self.say("So anything straight up and down, like this post, comes out bent.")
        self.watch(phase=lines - self.DONE, until=start + 1.0 + lines)      # a whole picture painted with the wobble on
        self.beat("bent")
        self.say("Speed back up, and the bend becomes a wobble.")
        others = [panel for name, panel in stage.panels.items() if name not in ("crt", "speed")]
        self.linger(1.0, *(self.fade(panel, 0.0) for panel in others))
        self.linger(0.8, self.fade(scale))
        self.drive(self.SPEEDING_UP * self.pace, slow, fast, on_speed=scale.set)
        self.run_to(self.most_bent(tv, self.after(0.3)))
        self.beat("a wobble")
        self.say("The cure is a time base corrector: it sends each line out again on a steady beat.")
        self.watch()
        self.beat("the cure")
        self.say("How it does that is part 3.")
        self.watch()
        self.beat("ending")
        self.close()


ACTS: dict[str, type[ActScene]] = {"capstone": Capstone, "hook": Hook, "1": Act1, "2": Act2, "3": Act3, "4": Act4,
                                   "5": Act5, "6": Act6}
ALL_ACTS = ("hook", "1", "2", "3", "4", "5", "6")


# ---------------------------------------------------------------- rendering

def run_record(args: argparse.Namespace) -> dict:
    """What a timing file says about the run that made it."""
    return {"lines": args.lines, "hz": args.hz, "pace": args.pace, **{name: getattr(args, name) for name in FAULTS}}


def render_act(act: str, args: argparse.Namespace, out: Path) -> Path | None:
    """Render one act. Returns the finished video, or None in stills-only mode."""
    settings = scene.Settings(out=out, stem=output_stem(args, act), hz=args.hz, pace=args.pace, record=run_record(args),
                              lines=args.lines, frames=args.frames, **{name: getattr(args, name) for name in FAULTS})
    return production.render_act(ACTS[act], settings, args.quality, args.media_dir, args.stills_only)


def render_side_by_side(args: argparse.Namespace, out: Path, acts) -> list[str]:
    """Render acts `args.jobs` at a time, each in its own process and media folder. Returns the failures."""
    options = ["--lines", str(args.lines), "--hz", repr(args.hz), "--pace", repr(args.pace), "--frames", str(args.frames),
               *(part for name in FAULTS for part in (f"--{name}", repr(getattr(args, name)))),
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
