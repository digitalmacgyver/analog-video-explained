# Brief: index one reference document

You are building one entry in a **durable reference index**. The goal is that
nobody ever has to re-read this PDF to find a timing chart, a number, or a good
explanation: your summary, facts and cropped figures must be enough to answer
the question or point to the exact page.

## The project this serves

A series of explainer videos (3Blue1Brown style) for people with **no**
electronics or signal background, building up to "what a time-base corrector
(TBC) does to a messy videotape signal". The episodes, and so the topics we
care about, are:

| Tag | What we need to know |
|---|---|
| `cvbs_line` | Anatomy of one horizontal line of NTSC composite video: sync tip, front/back porch, breezeway, colorburst, active picture; durations and tolerances; voltage/IRE levels; setup |
| `vertical_interval` | Fields and frames, interlace, line numbering, half lines, equalizing pulses, serrated vertical sync, which field is which, what is blanked |
| `crt_scanning` | How a CRT/raster scans: beam, deflection sawtooths, retrace/flyback, blanking, how sync drives it, phosphor persistence, flicker |
| `color_basics` | High level only: subcarrier, burst as a phase reference, why timing stability matters for colour |
| `helical_scan` | Tape transport, rotating drum and heads, slanted tracks, track geometry, control track, head switching, tracking, tape formats |
| `timebase_errors` | Why playback timing wobbles: tape stretch, tension/skew, drum and capstan speed variation, jitter, head-switch transients; sizes, signatures, visible symptoms |
| `tbc` | How a TBC works: sampling off-tape video with a clock locked to the off-tape sync/burst, storing lines/fields in memory, reading out with a stable reference clock, correction window, velocity errors, sync/burst regeneration, genlock |
| `dropouts` | Causes, appearance, and compensation of tape dropouts |
| `measurement` | How these signals are displayed and measured (waveform monitor, vectorscope), display conventions |

NTSC 525/59.94 is our system. If the document is about PAL or another format,
index it anyway but **label every PAL-only number as PAL**.

## What you are given

Your assignment names one or more document slugs (and perhaps a page range).
For each slug, already prepared under `/wintmp/analog_video/docs/_index/docs/<slug>/`:

- `manifest.json`: source filename, page count, characters per page, which
  pages were OCR'd, and figure/table captions detected per page.
- `pages/p###.txt`: the text of each page.
- `page_images/p###.jpg`: each page rendered at 110 dpi.

Page numbers everywhere are **PDF page numbers, 1-based**, matching the file
names. Where the printed page number differs, note both once in the outline.

## How to work

1. Read `manifest.json`, then read the page text in order, in batches. After
   each batch of roughly 15 pages, append what you learned to
   `notes.md` in the document's folder (`notes_pp<range>.md` if you were given a
   page range), so nothing is lost if your context is trimmed.
2. Look at a page image whenever the text mentions a figure, table, waveform,
   timing diagram or mechanical drawing relevant to the topics above, or when
   the text is garbled. Do not view pages that are plainly text-only. Diagrams
   carry much of the value in these documents; do not skip them.
3. For every figure worth having, crop it with the helper, **run from the
   project root** (the folder that holds `CLAUDE.md`):

   ```
   ./venv/bin/python tools/docs_index/crop_figure.py SLUG PAGE X0 Y0 X1 Y1 NAME \
       --caption "the figure's own caption" \
       --shows "one sentence: what a reader learns from it" \
       --topics tag1,tag2
   ```
   Coordinates are fractions of the page from the top-left (0 0 1 1 = whole
   page). Include the caption and a small margin. Then **open the PNG it
   prints and check it**: nothing clipped, right figure. Re-run to fix. A
   full-page crop is fine when a page is one big chart.
   Aim for the figures a future author would actually want: timing charts,
   waveform anatomy, scanning and tape-path diagrams, block diagrams,
   illustrative photos of faults. Skip decorative images, parts lists and
   detailed schematics.
4. Write the output files below.

## Output files (in `/wintmp/analog_video/docs/_index/docs/<slug>/`)

If you were given a page range, append `_pp<first>-<last>` to each file stem
(`summary_pp001-080.md`, `facts_pp001-080.json`) and cover only your range.

### `summary.md`

```markdown
# <Document title>

- **Source file:** <filename>  (<N> pages)
- **Author / publisher / date:** ...
- **Kind:** standard | vendor manual | textbook | application note | paper | ...
- **Authority:** how far to trust it and for what (one or two sentences)
- **Text quality:** clean | OCR with noise (say where) | image-only

## Why it matters for this project
3-6 bullets, each tagged with a topic tag, saying what this document is the
best source for.

## Outline
| Pages | Section | What is there |
(one row per section or coherent run of pages; every page is covered by a row)

## Key facts
Grouped under topic-tag headings. One bullet per fact, each ending with its
page reference like (p.12). Give numbers with units and tolerances exactly as
printed.

## Key figures and tables
| Page | Caption | What it shows | Crop file |

## Explanations worth borrowing
Plain-language explanations, analogies or framings that would help a
newcomer, each with a page reference. Paraphrase; keep any quote under 25 words.

## Cautions
PAL-vs-NTSC differences, things that are outdated or product-specific, OCR
doubts, contradictions with other sources you happen to know.
```

### `facts.json`

A JSON array. One object per checkable fact, numbers above all:

```json
[
  {"topic": "cvbs_line", "fact": "Horizontal sync pulse width", "value": "4.7", "unit": "µs",
   "tolerance": "±0.1", "system": "NTSC", "page": 9,
   "quote": "Horizontal sync ... 4.7 ± 0.1 µs", "confidence": "high"}
]
```

`system` is `NTSC`, `PAL` or `both`. `quote` is a short verbatim snippet (under
25 words) that lets someone confirm the fact on the page. `confidence` is
`high` when you read it cleanly from text or image, `medium` when OCR was
doubtful and you confirmed from the page image, `low` when you could not
confirm.

## Rules

- **Never guess.** If a number is unclear in the text, read the page image. If
  it is still unclear, record it with `confidence: "low"` and say so in Cautions.
- Every fact and figure carries a page number.
- Write only inside your assigned document folder(s). Never modify or move the
  original PDFs. Do not browse the web; index what the document says.
- Do not open any other project folders.
- When done, validate each `facts*.json` parses
  (`./venv/bin/python -c "import json,sys; json.load(open(sys.argv[1]))" FILE`).

## Your final report (to the coordinator, under 200 words)

Per document: pages covered, number of facts and figures recorded, the five
most useful things found for the topics above (with pages), and anything you
were unsure of.
