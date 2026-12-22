"""Chapter 3's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import json
import math
import subprocess

import numpy as np
import pytest
from manim import config

import time_base_corrector as cli
from avlib import layout
from avlib import tbc_layout as bl

ODD = ["--wobble", "0.05", "--store", "0.5", "--bigger", "2", "--slip", "0.6"]
ODDER = ["--wobble", "0.2", "--store", "2", "--bigger", "4", "--slip", "1.5"]


def narration_script():
    """The module that builds the narration script, which lives beside the article."""
    import importlib.util
    from pathlib import Path
    path = Path(cli.__file__).resolve().parents[1] / "blogs" / "time_base_correction" / "build_script.py"
    spec = importlib.util.spec_from_file_location("tbc_build_script", path)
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


def post_centres(still, rows, picture=layout.PICTURE, row_axis=layout.row_axis):
    """For each full row of a screen in a still: where the white post's middle is, 0 (left edge) to 1 (right).

    The post is the longest unbroken run of white in the row, so the ring
    that marks the dot, which may be lying across a row, is not taken for
    part of it. None for a row on which no post can be seen (it has been
    pushed off the screen).
    """
    from PIL import Image
    image = np.asarray(Image.open(still).convert("L"), dtype=float)
    height, width = image.shape
    to_px = lambda x: (x + layout.FRAME_W / 2) / layout.FRAME_W * width     # noqa: E731
    left, right = int(round(to_px(picture.left))), int(round(to_px(picture.right)))
    centres = []
    for row in range(1, rows - 1):
        y = int((layout.FRAME_H / 2 - row_axis(rows)(row)) / layout.FRAME_H * height)
        strip = image[y, left:right]
        white = np.flatnonzero(strip > 0.75 * strip.max())
        runs = np.split(white, np.flatnonzero(np.diff(white) > 1) + 1)
        post = max(runs, key=len)
        has_post = strip.max() > 1.8 * max(np.median(strip), 1.0)           # white stands well clear of the gray
        centres.append(float(post.mean() + 0.5) / (right - left) if has_post else None)
    return centres


def all_but_one(centres):
    """The rows' posts, leaving out the one furthest from the rest: the row the dot is on.

    That row may have only part of its post painted, or have the ring that
    marks the dot lying across its post.
    """
    middle = float(np.median(centres))
    return sorted(centres, key=lambda x: abs(x - middle))[:-1]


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
    assert (args.wobble, args.store, args.bigger, args.slip) == (0.12, 1.0, 3.0, 0.8)
    assert cli.parse_args(ODD).slip == 0.6 and cli.parse_args(ODDER).bigger == 4.0
    assert cli.parse_args(["--store", "0.5", "--bigger", "6", "--slip", "2.8"]).store == 0.5       # the ends of each range


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--wobble", "0"], "more than 0 and at most 0.2"),
    (["--wobble", "0.3"], "more than 0 and at most 0.2"),
    (["--store", "0.4"], "0.5 or more and at most 2"),
    (["--store", "2.5"], "0.5 or more and at most 2"),
    (["--store", "big"], "store must be a number"),
    (["--bigger", "7"], "at most 6"),
    (["--bigger", "nan"], "bigger must be a number"),
    (["--store", "2", "--bigger", "2"], "bigger must be more than 2.48"),        # the small store and room for the wobble
    (["--bigger", "1.4"], "bigger must be more than 1.48"),
    (["--slip", "0.6"], "slip must be more than 0.62"),                          # a store of 1 line would not run dry
    (["--slip", "1.4"], "less than 1.38"),                                       # a store of 3 lines would
    (["--slip", "0"], "slip must be a finite number greater than zero"),
    (["--slip", "far"], "slip must be a finite number"),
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
    assert stem() == "time_base_corrector"
    assert stem("--act", "capstone") == "time_base_corrector_capstone"
    assert stem("--act", "3", "--hz", "1") == "time_base_corrector_act3_hz1"
    assert stem("--wobble", "0.12", "--store", "1", "--bigger", "3", "--slip", "0.8") == "time_base_corrector"
    assert stem("--act", "4", "--bigger", "4", "--slip", "1.2") == "time_base_corrector_act4_bigger4_slip1.2"
    assert stem("--act", "hook", "--wobble", "0.05", "--pace", "2", "--quality", "medium") == "time_base_corrector_hook_pace2_wobble0.05_medium"
    assert stem(*ODD, "--lines", "13") == "time_base_corrector_lines13_wobble0.05_store0.5_bigger2_slip0.6"


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "time_base_corrector_capstone_lines5_hz2.5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # one picture: 5 lines at 2.5 a second, 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5
    assert (beats["wobble"], beats["store"], beats["bigger"], beats["slip"]) == (0.12, 1.0, 3.0, 0.8)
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
    assert [len(act["cards"]) for act in record["acts"]] == [0, 0, 0, 0, 1, 0, 0]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    default = not sizes
    assert 270 <= record["seconds"] <= 480 or not default                       # the default cut runs four and a half to eight minutes
    # One name for each thing: a store (not a buffer or a memory), the television (not a TV), a beat (not a clock).
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = [word.strip(".,:;?!'\u2026").lower() for text in captions for word in text.split()]
    assert not {"buffer", "memory", "tbc", "tv", "vcr", "beam", "jitter", "clock", "track", "sample", "samples"} & set(words)
    assert sum("time base corrector" in text for text in captions) >= 2         # named at the start and at the end
    if default:                                                                 # the narration script covers the default cut
        assert narration_script().build(record)[1] == []
    assert any("store" in text for text in captions[:len(captions) // 2])

    by_act = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    wobble, hold, big = args.wobble, args.store / 2, args.bigger / 2

    # Act 2: the store copes with the everyday wobble from the first frame to the last.
    act2, beats2 = kept["2"], by_act["2"]
    times = np.linspace(beats2["off the tape"]["clock"] - 6.0, act2.stage.clock.get_value(), 400)
    assert np.all(act2.store.lag(times) == 0.0)
    waiting = act2.store.waiting(times)
    assert waiting.min() >= hold - wobble - 1e-9 and waiting.max() <= hold + wobble + 1e-9
    assert waiting.max() - waiting.min() > wobble                               # and the waits really do differ

    # Act 3: the store runs dry at the still named for it, lets the lateness through, and ends half full again.
    act3, beats3 = kept["3"], by_act["3"]
    dry = beats3["run dry"]["clock"]
    assert bool(act3.store.dry(dry)) and float(act3.store.waiting(dry)) == 0.0
    assert float(act3.store.lag(dry)) == pytest.approx(float(act3.deck.lag(dry))) and float(act3.store.lag(dry)) > 0
    over3 = np.linspace(dry, act3.slip_start + act3.over, 80)                    # the rows painted meanwhile are out of
    assert max(act3.tv.bend(float(t)) for t in over3) > 0.05                     # place: the small screen's post is kinked
    assert not bool(act3.store.dry(beats3["half full"]["clock"]))
    end3 = act3.stage.clock.get_value()
    assert end3 >= act3.slip_start + act3.over
    assert float(act3.store.lag(end3)) == 0.0 and abs(float(act3.store.waiting(end3)) - hold) <= wobble + 1e-9

    # Act 4: the same slip, a bigger store: it drains but never runs dry, and nothing leaves late.
    act4, beats4 = kept["4"], by_act["4"]
    assert act4.over == pytest.approx(act3.over) and act4.store.room == args.bigger
    times = np.linspace(act4.slip_start - 3.0, act4.stage.clock.get_value(), 600)
    assert np.all(act4.store.lag(times) == 0.0) and act4.store.waiting(times).min() > 0
    peak = beats4["rides it out"]["clock"]
    assert float(act4.store.waiting(peak)) <= big - hold + 1e-9                  # that still shows it drained by more than
    #                                                                              the small store ever had in reserve
    assert act4.stage.clock.get_value() >= act4.slip_start + act4.over

    # Act 5: a scratch wipes out part of a line, again and again. The gap goes through the store as it came, on the
    # beat, until the corrector begins to patch; then a scratch across a sync pulse, which the corrector replaces.
    act5, beats5 = kept["5"], by_act["5"]
    store5, mended = act5.store, act5.store.mends_from
    assert store5.room == args.bigger
    sweep_of = lambda clock: bl.LINES * math.floor(clock / bl.LINES)             # noqa: E731
    drawn = lambda spans, clock: [(a, b) for a, b in spans(sweep_of(clock), clock)]      # noqa: E731
    whole = lambda spans, clock: all(sweep_of(clock) + 0.02 < a and b < clock - 0.02 for a, b in drawn(spans, clock))  # noqa: E731
    gap = beats5["a hole"]["clock"]
    assert beats5["a gap"]["clock"] < gap < mended < beats5["patched"]["clock"] < beats5["hardly shows"]["clock"]
    for clock in (beats5["a gap"]["clock"], gap):                                # each still shows a gap, whole, in both plots
        assert drawn(act5.deck.noise_spans, clock) and whole(act5.deck.noise_spans, clock)
        assert drawn(store5.noise_spans, clock) and whole(store5.noise_spans, clock)
        assert drawn(store5.patched_spans, clock) == []
    assert np.any(act5.tv.lost(np.linspace(gap - args.lines, gap, 600)))         # and the small screen has holes in it
    lost = np.array([np.mean(a + (b - a) * np.linspace(0, 1, 9)) % 1.0 for a, b in store5.noise_spans(gap - 9.0, gap)])
    assert np.all(np.abs(lost - 0.6) < 0.05)                                     # mid-line, across the post
    patched = beats5["patched"]["clock"]
    assert drawn(store5.patched_spans, patched) and whole(store5.patched_spans, patched)
    assert drawn(store5.noise_spans, patched) == []
    assert drawn(act5.deck.noise_spans, patched)                                 # off the tape the gap is there as ever
    shows = beats5["hardly shows"]["clock"]                                      # a whole picture painted since: no holes
    assert shows - args.lines >= mended and not np.any(act5.tv.lost(np.linspace(shows - args.lines, shows, 600)))
    fresh = beats5["fresh sync"]["clock"]
    coming, going = drawn(act5.deck.noise_spans, fresh), drawn(store5.patched_spans, fresh)
    assert coming and going and whole(act5.deck.noise_spans, fresh) and whole(store5.patched_spans, fresh)
    assert all(math.ceil(a) < b for a, b in going)                               # each takes in the start of a line: its sync pulse
    assert all(b - a < 0.25 for a, b in going) and drawn(store5.noise_spans, fresh) == []
    times = np.linspace(beats5["a gap"]["clock"] - 6.0, act5.stage.clock.get_value(), 500)
    assert np.all(store5.lag(times) == 0.0)                                      # and every line leaves on the beat throughout

    # Act 6: the signal is switched through the corrector while nothing is being painted, and a picture later
    # every row is in place.
    act6, beats6 = kept["6"], by_act["6"]
    act5, beats5 = act6, beats6
    tv, at = act5.tv, act5.switch_at
    assert bool(tv.in_vsync(at + 1e-6)) and bool(tv.in_vsync(at + cli.Act6.CALM))
    # The words that say so arrive just before it does, not a whole field before.
    said = next(c for c in record["acts"][6]["captions"] if "goes through the corrector" in c["text"])
    switch = beats6["bent"]["seconds"] + (at - beats6["bent"]["clock"]) / hz
    assert 0.3 <= switch - said["start"] <= 2.0, switch - said["start"]
    before = act5.deck.lag(np.linspace(beats5["bent"]["clock"] - act5.field, beats5["bent"]["clock"], 50))
    assert before.max() > 0.5 * wobble and before.min() < -0.5 * wobble         # still wobbling as that still is taken
    assert beats5["bent"]["clock"] < at < beats5["row by row"]["clock"] < beats5["in place"]["clock"]
    assert [tv.lateness(row, beats5["in place"]["clock"]) for row in range(tv.rows)] == pytest.approx([0.0] * tv.rows, abs=1e-9)
    # To the end, a second television fed straight from the same tape goes on wobbling beside the steady one.
    for name in ("side by side", "what it mends", "ending"):
        clock = beats5[name]["clock"]
        assert tv.bend(clock) == pytest.approx(0.0, abs=1e-9), name
        raw = act5.raw_tv.deck.lag(np.linspace(clock - act5.field, clock, 50))
        assert raw.max() - raw.min() > wobble, name
        assert act5.stage.panels["beside"].presence == 1.0, name
    assert float(act5.raw_tv.deck.lag(at - 3.0)) == pytest.approx(float(act5.deck.lag(at - 3.0)))    # the same tape
    if default:                                  # (run faster, the whole picture is repainted while the words are read)
        assert tv.bend(beats5["row by row"]["clock"]) > 0                        # part-way: some rows new, some old


@pytest.mark.parametrize("hz, pace", [(0.5, 1.5), (2.0, 1.5), (0.5, 4.0), (5.0, 1.0)])
def test_the_store_of_act_3_stays_dry_for_as_long_as_the_words_that_say_so(hz, pace, tmp_path, capsys, monkeypatch):
    # The slip is sized in lines. Run the toy faster, or leave the words up longer, and a slip of fixed length would
    # be over, and the store full again, while "the store has run dry" was still being read.
    kept = keep_acts(monkeypatch)
    argv = ["--act", "3", "--stills-only", "--quality", "draft", "--hz", str(hz), "--pace", str(pace),
            "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, _, err = run(argv, capsys)
    assert status == 0 and err == ""
    args = cli.parse_args(argv)
    record = json.loads((tmp_path / "beats" / f"{cli.output_stem(args, '3')}.json").read_text())
    act, store = kept["3"], kept["3"].store
    beat = {b["name"]: b for b in record["beats"]}
    said = {c["text"]: c for c in record["captions"]}

    def clock_at(seconds):                  # the act runs at a steady speed
        return beat["run dry"]["clock"] + (seconds - beat["run dry"]["seconds"]) * hz

    falling, dry = said[cli.Act3.FALLING], said[cli.Act3.DRY]
    assert act.slip_start >= clock_at(falling["start"]) + 0.3 * hz              # the words arrive, then the tape falls behind
    assert float(act.deck.lag(clock_at(falling["start"]))) == pytest.approx(-store.hold, abs=args.wobble + 1e-9)
    up, read = clock_at(dry["start"]), clock_at(dry["start"] + cli.reading_time(cli.Act3.DRY, pace))
    assert np.all(store.waiting(np.linspace(up, read, 60)) <= args.wobble + 1e-9)       # dry, give or take the wobble
    assert up <= beat["run dry"]["clock"] and bool(store.dry(beat["run dry"]["clock"]))
    assert np.all(act.deck.head_speed(np.linspace(act.slip_start, act.slip_start + act.over, 400)) > 0.2)   # never backward
    end = beat["filled again"]["clock"]
    assert end >= act.slip_start + act.over
    assert float(store.lag(end)) == 0.0 and abs(float(store.waiting(end)) - store.hold) <= args.wobble + 1e-9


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
        argv = ["--act", "4", "--hz", "2", "--pace", str(pace), "--stills-only", "--quality", "draft",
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
    assert "wobble0.05_store0.5_bigger2_slip0.6" in name                    # the jobs were told the sizes too
    assert json.loads((three / name).read_text()) == json.loads((one / name).read_text())
    assert sorted(p.name for p in (tmp_path / "m3").iterdir()) == sorted(f"job_{a}" for a in cli.ALL_ACTS)
    assert str(three / name) in out


# --------------------------------------------------- what the stills show

@pytest.mark.parametrize("lines", [5, 9])
def test_the_opening_picture_wobbles_and_then_holds_still(lines, tmp_path, capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    status, _, _ = run(["--act", "hook", "--lines", str(lines), "--stills-only", "--quality", "low", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads(next((tmp_path / "beats").glob("*.json")).read_text())
    beat = {b["name"]: b for b in record["beats"]}
    wobbling = post_centres(tmp_path / beat["wobbling"]["still"], lines - 1)
    steady = post_centres(tmp_path / beat["steady"]["still"], lines - 1)
    assert max(wobbling) - min(wobbling) > 0.06                             # the post is visibly bent
    assert max(steady) - min(steady) < 0.01 and abs(np.mean(steady) - 0.5) < 0.01
    said = {c["text"]: c for c in record["captions"]}
    through = next(c for text, c in said.items() if "time base corrector" in text)
    switch = beat["wobbling"]["seconds"] + (kept["hook"].switch_at - beat["wobbling"]["clock"]) / cli.ntsc.FH_HZ
    assert 0.0 <= switch - through["start"] <= 2.0                          # the words arrive, then the picture changes
    # A steady picture at full speed does not move. Under the last words the same tape, uncorrected, wobbles beside it.
    hook = kept["hook"]
    last = beat["make every line wait"]
    assert hook.stage.panels["beside"].presence == 1.0 and hook.stage.panels["path"].presence == 0.0
    raw = hook.raw_tv.deck.lag(np.linspace(last["clock"] - hook.field, last["clock"], 50))
    assert raw.max() - raw.min() > 0.12 and hook.tv.bend(last["clock"]) == pytest.approx(0.0, abs=1e-9)
    left = post_centres(tmp_path / last["still"], lines - 1)
    right = [x for x in post_centres(tmp_path / last["still"], lines - 1, picture=bl.BESIDE_PICTURE) if x is not None]
    assert max(left) - min(left) < 0.01 and max(right) - min(right) > 0.05


def test_the_small_screen_is_straight_while_the_store_copes_and_kinked_when_it_runs_dry(tmp_path, capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    for act in ("2", "3"):
        status, _, _ = run(["--act", act, "--stills-only", "--quality", "medium", "--out", str(tmp_path),
                            "--media-dir", str(tmp_path / "media")], capsys)
        assert status == 0
    small = {"picture": bl.PICTURE, "row_axis": bl.row_axis}
    rows = 8
    record = json.loads((tmp_path / "beats" / "time_base_corrector_act2_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    straight = all_but_one(post_centres(tmp_path / beat["in place"]["still"], rows, **small))
    assert max(straight) - min(straight) < 0.012 and abs(np.mean(straight) - 0.5) < 0.012
    record = json.loads((tmp_path / "beats" / "time_base_corrector_act3_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    # The rows painted while the store was dry are still on the screen as it fills again.
    kinked = [x for x in post_centres(tmp_path / beat["filling again"]["still"], rows, **small) if x is not None]
    assert kinked and max(kinked) > 0.6                                     # at least one row's post is well to the right
    back = all_but_one(post_centres(tmp_path / beat["filled again"]["still"], rows, **small))
    tv, clock = kept["3"].tv, beat["filled again"]["clock"]
    assert tv.bend(clock) == pytest.approx(0.0, abs=1e-9)                   # every row repainted since the slip
    assert max(back) - min(back) < 0.012


def test_a_gap_makes_holes_in_the_picture_until_the_corrector_patches_it(tmp_path, capsys):
    status, _, _ = run(["--act", "5", "--stills-only", "--quality", "medium", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads((tmp_path / "beats" / "time_base_corrector_act5_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    small = dict(picture=bl.PICTURE, row_axis=bl.row_axis)
    holes = post_centres(tmp_path / beat["a hole"]["still"], 8, **small)
    assert 1 <= holes.count(None) <= 3                                      # rows whose post has been wiped out
    for name in ("hardly shows", "fresh sync"):
        mended = post_centres(tmp_path / beat[name]["still"], 8, **small)
        assert None not in mended, name
        rest = all_but_one(mended)
        assert max(rest) - min(rest) < 0.012 and abs(np.mean(rest) - 0.5) < 0.012, name
    said = [c["text"] for c in record["captions"]]
    assert any("scratch" in text for text in said) and any("sync pulse" in text for text in said)


def test_the_card_gives_a_synchronizer_the_range_its_source_gives(tmp_path, capsys, monkeypatch):
    # "A correction range of one field or one frame" (Ampex 1986, p.92): not "any amount".
    seen = []
    real = cli.overlay.TableCard
    monkeypatch.setattr(cli.overlay, "TableCard", lambda *args, **kwargs: seen.append(args) or real(*args, **kwargs))
    status, _, _ = run(["--act", "4", "--stills-only", "--quality", "draft", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0 and len(seen) == 1
    rows = seen[0][2]
    assert rows[2] == ("A studio corrector of 1985", "32 lines", "28 lines in all")
    assert rows[3] == ("A frame synchronizer", "a whole picture", "a whole picture in all")


def test_the_last_act_straightens_the_post_row_by_row(tmp_path, capsys):
    status, _, _ = run(["--act", "6", "--stills-only", "--quality", "medium", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads((tmp_path / "beats" / "time_base_corrector_act6_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    rows = 8
    bent = post_centres(tmp_path / beat["bent"]["still"], rows)
    assert max(bent) - min(bent) > 0.08
    straight = all_but_one(post_centres(tmp_path / beat["in place"]["still"], rows))
    assert max(straight) - min(straight) < 0.01 and abs(np.mean(straight) - 0.5) < 0.01
    steady = post_centres(tmp_path / beat["steady"]["still"], rows)         # and at full speed it stays straight
    assert max(steady) - min(steady) < 0.01
    assert "time base corrector" in record["captions"][-1]["text"]
    assert math.isclose(record["hz"], 0.5)
    # The switch is made as a field ends. The act starts so that one ends just as the first words have been read:
    # they do not stay up most of a field longer, waiting for it.
    first = record["captions"][0]
    assert first["end"] - first["start"] <= cli.scene.reading_time(first["text"], record["pace"]) + 2.5
    assert beat["bent"]["seconds"] >= first["start"] + 0.8                  # and the still of the bent post has them on it
    # The ending: the same tape with no corrector, beside it and still wobbling, so that the picture never stands still.
    names = [b["name"] for b in record["beats"]]
    assert names.index("steady") < names.index("side by side") < names.index("what it mends") < names.index("ending")
    beside = dict(picture=bl.BESIDE_PICTURE, row_axis=lambda rows: layout.row_axis(rows))
    for name in ("side by side", "ending"):
        corrected = post_centres(tmp_path / beat[name]["still"], rows)
        assert max(corrected) - min(corrected) < 0.01, name
        raw = [x for x in post_centres(tmp_path / beat[name]["still"], rows, **beside) if x is not None]
        assert max(raw) - min(raw) > 0.05, name


def test_the_stills_of_the_slip_are_taken_with_the_plots_nearly_drawn(tmp_path, capsys):
    # The slip at its worst is shown by stills in acts 3 and 4. Taken as a sweep of the plots begins they show almost
    # nothing; they are taken late in a sweep instead, at a moment when the small store is certainly dry.
    for act, name in (("3", "run dry"), ("4", "rides it out")):
        argv = ["--act", act, "--stills-only", "--quality", "draft", "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
        assert run(argv, capsys)[0] == 0
        record = json.loads((tmp_path / "beats" / f"{cli.output_stem(cli.parse_args(argv))}.json").read_text())
        clock = next(b["clock"] for b in record["beats"] if b["name"] == name)
        assert clock % bl.LINES == pytest.approx(cli.ActScene.NEAR_END * bl.LINES, abs=1e-6), (act, clock)
