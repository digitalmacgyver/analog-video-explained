"""The color-under appendix's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from manim import config

import color_under as cli
from avlib import color_under as cu
from avlib import color_under_layout as cl
from avlib import color_under_panels as cp
from avlib import layout

ODD = ["--cycles", "8", "--swing", "2", "--weak", "0.3"]


def narration_script():
    """The module that builds the narration script, which lives beside the article."""
    path = Path(cli.__file__).resolve().parents[1] / "blogs" / "color_under" / "build_script.py"
    spec = importlib.util.spec_from_file_location("color_under_build_script", path)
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


def screen_rows(still, glass, rows):
    """A small screen in a still: for each full row, its brightness sampled across the picture, left to right."""
    from PIL import Image
    image = np.asarray(Image.open(still).convert("L"), dtype=float)
    height, width = image.shape
    picture = cl.picture_in(glass)
    to_px = lambda x: (x + layout.FRAME_W / 2) / layout.FRAME_W * width      # noqa: E731
    left, right = int(round(to_px(picture.left))), int(round(to_px(picture.right)))
    out = []
    for row in range(1, rows - 1):
        y = int((layout.FRAME_H / 2 - cl.row_axis(picture, rows)(row)) / layout.FRAME_H * height)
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
    assert (args.cycles, args.swing, args.weak) == (12.0, 3.0, 0.5)
    assert args.out == "/wintmp/analog_video/blog/color_under"
    odd = cli.parse_args(ODD)
    assert (odd.cycles, odd.swing, odd.weak) == (8.0, 2.0, 0.3)
    assert cli.VIDEO_SUBTITLE == "Analog video from the ground up \u00b7 Appendix D"
    assert "tape" in cli.VIDEO_TITLE and "color" in cli.VIDEO_TITLE


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--cycles", "5"], "6 or more and at most 30"),
    (["--cycles", "31"], "6 or more and at most 30"),
    (["--cycles", "lots"], "cycles must be a number"),
    (["--swing", "1"], "more than 1 and at most 4"),
    (["--swing", "4.5"], "more than 1 and at most 4"),
    (["--weak", "0"], "more than 0 and less than 1"),
    (["--weak", "1"], "more than 0 and less than 1"),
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
    assert stem() == "color_under"
    assert stem("--act", "capstone") == "color_under_capstone"
    assert stem("--act", "3", "--hz", "1") == "color_under_act3_hz1"
    assert stem("--cycles", "12", "--swing", "3", "--weak", "0.5") == "color_under"
    assert stem("--act", "hook", "--cycles", "20", "--pace", "2", "--quality", "medium") == "color_under_hook_pace2_cycles20_medium"
    assert stem(*ODD, "--lines", "13") == "color_under_lines13_cycles8_swing2_weak0.3"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "color_under_capstone_lines5_hz2.5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # one picture: 5 lines at 2.5 a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5
    assert (beats["cycles"], beats["swing"], beats["weak"]) == (12.0, 3.0, 0.5)
    assert beats["beats"] and all(beat["lint"] == [] for beat in beats["beats"])


# ---------------------------------------------------------------- the acts

# Engineers' words for what is shown, which a caption or a label must not lean on; and three things that must not be said.
FORBIDDEN = {"heterodyne", "heterodyned", "fm", "deviation", "sideband", "sidebands", "mixer", "down-convert",
             "down-converted", "downconvert", "luminance", "chrominance", "luma", "chroma", "modulation", "modulated",
             "modulate", "frequency", "frequencies", "amplitude", "bandwidth", "spectrum", "subcarrier",
             "compressed", "compress", "digitized", "digital", "channel", "channels", "tv", "vcr"}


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

    # Words a newcomer has: on the captions and on everything the stages label.
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    labels = [item.mobject.original_text for act in kept.values() for item in act.stage.lint_items() if item.kind == "text"]
    assert not FORBIDDEN & words_of(captions), FORBIDDEN & words_of(captions)
    assert not FORBIDDEN & words_of(labels), FORBIDDEN & words_of(labels)
    assert all(len(text) <= 80 for text in captions)
    assert sum("carrier" in text for text in captions) >= 5
    assert any("megahertz" in text for text in captions) and any("megahertz: millions of waves" in text for text in labels)
    assert any("exaggerated" in text for text in captions)                      # the toy carrier is owned up to on screen
    assert "appendix B3" in captions[-1] and "appendix A" in captions[-1]         # the two doors out, at the very end

    def clock_at(act, name, seconds):       # every act runs at a steady speed
        beat = next(b for b in act["beats"] if b["name"] == name)
        return beat["clock"] + (seconds - beat["seconds"]) * hz

    by_act = {act["act"]: act for act in record["acts"]}
    beat = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    said = {act["act"]: act["captions"] for act in record["acts"]}
    signal, tape = cu.signal_bands(), cu.tape_bands()

    def band_at(morph, act, name):
        return morph(beat[act][name]["clock"])

    # Act 1: the tape is good until the words say it is not; the carrier is plain until the words say the signal sets
    # its speed; and by the end every panel of the stage is showing.
    act1 = kept["1"]
    machine = act1.machine
    assert (machine.carrier.slow, machine.carrier.fast, machine.tape.weak) == (args.cycles, args.cycles * args.swing, args.weak)
    weak = next(c for c in said["1"] if "weak patch" in c["text"])
    assert act1.weak_at >= clock_at(by_act["1"], "as it is", weak["start"])
    assert float(machine.tape.depth(beat["1"]["as it is"]["clock"])) == 0.0
    assert float(machine.tape.depth(beat["1"]["a weak patch"]["clock"])) == 1.0
    follow = next(c for c in said["1"] if "faster for white" in c["text"])
    assert act1.follow_at >= clock_at(by_act["1"], "a plain carrier", follow["start"])
    assert float(machine.carrier.depth(beat["1"]["a plain carrier"]["clock"])) == 0.0
    assert float(machine.carrier.depth(beat["1"]["speed follows the signal"]["clock"])) == 1.0
    assert all(panel.presence == 1.0 for panel in act1.stage.panels.values())

    # Act 2: a studio machine's road first, a home recorder's after the words; the carrier bare, then with its room;
    # the brightness whole until the words say only part of it is carried.
    act2 = kept["2"]
    narrow = next(c for c in said["2"] if "narrow road" in c["text"])
    assert act2.narrow_at >= clock_at(by_act["2"], "a road", narrow["start"])
    assert band_at(act2.road, "2", "a road") == tape["studio road"]
    assert band_at(act2.road, "2", "a narrow road") == tape["road"]
    room = next(c for c in said["2"] if "room on each side" in c["text"])
    assert act2.grow_at >= clock_at(by_act["2"], "the carrier", room["start"])
    assert band_at(act2.room, "2", "the carrier") == tape["bare carrier"]
    assert band_at(act2.room, "2", "room on each side") == tape["brightness"]
    cut = next(c for c in said["2"] if "3 megahertz" in c["text"])
    assert act2.cut_at >= clock_at(by_act["2"], "room on each side", cut["start"])
    assert band_at(act2.kept, "2", "room on each side") == signal["brightness"]
    assert band_at(act2.kept, "2", "three megahertz") == signal["kept"]
    assert act2.stage.signal_map.shown("left out") == 1.0 and act2.stage.parts.presence == 0.0

    # Act 3: the color stays where it is until the words say it is slid; it ends on the tape at 40 times the line rate,
    # under the brightness; and only then is the name said.
    act3 = kept["3"]
    slide = next(c for c in said["3"] if "slid down" in c["text"])
    assert act3.slide_at >= clock_at(by_act["3"], "room at the slow end", slide["start"])
    assert band_at(act3.under, "3", "in the way") == signal["color kept"]
    assert band_at(act3.under, "3", "slid down") == tape["color"]
    assert band_at(act3.under, "3", "slid down").centre == pytest.approx(cu.COLOR_UNDER_MHZ)
    named = [c for c in captions if "color under" in c]
    assert len(named) == 1
    name = next(c for c in said["3"] if "color under" in c["text"])
    assert name["start"] >= beat["3"]["slid down"]["seconds"]
    assert not any("color under" in text.lower() for text in labels)        # nor is it on any label or title before then
    assert not any("color under" in act.title.lower() for act in kept.values())
    chart = act3.stage.tape_map
    assert all(chart.shown(key) == 1.0 for key in ("road", "brightness", "carrier", "color", "color name"))
    assert chart.shown("empty") == 0.0 and act3.stage.parts.presence == 1.0 and not act3.stage.parts.joins

    # Act 4: the color comes back up the way it went, after the words say so, and ends where a television expects it.
    act4 = kept["4"]
    back = next(c for c in said["4"] if "slid back up" in c["text"])
    assert act4.back_at >= clock_at(by_act["4"], "brightness read", back["start"])
    assert band_at(act4.back, "4", "brightness read") == tape["color"]
    home = band_at(act4.back, "4", "color slid back")
    ends = lambda band: (band.foot_low, band.low, band.high, band.foot_high)    # noqa: E731
    assert ends(home) == pytest.approx(ends(signal["color kept"])) and home.centre == pytest.approx(cu.COLOR_MHZ)
    assert act4.stage.parts.joins and act4.stage.parts.presence == 1.0
    assert all(act4.stage.signal_map.shown(key) == 1.0 for key in ("whole", "color whole", "brightness", "color"))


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
    assert card[2.0] > 1.7 * card[1.0]                                      # (its fades in and out do not stretch)


def test_jobs_render_acts_side_by_side_with_the_same_result(tmp_path, capsys):
    common = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5", *ODD]
    one, two = tmp_path / "one", tmp_path / "two"
    assert run([*common, "--out", str(one), "--media-dir", str(tmp_path / "m1")], capsys)[0] == 0
    status, out, _ = run([*common, "--jobs", "2", "--out", str(two), "--media-dir", str(tmp_path / "m2")], capsys)
    assert status == 0
    name = f"beats/{cli.output_stem(cli.parse_args(common))}.json"
    assert "cycles8_swing2_weak0.3" in name                                 # the jobs were told the sizes too
    assert json.loads((two / name).read_text()) == json.loads((one / name).read_text())
    assert sorted(p.name for p in (tmp_path / "m2").iterdir()) == sorted(f"job_{a}" for a in cli.ALL_ACTS)
    assert str(two / name) in out


# --------------------------------------------------- what the stills show

def test_the_weak_patch_dims_the_picture_recorded_as_it_is_and_not_the_one_read_from_the_carrier(tmp_path, capsys):
    status, _, _ = run(["--act", "1", "--stills-only", "--quality", "low", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads((tmp_path / "beats" / "color_under_act1_low.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    still = tmp_path / beat["read from the speed"]["still"]
    scan = cp.raster(9)
    a, b = (float(scan.beam_x(cu.PATCH[0] + 0.02)), float(scan.beam_x(cu.PATCH[1] - 0.02)))   # the patch, across the picture

    def brightest(glass):                   # the row most recently painted: the one with the most light on it
        return max(screen_rows(still, glass, 9), key=lambda row: row.sum())

    direct, read = brightest(cl.GLASS_DIRECT), brightest(cl.GLASS_READ)
    width = len(read)
    patch = slice(int(a * width) + 1, int(b * width) - 1)
    before = slice(int(0.15 * width), int(a * width) - 2)
    assert read[patch].mean() > 2.5 * direct[patch].mean()                 # dim where the tape is weak, recorded as it is
    assert direct[before].mean() == pytest.approx(read[before].mean(), rel=0.1)       # and the same picture elsewhere
    thirds = [part.mean() for part in np.array_split(read, 3)]             # read from the carrier: the whole ramp
    assert thirds[0] < thirds[1] < thirds[2]
