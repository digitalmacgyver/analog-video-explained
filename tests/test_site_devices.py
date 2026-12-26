"""How the evaluation names its devices and spells out their settings.

A device is named by the maker and model its owner gave. A unit recorded with
more than one group of settings carries a number on each capture. Every mark
in a recording's file name (`ctiOff`) is spelled out as a control and its
state, and every device name on a page carries a small box with them.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import evaldata, render

ROOT = Path(__file__).resolve().parents[1]

NAMES = {
    "leitch-x75-2/composite": "Leitch X75-PQM (2)",
    "leitch-x75-a3d-1/composite": "Harris X75-A3D (1)",
    "leitch-x75-a3d-4/svideo": "Harris X75-A3D (4)",
    "leitch-x50-1/svideo": "Harris X50 (1)",
    "dps-470-2/svideo": "DPS 470 (2)",
    "snell-iq/svideo": "Snell & Wilcox IQDEC05",
    "snell-machhd/composite": "Snell & Wilcox MACH HD",
    "snell-machmsc/svideo": "Snell & Wilcox MACH I M.Sc",
    "fora-fa-9100/svideo": "For.A FA-9100",
    "datavideo-standardsconverter/composite": "DataVideo STC-100",
    "datavideo-se-900/svideo": "DataVideo SE-900",
    "aja-fs1/composite": "AJA FS1",
    "panasonic-es35v/svideo": "Panasonic ES35V",
    "blackmagicdecklinkstudio4k/svideo": "Blackmagic Design DeckLink Studio 4K alone",
}


@pytest.fixture(scope="module")
def ev() -> evaldata.Evaluation:
    return evaldata.Evaluation.load(ROOT)


def context() -> render.Context:
    return render.Context(page=None, site=None, todos=[], assets=[])


def changed(ev, change) -> evaldata.Evaluation:
    devices = copy.deepcopy(ev.devices)
    change(devices)
    return evaldata.Evaluation({"report": ev.report, "measures": ev.measures, "captures": ev.captures}, devices, ev.media)


# ---- names ---------------------------------------------------------------------------

def test_a_capture_is_named_by_the_maker_and_model_its_owner_gave(ev):
    for cap_id, name in NAMES.items():
        assert ev.name(cap_id) == name
    for cap in ev.captures:
        maker, model = ev.model(cap["id"])
        assert ev.name(cap["id"]).startswith(f"{maker} {model}"), cap["id"]


def test_a_unit_has_one_name_whatever_its_captures_are_numbered(ev):
    assert ev.unit("Leitch-X75") == "Leitch X75-PQM"
    assert ev.unit("Leitch-X75-A3d") == "Harris X75-A3D"
    assert ev.unit("BlackMagicDecklinkStudio4k") == "Blackmagic Design DeckLink Studio 4K"
    assert len({ev.unit(label) for label in ev.devices["models"]}) == 14


def test_a_number_marks_only_a_unit_recorded_with_more_than_one_group_of_settings(ev):
    numbered = {c["device"].partition(" (")[0] for c in ev.captures if "(" in c["device"]}
    assert {ev.unit(label) for label in numbered} == {"DPS 470", "Harris X50", "Leitch X75-PQM", "Harris X75-A3D"}
    for label in numbered:
        groups = {c["device"]: tuple(m.mark for m in ev.marks(c["id"])) for c in ev.captures
                  if c["device"].startswith(label + " (")}
        assert len(set(groups.values())) == len(groups) > 1, label          # every number is a different group


# ---- settings ------------------------------------------------------------------------

def test_every_mark_in_a_file_name_is_spelled_out_as_a_control_and_its_state(ev):
    for cap in ev.captures:
        in_name = cap["settings_in_file_name"]
        marks = ev.marks(cap["id"])
        assert [m.mark for m in marks] == ([] if in_name == "no settings named" else in_name.split(", ")), cap["id"]
        assert all(m.control and m.state for m in marks), cap["id"]
    assert [m.mark for m in ev.marks("snell-machhd/svideo")] == ["pedOn", "combOn", "accOn", "ctiOff", "nrOff"]
    assert ev.marks("aja-fs1/composite") == []


def test_a_mark_says_on_or_off_as_its_file_name_does(ev):
    for cap in ev.captures:
        for m in ev.marks(cap["id"]):
            if m.mark.endswith("On"):
                assert m.state.lower().startswith(("on", "enabled")), (cap["id"], m.mark, m.state)
            elif m.mark.endswith("Off"):
                assert m.state.lower().startswith(("off", "disabled", "bypass")), (cap["id"], m.mark, m.state)


def test_a_mark_that_is_not_spelled_out_stops_the_build(ev):
    broken = changed(ev, lambda devices: devices["marks"]["Leitch-X50"].pop("tbcOn"))
    with pytest.raises(render.RenderError, match="tbcOn"):
        broken.marks("leitch-x50-2/composite")


def test_no_mark_is_spelled_out_that_no_file_name_has(ev):
    used = {(c["device"].partition(" (")[0], m.mark) for c in ev.captures for m in ev.marks(c["id"])}
    # a recording that is left out of the pages is still in the index of recordings, with its marks spelled out
    used |= {(c["device"].partition(" (")[0], mark) for c in ev.set_aside
             for mark in c["settings_in_file_name"].split(", ")}
    # and so are those of the captures that the page on one setting at a time adds, by their names under sources/
    more = json.loads((ROOT / "site/data/sw2_2026-12-25/settings.json").read_text(encoding="utf-8"))["captures"]
    used |= {(c["device"], mark) for c in more.values() for mark in c["marks"]}
    listed = {(label, mark) for label, marks in ev.devices["marks"].items() for mark in marks}
    assert listed == used


def test_the_settings_of_a_capture_in_one_line(ev):
    marks = ev.marks("leitch-x75-a3d-2/composite")
    assert len(marks) == 4
    assert ev.settings("leitch-x75-a3d-2/composite") == "; ".join(f"{m.control}: {m.state}" for m in marks)
    assert ev.settings("aja-fs1/svideo") == ""


def test_how_each_recording_reached_the_capture_card(ev):
    assert "SDI" in ev.recorded("aja-fs1/composite")
    assert "component" in ev.recorded("panasonic-es35v/svideo")
    assert "no processor" in ev.recorded("blackmagicdecklinkstudio4k/composite").lower()
    assert ev.recorded("blackmagicdecklinkstudio4k/composite") == ev.recorded("blackmagicdecklinkstudio4k/svideo")
    assert all(ev.recorded(cap["id"]).endswith(".") for cap in ev.captures)


# ---- the box of settings on every name --------------------------------------------------

def test_a_name_in_a_sentence_carries_its_settings_in_a_box(ev):
    ctx = context()
    soup = BeautifulSoup(ev.tipped("Through the Harris X75-A3D (2) and the AJA FS1.", ctx), "html.parser")
    spans = soup.select("span.dev")
    assert [s.get_text() for s in spans] == ["Harris X75-A3D (2)", "AJA FS1"]
    assert [s["data-tip"] for s in spans] == ["harris-x75-a3d-2", "aja-fs1"]
    assert all(s["aria-describedby"] == "tip-" + s["data-tip"] for s in spans)
    assert soup.get_text() == "Through the Harris X75-A3D (2) and the AJA FS1."     # nothing else is changed
    assert set(ctx.tips) == {"harris-x75-a3d-2", "aja-fs1"}
    box = BeautifulSoup(ctx.tips["harris-x75-a3d-2"], "html.parser")
    assert box.select_one(".tip-head").get_text() == "Harris X75-A3D (2)"
    assert [row.get_text() for row in box.select(".tip-set")] \
        == [f"{m.control}: {m.state}" for m in ev.marks("leitch-x75-a3d-2/composite")]
    assert "SDI" in box.select_one(".tip-note").get_text()
    plain = BeautifulSoup(ctx.tips["aja-fs1"], "html.parser")
    assert not plain.select(".tip-set") and "No settings" in plain.select_one(".tip-none").get_text()


def test_a_unit_named_without_a_number_lists_each_group_of_its_settings(ev):
    ctx = context()
    soup = BeautifulSoup(ev.tipped("the Harris X50", ctx), "html.parser")
    assert soup.select_one("span.dev")["data-tip"] == "harris-x50"
    groups = [g.get_text() for g in BeautifulSoup(ctx.tips["harris-x50"], "html.parser").select(".tip-group")]
    assert len(groups) == 2 and groups[0].startswith("(1) ") and groups[1].startswith("(2) ")
    assert ev.settings("leitch-x50-2/svideo") in groups[1]


def test_a_number_no_capture_has_stops_the_build(ev):
    with pytest.raises(render.RenderError, match=r"Harris X50 \(7\)"):
        ev.tipped("the Harris X50 (7)", context())
    with pytest.raises(render.RenderError, match=r"AJA FS1 \(1\)"):
        ev.tipped("the AJA FS1 (1)", context())


def test_a_name_is_found_across_a_line_break_and_its_ampersand_is_escaped(ev):
    html = ev.tipped("the Snell &\nWilcox MACH HD's comb <b>", context())
    assert "Snell &amp;\nWilcox MACH HD" in html and "&lt;b&gt;" in html
    assert BeautifulSoup(html, "html.parser").select_one("span.dev")["data-tip"] == "snell-wilcox-mach-hd"


def test_the_card_alone_is_the_card_with_a_word_after_it(ev):
    soup = BeautifulSoup(ev.tipped("the Blackmagic Design DeckLink Studio 4K alone", context()), "html.parser")
    assert soup.select_one("span.dev").get_text() == "Blackmagic Design DeckLink Studio 4K"
    assert soup.get_text().endswith("4K alone")


def test_one_name_is_not_found_inside_another_word_or_a_longer_name(ev):
    soup = BeautifulSoup(ev.tipped("an AJA FS10, the Harris X50s and the Harris X75-A3D", context()), "html.parser")
    assert [s.get_text() for s in soup.select("span.dev")] == ["Harris X75-A3D"]


def test_a_name_in_a_table_or_under_a_picture_can_be_reached_from_the_keyboard(ev):
    assert "tabindex" not in ev.tipped("the AJA FS1", context())                    # a sentence is not a row of stops
    assert 'tabindex="0"' in ev.tipped("AJA FS1", context(), focus=True)
    ctx = context()
    table = BeautifulSoup(ev.results_table(rows="leitch-x50-2/composite,aja-fs1/svideo", cols=["hue"], ctx=ctx),
                          "html.parser")
    heads = table.select("tbody th")
    assert sorted(th.get_text(strip=True) for th in heads) == ["AJA FS1", "Harris X50 (2)"]     # in order of place
    assert all(th.select_one('span.dev[tabindex="0"]') is not None and not th.get("title") for th in heads)
    assert {"aja-fs1", "harris-x50-2"} <= set(ctx.tips)


def test_the_pages_text_gets_its_names_wrapped_but_not_its_headings_links_or_code(ev):
    html = ("<h2>Harris X50: no change</h2><p>The Harris X50 (1) and <a href='x'>the AJA FS1</a>, "
            "<code>Hotronic AT61</code>, <strong>DPS 470 (2)</strong>.</p>")
    soup, ctx = BeautifulSoup(html, "html.parser"), context()
    ev.finish(soup, ctx)
    assert [s.get_text() for s in soup.select("span.dev")] == ["Harris X50 (1)", "DPS 470 (2)"]
    assert soup.h2.find("span") is None and soup.a.find("span") is None and soup.code.find("span") is None
    assert set(ctx.tips) == {"harris-x50-1", "dps-470-2"}
    assert soup.get_text() == BeautifulSoup(html, "html.parser").get_text()


# ---- from a box to the page that explains its settings ----------------------------------

def test_a_box_links_to_the_devices_section_of_the_page_that_explains_settings(ev, tmp_path):
    from sitegen import config
    (tmp_path / "site").mkdir()
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: evaluation\n    title: E\n    pages:\n"
        "      - {id: a, title: A, slug: evaluation/a, source: blogs/evaluation/a.md}\n"
        f"      - {{id: {ev.devices['settings_page']}, title: S, slug: evaluation/settings, source: blogs/evaluation/s.md}}\n"
        "  - id: other\n    title: O\n    pages:\n"
        "      - {id: far, title: F, slug: explainers/far, source: blogs/far/article.md}\n")
    site = config.load_site(tmp_path)
    near = render.Context(page=site.pages["a"], site=site, todos=[], assets=[])
    ev.tipped("the Harris X75-A3D (2), the Snell & Wilcox MACH HD and the AJA FS1", near)
    link = BeautifulSoup(near.tips["harris-x75-a3d-2"], "html.parser").select_one(".tip-more a")
    assert link["href"] == "settings.html#harris-x75-a3d" and "setting" in link.get_text()
    assert BeautifulSoup(near.tips["snell-wilcox-mach-hd"], "html.parser").select_one(".tip-more a")["href"] \
        == "settings.html#" + render.github_anchor("Snell & Wilcox MACH HD", {})     # as its heading there is anchored
    assert BeautifulSoup(near.tips["aja-fs1"], "html.parser").select_one(".tip-more") is None   # nothing to explain
    far = render.Context(page=site.pages["far"], site=site, todos=[], assets=[])
    ev.tipped("the Harris X50 (1)", far)
    assert BeautifulSoup(far.tips["harris-x50-1"], "html.parser").select_one(".tip-more a")["href"] \
        == "../evaluation/settings.html#harris-x50"


def test_a_box_on_the_explaining_page_itself_links_within_the_page(ev, tmp_path):
    from sitegen import config
    (tmp_path / "site").mkdir()
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: evaluation\n    title: E\n    pages:\n"
        f"      - {{id: {ev.devices['settings_page']}, title: S, slug: evaluation/settings, source: blogs/evaluation/s.md}}\n")
    site = config.load_site(tmp_path)
    here = render.Context(page=site.pages[ev.devices["settings_page"]], site=site, todos=[], assets=[])
    ev.tipped("the DPS 470 (2)", here)
    assert BeautifulSoup(here.tips["dps-470-2"], "html.parser").select_one(".tip-more a")["href"] == "#dps-470"


def test_a_box_has_no_link_where_there_is_no_such_page(ev):
    ctx = context()
    ev.tipped("the Harris X50 (1)", ctx)
    assert BeautifulSoup(ctx.tips["harris-x50-1"], "html.parser").select_one(".tip-more") is None


# ---- the devices whose file names record nothing ------------------------------------------

def test_the_devices_with_no_setting_recorded_are_listed_with_how_each_was_recorded(ev):
    ctx = context()
    soup = BeautifulSoup(ev.shortcodes()["devices"](["none"], ctx), "html.parser")
    rows = {row.find("th").get_text(strip=True): row.find("td").get_text(" ", strip=True) for row in soup.select("tbody tr")}
    labels = {cap["device"].partition(" (")[0] for cap in ev.captures}
    assert list(rows) == sorted((ev.unit(label) for label in labels - set(ev.devices["marks"])), key=str.lower)
    assert len(rows) == 7 and "Harris X50" not in rows
    assert "component" in rows["Panasonic ES35V"] and "SDI" in rows["AJA FS1"]
    assert soup.select_one("tbody th .dev")["data-tip"] in ctx.tips


def test_the_devices_placeholder_takes_no_other_word(ev):
    with pytest.raises(render.RenderError, match="devices"):
        ev.shortcodes()["devices"](["some"], context())


# ---- what is still to be found or asked about a device's settings ---------------------------

def test_what_is_open_about_a_devices_settings_is_listed_as_open_where_its_settings_are_shown(ev):
    asked = changed(ev, lambda d: d.update(settings_open={"Leitch-X50": ["no manual was found for it"]}))
    ctx = context()
    asked.shortcodes()["settings"](["Leitch-X50"], ctx)
    assert ctx.todos == ["Harris X50 (Leitch-X50): no manual was found for it"]
    other = context()
    asked.shortcodes()["settings"](["DPS-470"], other)
    assert other.todos == []
    whole = context()
    asked.shortcodes()["settings"]([], whole)                 # the table of every device says nothing of one
    assert whole.todos == []


def test_an_open_item_for_a_device_that_does_not_exist_stops_the_build(ev):
    asked = changed(ev, lambda d: d.update(settings_open={"Nobody-1": ["x"]}))
    with pytest.raises(render.RenderError, match="Nobody-1"):
        asked.open_items()                              # what the build asks for, whatever the pages show


# ---- what the data must not be allowed to say ---------------------------------------------

def recaptured(ev, change) -> evaldata.Evaluation:
    captures = copy.deepcopy(ev.captures)
    change({c["id"]: c for c in captures})
    return evaldata.Evaluation({"report": ev.report, "measures": ev.measures, "captures": captures},
                               copy.deepcopy(ev.devices), ev.media)


def test_the_data_as_it_stands_is_consistent(ev):
    ev.check()


def test_a_group_whose_captures_differ_in_their_settings_stops_the_build(ev):
    """A numbered name stands for one group of settings, and its box shows them once for both inputs."""
    odd = recaptured(ev, lambda caps: caps["leitch-x50-1/svideo"].update(settings_in_file_name="combOn, tbcOn"))
    with pytest.raises(render.RenderError, match=r"Harris X50 \(1\)"):
        odd.check()


def test_settings_or_open_items_for_a_label_no_device_has_stop_the_build(ev):
    with pytest.raises(render.RenderError, match="Hotronic-AT16"):
        changed(ev, lambda d: d["settings_open"].update({"Hotronic-AT16": ["x"]})).check()
    with pytest.raises(render.RenderError, match="Leitch-X57"):
        changed(ev, lambda d: d["marks"].update({"Leitch-X57": {"tbcOn": {"control": "TBC", "state": "On"}}})).check()


def test_everything_open_about_the_devices_is_listed_whatever_the_pages_ask_for(ev):
    asked = changed(ev, lambda d: d.update(settings_open={"Leitch-X50": ["no manual was found for it"],
                                                          "DPS-470": ["the owner has not said"]}))
    assert asked.open_items() == ["DPS 470 (DPS-470): the owner has not said",
                                  "Harris X50 (Leitch-X50): no manual was found for it"]
    assert set(asked.open_items()) >= set(asked.open_settings("DPS-470")) != set()
    assert ev.open_settings("DPS-470") == []                   # the owner answered it on 2026-12-24


def test_a_device_whose_model_is_still_open_is_not_found_by_its_makers_name_alone(ev):
    """With no model its name is the maker's alone, and other things that maker made are named on the pages."""
    asked = changed(ev, lambda d: d["models"]["Snell-IQ"].update(model="", open="which decoder is it?"))
    html = asked.tipped("the Snell & Wilcox TPG21 generator and the Snell & Wilcox MACH HD", context())
    assert BeautifulSoup(html, "html.parser").select_one(".dev").get_text() == "Snell & Wilcox MACH HD"
    assert html.count('class="dev"') == 1


def test_a_number_set_apart_from_its_name_by_more_than_one_space_is_still_its_number(ev):
    html = ev.tipped("the Harris X50  (2) and the Harris X50\n(1)", context())
    assert [s["data-tip"] for s in BeautifulSoup(html, "html.parser").select(".dev")] == ["harris-x50-2", "harris-x50-1"]


def test_a_number_parted_from_its_name_by_markup_stops_the_build(ev):
    """`**Harris X50** (2)` would get the box of the whole unit, with the number left outside it."""
    soup = BeautifulSoup("<p><strong>Harris X50</strong> (2) was sharper.</p>", "html.parser")
    with pytest.raises(render.RenderError, match="Harris X50"):
        ev.finish(soup, context())
    fine = BeautifulSoup("<p><strong>Harris X50</strong> (both groups) and the Harris X50 (2).</p>", "html.parser")
    ev.finish(fine, context())
    assert [s["data-tip"] for s in fine.select(".dev")] == ["harris-x50", "harris-x50-2"]


def test_groups_are_in_the_order_of_their_numbers_not_of_their_spelling(ev):
    def more(caps):
        for n, cap in enumerate([c for c in caps.values() if c["device"] == "Leitch-X50 (2)"]):
            cap["device"] = "Leitch-X50 (10)"
    assert list(recaptured(ev, more)._groups("Leitch-X50")) == ["1", "10"]
    def both(caps):
        caps["leitch-x50-1/svideo"]["device"] = "Leitch-X50 (10)"
    assert list(recaptured(ev, both)._groups("Leitch-X50")) == ["1", "2", "10"]


def test_each_capture_of_a_numbered_unit_has_the_settings_its_name_shows(ev):
    """Every capture, not one for each device: a group's second capture must agree with its first."""
    for cap in ev.captures:
        label, _, number = cap["device"].partition(" (")
        if not number:
            continue
        _, box = ev.tip(label, number.rstrip(")"))
        for mark in ev.marks(cap["id"]):
            assert f"{mark.control}: <b>{mark.state}</b>" in box, cap["id"]
