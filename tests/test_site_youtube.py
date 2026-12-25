"""What goes to YouTube with each video: its title, its description, its chapters, and what its end card says.

The rules of YouTube's that are held to here were read on its own help pages on 2026-12-24 (the reference
index has them under `youtube_help`): a chapter list starts at 0:00, has at least three times in rising order
and no chapter shorter than ten seconds; a description has at most 5,000 characters.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from sitegen import config, youtube

ROOT = Path(__file__).resolve().parents[1]
SERIES = ["television", "videotape", "tbc", "tbc-kinds", "color", "comb", "s-video", "broadcast", "color-under"]


@pytest.fixture(scope="module")
def site() -> config.Site:
    return config.load_site(ROOT)


@pytest.fixture(scope="module")
def videos(site) -> list[youtube.Video]:
    return youtube.videos(site)


# ---- which videos, and where their articles are -------------------------------------------------

def test_the_videos_are_the_explainers_in_the_series_order(videos):
    assert [v.id for v in videos] == SERIES


def test_a_videos_article_is_at_the_sites_address(site, videos):
    first = videos[0]
    assert first.url == site.base_url + "explainers/how-a-television-draws-a-picture.html"
    assert all(v.url.startswith("https://") and v.url.endswith(".html") for v in videos)
    assert first.label == "Part 1" and first.title == "How a television draws a picture"


def test_the_short_address_is_the_sites_with_no_scheme_and_no_last_slash(site):
    short = youtube.short_address(site)
    assert site.base_url == f"https://{short}/" and " " not in short


def test_each_video_names_the_next_and_the_last_goes_back_to_the_first(videos):
    assert [v.next for v in videos] == SERIES[1:] + SERIES[:1]
    assert youtube.next_words(videos, videos[0]) == ("Next: Part 2", "Why videotape playback wobbles")
    assert youtube.next_words(videos, videos[-1]) == ("From the start: Part 1", "How a television draws a picture")


def test_a_video_knows_its_file_and_its_timing_file(videos):
    first = videos[0]
    assert first.file.name == "crt_illustration.mp4" and first.timing.name == "crt_illustration.json"
    assert first.file.parent.name == "media" and first.timing.parent.name == "beats"


def test_a_video_that_is_not_one_of_the_series_is_refused(site):
    with pytest.raises(KeyError, match="nothing"):
        youtube.video(site, "nothing")


# ---- times and chapters ---------------------------------------------------------------------------

def test_a_time_is_written_the_way_a_chapter_list_has_it():
    assert youtube.timestamp(0) == "00:00"                 # the form YouTube's help page asks the first one to have
    assert youtube.timestamp(31.7333) == "00:31"           # never later than the act begins
    assert youtube.timestamp(65) == "01:05"
    assert youtube.timestamp(754.9) == "12:34"
    assert youtube.timestamp(3605) == "1:00:05"


def acts(*parts) -> dict:
    out, start = [], 0.0
    for name, title, seconds in parts:
        out.append({"act": name, "title": title, "start": start, "seconds": seconds})
        start += seconds
    return {"seconds": start, "acts": out}


def test_chapters_are_the_acts_named_as_the_sites_buttons_name_them():
    timing = acts(("hook", "", 30.0), ("1", "1 \u00b7 Voltage in, brightness out", 25.0), ("2", "2 \u00b7 When becomes where", 40.0))
    assert youtube.chapters(timing) == [(0.0, "Opening"), (30.0, "Voltage in, brightness out"), (55.0, "When becomes where")]


def test_an_act_too_short_to_be_a_chapter_joins_the_one_before_it():
    timing = acts(("hook", "", 30.0), ("1", "1 \u00b7 A", 6.0), ("2", "2 \u00b7 B", 40.0), ("3", "3 \u00b7 C", 20.0), ("4", "4 \u00b7 D", 4.0))
    got = youtube.chapters(timing)
    # A lasts 6 s and D 4 s: each joins the chapter before it, and no chapter is named for an act it hardly holds
    assert got == [(0.0, "Opening"), (36.0, "B"), (76.0, "C")]
    starts = [start for start, _ in got]
    ends = starts[1:] + [timing["seconds"]]
    assert all(end - start >= 10 for start, end in zip(starts, ends))


def test_an_opening_too_short_to_be_a_chapter_joins_the_act_after_it():
    """The list must start at 00:00, so the first chapter takes the name of the act that fills it."""
    timing = acts(("hook", "", 6.0), ("1", "1 \u00b7 A", 40.0), ("2", "2 \u00b7 B", 40.0), ("3", "3 \u00b7 C", 40.0))
    assert youtube.chapters(timing) == [(0.0, "A"), (46.0, "B"), (86.0, "C")]


def test_fewer_than_three_chapters_is_no_chapter_list():
    assert youtube.chapters(acts(("hook", "", 30.0), ("1", "1 \u00b7 A", 60.0))) == []


def test_every_videos_chapters_keep_youtubes_rules(videos):
    for v in videos:
        timing = json.loads(v.timing.read_text())
        got = youtube.chapters(timing)
        starts = [start for start, _ in got]
        assert len(got) >= 3 and starts[0] == 0 and starts == sorted(starts), v.id
        assert all(b - a >= 10 for a, b in zip(starts, starts[1:] + [timing["seconds"]])), v.id
        assert all(title and "\u00b7" not in title for _, title in got), v.id


# ---- the title and the description ----------------------------------------------------------------

def test_a_title_has_the_videos_name_first_and_fits(site, videos):
    assert youtube.title(site, videos[0]) == "How a television draws a picture | Analog video from the ground up, Part 1"
    assert all(len(youtube.title(site, v)) <= youtube.TITLE_MOST for v in videos)


def test_a_title_too_long_for_youtube_is_refused(site, videos):
    import dataclasses
    with pytest.raises(ValueError, match="title"):
        youtube.title(site, dataclasses.replace(videos[0], title="A very long name " * 8))


def test_a_description_has_the_article_the_chapters_the_series_and_the_next_video(site, videos):
    v = videos[0]
    text = youtube.description(site, videos, v, json.loads(v.timing.read_text()))
    lines = text.splitlines()
    assert v.url in lines                                    # an address on a line of its own is made a link
    assert "00:00 Opening" in lines and any(line.endswith("Voltage in, brightness out") for line in lines)
    for other in videos:
        assert any(other.title in line for line in lines), other.id
    assert "Next: Part 2, Why videotape playback wobbles" in text
    assert site.base_url in lines and site.repo_url in text
    assert lines.index("00:00 Opening") > lines.index(v.url)   # the article comes before the list of chapters


def test_no_description_is_too_long_or_has_a_character_youtube_refuses(site, videos):
    for v in videos:
        text = youtube.description(site, videos, v, json.loads(v.timing.read_text()))
        assert len(text) <= youtube.DESCRIPTION_MOST, v.id
        assert "<" not in text and ">" not in text, v.id
        assert "{" not in text and "}" not in text, v.id          # nothing left unfilled


def test_a_video_with_a_youtube_id_is_linked_there_and_one_without_by_its_article(site, videos):
    v = videos[0]
    timing = json.loads(v.timing.read_text())
    ids = {"videotape": "abc123XYZ_-"}
    text = youtube.description(site, videos, v, timing, ids=ids)
    assert "https://www.youtube.com/watch?v=abc123XYZ_-" in text
    assert videos[2].url in text                             # no id for that one yet: its article instead


def test_no_personal_name_or_local_path_goes_into_a_description(site, videos):
    import subprocess
    name = subprocess.run(["git", "config", "user.name"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    email = subprocess.run(["git", "config", "user.email"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    for v in videos:
        text = "\n".join([youtube.description(site, videos, v, json.loads(v.timing.read_text())),
                          youtube.title(site, v), youtube.end_screen(videos, v)])
        assert "/home/" not in text and "/wintmp" not in text
        assert not name or name not in text
        assert not email or email not in text


# ---- the files ------------------------------------------------------------------------------------

def test_the_files_for_one_video_are_written_to_its_own_folder(tmp_path, site, videos):
    made = youtube.write(site, videos, videos[0], tmp_path)
    assert [path.relative_to(tmp_path).as_posix() for path in made] == ["television/title.txt", "television/description.txt",
                                                                        "television/end_screen.txt"]
    assert (tmp_path / "television/title.txt").read_text().strip() == youtube.title(site, videos[0])
    notes = (tmp_path / "television/end_screen.txt").read_text()
    assert "15 seconds" in notes and "Why videotape playback wobbles" in notes
    assert "pixels" in notes and "%" in notes                 # where the frame for the next video is


def test_beside_a_joined_video_the_files_are_about_that_file(tmp_path, site, videos):
    """Its card's own length in the end screen notes, and the card as the last chapter."""
    v = videos[0]
    timing = json.loads(v.timing.read_text())
    timing["acts"].append({"act": "end card", "title": "", "start": timing["seconds"], "seconds": 10.0,
                           "captions": [], "cards": [], "beats": []})
    card_at, timing["seconds"] = timing["seconds"], timing["seconds"] + 10.0
    beats = tmp_path / v.id / "beats"
    beats.mkdir(parents=True)
    (beats / f"{v.file.stem}_with_end_card.json").write_text(json.dumps(timing))
    youtube.write(site, videos, v, tmp_path)
    notes = (tmp_path / v.id / "end_screen.txt").read_text()
    assert "10 seconds" in notes and "15 seconds" not in notes
    lines = (tmp_path / v.id / "description.txt").read_text().splitlines()
    assert f"{youtube.timestamp(card_at)} The article, and the next video" in lines


def test_with_no_joined_video_the_notes_give_the_cards_usual_length(videos):
    assert "15 seconds" in youtube.end_screen(videos, videos[0])
    assert "8 seconds" in youtube.end_screen(videos, videos[0], seconds=8.0)


# ---- the command ----------------------------------------------------------------------------------

def test_the_command_writes_every_videos_files_and_says_what_waits(tmp_path, capsys, videos):
    import youtube_meta
    assert youtube_meta.main(["--out", str(tmp_path)]) == 0
    said = capsys.readouterr()
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(SERIES)
    assert all((tmp_path / name / "description.txt").stat().st_size > 500 for name in SERIES)
    waiting = sum(1 for v in videos if not v.youtube)
    assert (f"{waiting} of {len(videos)} videos have no YouTube id" in said.err) == bool(waiting)


def test_the_command_can_show_one_description_and_write_nothing(tmp_path, capsys, site, videos):
    import youtube_meta
    assert youtube_meta.main(["--print", "comb", "--out", str(tmp_path)]) == 0
    said = capsys.readouterr().out
    assert said.startswith(youtube.title(site, youtube.video(site, "comb"))) and "00:00 Opening" in said
    assert list(tmp_path.iterdir()) == []


def test_the_command_refuses_a_video_it_does_not_know(tmp_path, capsys):
    import youtube_meta
    assert youtube_meta.main(["--video", "nothing", "--out", str(tmp_path)]) == 2
    assert "no video is called" in capsys.readouterr().err


def test_the_card_joined_to_a_video_is_named_if_it_is_made_a_chapter():
    timing = acts(("hook", "", 30.0), ("1", "1 \u00b7 A", 40.0), ("end card", "", 15.0))
    assert youtube.chapters(timing)[-1] == (70.0, "The article, and the next video")
