"""The command-line tool: usage text, argument checking, and a real (tiny) render."""

import json
import subprocess

import pytest
from manim import config

import crt_illustration as cli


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
    assert (args.lines, args.hz, args.act, args.frames, args.quality) == (9, 1.0, "all", 2, "high")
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
    (["--lines", "65"], "at most 63"),
    (["--frames", "0"], "1 or more"),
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
    assert cli.output_stem(cli.parse_args(["--act", "3", "--hz", "0.5"])) == "crt_illustration_act3_hz0.5"
