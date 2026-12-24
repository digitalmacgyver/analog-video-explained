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


def test_there_are_35_captures_and_15_measures(ev):
    assert len(ev.captures) == 35 and len(ev.measures) == 15
    assert len({c["id"] for c in ev.captures}) == 35


def test_every_figure_equals_the_briefings_table(ev):
    """Three copies agree: the report's own table (our source), and the table its authors wrote out by hand."""
    rows = briefing_rows()
    assert len(rows) == 35
    by_name = {(c["device"], c["input"]): c for c in ev.captures}
    for row in rows:
        place, device, signal, rank, cells = row[0], row[1], row[2], row[3], row[4:]
        cap = by_name[(device, signal)]
        assert cap["place"] == int(place.rstrip("=")), (device, signal)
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
    assert numbered and all(ev.settings(c["id"]) for c in numbered)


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
    assert len(rows) == 35
    first = [c.get_text(" ", strip=True) for c in rows[0].find_all(["th", "td"])]
    assert first[:4] == ["1", "Snell IQ", "S-Video", "5.5"]
    assert len(first) == 4 + 15
    bad = soup.select("td.band-out")
    assert bad and all("outside" in td["title"] for td in bad)
    assert all(td.get("data-v") for td in soup.select("tbody td"))


def test_a_smaller_table_keeps_only_what_was_asked_for(ev):
    html = ev.results_table(rows="composite", cols=["luma_m6db", "cc_still"])
    soup = BeautifulSoup(html, "html.parser")
    assert len(soup.select("tbody tr")) == sum(c["input"] == "composite" for c in ev.captures)
    assert len(soup.select("thead th")) == 4 + 2
    two = BeautifulSoup(ev.results_table(rows="aja-fs1/composite,snell-iq/svideo", cols=["hue"]), "html.parser")
    assert [r.find("th").get_text(strip=True) for r in two.select("tbody tr")] == ["Snell IQ", "AJA FS1"]


# ---- figures typed by hand ----------------------------------------------------------

def test_a_figure_typed_into_a_sentence_is_found(ev):
    text = "The response fell to 1.80 MHz, or -21 dB. The limit is 4.2 MHz. {{m a/b luma_gain}} and `3.3 MHz`."
    assert evaldata.typed_figures(text, allowed=["4.2 MHz"]) == ["1.80 MHz", "-21 dB"]
    assert evaldata.typed_figures("About 35% of them, at 13.5 MHz.", allowed=["13.5 MHz"]) == ["35%"]
    assert evaldata.typed_figures("All 35 captures and 15 figures.", allowed=[]) == []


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
    first = [cell.get_text(strip=True) for cell in rows[0].find_all(["th", "td"])]
    assert first == [ev.name(moved[0]["id"]), moved[0]["input"], moved[0]["position"]]
    assert "positions" in ev.shortcodes()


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
