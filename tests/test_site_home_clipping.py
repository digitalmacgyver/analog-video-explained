"""Clipping and levels on the home tape: the owner's report on the original captures.

On 2026-12-25 the owner found the captures that most of the home tape's
recordings of December 2025 were prepared from, and had one report made on
them: a table with a row for each capture, saying how much of the picture is
piled up on one code at each end of the range and where the picture sits in
it. `tools/tape_media.py --clipping` copies those figures to `captures` in
`site/data/tape_clip04/clipping.json`, naming each capture by its recording
in the matrix. The page `blogs/tape_comparison/clipping.md` is built from
that copy, and nothing of it is typed into the page.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import config, render, tape, tapepages

ROOT = Path(__file__).resolve().parents[1]
PAGE = "tape-clipping"
DIRECT, AJA = "ds555tbc1-direct-04", "ds555tbc1-aja-04"
MINI = "ag1980tbc1-bmasdi-04"        # by SDI, from a converter that made the deck's analog signal digital


# ---- a table like the owner's, small enough to read ---------------------------------------------

def line(recording: str, *, black=("4", "2.5000"), white=("1016", "0.0020"), codes=(4, 40, 288, 712, 840), lowest=4,
         highest=1016, below="12.0000", above="0.0800", whole="yes", frames=330, chroma="0.0000", note="") -> dict:
    """One row of the table: a recording is named as its file under sources/ is, up to the version."""
    p1, p5, p50, p95, p99 = codes
    return {"recording": recording, "file": f"orig/{recording}_orig.avi", "whole_scene": whole, "first_frame": "42",
            "frames_counted": str(frames), "lowest_code": str(lowest), "highest_code": str(highest),
            "black_code": black[0], "black_pct": black[1], "white_code": white[0], "white_pct": white[1],
            "below_64_pct": below, "above_940_pct": above, "p1_code": str(p1), "p5_code": str(p5),
            "median_code": str(p50), "p95_code": str(p95), "p99_code": str(p99), "average_code": "300.0",
            "chroma_pct": chroma, "note": note}


def table(tmp_path: Path, matrix: tape.Matrix, rows: list[dict], frames: int = 330) -> Path:
    """The rows given, and a plain one for every other recording that is shown: the table must have them all."""
    given = {row["recording"].split("_take")[0] for row in rows}
    rest = [line(name, frames=frames) for name in dict.fromkeys(tapepages.recording_of(matrix, row) for row in matrix.used)
            if name.split("_take")[0] not in given]
    path = tmp_path / "figures.csv"
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows + rest)
    return path


@pytest.fixture(scope="module")
def matrix() -> tape.Matrix:
    return tape.Matrix.load(ROOT)


NEW = {DIRECT: "clip04_ds555-tbcOn-nrOff_svideo_decklink", AJA: "clip04_ds555-tbcOn_svideo_aja"}      # their names under sources/


def test_a_recording_is_found_in_the_table_by_the_name_its_file_has_now(matrix):
    for old, new in NEW.items():
        assert tapepages.recording_of(matrix, matrix.row(old)) == new


def test_a_capture_is_named_by_its_recording_and_nothing_of_its_file_is_kept(tmp_path, matrix):
    got = tapepages.clipping_from_table(matrix, table(tmp_path, matrix, [
        line(NEW[AJA], note="brightness in 8-bit steps"),
        line(NEW[DIRECT], black=("64", "15.8160"), white=("", ""), lowest=64, highest=940, codes=(64, 64, 274, 704, 830),
             below="0.0000", above="0.0000")]))
    direct, aja = {c["recording"]: c for c in got["clips"]}[DIRECT], {c["recording"]: c for c in got["clips"]}[AJA]
    assert direct["black"] == {"code": 64, "share": 15.816} and direct["white"] is None
    assert (direct["lowest"], direct["highest"], direct["nr"]) == (64, 940, "off")
    assert aja["black"] == {"code": 4, "share": 2.5} and aja["white"] == {"code": 1016, "share": 0.002}
    assert aja["below"] == 12.0 and aja["above"] == 0.08 and aja["nr"] == "" and aja["chroma"] == 0
    assert aja["note"] == "brightness in 8-bit steps" and direct["note"] == ""
    # levels are in percent of the range from code 64 to code 940, as on the commercial tape's page
    for word, code in (("dark", 4), ("low", 40), ("middle", 288), ("high", 712), ("bright", 840)):
        assert aja["levels"][word] == pytest.approx((code - 64) / 876 * 100, abs=0.01)
    assert got["range"] == {"black": 64, "white": 940} and got["frames"] == 330
    assert got["samples"] == 440 * 640 and got["area"] == {"rows": [20, 459], "columns": [40, 679]}
    text = json.dumps(got)
    assert "clip04_" not in text and ".avi" not in text and "orig/" not in text


def test_the_other_takes_of_a_path_are_kept_apart(tmp_path, matrix):
    """The site shows one take of each path. The others say how far two takes of one path differ, whether or
    not the matrix has a row for them. One without the whole scene says nothing."""
    name = NEW[AJA]
    got = tapepages.clipping_from_table(matrix, table(tmp_path, matrix, [
        line(name), line(f"{name}_take2", codes=(4, 40, 300, 712, 840)), line(f"{name}_take3", whole="no", codes=("",) * 5)]))
    assert [(c["recording"], c["take"]) for c in got["repeats"]] == [(AJA, "take2")]
    assert got["repeats"][0]["levels"]["middle"] == pytest.approx((300 - 64) / 876 * 100, abs=0.01)


@pytest.mark.parametrize("change,says", [({"whole": "no"}, "whole scene"), ({"frames": 103}, "frames")])
def test_a_row_that_cannot_be_compared_is_refused(tmp_path, matrix, change, says):
    with pytest.raises(tape.MatrixError, match=says):
        tapepages.clipping_from_table(matrix, table(tmp_path, matrix, [line(NEW[AJA], **change)]))


def test_a_table_without_a_recording_that_is_shown_is_refused(tmp_path, matrix):
    path = table(tmp_path, matrix, [line(NEW[AJA])])
    path.write_text("".join(row for row in path.read_text().splitlines(True) if not row.startswith(NEW[DIRECT])))
    with pytest.raises(tape.MatrixError, match=DIRECT):
        tapepages.clipping_from_table(matrix, path)


# ---- the copy in the repo -----------------------------------------------------------------------

@pytest.fixture(scope="module")
def figures() -> dict:
    return json.loads((ROOT / tape.DATA / "clipping.json").read_text(encoding="utf-8"))["captures"]


@pytest.fixture(scope="module")
def clips(figures) -> dict[str, dict]:
    return {clip["recording"]: clip for clip in figures["clips"]}


@pytest.fixture(scope="module")
def rows(matrix) -> dict[str, tape.Row]:
    return {row.id: row for row in matrix.used}


@pytest.fixture(scope="module")
def pages() -> tapepages.TapePages:
    return tapepages.TapePages.load(ROOT)


@pytest.fixture(scope="module")
def site():
    return config.load_site(ROOT)


@pytest.fixture()
def ctx(site):
    return render.Context(page=site.pages[PAGE], site=site, todos=[], assets=[])


def test_the_copy_names_only_recordings_that_are_shown_and_holds_no_file_name(figures, clips, rows):
    assert len(clips) == len(figures["clips"]) and set(clips) <= set(rows)
    text = json.dumps(figures)
    assert not render.LOCAL_PATH.search(text) and ".mov" not in text and ".avi" not in text
    for clip in clips.values():
        assert clip["lowest"] <= clip["levels"]["dark"] * 8.76 + 64 + 0.1
        for end in ("black", "white"):
            assert clip[end] is None or 0 <= clip[end]["share"] < 100


def test_every_recording_that_is_shown_has_figures_and_from_one_table(clips, rows, pages, ctx):
    """Since 2026-12-25 one table has them all, the four of the later round too, counted over the same frames."""
    assert set(clips) == set(rows) and "windows" not in pages.clipping
    assert pages.shortcodes()["tape-count"](["measured"], ctx) == str(len(rows))


# ---- what the page is given ---------------------------------------------------------------------

def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def lost(clip: dict) -> float:
    return sum(clip[end]["share"] for end in ("black", "white") if clip[end])


@pytest.mark.parametrize("deck", ["ds555", "ag1980", "srmv50"])
def test_a_decks_chart_has_a_row_for_each_recording_least_lost_first(pages, ctx, clips, rows, deck):
    chart = soup_of(pages.shortcodes()["tape-levels"]([deck], ctx))
    mine = [name for name in clips if rows[name].deck == deck]
    assert len(chart.select(".dot-rows .row")) == len(mine)
    groups = [g.get_text(strip=True) for g in chart.select(".dot-rows .group")]
    assert groups == list(dict.fromkeys(pages.matrix.deck_label(rows[row.id]) for row in pages.matrix.used if row.id in mine))
    for label in groups:                                       # inside each setting of the deck
        shares = [lost(clips[name]) for name in ordered(chart) if pages.matrix.deck_label(rows[name]) == label]
        assert shares and shares == sorted(shares), label


def ordered(chart) -> list[str]:
    return [cell["data-tip"].removeprefix("rec-") for cell in chart.select("details.chart-data tbody .dev[data-tip]")]


def test_a_row_of_the_chart_shows_the_picture_the_codes_it_reaches_and_what_is_stuck(pages, ctx, clips):
    chart = soup_of(pages.shortcodes()["tape-levels"](["ds555"], ctx))
    low, high = tapepages.LEVELS_SPAN["edge"]
    at = lambda level: (level - low) / (high - low) * 100
    row = chart.select(".dot-rows .row")[ordered(chart).index(AJA)]
    clip = clips[AJA]

    def ends(css: str) -> tuple[float, float]:
        left, width = (float(n) for n in re.findall(r"-?[\d.]+", row.select_one(css)["style"]))
        return left, left + width

    assert ends("i.range") == pytest.approx((at(clip["levels"]["dark"]), at(clip["levels"]["bright"])), abs=0.02)
    reach = [(clip[end] - 64) / 876 * 100 for end in ("lowest", "highest")]
    assert ends("i.reach") == pytest.approx([at(level) for level in reach], abs=0.02)
    stuck = [cell.get_text(strip=True) for cell in row.select(".stuck")]
    assert stuck == [tapepages.share_words(clip["black"]), "under 0.01%"]
    assert len(row.select("i.limit")) == 2                     # black at 0% and white at 100%
    heads = chart.select_one(".dot-axis").get_text(" ", strip=True)
    assert "Stuck at black" in heads and "Stuck at white" in heads
    # every number is in the table under the chart too, with the code a pile is on
    cells = {tr.select_one(".dev")["data-tip"]: [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
             for tr in chart.select("details.chart-data tbody tr")}
    assert "3.82% at code 4" in cells[f"rec-{AJA}"]
    assert f'{clips[DIRECT]["black"]["share"]:.2f}% at code 64' in cells[f"rec-{DIRECT}"]
    assert f'{clip["below"]:.1f}%' in cells[f"rec-{AJA}"] and "none" in cells[f"rec-{DIRECT}"]


def test_a_share_is_rounded_as_the_owners_report_rounds_it():
    """3.815% is 3.82% there. Python would make it 3.81, because the number it keeps is a hair less."""
    assert tapepages.share_words({"code": 4, "share": 3.815}) == "3.82%"
    assert tapepages.share_words({"code": 4, "share": 0.004}) == "under 0.01%" and tapepages.share_words(None) == "none"


def pairs(clips, rows, deck: str) -> list[tuple[str, str]]:
    """The paths of a deck that were recorded with its corrector off and on: (off, on)."""
    key = lambda row: tuple(row.path + row.reach)
    off = {key(rows[name]): name for name in clips if rows[name].deck == deck and rows[name].deck_tbc == "off"}
    on = {key(rows[name]): name for name in clips if rows[name].deck == deck and rows[name].deck_tbc == "on"}
    return [(off[path], on[path]) for path in off if path in on]


def test_the_table_of_pairs_has_each_path_recorded_with_the_decks_corrector_both_ways(pages, ctx, clips, rows):
    grid = soup_of(pages.shortcodes()["tape-pairs"](["ds555", "ag1980", "srmv50"], ctx))
    body = grid.select("tbody tr")
    decks = [tr.find("th").get_text(strip=True) for tr in body]
    assert list(dict.fromkeys(decks)) == ["Panasonic AG-DS555", "Panasonic AG-1980", "JVC SRMV50"]      # in the order asked for
    with pytest.raises(render.RenderError):
        pages.shortcodes()["tape-pairs"](["betamax"], ctx)
    both = {deck: pairs(clips, rows, deck) for deck in ("ds555", "ag1980", "srmv50")}
    assert len(body) == sum(map(len, both.values()))
    count = pages.shortcodes()["tape-count"]
    assert count(["pairs", "ds555"], ctx) == str(len(both["ds555"])) == "10"
    assert count(["pairs", "ag1980", "words"], ctx) == "seven" and len(both["srmv50"]) == 1
    off, on = next(pair for pair in both["ds555"] if "dvtbc1" in pair[0])
    cells = next(cells for cells in ([c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])] for tr in body)
                 if cells[0] == "Panasonic AG-DS555" and cells[1].startswith("DataVideo SE-900"))
    assert cells[2:] == [f'{clips[off]["levels"]["middle"]:.0f}%', f'{clips[on]["levels"]["middle"]:.0f}%',
                         f'{clips[off]["black"]["share"]:.2f}%', f'{clips[on]["black"]["share"]:.2f}%',
                         f'{clips[off]["white"]["share"]:.2f}%', "under 0.01%"]
    # a pair in which the deck's noise reduction was changed as well is marked, and the mark is explained
    changed = [pair for deck in both.values() for pair in deck if clips[pair[0]]["nr"] == "off" and clips[pair[1]]["nr"] == "on"]
    assert changed and len(grid.select("tbody sup")) == len(changed)
    assert "noise reduction" in grid.select_one(".chart-note").get_text()


def test_ranges_and_changes_are_looked_up(pages, ctx, clips, rows, figures):
    codes = pages.shortcodes()
    on = [clips[name] for name in clips if rows[name].deck == "ds555" and rows[name].deck_tbc == "on"]
    share = [clip["black"]["share"] for clip in on]
    assert codes["tape-span"](["ds555", "black", "tbc=on"], ctx) == f"{min(share):.2f} to {max(share):.2f}"
    assert codes["tape-span"]([f"of={DIRECT}", "black"], ctx) == f'{clips[DIRECT]["black"]["share"]:.2f}'
    assert codes["tape-span"]([f"of={AJA},{DIRECT}", "below"], ctx) == f'0.00 to {clips[AJA]["below"]:.2f}'
    with pytest.raises(render.RenderError):
        codes["tape-span"](["of=no-such-recording", "black"], ctx)
    moved = [clips[b]["levels"]["middle"] - clips[a]["levels"]["middle"] for a, b in pairs(clips, rows, "ds555")]
    assert max(moved) < 0
    assert codes["tape-change"](["ds555", "middle", "fall"], ctx) == f"{-max(moved):.0f} to {-min(moved):.0f}"
    with pytest.raises(render.RenderError):                    # "fall" is a claim, and it has to hold for every path
        codes["tape-change"](["ag1980", "middle", "fall"], ctx)
    moved = [clips[b]["levels"]["middle"] - clips[a]["levels"]["middle"] for a, b in pairs(clips, rows, "ag1980")]
    assert codes["tape-change"](["ag1980", "middle"], ctx) == f"\u2212{-min(moved):.0f} to +{max(moved):.0f}"
    assert codes["tape-takes"](["middle"], ctx) == f"{apart(clips, figures):.1f}"
    share = [abs(end(clip, "black") - end(clips[clip["recording"]], "black")) for clip in figures["repeats"]]
    assert codes["tape-takes"](["black"], ctx) == f"{max(share):.2f}"
    assert codes["tape-count"](["takes"], ctx) == str(len(figures["repeats"]))


def test_the_area_and_the_frames_of_the_report_are_looked_up(pages, ctx, figures):
    fact = pages.shortcodes()["tape-fact"]
    assert fact(["clipping-frames"], ctx) == str(figures["frames"]) and fact(["clipping-seconds"], ctx) == "11.0"
    assert fact(["clipping-rows"], ctx) == "20 to 459" and fact(["clipping-columns"], ctx) == "40 to 679"
    assert fact(["clipping-samples"], ctx) == "281,600"
    assert fact(["range-black"], ctx) == "64" and fact(["range-white"], ctx) == "940"


# ---- what the page says in words must hold in the figures ---------------------------------------

def reach(row: tape.Row) -> str:
    return tapepages.reach_word(row)


def of(clips, rows, deck: str, tbc: str) -> dict[str, dict]:
    return {name: clip for name, clip in clips.items() if rows[name].deck == deck and rows[name].deck_tbc == tbc}


def middle(clip: dict) -> float:
    return clip["levels"]["middle"]


def end(clip: dict, which: str) -> float:
    return clip[which]["share"] if clip[which] else 0.0


def apart(clips, figures) -> float:
    """The most by which the middle levels of two takes of one path differ, in points."""
    return max(abs(middle(clip) - middle(clips[clip["recording"]])) for clip in figures["repeats"])


def enhanced(row: tape.Row) -> bool:
    return "enhanced" in row.path[-1] if row.path else False


def test_what_the_page_says_of_the_ds555_holds(clips, rows):
    """With its corrector off: the recording that lost most is the ES35V into the component inputs, nearly
    all of it at white. With it on: the loss moves to black on every path recorded both ways, none has more
    stuck at white, and the deck straight into the card has by far the most stuck of any recording here."""
    off, on = of(clips, rows, "ds555", "off"), of(clips, rows, "ds555", "on")
    worst = max(off, key=lambda name: lost(off[name]))
    assert worst == "ds555tbc0-es35v-component-04" and end(off[worst], "white") > 5 * end(off[worst], "black")
    assert all(lost(clip) < 1.3 for name, clip in off.items() if name != worst)
    for a, b in pairs(clips, rows, "ds555"):
        assert middle(clips[b]) < middle(clips[a]) - 5
        assert end(clips[b], "black") > end(clips[a], "black") and end(clips[b], "white") <= end(clips[a], "white")
    others = [end(clip, "black") for name, clip in clips.items() if name != DIRECT]
    assert end(clips[DIRECT], "black") > 3 * max(others)
    assert max(end(clip, "white") for clip in on.values()) < 0.2


def least_first(mine: dict[str, dict]) -> list[str]:
    return sorted(mine, key=lambda name: lost(mine[name]))


def taken(clip: dict) -> float:
    """How much of the range the picture takes up, in percent."""
    return clip["levels"]["bright"] - clip["levels"]["dark"]


def test_what_the_page_says_of_the_ag1980_holds(clips, rows, figures):
    """Its corrector goes with a change of level that is up on some paths and down on others, and smaller than
    two takes of one path can differ, so no effect is claimed. At both settings nothing is stuck in the recording through the
    MACH I M.Sc and the X75-PQM with its corrector on, whose picture takes up little more than half of the
    range and less than any other's; the FA-9100's comes next. The STC-100's lost most with the corrector off,
    and with it on only the Mini Converter's lost more."""
    moved = [middle(clips[b]) - middle(clips[a]) for a, b in pairs(clips, rows, "ag1980")]
    assert min(moved) < -2 and max(moved) > 2 and max(map(abs, moved)) < apart(clips, figures)
    for tbc in ("off", "on"):
        mine = of(clips, rows, "ag1980", tbc)
        order = least_first(mine)
        both = [name for name in order if [step.split()[0] for step in rows[name].path if step != "composite"] == ["sw", "leitch"]]
        assert order[:len(both)] == both and lost(mine[order[0]]) == 0 and "tbc=on" in rows[order[0]].path[-1]
        assert set(sorted(mine, key=lambda name: taken(mine[name]))[:len(both)]) == set(both)
        assert all(50 < taken(mine[name]) < 60 for name in both)
        after = order[len(both)]
        assert rows[after].path == ["fa9100"] and 94 < taken(mine[after]) < 100      # "a picture of nearly full size"
        last = [name for name in order if name != MINI][-1]
        assert rows[last].path[0].startswith("stc100") and order[-1] == (last if tbc == "off" else MINI)


def test_what_the_page_says_of_the_jvc_holds(clips, rows, figures):
    """Straight into the card it lost the most of its recordings, with something stuck at both ends. Of the three
    decks on that connection with their correctors on, it lies between the other two at black. Through the
    FA-9100 with the corrector on nothing is stuck at black, in either take, and next to nothing at white. The picture
    sits higher with it on, but by less than those two takes differ, so no effect is claimed."""
    mine = {name: clip for name, clip in clips.items() if rows[name].deck == "srmv50"}
    assert len(mine) == 3 and least_first(mine)[-1] == "srmv50tbc1-04"
    straight = mine["srmv50tbc1-04"]
    assert end(straight, "black") > 1 and end(straight, "white") > 1
    assert end(clips["ag1980tbc1-direct-04-01"], "black") < end(straight, "black") < end(clips[DIRECT], "black")
    for name in ("ag1980tbc1-direct-04-01", "srmv50tbc1-04", DIRECT):
        assert rows[name].deck_tbc == "on" and rows[name].path == ["card"]
    off, on = mine["srmv50tbc0-fora-04"], mine["srmv50tbc1-fora-04"]
    again = next(clip for clip in figures["repeats"] if clip["recording"] == "srmv50tbc1-fora-04")
    assert end(off, "black") > 0.5
    for take in (on, again):
        assert end(take, "black") == 0 and end(take, "white") < 0.01
    assert 0 < middle(on) - middle(off) < abs(middle(on) - middle(again)) == apart(clips, figures)


def test_what_the_page_says_of_an_analog_link_inside_a_path_holds(clips, rows):
    """From the MACH I M.Sc by composite into the X75-PQM: far less of the range is taken up than by SDI."""
    alone, through = clips["ag1980tbc0-sw-04"], clips["ag1980tbc0-sw-composite-leitchtbc1-04"]
    assert taken(through) < 0.6 * taken(alone) and lost(through) == 0 < lost(alone)


LATER = ["ds555tbc0-machhd-syncon-combon-accon-04", "ds555tbc0-leitch-x50-tbcoff-04", "ds555tbc0-leitch-x50-tbcon-04",
         "ds555tbc0-leitch-x75-a3d-tbcon-04"]


def test_what_the_page_says_of_the_later_recordings_holds(clips, rows, pages, matrix):
    """The four of the later round are in the chart with the rest. The MACH HD's lost least of them and the
    X75-A3D's most, and the X50's Analog TBC made next to no difference."""
    assert [row.id for row in matrix.used if row in pages._later()] and {row.id for row in pages._later()} == set(LATER)
    assert least_first({name: clips[name] for name in LATER})[0] == LATER[0]
    assert least_first({name: clips[name] for name in LATER})[-1] == LATER[3]
    off, on = clips[LATER[1]], clips[LATER[2]]
    assert abs(middle(off) - middle(on)) < 1 and all(abs(end(off, which) - end(on, which)) < 0.05 for which in ("black", "white"))
    page = (ROOT / "blogs/tape_comparison/clipping.md").read_text()
    assert "counted in another way" not in page and "{{tape-clipping" not in page


def test_what_the_page_says_of_two_takes_of_one_path_holds(clips, rows, figures, pages, ctx):
    """The widest gap in level is the JVC's through the FA-9100. The widest at black is the MACH HD's after the
    AG-1980: about one hundredth of the picture in the take that the charts show, and next to nothing in the
    others. Every path with a further take is in the table."""
    widest = max(figures["repeats"], key=lambda clip: abs(middle(clip) - middle(clips[clip["recording"]])))
    assert widest["recording"] == "srmv50tbc1-fora-04"
    mach = [clip for clip in figures["repeats"] if rows[clip["recording"]].path == ["machhd"]]
    assert {rows[clip["recording"]].deck for clip in mach} == {"ag1980"} and len(mach) == 3
    for clip in mach:
        assert end(clips[clip["recording"]], "black") > 1 and end(clip, "black") < 0.03
    others = [clip for clip in figures["repeats"] if clip not in mach]
    assert max(abs(end(clip, "black") - end(clips[clip["recording"]], "black")) for clip in others) < 0.6
    grid = soup_of(pages.shortcodes()["tape-takes"]([], ctx))
    paths = list(dict.fromkeys(clip["recording"] for clip in figures["repeats"]))
    assert len(grid.select("tr.group")) == len(paths)                            # a heading for each path, then its takes
    assert len(grid.select("tbody tr:not(.group)")) == len(paths) + len(figures["repeats"])
    first = [[c.get_text(" ", strip=True) for c in row.find_all(["th", "td"])] for row in grid.select("tbody tr")[:3]]
    assert first[0][0].startswith("Panasonic AG-1980, TBC off. Snell & Wilcox MACH HD")
    assert first[1] == ["In the charts", "38%", "1.07%", "0.62%"] and first[2] == ["Further take", "38%", "0.02%", "0.01%"]


def test_what_the_page_says_of_the_paths_that_lost_least_holds(clips, rows, matrix):
    """The MACH I M.Sc with enhancements lost least of the AG-DS555's recordings at each of the deck's
    settings it was recorded at, and its picture takes up less of the range than any other's there. Of the
    AG-DS555's recordings with the corrector on and no enhancements, the FA-9100's lost least."""
    seen = 0
    for label in {matrix.deck_label(row) for row in rows.values() if row.deck == "ds555"}:
        mine = {name: clip for name, clip in clips.items() if matrix.deck_label(rows[name]) == label}
        mach = {name for name in mine if rows[name].path[-1].startswith("sw ") and enhanced(rows[name])}
        if not mach:
            continue
        seen += 1
        assert set(sorted(mine, key=lambda name: lost(mine[name]))[:len(mach)]) == mach
        assert set(sorted(mine, key=lambda name: taken(mine[name]))[:len(mach)]) == mach
        assert all(lost(mine[name]) < 0.15 for name in mach)
    assert seen == 2
    plain = {name: clip for name, clip in of(clips, rows, "ds555", "on").items() if not enhanced(rows[name])}
    assert rows[min(plain, key=lambda name: lost(plain[name]))].path == ["fa9100"]


def test_what_the_page_says_of_the_connection_to_the_card_holds(clips, rows, figures):
    """Through the card's analog inputs no recording holds anything below code 64, or more than about one
    sample in a thousand above 940. By SDI most hold codes beyond both, and one ends on exactly those two with
    a pile on each: the one through the Mini Converter. On the AG-1980 with its corrector off, the recordings
    that came through an analog input are the ones that lost most, the STC-100's first. With it on the Mini
    Converter's lost the most of all, and those that came through an analog input come next."""
    low, high = figures["range"]["black"], figures["range"]["white"]
    analog = {name for name in clips if reach(rows[name]) in ("component", "svideo", "direct")}
    assert {"ag1980tbc0-sonyframestore-04", "ag1980tbc0-es35v-04", "ag1980tbc1-es35v-04", "srmv50tbc1-04"} < analog
    for name in analog:
        assert clips[name]["lowest"] == low and high <= clips[name]["highest"] <= high + 3
        assert clips[name]["below"] == 0 and clips[name]["above"] <= 0.11
    digital = set(clips) - analog
    beyond = [name for name in digital if clips[name]["lowest"] < low and clips[name]["highest"] > high]
    assert len(beyond) > 0.7 * len(digital)                    # "most"
    assert [name for name in digital if (clips[name]["lowest"], clips[name]["highest"]) == (low, high)] == [MINI]
    assert clips[MINI]["black"]["code"] == low and clips[MINI]["white"]["code"] == high
    for tbc, count, first in (("off", 3, []), ("on", 4, [MINI])):
        mine = of(clips, rows, "ag1980", tbc)
        most = sorted(mine, key=lambda name: -lost(mine[name]))[:len(first) + count]
        assert most[:len(first)] == first and set(most[len(first):]) == analog & set(mine)
        assert rows[most[len(first)]].path[0].startswith("stc100")


def test_the_page_says_that_sdi_does_not_give_back_what_a_converter_cut():
    page = " ".join((ROOT / "blogs/tape_comparison/clipping.md").read_text().split())
    assert "Blackmagic Design Mini Converter Analog to SDI" in page and "{{tape-span of=ag1980tbc1-bmasdi-04 black}}" in page
    assert "the recordings that lost most are the ones that reached the card that way" not in page
    assert "most likely" in page[page.index("One recording that came by SDI"):][:900]      # inferred, and worded so


SDI_BELOW = ["ds555tbc1-aja-04", "ds555tbc1-dvtbc1-04", "ds555tbc1-sw-04", "ds555tbc1-leitchtbc0-04-01", "ds555tbc1-leitchtbc1-04-01",
             "ds555tbc1-lg-leitchtbc1-04", "ds555tbc1nr1-dpsnormal-04", "ds555tbc1nr1-dpsextreme-04"]


def test_what_the_page_says_of_the_same_dark_picture_by_sdi_and_by_the_analog_input_holds(clips, rows):
    """The deck straight into the card and the deck through the AJA FS1 sit at nearly the same middle level.
    About as much of the picture lies below black in the second as is stuck on black in the first, and only
    a part of that is stuck. The other plain paths by SDI are alike."""
    direct, aja = clips[DIRECT], clips[AJA]
    assert abs(middle(direct) - middle(aja)) < 1 and abs(direct["levels"]["high"] - aja["levels"]["high"]) < 1
    assert abs(aja["below"] - end(direct, "black")) < 1
    assert end(aja, "black") < 0.3 * aja["below"]
    plain = {name for name, clip in clips.items() if rows[name].deck == "ds555" and rows[name].deck_tbc == "on"
             and clip["below"] > 5}
    assert plain == set(SDI_BELOW)
    assert all(end(clips[name], "black") < 0.3 * clips[name]["below"] for name in plain)
    assert not any(enhanced(rows[name]) for name in plain)


def test_what_the_page_says_of_the_cause_fits_the_figures(clips, rows, figures):
    """The AG-DS555's corrector lowered the picture on every path, by at least as much as any two takes of one path
    differ, and by different amounts into different devices, further apart than two takes are. The dark end came
    down too. The X75-PQM's own corrector, whose unit sends its picture on as numbers, moved the level far less.
    On the commercial tape the AG-DS555's corrector moved the picture up."""
    gap = apart(clips, figures)
    moved = [middle(clips[b]) - middle(clips[a]) for a, b in pairs(clips, rows, "ds555")]
    assert max(moved) <= -gap and max(moved) - min(moved) > gap
    for a, b in pairs(clips, rows, "ds555"):
        assert clips[b]["levels"]["low"] - clips[a]["levels"]["low"] < -5
        assert clips[b]["levels"]["high"] - clips[a]["levels"]["high"] < -5
    own = {}
    for name in clips:
        row = rows[name]
        if row.path and row.path[-1].startswith("leitch ") and "lg" not in row.path:
            key = (row.deck, row.deck_tbc, tuple(row.path[:-1]), enhanced(row))
            own.setdefault(key, {})["on" if "tbc=on" in row.path[-1] else "off"] = clips[name]
    both = [pair for pair in own.values() if len(pair) == 2]
    assert len(both) == 6
    assert max(abs(middle(pair["on"]) - middle(pair["off"])) for pair in both) < -max(moved) / 3
    film = json.loads((ROOT / "site/data/tape_twister/clipping.json").read_text(encoding="utf-8"))["sets"]["vcrs"]
    film = {clip["recording"]: middle(clip) for clip in film}
    assert film["ds555tbc1-dnroff-direct"] > film["ds555tbc0-dnroff-direct"] + 5


def test_no_effect_is_claimed_that_two_takes_of_one_path_could_make(clips):
    """2026-12-25: the further takes showed that a path can differ from itself by more than these did."""
    page = " ".join((ROOT / "blogs/tape_comparison/clipping.md").read_text().split())
    for gone in ("On the JVC SRMV50 the picture rose", "One device moved two decks", "A second corrector with an analog output",
                 "From the For.A FA-9100 by component to the Leitch"):
        assert gone not in page, gone


def test_the_page_says_what_the_comparison_is_for(site):
    """The author's word of 2026-12-25: what matters is how the recordings compare and what each lost, not
    which has the right brightness, because only what was cut off cannot be put right later."""
    text = " ".join((ROOT / site.pages[PAGE].source).read_text(encoding="utf-8").split())
    low = text.lower()
    assert "colorist" in low and "headroom" in low and "correct brightness" in low
    for code in ("{{tape-levels ds555}}", "{{tape-levels ag1980}}", "{{tape-levels srmv50}}", "{{tape-pairs ds555 ag1980 srmv50}}", "{{tape-takes}}"):
        assert code in text, code
    assert "[@tek-ntsc p.25]" in text and "[@ennes p.284]" in text and "[@leitch-dps-575-manual p.84]" in text
    assert "possible cause" in low                          # it was not measured, and the page must not claim it was
    assert "## Limitations" in text


def test_the_pages_that_speak_of_this_one_are_up_to_date(site):
    edge = " ".join((ROOT / site.pages["tape-edge"].source).read_text(encoding="utf-8").split())
    assert "on the few recordings where it could be" not in edge
    index = " ".join((ROOT / site.pages["eval"].source).read_text(encoding="utf-8").split())
    for text in (site.pages[PAGE].summary, index):
        assert "four processor paths" not in text
    film = (ROOT / site.pages["tape-commercial-clipping"].source).read_text(encoding="utf-8")
    assert "clipping.md#" in film                           # where that page says it cannot tell why, it points here
