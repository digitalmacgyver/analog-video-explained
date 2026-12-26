"""The real site, built once without its videos: what every page must have before it is handed over."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from sitegen import build, config, evaldata

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def site() -> config.Site:
    return config.load_site(ROOT)


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("site")
    report = build.build(ROOT, out, media=False)
    return out, report


def page_file(out: Path, page: config.Page) -> Path:
    return out / f"{page.slug}.html"


def git(key: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "config", key], capture_output=True, text=True).stdout.strip()


# ---- nothing is left unfinished -----------------------------------------------------

def test_no_page_is_still_a_draft(site):
    drafts = [p.id for p in site.pages.values() if p.status == "draft"]
    assert drafts == []


def test_the_only_things_left_open_wait_on_publishing(built):
    """Planned pages, what cannot be filled in until the uploads exist, and what is still to be found or
    asked about a device's settings (`settings_open` in devices.yml)."""
    _, report = built
    waiting = ("planned page", "YouTube", "repo_url", "base_url", "no manual was found", "the owner has not said")
    other = [t for t in report.todos if not any(w in t for w in waiting)]
    assert other == []


def test_the_build_has_no_problems(built):
    out, report = built
    names = [git("user.name"), git("user.email")]       # read here, so that neither is written into the repo
    assert report.problems == []
    assert build.check_output(out, names, media=False, drafts=report.drafts) == []


# ---- the notice --------------------------------------------------------------------

NOTICE_SAYS = {"test-chart": ("perfect signal", "does not test time base correction"),
               "home-tape": ("one scene of one home tape", "not a verdict on a device"),
               "tape-commercial": ("one scene of one commercial tape", "not a verdict on a device", "no known-correct picture")}


def test_the_pages_of_the_commercial_tape_carry_its_notice_and_not_the_home_tapes(site):
    for page in ("tape-commercial-vcrs", "tape-commercial-processors", "tape-commercial-clipping"):
        assert site.pages[page].series == "tape-commercial"
    for page in ("tape-edge", "tape-clipping"):
        assert site.pages[page].series == "home-tape"


def test_every_page_of_a_series_opens_with_its_notice_and_no_other_page_has_one(site, built):
    out, _ = built
    seen = set()
    for page in site.pages.values():
        if page.status != "published":
            continue
        soup = BeautifulSoup(page_file(out, page).read_text(encoding="utf-8"), "html.parser")
        notice = soup.select_one(".notice")
        if page.series in NOTICE_SAYS:
            assert notice is not None, page.id
            words = notice.get_text(" ", strip=True).lower()
            assert all(phrase in words for phrase in NOTICE_SAYS[page.series]), page.id
            first_text = soup.select_one(".prose").find(["p", "h2"])
            assert notice.sourceline <= first_text.sourceline, f"{page.id}: the notice comes after the text"
            seen.add(page.series)
        else:
            assert notice is None, page.id
    assert seen == set(NOTICE_SAYS)


# ---- measured figures are looked up, never typed --------------------------------------

def test_no_measured_figure_is_typed_into_an_evaluation_page(site):
    ev = evaldata.Evaluation.load(ROOT)
    for page in site.pages.values():
        if page.series != "test-chart" or page.status != "published":
            continue
        allowed = ev.constants + (ev.landmarks if page.id == "eval-measures" else [])
        typed = evaldata.typed_figures((ROOT / page.source).read_text(encoding="utf-8"), allowed)
        assert typed == [], f"{page.id}: typed figures {typed}"


def test_an_explainer_states_no_figure_from_the_evaluation(site):
    """The explainers link the measurements; the numbers stay on the pages that look them up."""
    ev = evaldata.Evaluation.load(ROOT)
    measured = {fig["text"] for cap in ev.captures for key, fig in cap["figures"].items()
                if key in ("cc_still", "cc_moving", "diag_luma", "luma_m6db", "c_m3db") and any(ch.isdigit() for ch in fig["text"])}
    measured -= {"0.0%", "0.1%", "0.2%", "0.3%", "100%", "99%", ">5.4 MHz", ">1.5 MHz"}
    for page in site.pages.values():
        if not page.video:
            continue
        text = (ROOT / page.source).read_text(encoding="utf-8")
        for line in text.splitlines():
            if "eval-" in line:
                assert not any(m in line for m in measured), f"{page.id}: {line.strip()[:90]}"


# ---- the video's buttons --------------------------------------------------------------

def test_the_buttons_for_each_act_carry_the_times_in_the_timing_file(site, built):
    out, _ = built
    seen = 0
    for page in site.pages.values():
        if not page.video or page.status != "published":
            continue
        beats = ROOT / "blogs" / page.video["topic"] / "media" / "beats" / page.video["beats"]
        timing = json.loads(beats.read_text())
        soup = BeautifulSoup(page_file(out, page).read_text(encoding="utf-8"), "html.parser")
        buttons = soup.select(".acts button")
        assert [float(b["data-t"]) for b in buttons] == [round(a["start"], 2) for a in timing["acts"]], page.id
        assert float(buttons[0]["data-t"]) < 1.0 and len(buttons) >= 4, page.id
        seen += 1
    assert seen == 9


# ---- headings: blogs/STYLE_GUIDE.md, entry 1 ----------------------------------------------------

FENCED = re.compile(r"^```.*?^```", re.S | re.M)
HEADING = re.compile(r"^(#{2,4}) (.+?)[ \t]*$", re.M)
# Phrases the rule was written against: a beat in a narrative, or a label that could head any page.
NOT_AN_OUTLINE = re.compile(
    r"^(two passes|the whole machine|going deeper|what (the )?engineers call it|make it yourself|what we simplified"
    r"|the real numbers.*|where next|(one|two) doors? out|the ladder.*|the tables?|the list|the plan|the chain"
    r"|what .* (cannot|does not|can not) (tell|show).*|what .* leaves out|what to take from this)$", re.I)
SHARED = ["Glossary", "Simplifications in the video", "Reference values", "Rendering the video"]


def headings(page: config.Page, level: int | None = None) -> list[str]:
    text = FENCED.sub("", (ROOT / page.source).read_text(encoding="utf-8"))
    return [words for marks, words in HEADING.findall(text) if level is None or len(marks) == level]


def written(site) -> list[config.Page]:
    return [p for p in site.pages.values() if p.status == "published" and p.source]


def test_no_heading_is_a_question_or_a_beat_in_a_story(site):
    poor = [(p.id, h) for p in written(site) for h in headings(p) if h.endswith("?") or NOT_AN_OUTLINE.match(h)]
    assert poor == []


def test_no_heading_is_used_twice_on_a_page(site):
    twice = [(p.id, h) for p in written(site) for h in set(headings(p)) if headings(p).count(h) > 1]
    assert twice == []


def test_every_explainer_ends_with_the_same_four_sections_after_its_details(site):
    explainers = [p for p in written(site) if p.shelf == "explainers"]
    assert len(explainers) == 9
    for p in explainers:
        top = headings(p, level=2)
        assert top[-4:] == SHARED, p.id
        assert top[-5].endswith(" in detail"), (p.id, top[-5])


def test_what_the_build_adds_to_a_page_is_headed_as_an_outline_would(built, site):
    out, _ = built
    soup = BeautifulSoup(page_file(out, site.pages["comb"]).read_text(encoding="utf-8"), "html.parser")
    made = [h.get_text() for h in soup.find_all("h2") if h.get("id") in ("sources", "see-also", "where-next")]
    assert made == ["Sources", "See also"]


# ---- how the evaluation names its devices (the author's rule of 2026-12-24) ------------------
# A device is named by the maker and model its owner gave, never by the short label in its
# recordings' file names, and every such name carries a box with the settings of that capture.

OLD_LABELS = [r"Leitch X50", r"Leitch X75(?!-PQM)", r"X75-A3d", r"\bX75s\b", r"MachHD", r"MachMSc", r"Snell IQ",
              r"\bSnell\b(?! & Wilcox)", r"\bFORA\b", r"DPS-470", r"DataVideo standards converter",
              r"DataVideo(?! SE-900| STC-100)", r"Panasonic(?! ES35V)", r"Hotronic(?! AT61)",
              r"Blackmagic(?! Design)", r"(?<!Blackmagic Design )DeckLink"]
PLAIN = ["h1", "h2", "h3", "h4", "a", "code", "pre", "summary", "caption", "thead", "script", "style"]


def evaluation_pages(site, out):
    for page in site.pages.values():
        if page.status == "published" and page.source and page.source.parent.name == "evaluation":
            yield page, BeautifulSoup(page_file(out, page).read_text(encoding="utf-8"), "html.parser")


def words_of(soup) -> str:
    """A page's article as a reader sees it, without the file names and labels it quotes as code."""
    prose = BeautifulSoup(str(soup.select_one(".prose")), "html.parser")
    for code in prose.find_all(["code", "script", "style"]):
        code.decompose()
    return " ".join(prose.get_text(" ").split())


def test_no_evaluation_page_names_a_device_by_its_old_label(site, built):
    out, _ = built
    pages = list(evaluation_pages(site, out))
    assert len(pages) >= 9
    for page, soup in pages:
        text = words_of(soup)
        for old in OLD_LABELS:
            found = re.search(old, text)
            assert found is None, f"{page.id}: {text[max(0, found.start() - 60):found.end() + 40]!r}"


def test_a_model_is_never_named_without_its_maker(site, built):
    out, _ = built
    ev = evaldata.Evaluation.load(ROOT)
    for page, soup in evaluation_pages(site, out):
        text = words_of(soup)
        for stated in ev.devices["models"].values():
            for found in re.finditer(rf"(?<![\w-]){re.escape(stated['model'])}(?![\w-])", text):
                before = text[:found.start()]
                assert before.endswith(stated["maker"] + " "), f"{page.id}: {text[max(0, found.start() - 50):found.end() + 30]!r}"


def test_every_device_named_in_an_evaluation_page_carries_its_box_of_settings(site, built):
    out, _ = built
    ev = evaldata.Evaluation.load(ROOT)
    boxed = 0
    for page, soup in evaluation_pages(site, out):
        prose = soup.select_one(".prose")
        held = {box["id"] for box in prose.select("div.tips > div")}
        for node in prose.find_all(string=ev._names):
            if node.find_parent(PLAIN) is not None or node.find_parent(class_=["tips", "row"]) is not None:
                continue
            assert node.find_parent(class_="dev") is not None, f"{page.id}: {str(node)[:80]!r} has no box"
        for span in prose.select("span.dev"):
            assert "tip-" + span["data-tip"] in held, f"{page.id}: no box for {span.get_text()!r}"
            assert span["aria-describedby"] == "tip-" + span["data-tip"]
            boxed += 1
        assert len(held) == len(prose.select("div.tips > div")), f"{page.id}: a box is there twice"
    assert boxed > 150


def test_a_page_that_is_not_about_the_evaluation_has_no_such_boxes(site, built):
    out, _ = built
    for page in site.pages.values():
        if page.status == "published" and page.source and page.source.parent.name not in ("evaluation", "tape_comparison"):
            html = page_file(out, page).read_text(encoding="utf-8")
            assert 'class="dev"' not in html and 'class="tips"' not in html, page.id


def test_a_page_of_the_tape_comparison_has_boxes_for_its_own_recordings_only(site, built):
    """A device's box on a Part 1 page gives its settings in Part 1's captures. On a page about a tape the
    same device was set otherwise, recording by recording, so there a box belongs to a recording."""
    out, _ = built
    soup = BeautifulSoup(page_file(out, site.pages["tape-edge"]).read_text(encoding="utf-8"), "html.parser")
    names = soup.select("[data-tip]")
    assert len(names) > 100 and all(name["data-tip"].startswith("rec-") for name in names)
    boxes = {box["id"] for box in soup.select(".tips > div")}
    assert {"tip-" + name["data-tip"] for name in names} <= boxes


# ---- the page that explains the settings ---------------------------------------------------

def settings_sections(site, out):
    ev = evaldata.Evaluation.load(ROOT)
    page = site.pages[ev.devices["settings_page"]]
    soup = BeautifulSoup(page_file(out, page).read_text(encoding="utf-8"), "html.parser")
    sections = {}
    for head in soup.select(".prose h2"):
        body = []
        for el in head.find_next_siblings():
            if el.name == "h2":
                break
            body.append(el)
        sections[head["id"]] = body
    return ev, sections


def shown_marks(ev) -> dict:
    """The marks of the devices the pages show: a device that is left out has no section to explain it."""
    return {label: marks for label, marks in ev.devices["marks"].items() if label not in ev.left_out}


def test_the_settings_page_has_a_section_for_each_device_named_as_its_boxes_link_to_it(site, built):
    from sitegen import render
    ev, sections = settings_sections(site, built[0])
    for label in shown_marks(ev):
        assert render.github_anchor(ev.unit(label), {}) in sections, ev.unit(label)


def test_the_settings_page_has_an_entry_for_every_setting_in_a_file_name(site, built):
    """Each entry opens with the control and its state in bold, as the boxes and tables give them."""
    from sitegen import render
    ev, sections = settings_sections(site, built[0])
    for label, marks in shown_marks(ev).items():
        body = sections[render.github_anchor(ev.unit(label), {})]
        entries = {" ".join(b.get_text(" ").split()) for el in body for b in el.select("li strong")}
        for mark in marks.values():
            assert f"{mark['control']}: {mark['state']}." in entries, f"{ev.unit(label)}: {mark}"


def test_every_entry_on_the_settings_page_cites_a_source_or_says_none_was_found(site, built):
    from sitegen import render
    ev, sections = settings_sections(site, built[0])
    for label in shown_marks(ev):
        for el in sections[render.github_anchor(ev.unit(label), {})]:
            for entry in el.select("li"):
                if entry.find("strong") is None:
                    continue
                words = " ".join(entry.get_text(" ").split())
                assert entry.select_one("sup.cite, .cite-named") is not None or "not found" in words \
                    or "no manual" in words.lower(), f"{ev.unit(label)}: {words[:90]!r}"


def test_the_settings_page_names_every_device_that_has_no_setting_recorded(site, built):
    ev, sections = settings_sections(site, built[0])
    text = " ".join(" ".join(el.get_text(" ").split()) for body in sections.values() for el in body)
    for label in {cap["device"].partition(" (")[0] for cap in ev.captures} - set(ev.devices["marks"]):
        assert ev.unit(label) in text, ev.unit(label)


def test_no_page_counts_the_recordings_as_they_were_before_one_was_left_out(site, built):
    """Counts of captures and devices are looked up ({{how-many ...}}); the few that are typed (a page's
    title, the shelf's line in site.yml) are held to the data here."""
    from sitegen import evaldata
    ev = evaldata.Evaluation.load(ROOT)
    assert ev.set_aside, "nothing is left out now: this test's examples need another look"
    every = len(ev.captures) + len(ev.set_aside)
    labels = {c["device"].partition(" (")[0] for c in ev.captures + ev.set_aside}
    stale = re.compile(rf"\b(?:{evaldata.in_words(every)}|{every})\s+(?:captures|recordings)\b"
                       rf"|\b(?:{evaldata.in_words(len(labels))}|{len(labels)})\s+(?:real\s+)?devices\b", re.I)
    for path in sorted(Path(built[0]).rglob("*.html")):
        text = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").get_text(" ")
        assert not stale.search(text), (path.name, stale.search(text).group(0))
    assert f"{len(ev.captures)} captures" in site.pages["eval-test"].title
    shelf = next(s for s in site.shelves if any(p.id == "eval-test" for p in s.pages))
    assert f"{ev.how_many('devices')} devices" in shelf.intro.lower()


# ---- the style guide's later entries (2026-12-25) ---------------------------------------------------

def explainers(site):
    return next(shelf for shelf in site.shelves if shelf.id == "explainers").pages


def test_pages_that_are_one_subject_share_a_letter_and_the_opening_words_of_their_titles(site):
    """Style guide 6: B1, B2 and B3 are one subject in three steps, and their names say so."""
    labels = [page.label for page in explainers(site)]
    assert labels == ["Part 1", "Part 2", "Part 3", "Appendix A", "Appendix B1", "Appendix B2", "Appendix B3",
                      "Appendix C", "Appendix D"]
    group = [page for page in explainers(site) if page.label.startswith("Appendix B")]
    assert all(page.title.startswith("Color and brightness") for page in group)
    home = " ".join((ROOT / site.pages["home"].source).read_text(encoding="utf-8").split())
    assert "B1 to B3" in home and "in order" in home                  # the list says which pages have an order


def test_a_summary_claims_no_more_than_is_true_and_leans_on_no_word_its_page_introduces(site):
    """Style guide 2 and 3, held to the phrases they were written against."""
    home = (ROOT / site.pages["home"].source).read_text(encoding="utf-8")
    assert "An analog television picture" in home and '"A television picture' not in home
    said = " ".join(page.summary for page in explainers(site))
    for phrase in ("every line comes off", "Why the heads spin", "A box that", "interleaved",
                   "A television tells color", "what the plug is", "the scheme called"):
        assert phrase not in said, phrase
    assert "steady beat" in said                                      # style guide 4: the videos' word is kept
    alone = {page.id: page.summary for page in explainers(site) if page.label.startswith("Appendix")}
    for name in ("color", "broadcast"):                               # each summary is read alone: it says "analog"
        assert "analog" in alone[name], name


def test_the_measurements_are_not_called_part_1_and_part_2(site, built):
    """The explainers are Parts 1 to 3, so the measurements go by what they use: a test chart, or real tapes
    (the owner, 2026-12-25; style guide 7)."""
    for shelf in site.shelves:
        if shelf.id not in ("evaluation", "real-tapes"):
            continue
        assert not re.search(r"\bpart [12]\b", shelf.title + shelf.intro, re.I)
        for page in shelf.pages:
            assert not page.label and not re.search(r"\bpart [12]\b", page.title + page.summary, re.I), page.id
            soup = BeautifulSoup(page_file(built[0], page).read_text(encoding="utf-8"), "html.parser")
            for link in soup.select('main a[href*="explainers/"], nav, .onward'):
                link.decompose()                                      # a link to an explainer may say its number
            assert not re.search(r"\bpart [12]\b", soup.select_one("main").get_text(" "), re.I), page.id


def test_the_overview_lists_both_kinds_of_page_in_one_way(site, built):
    """It had a bulleted list for one and the site's list of pages for the other (the owner, 2026-12-25)."""
    soup = BeautifulSoup(page_file(built[0], site.pages["eval"]).read_text(encoding="utf-8"), "html.parser")
    lists = soup.select("main .shelf-list")
    assert len(lists) == 2
    linked = [a["href"].rpartition("/")[2] for one in lists for a in one.select(".shelf-title a")]
    wanted = [page.url.rpartition("/")[2] for shelf in site.shelves if shelf.id in ("evaluation", "real-tapes")
              for page in shelf.pages if page.id != "eval" and page.status == "published"]
    assert linked == wanted
    assert [one.find_previous("h2").get_text(" ", strip=True) for one in lists] == [
        "Measurements on a test chart", "Comparisons on real tapes"]
    assert not soup.select("main .planned")


def test_the_home_page_lists_the_overview_above_the_two_groups_it_introduces(site, built):
    soup = BeautifulSoup(page_file(built[0], site.pages["home"]).read_text(encoding="utf-8"), "html.parser")
    over = {a.get_text(" ", strip=True): a.find_previous(["h2", "h3"]).get_text(" ", strip=True)
            for a in soup.select("main .shelf-title a")}
    groups = {"evaluation": "Measurements on a test chart", "real-tapes": "Comparisons on real tapes"}
    for shelf in site.shelves:
        for page in shelf.pages if shelf.id in groups else ():
            assert over[page.title] == (shelf.title if page.id == "eval" else groups[shelf.id]), page.id


def test_the_measurement_pages_say_what_is_known(site):
    """Style guide 9: no sentence whose only news is a gap. These are the phrases that were taken out."""
    gap = re.compile(r"(?:is|are|was|were) not (?:known|recorded)|(?:is|are) unknown|cannot be told|cannot say|"
                     r"(?:recordings|measurements|count|manual|list) (?:do|does) not (?:say|show) (?:how|what|which|where|why|whether)|"
                     r"(?:leaves|is) unexplained|the (?:measurements|recordings|count) (?:do|does) not say", re.I)
    pages = [page for shelf in site.shelves if shelf.id in ("evaluation", "real-tapes") for page in shelf.pages]
    assert len(pages) == 15
    for page in pages:
        text = " ".join((ROOT / page.source).read_text(encoding="utf-8").split())
        assert not gap.search(text), (page.id, text[max(0, gap.search(text).start() - 80):gap.search(text).end() + 40])


def test_titles_carry_the_abbreviation_people_search_for(site):
    """Style guide 6."""
    assert site.pages["tbc"].title == "The time base corrector (TBC)"
    assert site.pages["tbc-kinds"].title == "Kinds of time base corrector (TBC)"


def test_the_measurements_have_one_name_and_their_first_page_is_the_overview(site, built):
    """Style guide 7: no two headings with the same words, one over the other."""
    shelf = next(s for s in site.shelves if s.id == "evaluation")
    assert shelf.title == "Measuring VCRs, TBCs and video processors"
    assert shelf.pages[0].id == "eval" and shelf.pages[0].title == "Overview of the measurements"
    assert "planned" not in shelf.pages[0].summary                    # Part 2 is written
    home = BeautifulSoup(page_file(built[0], site.pages["home"]).read_text(encoding="utf-8"), "html.parser")
    heads = [h.get_text(" ", strip=True) for h in home.select("h2")]
    titles = [a.get_text(" ", strip=True) for a in home.select(".shelf-title a")]
    assert shelf.title in heads and not set(heads) & set(titles)
    section = next(a for a in home.select("nav.site-nav a") if a.get_text(strip=True) == "Measurements")
    assert home.find(id=section["href"].partition("#")[2]) is not None            # the menu's link lands on the section


def test_a_video_shows_the_title_and_the_label_its_page_has(site):
    """A page's title is its video's too, so a change to one is a change to both."""
    import importlib
    for page in explainers(site):
        script = importlib.import_module(Path(page.video["file"]).stem)
        assert script.VIDEO_TITLE == page.title, page.id
        assert script.VIDEO_SUBTITLE == f"{site.title} \u00b7 {page.label}", page.id
