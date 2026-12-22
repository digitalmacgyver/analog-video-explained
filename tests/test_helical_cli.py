"""Chapter 2's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import json
import math
import subprocess

import numpy as np
import pytest
from manim import config

import helical_scan as cli
from avlib import layout
from avlib import tape_layout as tl

ODD = ["--drum", "0.7", "--tape", "1.25", "--stretch", "2", "--wobble", "0.05"]
ODDER = ["--drum", "0.8", "--tape", "3", "--stretch", "1.25", "--wobble", "0.2"]


def narration_script():
    """The module that builds the narration script, which lives beside the article."""
    import importlib.util
    from pathlib import Path
    path = Path(cli.__file__).resolve().parents[1] / "blogs" / "helical_scan_timing" / "build_script.py"
    spec = importlib.util.spec_from_file_location("helical_build_script", path)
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
    assert (args.drum, args.tape, args.stretch, args.wobble) == (0.5, 2.0, 1.5, 0.12)
    assert cli.parse_args(["--drum", "0.25", "--tape", "4", "--stretch", "3", "--wobble", "0.2"]).tape == 4.0


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--drum", "0"], "more than 0 and less than 1"),
    (["--drum", "1"], "more than 0 and less than 1"),
    (["--drum", "slow"], "drum must be a number"),
    (["--tape", "1"], "more than 1 and at most 4"),
    (["--tape", "5"], "more than 1 and at most 4"),
    (["--tape", "nan"], "tape must be a number"),
    (["--stretch", "1"], "more than 1 and at most 3"),
    (["--stretch", "3.5"], "more than 1 and at most 3"),
    (["--wobble", "0"], "more than 0 and at most 0.2"),
    (["--wobble", "0.3"], "more than 0 and at most 0.2"),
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
    assert stem() == "helical_scan"
    assert stem("--act", "capstone") == "helical_scan_capstone"
    assert stem("--act", "3", "--hz", "1") == "helical_scan_act3_hz1"
    assert stem("--drum", "0.5", "--tape", "2", "--stretch", "1.5", "--wobble", "0.12") == "helical_scan"
    assert stem("--act", "5", "--drum", "0.7", "--stretch", "2") == "helical_scan_act5_drum0.7_stretch2"
    assert stem("--act", "hook", "--wobble", "0.05", "--pace", "2", "--quality", "medium") == "helical_scan_hook_pace2_wobble0.05_medium"
    assert stem("--tape", "1.25", "--lines", "13") == "helical_scan_lines13_tape1.25"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "helical_scan_capstone_lines5_hz2.5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # one turn of the drum: 5 lines at 2.5 a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5
    assert (beats["drum"], beats["tape"], beats["stretch"], beats["wobble"]) == (0.5, 2.0, 1.5, 0.12)


# -------------------------------------------------------------- the stages

@pytest.mark.parametrize("drum, tape, stretch", [(0.5, 2.0, 1.5), (0.7, 1.25, 2.0), (0.8, 3.0, 1.25)])
def test_the_two_gauges_of_a_stage_put_normal_in_the_same_place(drum, tape, stretch):
    # Stacked gauges that put "normal" at different places make a marker at the same spot mean two different things.
    from avlib.tape import Deck
    machine = cli.machine_panels(Deck(4.5), 9, gauges=True, tape_factor=tape)
    timing = cli.timing_panels(Deck(4.5), drum, stretch)
    for panels, second in ((machine, "tape_speed"), (timing, "tape_length")):
        first, second = panels["drum_speed"], panels[second]
        assert first.axis(1.0) == pytest.approx(second.axis(1.0))
        assert first.words["normal"].get_center()[0] == pytest.approx(second.words["normal"].get_center()[0])
        assert first.box.left < first.axis(1.0) < first.box.right
    if (drum, tape, stretch) == (0.5, 2.0, 1.5):                                # at the default sizes every fault is named
        assert set(machine["tape_speed"].words) == {"normal", "double"}
        assert set(timing["drum_speed"].words) == {"normal", "half"} and set(timing["tape_length"].words) == {"normal", "1.5\u00d7"}


def test_the_drum_speed_gauge_quivers_with_the_small_errors():
    # "No machine holds its speeds perfectly" is said over this gauge: it has to show it.
    from avlib.tape import Deck
    deck = Deck(4.5)
    gauge = cli.timing_panels(deck, 0.5, 1.5)["drum_speed"]
    deck.wobble(10.0, cli.wobble_parts(0.12, 4.5, 10.0), ramp=1.0)
    gauge.refresh(5.0)
    assert gauge.marker.get_center()[0] == pytest.approx(gauge.axis(1.0))       # steady before the errors begin
    seen = []
    for tau in np.linspace(12.0, 21.0, 60):
        gauge.refresh(tau)
        seen.append(gauge.marker.get_center()[0])
    assert min(seen) < gauge.axis(0.97) and max(seen) > gauge.axis(1.03)


# ---------------------------------------------------------------- the acts

@pytest.mark.parametrize("lines, hz, pace, faults", [(9, 0.5, 1.5, []), (5, 2.5, 1.0, ODD), (13, 0.25, 2.0, ODDER)])
def test_every_act_is_lint_clean_and_every_caption_can_be_read(lines, hz, pace, faults, tmp_path, capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    argv = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", str(lines), "--hz", str(hz),
            "--pace", str(pace), *faults, "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, out, err = run(argv, capsys)
    assert status == 0 and err == ""
    assert not list(tmp_path.glob("*.mp4"))
    args = cli.parse_args(argv)
    record = json.loads((tmp_path / "beats" / f"{cli.output_stem(args)}.json").read_text())
    assert [act["act"] for act in record["acts"]] == ["hook", "1", "2", "3", "4", "5", "6"]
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
    assert [len(act["cards"]) for act in record["acts"]] == [0, 1, 0, 1, 0, 0, 0]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    default = not faults
    assert 330 <= record["seconds"] <= 510 or not default                       # the default cut runs five and a half to eight and a half minutes
    # One name for each thing: a stripe (not a track), the drum (not a scanner), the television (not a TV).
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = [word.strip(".,:;?!'\u2026").lower() for text in captions for word in text.split()]
    assert not {"track", "tracks", "scanner", "tv", "vcr", "beam", "jitter"} & set(words)
    assert sum("time base error" in text for text in captions) == 1             # the term is defined once, on screen
    if default:                                                                 # the narration script covers the default cut
        assert narration_script().build(record)[1] == []

    # Each fault leaves the machine exactly back in step.
    field = lines / 2
    deck4, end4 = kept["4"].deck, kept["4"].stage.clock.get_value()
    assert float(deck4.slip(end4)) >= 2 and float(deck4.slip(end4)) % 2 == 0    # each head back on its own stripes
    assert float(deck4.off_track(end4)) == pytest.approx(0.0, abs=1e-9)
    assert float(deck4.tape.at(end4)) == 1.0 and float(deck4.quality(end4)) == 1.0
    beat = {b["name"]: b for b in next(a for a in record["acts"] if a["act"] == "4")["beats"]}
    assert float(deck4.quality(beat["between stripes"]["clock"])) < 1.0         # that still really shows the signal breaking up
    assert float(deck4.quality(beat["back in step"]["clock"])) == 1.0
    deck5 = kept["5"].deck
    beat = {b["name"]: b for b in next(a for a in record["acts"] if a["act"] == "5")["beats"]}
    assert float(deck5.lag(beat["on the beat"]["clock"])) == pytest.approx(0.0)
    slow = beat["slow drum"]["clock"]
    assert float(deck5.drum.at(slow)) == pytest.approx(args.drum)
    # That still is taken before the plot's pen wraps: head and pen are in the same window, the head visibly behind.
    assert math.floor(float(deck5.travel(slow)) / tl.RULER_LINES + 1e-9) == math.floor(slow / tl.RULER_LINES + 1e-9)
    assert float(deck5.lag(slow)) > 0.5 * (1.0 - args.drum)
    behind = float(deck5.lag(beat["back on the beat"]["clock"]))                # whole windows late: one, or more if the words need longer
    assert behind / tl.RULER_LINES == pytest.approx(round(behind / tl.RULER_LINES)) and behind >= tl.RULER_LINES - 1e-9
    assert float(deck5.stretched(beat["stretched tape"]["clock"])) == pytest.approx(args.stretch)
    behind = float(deck5.lag(beat["on the beat again"]["clock"]))
    assert behind / tl.RULER_LINES == pytest.approx(round(behind / tl.RULER_LINES)) and behind >= 2 * tl.RULER_LINES - 1e-9
    late = [float(deck5.lag(t)) - behind for t in np.linspace(beat["time base error"]["clock"] - field, beat["time base error"]["clock"], 50)]
    assert max(late) > 0.5 * args.wobble and min(late) < -0.5 * args.wobble and max(map(abs, late)) <= args.wobble + 1e-9


@pytest.mark.parametrize("hz, pace", [(0.5, 1.5), (2.0, 1.5), (0.5, 4.0), (5.0, 1.0)])
def test_each_big_fault_of_act_5_outlasts_the_words_that_describe_it(hz, pace, tmp_path, capsys, monkeypatch):
    # The slow drum and the stretch are sized in lines. Run the toy faster, or leave the words up longer, and a fault
    # sized only to fill one window would be over while its caption was still being read.
    kept = keep_acts(monkeypatch)
    argv = ["--act", "5", "--stills-only", "--quality", "draft", "--hz", str(hz), "--pace", str(pace),
            "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, _, err = run(argv, capsys)
    assert status == 0 and err == ""
    record = json.loads((tmp_path / "beats" / f"{cli.output_stem(cli.parse_args(argv), '5')}.json").read_text())
    deck, window = kept["5"].deck, tl.RULER_LINES
    beat = {b["name"]: b for b in record["beats"]}
    said = {c["text"].split()[0]: c for c in record["captions"]}

    def read_by(caption, near):             # the model clock when `caption` has had its reading time; the act runs at a steady pace
        return beat[near]["clock"] + (caption["start"] + cli.reading_time(caption["text"], pace) - beat[near]["seconds"]) * hz

    back_at_full_speed = deck.drum.end
    assert back_at_full_speed >= read_by(said["Slow"], "slow drum") - 1e-6
    inside, outside = beat["stretched tape"]["clock"], beat["on the beat again"]["clock"]
    assert float(deck.stretched(inside)) > 1.0 and float(deck.stretched(outside)) == 1.0
    for _ in range(60):                     # the moment the head leaves the stretched tape
        middle = (inside + outside) / 2
        inside, outside = (middle, outside) if float(deck.stretched(middle)) > 1.0 else (inside, middle)
    assert outside >= read_by(said["Stretch"], "stretched tape") - 1e-6
    # Each still costs a whole number of windows, so the lines land on the beat again; at the default settings, one.
    first, both = float(deck.lag(beat["back on the beat"]["clock"])), float(deck.lag(beat["on the beat again"]["clock"]))
    assert first / window == pytest.approx(round(first / window)) and first >= window - 1e-9
    assert (both - first) / window == pytest.approx(round((both - first) / window)) and both - first >= window - 1e-9
    if (hz, pace) == (cli.DEFAULT_HZ, cli.DEFAULT_PACE):
        assert (first, both) == pytest.approx((window, 2 * window))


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


def test_pace_stretches_how_long_each_sentence_and_each_card_stays_up(tmp_path, capsys):
    found = {}
    for pace in (1.0, 2.0):
        argv = ["--act", "3", "--hz", "2", "--pace", str(pace), "--stills-only", "--quality", "draft",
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
    one, three = tmp_path / "one", tmp_path / "three"
    assert run([*common, "--out", str(one), "--media-dir", str(tmp_path / "m1")], capsys)[0] == 0
    status, out, _ = run([*common, "--jobs", "3", "--out", str(three), "--media-dir", str(tmp_path / "m3")], capsys)
    assert status == 0
    name = f"beats/{cli.output_stem(cli.parse_args(common))}.json"
    assert "drum0.7_tape1.25_stretch2_wobble0.05" in name                   # the jobs were told the fault sizes too
    assert json.loads((three / name).read_text()) == json.loads((one / name).read_text())
    assert sorted(p.name for p in (tmp_path / "m3").iterdir()) == sorted(f"job_{a}" for a in cli.ALL_ACTS)
    assert str(three / name) in out


def test_a_failed_job_is_reported_and_fails_the_run(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "ALL_ACTS", ("hook", "nonesuch"))
    monkeypatch.setitem(cli.ACTS, "nonesuch", cli.Hook)          # known here, but not to the job's own process
    status, _, err = run(["--act", "all", "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5", "--jobs", "2",
                          "--out", str(tmp_path / "o"), "--media-dir", str(tmp_path / "m")], capsys)
    assert status == 1
    assert "nonesuch" in err


# --------------------------------------------------- what the stills show

def post_centres(still, rows, picture=layout.PICTURE):
    """For each full row of the screen in a still: where the white post's middle is, 0 (left edge) to 1 (right)."""
    from PIL import Image
    image = np.asarray(Image.open(still).convert("L"), dtype=float)
    height, width = image.shape
    to_px = lambda x: (x + layout.FRAME_W / 2) / layout.FRAME_W * width     # noqa: E731
    left, right = int(round(to_px(picture.left))), int(round(to_px(picture.right)))
    centres = []
    for row in range(1, rows - 1):
        y = int((layout.FRAME_H / 2 - layout.row_axis(rows)(row)) / layout.FRAME_H * height)
        strip = image[y, left:right]
        white = np.flatnonzero(strip > 0.75 * strip.max())
        centres.append(float(white.mean() + 0.5) / (right - left))
    return centres


@pytest.mark.parametrize("lines", [5, 9])
def test_the_opening_picture_is_steady_and_then_wobbles(lines, tmp_path, capsys):
    status, _, _ = run(["--act", "hook", "--lines", str(lines), "--stills-only", "--quality", "low", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads(next((tmp_path / "beats").glob("*.json")).read_text())
    beat = {b["name"]: b for b in record["beats"]}
    steady = post_centres(tmp_path / beat["steady picture"]["still"], lines - 1)
    wobbling = post_centres(tmp_path / beat["wobbling"]["still"], lines - 1)
    assert max(steady) - min(steady) < 0.01 and abs(np.mean(steady) - 0.5) < 0.01
    assert max(wobbling) - min(wobbling) > 0.06                             # the post is visibly bent


def test_a_late_line_is_painted_to_the_right_by_exactly_its_lateness(tmp_path, capsys, monkeypatch):
    from avlib.raster import AE, AS, phase_of_x
    kept = keep_acts(monkeypatch)
    status, _, _ = run(["--act", "6", "--stills-only", "--quality", "medium", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads((tmp_path / "beats" / "helical_scan_act6_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    rows = 8
    straight = post_centres(tmp_path / beat["perfect timing"]["still"], rows)
    assert max(straight) - min(straight) < 0.01
    tv, clock = kept["6"].tv, beat["bent"]["clock"]
    bent = post_centres(tmp_path / beat["bent"]["still"], rows)
    expected = []
    for row in range(1, rows - 1):                                          # where the model says each row's post went
        span = next(s for s in tv.row_spans() if s.row == row)
        line = span.slot0 + tv.period * math.floor((clock - span.t1) / tv.period)
        expected.append(0.5 + float(tv.deck.lag(tv.deck.time_of(line + phase_of_x(0.5)))) / (AE - AS))
    assert bent == pytest.approx(expected, abs=0.012)
    assert max(bent) - min(bent) > 0.08
    # The whole bent post can be seen at once: the rows of the pass before last have not faded to nothing.
    from PIL import Image
    image = np.asarray(Image.open(tmp_path / beat["bent"]["still"]).convert("L"), dtype=float)
    height, width = image.shape
    left = int((layout.PICTURE.left + layout.FRAME_W / 2) / layout.FRAME_W * width)
    right = int((layout.PICTURE.right + layout.FRAME_W / 2) / layout.FRAME_W * width)
    brightest = [image[int((layout.FRAME_H / 2 - layout.row_axis(rows)(row)) / layout.FRAME_H * height), left:right].max()
                 for row in range(1, rows - 1)]
    assert min(brightest) > 60, brightest
    assert record["captions"][-1]["text"].endswith("part 3.")
    # Part 1 said the sync pulse tells the dot when to go back. Before a late line is shown landing in the wrong place,
    # the act has to say why the television does not simply wait for it: sync steers its sweep only slowly.
    said = [caption["text"] for caption in record["captions"]]
    bridge = [i for i, text in enumerate(said) if "Sync pulses" in text and "slowly" in text]
    assert len(bridge) == 1 and bridge[0] < next(i for i, text in enumerate(said) if "arrives late" in text)
    wobble = post_centres(tmp_path / beat["a wobble"]["still"], rows)       # and at full speed it is still bent
    assert max(wobble) - min(wobble) > 0.06
