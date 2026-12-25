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
As of 2026-12-22, with five collections of web sources added: 24 entries,
1,244 facts.
As of 2026-12-24, with the makers' description of the Snell & Wilcox test
chart added for the website: 25 entries, 1,370 pages, 1,305 facts, 247
figures.
As of 2026-12-24, later the same day, with the makers' manuals found for the
devices in the evaluation and three DPS operator's manuals that the author
added (`dps_470_manual`, `dps_295_manual`, `dps_575_manual`): 31 entries,
1,769 pages, 1,994 facts, 279 figures.
As of 2026-12-24, with the operating instructions of the four playback
decks of the comparison on a commercial tape (`vcr_manuals_jvc_mitsubishi`,
`vcr_manuals_panasonic`; both keep their saved files in
`web_sources/vcr_manuals/`, which each manifest names as `files_under`):
33 entries, 1,769 pages, 2,142 facts, 279 figures. `INDEX.md` carries the
current totals.

Topics: `cvbs_line`, `vertical_interval`, `crt_scanning`, `color_basics`,
`helical_scan`, `timebase_errors`, `tbc`, `dropouts`, `measurement`,
`rf_broadcast`, `yc_separation`, `color_under`.

## Web sources

Where the papers do not cover something (how software decoders correct a
capture, the broadcast rules, a plug's pins), it is researched from primary
sources on the web and filed the same way:

```
/wintmp/analog_video/docs/web_sources/<slug>/   the pages as read, one plain file each
/wintmp/analog_video/docs/_index/docs/<slug>/
      manifest.json          every saved file with its URL and license
      summary.md             what the sources are, what they say, what may and may not be said from them
      facts.json             checkable facts: statement, quote, the saved file it was read in, confidence
```

So far: `decode_projects` (vhs-decode and ld-decode: software time base
correction, dropouts, comb filters) and `web_rf_broadcast` (the U.S.
broadcast rules, a recorder's manual, a patent). Cite these by slug and saved
file name. `build_index.py` lists them in `INDEX.md` beside the papers.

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
