"""The card at the end of each video: what it says, where everything sits, that it moves, and that its code can be read."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
import zxingcpp
from PIL import Image

import end_card
from avlib import endcard, endcard_layout as grid, layout, qa, style
from sitegen import config, youtube

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def site():
    return config.load_site(ROOT)


@pytest.fixture(scope="module")
def videos(site):
    return youtube.videos(site)


@pytest.fixture(scope="module")
def cards(site, videos):
    return {v.id: endcard.words_for(site, videos, v) for v in videos}


# ---- what it says ---------------------------------------------------------------------------------

def test_a_card_says_the_series_the_article_the_address_and_the_next_video(site, videos, cards):
    words = cards["television"]
    assert words.series == site.title and words.title == "How a television draws a picture"
    assert words.url == videos[0].url
    assert "".join(words.address) == youtube.short_address(site)          # split where it can be read, nothing lost
    assert (words.next_lead, words.next_title) == ("Next: Part 2", "Why videotape playback wobbles")
    assert cards["color-under"].next_lead == "From the start: Part 1"


def test_a_long_title_is_set_on_two_lines_and_nothing_is_lost(cards):
    for words in cards.values():
        lines = endcard.wrap(words.title, endcard.SIZE_TITLE, grid.WORDS_WIDTH)
        assert 1 <= len(lines) <= 2 and " ".join(lines) == words.title
        assert all(style.label(line, size=endcard.SIZE_TITLE).width <= grid.WORDS_WIDTH for line in lines)
    assert len(endcard.wrap("Color and brightness: comb filters", endcard.SIZE_TITLE, grid.WORDS_WIDTH)) == 2


def test_a_title_that_needs_three_lines_is_refused():
    with pytest.raises(ValueError, match="two lines"):
        endcard.wrap("word " * 40, endcard.SIZE_TITLE, grid.WORDS_WIDTH)


# ---- where everything sits ------------------------------------------------------------------------

def test_no_card_has_a_layout_problem(cards):
    for name, words in cards.items():
        stage = endcard.stage(words)
        assert qa.lint(stage.lint_items()) == [], name


def test_the_left_column_stays_out_of_the_room_kept_for_youtube(cards):
    for name, words in cards.items():
        stage = endcard.stage(words)
        for item in stage.article.lint_items() + stage.mark.lint_items():
            assert qa.bbox(item.mobject).right <= grid.COLUMN + 1e-6, (name, item.name)
        for item in stage.next.lint_items():
            assert qa.bbox(item.mobject).left >= grid.COLUMN, (name, item.name)


def test_nothing_is_drawn_under_the_frame_for_the_next_video(cards):
    """That corner is where YouTube's round button goes."""
    stage = endcard.stage(cards["comb"])
    corner = layout.Box(grid.COLUMN, layout.FRAME_W / 2, -layout.FRAME_H / 2, grid.NEXT.bottom - 0.05)
    for panel in stage.panels.values():
        for item in panel.lint_items():
            assert not qa.bbox(item.mobject).overlaps(corner), item.name


def test_the_frame_for_the_next_video_is_sixteen_by_nine_and_inside_the_safe_frame():
    assert grid.NEXT.width / grid.NEXT.height == pytest.approx(16 / 9)
    assert grid.NEXT.right <= layout.SAFE_X + 1e-9 and grid.NEXT.left >= grid.COLUMN
    left, top, width, height = grid.pixels(grid.NEXT)
    assert left + width <= 1920 - 96 + 1 and width / height == pytest.approx(16 / 9, abs=0.01)


def test_the_cards_length_is_one_youtube_allows_for_an_end_screen():
    assert 5 <= grid.SECONDS <= 20


# ---- the code -------------------------------------------------------------------------------------

def test_every_square_of_the_code_falls_on_whole_pixels_of_the_finished_video():
    per_unit = 1080 / layout.FRAME_H
    assert endcard.MODULE * per_unit == pytest.approx(round(endcard.MODULE * per_unit))
    for edge in (grid.CODE.left + layout.FRAME_W / 2, layout.FRAME_H / 2 - grid.CODE.top):
        assert edge * per_unit == pytest.approx(round(edge * per_unit))
    assert grid.CODE.width == pytest.approx(endcard.MODULE * (endcard.code_matrix("x").shape[0] + 2 * endcard.QUIET))


def test_every_cards_code_is_the_size_the_card_is_laid_out_for_and_is_its_own(cards):
    codes = {name: endcard.code_matrix(words.url) for name, words in cards.items()}
    assert all(code.shape == (grid.CODE_SQUARES, grid.CODE_SQUARES) for code in codes.values())
    assert not (codes["television"] == codes["videotape"]).all()


def test_an_address_too_long_for_the_cards_code_is_refused():
    with pytest.raises(ValueError, match="too long"):
        endcard.code_matrix("https://example.org/" + "a" * 200)


def test_the_code_is_drawn_square_for_square_the_right_way_round_on_whole_pixels(tmp_path, cards):
    """A reader makes out a code that is mirrored or turned, so reading it back does not show this."""
    words = cards["broadcast"]
    dark = endcard.code_matrix(words.url)
    assert not (dark == dark.T).all()                          # the code is not its own mirror image
    still = qa.render_still(endcard.stage(words).mobjects(), tmp_path / "card.png")
    drawn = np.asarray(Image.open(still).convert("L"), dtype=int)
    left, top, width, height = grid.pixels(grid.CODE)
    box = drawn[top:top + height, left:left + width]
    assert set(np.unique(box)) == {0, 255}                     # no blurred edge anywhere in the code
    px = round(endcard.MODULE * 1080 / layout.FRAME_H)
    for r in range(dark.shape[0]):
        for c in range(dark.shape[1]):
            square = box[(endcard.QUIET + r) * px:(endcard.QUIET + r + 1) * px, (endcard.QUIET + c) * px:(endcard.QUIET + c + 1) * px]
            assert (square == (0 if dark[r, c] else 255)).all(), (r, c)
    margin = endcard.QUIET * px
    assert (box[:margin] == 255).all() and (box[-margin:] == 255).all()
    assert (box[:, :margin] == 255).all() and (box[:, -margin:] == 255).all()


def test_the_code_on_a_drawn_card_reads_back_as_the_articles_address(tmp_path, cards):
    for name in ("television", "broadcast"):                 # the first, and the one with the longest address
        words = cards[name]
        stage = endcard.stage(words)
        still = qa.render_still(stage.mobjects(), tmp_path / f"{name}.png")
        found = zxingcpp.read_barcodes(Image.open(still).convert("L"))
        assert [code.text for code in found] == [words.url], name


def test_the_code_survives_the_videos_compression(tmp_path, cards):
    words = cards["television"]
    still = qa.render_still(endcard.stage(words).mobjects(), tmp_path / "card.png")
    clip = tmp_path / "card.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", str(still), "-t", "0.5", "-r", "60",
                    "-c:v", "libx264", "-crf", "30", "-pix_fmt", "yuv420p", str(clip)], check=True)   # far harder than the real file
    back = tmp_path / "back.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(clip), "-frames:v", "1", str(back)], check=True)
    found = zxingcpp.read_barcodes(Image.open(back).convert("L"))
    assert [code.text for code in found] == [words.url]


# ---- that it moves, and does not flash ---------------------------------------------------------------

def test_the_wobbling_picture_is_a_different_picture_on_every_frame():
    mark = endcard.Mark()
    step = end_card.HZ / 60                                   # one frame of the finished video, in the clock's units
    before = np.array(mark.shifts(0.0))
    for k in range(1, 240):
        now = np.array(mark.shifts(k * step))
        assert np.abs(now - before).max() * (1080 / layout.FRAME_H) > 0.02, k      # it has moved, if only a little
        before = now


def test_the_wobble_is_slow_and_small_so_nothing_flashes():
    mark = endcard.Mark()
    seconds_a_turn = endcard.TURN / end_card.HZ
    assert seconds_a_turn >= 2                               # far under three flashes a second
    assert grid.MARK.width * grid.MARK.height < 0.02 * layout.FRAME_W * layout.FRAME_H      # a small part of the frame
    step = end_card.HZ / 60
    moved = max(abs(a - b) for k in range(240) for a, b in zip(mark.shifts(k * step), mark.shifts((k + 1) * step)))
    assert moved * 1080 / layout.FRAME_H < 1                 # no line moves a whole pixel between two frames


def test_the_mark_is_the_sites_icon_with_the_videos_colors():
    from sitegen import favicon
    assert (endcard.GLASS, endcard.GRAY, endcard.WHITE) == (favicon.GLASS, favicon.GRAY, favicon.WHITE)
    assert endcard.POST_SPAN == favicon.POST_SPAN


def test_two_frames_of_the_drawn_mark_differ(tmp_path, cards):
    stage = endcard.stage(cards["television"])
    stage.seek(0.0)
    a = np.asarray(Image.open(qa.render_still(stage.mobjects(), tmp_path / "a.png", pixel_height=270)).convert("L"), dtype=int)
    stage.seek(0.5)
    b = np.asarray(Image.open(qa.render_still(stage.mobjects(), tmp_path / "b.png", pixel_height=270)).convert("L"), dtype=int)
    changed = np.abs(a - b) > 6
    assert changed.any()
    rows, cols = np.nonzero(changed)
    left, top, width, height = grid.pixels(grid.MARK, height=270)
    assert cols.min() >= left - 1 and cols.max() <= left + width + 1          # only the mark moves
    assert rows.min() >= top - 1 and rows.max() <= top + height + 1


# ---- the clip, and joining it on ----------------------------------------------------------------------

def test_the_clip_lasts_exactly_its_seconds_with_one_clean_beat(tmp_path):
    code = end_card.main(["--video", "television", "--quality", "draft", "--seconds", "6", "--out", str(tmp_path),
                          "--media-dir", str(tmp_path / "media"), "--no-join"])
    assert code == 0
    record = json.loads((tmp_path / "television" / "beats" / "end_card_seconds6_draft.json").read_text())
    assert record["seconds"] == 6.0 and [beat["lint"] for beat in record["beats"]] == [[]]
    clip = tmp_path / "television" / "end_card_seconds6_draft.mp4"
    frames = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                             "stream=nb_read_frames", "-of", "csv=p=0", str(clip)], capture_output=True, text=True)
    assert int(frames.stdout.strip()) == 6 * 15
    assert (tmp_path / "television" / record["beats"][0]["still"]).exists()


def clip(path: Path, size: str, rate: int, seconds: float) -> Path:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"testsrc=size={size}:rate={rate}", "-t",
                    str(seconds), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


def test_a_card_is_joined_to_a_video_of_the_same_format_frame_for_frame(tmp_path):
    video, card = clip(tmp_path / "v.mp4", "320x180", 30, 2), clip(tmp_path / "c.mp4", "320x180", 30, 1)
    whole = end_card.joined(video, card, tmp_path / "whole.mp4")
    assert end_card.frames(whole) == end_card.frames(video) + end_card.frames(card) == 90


def test_a_card_of_another_size_or_speed_is_not_joined(tmp_path):
    video = clip(tmp_path / "v.mp4", "320x180", 30, 1)
    for size, rate in (("320x180", 15), ("160x90", 30)):
        with pytest.raises(ValueError, match="not the same"):
            end_card.joined(video, clip(tmp_path / "c.mp4", size, rate, 1), tmp_path / "whole.mp4")
    assert not (tmp_path / "whole.mp4").exists()


def test_a_card_encoded_another_way_is_not_joined(tmp_path):
    """The same size and speed, but a stream the video's decoder settings do not fit."""
    video = clip(tmp_path / "v.mp4", "320x180", 30, 1)
    other = tmp_path / "c.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=30", "-t", "1",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-refs", "5", "-level", "5.1", str(other)], check=True)
    assert {"level", "refs"} <= set(end_card.format_of(video))
    with pytest.raises(ValueError, match="not the same"):
        end_card.joined(video, other, tmp_path / "whole.mp4")


def test_the_end_of_a_joined_video_is_played_back_before_it_is_kept(tmp_path):
    video, card = clip(tmp_path / "v.mp4", "320x180", 30, 2), clip(tmp_path / "c.mp4", "320x180", 30, 1)
    whole = end_card.joined(video, card, tmp_path / "whole.mp4")
    assert end_card.plays(whole)
    broken = tmp_path / "broken.mp4"
    data = bytearray(whole.read_bytes())
    start = bytes(data).rfind(b"mdat") if b"mdat" in data else len(data) // 2
    for i in range(start + 2000, min(len(data), start + 6000)):
        data[i] = 0xFF                                         # spoil a stretch of the pictures
    broken.write_bytes(bytes(data))
    assert not end_card.plays(broken)


def test_the_joined_videos_timing_file_is_the_videos_with_the_card_after_it(tmp_path):
    timing = {"name": "v", "seconds": 100.0, "acts": [{"act": "hook", "title": "", "start": 0.0, "seconds": 100.0,
                                                       "captions": [], "cards": [], "beats": []}]}
    card = {"name": "end_card", "act": "end card", "title": "", "seconds": 15.0, "captions": [], "cards": [],
            "beats": [{"name": "end card", "seconds": 0.6, "lint": []}]}
    whole = end_card.timing_with_card(timing, card, "v_with_end_card")
    assert whole["seconds"] == 115.0 and whole["name"] == "v_with_end_card"
    assert whole["acts"][-1]["start"] == 100.0 and whole["acts"][-1]["beats"][0]["seconds"] == 100.6
    assert timing["seconds"] == 100.0 and len(timing["acts"]) == 1            # what it was given is left as it was


def test_the_help_text_is_the_scripts_header():
    done = subprocess.run([str(ROOT / "venv/bin/python"), str(ROOT / "viz/end_card.py"), "--help"], capture_output=True, text=True)
    assert done.returncode == 0 and "--video" in done.stdout and "--seconds" in done.stdout and "OUTPUT" in done.stdout


def test_a_video_that_is_not_one_of_the_series_is_refused_by_name(tmp_path, capsys):
    assert end_card.main(["--video", "nothing", "--out", str(tmp_path)]) == 2
    said = capsys.readouterr().err
    assert "nothing" in said and "television" in said and "color-under" in said
    assert list(tmp_path.iterdir()) == []                      # nothing is made for a card that cannot be


def test_a_card_cannot_be_longer_or_shorter_than_an_end_screen(tmp_path, capsys):
    for seconds in ("4", "21"):
        with pytest.raises(SystemExit):
            end_card.main(["--video", "television", "--seconds", seconds, "--out", str(tmp_path)])
        assert "--seconds" in capsys.readouterr().err


def test_a_card_at_another_quality_than_the_videos_is_made_and_not_joined(tmp_path, capsys):
    code = end_card.main(["--video", "s-video", "--quality", "draft", "--seconds", "5", "--out", str(tmp_path),
                          "--media-dir", str(tmp_path / "media")])
    assert code == 0 and "not joined" in capsys.readouterr().out
    assert sorted(p.name for p in (tmp_path / "s-video").glob("*.mp4")) == ["end_card_seconds5_draft.mp4"]
