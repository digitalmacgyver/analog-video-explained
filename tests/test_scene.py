"""The shared scene engine: a stage of any panels on one clock, and an act running on it."""

import json
import math

import pytest
from manim import Square

from avlib import layout, production, scene, style
from avlib.draw import Panel
from avlib.qa import LintItem


class Stub(Panel):
    """A panel that remembers the clock values it was drawn at."""

    def __init__(self, name, x):
        super().__init__()
        self.name, self.seen = name, []
        self._add_text("word", style.put(style.label(name), x, 0.0))

    def refresh(self, tau):
        self.seen.append(tau)


def test_panel_stage_draws_every_panel_from_the_one_clock():
    left, right = Stub("left", -3.0), Stub("right", 2.0)
    stage = scene.PanelStage({"left": left, "right": right}, period=9.0, clock=2.5)
    assert left.seen[-1] == right.seen[-1] == 2.5 and stage.period == 9.0
    stage.seek(4.25)
    assert left.seen[-1] == right.seen[-1] == 4.25
    assert stage.left is left and stage.right is right
    assert [item.name for item in stage.lint_items()] == ["left:word", "right:word"]


def test_a_hidden_panel_is_left_out_of_the_lint_until_it_is_brought_in():
    stage = scene.PanelStage({"a": Stub("a", -3.0), "b": Stub("b", 2.0)}, period=1.0, hidden=("b",))
    assert [item.name for item in stage.lint_items()] == ["a:word"]
    stage.b.set_presence(1.0)
    assert [item.name for item in stage.lint_items()] == ["a:word", "b:word"]


def test_panel_stage_refuses_names_it_cannot_use():
    with pytest.raises(ValueError, match="cannot be called 'clock'"):
        scene.PanelStage({"clock": Stub("clock", 0.0)}, period=1.0)
    with pytest.raises(ValueError, match="cannot hide 'c'"):
        scene.PanelStage({"a": Stub("a", 0.0)}, period=1.0, hidden=("c",))


class TinyAct(scene.ActScene):
    act = "1"
    title = "1 \u00b7 A tiny act"

    def construct(self):
        self.use_stage(scene.PanelStage({"a": Stub("a", -3.0)}, period=4.0, clock=1.0))
        self.open()
        self.say("A caption that is long enough to take a while to read.")
        self.marks = {"after": self.after(2.0), "from": self.stage.clock.get_value()}
        self.marks["moment"], self.marks["line"] = self.moment_after(0.5), self.line_after(0.5)
        self.marks["left"] = self._reading_left()
        self.marks["watch"] = self.watch(phase=0.5, every=1.0, until=30.0)
        self.beat("watched")
        self.say("Another.")
        self.marks["plain"] = self.watch()
        self.close()


def test_an_act_on_a_panel_stage_keeps_time_and_never_stands_still(tmp_path, monkeypatch):
    stalls, moves = [], []
    real = scene.ActScene.play

    def play(act, *args, **kwargs):
        before = act.stage.clock.get_value()
        real(act, *args, **kwargs)
        (moves if act.stage.clock.get_value() > before else stalls).append(act.now)

    monkeypatch.setattr(scene.ActScene, "play", play)
    settings = scene.Settings(out=tmp_path, stem="tiny", hz=2.0, pace=1.5, record={"hz": 2.0, "pace": 1.5})
    holder = {}
    monkeypatch.setattr(TinyAct, "tear_down", lambda self: (holder.setdefault("act", self), scene.ActScene.tear_down(self))[1])
    assert production.render_act(TinyAct, settings, "draft", tmp_path / "media", stills_only=True) is None
    act = holder["act"]
    assert stalls == [] and len(moves) >= 6
    assert act.marks["after"] == pytest.approx(act.marks["from"] + 4.0)       # two seconds at two lines a second
    assert act.marks["watch"] == pytest.approx(30.5)                          # not before `until`, then on to the landmark
    # The moment the next caption can be up, and half a second: what is left to read, a fade out, a fade in, at two lines a second.
    assert act.marks["moment"] == pytest.approx(act.marks["from"] + 2.0 * (act.marks["left"] + 0.2 + 0.3 + 0.5))
    assert act.marks["line"] == math.ceil(act.marks["moment"]) and act.marks["left"] > 3.0
    record = json.loads((tmp_path / "beats" / "tiny.json").read_text())
    assert record["hz"] == 2.0 and record["pace"] == 1.5 and record["act"] == "1"
    assert record["beats"][0]["clock"] == pytest.approx(30.5) and record["beats"][0]["lint"] == []
    first, second = record["captions"]
    assert first["end"] - first["start"] >= scene.reading_time(first["text"], 1.5) - 0.05
    assert second["end"] - second["start"] >= scene.reading_time("Another.", 1.5) - 0.05
    assert record["seconds"] == pytest.approx(act.now)


def test_between_accepts_only_its_range():
    half_open = production.between("drum", 0.0, 1.0, high_ok=False)
    assert half_open("0.5") == 0.5
    for bad in ("0", "1", "1.5", "nan", "slow"):
        with pytest.raises(Exception, match="drum must be a number, more than 0 and less than 1"):
            half_open(bad)
    closed = production.between("stretch", 1.0, 3.0)
    assert closed("3") == 3.0
    with pytest.raises(Exception, match="more than 1 and at most 3"):
        closed("1")


def test_layout_problems_name_the_act_and_the_still(tmp_path):
    record = tmp_path / "beats.json"
    record.write_text(json.dumps({"acts": [
        {"act": "hook", "beats": [{"name": "start", "lint": []}]},
        {"act": "3", "beats": [{"name": "middle", "lint": ["caption: outside the safe frame"]}]}]}))
    assert production.layout_problems(record) == ['act 3, "middle": caption: outside the safe frame']
