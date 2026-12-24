# Writing for the site

The rules for every article on "Analog video from the ground up". The
pattern to copy is `blogs/comb_filters/article.md` (an explainer) and
`blogs/evaluation/composite_decoding.md` (an evaluation page). The plan
behind it all is `site/master_plan.md`.

## Who is reading

Someone who watched the video and wants to know more. The video assumes no
electronics and no signal theory. The article may assume a little more
patience: it can name the engineers' words, give the real numbers with
units, and show one formula or diagram where that explains something. It
still explains every term the first time it is used, in plain words, and it
never needs a term it has not explained.

An article is about one idea. If a paragraph is about a different idea,
link to the page that owns it.

## The parts of an explainer page

In this order. The build adds the video player, the buttons for each act,
the list of sources and "Where next"; do not write those.

1. `# Title` exactly as in `site/site.yml`, then the series line in italics
   (kept for readers on GitHub; the site drops it).
2. An opening of two or three short paragraphs: what was left open by the
   page before, what this page settles, what the reader will know at the
   end. Refer to "the video at the top of this page", not to a file name.
3. The walk-through, one `##` section for each act of the video, with its
   stills. This is the existing text. Change it only to add citations, to
   fix something wrong, or to replace a reference to a file by words.
4. `## Going deeper`: the layer the video leaves out. Three to six short
   `###` subsections, each answering one question a curious reader would
   ask next ("What are the real frequencies?", "Why is it called a comb?",
   "What does this cost?"). Real names, real numbers with units, a formula
   in plain text if it is one line. Every sentence that states a fact about
   the real world carries a citation.
5. `## What the engineers call it`: the table of plain word against
   engineers' word (existing).
6. `## What we simplified` (existing).
7. `## The real numbers, and where they come from`: the table, with its
   Source column written as citations.
8. `## Make it yourself` (existing).

## Citations

Write `[@key p.8]`, or `[@key pp.36-40]`, or several at once
`[@watkinson p.38; @sw-decoder p.5]`. For a web page with no page numbers,
`[@ti-tvp5160]`. The keys are in `site/sources/*.yml`. An unknown key stops
the build.

- **Every number and every claim about real equipment or the real signal
  has one.** Facts come from the reference index
  (`/wintmp/analog_video/docs/_index/`; open `INDEX.md` first, then
  `facts/ntsc_facts.md`, then the document's `facts*.json` and `summary.md`).
  If the index does not have it, read the page (`pages/pNNN.txt` or the
  page image) and cite that page. If the library does not have it at all,
  leave the claim out. Nothing comes from memory.
- Page numbers are the PDF's (counted from the first page of the file), as
  the index gives them.
- Put the citation after the sentence's full stop, or after the clause it
  supports. In a table, put it in the Source column; there it is written out
  by name.
- A quotation is short (under 25 words), exact, and in quotation marks.
- What the toy does needs no citation. Say that it is the toy.
- If two sources disagree, say so and cite both.

Do not write a web address for a source into an article. Links to sources
come from the register, where each has been checked.

## Links between pages

- To another article, link its Markdown file:
  `[part 2](../helical_scan_timing/article.md)`. The build turns it into
  the page's address.
- To a page by its id in `site/site.yml`, when it may not exist yet:
  `{{page eval-composite}}` or `{{page eval-composite "the measurements"}}`.
  Until the page is written this shows as plain text marked "planned".
- Never write "click here", and never a bare address.

## Pictures

`![What the picture shows, in a sentence](media/stills/...png)`. The words
in brackets are read aloud by screen readers and shown as the caption, so
they describe what is in the picture and what to notice. A picture without
them stops the build.

## Measured figures (evaluation pages)

Never type a measured figure. Look it up:
`{{m snell-iq/composite cc_still}}` gives the figure as the report prints
it. The forms are listed at the top of `tools/sitegen/evaldata.py`. Typed
figures in an evaluation page fail a test, apart from the few constants in
`site/data/sw2_2026-12-20/devices.yml` (4.2 MHz, 13.5 MHz and the like).

Keep three things apart in every sentence: what was **measured**, what the
report **inferred** from it (which kind of decoder a device has), and what
is **not known**. Do not turn the ranking into advice on what to buy. Use
the device names as given; add no model numbers.

## Words

- American spelling: color, gray, labeled, synchronizing.
- The videos' plain words come first, with the engineers' word introduced
  once in bold: "the ripple (engineers call it the **color subcarrier**)".
  After that either may be used.
- Short sentences. Active verbs. No "simply", "just", "obviously".
- Sentence-case headings. No all-capitals labels. No arrows in link text.
- No dashes used as punctuation in running text: use a comma, a colon or
  two sentences.
- Units: MHz, kHz, Hz, µs, ns, IRE, dB, with a space before the unit.
  "TV lines" in full the first time.
- Say "the toy" for the animation's small television, and "a real
  television" for the real one. Never let a toy number be read as a real one.

## Checking a page

```bash
./venv/bin/python tools/build_site.py --no-media --check    # builds, then checks every link, anchor and picture
./venv/bin/python -m pytest tests/test_site_render.py tests/test_site_build.py tests/test_site_pages.py
```

Then open the page from `/wintmp/analog_video/blog/site/` and read it.
