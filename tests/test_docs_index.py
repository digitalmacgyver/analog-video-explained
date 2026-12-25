"""The reference index's table of contents is built from every entry, papers and web sources alike."""

import importlib.util
import json
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "docs_index" / "build_index.py"


@pytest.fixture(scope="module")
def build_index():
    spec = importlib.util.spec_from_file_location("build_index", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def entry(index: Path, slug: str, manifest: dict, summary: str, facts: list) -> None:
    folder = index / "docs" / slug
    folder.mkdir(parents=True)
    (folder / "manifest.json").write_text(json.dumps(dict(manifest, slug=slug)))
    (folder / "summary.md").write_text(summary)
    (folder / "facts.json").write_text(json.dumps(facts))


@pytest.fixture
def index(tmp_path):
    entry(tmp_path, "a_standard", {"kind": "pdf", "source": "A Standard.pdf", "aliases": [], "pages": 21},
          "# A standard\n\n- **Kind:** standard\n",
          [{"topic": "cvbs_line", "fact": "Lines in a frame", "value": 525, "unit": "lines", "system": "NTSC",
            "page": 3, "quote": "525 lines", "confidence": "high"}])
    entry(tmp_path, "web_on_the_air",
          {"title": "Broadcasting", "kind": "web sources", "retrieved": "2026-12-22",
           "sources": [{"file": "01_rules.md", "url": "https://example.org/rules", "license": "public domain"},
                       {"file": "02_manual.md", "url": "https://example.org/manual", "license": "quoted briefly"}]},
          "# Broadcasting the signal\n\n- **Kind:** web sources (regulations).\n",
          [{"id": "web_on_the_air-001", "topic": "rf_broadcast", "statement": "A channel is 6 MHz wide.",
            "value": 6, "unit": "MHz", "system": "NTSC", "source_file": "01_rules.md",
            "url": "https://example.org/rules", "quote": "shall be 6 MHz", "confidence": "high"},
           {"id": "web_on_the_air-002", "topic": "yc_separation", "statement": "A comb filter compares lines.",
            "value": None, "unit": None, "system": "NTSC", "source_file": "02_manual.md",
            "url": "https://example.org/manual", "quote": "compares lines", "confidence": "high"}])
    return tmp_path


def test_a_web_entry_gets_a_row_beside_the_papers(build_index, index, capsys):
    assert build_index.main(["--index", str(index)]) == 0
    text = (index / "INDEX.md").read_text()
    rows = {line.split("|")[1].strip(): line for line in text.splitlines() if line.startswith("| [`")}
    assert set(rows) >= {"[`a_standard`](docs/a_standard/summary.md)", "[`web_on_the_air`](docs/web_on_the_air/summary.md)"}
    web = rows["[`web_on_the_air`](docs/web_on_the_air/summary.md)"]
    assert "Broadcasting the signal" in web and "web_sources/web_on_the_air/" in web and "2 files" in web
    assert "| 21 |" in rows["[`a_standard`](docs/a_standard/summary.md)"]
    assert "2 documents" in text and "21 pages" in text and "1 of them web sources" in text
    assert "2 documents" in capsys.readouterr().out


def test_a_web_fact_is_listed_under_its_topic_with_the_file_it_was_read_in(build_index, index):
    build_index.main(["--index", str(index)])
    on_air = (index / "topics" / "rf_broadcast.md").read_text()
    assert "A channel is 6 MHz wide." in on_air and "**6 MHz**" in on_air and "(01_rules.md)" in on_air
    assert "(p.None)" not in on_air
    apart = (index / "topics" / "yc_separation.md").read_text()
    assert "A comb filter compares lines." in apart and "(02_manual.md)" in apart and "**None**" not in apart
    paper = (index / "topics" / "cvbs_line.md").read_text()
    assert "Lines in a frame: **525 lines**" in paper and "(p.3)" in paper
    facts = json.loads((index / "facts" / "all_facts.json").read_text())
    assert {fact["slug"] for fact in facts} == {"a_standard", "web_on_the_air"} and len(facts) == 3
    table = (index / "INDEX.md").read_text()
    assert "[`rf_broadcast`](topics/rf_broadcast.md)" in table and "[`yc_separation`](topics/yc_separation.md)" in table
    assert "[`color_under`](topics/color_under.md)" in table


def test_how_the_index_is_organised_says_where_web_sources_are_kept(build_index, index):
    build_index.main(["--index", str(index)])
    assert "web_sources/<slug>/" in (index / "README.md").read_text()
    assert "web_sources/<slug>/" in (index / "INDEX.md").read_text()


def test_a_web_entry_whose_files_are_kept_under_another_folder_is_listed_with_that_folder(build_index, index):
    """Two entries may share one folder of saved files (two makers' manuals fetched together): the
    manifest then says where (`files_under`), and the table of contents must not point at a folder
    that does not exist."""
    entry(index, "decks_one_maker",
          {"title": "One maker's decks", "kind": "web sources", "retrieved": "2026-12-24",
           "files_under": "web_sources/decks/",
           "sources": [{"file": "a/manual.pdf", "url": "https://example.org/a", "license": "quoted briefly"}]},
          "# One maker's decks\n\n- **Kind:** web sources (manuals).\n",
          [{"id": "decks_one_maker-001", "topic": "vcr_playback", "statement": "The switch is normally off.",
            "value": None, "unit": None, "system": "NTSC", "source_file": "a/manual.pdf",
            "url": "https://example.org/a", "quote": "must be set to OFF", "confidence": "high"}])
    assert build_index.main(["--index", str(index)]) == 0
    rows = (index / "INDEX.md").read_text().splitlines()
    row = next(line for line in rows if line.startswith("| [`decks_one_maker`]"))
    assert "web_sources/decks/" in row and "web_sources/decks_one_maker/" not in row
    other = next(line for line in rows if line.startswith("| [`web_on_the_air`]"))
    assert "web_sources/web_on_the_air/" in other
