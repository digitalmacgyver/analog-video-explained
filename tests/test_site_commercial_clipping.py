"""Clipping and levels on the commercial tape: the owner's reports on the original captures.

The clips on the commercial tape's two pages of pictures were prepared for
viewing. On 2026-12-25 the owner found the captures they were made from and
ran a report on each folder of them (`bakeoff.json`): for each capture, how
much of the picture is piled up on one code at each end of the range, and
where the picture sits in the range. `tools/tape_media.py --tape twister
--clipping` copies those figures to `site/data/tape_twister/clipping.json`,
naming each capture by its recording in the matrix, and the page
`blogs/tape_comparison/commercial_clipping.md` is built from that copy.
Nothing of it is typed into the page.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import config, render, tape, tapepages

ROOT = Path(__file__).resolve().parents[1]
DATA = Path("site") / "data" / "tape_twister"
PAGE = "tape-commercial-clipping"
DECK_ALONE = "ds555tbc0-dnroff-direct"          # the one recording that is in both sets


# ---- a report like the owner's, small enough to read --------------------------------------------

def capture(file: str, *, black=None, white=None, lowest=64, highest=940, frames=4, levels=(2.0, 30.0, 95.0),
            below=0.0, above=0.0, area=(464, 672)) -> dict:
    """One capture of a report, with the parts the copy reads and some of the parts it must leave."""
    samples = area[0] * area[1] * frames
    luma = [0] * 1024
    luma[500] = samples
    side = lambda found: None if found is None else {"code": found[0], "px_per_frame": found[1], "pct": found[2]}
    return {"label": "a short label", "path": "/somewhere/on/a/disk/" + file, "file": file,
            "settings": "what the report says of the path",
            "histograms": {"frames": frames, "Y": luma}, "window_s": [1.001, 24.524],
            "clipping": {"black": side(black), "white": side(white), "lowest_code": lowest, "highest_code": highest,
                         "below_64_pct": below, "above_940_pct": above, "chroma_px_per_frame": 0.0},
            "levels": {"p1": levels[0], "p10": 9.0, "p50": levels[1], "p90": 60.0, "p99": levels[2]}}


def write_reports(tmp_path: Path, matrix: tape.Matrix, change=None) -> tape.Matrix:
    """A report for each set of the matrix's recordings in folders of `tmp_path`, and the matrix looking there.
    `change(set, captures)` may alter a set's captures before they are written."""
    spec = matrix.raw["clipping"]
    folders = {}
    for name, report in spec["reports"].items():
        folders[name] = tmp_path / name
        clips = [capture(row.file + ".avi", black=(64, 100.0, 0.03)) for row in matrix.rows if row.folder == name]
        if change:
            clips = change(name, clips) or clips
        target = folders[name] / report
        target.mkdir(parents=True)
        (target / "bakeoff.json").write_text(json.dumps({
            "created": "2026-12-25T04:19:33", "measured_area": {"rows": [6, 470], "columns": [28, 700]}, "clips": clips}))
    there = tape.Matrix.load(ROOT, DATA)
    there.scene = {**there.scene, "folders": {name: str(path) for name, path in folders.items()}}
    return there


@pytest.fixture(scope="module")
def matrix() -> tape.Matrix:
    return tape.Matrix.load(ROOT, DATA)


def test_a_capture_is_named_by_its_recording_and_nothing_of_its_file_is_kept(tmp_path, matrix):
    def change(name, clips):
        if name == "vcrs":
            clips[0] = capture(clips[0]["file"], black=(64, 367.25, 0.11778), lowest=64, highest=811,
                               levels=(1.6, 23.9, 76.94))
            clips[1] = capture(clips[1]["file"], black=(64, 225.0, 0.072), white=(940, 43.4, 0.0139), highest=940)

    got = tapepages.clipping_from_originals(write_reports(tmp_path, matrix, change))
    first, second = got["sets"]["vcrs"][:2]
    assert first == {"recording": "ag1980tbc0-direct", "black": {"code": 64, "samples": 367.25, "share": 0.1178},
                     "white": None, "lowest": 64, "highest": 811, "below": 0.0, "above": 0.0, "chroma": 0.0,
                     "levels": {"dark": 1.6, "middle": 23.9, "bright": 76.94}}
    assert second["recording"] == "ag1980tbc1-direct" and second["white"] == {"code": 940, "samples": 43.4, "share": 0.0139}
    text = json.dumps(got)
    for kept_out in (".avi", ".mov", "twister_", "/somewhere", "short label", "what the report says", str(tmp_path)):
        assert kept_out not in text, kept_out


def test_what_the_figures_were_counted_over_is_read_from_the_reports(tmp_path, matrix):
    got = tapepages.clipping_from_originals(write_reports(tmp_path, matrix))
    assert got["frames"] == 4 and got["seconds"] == 23.5 and got["made"] == "2026-12-25"
    assert got["area"] == {"rows": [6, 469], "columns": [28, 699]}       # the last row and column that are counted
    assert got["samples"] == 464 * 672
    assert got["range"] == {"black": 64, "white": 940}
    assert set(got["sets"]) == {"vcrs", "processors"}


def test_every_recording_that_is_shown_has_figures_in_its_set(tmp_path, matrix):
    got = tapepages.clipping_from_originals(write_reports(tmp_path, matrix))
    for name in ("vcrs", "processors"):
        assert [clip["recording"] for clip in got["sets"][name]] == [row.id for row in matrix.view(name).used]


def test_the_deck_alone_is_one_recording_whichever_folder_its_capture_is_in(tmp_path, matrix):
    """The folder of the processors holds the deck's capture under another name: the same file, byte for
    byte. Its figures belong to the recording both pages show."""
    got = tapepages.clipping_from_originals(write_reports(tmp_path, matrix))
    assert got["sets"]["processors"][0]["recording"] == DECK_ALONE
    assert "ds555tbc0-direct" not in json.dumps(got)


def test_a_capture_the_matrix_has_no_recording_for_is_refused(tmp_path, matrix):
    def change(name, clips):
        clips[0] = capture("twister_betamax_svideo_direct_trimmed.avi")

    with pytest.raises(tape.MatrixError, match="betamax"):
        tapepages.clipping_from_originals(write_reports(tmp_path, matrix, change))


def test_a_recording_that_is_shown_and_has_no_figures_is_refused(tmp_path, matrix):
    with pytest.raises(tape.MatrixError, match="no figures"):
        tapepages.clipping_from_originals(write_reports(tmp_path, matrix, lambda name, clips: clips[1:]))


def test_captures_counted_over_different_pictures_are_refused(tmp_path, matrix):
    """A share of the picture is compared between recordings only if each was counted over the same number
    of frames and the same area."""
    def other_frames(name, clips):
        clips[2] = capture(clips[2]["file"], frames=5)

    with pytest.raises(tape.MatrixError, match="frames"):
        tapepages.clipping_from_originals(write_reports(tmp_path / "a", matrix, other_frames))

    def other_area(name, clips):
        clips[2] = capture(clips[2]["file"], area=(460, 672))

    with pytest.raises(tape.MatrixError, match="area"):
        tapepages.clipping_from_originals(write_reports(tmp_path / "b", matrix, other_area))


# ---- the copy that is kept in the repo ----------------------------------------------------------

@pytest.fixture(scope="module")
def figures() -> dict:
    return json.loads((ROOT / DATA / "clipping.json").read_text(encoding="utf-8"))


def by_recording(figures: dict, name: str) -> dict[str, dict]:
    return {clip["recording"]: clip for clip in figures["sets"][name]}


def test_the_copy_names_recordings_of_the_matrix_and_no_file_or_folder(figures, matrix):
    text = (ROOT / DATA / "clipping.json").read_text(encoding="utf-8")
    assert not render.LOCAL_PATH.search(text)
    for kept_out in (".avi", ".mov", "twister_", "trimmed"):
        assert kept_out not in text, kept_out
    for name in ("vcrs", "processors"):
        assert [clip["recording"] for clip in figures["sets"][name]] == [row.id for row in matrix.view(name).used]


def test_the_deck_alone_has_the_same_figures_in_both_sets(figures):
    assert by_recording(figures, "vcrs")[DECK_ALONE] == by_recording(figures, "processors")[DECK_ALONE]


def test_a_share_is_the_samples_of_a_frame_over_the_area_that_was_counted(figures):
    for clips in figures["sets"].values():
        for clip in clips:
            for end in ("black", "white"):
                if clip[end]:
                    assert clip[end]["share"] == pytest.approx(clip[end]["samples"] / figures["samples"] * 100, abs=0.001)
            assert clip["lowest"] <= clip["highest"]
            assert clip["levels"]["dark"] < clip["levels"]["middle"] < clip["levels"]["bright"]


# ---- the page's tables, chart, counts and facts -------------------------------------------------

@pytest.fixture(scope="module")
def tapes() -> tapepages.Tapes:
    return tapepages.Tapes.load(ROOT)


@pytest.fixture(scope="module")
def site():
    return config.load_site(ROOT)


@pytest.fixture()
def ctx(site) -> render.Context:
    return render.Context(page=site.pages[PAGE], site=site, todos=[], assets=[])


def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def cells(row) -> list[str]:
    return [cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]


def test_the_clipping_page_is_given_every_recording_of_the_commercial_tape(tapes):
    mine = tapes.of(PAGE)
    assert mine.kind == "whole" and "set" not in mine.matrix.scene
    assert {row.id for row in mine.matrix.used} == ({row.id for row in tapes.of("tape-commercial-vcrs").matrix.used}
                                                    | {row.id for row in tapes.of("tape-commercial-processors").matrix.used})
    assert tapes.of("tape-clipping").kind == "edge"                      # the home tape's page is as it was


def test_the_table_of_the_decks_has_a_row_for_each_recording_with_its_deck_and_settings(tapes, ctx, figures):
    table = soup_of(tapes.shortcodes()["tape-clipping"](["vcrs"], ctx))
    heads = [th.get_text(" ", strip=True) for th in table.select("thead th")]
    assert heads[:2] == ["Deck", "Deck's settings"] and "Stuck at black" in heads and "Stuck at white" in heads
    assert not any("940" in head for head in heads)          # nothing lies above it in these, so no column for it
    rows = table.select("tbody tr")
    assert len(rows) == 12
    first = cells(rows[0])
    off = by_recording(figures, "vcrs")["ag1980tbc0-direct"]
    assert first[:2] == ["Panasonic AG-1980", "TBC off"]
    assert first[2:] == [str(off["lowest"]), f'{round(off["black"]["samples"]):,} ({off["black"]["share"]:.2f}%)',
                         str(off["highest"]), "none"]
    assert rows[0].select_one("span.dev[data-tip]")          # the settings open the recording's box
    assert "rec-ag1980tbc0-direct" in ctx.tips


def test_the_table_of_the_processors_names_each_path_and_what_lies_above_white(tapes, ctx, figures):
    table = soup_of(tapes.shortcodes()["tape-clipping"](["processors"], ctx))
    heads = [th.get_text(" ", strip=True) for th in table.select("thead th")]
    assert heads[0].startswith("From the deck") and any("940" in head for head in heads)
    rows = {cells(row)[0]: cells(row) for row in table.select("tbody tr")}
    assert len(rows) == 13 and "No processor" in rows
    assert rows["No processor"][-1] == "none"
    sdi = by_recording(figures, "processors")["ds555tbc0-aja-sdi"]
    assert rows["AJA FS1 → SDI"][-1] == f'{sdi["above"]:.1f}%'
    assert rows["AJA FS1 → SDI"][2] == "none"                 # nothing piled up at black


def test_a_pile_that_is_not_on_the_last_code_present_says_which_code_it_is_on(tapes, ctx, figures):
    """Through the card's component inputs the picture piles up on one code with a few strays above it."""
    clip = by_recording(figures, "processors")["ds555tbc0-dvsc-component"]
    assert clip["white"]["code"] < clip["highest"]
    table = soup_of(tapes.shortcodes()["tape-clipping"](["processors"], ctx))
    row = next(cells(row) for row in table.select("tbody tr") if cells(row)[0].startswith("DataVideo STC-100"))
    assert row[4].endswith(f'at code {clip["white"]["code"]}') and row[3] == str(clip["highest"])


def test_the_chart_of_levels_has_a_bar_for_each_recording_on_one_scale(tapes, ctx, figures):
    chart = soup_of(tapes.shortcodes()["tape-levels"](["vcrs"], ctx))
    assert [g.get_text(strip=True) for g in chart.select(".dot-rows .group")] == [
        "Panasonic AG-1980", "Panasonic AG-DS555", "JVC HR-S9600U", "Mitsubishi HS-HD2000U"]
    rows = chart.select(".dot-rows .row")
    assert len(rows) == 12
    clip = by_recording(figures, "vcrs")["ag1980tbc0-direct"]
    span = rows[0].select_one("i.range")["style"]
    left, width = (float(n) for n in re.findall(r"[\d.]+", span))
    top = tapepages.LEVELS_TOP
    assert left == pytest.approx(clip["levels"]["dark"] / top * 100, abs=0.01)
    assert left + width == pytest.approx(clip["levels"]["bright"] / top * 100, abs=0.01)
    assert rows[0].select_one("i.mark-mid") and rows[0].has_attr("tabindex") and json.loads(rows[0]["data-tip"])["rows"]
    # the same numbers as a table under the chart, for a reader who cannot use the bars
    table = chart.select_one("details.chart-data table")
    assert cells(table.select("tbody tr")[0])[-3:] == [f'{round(clip["levels"][k])}%' for k in ("dark", "middle", "bright")]
    assert chart.find(string=re.compile("code 64")) and chart.find(string=re.compile("code 940"))


def test_a_set_the_tape_does_not_have_stops_the_page(tapes, ctx):
    for code in ("tape-clipping", "tape-levels"):
        with pytest.raises(render.RenderError):
            tapes.shortcodes()[code](["betamax"], ctx)
        with pytest.raises(render.RenderError):
            tapes.shortcodes()[code]([], ctx)


def test_counts_and_facts_of_the_figures_are_looked_up(tapes, ctx, figures):
    codes = tapes.shortcodes()
    assert codes["tape-count"](["clipping", "vcrs", "words"], ctx) == "twelve"
    assert codes["tape-count"](["clipping", "processors"], ctx) == "13"
    assert codes["tape-count"](["clipping"], ctx) == "24"                 # one recording is in both sets
    assert codes["tape-fact"](["clipping-frames"], ctx) == str(figures["frames"])
    assert codes["tape-fact"](["clipping-seconds"], ctx) == f'{figures["seconds"]:.1f}'
    assert codes["tape-fact"](["clipping-samples"], ctx) == f'{figures["samples"]:,}'
    assert codes["tape-fact"](["range-black"], ctx) == "64" and codes["tape-fact"](["range-white"], ctx) == "940"
    assert codes["tape-fact"](["clipping-rows"], ctx) == "6 to 469"
    assert codes["tape-fact"](["clipping-columns"], ctx) == "28 to 699"


def test_a_range_of_a_figure_over_some_recordings_is_looked_up(tapes, ctx, figures):
    span = tapes.shortcodes()["tape-span"]
    vcrs = by_recording(figures, "vcrs")
    off = [round(clip["levels"]["bright"]) for name, clip in vcrs.items() if "tbc0" in name]
    on = [round(clip["levels"]["bright"]) for name, clip in vcrs.items() if "tbc1" in name]
    assert span(["vcrs", "bright", "tbc=off"], ctx) == f"{min(off)} to {max(off)}"
    assert span(["vcrs", "bright", "tbc=on"], ctx) == f"{min(on)} to {max(on)}"
    assert span(["vcrs", "lowest"], ctx) == "64"                          # one value in all: no "to"
    sdi = [clip["above"] for name, clip in by_recording(figures, "processors").items() if name.endswith(("sdi", "sdi-01"))]
    assert span(["processors", "above", "reach=sdi"], ctx) == f"{min(sdi):.1f} to {max(sdi):.1f}"
    assert span(["processors", "highest", "reach=component"], ctx) == "943"
    for wrong in (["vcrs", "loudness"], ["vcrs", "bright", "tbc=sideways"], ["processors", "black", "reach=sdi"]):
        with pytest.raises(render.RenderError):                          # the last: no such recording has a pile at black
            span(wrong, ctx)


# ---- the page ------------------------------------------------------------------------------------

def test_the_page_is_part_of_the_commercial_tapes_series_and_the_other_pages_lead_to_it(site):
    page = site.pages[PAGE]
    assert page.status == "published" and page.series == "tape-commercial"
    assert page.title == "Black and white clipping on a commercial tape"
    for other in ("tape-commercial-vcrs", "tape-commercial-processors", "tape-clipping"):
        assert f"{{{{page {PAGE} " in (ROOT / site.pages[other].source).read_text(encoding="utf-8"), other


def test_the_series_notice_no_longer_says_that_nothing_was_measured():
    """It was true of the two pages of pictures, and each of those still says it of itself. The notice is
    on this page too, where figures are given."""
    notice = render.NOTICES["tape-commercial"]
    assert "Nothing here was measured" not in notice and "one of the two pages" not in notice
    for page in ("commercial_decks.md", "commercial_processors.md"):
        assert "Nothing on this page was measured" in (ROOT / "blogs" / "tape_comparison" / page).read_text(encoding="utf-8")


def test_the_pages_of_pictures_say_that_the_recordings_are_not_at_one_level_and_the_figures_bear_it_out(figures, matrix):
    """The decks' page: on every deck the picture is brighter with the corrector on. The processors' page:
    the deck with no processor is the darkest, and through every processor the picture is brighter."""
    for page in ("commercial_decks.md", "commercial_processors.md"):
        assert "**Which brightness is right.**" in (ROOT / "blogs" / "tape_comparison" / page).read_text(encoding="utf-8")
    vcrs = by_recording(figures, "vcrs")
    rows = {row.id: row for row in matrix.view("vcrs").used}
    for deck in {row.deck for row in rows.values()}:
        off = [vcrs[name]["levels"]["middle"] for name, row in rows.items() if row.deck == deck and row.deck_tbc == "off"]
        on = [vcrs[name]["levels"]["middle"] for name, row in rows.items() if row.deck == deck and row.deck_tbc == "on"]
        assert off and on and max(off) < min(on), deck
    through = by_recording(figures, "processors")
    alone = through.pop(DECK_ALONE)
    assert all(clip["levels"]["middle"] > alone["levels"]["middle"] for clip in through.values())


def test_the_page_says_what_the_figures_can_and_cannot_show(site):
    text = (ROOT / site.pages[PAGE].source).read_text(encoding="utf-8")
    low = " ".join(text.lower().split())
    for code in ("{{tape-clipping vcrs}}", "{{tape-clipping processors}}", "{{tape-levels vcrs}}", "{{tape-levels processors}}"):
        assert code in text, code
    assert "## Limitations" in text
    assert "same level" in low                               # clipping compares only between recordings at one level
    assert "capture card" in low and "analog input" in low   # whose limits codes 64 and 940 are
    assert "as they were captured" in low or "as it was captured" in low
    assert "belongs to its owners" in low                    # the film
    assert "no overall score" in low or "no order of merit" in low
    assert "TO-COME" not in text


def test_what_the_page_says_of_the_decks_holds_in_the_figures(figures, matrix):
    """The page says: every recording straight from a deck has its lowest code at the bottom of the range
    and a pile there, and none goes above the top of the range; no recording with a deck's corrector off
    has a pile at white, and its picture sits lower than every recording with the corrector on; on each
    deck the picture sits higher with the corrector on; the AG-1980 with its sharpness at Max has more
    stuck at each end than at Min, at nearly the same levels."""
    vcrs = by_recording(figures, "vcrs")
    low, high = figures["range"]["black"], figures["range"]["white"]
    tbc = {row.id: row.deck_tbc for row in matrix.view("vcrs").used}
    for name, clip in vcrs.items():
        assert clip["lowest"] == low and clip["black"] and clip["black"]["code"] == low
        assert clip["highest"] <= high and clip["above"] == 0 and clip["below"] == 0 and clip["chroma"] == 0
        if tbc[name] == "off":
            assert clip["white"] is None
    off = [clip for name, clip in vcrs.items() if tbc[name] == "off"]
    on = [clip for name, clip in vcrs.items() if tbc[name] == "on"]
    assert len(off) == 4 and len(on) == 8
    for measure in ("middle", "bright"):
        assert max(clip["levels"][measure] for clip in off) < min(clip["levels"][measure] for clip in on)
    without = [name for name, clip in vcrs.items() if tbc[name] == "on" and clip["white"] is None]
    assert without == ["ag1980tbc1-sharpmin-direct-b2"]      # the one recording with a corrector on and no pile at white
    soft, sharp = vcrs["ag1980tbc1-sharpmin-direct-b2"], vcrs["ag1980tbc1-sharpmax-direct-b2"]
    assert sharp["black"]["share"] > soft["black"]["share"] and sharp["white"] and not soft["white"]
    for measure in ("dark", "middle", "bright"):
        assert abs(sharp["levels"][measure] - soft["levels"][measure]) < 1.0
    # the JVC and the Mitsubishi sit lower at the dark end than the two Panasonic decks, and have more stuck at black
    deck = {row.id: row.deck for row in matrix.view("vcrs").used}
    panasonic = [clip for name, clip in vcrs.items() if matrix.deck_name(deck[name]).startswith("Panasonic")]
    others = [clip for name, clip in vcrs.items() if not matrix.deck_name(deck[name]).startswith("Panasonic")]
    assert len(panasonic) == 7 and len(others) == 5
    assert max(clip["levels"]["dark"] for clip in others) < min(clip["levels"]["dark"] for clip in panasonic)
    assert min(clip["black"]["share"] for clip in others) > max(clip["black"]["share"] for clip in panasonic)


def test_what_the_page_says_of_the_processors_holds_in_the_figures(figures, matrix):
    """The page says: the deck alone is the only recording with a pile at black, and the only one with none
    at white, and its picture sits lowest, at the dark end too; the recordings that reached the card by SDI
    hold codes below the bottom of the analog inputs' range and above its top, and each has its pile at
    white on its own highest code; the two that came through the card's component inputs pile up on the top
    of that range, hold nothing beyond it but strays, and sit higher than every recording that came by SDI;
    no color is stuck; the Harris X50's two recordings are close."""
    rows = {row.id: row for row in matrix.view("processors").used}
    clips = by_recording(figures, "processors")
    low, high = figures["range"]["black"], figures["range"]["white"]
    reach = {name: tapepages.reach_word(row) for name, row in rows.items()}
    assert sorted(set(reach.values())) == ["component", "direct", "sdi"]
    assert [name for name, clip in clips.items() if clip["black"]] == [DECK_ALONE]
    assert [name for name, clip in clips.items() if not clip["white"]] == [DECK_ALONE]
    for measure in ("dark", "middle", "bright"):
        assert min(clips, key=lambda name: clips[name]["levels"][measure]) == DECK_ALONE
    for name, clip in clips.items():
        assert clip["chroma"] == 0
        if reach[name] == "sdi":
            assert clip["lowest"] < low and clip["highest"] > high and clip["white"]["code"] == clip["highest"]
            assert clip["above"] > 1.0
        else:
            assert clip["lowest"] >= low and clip["above"] < 0.1
    component = [name for name in clips if reach[name] == "component"]
    assert len(component) == 2
    for name in component:
        assert clips[name]["white"]["code"] == high and clips[name]["highest"] - high <= 3
    assert (min(clips[name]["levels"]["middle"] for name in component)
            > max(clip["levels"]["middle"] for name, clip in clips.items() if reach[name] == "sdi"))
    off, on = clips["ds555tbc0-leitch-x50-tbcoff-sdi-01"], clips["ds555tbc0-leitch-x50-tbcon-sdi-01"]
    assert abs(on["white"]["share"] - off["white"]["share"]) / off["white"]["share"] < 0.05
