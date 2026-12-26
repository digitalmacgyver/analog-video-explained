"""The comparison on a real tape: what the pages are given by the build.

The viewer, the freeze frames, the tables and every count and figure are
written by the build from the matrix (`recordings.yml`), from what the media
tool recorded (`media.json`) and from the copy of the clipping figures
(`clipping.json`). Nothing of them is typed into a page.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import config, render, tape, tapepages

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def pages() -> tapepages.TapePages:
    return tapepages.TapePages.load(ROOT)


@pytest.fixture(scope="module")
def ctx():
    site = config.load_site(ROOT)
    return render.Context(page=site.pages["tape-edge"], site=site, todos=[], assets=[])


def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def in_order(pages) -> list[str]:
    """The recordings that are used, deck by deck: the order of the lists, the freeze frames and the table."""
    ids = [row.id for _, rows in pages.groups() for row in rows]
    assert sorted(ids) == sorted(row.id for row in pages.matrix.used)
    return ids


# ---- the viewer ----------------------------------------------------------------------------

def test_each_side_of_the_viewer_offers_every_recording_that_is_used_and_no_other(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    used = in_order(pages)
    for side in ("left", "right"):
        select = soup.select_one(f'select[data-side="{side}"]')
        assert [o["value"] for o in select.find_all("option")] == used
    assert len(soup.find_all("video")) == 2


def test_the_recordings_are_offered_under_their_deck_and_its_settings(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    groups = [g["label"] for g in soup.select_one('select[data-side="left"]').find_all("optgroup")]
    assert groups[0] == "Panasonic AG-1980, TBC off"
    assert "Panasonic AG-DS555, TBC on, noise reduction on" in groups and "JVC SRMV50, TBC on" in groups
    assert len(groups) == len(set(groups))
    first = soup.select_one('select[data-side="left"] optgroup option')
    assert "Panasonic" not in first.get_text() or "ES35V" in first.get_text()     # an option is the path, not the deck again


def test_the_viewer_starts_on_the_two_recordings_the_matrix_names(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    scene = pages.matrix.scene
    for side in ("left", "right"):
        chosen = soup.select_one(f'select[data-side="{side}"] option[selected]')
        assert chosen["value"] == scene[side]
        video = soup.select_one(f'.compare-panel[data-side="{side}"] video')
        assert video.find("source")["src"].endswith(f"media/tape/{scene[side]}.mp4")
        assert video["poster"].endswith(f"media/tape/{scene[side]}.png")
        assert video.get("aria-label")
        said = soup.select_one(f'.compare-side[data-side="{side}"] label').get_text(" ", strip=True)
        assert pages.matrix.deck_label(pages.matrix.row(scene[side])) in said      # the list shows only the path
    assert scene["left"] != scene["right"]


def test_the_viewer_carries_what_its_script_needs_for_every_recording(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    data = json.loads(soup.select_one("script.compare-data").string)
    assert [clip["id"] for clip in data["clips"]] == in_order(pages)       # so "Next" follows the list
    one = data["clips"][0]
    assert set(one) >= {"id", "deck", "path", "video", "still", "mb"}
    assert data["frames"] == pages.made["frames"] and data["still"] == pages.made["still"]
    assert abs(data["fps"] - 15000 / 1001) < 1e-6
    figure = soup.select_one("figure.compare")
    assert figure.find("script", src=True)["src"].endswith("assets/compare.js")


def test_a_reader_without_scripts_still_has_two_videos_with_controls(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    assert all(video.has_attr("controls") for video in soup.find_all("video"))
    assert soup.select_one(".compare-bar").has_attr("hidden")          # the shared controls appear when the script runs


def test_every_clip_and_still_the_pages_show_is_handed_to_the_build_to_copy(pages, ctx):
    pages.shortcodes()["tape-compare"]([], ctx)
    wanted = dict((where, src) for src, where in pages.media)
    for row in pages.matrix.used:
        assert wanted[f"media/tape/{row.id}.mp4"].name == f"{row.id}.mp4"
        assert wanted[f"media/tape/{row.id}.png"].name == f"{row.id}.png"


# ---- the freeze frames ---------------------------------------------------------------------

def test_there_is_a_freeze_frame_of_every_recording_that_is_used_each_described_in_words(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-stills"]([], ctx))
    stills = soup.select("figure.still")
    assert [s["data-id"] for s in stills] == in_order(pages)
    for still in stills:
        img = still.find("img")
        assert img["alt"].strip() and img["loading"] == "lazy" and img["width"] and img["height"]
        assert {b["data-to"] for b in still.find_all("button")} == {"left", "right"}


# ---- the tables ----------------------------------------------------------------------------

def test_the_table_of_recordings_has_a_row_for_each_that_is_used(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-recordings"]([], ctx))
    rows = soup.select("tbody tr")
    assert len(rows) == len(pages.matrix.used)
    heads = [th.get_text(" ", strip=True) for th in soup.select("thead th")]
    assert heads[:4] == ["Deck", "Deck's TBC", "Deck's noise reduction", "From the deck's S-Video output to the recording"]
    cells = [td.get_text(" ", strip=True) for td in rows[0].find_all(["th", "td"])]
    assert cells[0] == "Panasonic AG-1980" and cells[1] == "off" and cells[2] == ""
    assert "not recorded" not in soup.get_text()


def test_the_tape_pages_do_not_remark_on_settings_that_no_name_gives():
    """The owner's rule (2026-12-25): a setting thought to matter is in the file name, and where a name gives
    none the pages say nothing of it."""
    for page in sorted((ROOT / "blogs/tape_comparison").glob("*.md")):
        text = " ".join(page.read_text(encoding="utf-8").split())
        for words in ("not recorded", "not in a name were", "names no setting", "no name gives", "default settings"):
            assert words not in text, (page.name, words)


def test_the_table_of_what_is_left_out_says_why(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-left-out"]([], ctx))
    rows = soup.select("tbody tr")
    assert len(rows) == len(pages.matrix.rows) - len(pages.matrix.used)
    assert all(tr.find_all("td")[-1].get_text(strip=True) for tr in rows)


def test_counts_are_looked_up(pages, ctx):
    count = pages.shortcodes()["tape-count"]
    assert count(["used"], ctx) == str(len(pages.matrix.used))
    assert count(["all"], ctx) == str(len(pages.matrix.rows))
    assert count(["left-out"], ctx) == str(len(pages.matrix.rows) - len(pages.matrix.used))
    assert count(["decks", "words"], ctx) == "three"
    with pytest.raises(render.RenderError):
        count(["nonsense"], ctx)


def test_facts_of_the_clips_are_looked_up_from_what_the_media_tool_recorded(pages, ctx):
    fact = pages.shortcodes()["tape-fact"]
    assert fact(["columns"], ctx) == "64" and fact(["wide"], ctx) == "six"
    assert fact(["shown-seconds"], ctx) == str(round(pages.made["seconds"]))
    assert re.fullmatch(r"\d+(\.\d)? MB", fact(["megabytes"], ctx))
    assert re.fullmatch(r"\d+ by \d+", fact(["size"], ctx))
    with pytest.raises(render.RenderError):
        fact(["nonsense"], ctx)


def test_nothing_is_open_about_the_home_tape_so_its_page_has_no_list(pages, ctx):
    """The last question was whether the captures of eleven recordings still existed. They were found on 2026-12-25."""
    assert pages.matrix.open_items() == []
    with pytest.raises(render.RenderError, match="nothing is open"):
        pages.shortcodes()["tape-open"]([], ctx)
    text = (ROOT / "blogs/tape_comparison/left_edge.md").read_text(encoding="utf-8")
    assert "{{tape-open}}" not in text and "not yet confirmed" not in text and "has not yet said" not in " ".join(text.split())


# ---- clipping ------------------------------------------------------------------------------

def test_the_clipping_figures_are_the_reports_own_and_name_recordings_in_the_matrix(pages):
    data = json.loads((ROOT / tape.DATA / "clipping.json").read_text(encoding="utf-8"))
    assert [w["id"] for w in data["windows"]] == ["10-25", "10-20", "20-25"]
    for window in data["windows"]:
        for clip in window["clips"]:
            pages.matrix.row(clip["recording"])                     # raises if the matrix has no such recording
            assert clip["black"] > 0 and clip["white"] > 0 and clip["chroma"] == 0
    text = (ROOT / tape.DATA / "clipping.json").read_text(encoding="utf-8")
    assert not render.LOCAL_PATH.search(text) and ".mov" not in text


def test_the_clipping_table_shows_each_recording_of_a_window_with_its_share_of_the_picture(pages, ctx):
    soup = soup_of(pages.shortcodes()["tape-clipping"](["10-25"], ctx))
    rows = soup.select("tbody tr")
    assert len(rows) == 3
    cells = [c.get_text(" ", strip=True) for c in rows[0].find_all(["th", "td"])]
    assert cells[0].startswith("Snell & Wilcox MACH HD")
    assert re.fullmatch(r"[\d,]+ \(\d\.\d\d%\)", cells[1]) and re.fullmatch(r"[\d,]+ \(\d\.\d\d%\)", cells[2])
    with pytest.raises(render.RenderError):
        pages.shortcodes()["tape-clipping"](["1-2"], ctx)


# ---- the pages themselves --------------------------------------------------------------------

def tape_pages(site):
    return [p for p in site.pages.values() if p.status == "published" and p.source
            and p.source.parent.name == "tape_comparison"]


def test_no_measured_figure_is_typed_into_a_page_of_the_comparison():
    from sitegen import evaldata
    site = config.load_site(ROOT)
    found = tape_pages(site)
    assert len(found) >= 2
    allowed = tape.Matrix.load(ROOT).raw.get("constants") or []
    for page in found:
        text = (ROOT / page.source).read_text(encoding="utf-8")
        assert evaldata.typed_figures(text, allowed) == [], page.id
        plain = render.SHORTCODE.sub("", text)
        # "two recordings" is any pair of them; a larger number, in figures or in words, is a count of the data
        typed = re.findall(r"\b(?:\d+|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+(?:of\s+the\s+)?"
                           r"(?:recordings|clips|captures|files|decks|machines|stretches|tables|paths|seconds)\b",
                           plain, flags=re.I)
        assert typed == [], f"{page.id}: a typed count"
        assert not re.search(r"\bDecember 20\d\d\b", plain), f"{page.id}: a typed date of a round of recordings"


def test_the_rounds_the_decks_and_the_stretches_are_counted_and_named_from_the_data(pages, ctx):
    codes = pages.shortcodes()
    assert codes["tape-fact"](["deck-names"], ctx) == "a Panasonic AG-1980, a Panasonic AG-DS555 and a JVC SRMV50"
    assert codes["tape-fact"](["earlier-round"], ctx) == "December 2025"
    assert codes["tape-fact"](["later-round"], ctx) == "December 2026"
    later = [row for row in pages.matrix.used if row.file.startswith("hstab ")]
    assert codes["tape-count"](["later"], ctx) == str(len(later)) and len(later) == 4
    assert codes["tape-count"](["later", "words"], ctx) == "four"
    assert codes["tape-fact"](["later-start"], ctx) == "ten"                 # seconds into them the scene begins
    assert {row.start_s for row in later} == {10.0}
    assert codes["tape-count"](["windows", "words"], ctx) == "three"
    assert codes["tape-count"](["decks", "words", "capital"], ctx) == "Three"


def test_what_a_page_hands_its_script_is_checked_for_private_text_too(pages, ctx):
    """The viewer's list of clips is data inside the page, not text on it. A path or a name there is as
    public as one in a sentence, so the build's check reads it as well."""
    held = '<p>fine</p><script type="application/json">{"video": "/home/someone/clips/a.mp4", "deck": "Lakeside"}</script>'
    found = render.private_text(held, ["Lakeside"])
    assert "/home/" in found and "Lakeside" in found
    viewer = pages.shortcodes()["tape-compare"]([], ctx)
    assert render.private_text(viewer, pages.matrix.private_words()) == []


def test_the_page_with_the_viewer_says_what_the_small_clips_can_and_cannot_show():
    site = config.load_site(ROOT)
    text = (ROOT / site.pages["tape-edge"].source).read_text(encoding="utf-8").lower()
    assert "compress" in text                 # the risk the author asked to be noted
    assert "deinterlac" in text               # and that the clips shown were processed before that


# ---- what the clipping page says in words must hold in the figures ---------------------------

def test_what_the_clipping_page_says_of_its_tables_holds_in_the_figures():
    """The page says: in every table the MACH HD least and the X75-A3D most at both ends; the two X50
    recordings between them and close to each other, TBC on a little lower at black and a little higher at
    white; no color clipped; the later stretch worse than the earlier through the three paths in both."""
    data = json.loads((ROOT / tape.DATA / "clipping.json").read_text(encoding="utf-8"))
    windows = {w["id"]: {c["recording"]: c for c in w["clips"]} for w in data["windows"]}
    mach, x75 = "ds555tbc0-machhd-syncon-combon-accon-04", "ds555tbc0-leitch-x75-a3d-tbcon-04"
    off, on = "ds555tbc0-leitch-x50-tbcoff-04", "ds555tbc0-leitch-x50-tbcon-04"
    for clips in windows.values():
        for end in ("black", "white"):
            order = sorted(clips, key=lambda name: clips[name][end])
            assert order[0] == mach and order[-1] == x75
        assert all(clip["chroma"] == 0 for clip in clips.values())
    both = windows["10-20"]
    for end in ("black", "white"):
        assert abs(both[on][end] - both[off][end]) / both[off][end] < 0.05
        between = sorted(both, key=lambda name: both[name][end])[1:-1]
        assert set(between) == {on, off}
    assert both[on]["black"] < both[off]["black"] and both[on]["white"] > both[off]["white"]
    assert on not in windows["20-25"] and len(windows["20-25"]) == 3
    for name, early in windows["10-20"].items():
        if name in windows["20-25"]:
            late = windows["20-25"][name]
            assert late["black"] > early["black"] and late["white"] > early["white"]


def test_the_mach_hds_settings_on_the_clipping_page_are_the_reports():
    data = json.loads((ROOT / tape.DATA / "clipping.json").read_text(encoding="utf-8"))
    said = {c["recording"]: c.get("settings", "") for w in data["windows"] for c in w["clips"]}
    assert said["ds555tbc0-machhd-syncon-combon-accon-04"] == "Analog pedestal in enabled, black +0.0 mV, contrast +0.0 dB"
    assert all("not recorded" in words for name, words in said.items() if "leitch" in name)


# ---- a recording that is switched off leaves the built site ----------------------------------

def test_a_clip_no_page_shows_is_taken_out_of_the_built_folder(tmp_path, pages):
    """The built folder is published whole, so a clip left there from an earlier build (its recording
    since switched off in the matrix) would go out with it. The build removes what no page shows."""
    from sitegen import build

    out = tmp_path / "site"
    shown = pages.matrix.used[0].id
    folder = out / "media" / "tape"
    folder.mkdir(parents=True)
    for name in ("switched-off.mp4", "switched-off.png", f"{shown}.mp4"):
        (folder / name).write_bytes(b"left from an earlier build")
    build.build(ROOT, out, media=False)
    assert not (folder / "switched-off.mp4").exists() and not (folder / "switched-off.png").exists()
    assert (folder / f"{shown}.mp4").exists()               # one that a page shows is left alone


def test_with_no_page_showing_a_clip_none_is_left_in_the_built_folder(tmp_path):
    """If the two pages are withdrawn (made drafts), no page shows a clip, and every clip has to go."""
    from sitegen import build

    folder = tmp_path / "media" / "tape"
    folder.mkdir(parents=True)
    (folder / "a.mp4").write_bytes(b"left from an earlier build")
    (tmp_path / "media" / "chapter.mp4").write_bytes(b"a video of the series")
    build.sweep(folder, shown=set())
    assert list(folder.iterdir()) == [] and (tmp_path / "media" / "chapter.mp4").exists()
    build.sweep(tmp_path / "media" / "not-there", shown=set())           # no folder: nothing to do


def test_the_builds_check_looks_for_the_words_of_the_private_file_name(tmp_path, pages):
    from sitegen import build

    assert build.private_names(ROOT) == pages.matrix.private_words()
    assert build.private_names(tmp_path) == []                           # a site with no tape comparison


def test_a_clip_made_with_another_cut_or_with_other_words_stops_the_page(pages, ctx):
    """After `tape_media.py --only`, or a change of a label in the matrix, some clips are behind. A page
    must not put them beside clips of another cut, or under words their band does not carry."""
    import copy

    assert pages.missing() == []
    made = copy.deepcopy(pages.made)
    a, b = pages.matrix.used[2].id, pages.matrix.used[5].id
    made["clips"][a]["made"]["still"] += 1              # made when the freeze frame was elsewhere
    made["clips"][b]["label"] = "something else"        # its band carries words the matrix no longer has
    behind = tapepages.TapePages(pages.matrix, made, pages.clipping, pages.edge)
    assert behind.missing() == [a, b]
    with pytest.raises(render.RenderError, match="tools/tape_media.py"):
        behind.shortcodes()["tape-compare"]([], ctx)


def test_the_viewers_bar_opens_on_the_freeze_frame_and_does_not_announce_every_picture(pages, ctx):
    """The pictures the two videos show before they are played are the freeze frames (their posters), so the
    bar says that picture. The count of pictures changes many times a second while playing: it is plain
    text, not a live region that a screen reader would read out each time; the slider says where it is."""
    soup = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    still = pages.made["still"] + 1
    words = f"picture {still} of {pages.made['frames']}"
    at = soup.select_one(".compare-at")
    assert at.name == "span" and at.get_text() == words and not at.has_attr("aria-live")
    scrub = soup.select_one("input.compare-scrub")
    assert scrub["value"] == str(still) and scrub["aria-valuetext"] == words
    stage = soup.select_one(".compare-stage")
    assert stage["role"] == "group" and stage.get("aria-label")


# ---- a box of settings on each recording's name -------------------------------------------------------

def new_ctx():
    site = config.load_site(ROOT)
    return render.Context(page=site.pages["tape-edge"], site=site, todos=[], assets=[])


def box_of(pages, key: str) -> BeautifulSoup:
    ctx = new_ctx()
    pages.shortcodes()["tape-recordings"]([], ctx)
    return soup_of(ctx.tips[f"rec-{key}"])


def test_each_recording_in_the_table_opens_a_box_of_its_settings(pages):
    ctx = new_ctx()
    soup = soup_of(pages.shortcodes()["tape-recordings"]([], ctx))
    spans = soup.select("tbody td span.dev[data-tip]")
    assert [span["data-tip"] for span in spans] == [f"rec-{key}" for key in in_order(pages)]
    for span in spans:
        assert span["aria-describedby"] == "tip-" + span["data-tip"] and span.get("tabindex") == "0"
        assert span["data-tip"] in ctx.tips


def test_a_box_gives_the_deck_each_device_and_each_setting_in_the_signals_order(pages):
    box = box_of(pages, "ds555tbc0-lg-leitchtbc0-04")
    assert [p.get_text() for p in box.select(".tip-head")] == ["Panasonic AG-DS555", "LG RC199H", "Leitch X75-PQM",
                                                               "Blackmagic Design DeckLink Studio 4K"]
    assert [p.get_text() for p in box.select(".tip-set")] == ["TBC: Off", "Noise reduction: Off", "TBC Mode: Off"]
    assert [p.get_text() for p in box.select(".tip-in")] == ["S-Video to", "component to", "SDI to"]
    assert any("LG RC199H" in p.get_text() and "component output" in p.get_text() for p in box.select(".tip-note"))


def test_a_box_says_which_of_its_lines_are_the_owners_rule_and_not_the_name(pages):
    """How the card was reached, and the DPS 470's modes, where the file name is silent."""
    box = box_of(pages, "ag1980tbc0-dpstbc1-04-04")
    assert [p.get_text() for p in box.select(".tip-set")] == ["TBC: Off", "TBC: On", "Sync Mode: TBC", "TBC Mode: Normal"]
    notes = " ".join(p.get_text() for p in box.select(".tip-note"))
    assert "Sync Mode" in notes and "not in the file name" in notes and "owner" in notes
    assert "SDI" in notes and "does not say how" in notes
    named = box_of(pages, "ds555tbc1nr1-es35v-component-direct-04")      # a name that says it all
    assert "does not say how" not in " ".join(p.get_text() for p in named.select(".tip-note"))
    named = box_of(pages, "ag1980tbc1-es35v-04")                         # the original capture's name gives S-Video
    assert [p.get_text() for p in named.select(".tip-in")] == ["S-Video to", "S-Video to"]
    said = " ".join(p.get_text() for p in named.select(".tip-note"))
    assert "does not say how" not in said and "component inputs" not in said and "misspelled" in said
    unit = box_of(pages, "ag1980tbc1-dvstc100setup0-04")
    assert [p.get_text() for p in unit.select(".tip-in")] == ["S-Video to", "component to"]
    said = " ".join(p.get_text() for p in unit.select(".tip-note"))
    assert "no SDI output" in said and "By the owner's account" in said         # the owner's, 2026-12-25
    assert "component inputs" in said and "taken to be" not in said and "reading" not in said


def test_the_table_of_what_is_left_out_gives_each_path_as_its_name_has_it(pages, ctx):
    """That table has no boxes, so it shows nothing that a name does not say."""
    text = soup_of(pages.shortcodes()["tape-left-out"]([], ctx)).get_text(" ")
    assert "AJA FS1" in text and "bmasdi" not in text and "SDI \u2192" not in text and "\u2192 SDI" not in text


def test_the_page_does_not_say_that_only_names_are_shown_now_that_a_box_has_the_owners_rules():
    page = " ".join((ROOT / "blogs/tape_comparison/left_edge.md").read_text().split())
    assert "Nothing else about how a device was set is recorded" not in page
    assert "the owner's rule" in page and "says which lines" in page
    assert "it is not confirmed" not in page and "playback of its own" in page          # the owner, 2026-12-25
    assert "QTGMC" in page and "VapourSynth" in page and "SMPTE 170M" in page           # the owner's account of the script
    assert "details not yet confirmed](#details-not-yet-confirmed)" not in page         # `dpstbc1` is settled
    assert "appears under the word its file name uses" not in page      # no recording that is shown has such a device


def test_the_lists_and_the_table_say_how_each_recording_reached_the_card(pages, ctx):
    viewer = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    options = [o.get_text() for o in viewer.select('select[data-side="left"] option')]
    assert "AJA FS1 \u2192 SDI" in options and "Panasonic ES35V \u2192 S-Video" in options
    assert not any(text.endswith("SDI \u2192 Blackmagic Design DeckLink Studio 4K") for text in options)   # a list leaves the card off
    assert not any(text.endswith("component \u2192 Blackmagic Design DeckLink Studio 4K") for text in options)
    table = soup_of(pages.shortcodes()["tape-recordings"]([], new_ctx()))
    cells = [span.get_text() for span in table.select("tbody td span.dev")]
    assert "AJA FS1 \u2192 SDI \u2192 Blackmagic Design DeckLink Studio 4K" in cells
    assert "no processor is named" not in cells              # the owner has said where the one such recording went


def test_a_box_says_where_the_owner_has_put_a_file_name_right(pages):
    bare = box_of(pages, "srmv50tbc1-04")
    assert [p.get_text() for p in bare.select(".tip-in")] == ["S-Video to"]
    said = " ".join(p.get_text() for p in bare.select(".tip-note"))
    assert "file name does not say" in said and "owner" in said


def test_the_recording_that_broke_off_is_noted_as_what_its_files_show(pages):
    """The owner, 2026-12-25: worth noting that the JVC's signal was too unstable to be captured. The capture it
    is said of ends with a picture missing as the tape starts to play, and it had no processor in its path."""
    said = " ".join(p.get_text() for p in box_of(pages, "srmv50tbc1-04").select(".tip-note"))
    assert "second" in said and "broke off" in said
    text = " ".join((ROOT / "blogs/tape_comparison/left_edge.md").read_text(encoding="utf-8").split())
    part = text.split("**A recording that broke off.**")[1].split("**")[0]
    for words in ("JVC SRMV50", "straight into the capture card", "no processor", "before the scene", "By the owner's account",
                  "too unstable", "second", "For.A FA-9100"):
        assert words in part, words
    # the comparison in the note is with the same deck through that processor, its corrector off and on
    row = {row.id: row for row in pages.matrix.used}
    assert row["srmv50tbc1-04"].path == ["card"] and row["srmv50tbc1-04"].deck_tbc == "on"
    assert {row[i].deck_tbc for i in ("srmv50tbc0-fora-04", "srmv50tbc1-fora-04")} == {"off", "on"}


def test_a_box_says_what_a_deck_setting_the_name_leaves_out_is(pages):
    """A name that says nothing of the deck's noise reduction gets no line for it, and no guess. Where the
    original capture's name has it, the box gives it and says where it is from."""
    box = box_of(pages, "ds555tbc1-aja-04")
    assert not any("oise reduction" in p.get_text() for p in box.find_all("p"))
    box = box_of(pages, "ds555tbc0-lg-leitchtbc0-04")
    assert "Noise reduction: Off" in [p.get_text() for p in box.select(".tip-set")]
    assert any("original capture" in p.get_text() for p in box.select(".tip-note"))
    with_nr = next(row for row in pages.matrix.used if row.deck_nr)
    assert any(p.get_text().startswith("Noise reduction: ") for p in box_of(pages, with_nr.id).select(".tip-set"))


def test_a_box_says_what_enhancements_enabled_stands_for_only_where_it_is_set(pages):
    box = box_of(pages, "ds555tbc1-leitchtbc0tuned-04")
    assert "Enhancements Enabled" in [p.get_text() for p in box.select(".tip-set")]
    assert any("catch-all" in p.get_text() for p in box.select(".tip-note"))
    plain = box_of(pages, "ag1980tbc1-leitchtbc1-04-01")
    assert not any("catch-all" in p.get_text() for p in plain.select(".tip-note"))


def test_a_box_links_to_the_section_that_explains_the_settings(pages):
    link = box_of(pages, "ds555tbc0-lg-leitchtbc0-04").select_one(".tip-more a")
    assert link["href"] == "#settings-named-in-the-recordings"
    assert "\n### Settings named in the recordings\n" in (ROOT / "blogs/tape_comparison/left_edge.md").read_text()
    other = new_ctx()
    other.page = other.site.pages["tape-clipping"]
    assert pages.tip(pages.matrix.row("ds555tbc0-lg-leitchtbc0-04"), other)[1].count("tape-left-edge.html#settings-named") == 1


def test_the_freeze_frames_and_the_viewer_name_each_recording_with_its_box(pages):
    ctx = new_ctx()
    stills = soup_of(pages.shortcodes()["tape-stills"]([], ctx))
    assert [s["data-tip"] for s in stills.select("figcaption span.dev")] == [f"rec-{key}" for key in in_order(pages)]
    viewer = soup_of(pages.shortcodes()["tape-compare"]([], ctx))
    for side in ("left", "right"):
        name = viewer.select_one(f'.compare-panel[data-side="{side}"] .compare-path')
        assert "dev" in name["class"] and name["data-tip"] == f"rec-{pages.matrix.scene[side]}"
    # a reader may put any recording on either side, so the page holds every box, and the script is told which
    assert {f"rec-{key}" for key in in_order(pages)} <= set(ctx.tips)
    script = (ROOT / "site/static/compare.js").read_text()
    assert 'dataset.tip = "rec-" + clip.id' in script


def test_the_scene_and_the_stretch_of_it_that_the_clips_show_are_told_apart(pages, ctx):
    fact = pages.shortcodes()["tape-fact"]
    assert fact(["scene-seconds"], ctx) == str(pages.matrix.scene["seconds"])
    shown = float(fact(["cut-seconds"], ctx))
    since, until = pages.matrix.scene["shown"]
    assert shown == pytest.approx(until - since, abs=0.06) and shown < float(fact(["scene-seconds"], ctx))


def test_the_page_says_that_the_rest_of_the_scene_is_left_out_and_why():
    text = " ".join((ROOT / "blogs/tape_comparison/left_edge.md").read_text(encoding="utf-8").split())
    assert "{{tape-fact cut-seconds}} seconds" in text
    assert re.search(r"faces[^.]*\.[^.]*left out", text)
    limits = text[text.index("## Limitations"):]
    assert "{{tape-fact cut-seconds}}" in limits            # so short a stretch may miss a fault that comes and goes
