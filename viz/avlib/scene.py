"""The scene engine every chapter runs on: one stage, one clock, captions, cards, beats and stills.

An act is a Manim scene that only says what happens: `say` a caption, `watch`
the model run while it is read, `run_on` to a landmark, `fade` a panel in,
lay a `card` over the stage, mark a `beat`. The engine keeps time.

The clock never stands still while the stage can be seen (the author's rule).
Captions, curtains and cards come and go over a running picture; the only
time the clock waits is while a card hides the stage completely.
"""

from __future__ import annotations

import json
import math
import re
import shutil
from dataclasses import dataclass
from types import SimpleNamespace

from manim import (FadeIn, FadeOut, Group, Rectangle, Scene, UpdateFromAlphaFunc, ValueTracker, VGroup, config, linear,
                   smooth, squish_rate_func)

from . import layout, overlay, qa, style
from .crt import CRTScreen, exposure_for

CAPTION_OUT, CAPTION_IN = 0.2, 0.3   # seconds to fade a caption out, and the next one in
CURTAIN = 0.6                 # seconds for an act to fade in or out


class Settings(SimpleNamespace):
    """How one act is to be rendered.

    The engine needs `out` (folder), `stem` (file name without extension),
    `hz` (lines of model time per second of video) and `pace` (multiplier on
    every reading time). `record` is copied into the timing file. A chapter
    adds whatever else its own acts read (`lines`, `frames`, ...).
    """


SETTINGS: Settings | None = None      # set by production.render_act before a scene is built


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


class PanelStage:
    """A set of panels drawn from one clock.

    `clock` holds tau, the model time in line periods; `exposure` (line
    periods) is the shutter time a screen panel is drawn with at speed, and
    `lines_per_second` how fast the clock is running, which every panel is
    told before it is drawn.
    `panels` is drawn in the order given, later ones on top, and each is also
    an attribute under its name. `period` is one repeat of the model, the
    default spacing of landmarks.
    """

    def __init__(self, panels: dict, period: float, clock: float = 0.0, hidden=()):
        taken = [name for name in panels if hasattr(self, name) or name in ("clock", "exposure", "period", "panels", "lines_per_second")]
        if taken:
            raise ValueError(f"a panel cannot be called {taken[0]!r}")
        absent = [name for name in hidden if name not in panels]
        if absent:
            raise ValueError(f"cannot hide {absent[0]!r}: it is not one of this stage's panels")
        self.panels = dict(panels)
        self.period = float(period)
        self.clock = ValueTracker(clock)
        self.exposure = ValueTracker(0.0)
        self.lines_per_second = 0.0
        for name, panel in self.panels.items():
            setattr(self, name, panel)
        for name in hidden:
            self.panels[name].set_presence(0.0)
        self.static = VGroup(*(panel.static for panel in self.panels.values()))
        self.dynamic = Group(*(panel.dynamic for panel in self.panels.values()))
        self.dynamic.add_updater(lambda _mobject, _dt=0: self.refresh())
        self.refresh()

    def mobjects(self) -> list:
        """What to add to a scene, in drawing order: the fixed parts, then the moving parts."""
        return [self.static, self.dynamic]

    def seek(self, tau: float) -> None:
        self.clock.set_value(tau)
        self.refresh()

    def refresh(self) -> None:
        tau = self.clock.get_value()
        for panel in self.panels.values():
            panel.lines_per_second = self.lines_per_second
            if isinstance(panel, CRTScreen):
                panel.refresh(tau, exposure=self.exposure.get_value())
            else:
                panel.refresh(tau)

    def lint_items(self) -> list:
        """What the layout lint should check now: everything belonging to panels that are showing."""
        return [item for panel in self.panels.values() if panel.presence > 0 for item in panel.lint_items()]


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
        self.stage = None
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

    def use_stage(self, stage):
        """Put a stage (anything with a clock, an exposure, a period, mobjects and lint items) in the scene."""
        self.stage = stage
        self.set_speed(self.s.hz)
        self.add(*self.stage.mobjects())
        if self.title:
            self._title = overlay.act_title(self.title)
            self.add(self._title)
        return self.stage

    def set_speed(self, lines_per_second: float) -> None:
        """Run the clock at this speed from now on. Too fast to follow, the screen is drawn as a camera would record it."""
        self.speed = float(lines_per_second)
        self.stage.lines_per_second = self.speed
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
        every = self.stage.period if every is None else every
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
              ok=None, until: float | None = None) -> float:
        """Let the clock run while the caption is read, and return the time reached.

        It runs for what is left of the caption's reading time and for at
        least `lines` line periods (and at least as far as the time `until`,
        if given), then on to the landmark as in `run_on`.
        """
        need = (self._reading_left() + 0.5 / self.fps) * self.speed if self._caption is not None else 0.0
        earliest = self.stage.clock.get_value() + max(lines, need)
        if until is not None:
            earliest = max(earliest, until)
        target = self._moment(earliest, phase, every, ok)
        self.run_to(target, *changes)
        return target

    def linger(self, seconds: float, *changes: Change) -> None:
        """Stay on what is showing for `seconds`, stretched by the pace. The clock runs on unless a card hides the stage."""
        self._roll(seconds * self.pace, changes=changes)

    def after(self, seconds: float) -> float:
        """What the clock will read `seconds` of video from now, at the speed it is running at."""
        return self.stage.clock.get_value() + seconds * self.speed

    def moment_after(self, seconds: float = 0.0) -> float:
        """What the clock will read `seconds` after the next caption can be up.

        For timing the thing a caption is about to announce: say the caption,
        and the thing begins just after it.
        """
        wait = self._reading_left() + CAPTION_OUT + CAPTION_IN + seconds
        return self.stage.clock.get_value() + wait * self.speed

    def line_after(self, seconds: float = 0.0) -> float:
        """The first line to start at least `seconds` after the next caption can be up."""
        return float(math.ceil(self.moment_after(seconds)))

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
            start += (land_on - start - self.drive_lines(length, speed_from, speed_to)) % self.stage.period

        def step(_mobject, a):
            lines = speed_from * length * (a if k == 0 else math.expm1(k * a) / k)
            speed = speed_from * math.exp(k * a)
            self.stage.clock.set_value(start + lines)
            self.stage.lines_per_second = speed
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
        record = {"name": self.s.stem, "act": self.act, "title": self.title, **self.s.record, "fps": self.fps,
                  "seconds": round(self.now, 4), "captions": self.captions, "cards": self.cards, "beats": self.beats}
        path = self.s.out / "beats" / f"{self.s.stem}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=1), encoding="utf-8")
        super().tear_down()
