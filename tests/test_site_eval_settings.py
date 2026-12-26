"""One setting at a time: the chart recorded with settings that differ in one control.

The report of 2026-12-25 (`tp_compare/sw2_report_all`, asked for in
`sources/TEST_PATTERN_DATA_NEEDED.md`) holds every capture of the chart, the
34 of the other pages among them, and compares the captures whose names give
the same settings apart from one, and those whose names give the same
settings altogether. `eval_extract.py --settings` copies what the page needs
to `site/data/sw2_2026-12-25/settings.json`.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import config, evaldata, evalsettings, render

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "site" / "data" / "sw2_2026-12-25" / "settings.json"
PAGE = "eval-one-setting"
X50 = ("cvbs_x50-combOff-tbcOff", "cvbs_x50-combOn-tbcOff")


@pytest.fixture(scope="module")
def ev() -> evaldata.Evaluation:
    return evaldata.Evaluation.load(ROOT)


@pytest.fixture(scope="module")
def data() -> dict:
    return json.loads(FILE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def st(ev) -> evalsettings.Settings:
    return evalsettings.Settings.load(ROOT, ev)


@pytest.fixture()
def ctx() -> render.Context:
    site = config.load_site(ROOT)
    return render.Context(page=site.pages[PAGE], site=site, todos=[], assets=[])


def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def cells(row) -> list[str]:
    return [cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])]


# ---- the copy ---------------------------------------------------------------------------------

def test_the_copy_holds_every_capture_and_nothing_local(data, ev):
    text = FILE.read_text(encoding="utf-8")
    assert not render.LOCAL_PATH.search(text) and "/wintmp" not in text and ".avi" not in text
    assert len(data["captures"]) == 66 and len(data["pairs"]) == 36 and len(data["repeats"]["pairs"]) == 3
    assert all(set(cap["figures"]) == set(ev.measure_ids) for cap in data["captures"].values())
    assert not any("AT61" in cap["device"] for cap in data["captures"].values())


def test_a_capture_the_other_pages_show_has_the_same_figures_here(data, ev):
    """The new report was assembled from the old measurements, so nothing on the other pages changes."""
    here = {cap["site"]: cap for cap in data["captures"].values() if cap["site"]}
    assert set(here) == {cap["id"] for cap in ev.captures}
    for cap in ev.captures:
        for measure in ev.measure_ids:
            old, new = cap["figures"][measure], here[cap["id"]]["figures"][measure]
            assert (old["text"], old["band"]) == (new["text"], new["band"]), (cap["id"], measure)


def test_each_pair_differs_in_the_one_setting_it_names(data):
    for pair in data["pairs"]:
        first, second = (data["captures"][pair[which]] for which in ("first", "second"))
        assert first["device"] == second["device"] == pair["device"] and first["input"] == second["input"]
        a, b = dict(map(tuple, first["settings"])), dict(map(tuple, second["settings"]))
        assert {control for control in a if a[control] != b[control]} == {pair["control"]} and set(a) == set(b)
        assert (a[pair["control"]], b[pair["control"]]) == (pair["from"], pair["to"])


def test_two_recordings_of_one_path_give_the_same_settings(data):
    for pair in data["repeats"]["pairs"]:
        first, second = (data["captures"][pair[which]] for which in ("first", "second"))
        assert first["settings"] == second["settings"] and first["device"] == second["device"]


# ---- what a page asks for ---------------------------------------------------------------------

def test_a_figure_and_a_change_are_looked_up(st, ctx):
    codes = st.shortcodes()
    assert codes["setting"]([X50[0], "cc_still"], ctx) == "75%"
    assert codes["changed"](["cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff",
                             "cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn", "luma_4p2"], ctx) == "\u22129.92 dB"
    assert codes["changed"](["cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff",
                             "cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn", "luma_4p2", "size"], ctx) == "9.92 dB"
    for wrong in (["cvbs_nothing", "cc_still"], [X50[0], "sharpness"]):
        with pytest.raises(render.RenderError):
            codes["setting"](wrong, ctx)
    with pytest.raises(render.RenderError, match="one setting"):
        codes["changed"]([X50[0], "cvbs_x50-combOn-tbcOn", "cc_still"], ctx)        # two settings apart


def test_the_table_of_a_setting_has_a_row_for_each_pair(st, ctx):
    table = soup_of(st.shortcodes()["one-setting"](["x50:comb", "machhd:comb", "in=composite", "cols=cc_still,diag_luma,black"], ctx))
    rows = [cells(row) for row in table.select("tbody tr")]
    assert rows[0] == ["Harris X50 . 3D Comb Decoding: Off \u2192 On"] and rows[3] == ["Snell & Wilcox MACH HD . Comb filter: Off \u2192 On"]
    assert rows[1][:2] == ["Analog TBC: Off", "75% \u2192 0.0%"] and rows[2][0] == "Analog TBC: On" and len(rows) == 5
    assert rows[4][3] == "same"                                                    # black: no more than one recording's frames differ
    head = " ".join(cells(table.select_one("thead")))
    assert "Kept the same" in head and "composite input" in table.select_one("caption").get_text()
    both = soup_of(st.shortcodes()["one-setting"](["dps470:tbc", "cols=ring"], ctx))
    assert [cells(row)[0] for row in both.select("tbody tr:not(.group)")] == [
        "Composite; Sync Mode: TBC", "S-Video; Sync Mode: TBC"]                  # both inputs, so each row says which
    with pytest.raises(render.RenderError, match="no pair"):
        st.shortcodes()["one-setting"](["x50:sharpness"], ctx)


def test_a_change_within_one_recordings_own_spread_is_the_same(st, data):
    for pair in data["pairs"]:
        for measure, change in pair["changes"].items():
            words, noise = st.cell(pair, measure), data["noise"][measure]
            if change["change"] is not None and noise is not None and abs(change["change"]) <= noise:
                assert words == "same", (pair["first"], measure)
            elif words != "same":
                assert " \u2192 " in words


def test_the_table_of_repeats_gives_each_figures_three_spreads(st, ctx, data):
    table = soup_of(st.shortcodes()["alike"]([], ctx))
    rows = {cells(row)[0]: cells(row)[1:] for row in table.select("tbody tr")}
    assert rows["luma gain"] == ["0.06%", "0.07%", "14.72%"] and rows["black level"] == ["0.02 IRE", "0.01 IRE", "7.00 IRE"]
    assert "luma \u22126 dB point" not in rows and "clipping" not in rows              # these have no number to compare


def test_counts_are_looked_up(st, ctx, data):
    count = lambda *args: st.shortcodes()["setting-count"](list(args), ctx)
    assert count("captures") == "66" and count("pairs") == "36" and count("repeats", "words") == "three"
    assert count("frame-captures", "words") == "eight" and count("frames", "words") == "seven"


def test_pictures_of_two_settings_stand_side_by_side(st, ctx):
    figure = soup_of(st.shortcodes()["setting-crops"](["burst_300TVL", *X50, "label=cc_still", "say=comb", "caption=The burst."], ctx))
    assert len(figure.select(".crop img")) == 2 and len(ctx.assets) == 2
    assert [c.get_text(" ", strip=True) for c in figure.select(".crop-under")] == [
        "Harris X50 3D Comb Decoding: Off cross-color, still: 75%", "Harris X50 3D Comb Decoding: On cross-color, still: 0.0%"]
    assert all(img["alt"] for img in figure.select("img"))


# ---- what the pages say of it -------------------------------------------------------------------

@pytest.fixture(scope="module")
def pair(data):
    found = {(p["first"], p["second"]): p for p in data["pairs"]}
    return lambda a, b, measure: found[a, b]["changes"][measure]["change"]


def caps(data, **want) -> dict:
    return {name: cap for name, cap in data["captures"].items() if all(cap[key] == value for key, value in want.items())}


def test_what_is_said_of_two_recordings_with_the_same_settings_holds(data):
    """Two of the three pairs differ in black by the size of the setup left in, and all three in luma gain by
    far more than one recording's frames do; the detail differs a little, the same way each time."""
    pairs = data["repeats"]["pairs"]
    black = [abs(p["changes"]["black"]["change"]) for p in pairs]
    assert sum(b > 6 for b in black) == 2 and sum(b < 0.2 for b in black) == 1
    gain = [p["changes"]["luma_gain"]["change"] for p in pairs]
    assert min(gain) == pairs[1]["changes"]["luma_gain"]["change"] > 7 and pairs[1]["first"] == "cvbs_machhd-pedOn"
    assert max(black) == black[2] and pairs[2]["first"].startswith("svideo_machhd-ctiOn")
    for measure in ("luma_4p2", "diag_luma", "yc_delay", "ring", "v300"):
        assert all(p["changes"][measure]["change"] > data["noise"][measure] for p in pairs), measure
    for measure in ("cc_still", "hue", "c_err"):
        assert data["repeats"]["largest"][measure] <= data["noise"][measure], measure
    assert {data["captures"][p["first"]]["device"] for p in pairs} == {"Snell-MachHD"}


def test_what_is_said_of_the_comb_filters_holds(data, pair):
    composite = caps(data, input="composite")
    still = lambda cap: cap["figures"]["cc_still"]["value"]
    # the X50 and the MACH HD: the setting moves them from one group to the other
    for a, b in (X50, ("cvbs_x50-combOff-tbcOn", "cvbs_x50-combOn-tbcOn"),
                 ("cvbs_machhd-pedOn-combOff-accOff-ctiOff-nrOff", "cvbs_machhd-pedOn-combOn-accOff-ctiOff-nrOff")):
        assert still(data["captures"][a]) > 70 and still(data["captures"][b]) < 1 and pair(a, b, "diag_luma") > 23
    # the X75-A3D: with its frame comb on nearly none, whatever the others; with it off never under 75%
    a3d = [cap for cap in caps(data, device="Leitch-X75-A3d", input="composite").values() if dict(cap["settings"])["TBC Mode"] == "Off"]
    on = [still(cap) for cap in a3d if dict(cap["settings"])["Frame Comb"] == "On"]
    off = [still(cap) for cap in a3d if dict(cap["settings"])["Frame Comb"] == "Off"]
    assert len(on) == len(off) == 4 and max(on) < 1 and min(off) > 75
    # nothing lies between the two groups, and no setting cleans the moving pattern
    assert not [name for name, cap in composite.items() if 1 < still(cap) < 75]
    assert min(cap["figures"]["cc_moving"]["value"] for cap in composite.values()) > 20
    # on S-Video a comb has nothing to do
    for tbc in ("Off", "On"):
        found = next(p for p in data["pairs"] if p["first"] == f"svideo_x50-combOff-tbc{tbc}" and p["second"] == f"svideo_x50-combOn-tbc{tbc}")
        assert all(c["change"] is None or abs(c["change"]) <= data["noise"][m] or m == "cc_moving" for m, c in found["changes"].items())


def test_what_is_said_of_the_tbc_settings_holds(data, pair, st):
    a3d = ("cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOff", "cvbs_x75a3d-frameCombOff-fieldCombOff-lineCombOff-tbcOn")
    assert pair(*a3d, "luma_4p2") < -9 and pair(*a3d, "diag_luma") < -30 and abs(pair(*a3d, "cc_still")) < 12
    assert data["captures"][a3d[0]]["figures"]["luma_m6db"]["text"] == ">5.4 MHz"
    mode = ("cvbs_dps470-syncmodeSyn-tbcNormal", "cvbs_dps470-syncmodeTbc-tbcNormal")
    kind = ("cvbs_dps470-syncmodeTbc-tbcNormal", "cvbs_dps470-syncmodeTbc-tbcExtreme")
    assert pair(*mode, "luma_4p2") < -4 and pair(*mode, "ring") > 4 and pair(*mode, "diag_luma") < -20
    assert abs(pair(*kind, "luma_4p2")) <= data["noise"]["luma_4p2"] and abs(pair(*kind, "ring")) < 0.2
    # the X50: nothing on composite beyond the last digit that is printed
    for comb in ("Off", "On"):
        found = next(p for p in data["pairs"] if (p["first"], p["second"]) == (f"cvbs_x50-comb{comb}-tbcOff", f"cvbs_x50-comb{comb}-tbcOn"))
        for measure in ("luma_4p2", "luma_gain", "black", "diag_luma", "c_gain", "c_m3db", "yc_delay", "ring", "v300"):
            assert st.cell(found, measure) == "same", measure


def test_what_is_said_of_the_mach_hds_other_settings_holds(data, pair, st):
    base = "cvbs_machhd-pedOn-combOn-accOff-ctiOff-nrOff"
    off, on = "cvbs_machhd-pedOff-combOff-accOff-ctiOff-nrOff", "cvbs_machhd-pedOn-combOff-accOff-ctiOff-nrOff"
    assert pair(off, on, "black") < -7 and pair(off, on, "luma_gain") > 7 and pair(off, on, "c_gain") > 7
    assert abs(data["captures"][on]["figures"]["black"]["value"]) < 1
    acc = next(p for p in data["pairs"] if p["first"] == base and p["control"] == "Analog ACC")
    number = lambda p: [m for m in evalsettings.UNITS if st.cell(p, m) != "same"]
    assert number(acc) == ["c_gain"]
    for p in (p for p in data["pairs"] if p["control"] == "Analog NR"):
        assert number(p) == []


def test_a_name_on_this_page_opens_a_box_that_claims_no_settings(ev, ctx):
    """The boxes of the other pages list the settings of those pages' recordings, which are not these."""
    html = ev.tipped("the Snell & Wilcox MACH HD", ctx)
    box = " ".join(BeautifulSoup(ctx.tips[soup_of(html).select_one(".dev")["data-tip"]], "html.parser").get_text(" ").split())
    assert box.startswith("Snell & Wilcox MACH HD") and "beside each" in box and "Off" not in box and "What each setting does" in box


def test_what_is_said_of_the_signal_played_back_holds(data):
    """Against both direct recordings it loses detail and turns hue; for the levels the two do not agree."""
    first, second = (source["changes"] for source in data["source"])
    for measure in ("luma_4p2", "diag_luma", "v300", "hue", "yc_delay"):
        assert first[measure]["change"] < 0 and second[measure]["change"] < 0, measure
    for measure in ("luma_gain", "black"):
        assert abs(first[measure]["change"] - second[measure]["change"]) > 5, measure


def test_what_is_said_of_the_recordings_that_were_added_holds(data):
    more = [cap for cap in data["captures"].values() if not cap["site"]]
    assert {cap["device"] for cap in more} == {"Snell-MachHD", "Leitch-X75-A3d", "Leitch-X50", "DPS-470"}      # four devices
    composite = [cap["figures"]["cc_still"]["value"] for cap in data["captures"].values() if cap["site"] and cap["input"] == "composite"]
    assert sum(value > 70 for value in composite) > len(composite) / 2                          # "most of the devices"


def test_the_front_page_names_the_pair_that_differs_most(data):
    """"Up to", in the seventh finding, has to be the most of all the pairs with the same settings."""
    text = (ROOT / "blogs" / "evaluation" / "index.md").read_text(encoding="utf-8")
    first, second, measure = re.search(r"differed by up to\s+\{\{changed (\S+) (\S+) (\S+) size\}\}", text).groups()
    gaps = {(p["first"], p["second"]): p["changes"][measure]["change"] for p in data["repeats"]["pairs"]}
    assert abs(gaps[first, second]) == max(abs(gap) for gap in gaps.values())


def test_what_is_said_of_the_dps_470_on_s_video_holds(data):
    last = {"luma_4p2": 0.1, "diag_luma": 1, "c_m3db": 0.01, "ring": 0.1}
    for p in data["pairs"]:
        if p["device"] == "DPS-470" and p["first"].startswith("svideo"):
            for measure, step in last.items():
                a, b = (data["captures"][p[which]]["figures"][measure]["value"] for which in ("first", "second"))
                assert abs(a - b) < step * 1.5, (p["first"], measure)


def test_the_page_is_in_part_1_and_the_other_pages_lead_to_it(ctx):
    site = ctx.site
    assert site.pages[PAGE].series == "eval-part-1" and site.pages[PAGE].status == "published"
    for name in ("index", "what_tbc_on_changes", "composite_decoding", "levels_and_clipping", "all_results", "the_test"):
        assert "eval-one-setting" in (ROOT / f"blogs/evaluation/{name}.md").read_text(encoding="utf-8"), name


def test_the_older_pages_no_longer_say_what_the_new_captures_settle():
    say = lambda name: " ".join((ROOT / f"blogs/evaluation/{name}.md").read_text(encoding="utf-8").split())
    assert "Which of the two settings is responsible" not in say("what_tbc_on_changes")
    assert "which is not part of this table" not in say("what_tbc_on_changes")
    assert "not published here" not in say("all_results")
