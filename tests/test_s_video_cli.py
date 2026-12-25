"""Appendix B3's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import json
import subprocess

import pytest
from manim import config

import s_video as cli
from avlib import color, svideo
from avlib import svideo_panels as sp

ODD = ["--ripples", "34.5", "--picture", "1"]
ODDER = ["--ripples", "60.5", "--picture", "12"]
NEVER_SAID = {"luma", "chroma", "luminance", "chrominance", "subcarrier", "phase", "bandwidth", "crosstalk", "digital",
              "rgb", "red", "blue", "frequency", "modulation", "amplitude", "tv", "beam", "sharper", "resolution"}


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
    """Arrange to be told of every stretch of any act in which the clock stood still with the stage in view."""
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
    assert cli.DEFAULT_OUT in cli.__doc__ and "viz/s_video_project_plan.md" in cli.__doc__


def test_defaults():
    args = cli.parse_args([])
    assert (args.lines, args.hz, args.pace, args.act, args.frames, args.quality) == (9, 0.5, 1.5, "all", 2, "high")
    assert (args.ripples, args.picture, args.out) == (36.5, 4.0, "/wintmp/analog_video/blog/s_video")
    assert cli.parse_args(ODD).ripples == 34.5 and cli.parse_args(ODDER).picture == 12.0
    assert cli.VIDEO_SUBTITLE == "Analog video from the ground up \u00b7 Appendix B3"
    assert cli.VIDEO_TITLE == "Color and brightness: S-Video"
    assert cli.ALL_ACTS == ("hook", "1", "2", "3", "4", "5") and set(cli.ACTS) == set(cli.ACT_CHOICES) - {"all"}


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--ripples", "36"], "a whole number and a half"),
    (["--ripples", "61.5"], "from 34.5 to 60.5"),
    (["--picture", "0.2"], "0.5 or more and at most 60"),
    (["--picture", "100"], "0.5 or more and at most 60"),
    (["--picture", "nan"], "picture must be a number"),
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
    assert stem() == "s_video"
    assert stem("--act", "capstone") == "s_video_capstone"
    assert stem("--act", "3", "--hz", "1") == "s_video_act3_hz1"
    assert stem("--ripples", "36.5", "--picture", "4") == "s_video"
    assert stem("--act", "5", "--picture", "2", "--pace", "2", "--quality", "medium") == "s_video_act5_pace2_picture2_medium"
    assert stem(*ODD, "--lines", "13") == "s_video_lines13_ripples34.5_picture1"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "s_video_capstone_lines5_hz2.5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # one picture: 5 lines at 2.5 a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5
    assert (beats["ripples"], beats["picture"]) == (36.5, 4.0)
    assert beats["beats"] and all(beat["lint"] == [] for beat in beats["beats"])


# ---------------------------------------------------------------- the acts

def whole_video(argv, tmp_path, capsys):
    """Run every act as stills only and return what the timing file says, having checked what holds for any setting."""
    argv = ["--act", "all", "--stills-only", "--quality", "draft", *argv, "--out", str(tmp_path),
            "--media-dir", str(tmp_path / "media")]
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
        assert len(act["beats"]) >= 3 and len(act["captions"]) >= 3 and act["cards"] == []
        for beat in act["beats"]:
            assert beat["lint"] == [], (act["act"], beat["name"], beat["lint"])
            assert (tmp_path / beat["still"]).is_file()
            assert act["start"] <= beat["seconds"] <= act["start"] + act["seconds"]
        for caption in act["captions"]:
            shown = caption["end"] - caption["start"]
            assert shown >= cli.reading_time(caption["text"], args.pace) - 0.05, (act["act"], caption["text"], shown)
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    return args, record


@pytest.mark.parametrize("lines, hz, pace, sizes", [(9, 0.5, 1.5, []), (5, 2.5, 1.0, ODD)])
def test_every_act_is_lint_clean_and_shows_what_the_model_says(lines, hz, pace, sizes, tmp_path, capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    args, record = whole_video(["--lines", str(lines), "--hz", str(hz), "--pace", str(pace), *sizes], tmp_path, capsys)
    if not sizes:
        assert 170 <= record["seconds"] <= 255                                  # the default cut: three to four minutes
    # The viewer's words only: brightness, color, ripple, wire. The engineers' words stay in the article.
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = {word.strip(".,:;?!'\u2026").lower() for text in captions for word in text.split()}
    assert not NEVER_SAID & words
    assert not any("colour" in text or "more detail" in text for text in captions)
    assert sum("composite" in text for text in captions) == 1                   # the one-wire signal's name, given once
    lettered = [text for text in captions if {"Y", "C"} & {word.strip(".,:;?!") for word in text.split()}]
    assert len(lettered) == 1 and "lettered Y" in lettered[0] and " C," in lettered[0]      # the letters on equipment, once
    assert sum("S-Video" in text for text in captions) >= 2 and any("Appendix D" in text for text in captions)
    assert any("false color" in text for text in captions) and any("dots" in text for text in captions)
    assert any(f"{svideo.BURST_VOLTS:.3f} volt" in text for text in captions)   # the size on screen is the model's

    by_act = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    said = {act["act"]: {c["text"]: c for c in act["captions"]} for act in record["acts"]}

    def clock_at(name, seconds, landmark):      # for an act that runs at one steady speed
        beat = by_act[name][landmark]
        return beat["clock"] + (seconds - beat["seconds"]) * kept[name].speed

    for name, act in kept.items():              # no screen is ever run faster than is safe to watch
        assert act.speed <= sp.FASTEST * lines + 1e-9, name
        assert act.signal.cycles == args.ripples and act.signal.scan.rows == lines - 1
    for name in ("1", "2", "3", "4"):           # the plots' acts run at --hz, and no still is of a line of vertical sync
        assert kept[name].speed == min(hz, sp.FASTEST * lines)
        assert all(kept[name].full_line(beat["clock"]) for beat in by_act[name].values()), name

    # The opening: false color first; the words arrive, the cable changes, and by the still every row has been
    # painted again. The dot is lit in every still.
    hook, beats0 = kept["hook"], by_act["hook"]
    assert hook.speed == min(max(hz, cli.Hook.SPEED), sp.FASTEST * lines)
    assert isinstance(hook.feed.way_at(beats0["false color"]["clock"]), color.SimpleSeparator)
    assert hook.feed.changes == (hook.change_at,) and isinstance(hook.feed.way_at(hook.change_at), color.TwoWires)
    assert hook.change_at >= clock_at("hook", said["hook"][cli.Hook.GONE]["start"], "a different cable") + 0.3 * hook.speed
    assert beats0["a different cable"]["clock"] >= hook.change_at + lines
    assert all(bool(hook.signal.scan.beam_on(beat["clock"])) for beat in beats0.values())
    assert hook.stage.crt.paint == hook.feed.rgb

    # Act 1: the two are apart; the words arrive, and then they slide together into exactly the sum.
    act1, beats1 = kept["1"], by_act["1"]
    assert float(act1.mix.amount(beats1["the color"]["clock"])) == 0.0
    assert float(act1.mix.amount(beats1["added together"]["clock"])) == 1.0
    assert act1.mix.at >= clock_at("1", said["1"][cli.Act1.ADDED]["start"], "added together") + 0.3 * act1.speed
    assert act1.mix.over >= 2.0 and act1.mix.over / act1.speed >= 2.0           # slow enough to follow: two seconds at least
    # The words are up no more than a second before it begins. And it begins with a line that paints a whole row:
    # where the picture has enough of them in a row, every line it takes and the one after are such lines, so the
    # two are never seen sliding together over a line of vertical sync.
    assert act1.mix.at <= clock_at("1", said["1"][cli.Act1.ADDED]["start"], "added together") + 1.0 * act1.speed
    run = 3 if (lines, hz) == (9, 0.5) else 1
    assert act1.mix.over == (2.0 if run == 3 else 3.0 * hz)
    assert all(act1.full_line(act1.mix.at + n) for n in range(run))
    assert beats1["added together"]["clock"] >= act1.mix.done                   # the still: a line written since they were one
    assert act1.stage.one.presence == 1.0 and act1.stage.one.amount == 1.0 and act1.stage.painted.presence == 0.0

    # Act 2: the television has only the sum, and what it paints is the simple separator's guess at it.
    act2 = kept["2"]
    assert act2.feed.changes == () and isinstance(act2.feed.way_at(0.0), color.SimpleSeparator)
    assert act2.feed.way_at(0.0).signal is act2.signal and act2.stage.painted.paint == act2.feed.rgb
    shown = {name: panel.presence for name, panel in act2.stage.panels.items()}
    assert shown == {"sent": 1.0, "painted": 1.0, "bright": 0.0, "taken_bright": 1.0, "col": 0.0, "taken_col": 1.0,
                     "plug": 0.0, "one": 1.0}

    # Act 3: the words arrive, then the cable changes; by the last still every row has been painted from two wires.
    act3, beats3 = kept["3"], by_act["3"]
    assert act3.feed.changes == (act3.change_at,) and isinstance(act3.feed.way_at(act3.change_at), color.TwoWires)
    assert isinstance(act3.feed.way_at(beats3["only for the one wire"]["clock"]), color.SimpleSeparator)
    assert act3.change_at >= clock_at("3", said["3"][cli.Act3.NEVER]["start"], "two wires") + 0.3 * act3.speed
    assert beats3["nothing to pull apart"]["clock"] >= act3.change_at + lines
    shown = {name: panel.presence for name, panel in act3.stage.panels.items()}
    assert shown == {"sent": 1.0, "painted": 1.0, "bright": 1.0, "taken_bright": 0.0, "col": 1.0, "taken_col": 0.0,
                     "plug": 0.0, "one": 0.0}
    assert act3.stage.bright.heading.original_text == sp.WIRE_1 and act3.stage.col.heading.original_text == sp.WIRE_2

    # Act 4: two wires throughout, and the plug between them.
    act4 = kept["4"]
    assert act4.feed.changes == () and isinstance(act4.feed.way_at(0.0), color.TwoWires)
    assert act4.stage.plug.presence == 1.0 and act4.stage.one.presence == 0.0 and act4.stage.col.presence == 1.0

    # Act 5: one picture, two cables; then the right-hand set is handed a picture that was on one wire first, and
    # then two wires again. Each change comes after its words, and each still shows a whole picture since.
    act5, beats5 = kept["5"], by_act["5"]
    assert act5.speed == min(max(hz, lines / args.picture), sp.FASTEST * lines)
    left, right = act5.stage.left, act5.stage.right
    assert isinstance(act5.simple, color.SimpleSeparator) and left.paint == act5.simple.rgb and right.paint == act5.feed.rgb
    assert act5.feed.changes == (act5.late_at, act5.back_at)
    ways = [act5.feed.way_at(beats5[name]["clock"]) for name in ("two wires", "cannot undo", "s video")]
    assert isinstance(ways[0], color.TwoWires) and isinstance(ways[1], svideo.Rewired) and isinstance(ways[2], color.TwoWires)
    assert ways[1].first is act5.simple and ways[0].signal is act5.signal
    assert act5.late_at >= clock_at("5", said["5"][cli.Act5.FIRST]["start"], "one wire first") + 0.3 * act5.speed
    assert act5.back_at >= clock_at("5", said["5"][cli.Act5.PAYS]["start"], "where it pays") + 0.3 * act5.speed
    assert beats5["one wire first"]["clock"] >= act5.late_at + lines
    assert beats5["where it pays"]["clock"] >= act5.back_at + lines
    assert all(bool(act5.signal.scan.beam_on(beat["clock"])) for beat in beats5.values())
    assert (act5.stage.two.presence, act5.stage.late.presence) == (1.0, 0.0)


def test_the_clock_never_stands_still_at_a_slow_leisurely_setting(tmp_path, capsys, monkeypatch):
    stalls, moves = watch_for_stalls(monkeypatch)
    args, record = whole_video(["--lines", "13", "--hz", "0.25", "--pace", "2.0", *ODDER], tmp_path, capsys)
    assert stalls == []                     # captions and curtains all come and go over a running picture
    assert len(moves) > 60                  # and the check really was watching: every act plays many stretches
    assert record["seconds"] > 250          # slower and more leisurely than the default cut


def test_pace_stretches_how_long_each_sentence_stays_up(tmp_path, capsys):
    found = {}
    for pace in (1.0, 2.0):
        argv = ["--act", "2", "--hz", "2", "--pace", str(pace), "--stills-only", "--quality", "draft",
                "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
        status, _, err = run(argv, capsys)
        assert status == 0 and err == ""
        found[pace] = json.loads((tmp_path / "beats" / f"{cli.output_stem(cli.parse_args(argv))}.json").read_text())
    brisk, slow = found[1.0], found[2.0]
    assert [c["text"] for c in brisk["captions"]] == [c["text"] for c in slow["captions"]]
    for a, b in zip(brisk["captions"], slow["captions"]):
        assert b["end"] - b["start"] >= 1.9 * cli.reading_time(a["text"], 1.0) - 0.05
    assert slow["seconds"] > 1.6 * brisk["seconds"]
