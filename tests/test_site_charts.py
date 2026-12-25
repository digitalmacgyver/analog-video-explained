"""The evaluation's charts: drawn from the measurement files at build time, with a
table of the same numbers under each so no figure can be read only from a picture."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import charts, config, evaldata, render

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def ev() -> evaldata.Evaluation:
    return evaldata.Evaluation.load(ROOT)


def soup_of(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "html.parser")


def test_a_response_chart_draws_one_line_for_each_capture(ev):
    html = charts.response(ev, [["snell-machhd/composite", "leitch-x75-2/composite"]])
    soup = soup_of(html)
    lines = soup.select("svg path.series")
    assert len(lines) == 2
    assert [li.get_text(strip=True) for li in soup.select(".chart-legend li")] == \
        ["Snell & Wilcox MACH HD, composite in", "Leitch X75-PQM (2), composite in", "half amplitude, −6 dB"]


def test_each_device_named_on_a_chart_carries_its_box_of_settings(ev):
    ctx = render.Context(page=None, site=None, todos=[], assets=[])
    soup = soup_of(charts.response(ev, [["snell-machhd/composite", "leitch-x75-2/composite"]], ctx=ctx,
                                   caption="The Leitch X75-PQM (2) falls away."))
    assert [s["data-tip"] for s in soup.select(".chart-legend .dev")] == ["snell-wilcox-mach-hd", "leitch-x75-pqm-2"]
    assert all(s.get("tabindex") == "0" for s in soup.select(".chart-legend .dev"))
    assert soup.select_one("figcaption .dev")["data-tip"] == "leitch-x75-pqm-2"
    assert {"snell-wilcox-mach-hd", "leitch-x75-pqm-2"} == set(ctx.tips)
    panels = [["leitch-x50-1/composite", "leitch-x50-2/composite"], ["leitch-x75-1/composite", "leitch-x75-2/composite"]]
    soup = soup_of(charts.response(ev, panels, names=["TBC off", "TBC on"], titles=["Harris X50", "Leitch X75-PQM"]))
    assert [t.select_one(".dev")["data-tip"] for t in soup.select(".chart-panel-title")] == ["harris-x50", "leitch-x75-pqm"]
    assert soup.find("svg")["aria-label"].count("<") == 0                      # words for a reader, never markup


def test_a_legend_entry_is_its_key_and_one_run_of_words(ev):
    """The entry is laid out as a row with a gap between its parts, so a name set apart from the words
    after it would stand apart from them: "Snell & Wilcox MACH HD , composite in"."""
    ctx = render.Context(page=None, site=None, todos=[], assets=[])
    soup = soup_of(charts.response(ev, [["snell-machhd/composite", "leitch-x75-2/composite"]], ctx=ctx))
    for li in soup.select(".chart-legend li"):
        parts = [c for c in li.children if getattr(c, "name", None) or str(c).strip()]
        assert len(parts) == 2, li
        assert "key" in parts[0]["class"]
    first = soup.select_one(".chart-legend li")
    assert first.select_one(".legend-words").get_text() == "Snell & Wilcox MACH HD, composite in"
    assert first.select_one(".legend-words .dev")["data-tip"] == "snell-wilcox-mach-hd"


def test_the_table_under_a_response_chart_holds_the_measured_curve(ev):
    cap = ev.capture("leitch-x75-2/composite")
    soup = soup_of(charts.response(ev, [["leitch-x75-2/composite"]]))
    rows = soup.select("details.chart-data tbody tr")
    assert len(rows) == len(cap["detail"]["curve"])
    mhz, db = cap["detail"]["curve"][0]
    cells = [c.get_text(strip=True) for c in rows[0].find_all(["th", "td"])]
    assert cells == [f"{mhz:.2f}", f"{db:+.1f}".replace("-", "−")]


def test_a_response_chart_can_be_read_without_seeing_it(ev):
    soup = soup_of(charts.response(ev, [["snell-machhd/composite", "leitch-x75-2/composite"]]))
    svg = soup.find("svg")
    assert svg["role"] == "img"
    label = svg["aria-label"]
    assert "Snell & Wilcox MACH HD" in label and "Leitch X75-PQM (2)" in label and "MHz" in label
    assert soup.select_one("details.chart-data summary") is not None


def test_more_lines_than_there_are_checked_colors_is_refused(ev):
    four = ["snell-machhd/composite", "leitch-x75-2/composite", "aja-fs1/composite", "snell-iq/composite"]
    with pytest.raises(render.RenderError, match="three"):
        charts.response(ev, [four])


def test_panels_share_one_scale_and_one_legend(ev):
    panels = [["leitch-x50-1/composite", "leitch-x50-2/composite"],
              ["leitch-x75-1/composite", "leitch-x75-2/composite"]]
    soup = soup_of(charts.response(ev, panels, names=["TBC off", "TBC on"],
                                   titles=["Harris X50", "Leitch X75-PQM"]))
    plots = soup.select("svg")
    assert len(plots) == 2
    ticks = [[t.get_text() for t in svg.select("text.tick-y")] for svg in plots]
    assert ticks[0] == ticks[1] and len(ticks[0]) >= 3
    assert [li.get_text(strip=True) for li in soup.select(".chart-legend li")] == \
        ["TBC off", "TBC on", "half amplitude, −6 dB"]
    assert [t.get_text(strip=True) for t in soup.select(".chart-panel-title")] == ["Harris X50", "Leitch X75-PQM"]
    # the same name keeps the same color in every panel
    classes = [[p["class"] for p in svg.select("path.series")] for svg in plots]
    assert classes[0] == classes[1]


def test_the_scale_reaches_the_deepest_point_drawn(ev):
    cap = ev.capture("leitch-x75-2/composite")
    lowest = min(db for _, db in cap["detail"]["curve"])
    soup = soup_of(charts.response(ev, [["leitch-x75-2/composite"]]))
    ticks = [float(t.get_text().replace("−", "-")) for t in soup.select("svg text.tick-y")]
    assert min(ticks) <= lowest and max(ticks) >= 0


def test_the_false_color_chart_has_a_row_for_each_capture_asked_for(ev):
    soup = soup_of(charts.false_color(ev, "composite"))
    rows = soup.select(".dot-rows .row")
    composite = [c for c in ev.captures if c["input"] == "composite"]
    assert len(rows) == len(composite) == 18
    for row in rows:
        assert row.select_one(".mark-still") is not None and row.select_one(".mark-moving") is not None


def test_the_false_color_chart_groups_rows_by_what_the_report_inferred(ev):
    soup = soup_of(charts.false_color(ev, "composite"))
    groups = [g.get_text(strip=True) for g in soup.select(".dot-rows .group")]
    guesses = {c["detail"]["decoder_guess"] for c in ev.captures if c["input"] == "composite"}
    assert len(groups) == len(guesses)
    assert "inferred" in soup.get_text().lower()


def test_the_table_under_the_false_color_chart_prints_the_figures_as_the_report_does(ev):
    soup = soup_of(charts.false_color(ev, "composite"))
    rows = {r.find("th").get_text(strip=True): [td.get_text(strip=True) for td in r.find_all("td")]
            for r in soup.select("details.chart-data tbody tr")}
    cap = ev.capture("snell-iq/composite")
    assert rows["Snell & Wilcox IQDEC05"][-2:] == [cap["figures"]["cc_still"]["text"], cap["figures"]["cc_moving"]["text"]]
    assert rows["Harris X50 (1)"][0] == ev.settings("leitch-x50-1/composite") != ""


def test_a_row_of_the_false_color_chart_shows_its_settings_with_its_figures(ev):
    import json
    soup = soup_of(charts.false_color(ev, "composite"))
    tips = {json.loads(row["data-tip"])["head"]: json.loads(row["data-tip"]) for row in soup.select(".dot-rows .row")}
    assert tips["Harris X75-A3D (2)"]["note"] == ev.settings("leitch-x75-a3d-2/composite")
    assert tips["AJA FS1"]["note"] == ""
    assert soup.select(".dot-rows .row .dev") == []          # the row has one box, not a second inside it


def test_an_unknown_capture_in_a_chart_is_an_error(ev):
    with pytest.raises(render.RenderError):
        charts.response(ev, [["nobody/composite"]])


def test_a_chart_is_asked_for_from_an_article(tmp_path, ev):
    (tmp_path / "site" / "sources").mkdir(parents=True)
    (tmp_path / "site" / "site.yml").write_text(
        "title: T\nshelves:\n  - id: eval\n    title: E\n    pages:\n"
        "      - {id: a, title: A, slug: evaluation/a, source: blogs/evaluation/a.md, series: eval-part-1}\n")
    (tmp_path / "blogs" / "evaluation").mkdir(parents=True)
    (tmp_path / "blogs" / "evaluation" / "a.md").write_text(
        "# A\n\n"
        '{{chart response leitch-x50-1/composite leitch-x50-2/composite | leitch-x75-1/composite '
        'leitch-x75-2/composite names="TBC off,TBC on" titles="Harris X50,Leitch X75-PQM" '
        'caption="Two devices, each with its corrector off and on."}}\n\n'
        '{{chart false-color rows=composite caption="False color."}}\n')
    site = config.load_site(tmp_path)
    out = render.render_page(site.pages["a"], site, {}, shortcodes=ev.shortcodes())
    soup = soup_of(out.body)
    figures = soup.select("figure.chart")
    assert len(figures) == 2
    assert len(figures[0].select("svg")) == 2
    assert len(figures[1].select(".dot-rows .row")) == 18
    assert figures[0].find("figcaption").get_text(strip=True) == "Two devices, each with its corrector off and on."
    assert soup.find("p", string=re.compile("chart")) is None
