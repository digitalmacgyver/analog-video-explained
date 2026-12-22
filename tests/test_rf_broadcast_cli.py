"""The broadcast appendix's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from manim import config

import rf_broadcast as cli
from avlib import layout, rf
from avlib import rf_layout as rl
from avlib import rf_panels as rp

ODD = ["--cycles", "12", "--swing", "0.3"]


def narration_script():
    """The module that builds the narration script, which lives beside the article."""
    path = Path(cli.__file__).resolve().parents[1] / "blogs" / "rf_broadcast" / "build_script.py"
    spec = importlib.util.spec_from_file_location("rf_build_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def keep_acts(monkeypatch):
    """Arrange to be handed each act as it finishes: returns the dict they collect in, by act name."""
    kept = {}
    real = cli.ActScene.tear_down

    def tear_down(act):
        kept[act.act] = act
        real(act)

    monkeypatch.setattr(cli.ActScene, "tear_down", tear_down)
    return kept


def watch_for_stalls(monkeypatch):
    """Arrange to note every stretch an act plays: returns (stalls, moves), lists of (act, time, caption)."""
    stalls, moves = [], []

    def hidden(scene):                      # a card that has fully arrived is the one thing that hides the stage
        card = scene._card
        return card is not None and card.backdrop in scene.mobjects and card.backdrop.get_fill_opacity() == 1.0

    real = cli.ActScene.play

    def play(scene, *args, **kwargs):       # (Scene.wait goes through play as well)
        if scene.stage is None:
            return real(scene, *args, **kwargs)
        before, was_hidden = scene.stage.clock.get_value(), hidden(scene)
        real(scene, *args, **kwargs)
        if not (was_hidden and hidden(scene)):
            moved = scene.stage.clock.get_value() > before
            (moves if moved else stalls).append((scene.act, round(scene.now, 2), scene._caption_text))

    monkeypatch.setattr(cli.ActScene, "play", play)
    return stalls, moves


def screen_rows(still, rows=8):
    """The small screen in a still: for each full row, its brightness sampled across the picture, left to right."""
    from PIL import Image
    image = np.asarray(Image.open(still).convert("L"), dtype=float)
    height, width = image.shape
    to_px = lambda x: (x + layout.FRAME_W / 2) / layout.FRAME_W * width      # noqa: E731
    left, right = int(round(to_px(rl.PICTURE.left))), int(round(to_px(rl.PICTURE.right)))
    out = []
    for row in range(1, rows - 1):
        y = int((layout.FRAME_H / 2 - rl.row_axis(rows)(row)) / layout.FRAME_H * height)
        out.append(image[y, left:right])
    return out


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


def test_defaults():
    args = cli.parse_args([])
    assert (args.lines, args.hz, args.pace, args.act, args.frames, args.quality) == (9, 0.5, 1.5, "all", 2, "high")
    assert (args.cycles, args.swing) == (30.0, 0.1)
    assert args.out == "/wintmp/analog_video/blog/rf_broadcast"
    assert cli.parse_args(ODD).cycles == 12.0 and cli.parse_args(["--cycles", "8", "--swing", "0.3"]).swing == 0.3
    assert cli.VIDEO_SUBTITLE == "Analog video from the ground up \u00b7 Appendix E"


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--cycles", "7"], "8 or more and at most 60"),
    (["--cycles", "61"], "8 or more and at most 60"),
    (["--cycles", "lots"], "cycles must be a number"),
    (["--swing", "0"], "more than 0 and at most 0.3"),
    (["--swing", "0.4"], "more than 0 and at most 0.3"),
    (["--frames", "0"], "1 or more"),
    (["--jobs", "many"], "whole number"),
    (["--act", "5"], "invalid choice"),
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
    assert stem() == "rf_broadcast"
    assert stem("--act", "capstone") == "rf_broadcast_capstone"
    assert stem("--act", "3", "--hz", "1") == "rf_broadcast_act3_hz1"
    assert stem("--cycles", "30", "--swing", "0.1") == "rf_broadcast"
    assert stem("--act", "hook", "--cycles", "20", "--pace", "2", "--quality", "medium") == "rf_broadcast_hook_pace2_cycles20_medium"
    assert stem(*ODD, "--lines", "13") == "rf_broadcast_lines13_cycles12_swing0.3"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "rf_broadcast_capstone_lines5_hz2.5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # one picture: 5 lines at 2.5 a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5
    assert (beats["cycles"], beats["swing"]) == (30.0, 0.1)
    assert beats["beats"] and all(beat["lint"] == [] for beat in beats["beats"])


# ---------------------------------------------------------------- the acts

FORBIDDEN = {"sideband", "sidebands", "spectrum", "modulation", "modulated", "modulate", "heterodyne", "demodulate",
             "demodulation", "detector", "amplitude", "frequency", "frequencies", "envelope", "bandwidth", "vestigial",
             "tv", "vcr", "rf", "fm", "beam"}


def words_of(texts):
    return {word.strip(".,:;?!'\u2026()").lower() for text in texts for word in text.split()}


@pytest.mark.parametrize("lines, hz, pace, sizes", [(9, 0.5, 1.5, []), (5, 2.5, 1.0, ODD)])
def test_every_act_is_lint_clean_every_caption_can_be_read_and_nothing_stands_still(lines, hz, pace, sizes, tmp_path,
                                                                                    capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    stalls, moves = watch_for_stalls(monkeypatch)
    argv = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", str(lines), "--hz", str(hz),
            "--pace", str(pace), *sizes, "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, out, err = run(argv, capsys)
    assert status == 0 and err == ""
    assert not list(tmp_path.glob("*.mp4"))
    assert stalls == []                     # captions, cards and curtains all come and go over a running picture
    assert len(moves) > 60                  # and the check really was watching: every act plays many stretches
    args = cli.parse_args(argv)
    record = json.loads((tmp_path / "beats" / f"{cli.output_stem(args)}.json").read_text())
    assert [act["act"] for act in record["acts"]] == ["hook", "1", "2", "3", "4"]
    start = 0.0
    for act in record["acts"]:
        assert act["start"] == pytest.approx(start, abs=1e-3)                   # acts follow one another exactly
        start += act["seconds"]
        assert len(act["beats"]) >= 3 and len(act["captions"]) >= 3
        for beat in act["beats"]:
            assert beat["lint"] == [], (act["act"], beat["name"], beat["lint"])
            assert (tmp_path / beat["still"]).is_file()
            assert act["start"] <= beat["seconds"] <= act["start"] + act["seconds"]
        for caption in act["captions"]:
            shown = caption["end"] - caption["start"]
            assert shown >= cli.reading_time(caption["text"], pace) - 0.05, (act["act"], caption["text"], shown)
        for card in act["cards"]:
            assert act["start"] <= card["in"] < card["out"] <= act["start"] + act["seconds"]
            covered = [c["text"] for c in act["captions"] if c["start"] < card["in"] < c["end"]]
            assert covered == [], (act["act"], covered)
    assert [len(act["cards"]) for act in record["acts"]] == [0, 1, 0, 0, 0]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    default = not sizes
    assert 180 <= record["seconds"] <= 300 or not default                       # the default cut runs three to five minutes
    if default:                                                                 # the narration script covers the default cut
        assert narration_script().build(record)[1] == []
    assert any("slowed down enormously" in text for act in record["acts"] for text in
               (caption["text"] for caption in act["captions"]))                # the toy carrier is owned up to on screen

    # Words a newcomer has, and one name for each thing: on the captions and on everything the stages label.
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    labels = [item.mobject.original_text for act in kept.values() for item in act.stage.lint_items() if item.kind == "text"]
    assert not FORBIDDEN & words_of(captions), FORBIDDEN & words_of(captions)
    assert not FORBIDDEN & words_of(labels), FORBIDDEN & words_of(labels)
    assert sum("carrier" in text for text in captions) >= 8
    assert any("megahertz" in text for text in captions) and any("MHz is megahertz" in text for text in labels)
    assert any("next appendix" in text for text in captions[-2:])               # the one door out, at the very end

    def clock_at(act, name, seconds):       # every act runs at a steady speed
        beat = next(b for b in act["beats"] if b["name"] == name)
        return beat["clock"] + (seconds - beat["seconds"]) * hz

    by_act = {act["act"]: act for act in record["acts"]}
    beat = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    said = {act["act"]: act["captions"] for act in record["acts"]}

    # Act 1: the carrier is plain until the words say the signal takes hold of it; by the outline's still it follows fully.
    act1 = kept["1"]
    hold = next(c for c in said["1"] if "strength" in c["text"])
    assert act1.follow_at >= clock_at(by_act["1"], "a plain wave", hold["start"])
    assert float(act1.carrier.depth(beat["1"]["a plain wave"]["clock"])) == 0.0
    assert float(act1.carrier.depth(beat["1"]["the outline"]["clock"])) == 1.0
    assert act1.stage.carrier.outline_shown == 1.0
    assert all(panel.presence == 1.0 for panel in act1.stage.panels.values())

    # Act 2: the strips give way to the dial; the tuner starts on channel 2 and is slid to 4 after the words say so.
    act2 = kept["2"]
    assert all(act2.stage.panels[name].presence == 0.0 for name in rp.AIR_STRIPS)
    assert all(act2.stage.panels[name].presence == 1.0 for name in (*rp.AIR_DIAL, "air"))
    slide = next(c for c in said["2"] if "Slide" in c["text"])
    assert act2.tune_at >= clock_at(by_act["2"], "the tuner", slide["start"])
    assert act2.tuner.channel(beat["2"]["the tuner"]["clock"]) == 2
    assert act2.tuner.station(beat["2"]["another station"]["clock"]).channel == 4
    assert beat["2"]["another station"]["clock"] >= act2.tune_end

    # Act 3: both sides are shown before the words say one is cut; at the end every part of the map is showing.
    act3 = kept["3"]
    inside = rf.channel_bands()
    cut = next(c for c in said["3"] if "cut off" in c["text"])
    assert act3.cut_at >= clock_at(by_act["3"], "both sides", cut["start"])
    assert act3.picture(beat["3"]["both sides"]["clock"]) == inside["both sides"]
    assert act3.picture(beat["3"]["one side cut"]["clock"]) == inside["picture"]
    chart = act3.stage.panels["map"]
    assert all(chart.shown(key) == 1.0 for key in ("picture", "picture carrier", "color", "sound carrier", "width", "sound gap"))
    assert act3.tuner.channel(act3.stage.clock.get_value()) == 4                # the slot the map says it is

    # Act 4: channel 2 first (part 1's picture), then another, then the recorder on channel 3, each given time to be painted.
    act4 = kept["4"]
    field = lines / 2
    assert act4.tuner.station(beat["4"]["the signal again"]["clock"]).channel == 2
    (at5, end5, ch5), (at3, end3, ch3) = act4.tunes
    assert (ch5, ch3) == (5, rf.RECORDER_CHANNEL)
    assert beat["4"]["another picture"]["clock"] >= end5 + field - 1e-6
    assert act4.tuner.station(beat["4"]["another picture"]["clock"]).channel == 5
    recorder = next(c for c in said["4"] if "recorder" in c["text"])
    assert act4.recorder.since >= clock_at(by_act["4"], "another picture", recorder["start"])
    assert float(act4.recorder.power(beat["4"]["another picture"]["clock"])) == 0.0     # not on the air until then
    assert at3 >= act4.recorder.since + act4.recorder.ramp                      # on the air first, then tuned in
    assert act4.tuner.station(beat["4"]["on channel 3"]["clock"]) is act4.recorder
    assert beat["4"]["on channel 3"]["clock"] >= end3 + field - 1e-6
    assert all(panel.presence == 1.0 for panel in act4.stage.panels.values())


def test_pace_stretches_how_long_each_sentence_and_each_card_stays_up(tmp_path, capsys):
    found = {}
    for pace in (1.0, 2.0):
        argv = ["--act", "1", "--hz", "2", "--pace", str(pace), "--stills-only", "--quality", "draft",
                "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
        assert run(argv, capsys)[0] == 0
        record = json.loads((tmp_path / "beats" / f"{cli.output_stem(cli.parse_args(argv))}.json").read_text())
        assert record["pace"] == pace
        found[pace] = record
    brisk, slow = found[1.0], found[2.0]
    assert [c["text"] for c in slow["captions"]] == [c["text"] for c in brisk["captions"]]    # the same story,
    assert slow["seconds"] > 1.6 * brisk["seconds"]                                           # told more slowly
    card = {pace: record["cards"][0]["out"] - record["cards"][0]["in"] for pace, record in found.items()}
    assert card[2.0] > 1.8 * card[1.0]


def test_jobs_render_acts_side_by_side_with_the_same_result(tmp_path, capsys):
    common = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5", *ODD]
    one, two = tmp_path / "one", tmp_path / "two"
    assert run([*common, "--out", str(one), "--media-dir", str(tmp_path / "m1")], capsys)[0] == 0
    status, out, _ = run([*common, "--jobs", "2", "--out", str(two), "--media-dir", str(tmp_path / "m2")], capsys)
    assert status == 0
    name = f"beats/{cli.output_stem(cli.parse_args(common))}.json"
    assert "cycles12_swing0.3" in name                                      # the jobs were told the sizes too
    assert json.loads((two / name).read_text()) == json.loads((one / name).read_text())
    assert sorted(p.name for p in (tmp_path / "m2").iterdir()) == sorted(f"job_{a}" for a in cli.ALL_ACTS)
    assert str(two / name) in out


# --------------------------------------------------- what the stills show

def test_the_television_shows_the_picture_of_whichever_station_is_tuned(tmp_path, capsys):
    status, _, _ = run(["--act", "4", "--stills-only", "--quality", "low", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads((tmp_path / "beats" / "rf_broadcast_act4_low.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}

    def brightest(name):                    # the row most recently painted: the one with the most light on it
        return max(screen_rows(tmp_path / beat[name]["still"]), key=lambda row: row.sum())

    ramp = brightest("the signal again")    # channel 2: part 1's picture, dark at the left to white at the right
    thirds = [part.mean() for part in np.array_split(ramp, 3)]
    assert thirds[0] < thirds[1] < thirds[2] and thirds[2] > 2 * thirds[0]
    post = brightest("on channel 3")        # the recorder: the tape chapters' white post on gray, in the middle
    left, middle, right = (part.mean() for part in np.array_split(post, 3))
    assert middle > 1.3 * left and middle > 1.3 * right and abs(left - right) < 0.35 * middle
    assert "channel 3" in beat["on channel 3"]["caption"]
