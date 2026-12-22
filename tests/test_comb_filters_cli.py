"""Appendix C's command-line tool: usage text, argument checking, the acts, a real (tiny) render, and no flashing."""

import contextlib
import importlib.util
import io
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from manim import config, tempconfig

import comb_filters as cli
from avlib import color, comb, scene
from avlib.crt import exposure_for

ODD = ["--ripples", "34.5", "--step", "0.1"]
ODDER = ["--ripples", "60.5", "--step", "0.04"]
NEVER_SAID = {"luma", "chroma", "subcarrier", "phase", "bandpass", "notch", "spatial", "temporal", "correlation",
              "luminance", "chrominance", "frequency", "amplitude", "tv", "beam", "tbc", "filtering", "decoder"}
FPS = 60
FLASHES = Path(__file__).resolve().parents[1] / "tools" / "qa" / "flashes.py"


def run(argv, capsys):
    """Call main, returning (exit status, stdout, stderr) whether it returns or exits."""
    try:
        status = cli.main(argv)
    except SystemExit as exc:
        status = exc.code
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
         "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"][0]


def stills_of(argv, out):
    """Run every act for its stills, watching each stretch that is played.

    Returns (the timing record, the acts by name, the stretches in which the clock stood still while the stage
    could be seen or which began or ended with nothing on the stage to see, the number of stretches in which the
    clock ran).
    """
    kept, stalls, moves = {}, [], []
    real_tear_down, real_play = cli.ActScene.tear_down, cli.ActScene.play

    def tear_down(act):
        kept[act.act] = act
        real_tear_down(act)

    def hidden(act):                        # a card that has fully arrived is the one thing that hides the stage
        card = act._card
        return card is not None and card.backdrop in act.mobjects and card.backdrop.get_fill_opacity() == 1.0

    def empty(act):                         # no panel to be seen: a running clock moves nothing then
        return not any(panel.presence > 0.0 for panel in act.stage.panels.values())

    def play(act, *args, **kwargs):         # (Scene.wait goes through play as well)
        if act.stage is None:
            return real_play(act, *args, **kwargs)
        before, was_hidden, was_empty = act.stage.clock.get_value(), hidden(act), empty(act)
        real_play(act, *args, **kwargs)
        if not (was_hidden and hidden(act)):
            moved = act.stage.clock.get_value() > before
            (moves if moved else stalls).append((act.act, round(act.now, 2), act._caption_text))
            if was_empty or empty(act):     # one set of panels must hand over to the next within one stretch
                stalls.append((act.act, round(act.now, 2), "the stage is empty"))

    argv = ["--act", "all", "--stills-only", "--quality", "draft", *argv, "--out", str(out), "--media-dir", str(out / "media")]
    said, errors = io.StringIO(), io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(errors):
        patch.setattr(cli.ActScene, "tear_down", tear_down)
        patch.setattr(cli.ActScene, "play", play)
        status = cli.main(argv)
    assert status == 0 and errors.getvalue() == "", errors.getvalue()
    assert not list(out.glob("*.mp4"))
    record = json.loads((out / "beats" / f"{cli.output_stem(cli.parse_args(argv))}.json").read_text())
    return record, kept, stalls, len(moves)


@pytest.fixture(scope="module")
def default_cut(tmp_path_factory):
    return stills_of([], tmp_path_factory.mktemp("default"))


def check_the_record(record, out, pace):
    """What must hold of any cut: the acts in order, every still lint-clean, every caption up long enough to read."""
    assert [act["act"] for act in record["acts"]] == ["hook", "1", "2", "3", "4", "5"]
    start = 0.0
    for act in record["acts"]:
        assert act["start"] == pytest.approx(start, abs=1e-3)                   # acts follow one another exactly
        start += act["seconds"]
        assert len(act["beats"]) >= 3 and len(act["captions"]) >= 3
        for beat in act["beats"]:
            assert beat["lint"] == [], (act["act"], beat["name"], beat["lint"])
            assert (out / beat["still"]).is_file()
            assert act["start"] <= beat["seconds"] <= act["start"] + act["seconds"]
        for caption in act["captions"]:
            shown = caption["end"] - caption["start"]
            assert shown >= cli.reading_time(caption["text"], pace) - 0.05, (act["act"], caption["text"], shown)
        for card in act["cards"]:
            assert act["start"] <= card["in"] < card["out"] <= act["start"] + act["seconds"]
            covered = [c["text"] for c in act["captions"] if c["start"] < card["in"] < c["end"]]
            assert covered == [], (act["act"], covered)
    assert [len(act["cards"]) for act in record["acts"]] == [0, 0, 0, 0, 0, 1]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)


def check_the_stills(record, kept, lines, hz, step):
    """Each still of a fault, or of a cure, is taken where the model says it shows; and what is painted is the model's."""
    by_act = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    said = {act["act"]: {c["text"]: c for c in act["captions"]} for act in record["acts"]}
    fast = cli.fast_speed(lines, hz)
    assert fast == 2.0 * lines == cli.fast_speed(lines, 1000.0)                 # two pictures a second, whatever --hz is

    def lit(apart, start, length):          # the moments a comb works the signal out at, in a stretch, with the dot lit
        start %= apart.repeat               # (between two of them it reads off a straight line, which cuts the corner of a step)
        t = apart.times[(apart.times >= start) & (apart.times < start + length)]
        return t[np.asarray(apart.signal.scan.beam_on(t))]

    def error(apart, signal, clock):        # the most the brightness a comb takes is out by, anywhere on that line
        t = lit(apart, np.floor(clock), 1.0)
        assert t.size > 20 * signal.cycles
        return float(np.abs(apart.brightness(t) - signal.level(t)).max())

    # The opening: the simple way's picture first; the words arrive, then the comb takes over, and by the still every
    # row has been painted again.
    hook, beats = kept["hook"], by_act["hook"]
    b = hook.built
    assert hook.speed == fast and b.signal.film.rows == lines - 1
    asked = said["hook"][cli.Hook.CURE]["start"]
    told = beats["a comb filter"]
    assert b.switch.at >= told["clock"] + (asked - told["seconds"]) * fast + 0.3 * fast
    assert beats["where appendix B ended"]["clock"] < b.switch.at and told["clock"] >= b.switch.at + lines
    assert hook.stage.way.chips["comb"].lit

    # Act 1: appendix B's picture, every line like the last; each still on a whole line that is compared with the
    # line before it, and the stills of the two ripples taken with the dot on a patch of color.
    act, beats = kept["1"], by_act["1"]
    b = act.built
    slow = ("two lines", "upside down", "built in", "add", "take away", "stripes cancel")
    assert list(beats)[:len(slow)] == list(slow)
    for name in slow:
        clock = beats[name]["clock"]
        assert act.full_line(clock) and float(b.line.compared(clock)) == -1.0, name
        assert error(b.line, b.signal, clock) < 1e-6, name                     # the line comb is exact on this picture
    for name in ("upside down", "add"):
        assert float(b.signal.ripple(beats[name]["clock"])[0]) > 20.0, name
    assert error(b.simple, b.signal, beats["two lines"]["clock"]) > 15.0        # and the simple way is not
    assert act.stage.left.paint == b.simple.rgb and act.stage.right.paint == b.line.rgb
    assert act.stage.sent.paint == b.signal.rgb
    assert act.speed == fast and act.stage.left.presence == 1.0 and act.stage.two.presence == 0.0

    # Act 2: patches with a top and a bottom. The fault is shown on the top line of a patch, where the line comb is
    # out by half a ripple; the cure on a top line too, where the 2D comb leans on the line below, and is exact.
    act, beats = kept["2"], by_act["2"]
    b = act.built
    top, bottom = b.signal.film.patch_rows
    assert 0 < top < bottom < lines - 1 and b.signal.film.lean == 0.0 and b.signal.film.frames == 1
    edge = beats["an edge"]["clock"]
    assert act.kind(edge) == "top" and edge < b.cure.at
    assert b.line.compared(edge) == -1.0                                        # held against the line before, which is plain
    assert 20.0 < error(b.line, b.signal, edge) < 32.0                          # half a ripple (and a little more where colors meet)
    cured = beats["the more alike neighbor"]["clock"]
    assert act.kind(cured) == "top" and cured >= b.cure.at + 0.9
    assert b.two.compared(cured) == 1.0 and b.line.compared(cured) == -1.0      # the new thing: it looks at the line below
    assert error(b.two, b.signal, cured) < 1e-6 and error(b.two, b.signal, edge) < 1e-6
    assert act.stage.left.paint == b.line.rgb and act.stage.right.paint == b.two.rgb
    assert act.speed == fast and act.stage.right.presence == 1.0 and act.stage.two2.presence == 0.0

    # Act 3: stripes that lean. The 2D comb is left with the simple way on them; one picture back, the match is exact.
    act, beats = kept["3"], by_act["3"]
    b = act.built
    assert b.signal.film.lean == comb.LEAN and b.signal.film.frames == 1
    z0, z1 = b.signal.film.zone
    for name in ("leaning stripes", "no neighbor alike"):
        clock = beats[name]["clock"]
        assert act.full_line(clock) and clock < b.back.at, name
        stripes = np.floor(clock) + cli.phase_of_x(np.linspace(z0 + 0.06, z1 - 0.06, 50))
        assert np.all(b.two.weights(stripes)[:, 3] > 0.99), name                # nothing to lean on but the simple way
        assert error(b.two, b.signal, clock) > 15.0, name
    for name in ("one picture earlier", "upside down again"):
        clock = beats[name]["clock"]
        assert act.full_line(clock) and clock >= b.back.at + 0.9, name
        assert float(b.three.compared(clock)) == -lines and error(b.three, b.signal, clock) < 1e-6, name
    assert float(b.signal.ripple(beats["upside down again"]["clock"])[0]) > 20.0
    assert act.stage.left.paint == b.two.rgb and act.stage.right.paint == b.three.rgb and act.speed == fast

    # Acts 4 and 5: the patches slide, and every still is taken while they are sliding.
    for name in ("4", "5"):
        act, beats = kept[name], by_act[name]
        b = act.built
        path = b.signal.film.path
        assert path == comb.slide(step) and b.signal.film.lean == comb.LEAN and act.speed == fast
        for beat in beats.values():
            if beat["caption"] in cli.Act5.CARD_WORDS:
                continue
            frame = b.signal.frame_of(beat["clock"])
            assert path[frame] != path[frame - 1] and path[frame - 1] != path[frame - 2], (name, beat["name"])
            assert beat["clock"] % lines > lines - 1                            # with the whole picture just painted
    act, b = kept["4"], kept["4"].built
    assert act.stage.left.paint == b.signal.rgb and act.stage.right.paint == b.three.rgb
    picture = lit(b.three, np.floor(by_act["4"]["a mess"]["clock"] / lines) * lines, lines)
    mess = np.abs(b.three.brightness(picture) - b.signal.level(picture))
    assert mess.max() > 30.0 and (mess > 1.0).mean() < 0.25                      # a mess, and only where something moved
    act, b = kept["5"], kept["5"].built
    assert act.stage.left.paint == b.three.rgb and act.stage.right.paint == b.adaptive.rgb
    mended = np.abs(b.adaptive.brightness(picture) - b.signal.level(picture))
    assert mended.mean() < mess.mean()                                          # better on that picture,
    loop = lit(b.three, 0.0, b.three.repeat)                                    # and over the whole slide, out and back, by far
    out_by = lambda apart: float(np.abs(apart.brightness(loop) - b.signal.level(loop)).mean())     # noqa: E731
    assert out_by(b.adaptive) < 0.5 * out_by(b.three)
    assert act.stage.map.presence == 1.0 and act.stage.key.presence == 1.0 and act.stage.left.presence == 0.0
    # The still that says where each way is used is taken on the way back, with all three ways on the map.
    moved = by_act["5"]["moved"]["clock"]
    path = b.signal.film.path
    assert path[b.signal.frame_of(moved)] < path[b.signal.frame_of(moved) - 1]
    ways = b.adaptive.weights(lit(b.adaptive, np.floor(moved / lines) * lines, lines)).mean(axis=0)
    assert ways[0] > 0.5 and ways[1] + ways[2] > 0.1
    # (The simple way is on the map only if the patches slide far enough to cover the stripes and uncover them again.)
    reach = b.signal.film.patches(0)[0][0] - max(path) < b.signal.film.zone[1]
    assert ways[3] > 0.03 or not reach
    return reach
    assert by_act["5"]["choosing"]["seconds"] < by_act["5"]["the map"]["seconds"]


# -------------------------------------------------------------------- help

def test_help_prints_the_file_header(capsys):
    status, out, _ = run(["--help"], capsys)
    assert status == 0
    assert out.strip() == cli.__doc__.strip()
    assert "USAGE" in out and "EXAMPLES" in out


def test_header_documents_every_option():
    for action in cli.build_parser()._actions:
        for flag in action.option_strings:
            if flag.startswith("--"):
                assert flag in cli.__doc__, f"{flag} is missing from the header"
    assert cli.DEFAULT_OUT in cli.__doc__


def test_defaults():
    args = cli.parse_args([])
    assert (args.lines, args.hz, args.pace, args.act, args.frames, args.quality) == (15, 0.5, 1.5, "all", 10, "high")
    assert (args.ripples, args.step, args.out) == (36.5, 0.08, "/wintmp/analog_video/blog/comb_filters")
    assert cli.parse_args(ODD).ripples == 34.5 and cli.parse_args(ODDER).step == 0.04
    assert cli.VIDEO_TITLE == "Comb filters: telling color from detail"
    assert cli.VIDEO_SUBTITLE == "Analog video from the ground up \u00b7 Appendix C"
    assert args.frames == len(comb.slide())                                     # the capstone: once across and back


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "16"], "odd"),
    (["--lines", "13"], "from 15 to 63"),
    (["--lines", "65"], "from 15 to 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--ripples", "36"], "a whole number and a half"),
    (["--ripples", "61.5"], "from 34.5 to 60.5"),
    (["--step", "0"], "more than 0 and at most 0.1"),
    (["--step", "0.2"], "more than 0 and at most 0.1"),
    (["--step", "nan"], "step must be a number"),
    (["--frames", "0"], "1 or more"),
    (["--jobs", "many"], "whole number"),
    (["--act", "9"], "invalid choice"),
])
def test_bad_arguments_are_refused_with_a_reason(argv, reason, capsys):
    status, out, err = run(argv, capsys)
    assert status == 2
    assert reason in err
    assert "usage:" in err
    assert out == ""                                                        # nothing was rendered or announced


def test_unwritable_output_folder_fails_before_rendering(tmp_path, capsys):
    blocker = tmp_path / "a_file"
    blocker.write_text("not a folder")
    target = blocker / "out"                                                # cannot be created: its parent is a file
    media = tmp_path / "media"
    status, _, err = run(["--act", "capstone", "--quality", "draft", "--out", str(target), "--media-dir", str(media)],
                         capsys)
    assert status == 1
    assert str(target) in err and "cannot write" in err
    assert not media.exists()                                               # Manim was never started


def test_file_names_say_what_is_not_the_default():
    stem = lambda *argv: cli.output_stem(cli.parse_args(list(argv)))        # noqa: E731
    assert stem() == "comb_filters"
    assert stem("--act", "capstone") == "comb_filters_capstone"
    assert stem("--act", "3", "--hz", "1") == "comb_filters_act3_hz1"
    assert stem("--ripples", "36.5", "--step", "0.08", "--lines", "15") == "comb_filters"
    assert stem("--act", "4", "--step", "0.05", "--pace", "2", "--quality", "medium") == "comb_filters_act4_pace2_step0.05_medium"
    assert stem(*ODD, "--lines", "21") == "comb_filters_lines21_ripples34.5_step0.1"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--frames", "2", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "comb_filters_capstone_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 15                              # two pictures at two a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(1.0) and beats["lines"] == 15 and beats["hz"] == 0.5
    assert (beats["ripples"], beats["step"]) == (36.5, 0.08)
    assert len(beats["beats"]) == 2 and all(beat["lint"] == [] for beat in beats["beats"])


# ---------------------------------------------------------------- the acts

def test_the_default_cut_is_lint_clean_readable_and_tells_the_story_in_the_viewer_s_words(default_cut, tmp_path_factory):
    record, kept, _, _ = default_cut
    out = Path(kept["hook"].s.out)
    check_the_record(record, out, pace=1.5)
    assert check_the_stills(record, kept, lines=15, hz=0.5, step=0.08)             # all three ways are on the default cut's map
    assert 240 <= record["seconds"] <= 375                                      # the default cut: about four to six minutes
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = {word.strip(".,:;?!'\u2026").lower() for text in captions for word in text.split()}
    assert not NEVER_SAID & words
    assert not any("colour" in text or "neighbour" in text for text in captions)
    assert sum("ripple" in text for text in captions) >= 5 and any("upside down" in text for text in captions)
    assert any(cli.REAL_RIPPLES in text for text in captions) and any("525" in text for text in captions)
    # No caption says a comb corrects timing, sees ahead, or puts back detail that was not sent.
    assert not any(word in text.lower() for text in captions for word in ("look ahead", "looks ahead", "adds detail", "sharper"))
    # The two doors out, one caption each, said over the card.
    assert sum("Part 3" in text for text in captions) == 1 and sum("Appendix D" in text for text in captions) == 1
    assert set(cli.Act5.CARD_WORDS) <= set(captions) and captions[-len(cli.Act5.CARD_WORDS):] == list(cli.Act5.CARD_WORDS)

    # Each engineers' name is first said in the last caption of the act that has shown the thing, and not before.
    last = {act["act"]: act["captions"][-1]["text"] for act in record["acts"]}
    first_said = lambda name: next(text for text in captions if name in text)   # noqa: E731
    assert first_said("line comb") == last["1"] and first_said("2D") == last["2"] and first_said("3D") == last["3"]
    act5 = [c["text"] for c in record["acts"][-1]["captions"]]
    assert first_said("adaptive") in act5 and act5.index(first_said("adaptive")) == len(act5) - len(cli.Act5.CARD_WORDS) - 1
    assert "comb filter" in captions[1] and not any(name in captions[0] for name in ("comb", "2D", "3D"))
    # On screen too: a heading names a kind of comb only in an act after the one that named it.
    for act_name, earlier in (("1", ()), ("2", ("line comb",)), ("3", ("line comb", "2D comb")),
                              ("4", ("line comb", "2D comb", "3D comb")), ("5", ("line comb", "2D comb", "3D comb"))):
        headings = [item.mobject.original_text for panel in kept[act_name].stage.panels.values()
                    for item in panel.lint_items() if item.name.endswith("heading0")]
        assert headings, act_name
        for heading in headings:
            named = [name for name in ("line comb", "2D comb", "3D comb", "adaptive") if name in heading]
            assert set(named) <= set(earlier), (act_name, heading)


def test_the_clock_never_stands_still_while_the_stage_is_showing(default_cut):
    _, _, stalls, moves = default_cut
    assert stalls == []                     # captions, cards and curtains all come and go over a running picture
    assert moves > 60                       # and the check really was watching: every act plays many stretches


@pytest.mark.parametrize("lines, hz, pace, sizes", [(21, 2.0, 1.0, ODD), (15, 0.25, 2.0, ODDER)])
def test_the_acts_hold_at_other_settings(lines, hz, pace, sizes, tmp_path):
    argv = ["--lines", str(lines), "--hz", str(hz), "--pace", str(pace), *sizes]
    record, kept, stalls, _ = stills_of(argv, tmp_path)
    check_the_record(record, tmp_path, pace)
    check_the_stills(record, kept, lines, hz, step=float(sizes[-1]))
    assert stalls == []
    assert (record["lines"], record["hz"], record["pace"], record["ripples"]) == (lines, hz, pace, float(sizes[1]))


def test_pace_stretches_how_long_each_sentence_and_the_card_stay_up(tmp_path, capsys):
    found = {}
    for pace in (1.0, 2.0):
        argv = ["--act", "5", "--pace", str(pace), "--stills-only", "--quality", "draft",
                "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
        status, _, err = run(argv, capsys)
        assert status == 0 and err == ""
        found[pace] = json.loads((tmp_path / "beats" / f"{cli.output_stem(cli.parse_args(argv))}.json").read_text())
    brisk, slow = found[1.0], found[2.0]
    assert [c["text"] for c in brisk["captions"]] == [c["text"] for c in slow["captions"]]
    for a, b in zip(brisk["captions"], slow["captions"]):
        assert b["end"] - b["start"] >= 1.9 * cli.reading_time(a["text"], 1.0) - 0.05
    card = lambda record: record["cards"][0]["out"] - record["cards"][0]["in"]          # noqa: E731
    assert card(slow) > 1.8 * card(brisk) and slow["seconds"] > 1.6 * brisk["seconds"]


# ------------------------------------------------------- nothing may flash

@pytest.fixture(scope="module")
def flashes():
    spec = importlib.util.spec_from_file_location("flashes", FLASHES)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def small(image: np.ndarray, most: int = 160) -> np.ndarray:
    """A screen's picture as a frame for the flash check: its colors, averaged down to at most `most` pixels across."""
    rgb = image[..., :3].astype(float)
    step = max(1, rgb.shape[1] // most)
    rows, cols = rgb.shape[0] // step * step, rgb.shape[1] // step * step
    rgb = rgb[:rows].reshape(rows // step, step, rgb.shape[1], 3).mean(1)
    rgb = rgb[:, :cols].reshape(rgb.shape[0], cols // step, step, 3).mean(2)
    return np.clip(np.rint(rgb), 0, 255).astype(np.uint8)


@pytest.mark.parametrize("act, seconds, shimmering", [
    ("hook", 3.0, "crt"),         # the simple way's false color, which swaps from one picture to the next
    ("1", 3.0, "left"),           # the same, beside a line comb's picture
    ("3", 3.0, "left"),           # a 2D comb left with the simple way on leaning stripes
    ("4", 5.0, "right"),          # a 3D comb on a moving picture: its mess changes with every picture
    ("5", 5.0, "left"),           # the same, a map, and the adaptive comb's picture: once across and back
])
def test_whole_pictures_run_fast_never_flash(flashes, act, seconds, shimmering):
    lines = 15
    with tempconfig({"pixel_height": 480, "pixel_width": 854}):                 # (smaller screens: quicker, and the same pictures)
        built = cli.ACTS[act].build(lines, color.CYCLES, comb.STEP)
        stage = scene.PanelStage(built.panels, period=lines, clock=2.0 * lines)
    screens = [stage.panels[name] for name in (*built.fast, *built.also) if hasattr(stage.panels[name], "image")]
    assert len(screens) >= (1 if act == "hook" else 2)
    for name, panel in stage.panels.items():
        panel.set_presence(1.0 if panel in screens else 0.0)
    speed = cli.fast_speed(lines, 0.5)
    stage.lines_per_second = speed
    stage.exposure.set_value(exposure_for(speed / FPS))
    frames = [[] for _ in screens]
    for n in range(round(seconds * FPS)):
        stage.seek(2.0 * lines + n * speed / FPS)
        for shot, screen in zip(frames, screens):
            shot.append(small(screen.image.pixel_array))
    # Each screen is put through the check as if it filled the frame: stricter than the finished video's check.
    for shot, screen in zip(frames, screens):
        assert flashes.flashing(shot, FPS) == [], screen.name
    # Nothing stands still: the dot's sweep goes on changing every screen from one frame to the next.
    for shot in frames:
        steps = [int(np.abs(a.astype(int) - b.astype(int)).max()) for a, b in zip(shot[1:], shot[:-1])]
        assert min(steps) >= 3
    # And what differs from one picture to the next is still there to be seen, on the screen that has the fault.
    at_speed = np.array(frames[[screen.name for screen in screens].index(shimmering)][-2 * FPS:], dtype=float)
    whole = at_speed.reshape(4, FPS // 2, *at_speed.shape[1:]).mean(axis=1)        # one frame for each picture's worth
    assert np.abs(np.diff(whole, axis=0)).max() > 25
