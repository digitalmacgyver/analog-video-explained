"""The processor evaluation's figures: what is in the repo equals what was measured,
and the articles look figures up by name instead of typing them."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import config, evaldata, render

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "site" / "data" / "sw2_2026-12-20"
MARKS = {"": "good", "W": "warn", "X": "out"}


@pytest.fixture(scope="module")
def ev() -> evaldata.Evaluation:
    return evaldata.Evaluation.load(ROOT)


def briefing_rows() -> list[list[str]]:
    lines = (DATA / "briefing_table.md").read_text(encoding="utf-8").splitlines()
    return [[c.strip() for c in line.strip().strip("|").split("|")] for line in lines[2:]]


def test_the_report_measured_35_captures_by_15_measures_and_the_pages_show_all_but_those_left_out(ev):
    assert len(ev.captures) + len(ev.set_aside) == 35 and len(ev.measures) == 15
    assert len({c["id"] for c in ev.captures}) == len(ev.captures)
    assert [c["id"] for c in ev.set_aside] == ["hotronic-at61/composite"]


def test_a_device_its_owner_leaves_out_is_in_no_table_count_or_chart(ev):
    """The owner, 2026-12-24: the Hotronic was not working properly, so it is left out."""
    assert set(ev.left_out) == {"Hotronic-AT61"} and ev.left_out["Hotronic-AT61"]
    assert all(c["device"] != "Hotronic-AT61" for c in ev.captures)
    assert "Hotronic" not in ev.results_table()
    with pytest.raises(render.RenderError, match="left out"):
        ev.capture("hotronic-at61/composite")             # a page that still asks for it stops the build
    with pytest.raises(render.RenderError, match="left out"):
        ev.results_table(rows="hotronic-at61/composite,aja-fs1/composite")


def test_the_places_are_counted_among_the_captures_that_are_shown(ev):
    places = sorted(c["place"] for c in ev.captures)
    assert places[0] == 1 and places[-1] <= len(ev.captures)
    for cap in ev.captures:
        assert cap["place"] == 1 + sum(other["rank"] < cap["rank"] for other in ev.captures)


def test_the_pages_say_which_device_is_left_out_and_why(ev):
    said = ev.left_out_words()
    assert "Hotronic AT61" in said and "left out" in said and "not working properly" in said
    assert evaldata.Evaluation({"report": ev.report, "measures": ev.measures, "captures": ev.captures},
                               {**ev.devices, "left_out": {}}, ev.media).left_out_words() == ""


def test_a_count_of_captures_or_devices_is_looked_up(ev):
    assert ev.how_many("captures") == "thirty-four"
    assert ev.how_many("devices") == "thirteen"
    assert ev.how_many("composite") == ev.how_many("svideo") == "seventeen"
    assert ev.how_many("captures", digits=True) == "34"
    assert ev.how_many("devices", capital=True) == "Thirteen"
    with pytest.raises(render.RenderError):
        ev.how_many("decks")


def test_a_label_left_out_that_no_device_has_stops_the_build(ev):
    odd = evaldata.Evaluation({"report": ev.report, "measures": ev.measures, "captures": ev.captures},
                              {**ev.devices, "left_out": {"Hotronic-AT16": "x"}}, ev.media)
    with pytest.raises(render.RenderError, match="Hotronic-AT16"):
        odd.check()


def test_the_figures_published_as_data_leave_out_what_the_pages_leave_out(ev):
    ctx = render.Context(page=config.Page(id="x", shelf="evaluation", title="x", slug="evaluation/x"), site=None,
                         todos=[], assets=[])
    ev.data_link(ctx, "the figures")
    (text, where), = ctx.files
    data = json.loads(text)
    assert where.endswith("captures.json") and not ctx.assets
    assert len(data["captures"]) == len(ev.captures) and "otronic" not in json.dumps(data["captures"])
    assert data["left_out"] == [{"device": "Hotronic AT61", "why": ev.left_out["Hotronic-AT61"]}]


def test_every_figure_equals_the_briefings_table(ev):
    """Three copies agree: the report's own table (our source), and the table its authors wrote out by hand.
    A place is the briefing's less the captures ahead of it that are left out."""
    rows = briefing_rows()
    assert len(rows) == 35
    by_name = {(c["device"], c["input"]): c for c in ev.captures}
    gone = [(c["device"], c["input"]) for c in ev.set_aside]
    ahead = [int(row[0].rstrip("=")) for row in rows if (row[1], row[2]) in gone]
    rows = [row for row in rows if (row[1], row[2]) not in gone]
    assert len(rows) == len(ev.captures)
    for row in rows:
        place, device, signal, rank, cells = row[0], row[1], row[2], row[3], row[4:]
        cap = by_name[(device, signal)]
        assert cap["place"] == int(place.rstrip("=")) - sum(a < int(place.rstrip("=")) for a in ahead), (device, signal)
        assert f"{cap['rank']:.1f}" == rank, (device, signal)
        assert len(cells) == 15
        for measure, cell in zip(ev.measure_ids, cells):
            m = re.fullmatch(r"(.*?)(?: \(([WX])\))?", cell)
            fig = cap["figures"][measure]
            assert fig["text"] == m.group(1), (device, signal, measure)
            assert fig["band"] == MARKS[m.group(2) or ""], (device, signal, measure)


def test_nothing_local_is_in_the_figures():
    text = (DATA / "captures.json").read_text(encoding="utf-8")
    assert render.private_text(f"<p>{text}</p>", names=[]) == []


def test_every_capture_has_a_name_for_sentences_and_its_settings(ev):
    for cap in ev.captures:
        assert ev.name(cap["id"]), cap["id"]
    numbered = [c for c in ev.captures if re.search(r"\(\d\)$", c["device"])]
    assert numbered and all(ev.settings(c["id"]) for c in numbered)        # tests/test_site_devices.py has the rest


# ---- looking figures up -------------------------------------------------------------

def test_a_figure_is_looked_up_by_capture_and_measure(ev):
    assert ev.figure("leitch-x75-2/composite", "luma_m6db") == "1.80 MHz"
    assert ev.figure("leitch-x75-2/composite", "luma_m6db", "tvl") == "143 TVL"
    assert ev.figure("snell-iq/svideo", "luma_m6db") == "beyond 5.4 MHz"
    assert ev.figure("aja-fs1/composite", "cc_still") == "83%"
    assert ev.figure("aja-fs1/composite", "diag_luma") == "−24 dB"
    assert ev.figure("leitch-x75-2/composite", "yc.notch_depth_db") == "31.9 dB"
    assert ev.figure("leitch-x75-2/composite", "resp.3.58") == "−48.5 dB"
    assert ev.figure("snell-iq/composite", "place") == "8th"
    assert ev.figure("snell-iq/svideo", "rank") == "5.5"


def test_an_unknown_capture_or_measure_is_an_error(ev):
    with pytest.raises(render.RenderError, match="no-such-device"):
        ev.figure("no-such-device/composite", "luma_m6db")
    with pytest.raises(render.RenderError, match="sharpness"):
        ev.figure("aja-fs1/composite", "sharpness")


def test_the_results_table_has_every_capture_and_marks_the_bands(ev):
    soup = BeautifulSoup(ev.results_table(), "html.parser")
    rows = soup.select("tbody tr")
    assert len(rows) == 34 == len(ev.captures)            # every capture but the one that is left out
    first = [c.get_text(" ", strip=True) for c in rows[0].find_all(["th", "td"])]
    assert first[:4] == ["1", "Snell & Wilcox IQDEC05", "S-Video", "5.5"]
    assert len(first) == 4 + 15
    bad = soup.select("td.band-out")
    assert bad and all("outside" in td["title"] for td in bad)
    assert all(td.get("data-v") for td in soup.select("tbody td"))


def test_a_verdict_in_words_may_wrap_and_a_number_may_not(ev):
    """"white clipped, chroma clipped" is the widest thing in the table; a number is never broken."""
    soup = BeautifulSoup(ev.results_table(cols=["black", "clipping"]), "html.parser")
    for row in soup.select("tbody tr"):
        place, rank, black, clipping = row.find_all("td")[0], row.find_all("td")[2], *row.find_all("td")[3:]
        assert "words" in clipping["class"] and "num" not in clipping["class"]
        assert "num" in black["class"] and "words" not in black["class"]


def test_a_smaller_table_keeps_only_what_was_asked_for(ev):
    html = ev.results_table(rows="composite", cols=["luma_m6db", "cc_still"])
    soup = BeautifulSoup(html, "html.parser")
    assert len(soup.select("tbody tr")) == sum(c["input"] == "composite" for c in ev.captures)
    assert len(soup.select("thead th")) == 4 + 2
    two = BeautifulSoup(ev.results_table(rows="aja-fs1/composite,snell-iq/svideo", cols=["hue"]), "html.parser")
    assert [r.find("th").get_text(strip=True) for r in two.select("tbody tr")] == ["Snell & Wilcox IQDEC05", "AJA FS1"]


# ---- figures typed by hand ----------------------------------------------------------

def test_a_figure_typed_into_a_sentence_is_found(ev):
    text = "The response fell to 1.80 MHz, or -21 dB. The limit is 4.2 MHz. {{m a/b luma_gain}} and `3.3 MHz`."
    assert evaldata.typed_figures(text, allowed=["4.2 MHz"]) == ["1.80 MHz", "-21 dB"]
    assert evaldata.typed_figures("About 35% of them, at 13.5 MHz.", allowed=["13.5 MHz"]) == ["35%"]
    assert evaldata.typed_figures("All 35 captures and 15 figures.", allowed=[]) == []


def test_a_figure_inside_a_cited_quotation_is_the_sources_and_not_ours(ev):
    """A manual's own words, quoted and followed at once by their citation, may carry the manual's figures."""
    quoted = 'Its brochure gives "-3 dB (0 - 4.2 MHz NTSC notch\nat 3.58 MHz)".[@brochure p.2] We measured 1.80 MHz.'
    assert evaldata.typed_figures(quoted, allowed=[]) == ["1.80 MHz"]
    full_stop_inside = 'It reads: "Select the 0.3 IRE setup."[@manual p.20] Then 2.5 IRE.'
    assert evaldata.typed_figures(full_stop_inside, allowed=[]) == ["2.5 IRE"]


def test_a_figure_inside_a_quotation_with_no_citation_is_still_found(ev):
    assert evaldata.typed_figures('It fell "to 1.80 MHz", the report says.', allowed=[]) == ["1.80 MHz"]
    later = 'It fell "to 1.80 MHz" on one, and the manual says "soft".[@manual p.3]'
    assert evaldata.typed_figures(later, allowed=[]) == ["1.80 MHz"]


def test_the_placeholders_render_inside_an_article(tmp_path, ev):
    (tmp_path / "site" / "sources").mkdir(parents=True)
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: eval\n    title: E\n    pages:\n"
        "      - {id: a, title: A, slug: evaluation/a, source: blogs/evaluation/a.md, series: eval-part-1}\n")
    (tmp_path / "blogs" / "evaluation").mkdir(parents=True)
    (tmp_path / "blogs" / "evaluation" / "a.md").write_text(
        "# A\n\nIt fell to {{m leitch-x75-2/composite luma_m6db}}.\n\n{{results rows=svideo cols=hue}}\n")
    site = config.load_site(tmp_path)
    out = render.render_page(site.pages["a"], site, {}, shortcodes=ev.shortcodes())
    soup = BeautifulSoup(out.body, "html.parser")
    assert "It fell to 1.80 MHz." in soup.get_text()
    assert soup.find("table") is not None and soup.find("p", string=re.compile("results")) is None


def test_a_span_gives_the_lowest_and_the_highest_of_a_figure(ev):
    frame_combs = ["snell-machhd/composite", "leitch-x50-1/composite", "leitch-x75-a3d-2/composite"]
    stills = [ev.capture(i)["figures"]["cc_still"] for i in frame_combs]
    low, high = min(stills, key=lambda f: f["value"]), max(stills, key=lambda f: f["value"])
    assert ev.span("cc_still", frame_combs) == f"{low['text']} to {high['text']}"
    assert ev.span("yc.cc_vertical_pct", ["leitch-x75-2/composite"]) == ev.figure("leitch-x75-2/composite",
                                                                                  "yc.cc_vertical_pct")
    with pytest.raises(render.RenderError):
        ev.span("nothing", frame_combs)


def test_a_span_is_asked_for_from_an_article(ev):
    codes = ev.shortcodes()
    text = codes["span"](["cc_moving", "rows=svideo"], None)
    values = [c["figures"]["cc_moving"] for c in ev.captures if c["input"] == "S-Video"]
    assert text == f"{min(values, key=lambda f: f['value'])['text']} to {max(values, key=lambda f: f['value'])['text']}"


def test_a_span_can_leave_captures_out(ev):
    codes = ev.shortcodes()
    text = codes["span"](["yc.cc_vertical_pct", "rows=composite", "not=leitch-x75-2/composite"], None)
    others = [c for c in ev.captures if c["input"] == "composite" and c["id"] != "leitch-x75-2/composite"]
    highest = max(c["detail"]["yc"]["cc_vertical_pct"] for c in others)
    assert text.endswith(f"to {highest:g}%")
    with pytest.raises(render.RenderError):
        codes["span"](["cc_still", "rows=composite", "not=nobody/composite"], None)


def test_the_lowest_point_of_a_response_is_looked_up(ev):
    curve = ev.capture("leitch-x75-2/composite")["detail"]["curve"]
    mhz, db = min(curve, key=lambda p: p[1])
    assert ev.figure("leitch-x75-2/composite", "curve.low") == f"{db:.1f} dB".replace("-", "−")
    assert ev.figure("leitch-x75-2/composite", "curve.low_mhz") == f"{mhz:.2f} MHz"


def test_tv_lines_are_spelled_out_for_a_sentence(ev):
    assert ev.figure("leitch-x75-2/composite", "luma_m6db", "tvl") == "143 TVL"
    assert ev.figure("leitch-x75-2/composite", "luma_m6db", "tv-lines") == "143 TV lines"


def test_the_positions_table_lists_every_capture_that_is_not_in_place(ev):
    soup = BeautifulSoup(ev.positions_table(), "html.parser")
    rows = soup.select("tbody tr")
    moved = [c for c in ev.captures if c["position"] != "in place, whole"]
    assert len(rows) == len(moved) > 0
    found = [[cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])] for row in rows]
    assert sorted(found) == sorted([ev.name(c["id"]), c["input"], c["position"]] for c in moved)
    assert "positions" in ev.shortcodes()


def test_the_positions_table_keeps_a_devices_rows_together(ev):
    rows = BeautifulSoup(ev.positions_table(), "html.parser").select("tbody tr")
    names = [row.find("th").get_text(strip=True) for row in rows]
    assert names == sorted(names, key=str.lower)
    inputs = [row.find("td").get_text(strip=True) for row in rows]
    both = [i for i in range(len(rows) - 1) if names[i] == names[i + 1]]
    assert both and all((inputs[i], inputs[i + 1]) == ("composite", "S-Video") for i in both)


# ---- the small overview of the chart ------------------------------------------------

def test_the_overview_is_a_small_copy_of_one_frame(tmp_path):
    from PIL import Image
    from sitegen import eval_extract
    (tmp_path / "frames").mkdir()
    Image.new("RGB", (720, 486), (128, 128, 128)).save(tmp_path / "frames" / "snell-iq_svideo.png")
    made = eval_extract.overview(tmp_path)
    assert made == tmp_path / "overview.png"
    with Image.open(made) as picture:
        assert picture.size == eval_extract.OVERVIEW_SIZE
        assert picture.width < 720 and abs(picture.width / picture.height - 4 / 3) < 0.02   # shown as a screen shows it


def test_the_overview_numbers_each_part_and_names_it_in_words(tmp_path, ev):
    (tmp_path / "site" / "sources").mkdir(parents=True)
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: eval\n    title: E\n    pages:\n"
        "      - {id: a, title: A, slug: evaluation/a, source: blogs/evaluation/a.md, series: eval-part-1}\n")
    (tmp_path / "blogs" / "evaluation").mkdir(parents=True)
    (tmp_path / "blogs" / "evaluation" / "a.md").write_text('# A\n\n{{overview caption="One frame."}}\n')
    site = config.load_site(tmp_path)
    out = render.render_page(site.pages["a"], site, {}, shortcodes=ev.shortcodes())
    soup = BeautifulSoup(out.body, "html.parser")
    figure = soup.select_one("figure.overview")
    pins = figure.select(".overview-picture .pin")
    key = figure.select("ol.overview-key li")
    assert len(key) == len(evaldata.PARTS) >= 6
    assert sorted({int(p.get_text()) for p in pins}) == list(range(1, len(key) + 1))    # every number is on the picture
    for pin in pins:
        left, top = (float(v) for v in re.findall(r"(?:left|top):([\d.]+)%", pin["style"]))
        assert 0 < left < 100 and 0 < top < 100
        assert pin.get("aria-hidden") == "true"                                         # the list says it in words
    image = figure.find("img")
    assert image["alt"] and int(image["width"]) < 720
    assert figure.find("figcaption").get_text() == "One frame."
    assert any(rel.endswith("overview.png") for _, rel in out.assets)


# ---- the report's pictured examples of each unit --------------------------------------

def _tiny_png() -> str:
    import base64
    import io
    from PIL import Image
    buffer = io.BytesIO()
    Image.new("RGB", (8, 6), (200, 10, 10)).save(buffer, "PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def test_the_reports_pictured_examples_are_pulled_out(tmp_path):
    from PIL import Image
    from sitegen import eval_extract
    html = ('<section id="measures"><h2>Appendix</h2><h3 id="measure-db">Decibels (dB)</h3><p class="legend">text</p>'
            '<div class="figs"><div class="figs-title">The burst, reduced</div><div class="figs-row">'
            f'<figure class="explain"><img src="{_tiny_png()}" alt="0 dB: the chart"><figcaption>0 dB: the chart</figcaption></figure>'
            f'<figure class="explain"><img src="{_tiny_png()}" alt="x"><figcaption>−6 dB: 50% of the contrast</figcaption></figure>'
            '</div></div><h3 id="measure-ns">Nanoseconds (ns)</h3><div class="figs"><div class="figs-title">Delayed</div>'
            f'<div class="figs-row"><figure class="explain"><img src="{_tiny_png()}" alt="y"><figcaption>color 75 ns late (1 px right)</figcaption></figure>'
            '</div></div></section>')
    found = eval_extract.explain_pictures(html, tmp_path)
    assert [e["id"] for e in found] == ["db", "ns"]
    assert found[0]["title"] == "The burst, reduced"
    assert found[0]["pictures"] == [{"file": "db_0.png", "label": "0 dB: the chart"},
                                    {"file": "db_1.png", "label": "−6 dB: 50% of the contrast"}]
    with Image.open(tmp_path / "explain" / "ns_0.png") as picture:
        assert picture.size == (8, 6)


def test_the_examples_of_a_unit_are_a_row_of_labeled_pictures(tmp_path, ev):
    (tmp_path / "site" / "sources").mkdir(parents=True)
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: eval\n    title: E\n    pages:\n"
        "      - {id: a, title: A, slug: evaluation/a, source: blogs/evaluation/a.md, series: eval-part-1}\n")
    (tmp_path / "blogs" / "evaluation").mkdir(parents=True)
    (tmp_path / "blogs" / "evaluation" / "a.md").write_text('# A\n\n{{examples db caption="Drawn, not recorded."}}\n')
    site = config.load_site(tmp_path)
    out = render.render_page(site.pages["a"], site, {}, shortcodes=ev.shortcodes())
    figure = BeautifulSoup(out.body, "html.parser").select_one("figure.examples")
    labels = [d.get_text() for d in figure.select(".crop-under")]
    assert len(labels) == 6 and labels[3] == "−6 dB: 50% of the contrast"
    assert figure.select_one(".crop-row")["style"] == "--n:6"            # the stylesheet keeps them in one row
    assert all(img["alt"] for img in figure.find_all("img"))
    assert figure.find("figcaption").get_text() == "Drawn, not recorded."
    assert sum(rel.startswith("assets/img/evaluation/explain/db_") for _, rel in out.assets) == 6
    with pytest.raises(render.RenderError, match="no examples"):
        ev.examples("nothing", None)


# ---- the bands ------------------------------------------------------------------------

def bands_rows(ev) -> dict[str, list[str]]:
    soup = BeautifulSoup(ev.bands_table(), "html.parser")
    return {r.find("th").get_text(): [c.get_text() for c in r.find_all("td")] for r in soup.select("tbody tr")}


def test_the_bands_table_gives_every_figure_the_band_its_authors_state(ev):
    rows = bands_rows(ev)
    assert len(rows) == 15
    assert rows["luma at 4.2 MHz"][1:3] == ["within 1 dB", "within 3 dB"]        # the report's table prints none for
    assert rows["cross-color, moving"][1:3] == ["under 2%", "under 10%"]         # these three; the briefing does
    assert rows["clipping"][1:3] == ["none", "at risk or compressed"]
    assert rows["luma −6 dB point"][1:3] == ["at least 4.2 MHz", "at least 3.0 MHz"]
    assert all(cells[3].strip() for cells in rows.values())                      # each says where it comes from
    assert "unverified" in rows["Y/C delay"][3]


def test_the_briefings_bands_agree_with_the_bands_the_report_prints(ev):
    """Two copies of each band: the briefing's table (shown on the site) and the report's own notes."""
    def numbers(text: str) -> list[float]:
        return [abs(float(n)) for n in re.findall(r"-?\d+(?:\.\d+)?", text.replace("−", "-"))]
    rows = bands_rows(ev)
    checked = 0
    for m in ev.measures:
        printed = re.match(r".*?: good (.*?), warn (.*?) \(", m["band"])
        if not printed:
            continue
        good, warn = rows[evaldata.NAMES[m["id"]]][1:3]
        assert numbers(good) == numbers(printed.group(1)), m["id"]
        assert numbers(warn) == numbers(printed.group(2)), m["id"]
        checked += 1
    assert checked == 12


def test_one_of_a_captures_notes_is_quoted_by_its_first_words(ev):
    assert ev.figure("panasonic-es35v/composite", "note", "white is clipped") == \
        "white is clipped at code 940: source levels above 95.4% are lost (4.6% of the range)"
    assert ev.figure("fora-fa-9100/svideo", "note", "black sits") == \
        "black sits at +7.2 IRE: NTSC setup (7.5 IRE) was not removed"
    with pytest.raises(render.RenderError, match="no note"):
        ev.figure("snell-iq/svideo", "note", "white is clipped")
    with pytest.raises(render.RenderError, match="which note"):
        ev.figure("panasonic-es35v/composite", "note", "")


def test_the_figures_are_offered_as_a_file_a_reader_can_take(tmp_path, ev):
    (tmp_path / "site" / "sources").mkdir(parents=True)
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: eval\n    title: E\n    pages:\n"
        "      - {id: a, title: A, slug: evaluation/a, source: blogs/evaluation/a.md, series: eval-part-1}\n")
    (tmp_path / "blogs" / "evaluation").mkdir(parents=True)
    (tmp_path / "blogs" / "evaluation" / "a.md").write_text('# A\n\nTake {{data "the figures as a file"}}.\n')
    site = config.load_site(tmp_path)
    out = render.render_page(site.pages["a"], site, {}, shortcodes=ev.shortcodes())
    link = BeautifulSoup(out.body, "html.parser").find("a")
    assert link.get_text() == "the figures as a file"
    assert link["href"] == "../data/sw2_2026-12-20/captures.json"
    written = dict((where, text) for text, where in out.files)        # written out, without what is left out
    assert [c["id"] for c in json.loads(written["data/sw2_2026-12-20/captures.json"])["captures"]] == \
        [c["id"] for c in ev.captures]
    assert not out.assets


# ---- found by the review of the evaluation pages ---------------------------------------------

def test_no_measure_is_described_with_a_doubled_full_stop(ev):
    assert [m["id"] for m in ev.measures if m["meaning"].endswith("..")] == []


def test_the_first_sentence_of_a_column_title_ends_with_one_full_stop():
    from sitegen import eval_extract
    assert eval_extract.first_sentence("The same on the moving zone plate.") == "The same on the moving zone plate."
    assert eval_extract.first_sentence("Black level error in IRE. Black level error: good within 1 IRE") \
        == "Black level error in IRE."


def test_a_column_shown_without_its_neighbor_is_described_in_full(ev):
    """'The same on the moving zone plate' means nothing in a table that has no column for the still bursts."""
    soup = BeautifulSoup(ev.results_table("svideo", ["luma_4p2", "cc_moving"]), "html.parser")
    title = soup.find("th", string="CC moving")["title"]
    assert "The same" not in title and "moving zone plate" in title and "100% color" in title


def test_the_bands_table_marks_which_words_are_not_the_reports(ev):
    html = ev.bands_table()
    rows = bands_rows(ev)
    assert rows["luma at 4.2 MHz"][3] == "proposal"                       # the measuring code's own word
    assert rows["cross-color, moving"][3] == "proposal [the same band as on still detail]"
    assert rows["clipping"][3].startswith("[") and rows["clipping"][3].endswith("]")
    assert "authors' words" not in BeautifulSoup(html, "html.parser").find("thead").get_text()
    assert "square brackets" in html


def test_a_crop_is_described_as_what_it_shows():
    assert evaldata.CROPS["levels"] == "the white, gray and black cells"
    assert "0.5, 1.0 and 1.5 MHz" in evaldata.CROPS["chroma_bursts"]


def test_a_count_of_captures_is_looked_up_and_written_as_a_word(ev):
    """A count typed into a sentence was the one wrong figure the review found."""
    assert ev.count("luma_m6db", ">5.4 MHz", "svideo") == "fourteen"
    by_band = sum(c["figures"]["cc_still"]["band"] == "out" for c in ev.captures if c["input"] == "composite")
    assert ev.count("cc_still", "out", "composite") == evaldata.in_words(by_band) == "eleven"
    assert [evaldata.in_words(n) for n in (1, 9, 17, 20, 21, 35)] == ["one", "nine", "seventeen", "twenty",
                                                                    "twenty-one", "thirty-five"]
    with pytest.raises(render.RenderError, match="no capture"):
        ev.count("luma_m6db", "5.4 Mhz", "svideo")                      # a slip of the pen must not read as "none"


def test_a_count_is_asked_for_from_an_article(ev):
    out = ev.shortcodes()["count"](["luma_m6db", ">5.4 MHz", "rows=svideo"], None)
    assert out == "fourteen"


# ---- which device is which: the makers and models their owner gave (2026-12-24) -------------

def test_every_label_in_the_file_names_has_a_maker_and_a_model(ev):
    labels = {c["device"].partition(" (")[0] for c in ev.captures + ev.set_aside}
    assert set(ev.devices["models"]) == labels and len(labels) == 14
    assert ev.model("snell-iq/svideo") == ("Snell & Wilcox", "IQDEC05")
    assert ev.model("leitch-x50-2/composite") == ("Harris", "X50")            # the label says Leitch
    assert ev.model("leitch-x75-1/svideo") == ("Leitch", "X75-PQM")
    assert ev.model("leitch-x75-a3d-4/svideo") == ("Harris", "X75-A3D")
    assert ev.model("datavideo-standardsconverter/svideo") == ("DataVideo", "STC-100")
    assert ev.model("snell-machmsc/composite") == ("Snell & Wilcox", "MACH I M.Sc")
    assert ev.devices["models"]["Hotronic-AT61"] == {"maker": "Hotronic", "model": "AT61"}   # the owner's list said AT51: a slip
    assert ev.open_models() == []                                              # every question was answered


def devices_rows(evaluation) -> dict[str, list[str]]:
    soup = BeautifulSoup(evaluation.devices_table(), "html.parser")
    return {r.find("th").get_text(): [c.get_text() for c in r.find_all("td")] for r in soup.select("tbody tr")}


def test_the_devices_table_names_each_device_once_with_the_label_its_file_names_carry(ev):
    rows = devices_rows(ev)
    assert len(rows) == 13 and list(rows) == sorted(rows, key=str.lower)      # the one left out is not a row
    assert "Hotronic AT61" not in rows
    assert rows["Snell & Wilcox IQDEC05"][0] == "Snell-IQ"
    assert rows["For.A FA-9100"][0] == "FORA-FA-9100"
    assert rows["Harris X50"][0] == "Leitch-X50"                               # the label says Leitch
    assert "DVD" in rows["Panasonic ES35V"][1]                                 # what its owner says of it
    assert "capture card" in rows["Blackmagic Design DeckLink Studio 4K"][1]


def test_a_model_still_in_question_says_so_and_is_listed_as_open(ev):
    import copy
    devices = copy.deepcopy(ev.devices)
    devices["models"]["AJA-FS1"] = {"maker": "AJA", "model": "", "open": "the list gives two models"}
    asked = evaldata.Evaluation({"report": ev.report, "measures": ev.measures, "captures": ev.captures},
                                devices, ev.media)
    assert devices_rows(asked)["AJA (model to be confirmed)"][0] == "AJA-FS1"
    assert "the model of 'AJA' (AJA-FS1) is not settled: the list gives two models" in asked.open_models()
    assert not any("AJA" in line for line in ev.open_models())             # settled in the real list
    del devices["models"]["AJA-FS1"]
    with pytest.raises(render.RenderError, match="AJA-FS1"):
        asked.devices_table()


def test_the_index_of_recordings_gives_each_file_its_device(ev):
    from sitegen import eval_extract
    files = ["tpgSw2_svideo_Snell-IQ_sdi.avi", "tpgSw2_composite_Leitch-X50_combOn_tbcOn_sdi.mov"]
    text = eval_extract.device_index(files, ev.captures + ev.set_aside, ev.devices)
    assert ("| `tpgSw2_svideo_Snell-IQ_sdi.avi` | S-Video | Snell & Wilcox IQDEC05 | Snell & Wilcox | IQDEC05 |  |  |"
            in text)
    assert ("| `tpgSw2_composite_Leitch-X50_combOn_tbcOn_sdi.mov` | composite | Harris X50 (2) | Harris | X50 | "
            + ev.settings("leitch-x50-2/composite") + " |  |") in text
    assert "TPG21" in text and "Red Pitaya" in text                            # equipment that is no recording
    marks = text.split("## Labels in file names to come")[1]                   # the owner's rules for later recordings
    assert "`_rp_`" in marks and "Red Pitaya" in marks and "`dv`" in marks and "SE-900" in marks
    with pytest.raises(ValueError, match="no capture"):
        eval_extract.device_index(["tpgSw2_composite_Nothing_sdi.avi"], ev.captures, ev.devices)


def test_the_index_of_recordings_gives_the_name_each_file_has_now(tmp_path, ev):
    """The report and its figures go by the names the captures were made under. The record of the move says
    what each file is called now."""
    from sitegen import eval_extract
    old, new = "tpgSw2_svideo_Snell-IQ_sdi.avi", "sw2_tpg21_svideo_iqdec05_orig.avi"
    history = tmp_path / "history.csv"
    history.write_text(f"original_path,new_path\n/a/tp_compare/processor_compare/{old},/s/orig/{new}\n"
                       f"/a/tp_compare/all_patterns/{old},/s/orig/another.avi\n")
    assert eval_extract.files_now(history) == {old: new}
    text = eval_extract.device_index([old], ev.captures + ev.set_aside, ev.devices, {old: new})
    row = next(line for line in text.splitlines() if old in line)
    assert row.endswith(f"| `{new}` |") and "File now" in text


def test_every_capture_of_the_report_is_found_under_the_name_it_has_now(ev):
    """The two names were given at different times, by the same person: input and corrector must agree."""
    import source_names
    from sitegen import eval_extract
    if not eval_extract.HISTORY.is_file():
        pytest.skip("the record of the move is not on this machine")
    now = eval_extract.files_now(eval_extract.HISTORY)
    captures = ev.captures + ev.set_aside
    by_stem = {name.rpartition(".")[0].lower().removeprefix("tpgsw2_"): new for name, new in now.items()}
    assert set(by_stem) == {cap["capture"] for cap in captures}
    for cap in captures:
        name = source_names.parse(by_stem[cap["capture"]])
        assert name.content == "sw2" and name.legs[0].link == {"composite": "cvbs", "S-Video": "svideo"}[cap["input"]], cap["id"]
        for state in ("On", "Off"):
            if f"tbc{state.lower()}" in cap["capture"]:
                assert f"tbc{state}" in name.legs[0].settings, cap["id"]


def test_the_index_of_recordings_keeps_a_recording_that_the_pages_leave_out_and_says_so(ev):
    from sitegen import eval_extract
    name = "tpgSw2_composite_Hotronic-AT61_normalOn_fieldOn_frameOn_machhdcomposite2sdi.mov"
    text = eval_extract.device_index([name], ev.captures + ev.set_aside, ev.devices)
    row = next(line for line in text.splitlines() if name in line)
    assert "Hotronic AT61" in row and "Left out of the pages" in row and "not working properly" in row


def test_the_index_in_the_repo_lists_all_35_recordings_and_is_up_to_date(ev):
    from sitegen import eval_extract
    text = (DATA / "device_index.md").read_text(encoding="utf-8")
    now = dict(re.findall(r"^\| `([^`]+)` \|.*\| `([^`]+)` \|$", text, flags=re.M))
    files = list(now)
    assert len(files) == 35 == len(set(now.values()))
    assert eval_extract.device_index(files, ev.captures + ev.set_aside, ev.devices, now) == text   # devices.yml changed? run --index
    assert "/wintmp" not in text and "/home/" not in text
