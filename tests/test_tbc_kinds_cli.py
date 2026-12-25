"""Appendix A's command-line tool: usage text, argument checking, the acts, and a real (tiny) render."""

import json
import subprocess

import numpy as np
import pytest
from manim import config

import tbc_kinds as cli
from avlib import layout
from avlib import tbc_kinds_layout as kl
from avlib import tbc_layout as bl

ODD = ["--wobble", "0.05", "--store", "0.5", "--drift", "0.1"]
ODDER = ["--wobble", "0.2", "--store", "2", "--drift", "0.25"]
BANNED = {"buffer", "memory", "tbc", "tv", "vcr", "beam", "jitter", "clock", "track", "sample", "samples", "servo",
          "pll", "genlock"}


def narration_script():
    """The module that builds the narration script, which lives beside the article."""
    import importlib.util
    from pathlib import Path
    path = Path(cli.__file__).resolve().parents[1] / "blogs" / "tbc_kinds" / "build_script.py"
    spec = importlib.util.spec_from_file_location("tbc_kinds_build_script", path)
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
    """Arrange to note every stretch of an act: returns (those in which the clock stood still in view, those in which it ran)."""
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


def post_centres(still, rows, picture=layout.PICTURE, row_axis=layout.row_axis):
    """For each full row of a screen in a still: where the white post's middle is, 0 (left edge) to 1 (right), or None."""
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


def test_defaults_and_titles():
    args = cli.parse_args([])
    assert (args.lines, args.hz, args.pace, args.act, args.frames, args.quality) == (9, 0.5, 1.5, "all", 2, "high")
    assert (args.wobble, args.store, args.drift) == (0.12, 1.0, 0.2)
    assert args.out == "/wintmp/analog_video/blog/tbc_kinds" and args.jobs == 1
    assert cli.parse_args(ODD).drift == 0.1 and cli.parse_args(ODDER).drift == 0.25         # the ends of the range
    assert cli.VIDEO_TITLE == "Kinds of time base corrector (TBC)"
    assert cli.VIDEO_SUBTITLE == "Analog video from the ground up \u00b7 Appendix A"


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "65"], "at most 63"),
    (["--hz", "0"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--wobble", "0"], "more than 0 and at most 0.2"),
    (["--wobble", "0.3"], "more than 0 and at most 0.2"),
    (["--store", "0.4"], "0.5 or more and at most 2"),
    (["--store", "big"], "store must be a number"),
    (["--drift", "0.05"], "0.1 or more and at most 0.25"),                  # too slow a drift to watch a store drain
    (["--drift", "0.3"], "0.1 or more and at most 0.25"),                   # the recording's lines would not fit their plot
    (["--drift", "nan"], "drift must be a number"),
    (["--frames", "0"], "1 or more"),
    (["--jobs", "many"], "whole number"),
    (["--act", "6"], "invalid choice"),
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
    assert stem() == "tbc_kinds"
    assert stem("--act", "capstone") == "tbc_kinds_capstone"
    assert stem("--act", "3", "--hz", "1") == "tbc_kinds_act3_hz1"
    assert stem("--wobble", "0.12", "--store", "1", "--drift", "0.2") == "tbc_kinds"
    assert stem("--act", "hook", "--drift", "0.15", "--pace", "2", "--quality", "medium") == "tbc_kinds_hook_pace2_drift0.15_medium"
    assert stem(*ODD, "--lines", "13") == "tbc_kinds_lines13_wobble0.05_store0.5_drift0.1"


def test_the_torn_picture_of_the_opening_is_sized_to_be_seen():
    for lines, drift in ((9, 0.2), (5, 0.2), (9, 0.1), (13, 0.25), (63, 0.1)):
        slow = cli.tear_drift(drift, lines, cli.ntsc.FH_HZ)
        gained = slow * lines                                   # lines the tape loses in the course of one picture
        assert round(gained) >= 1 and abs(slow - drift) <= 0.5 / lines + 1e-3
        crawl = (gained - round(gained)) * cli.ntsc.FH_HZ / lines           # picture widths the tear moves each second
        assert crawl == pytest.approx(cli.Hook.CRAWL)
        assert 0 < slow < 0.5


# ------------------------------------------------------------ real output

def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "0.5", "--frames", "2", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert videos[0].name == "tbc_kinds_capstone_lines5_draft.mp4"
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 60                  # two pictures, one every two seconds, at 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(4.0) and beats["lines"] == 5 and beats["hz"] == 0.5
    assert (beats["wobble"], beats["store"], beats["drift"]) == (0.12, 1.0, 0.2)
    assert beats["beats"] and all(beat["lint"] == [] for beat in beats["beats"])


# ---------------------------------------------------------------- the acts

@pytest.mark.parametrize("lines, hz, pace, sizes", [(9, 0.5, 1.5, []), (5, 2.5, 1.0, ODD), (13, 0.25, 2.0, ODDER)])
def test_every_act_is_lint_clean_readable_and_never_still(lines, hz, pace, sizes, tmp_path, capsys, monkeypatch):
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
    assert [len(act["cards"]) for act in record["acts"]] == [0, 0, 0, 0, 0, 1]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    default = not sizes
    assert 240 <= record["seconds"] <= 420 or not default                       # the default cut runs four to seven minutes
    # Part 3's words for part 3's things: a store (not a buffer or a memory), a beat (not a clock), the television.
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = [word.strip(".,:;?!'\u2026\u201c\u201d").lower() for text in captions for word in text.split()]
    assert not BANNED & set(words)
    assert sum("time base corrector" in text for text in captions) >= 2
    assert sum("frame synchronizer" in text for text in captions) >= 1 and any("Appendix B2" in text for text in captions)
    assert not any(("2D" in text or "3D" in text) and "Appendix B2" not in text for text in captions)
    if default:                                                                 # the narration script covers the default cut
        assert narration_script().build(record)[1] == []

    by_act = {act["act"]: {b["name"]: b for b in act["beats"]} for act in record["acts"]}
    said = {act["act"]: {c["text"]: c for c in act["captions"]} for act in record["acts"]}
    wobble, hold, drift = args.wobble, args.store / 2, args.drift

    def seconds_at(act, name, clock, speed):        # when the clock read `clock`, counting from a beat of that act
        beat = by_act[act][name]
        return beat["seconds"] + (clock - beat["clock"]) / speed

    # Act 1: the words come first; the store is dry from the moment worked out, at the still, and to the end.
    act1, beats1 = kept["1"], by_act["1"]
    slow_words = next(c for text, c in said["1"].items() if "stays slow" in text)
    assert seconds_at("1", "run dry", act1.drift_at, hz) >= slow_words["start"] + 0.3
    assert not bool(act1.store.dry(beats1["the machine's speed"]["clock"]))
    assert act1.dry_at == pytest.approx(act1.machine.dry_from(hold, wobble)) and act1.dry_at <= beats1["run dry"]["clock"]
    end1 = act1.stage.clock.get_value()
    assert np.all(act1.store.dry(np.linspace(act1.dry_at + 1e-6, end1, 400)))
    assert float(act1.store.lag(end1)) > 1.0 and float(act1.machine.drum.at(end1)) == pytest.approx(1 - drift)
    dry_words = next(c for text, c in said["1"].items() if "run dry" in text)
    assert seconds_at("1", "run dry", act1.dry_at, hz) <= dry_words["start"] + 0.01       # dry before the words say so

    # Act 2: dry as it opens; steered, the machine ends in step with the store half full and every line on the beat.
    act2, beats2 = kept["2"], by_act["2"]
    assert bool(act2.store.dry(beats2["dry again"]["clock"]))
    steer_words = next(c for text, c in said["2"].items() if "runs fast" in text)
    assert seconds_at("2", "dry again", act2.steer_at, hz) >= steer_words["start"] + 0.3
    assert act2.steer_at < beats2["catching up"]["clock"] < act2.steer_end <= beats2["in step"]["clock"]
    assert float(act2.machine.drum.at(beats2["catching up"]["clock"])) == pytest.approx(1 + cli.CATCH_UP * drift)
    after = np.linspace(act2.steer_end, act2.stage.clock.get_value(), 400)
    assert np.abs(act2.machine.behind(after)).max() < 1e-9 and np.all(act2.store.lag(after) == 0.0)
    assert np.abs(act2.store.waiting(after) - hold).max() <= wobble + 1e-9
    assert act2.tv.bend(beats2["soaks up the wobble"]["clock"]) == pytest.approx(0.0, abs=1e-9)      # every row repainted on the beat

    # Act 3: no line is ever sent before it arrives; the stills fall where the words say.
    act3, beats3 = kept["3"], by_act["3"]
    store, size = act3.store, float(lines)
    whole = np.linspace(beats3["pictures off the tape"]["clock"] - size, act3.stage.clock.get_value(), 4000)
    assert np.all(act3.machine.time_of(store.tape_time(whole)) <= whole + 1e-9)
    behind = store.lag(whole) / size
    assert np.allclose(behind, np.round(behind), atol=1e-9)                     # every line on the beat, all act long
    assert store.waiting(whole).min() >= 0.0 and store.waiting(whole).max() <= store.room
    # The tape keeps time at first, and every picture goes out once; then it runs slow, and one goes out twice.
    opening = range(int(beats3["pictures off the tape"]["clock"] // size) - 5, int(act3.drift_at // size) + 1)
    assert not any(store.again(k) or store.skipped(k) for k in opening)
    assert act3.drift_at > beats3["sent on the beat"]["clock"]
    slow_words3 = next(c for text, c in said["3"].items() if "runs slow" in text)
    assert seconds_at("3", "sent on the beat", act3.drift_at, hz * lines) >= slow_words3["start"] + 0.3
    assert float(store.waiting(beats3["full again"]["clock"])) > 0.4 * size
    twice = beats3["sent twice"]["clock"]
    assert store.again(act3.repeat_slot) and act3.repeat_slot * size < twice < (act3.repeat_slot + 1) * size
    assert act3.repeat_slot % kl.PICTURES >= 1                                  # the picture before it is on show beside it
    twice_words = next(c for text, c in said["3"].items() if "second time" in text)
    assert seconds_at("3", "sent twice", act3.repeat_slot * size, hz * lines) >= twice_words["start"]
    out_ = beats3["left out"]["clock"]
    assert store.skipped(act3.skip_slot) == 1 and act3.skip_slot * size < out_ < (act3.skip_slot + 1) * size
    assert float(act3.machine.drum.at(out_)) == pytest.approx(1 + drift)
    gap_start, gap_end = act3.gap
    assert gap_start < beats3["last good picture"]["clock"] < gap_end
    sending = store.sent(int(beats3["last good picture"]["clock"] // size))
    assert store.good(sending) and store.span(sending)[1] <= gap_start          # a picture from before the signal stopped
    assert store.again(int(beats3["last good picture"]["clock"] // size))
    stop_words = next(c for text, c in said["3"].items() if "signal stops" in text)
    assert seconds_at("3", "last good picture", gap_start, hz * lines) >= stop_words["start"]

    # Act 4: the recording arrives, then the program starts; every line's start lands on a grid point.
    act4, beats4 = kept["4"], by_act["4"]
    program, capture = act4.program, act4.capture
    clocks = {name: beat["clock"] for name, beat in beats4.items()}
    assert program.step(clocks["the recording"]) == "record" and clocks["the recording"] < program.begins
    find_words = next(c for text, c in said["4"].items() if "finds every sync pulse" in text)
    assert seconds_at("4", "the recording", program.begins, hz) >= find_words["start"] + 0.3
    assert program.step(clocks["every sync pulse"]) == "find" and len(program.found(clocks["every sync pulse"])) >= program.lines
    redraw_words = next(c for text, c in said["4"].items() if "redraws each line" in text)
    assert act4.redraws_at == pytest.approx(program.redraws_from(program.begins))
    assert seconds_at("4", "every sync pulse", act4.redraws_at, hz) >= redraw_words["start"] + 0.3
    first, last = program.first_line(program.begins), program.first_line(act4.stage.clock.get_value())
    assert last > first
    k = np.arange(first, last + program.lines + 1)
    assert capture.tape_time(k.astype(float)) == pytest.approx(k, abs=1e-6)
    lengths = np.diff(capture.starts(k))
    assert lengths.max() - lengths.min() > 0.2                                  # the lines really were uneven
    for name in ("onto the grid", "squeezed and stretched", "looking ahead", "software"):
        tau = clocks[name]                                                      # a still of lines being redrawn:
        assert program.step(tau) == "redraw" and program.grid(tau) - program.first_line(tau) >= 1.5 - 1e-4, name
        found = program.found(tau)                                              # the pulse that ends the stretch is on show
        assert len(found) >= program.lines + 1 and found[program.lines] < program.window(tau)[1] - 0.05, name

    # The opening shows the store as well as the picture: trembling about half full, then dry.
    hook, hook_beats = kept["hook"], by_act["hook"]
    assert "gauge" in hook.stage.panels
    assert not bool(hook.store.dry(hook_beats["steady"]["clock"])) and bool(hook.store.dry(hook_beats["torn"]["clock"]))

    # Act 5: part 3's corrector at work, in step, before the card and after it.
    act5, beats5 = kept["5"], by_act["5"]
    for name in ("a store and a beat", "appendix c"):
        tau = beats5[name]["clock"]
        assert not bool(act5.store.dry(tau)) and float(act5.machine.drum.at(tau)) == pytest.approx(1.0)
        assert float(act5.store.lag(tau)) == 0.0
    assert beats5["appendix c"]["clock"] > beats5["a store and a beat"]["clock"]

    # Act 5: the card comes a rung at a time, and the last words point to appendix B2.
    assert [name for name in by_act["5"] if name.startswith("rung")] == ["rung 1", "rung 2", "rung 3", "rung 4"]
    assert "Appendix B2" in record["acts"][-1]["captions"][-1]["text"]


def test_pace_stretches_how_long_each_sentence_and_each_card_stays_up(tmp_path, capsys):
    found = {}
    for pace in (1.0, 2.0):
        argv = ["--act", "5", "--pace", str(pace), "--stills-only", "--quality", "draft",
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
    common = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5", "--pace", "1", *ODD]
    one, two = tmp_path / "one", tmp_path / "two"
    assert run([*common, "--out", str(one), "--media-dir", str(tmp_path / "m1")], capsys)[0] == 0
    status, out, _ = run([*common, "--jobs", "2", "--out", str(two), "--media-dir", str(tmp_path / "m2")], capsys)
    assert status == 0
    name = f"beats/{cli.output_stem(cli.parse_args(common))}.json"
    assert "wobble0.05_store0.5_drift0.1" in name                           # the jobs were told the sizes too
    assert json.loads((two / name).read_text()) == json.loads((one / name).read_text())
    assert sorted(p.name for p in (tmp_path / "m2").iterdir()) == sorted(f"job_{a}" for a in cli.ALL_ACTS)
    assert str(two / name) in out


# --------------------------------------------------- what the stills show

def test_the_opening_picture_holds_still_and_then_tears(tmp_path, capsys, monkeypatch):
    kept = keep_acts(monkeypatch)
    status, _, _ = run(["--act", "hook", "--stills-only", "--quality", "low", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads(next((tmp_path / "beats").glob("*.json")).read_text())
    beat = {b["name"]: b for b in record["beats"]}
    steady = post_centres(tmp_path / beat["steady"]["still"], 8)
    assert max(steady) - min(steady) < 0.01 and abs(np.mean(steady) - 0.5) < 0.01
    torn = [x for x in post_centres(tmp_path / beat["torn"]["still"], 8) if x is not None]
    assert len(torn) >= 4 and max(torn) - min(torn) > 0.3                   # the post is scattered across the rows
    hook = kept["hook"]
    assert bool(hook.store.dry(beat["torn"]["clock"])) and not bool(hook.store.dry(beat["steady"]["clock"]))
    words = next(c for c in record["captions"] if "slow" in c["text"])
    began = beat["steady"]["seconds"] + (hook.drift_at - beat["steady"]["clock"]) / cli.ntsc.FH_HZ
    assert began >= words["start"]                                          # the words arrive, then the picture tears
    # At full speed a tape that is still slowing down tears every frame of video differently: the whole screen
    # flashes for as long as that lasts (tools/qa/flashes.py found it). So the machine is at its slow speed within
    # one picture, and the screen goes from steady to torn in one step.
    lines = hook.s.lines
    assert float(hook.machine.drum.at(hook.drift_at + lines)) == pytest.approx(1.0 - hook.slow)
    lost = hook.slow * lines                                                # lines lost in the course of each picture
    assert (lost - round(lost)) * cli.ntsc.FH_HZ / lines == pytest.approx(hook.CRAWL)      # after that, a slow crawl


def test_the_small_screen_slides_when_the_store_is_dry_and_is_straight_once_the_machine_is_steered(tmp_path, capsys):
    for act in ("1", "2"):
        status, _, _ = run(["--act", act, "--stills-only", "--quality", "medium", "--out", str(tmp_path),
                            "--media-dir", str(tmp_path / "media")], capsys)
        assert status == 0
    small = {"picture": bl.PICTURE, "row_axis": bl.row_axis}
    record = json.loads((tmp_path / "beats" / "tbc_kinds_act1_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    sliding = [x for x in post_centres(tmp_path / beat["sliding"]["still"], 8, **small) if x is not None]
    assert len(sliding) >= 3 and max(sliding) - min(sliding) > 0.3
    record = json.loads((tmp_path / "beats" / "tbc_kinds_act2_medium.json").read_text())
    beat = {b["name"]: b for b in record["beats"]}
    straight = [x for x in post_centres(tmp_path / beat["soaks up the wobble"]["still"], 8, **small) if x is not None]
    middle = float(np.median(straight))
    rest = sorted(straight, key=lambda x: abs(x - middle))[:-1]             # all but the row the dot is on
    assert max(rest) - min(rest) < 0.012 and abs(np.mean(rest) - 0.5) < 0.012
