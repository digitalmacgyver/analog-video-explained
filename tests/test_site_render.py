"""The website's build: sources, citations, links, placeholders and the notice on the chart's pages.

Each test builds a tiny site in a temporary folder, so none of them needs the
share or the real articles.
"""

from __future__ import annotations

import textwrap
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import config, render, sources


SITE_YML = """
title: Test site
tagline: A site for tests
base_url: ""
repo_url: ""
shelves:
  - id: explainers
    title: Explainers
    pages:
      - id: comb
        label: Appendix B2
        title: Comb filters
        slug: explainers/comb-filters
        source: blogs/comb_filters/article.md
        summary: Telling color from detail.
        video: {topic: comb_filters, file: comb_filters.mp4, poster: stills/a/b.png, youtube: ""}
      - id: color
        label: Appendix B1
        title: Color on one wire
        slug: explainers/color-on-one-wire
        source: blogs/ntsc_color/article.md
        summary: A ripple on the brightness.
  - id: evaluation
    title: Measuring processors
    pages:
      - id: eval-composite
        title: Composite in
        slug: evaluation/composite-decoding
        source: blogs/evaluation/composite.md
        summary: Three decoders.
        series: test-chart
      - id: eval-good-tape
        title: A well mastered tape
        slug: evaluation/a-well-mastered-tape
        summary: Planned.
        status: planned
"""

SOURCES_YML = """
smpte170m:
  short: SMPTE 170M-2004
  cite: "SMPTE. *SMPTE 170M-2004: Composite Analog Video Signal, NTSC for Studio Applications.* 2004."
  url: https://doi.org/10.5594/SMPTE.ST170.2004
  host: publisher
  access: paywalled
  verified: 2026-12-24
gvg:
  short: "Grass Valley Group, *NTSC Studio Timing*"
  cite: "Grass Valley Group. *NTSC Studio Timing: Principles and Applications.* Issue 3, 1988."
  url: https://archive.org/details/example
  page_url: "https://archive.org/details/example/page/n{n}/mode/1up"
  page_offset: -1
  host: archive
  access: free
  verified: 2026-12-24
handout:
  short: "AVR-2 handout"
  cite: "Television Recording Operations Handout No. 5."
  url: null
  host: none
  why_no_link: No copy on an acceptable host.
"""


def make_site(tmp_path: Path, articles: dict[str, str], site_yml: str = SITE_YML, sources_yml: str = SOURCES_YML):
    (tmp_path / "site" / "sources").mkdir(parents=True)
    (tmp_path / "site" / "site.yml").write_text(site_yml)
    (tmp_path / "site" / "sources" / "all.yml").write_text(sources_yml)
    for rel, text in articles.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text))
    site = config.load_site(tmp_path)
    return site, sources.load_sources(tmp_path / "site" / "sources")


def rendered(tmp_path, body: str, page_id: str = "comb", **articles):
    files = {
        "blogs/comb_filters/article.md": "# Comb filters\n\ntext\n",
        "blogs/ntsc_color/article.md": "# Color on one wire\n\ntext\n",
        "blogs/evaluation/composite.md": "# Composite in\n\ntext\n",
    }
    files.update(articles)
    site, srcs = make_site(tmp_path, files)
    page = site.pages[page_id]
    (tmp_path / page.source).write_text(textwrap.dedent(body))
    out = render.render_page(page, site, srcs)
    return out, BeautifulSoup(out.body, "html.parser")


# ---- the register of sources ---------------------------------------------------

def test_a_source_on_a_refused_host_is_an_error(tmp_path):
    bad = SOURCES_YML + textwrap.dedent("""
    manual:
      short: A manual
      cite: "A manual."
      url: https://www.manualslib.com/manual/1/x.html
      host: archive
      access: free
      verified: 2026-12-24
    """)
    with pytest.raises(sources.SourceError, match="manualslib"):
        make_site(tmp_path, {}, sources_yml=bad)


def test_a_source_without_a_link_must_say_why(tmp_path):
    bad = SOURCES_YML.replace("  why_no_link: No copy on an acceptable host.\n", "")
    with pytest.raises(sources.SourceError, match="why_no_link"):
        make_site(tmp_path, {}, sources_yml=bad)


def test_a_linked_source_must_have_been_verified(tmp_path):
    bad = SOURCES_YML.replace("  host: publisher\n  access: paywalled\n  verified: 2026-12-24\n",
                              "  host: publisher\n  access: paywalled\n")
    with pytest.raises(sources.SourceError, match="verified"):
        make_site(tmp_path, {}, sources_yml=bad)


def test_a_page_link_uses_the_pattern_and_the_offset(tmp_path):
    _, srcs = make_site(tmp_path, {})
    assert srcs["gvg"].page_link(24) == "https://archive.org/details/example/page/n23/mode/1up"
    assert srcs["smpte170m"].page_link(8) is None


# ---- citations -----------------------------------------------------------------

def test_a_citation_in_prose_is_a_numbered_note_linked_to_the_page(tmp_path):
    out, soup = rendered(tmp_path, """\
        # Comb filters

        The ripple turns over every line [@gvg p.24]. There are 525 lines [@smpte170m p.8].
        And again [@gvg p.25].
        """)
    notes = soup.select("sup.cite")
    assert [n.get_text() for n in notes] == ["[1, p. 24]", "[2, p. 8]", "[1, p. 25]"]
    first = notes[0].find_all("a")
    assert first[0]["href"] == "#src-1"
    assert first[1]["href"] == "https://archive.org/details/example/page/n23/mode/1up"
    # the standard has no page pattern, so only the number is a link
    assert len(notes[1].find_all("a")) == 1
    assert [s.key for s, _ in out.cited] == ["gvg", "smpte170m"]


def test_a_citation_in_a_table_is_spelled_out(tmp_path):
    _, soup = rendered(tmp_path, """\
        # Comb filters

        | Quantity | Value | Source |
        |---|---|---|
        | Lines | 525 | [@smpte170m p.8] |
        """)
    cell = soup.find_all("td")[2]
    assert cell.get_text() == "SMPTE 170M-2004, p. 8"
    assert cell.find("a")["href"] == "#src-1"


def test_several_sources_in_one_citation(tmp_path):
    _, soup = rendered(tmp_path, "# Comb filters\n\nBoth say so [@gvg p.24; @smpte170m p.8].\n")
    assert soup.select_one("sup.cite").get_text() == "[1, p. 24; 2, p. 8]"


def test_an_unknown_source_stops_the_build(tmp_path):
    with pytest.raises(render.RenderError, match="nosuch"):
        rendered(tmp_path, "# Comb filters\n\nA claim [@nosuch p.1].\n")


def test_the_list_of_sources_links_what_can_be_linked(tmp_path):
    out, _ = rendered(tmp_path, "# Comb filters\n\nOne [@gvg p.24]. Two [@handout p.3]. Three [@smpte170m].\n")
    soup = BeautifulSoup(out.sources_html, "html.parser")
    items = soup.select("ol.sources > li")
    assert [li["id"] for li in items] == ["src-1", "src-2", "src-3"]
    assert items[0].find("a", class_="source-link")["href"] == "https://archive.org/details/example"
    assert items[1].find("a", class_="source-link") is None
    assert "No copy on an acceptable host" in items[1].get_text()
    assert "paywalled" in items[2].get_text().lower() or "paid" in items[2].get_text().lower()


def test_a_source_says_how_its_pages_are_numbered(tmp_path):
    yml = SOURCES_YML.replace("gvg:\n", "gvg:\n  pages_note: The printed page number is ours less 6.\n")
    files = {"blogs/comb_filters/article.md": "# Comb filters\n\nOne [@gvg p.24].\n",
             "blogs/ntsc_color/article.md": "# Color on one wire\n\ntext\n",
             "blogs/evaluation/composite.md": "# Composite in\n\ntext\n"}
    site, srcs = make_site(tmp_path, files, sources_yml=yml)
    out = render.render_page(site.pages["comb"], site, srcs)
    item = BeautifulSoup(out.sources_html, "html.parser").select_one("ol.sources > li")
    assert item.select_one(".source-pages").get_text() == "Cited here: p. 24. The printed page number is ours less 6."


def test_citations_inside_code_are_left_alone(tmp_path):
    out, soup = rendered(tmp_path, "# Comb filters\n\nWrite `[@gvg p.24]` to cite.\n")
    assert soup.find("code").get_text() == "[@gvg p.24]"
    assert out.cited == []


# ---- links, pictures and headings ----------------------------------------------

def test_a_link_to_another_article_becomes_a_link_to_its_page(tmp_path):
    _, soup = rendered(tmp_path, """\
        # Comb filters

        See [appendix B1](../ntsc_color/article.md#the-ripple) and
        [the measurements](../evaluation/composite.md).
        """)
    hrefs = [a["href"] for a in soup.find_all("a")]
    assert hrefs == ["color-on-one-wire.html#the-ripple", "../evaluation/composite-decoding.html"]


def test_a_link_to_a_file_that_is_not_a_page_points_at_the_repo_when_there_is_one(tmp_path):
    out, soup = rendered(tmp_path, "# Comb filters\n\nThe script is [`script.md`](script.md).\n",
                         **{"blogs/comb_filters/script.md": "x"})
    assert soup.find("a") is None and "script.md" in soup.get_text()
    assert any("repo_url" in t for t in out.todos)

    site, srcs = make_site(tmp_path / "two", {
        "blogs/comb_filters/article.md": "# Comb filters\n\nThe script is [`script.md`](script.md).\n",
        "blogs/comb_filters/script.md": "x",
        "blogs/ntsc_color/article.md": "# Color on one wire\n",
        "blogs/evaluation/composite.md": "# Composite in\n",
    }, site_yml=SITE_YML.replace('repo_url: ""', 'repo_url: "https://github.com/someone/analog-video"'))
    out = render.render_page(site.pages["comb"], site, srcs)
    href = BeautifulSoup(out.body, "html.parser").find("a")["href"]
    assert href == "https://github.com/someone/analog-video/blob/main/blogs/comb_filters/script.md"


def test_a_link_to_a_missing_file_stops_the_build(tmp_path):
    with pytest.raises(render.RenderError, match="nowhere.md"):
        rendered(tmp_path, "# Comb filters\n\nSee [this](nowhere.md).\n")


def test_a_picture_is_copied_and_captioned(tmp_path):
    still = tmp_path / "blogs" / "comb_filters" / "media" / "stills" / "a" / "b.png"
    still.parent.mkdir(parents=True)
    from PIL import Image
    Image.new("RGB", (192, 108), "#102030").save(still)
    out, soup = rendered(tmp_path, "# Comb filters\n\n![Two lines of signal](media/stills/a/b.png)\n")
    img = soup.find("img")
    assert img["src"] == "../assets/img/comb_filters/stills/a/b.png"
    assert img["alt"] == "Two lines of signal"
    assert (img["width"], img["height"]) == ("192", "108")
    assert soup.find("figcaption").get_text() == "Two lines of signal"
    assert (still, "assets/img/comb_filters/stills/a/b.png") in out.assets


def test_a_picture_without_words_stops_the_build(tmp_path):
    still = tmp_path / "blogs" / "comb_filters" / "media" / "x.png"
    still.parent.mkdir(parents=True)
    still.write_bytes(b"")
    with pytest.raises(render.RenderError, match="alt"):
        rendered(tmp_path, "# Comb filters\n\n![](media/x.png)\n")


def test_a_link_to_the_video_file_goes_to_the_player(tmp_path):
    _, soup = rendered(tmp_path, "# Comb filters\n\nWatch [`comb_filters.mp4`](media/comb_filters.mp4).\n")
    assert soup.find("a")["href"] == "#video"


def test_headings_get_the_anchors_github_gives_them(tmp_path):
    out, soup = rendered(tmp_path, """\
        # Comb filters

        ## What we simplified

        ## The real numbers, and where they come from

        ## What "TBC on" does

        ### A smaller heading
        """)
    assert [h["id"] for h in soup.find_all("h2")] == [
        "what-we-simplified", "the-real-numbers-and-where-they-come-from", "what-tbc-on-does"]
    assert out.toc == [("what-we-simplified", "What we simplified"),
                       ("the-real-numbers-and-where-they-come-from", "The real numbers, and where they come from"),
                       ("what-tbc-on-does", 'What "TBC on" does')]


def test_the_title_must_match_the_site_map(tmp_path):
    with pytest.raises(render.RenderError, match="title"):
        rendered(tmp_path, "# Some other title\n\ntext\n")


def test_the_series_line_under_the_title_is_dropped(tmp_path):
    _, soup = rendered(tmp_path, "# Comb filters\n\n*Analog video from the ground up, appendix B2.*\n\nFirst paragraph.\n")
    assert "from the ground up" not in soup.get_text()
    assert soup.find("h1") is None


def test_a_note_block_becomes_a_callout(tmp_path):
    _, soup = rendered(tmp_path, "# Comb filters\n\n> [!NOTE]\n> Measured, not inferred.\n")
    box = soup.select_one("aside.callout.note")
    assert box is not None and "Measured, not inferred." in box.get_text()
    assert "[!NOTE]" not in soup.get_text()


def test_a_wide_table_can_scroll(tmp_path):
    _, soup = rendered(tmp_path, "# Comb filters\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
    assert soup.find("table").parent["class"] == ["table-wrap"]


# ---- placeholders ----------------------------------------------------------------

def test_a_named_page_is_a_link_once_it_is_published(tmp_path):
    _, soup = rendered(tmp_path, "# Comb filters\n\nRead {{page eval-composite}} next.\n")
    link = soup.find("a")
    assert link["href"] == "../evaluation/composite-decoding.html" and link.get_text() == "Composite in"


def test_a_planned_page_is_named_but_not_linked_and_is_listed(tmp_path):
    out, soup = rendered(tmp_path, "# Comb filters\n\nThat is {{page eval-good-tape}}.\n")
    assert soup.find("a") is None
    note = soup.select_one("span.planned")
    assert note.get_text() == "A well mastered tape (planned)"
    assert any("eval-good-tape" in t for t in out.todos)


def test_an_unknown_placeholder_stops_the_build(tmp_path):
    with pytest.raises(render.RenderError, match="no-such-page"):
        rendered(tmp_path, "# Comb filters\n\nRead {{page no-such-page}}.\n")
    with pytest.raises(render.RenderError, match="frobnicate"):
        rendered(tmp_path / "b", "# Comb filters\n\n{{frobnicate 3}}\n")


def test_a_placeholder_can_carry_its_own_words(tmp_path):
    _, soup = rendered(tmp_path, '# Comb filters\n\nSee {{page eval-composite "the measurements"}}.\n')
    assert soup.find("a").get_text() == "the measurements"


# ---- the notice on the pages about the chart ----------------------------------------------------

def test_part_1_pages_carry_the_notice_and_others_do_not(tmp_path):
    out, _ = rendered(tmp_path, "# Composite in\n\nFirst paragraph.\n", page_id="eval-composite")
    assert "perfect signal" in out.notice_html
    assert "does not test time base correction" in out.notice_html.lower().replace("<strong>", "").replace("</strong>", "")
    out, _ = rendered(tmp_path / "b", "# Comb filters\n\ntext\n")
    assert out.notice_html == ""


# ---- what must never be published ---------------------------------------------------

def test_private_text_is_found(tmp_path):
    html = "<p>saved in /wintmp/analog_video/blog and /home/someone/x; write to a.person@example.org</p>"
    found = render.private_text(html, names=["A. Person"])
    assert "/wintmp/" in found and "/home/" in found and "a.person@example.org" in found
    assert render.private_text("<p>Written by A. Person</p>", names=["A. Person"]) == ["A. Person"]
    assert render.private_text("<p>nothing here; see https://example.org/home/page</p>", names=["A. Person"]) == []


def test_a_placeholders_words_can_hold_quotation_marks(tmp_path):
    _, soup = rendered(tmp_path, '# Comb filters\n\nSee {{page eval-composite "What \\"TBC on\\" does"}}.\n')
    assert soup.find("a").get_text() == 'What "TBC on" does'


def test_a_placeholder_that_cannot_be_read_stops_the_build(tmp_path):
    with pytest.raises(render.RenderError, match="cannot be read"):
        rendered(tmp_path, '# Comb filters\n\nSee {{page eval-composite "unclosed}}.\n')


def test_the_pages_cited_from_a_source_are_listed_in_page_order(tmp_path):
    """Listed in the order they were cited, a long list (66, 14, 15, 99, 21) cannot be scanned."""
    out, _ = rendered(tmp_path, "# Comb filters\n\nA [@gvg p.66]. B [@gvg p.14]. C [@gvg pp.14-15]. D [@gvg p.9]. "
                                "E [@gvg p.66]. F [@gvg pp.112-113].\n")
    item = BeautifulSoup(out.sources_html, "html.parser").select_one("ol.sources > li")
    assert item.select_one(".source-pages").get_text() == "Cited here: pp. 9, 14, 14–15, 66, 112–113."
    assert [src.key for src, _ in out.cited] == ["gvg"]


def test_a_citation_mark_cannot_be_parted_from_the_word_it_follows(tmp_path):
    """Without this a mark can start a line by itself, cut off from the sentence it belongs to."""
    out, _ = rendered(tmp_path, "# Comb filters\n\nOne claim.[@gvg p.24] Another, spaced. [@gvg p.25] In a table:\n\n"
                                "| a | b |\n|---|---|\n| x | [@gvg p.26] |\n")
    joiner = "\u2060"
    assert out.body.count(joiner + '<sup class="cite">') == 2
    assert "claim." + joiner + "<sup" in out.body
    assert "spaced." + joiner + "<sup" in out.body          # and the space before a mark is taken up
    assert joiner not in BeautifulSoup(out.body, "html.parser").find("table").decode()


# ---- small boxes of words that a name on the page can open ---------------------------

def box_page(tmp_path, body: str, finish=None):
    site, srcs = make_site(tmp_path, {"blogs/comb_filters/article.md": body,
                                      "blogs/ntsc_color/article.md": "# Color on one wire\n\ntext\n",
                                      "blogs/evaluation/composite.md": "# Composite in\n\ntext\n"})

    def named(args, ctx):
        ctx.tips["unit-" + args[0]] = f"<p>What {args[0]} was set to.</p>"
        return f'<span data-tip="unit-{args[0]}">{args[0]}</span>'

    out = render.render_page(site.pages["comb"], site, srcs, {"named": named}, finish=finish)
    return out, BeautifulSoup(out.body, "html.parser")


def test_a_placeholder_can_leave_a_box_of_words_and_the_page_carries_each_once(tmp_path):
    _, soup = box_page(tmp_path, "# Comb filters\n\nThrough {{named a}} and {{named b}}, then {{named a}} again.\n")
    held = soup.select("div.tips > div")
    assert [box["id"] for box in held] == ["tip-unit-a", "tip-unit-b"]
    assert held[0].get_text() == "What a was set to."
    assert soup.select_one("div.tips").has_attr("hidden")                    # shown only when a name asks for it
    assert soup.select_one("div.tips").find_previous("p") is not None        # after the article, not before it


def test_a_page_without_such_boxes_carries_none(tmp_path):
    _, soup = box_page(tmp_path, "# Comb filters\n\nNothing to open here.\n")
    assert soup.select("div.tips") == []


def test_whoever_knows_a_pages_subject_can_finish_its_text(tmp_path):
    def finish(soup, ctx):
        for node in soup.find_all(string=lambda s: "wobble" in s):
            node.replace_with(node.replace("wobble", "time base error"))
        ctx.tips["term"] = "<p>The engineers' word.</p>"

    _, soup = box_page(tmp_path, "# Comb filters\n\nA wobble, cited.[@smpte170m p.8] {{named a}}\n", finish=finish)
    assert "A time base error, cited." in soup.get_text()
    assert soup.select_one("sup.cite") is not None                           # the page's own work is done first
    assert [box["id"] for box in soup.select("div.tips > div")] == ["tip-unit-a", "tip-term"]
