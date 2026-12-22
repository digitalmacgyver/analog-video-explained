# The reference index

The reference documents for this project (standards, measurement handbooks,
videotape and time-base-corrector manuals) live outside the repo in
`/wintmp/analog_video/docs/`. Next to them is an index, built once so that
nobody has to re-read a long PDF to find one timing chart:

```
/wintmp/analog_video/docs/_index/
  INDEX.md                 start here: documents table and topic table
  README.md                how the index was built and how far to trust it
  facts/ntsc_facts.md      the short, hand-verified list of NTSC numbers we use
  facts/ntsc_facts.json    the same, machine-readable
  facts/all_facts.json     every fact recorded from every document
  topics/<topic>.md        per topic: figures and facts, grouped by document
  docs/<slug>/             one folder per document:
      summary.md             what it is, outline by page, key facts, cautions
      facts*.json            checkable facts with page, quote and confidence
      figures/               cropped figures (PNG) with a JSON sidecar each
      pages/p###.txt         text of each page
      page_images/p###.jpg   each page at 110 dpi
```

As built on 2026-12-21: 19 documents, 1,366 pages, 1,081 facts, 230 figures.

Topics: `cvbs_line`, `vertical_interval`, `crt_scanning`, `color_basics`,
`helical_scan`, `timebase_errors`, `tbc`, `dropouts`, `measurement`.

## Using it

- For an NTSC number, read `facts/ntsc_facts.md`. Those values are mirrored in
  `viz/avlib/ntsc.py` with citations.
- For anything else, open `INDEX.md`, pick the topic, and follow it to the
  document summary and page.
- To search every page of every document:
  `grep -ril "head switch" /wintmp/analog_video/docs/_index/docs/*/pages/`

## Rebuilding or extending it

```bash
python3 tools/docs_index/extract_pages.py     # per-page text + images (skips finished documents)
# have an agent index each new document, following tools/docs_index/AGENT_BRIEF.md
python3 tools/docs_index/build_index.py       # regenerate INDEX.md, topics/, all_facts.json
```

To add a document, add it to `DOCUMENTS` in `extract_pages.py` first.
`crop_figure.py` cuts a figure out of a page and records its caption.

## How far to trust it

The summaries and facts were written by AI reading agents and spot-checked.
Each fact carries a confidence field; treat `medium` and `low` as "look at the
page image before relying on this". `facts/ntsc_facts.md` is the exception: it
was checked by hand against SMPTE 170M.
