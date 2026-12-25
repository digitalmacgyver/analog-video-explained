"""Appendix B1's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import json
import subprocess

import numpy as np
import pytest
from manim import config

import ntsc_color as cli
from avlib import color

ODD = ["--ripples", "34.5", "--slip", "0.25"]
ODDER = ["--ripples", "60.5", "--slip", "0.05"]
NEVER_SAID = {"quadrature", "vector", "vectors", "heterodyne", "spectrum", "subcarrier", "phase", "chroma", "luma",
              "chrominance", "luminance", "modulation", "frequency", "amplitude", "tv", "beam"}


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
    assert (args.lines, args.hz, args.pace, args.act, args.frames, args.quality) == (9, 0.5, 1.5, "all", 2, "high")
    assert (args.ripples, args.slip, args.out) == (36.5, 0.1, "/wintmp/analog_video/blog/ntsc_color")
    assert cli.parse_args(ODD).ripples == 34.5 and cli.parse_args(ODDER).slip == 0.05      # the ends of each range
    assert cli.VIDEO_SUBTITLE == "Analog video from the ground up \u00b7 Appendix B1"


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--ripples", "36"], "a whole number and a half"),
    (["--ripples", "33.5"], "from 34.5 to 60.5"),
    (["--ripples", "61.5"], "from 34.5 to 60.5"),
    (["--ripples", "many"], "ripples must be"),
    (["--slip", "0"], "more than 0 and at most 0.25"),
    (["--slip", "0.3"], "more than 0 and at most 0.25"),
    (["--slip", "nan"], "slip must be a number"),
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
    assert stem() == "ntsc_color"
    assert stem("--act", "capstone") == "ntsc_color_capstone"
    assert stem("--act", "3", "--hz", "1") == "ntsc_color_act3_hz1"
    assert stem("--ripples", "36.5", "--slip", "0.1") == "ntsc_color"
    assert stem("--act", "5", "--slip", "0.2", "--pace", "2", "--quality", "medium") == "ntsc_color_act5_pace2_slip0.2_medium"
    assert stem(*ODD, "--lines", "13") == "ntsc_color_lines13_ripples34.5_slip0.25"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "ntsc_color_capstone_lines5_hz2.5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # one picture: 5 lines at 2.5 a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5
    assert (beats["ripples"], beats["slip"]) == (36.5, 0.1)
    assert beats["beats"] and all(beat["lint"] == [] for beat in beats["beats"])


# ---------------------------------------------------------------- the acts

@pytest.mark.parametrize("lines, hz, pace, sizes", [(9, 0.5, 1.5, []), (5, 2.5, 1.0, ODD), (13, 0.25, 2.0, ODDER)])
def test_every_act_is_lint_clean_and_every_caption_can_be_read(lines, hz, pace, sizes, tmp_path, capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    argv = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", str(lines), "--hz", str(hz),
            "--pace", str(pace), *sizes, "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, out, err = run(argv, capsys)
    assert status == 0 and err == ""
    assert not list(tmp_path.glob("*.mp4"))
    args = cli.parse_args(argv)
    record = json.loads((tmp_path / "beats" / f"{cli.output_stem(args)}.json").read_text())
    assert [act["act"] for act in record["acts"]] == ["hook", "1", "2", "3", "4", "5"]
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
    assert [len(act["cards"]) for act in record["acts"]] == [0, 0, 0, 0, 1, 0]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    default = not sizes
    assert 180 <= record["seconds"] <= 305 or not default                       # the default cut: three to five minutes
    # The viewer's words only: ripple, bigger, later, in step. The engineers' words stay in the article.
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = {word.strip(".,:;?!'\u2026").lower() for text in captions for word in text.split()}
    assert not NEVER_SAID & words
    assert not any("I and Q" in text or "colour" in text for text in captions)
    assert sum("ripple" in text for text in captions) >= 8 and any("burst" in text for text in captions)
    assert any("Appendix B2" in text for text in captions) and any("Appendix B3" in text for text in captions)

    by_act = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    said = {act["act"]: {c["text"]: c for c in act["captions"]} for act in record["acts"]}

    def clock_at(act, seconds, landmark):       # for an act that runs at a steady speed up to that still
        beat = by_act[act][landmark]
        return beat["clock"] + (seconds - beat["seconds"]) * hz

    # The opening: slow enough for the dot to be seen painting (a picture at full speed is a still picture), gray
    # first; the words arrive, the color comes in, and by the still every row has been painted again in full color.
    hook, beats0 = kept["hook"], by_act["hook"]
    scan = hook.signal.scan
    picture = scan.period
    assert hz <= hook.speed <= 2 * picture                                      # two pictures a second at the very most
    dark = "".join("-" if not on else "+" for on in scan.beam_on(np.arange(0.0, 2 * picture, 0.01)))
    longest = max(len(run) for run in dark.split("+")) * 0.01                   # lines with nothing lit, at the worst
    assert 1.0 < longest < 1.3 and longest / hook.speed < 0.2                   # too short to be taken for a pause
    assert float(hook.signal.gain(beats0["how bright"]["clock"])) == 0.0
    assert float(hook.signal.gain(hook.color_at)) == 0.0 and float(hook.signal.gain(hook.color_in)) == 1.0
    asked = said["hook"][cli.Hook.WHERE]["start"]
    told = beats0["color on the same wire"]
    assert hook.color_at >= told["clock"] + (asked - told["seconds"]) * hook.speed + 0.3 * hook.speed
    assert told["clock"] >= hook.color_in + picture
    for name, beat in beats0.items():       # and the dot is lit in every still
        assert bool(hook.signal.scan.beam_on(beat["clock"])), name

    # Act 1: the brightness is there first; the words about the ripple arrive, and then the color comes in.
    act1, beats1 = kept["1"], by_act["1"]
    signal = act1.signal
    assert float(signal.gain(beats1["brightness"]["clock"])) == 0.0
    assert float(signal.gain(beats1["a ripple on top"]["clock"])) == 1.0
    assert act1.color_at >= clock_at("1", said["1"][cli.Act1.ADDED]["start"], "a ripple on top") + 0.3 * hz
    assert signal.cycles == args.ripples and signal.picture_at(0.0) is color.BARS

    # Act 3: timing is taught on the picture that goes round the wheel, and then the bars come back.
    act3, beats3 = kept["3"], by_act["3"]
    assert act3.signal.picture_at(beats3["where the crest falls"]["clock"]) is color.WHEEL
    assert beats3["later and later"]["clock"] < beats3["where the crest falls"]["clock"] < act3.bars_at
    assert act3.signal.picture_at(beats3["the bars again"]["clock"]) is color.BARS
    assert act3.bars_at >= clock_at("3", said["3"][cli.Act3.BARS_AGAIN]["start"], "the bars again") + 0.3 * hz
    assert act3.stage.closeup.presence == 1.0 and act3.stage.names.presence == 1.0

    # Act 4: what the television paints comes from the signal, by the simple separator; it ends too fast to follow.
    act4 = kept["4"]
    assert isinstance(act4.apart, color.SimpleSeparator) and act4.apart.signal is act4.signal
    assert act4.signal.scan.rows == lines - 1
    assert act4.stage.painted.paint == act4.apart.rgb and act4.stage.big.paint == act4.apart.rgb
    assert act4.stage.sent.paint == act4.signal.rgb
    assert act4.speed >= 4 * lines and act4.stage.big.presence == 1.0 and act4.stage.wire.presence == 0.0

    # Act 5: the words arrive, then the ripple slips: late by the still named for it, early by the next.
    act5, beats5 = kept["5"], by_act["5"]
    assert act5.slip_at >= clock_at("5", said["5"][act5.slip_caption]["start"], "late") + 0.3 * hz
    assert float(act5.signal.late(beats5["late"]["clock"])) >= 0.9 * args.slip
    assert float(act5.signal.late(beats5["early"]["clock"])) <= -0.9 * args.slip
    for name in ("late", "early"):          # and the dot is in mid-line for both stills, so the row and the close-up show it
        assert bool(act5.signal.scan.beam_on(beats5[name]["clock"])), name
    assert act5.signal.picture_at(0.0) is color.FLAT


def test_the_clock_never_stands_still_while_the_stage_is_showing(tmp_path, capsys, monkeypatch):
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
    status, _, _ = run(["--act", "all", "--stills-only", "--quality", "draft", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    assert stalls == []                     # captions, cards and curtains all come and go over a running picture
    assert len(moves) > 60                  # and the check really was watching: every act plays many stretches


def test_pace_stretches_how_long_each_sentence_and_the_card_stay_up(tmp_path, capsys):
    found = {}
    for pace in (1.0, 2.0):
        argv = ["--act", "4", "--hz", "2", "--pace", str(pace), "--stills-only", "--quality", "draft",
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


def test_the_captions_fit_whatever_the_slip(tmp_path):
    for slip in (0.05, 0.1, 0.125, 0.2, 0.25):
        text = cli.Act5.slip_words(slip)
        assert "of a cycle" in text and len(text) <= 78, text
    assert cli.Act5.slip_words(0.1) == "Here the ripple arrives a tenth of a cycle late, then as far early."
    assert np.isclose(cli.SIZES["slip"], 0.1)
