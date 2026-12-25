"""Building a whole (small) site: what is written, and what the checker catches."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import build, favicon

from test_site_render import SITE_YML, SOURCES_YML

ROOT = Path(__file__).resolve().parents[1]
HOME = """
  - id: home
    title: Home
    pages:
      - id: home
        title: Test site
        slug: index
        source: blogs/home.md
        summary: The front page.
"""


@pytest.fixture
def tiny(tmp_path):
    root = tmp_path / "repo"
    (root / "site" / "sources").mkdir(parents=True)
    (root / "site" / "site.yml").write_text(SITE_YML.replace("shelves:\n", "shelves:\n" + HOME.strip("\n") + "\n", 1))
    (root / "site" / "sources" / "all.yml").write_text(SOURCES_YML)
    for folder in ("templates", "static"):
        (root / "site" / folder).symlink_to(ROOT / "site" / folder)
    files = {
        "blogs/home.md": "# Test site\n\nWelcome.\n\n## Explainers\n\n{{shelf explainers}}\n\n"
                         "## Measuring VCRs, TBCs and video processors\n\n{{shelf eval-part-1}}\n\n## Reference\n\nNone yet.\n",
        "blogs/comb_filters/article.md": "# Comb filters\n\nSee [color](../ntsc_color/article.md#a-ripple) "
                                         "and {{page eval-composite}}. A fact [@gvg p.24].\n\n## One\n\n## Two\n",
        "blogs/ntsc_color/article.md": "# Color on one wire\n\n## A ripple\n\ntext\n",
        "blogs/evaluation/composite.md": "# Composite in\n\nFirst paragraph.\n",
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    return root


def page(out: Path, rel: str) -> BeautifulSoup:
    return BeautifulSoup((out / rel).read_text(encoding="utf-8"), "html.parser")


def test_every_published_page_is_written_and_nothing_else(tiny, tmp_path):
    report = build.build(tiny, tmp_path / "out", media=False)
    written = sorted(str(p.relative_to(tmp_path / "out")) for p in (tmp_path / "out").rglob("*.html"))
    assert written == ["404.html", "evaluation/composite-decoding.html", "explainers/color-on-one-wire.html",
                       "explainers/comb-filters.html", "index.html"]
    assert (tmp_path / "out" / ".nojekyll").exists()
    assert (tmp_path / "out" / "assets" / "site.css").exists()
    assert report.problems == []


def test_a_built_site_passes_its_own_check(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    assert build.check_output(tmp_path / "out", names=["A. Person"], media=False) == []


def test_links_are_relative_so_the_site_opens_from_a_folder(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "explainers/comb-filters.html")
    hrefs = [a["href"] for a in soup.find_all("a") if not a["href"].startswith(("#", "https://"))]
    assert hrefs and all(not h.startswith("/") for h in hrefs)
    assert soup.find("link", rel="stylesheet")["href"] == "../assets/site.css"
    assert soup.select_one("a.site-name")["href"] == "../index.html"


def test_the_home_page_lists_each_shelf_and_marks_what_is_planned(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "index.html")
    lists = soup.select("ol.shelf-list")
    assert [a.get_text() for a in lists[0].select(".shelf-title a")] == ["Comb filters", "Color on one wire"]
    assert lists[0].select_one(".shelf-label").get_text() == "Appendix B2"
    planned = lists[1].select(".planned")
    assert [p.get_text() for p in planned] == ["A well mastered tape (planned)"]


def test_the_part_1_notice_comes_before_the_article(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "evaluation/composite-decoding.html")
    notice = soup.select_one("aside.notice")
    assert notice is not None and "perfect signal" in notice.get_text()
    assert notice.find_next("div", class_="prose") is not None
    assert notice.find_previous("div", class_="prose") is None
    assert page(tmp_path / "out", "explainers/comb-filters.html").select_one("aside.notice") is None


def test_each_page_says_where_to_go_next(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "explainers/comb-filters.html")
    onward = {li.select_one(".onward-why").get_text(): li for li in soup.select("nav.onward li")}
    assert onward["Next"].find("a")["href"] == "color-on-one-wire.html"
    assert onward["All pages"].find("a")["href"] == "../index.html"


def test_what_is_still_open_is_listed(tiny, tmp_path):
    report = build.build(tiny, tmp_path / "out", media=False)
    joined = "\n".join(report.todos)
    assert "base_url" in joined and "repo_url" in joined and "license" in joined
    assert "eval-good-tape" in joined          # a planned page
    assert "YouTube" in joined                 # the comb filter video has no id yet


def test_the_check_finds_a_broken_link_a_missing_anchor_and_private_text(tiny, tmp_path):
    out = tmp_path / "out"
    build.build(tiny, out, media=False)
    target = out / "explainers" / "comb-filters.html"
    html = target.read_text(encoding="utf-8")
    target.write_text(html.replace("color-on-one-wire.html#a-ripple", "color-on-one-wire.html#no-such-anchor")
                      .replace("</article>", '<a href="gone.html">x</a><p>by A. Person, /home/someone/x</p></article>'))
    problems = "\n".join(build.check_output(out, names=["A. Person"], media=False))
    assert "no-such-anchor" in problems and "gone.html" in problems
    assert "A. Person" in problems and "/home/" in problems


def test_a_draft_page_is_not_built_and_is_listed(tiny, tmp_path):
    yml = (tiny / "site" / "site.yml").read_text().replace(
        "        summary: A ripple on the brightness.\n", "        summary: A ripple on the brightness.\n        status: draft\n")
    (tiny / "site" / "site.yml").write_text(yml)
    report = build.build(tiny, tmp_path / "out", media=False)
    assert not (tmp_path / "out" / "explainers" / "color-on-one-wire.html").exists()
    assert any("draft" in t and "color" in t for t in report.todos)
    assert any("draft" in p for p in build.check_output(tmp_path / "out", names=[], media=False, drafts=report.drafts))


def test_the_home_page_opens_with_a_loop_cut_from_a_video_that_can_be_paused(tiny, tmp_path):
    home = tiny / "blogs" / "home.md"
    home.write_text(home.read_text().replace(
        "Welcome.", '{{hero comb_filters comb_filters.mp4 246 12 "One dot of light." "Slowed down."}}'))
    report = build.build(tiny, tmp_path / "out", media=False)
    assert report.problems == []
    hero = page(tmp_path / "out", "index.html").select_one("div.hero")
    video = hero.find("video")
    assert video.has_attr("controls") and video.has_attr("muted") and video.has_attr("loop")
    assert video["poster"] == "media/home_loop.jpg"
    assert video.find("source")["src"] == "media/home_loop.mp4"
    assert [p.get_text() for p in hero.select(".hero-words p")] == ["One dot of light.", "Slowed down."]


def test_a_loop_needs_a_start_and_a_length(tiny, tmp_path):
    home = tiny / "blogs" / "home.md"
    home.write_text(home.read_text().replace("Welcome.", '{{hero comb_filters comb_filters.mp4 "words"}}'))
    with pytest.raises(Exception, match="hero"):
        build.build(tiny, tmp_path / "out", media=False)


# ---- the glossary, gathered from the explainers' own tables --------------------------

WORDS_C = """
## Glossary

| In the video | The engineers' word | Source |
|---|---|---|
| brightness | luminance, or luma; written Y | [@gvg p.24] |
| the ripple | the color subcarrier | [@gvg p.24] |
| telling the two apart | Y/C separation | [@gvg p.24] |

## After
"""
WORDS_B = """
## Glossary

| In the video | The engineers' word |
|---|---|
| brightness | luminance, or luma; written Y |
| the short run of ripple | a *burst* |
"""


@pytest.fixture
def worded(tiny):
    (tiny / "blogs" / "comb_filters" / "article.md").write_text(
        "# Comb filters\n\nA fact [@gvg p.24].\n" + WORDS_C)
    (tiny / "blogs" / "ntsc_color" / "article.md").write_text("# Color on one wire\n\n## A ripple\n\ntext\n" + WORDS_B)
    site = (tiny / "site" / "site.yml").read_text()
    (tiny / "site" / "site.yml").write_text(site + """  - id: reference
    title: Reference
    pages:
      - id: glossary
        title: Glossary
        slug: reference/glossary
        source: blogs/reference/glossary.md
        summary: Words.
""")
    (tiny / "blogs" / "reference").mkdir()
    (tiny / "blogs" / "reference" / "glossary.md").write_text("# Glossary\n\n{{glossary}}\n")
    return tiny


def glossary_rows(out: Path) -> list[list[str]]:
    table = page(out, "reference/glossary.html").select_one("table.glossary")
    return [[cell.get_text(" ", strip=True) for cell in row.find_all(["th", "td"])] for row in table.select("tbody tr")]


def test_the_glossary_gathers_every_explainers_table_in_order_of_the_engineers_word(worded, tmp_path):
    report = build.build(worded, tmp_path / "out", media=False)
    assert report.problems == []
    rows = glossary_rows(tmp_path / "out")
    # "a burst" and "the color subcarrier" are filed under b and c, not under a and t
    assert [r[0] for r in rows] == ["a burst", "the color subcarrier", "luminance, or luma; written Y",
                                    "Y/C separation"]
    assert rows[0][1] == "the short run of ripple"


def test_a_word_two_explainers_share_is_one_row_that_links_to_both(worded, tmp_path):
    build.build(worded, tmp_path / "out", media=False)
    table = page(tmp_path / "out", "reference/glossary.html").select_one("table.glossary")
    luma = next(row for row in table.select("tbody tr") if "luminance" in row.get_text())
    assert luma.find_all("td")[0].get_text(strip=True) == "brightness"
    links = [(a.get_text(strip=True), a["href"]) for a in luma.find_all("a")]
    assert links == [("Appendix B2", "../explainers/comb-filters.html#glossary"),
                     ("Appendix B1", "../explainers/color-on-one-wire.html#glossary")]


def test_the_glossary_leaves_the_sources_to_the_explainers(worded, tmp_path):
    build.build(worded, tmp_path / "out", media=False)
    text = page(tmp_path / "out", "reference/glossary.html").select_one("table.glossary").get_text()
    assert "gvg" not in text and "Grass Valley" not in text and "[@" not in text


def test_an_explainer_with_no_table_of_words_is_listed_as_still_open(worded, tmp_path):
    (worded / "blogs" / "ntsc_color" / "article.md").write_text("# Color on one wire\n\n## A ripple\n\ntext\n")
    report = build.build(worded, tmp_path / "out", media=False)
    assert any("color" in todo and "engineers" in todo for todo in report.todos)
    assert len(glossary_rows(tmp_path / "out")) == 3


def test_explainers_that_add_to_the_same_word_share_a_row(worded, tmp_path):
    """One says "cross-luminance", another adds what it is called when it moves: one row, each addition once."""
    for folder, row in (("comb_filters", "| dots | cross-luminance; along an edge, hanging dots |"),
                        ("ntsc_color", "| ripple left in the brightness | Cross-luminance; when it moves, dot crawl |")):
        path = worded / "blogs" / folder / "article.md"
        text = path.read_text()
        at = text.index("| brightness |")
        path.write_text(text[:at] + row + ("" if "Source" not in text else " [@gvg p.24] |") + "\n" + text[at:])
    build.build(worded, tmp_path / "out", media=False)
    rows = [r for r in glossary_rows(tmp_path / "out") if "luminance" in r[0] and "cross" in r[0].lower()]
    assert rows == [["cross-luminance; along an edge, hanging dots; when it moves, dot crawl",
                     "dots; ripple left in the brightness", "Appendix B2 , Appendix B1"]]


def test_the_footer_states_the_license_and_links_to_its_text_once_the_repo_is_known(tiny, tmp_path):
    yml = tiny / "site" / "site.yml"
    text = yml.read_text()
    assert "license:" not in text and 'repo_url: ""' in text
    yml.write_text(text.replace('repo_url: ""', 'repo_url: ""\nlicense: "Free to reuse under the MIT License."'))
    report = build.build(tiny, tmp_path / "one", media=False)
    foot = page(tmp_path / "one", "index.html").select_one("footer.site-foot")
    assert "Free to reuse under the MIT License." in foot.get_text()
    assert not any("LICENSE" in a["href"] for a in foot.find_all("a"))        # nowhere to link to yet
    assert not any(t.startswith("license") for t in report.todos)
    yml.write_text(yml.read_text().replace('repo_url: ""', 'repo_url: "https://github.com/example/analog-video"'))
    build.build(tiny, tmp_path / "two", media=False)
    foot = page(tmp_path / "two", "index.html").select_one("footer.site-foot")
    assert [a["href"] for a in foot.find_all("a") if "LICENSE" in a["href"]] \
        == ["https://github.com/example/analog-video/blob/main/LICENSE"]


def test_a_page_names_its_own_address_once_the_site_has_one_and_that_is_not_a_load_from_another_site(tiny, tmp_path):
    yml = tiny / "site" / "site.yml"
    yml.write_text(yml.read_text().replace('base_url: ""', 'base_url: "https://example.github.io/analog-video/"'))
    out = tmp_path / "out"
    build.build(tiny, out, media=False)
    link = page(out, "explainers/comb-filters.html").find("link", rel="canonical")
    assert link["href"] == "https://example.github.io/analog-video/explainers/comb-filters.html"
    assert build.check_output(out, names=[], media=False) == []
    # a stylesheet or a picture fetched from elsewhere is still a problem
    target = out / "explainers" / "comb-filters.html"
    target.write_text(target.read_text(encoding="utf-8").replace(
        "</head>", '<link rel="stylesheet" href="https://example.org/x.css"></head>'))
    assert any("loads https://example.org/x.css from another site" in p
               for p in build.check_output(out, names=[], media=False))


def test_every_page_names_the_sites_icon_twice_and_both_files_are_built(tiny, tmp_path):
    out = tmp_path / "out"
    report = build.build(tiny, out, media=False)
    home = page(out, "index.html").find_all("link", rel="icon")
    assert [(link["href"], link.get("sizes"), link.get("type")) for link in home] \
        == [("favicon.ico", "16x16 32x32 48x48", None), ("assets/icon.svg", "any", "image/svg+xml")]
    deeper = page(out, "explainers/comb-filters.html").find_all("link", rel="icon")
    assert [link["href"] for link in deeper] == ["../favicon.ico", "../assets/icon.svg"]
    assert (out / "favicon.ico").read_bytes() == favicon.ico()               # at the root, where one is looked for
    assert (out / "assets" / "icon.svg").read_text(encoding="utf-8") == favicon.svg()
    assert report.problems == [] and build.check_output(out, names=[], media=False) == []


def test_the_page_for_an_address_that_does_not_exist_names_the_icon_by_its_whole_address(tiny, tmp_path):
    yml = tiny / "site" / "site.yml"
    yml.write_text(yml.read_text().replace('base_url: ""', 'base_url: "https://example.github.io/analog-video/"'))
    build.build(tiny, tmp_path / "out", media=False)
    link = page(tmp_path / "out", "404.html").find("link", rel="icon")
    assert link["href"] == "https://example.github.io/analog-video/favicon.ico"


# ---- the links to the rest of the site, under "On this page" (the author's request, 2026-12-25) -----

def test_the_side_rail_links_to_the_home_page_and_its_sections(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "explainers/comb-filters.html")
    block = soup.select_one("nav.rail .site-links")
    assert block is not None
    assert block.find_previous("p", class_="rail-title") is not None            # it comes after "On this page"
    home = block.select_one("a.site-links-home")
    assert home["href"] == "../index.html" and home.get_text(strip=True) == "Test site"
    sections = [(a.get_text(strip=True), a["href"]) for a in block.select(".site-links-sections a")]
    assert sections == [("Explainers", "../index.html#explainers"),
                        ("Measurements", "../index.html#measuring-vcrs-tbcs-and-video-processors"),
                        ("Reference", "../index.html#reference")]
    current = [a.get_text(strip=True) for a in block.select(".site-links-sections a[aria-current]")]
    assert current == ["Explainers"]                                             # the shelf this page is on


def test_only_the_list_of_sections_scrolls_so_the_way_back_stays_in_view(tiny, tmp_path):
    """"An always accessible link back to the home page": a long list of sections must not push it off the screen."""
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "explainers/comb-filters.html")
    scroller = soup.select_one("nav.rail .rail-scroll")
    assert scroller is not None and scroller.select_one("ol.rail-toc") is not None
    assert scroller.select_one(".site-links") is None                            # the links are outside what scrolls
    css = (ROOT / "site/static/site.css").read_text(encoding="utf-8")
    assert re.search(r"\.rail-scroll\s*\{[^}]*overflow-y:\s*auto", css)
    assert not re.search(r"\.rail\s*\{[^}]*overflow-y", css)                     # the rail as a whole does not scroll


def test_the_side_rail_goes_to_the_video_before_and_the_video_after(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    first = page(tmp_path / "out", "explainers/comb-filters.html").select_one("nav.rail .site-links-step")
    assert first.select_one("a.step-prior") is None                              # the first video has none before it
    after = first.select_one("a.step-next")
    assert after["href"] == "color-on-one-wire.html" and "Next video" in after.get_text(" ", strip=True)
    assert "Color on one wire" in after["title"] and "Appendix B1" in after["title"]
    last = page(tmp_path / "out", "explainers/color-on-one-wire.html").select_one("nav.rail .site-links-step")
    before = last.select_one("a.step-prior")
    assert before["href"] == "comb-filters.html" and "Prior video" in before.get_text(" ", strip=True)
    assert last.select_one("a.step-next") is None


def test_a_page_that_is_not_a_video_steps_by_page_and_never_to_a_planned_one(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "evaluation/composite-decoding.html")
    block = soup.select_one("nav.rail .site-links")
    assert block is not None                                  # a page with no headings still has the rail's links
    assert soup.select_one("nav.rail .rail-title") is None    # ...and no "On this page" with nothing under it
    assert block.select_one(".site-links-step") is None       # the only other page of its shelf is planned
    assert block.select_one("a.site-links-home")["href"] == "../index.html"


def test_a_narrow_screen_has_the_same_links_and_the_home_page_has_none(tiny, tmp_path):
    build.build(tiny, tmp_path / "out", media=False)
    soup = page(tmp_path / "out", "explainers/comb-filters.html")
    folded = soup.select_one("details.contents .site-links")
    assert folded is not None and folded.select_one("a.site-links-home")["href"] == "../index.html"
    # The fold's own words say that the way to the rest of the site is inside it.
    assert soup.select_one("details.contents summary").get_text(strip=True) == "On this page, and the rest of the site"
    assert page(tmp_path / "out", "index.html").select_one(".site-links") is None
