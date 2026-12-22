"""The command-line tool: usage text, argument checking, and a real (tiny) render."""

import json
from pathlib import Path
import subprocess

import pytest
from manim import config

import crt_illustration as cli


def narration_script():
    """The module that builds the narration script, which lives beside the article."""
    import importlib.util
    path = Path(cli.__file__).resolve().parents[1] / "blogs" / "simple_cvbs_signals" / "build_script.py"
    spec = importlib.util.spec_from_file_location("build_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_narration_script_refuses_a_caption_it_has_no_words_for(tmp_path, capsys):
    script = narration_script()
    caption = next(iter(script.LINES))
    record = {"seconds": 12.0, "acts": [{"title": "", "start": 0.0, "seconds": 12.0, "captions": [
        {"text": caption, "start": 0.0, "end": 6.0}, {"text": "A caption nobody wrote narration for.", "start": 6.0, "end": 12.0}]}]}
    text, problems = script.build(record)
    assert any("no narration for caption" in problem for problem in problems)
    assert any("narration never used" in problem for problem in problems)        # the rest of the narration has no caption here
    beats, target = tmp_path / "beats.json", tmp_path / "script.md"
    beats.write_text(json.dumps(record))
    assert script.main([str(beats), str(target)]) == 1 and not target.exists()   # nothing is written when it does not add up
    record["acts"][0]["captions"] = [{"text": caption, "start": 0.0, "end": 0.5}]
    assert any("too long" in problem for problem in script.build(record)[1])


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
    assert (args.lines, args.hz, args.act, args.frames, args.quality) == (9, 0.5, "all", 2, "high")
    assert args.pace == 1.5 and cli.parse_args(["--pace", "0.8"]).pace == 0.8
    assert cli.parse_args(["--hz", "0.25"]).hz == 0.25                      # fractional rates are fine
    assert cli.parse_args(["--lines", "13"]).lines == 13


# ----------------------------------------------------------- bad arguments

@pytest.mark.parametrize("argv, reason", [
    (["--lines", "8"], "odd"),
    (["--lines", "3"], "5 or more"),
    (["--lines", "-5"], "5 or more"),
    (["--lines", "abc"], "whole number"),
    (["--lines", "9.5"], "whole number"),
    (["--hz", "0"], "greater than zero"),
    (["--hz", "-1"], "greater than zero"),
    (["--hz", "fast"], "number"),
    (["--hz", "nan"], "greater than zero"),
    (["--hz", "inf"], "finite"),
    (["--pace", "0"], "greater than zero"),
    (["--pace", "nan"], "greater than zero"),
    (["--pace", "brisk"], "number"),
    (["--lines", "65"], "at most 63"),
    (["--frames", "0"], "1 or more"),
    (["--jobs", "0"], "1 or more"),
    (["--jobs", "many"], "whole number"),
    (["--frames", "two"], "whole number"),
    (["--poster", "inf"], "finite"),
    (["--act", "9"], "invalid choice"),
    (["--poster", "soon"], "number"),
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


# ------------------------------------------------------------ real output

def test_poster_writes_one_still(tmp_path, capsys):
    status, out, _ = run(["--poster", "2.5", "--quality", "draft", "--out", str(tmp_path)], capsys)
    assert status == 0
    stills = list(tmp_path.glob("*.png"))
    assert len(stills) == 1 and stills[0].name in out
    from PIL import Image
    with Image.open(stills[0]) as im:
        assert im.size == (854, 480)
    assert not list(tmp_path.glob("*.mp4"))


def test_capstone_render_has_the_promised_length_and_format(tmp_path, capsys):
    before = (config.pixel_width, config.pixel_height, config.frame_rate)
    argv = ["--act", "capstone", "--lines", "5", "--hz", "2.5", "--frames", "1", "--quality", "draft",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    videos = list((tmp_path / "out").glob("*.mp4"))
    assert len(videos) == 1 and videos[0].name in out
    assert "lines5" in videos[0].name and "hz2.5" in videos[0].name and "draft" in videos[0].name
    stream = probe(videos[0])
    assert (stream["width"], stream["height"], stream["r_frame_rate"]) == (854, 480, "15/1")
    assert int(stream["nb_read_frames"]) == 30                             # 1 frame x 5 lines / 2.5 Hz = 2 s at 15 fps
    assert (config.pixel_width, config.pixel_height, config.frame_rate) == before    # Manim's settings are put back
    beats = json.loads((tmp_path / "out" / "beats" / (videos[0].stem + ".json")).read_text())
    assert beats["seconds"] == pytest.approx(2.0) and beats["lines"] == 5 and beats["hz"] == 2.5


def test_stills_from_an_earlier_run_are_cleared(tmp_path, capsys):
    stale = tmp_path / "stills" / "crt_illustration_capstone_lines5_hz5_draft" / "09_gone.png"
    stale.parent.mkdir(parents=True)
    stale.write_bytes(b"old")
    status, _, _ = run(["--act", "capstone", "--lines", "5", "--hz", "5", "--frames", "1", "--quality", "draft",
                        "--stills-only", "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    assert not stale.exists() and len(list(stale.parent.glob("*.png"))) == 2


def test_stills_only_writes_pictures_but_no_video(tmp_path, capsys):
    argv = ["--act", "capstone", "--lines", "5", "--frames", "1", "--quality", "draft", "--stills-only",
            "--out", str(tmp_path / "out"), "--media-dir", str(tmp_path / "media")]
    status, _, _ = run(argv, capsys)
    assert status == 0
    assert not list((tmp_path / "out").rglob("*.mp4"))
    assert len(list((tmp_path / "out" / "stills").rglob("*.png"))) >= 2


def test_default_file_name_is_plain():
    assert cli.output_stem(cli.parse_args(["--act", "capstone"])) == "crt_illustration_capstone"
    assert cli.output_stem(cli.parse_args([])) == "crt_illustration"
    assert cli.output_stem(cli.parse_args(["--act", "3", "--hz", "1"])) == "crt_illustration_act3_hz1"
    assert cli.output_stem(cli.parse_args(["--hz", "0.5", "--pace", "1.5"])) == "crt_illustration"      # the defaults, spelled out
    assert cli.output_stem(cli.parse_args(["--pace", "2"])) == "crt_illustration_pace2"                 # so paces can sit side by side
    assert cli.output_stem(cli.parse_args(["--act", "hook", "--pace", "1.25", "--quality", "medium"])) == "crt_illustration_hook_pace1.25_medium"


# ---------------------------------------------------------------- the acts

@pytest.mark.parametrize("lines, hz, pace", [(9, 0.5, 1.5), (5, 2.5, 1.0), (13, 0.25, 2.0)])
def test_every_act_is_lint_clean_and_every_caption_can_be_read(lines, hz, pace, tmp_path, capsys):
    argv = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", str(lines), "--hz", str(hz),
            "--pace", str(pace), "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, out, _ = run(argv, capsys)
    assert status == 0
    assert not list(tmp_path.glob("*.mp4"))
    stem = cli.output_stem(cli.parse_args(argv))
    record = json.loads((tmp_path / "beats" / f"{stem}.json").read_text())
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
        for card in act["cards"]:                                               # a card covers the caption band as it comes in,
            assert act["start"] <= card["in"] < card["out"] <= act["start"] + act["seconds"]
            covered = [c["text"] for c in act["captions"] if c["start"] < card["in"] < c["end"]]
            assert covered == [], (act["act"], covered)                         # so no caption may still be counted as showing
    assert [len(act["cards"]) for act in record["acts"]] == [0, 0, 0, 1, 0, 1, 1]
    assert record["seconds"] == pytest.approx(start, abs=1e-3)
    default = (lines, hz, pace) == (9, 0.5, 1.5)
    assert 270 <= record["seconds"] <= 420 or not default                       # the default cut runs four and a half to seven minutes
    # One name for each thing: the dot (not the beam), the television (not the TV), a sweep (not a push).
    captions = [caption["text"] for act in record["acts"] for caption in act["captions"]]
    words = [word.strip(".,:;?!'\u2026").lower() for text in captions for word in text.split()]
    assert not {"beam", "tv", "push", "sawtooths"} & set(words)
    named = next(i for i, text in enumerate(captions) if "is called a field" in text)
    assert not any("pass" in text.lower() for text in captions[named + 1:])     # once named, a pass is a field
    if default:                                                                 # the narration script covers the default cut
        assert "Slow it down about 31,000 times..." in captions                 # 15,734 lines a second down to half a line
        assert narration_script().build(record)[1] == []


@pytest.mark.parametrize("act, jobs", [("hook", 1), ("all", 1), ("all", 2)])
def test_layout_problems_are_reported_when_a_render_finishes(act, jobs, tmp_path, capsys, monkeypatch):
    argv = ["--act", act, "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5", "--jobs", str(jobs),
            "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")]
    status, _, err = run(argv, capsys)
    assert status == 0 and err == ""                                            # nothing to report: nothing is said
    record = tmp_path / "beats" / f"{cli.output_stem(cli.parse_args(argv))}.json"
    found = json.loads(record.read_text())
    beat = (found["acts"][0] if act == "all" else found)["beats"][1]
    beat["lint"] = ["title: text is smaller than the smallest allowed size"]    # as if the layout check had found this
    record.write_text(json.dumps(found))
    assert cli.layout_problems(record) == [f"hook, \"{beat['name']}\": {beat['lint'][0]}"]
    monkeypatch.setattr(cli.ActScene, "lint", lambda self: ["title: text is smaller than the smallest allowed size"])
    status, _, err = run(argv, capsys)
    if jobs == 1:                                                               # (side-by-side jobs are fresh processes)
        assert status == 0                                                      # the files are still written,
        assert "warning: the layout check found problems" in err                # but it is said out loud,
        assert f"hook, \"{beat['name']}\": title: text is smaller" in err       # naming the act and the still to look at


def test_join_makes_one_video_as_long_as_its_parts(tmp_path, capsys):
    parts = []
    for i, frames in enumerate((1, 2)):
        folder = tmp_path / f"part{i}"
        status, _, _ = run(["--act", "capstone", "--lines", "5", "--hz", "5", "--frames", str(frames), "--quality", "draft",
                            "--out", str(folder), "--media-dir", str(tmp_path / "media")], capsys)
        assert status == 0
        parts += list(folder.glob("*.mp4"))
    whole = cli.join(parts, tmp_path / "it's whole.mp4")                        # an awkward name must not break it
    info = probe(whole)
    assert int(info["nb_read_frames"]) == 15 + 30                               # 1 s and 2 s at 15 frames a second
    assert (info["width"], info["height"]) == (854, 480)
    assert [p.name for p in tmp_path.iterdir() if p.suffix == ".txt"] == []     # the working list is tidied away


def test_reading_time_grows_with_length_and_never_drops_below_three_seconds():
    assert cli.reading_time("Short.") == 3.0
    assert cli.reading_time("x" * 70) == pytest.approx(1.2 + 70 / 17)
    assert cli.reading_time("Short.", 1.5) == 4.5                               # the pace stretches both
    assert cli.reading_time("x" * 70, 2.0) == pytest.approx(2 * (1.2 + 70 / 17))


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
        for caption in record["captions"]:
            assert caption["end"] - caption["start"] >= cli.reading_time(caption["text"], pace) - 0.05
        found[pace] = record
    brisk, slow = found[1.0], found[2.0]
    assert [c["text"] for c in slow["captions"]] == [c["text"] for c in brisk["captions"]]    # the same story,
    assert slow["seconds"] > 1.6 * brisk["seconds"]                                           # told more slowly
    card = {pace: record["cards"][0]["out"] - record["cards"][0]["in"] for pace, record in found.items()}
    assert card[2.0] > 1.8 * card[1.0]


def test_numbers_are_rounded_the_way_one_would_say_them():
    assert cli.round_to_two_figures(15734.27) == "16,000"
    assert cli.round_to_two_figures(15734.27 / 0.5) == "31,000"
    assert cli.round_to_two_figures(15734.27 / 2.5) == "6,300"


def test_jobs_render_acts_side_by_side_with_the_same_result(tmp_path, capsys):
    common = ["--act", "all", "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5"]
    one, three = tmp_path / "one", tmp_path / "three"
    assert run([*common, "--out", str(one), "--media-dir", str(tmp_path / "m1")], capsys)[0] == 0
    status, out, _ = run([*common, "--jobs", "3", "--out", str(three), "--media-dir", str(tmp_path / "m3")], capsys)
    assert status == 0
    name = "beats/crt_illustration_lines5_hz5_draft.json"
    assert json.loads((three / name).read_text()) == json.loads((one / name).read_text())
    assert sorted(p.name for p in (tmp_path / "m3").iterdir()) == sorted(f"job_{a}" for a in cli.ALL_ACTS)
    assert len(list(three.glob("stills/*/*.png"))) == len(list(one.glob("stills/*/*.png")))
    assert str(three / name) in out


def test_a_failed_job_is_reported_and_fails_the_run(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(cli, "ALL_ACTS", ("hook", "nonesuch"))
    monkeypatch.setitem(cli.ACTS, "nonesuch", cli.Hook)          # known here, but not to the job's own process
    status, _, err = run(["--act", "all", "--stills-only", "--quality", "draft", "--lines", "5", "--hz", "5", "--jobs", "2",
                          "--out", str(tmp_path / "o"), "--media-dir", str(tmp_path / "m")], capsys)
    assert status == 1
    assert "nonesuch" in err


def test_finale_speeds_back_up_to_a_whole_steady_picture(tmp_path, capsys):
    from PIL import Image
    from avlib import layout
    status, _, _ = run(["--act", "6", "--stills-only", "--quality", "draft", "--out", str(tmp_path),
                        "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads((tmp_path / "beats" / "crt_illustration_act6_draft.json").read_text())
    beat = next(b for b in record["beats"] if b["name"] == "a picture again")
    assert beat["lint"] == []
    image = Image.open(tmp_path / beat["still"]).convert("L")
    rows = 8

    def brightness(row, x):                                         # x: 0 at the picture's left edge, 1 at its right
        px = (layout.X_AXIS(x) + layout.FRAME_W / 2) / layout.FRAME_W * image.width
        py = (layout.FRAME_H / 2 - layout.row_axis(rows)(row)) / layout.FRAME_H * image.height
        return image.getpixel((int(px), int(py)))

    for row in range(1, rows - 1):                                  # every full row is lit at once, dark left to bright right
        assert brightness(row, 0.95) > 200 and brightness(row, 0.5) > 90 and brightness(row, 0.05) < 60
    assert brightness(0, 0.95) > 200 and brightness(rows - 1, 0.2) > 30      # and so are the two half rows
    assert record["captions"][-1]["text"].startswith("It all depends on exact timing")


@pytest.mark.parametrize("lines", [5, 9, 13])
def test_the_hook_ends_with_the_dot_lit_and_part_way_along_a_row(lines, tmp_path, capsys):
    from avlib.raster import MiniRaster
    status, _, _ = run(["--act", "hook", "--lines", str(lines), "--stills-only", "--quality", "draft",
                        "--out", str(tmp_path), "--media-dir", str(tmp_path / "media")], capsys)
    assert status == 0
    record = json.loads(next((tmp_path / "beats").glob("*.json")).read_text())
    beat = next(b for b in record["beats"] if b["name"] == "one moving dot")
    model = MiniRaster(lines)
    assert bool(model.beam_on(beat["clock"]))                       # the still that says "one moving dot" shows one
    assert 0.4 < float(model.beam_x(beat["clock"])) < 0.9
    assert float(model.level(beat["clock"])) > 40                   # and it is bright enough to see


def test_several_jobs_can_check_the_same_output_folder_at_once(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    out = tmp_path / "new" / "folder"
    with ThreadPoolExecutor(8) as pool:                              # --jobs starts its acts together
        results = list(pool.map(lambda _: cli._writable(out), range(400)))
    assert results == [None] * 400
    assert list(out.iterdir()) == []                                 # and no test file is left behind
