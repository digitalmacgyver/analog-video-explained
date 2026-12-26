# Analog video explainers: project guide for agents

## What this is

A series of 3Blue1Brown-style Manim animations, with blog articles and narration
scripts, that take a complete newcomer from "what is a video signal" to "what a
time-base corrector (TBC) does to a messy videotape signal". The full brief is
`INITIAL_VIZ_PROMPT.txt`; the layout sketch for episode 1 is
`animation_sketch.jpeg`.

Three chapters: 1, how a television draws a picture (`viz/crt_illustration.py`,
done); 2, why videotape playback wobbles (`viz/helical_scan.py`, done); 3, the
time base corrector (`viz/time_base_corrector.py`, done). Six appendices go
further (kinds of corrector, color, comb filters, S-Video, broadcasting,
color-under); the author's request for them is
`viz/series_prompt_2026-12-22.txt`. A (`viz/tbc_kinds.py`), B1
(`viz/ntsc_color.py`), B2 (`viz/comb_filters.py`), B3 (`viz/s_video.py`), C
(`viz/rf_broadcast.py`) and D (`viz/color_under.py`): all are done. The
README's index lists every video with its article, script and plan.

**The appendices were relettered on 2026-12-25** (the author's request): B,
C, D, E and F became B1, B2, B3, C and D, because the three about color are
one subject in three steps. The old letters C and D now name other videos.
The live code, tests, pages and videos use the new letters. The prompts and
each `viz/<name>_project_plan.md` are records and keep the letters they
were written with; each plan says so at its top.

The articles are also a website (`site/`, built by `tools/build_site.py`):
the nine explainers, an evaluation of real video processors on a perfect
test chart, comparisons of recordings of real tapes (one
scene of a home tape through many decks and processors, and one scene of a
commercial tape on four decks and through a set of processors; the home
tape is the series' "wild" source, by its owner's word of 2026-12-24), a
glossary, the NTSC numbers and the sources. Its plan and status are `site/master_plan.md`;
the author's request for it is `site/prompt_2026-12-24.txt`.

**The audience rule governs everything.** Viewers have no signal theory, no
electronics, no communications background. Explain big ideas visually, at the
level of a PBS programme on how a dam makes electricity. Never add detail an
engineer would want but a newcomer does not need.

## Where things live

| What | Where |
|---|---|
| Code, plans, articles, this file | this repo |
| Rendered videos, stills, QA sheets | `/wintmp/analog_video/blog/<topic>/` |
| Reference PDFs (read-only originals) | `/wintmp/analog_video/docs/` |
| Reference index (open `INDEX.md` first) | `/wintmp/analog_video/docs/_index/` |
| The built website | `/wintmp/analog_video/blog/site/` |
| The evaluation's pictures (crops of each capture) | `/wintmp/analog_video/blog/evaluation/` |
| The tape comparisons' clips and freeze frames | `/wintmp/analog_video/blog/tape_comparison/` (`edge/` the home tape, `whole/` the commercial tape) |
| The copies for YouTube: each video with its end card, its title and description | `/wintmp/analog_video/blog/youtube/<video>/` |
| Every capture and viewing copy of the test chart, the home tape and the commercial tape (read-only; the owner's) | `/wintmp/analog_video/sources/` (`orig/`, `trimmed/`, `view/`; how they are named: `NAMING.md` there) |
| Where each of those files was before 2026-12-25, and under what name | `/wintmp/analog_video/sources/source-history.csv` |
| The owner's reports (read-only): the clipping tables of the two tapes, on the test chart | `/wintmp/analog_video/blog/tape_comparison/clipping_clip04.csv`, `clipping_twister.csv`; `/wintmp/analog_video/tp_compare/` (`sw2_report_2026-12-20/report-02.html` for the captures the site compares, `sw2_report_all/` with a table of all 66, for the page on single settings) |
| What other agents were told and asked for (all of it delivered 2026-12-25): the new names, a clipping table for each tape, one report on the chart | `/wintmp/analog_video/sources/VIDEO_NAME_UPDATES.md`, `CLIPPING_DATA_NEEDED.md`, `TEST_PATTERN_DATA_NEEDED.md` |
| Manim working cache | `./media/` (gitignored, safe to delete) |

Repo layout:

```
viz/<name>.py                  one animation: Scene classes + CLI (--help = header)
viz/<name>_prompt.txt          the recorded prompt for it
viz/<name>_project_plan.md     its design and build plan
viz/avlib/                     shared library: signal model, style, panels, QA
tests/                         pytest: model invariants, alignment, layout lint
tools/docs_index/              scripts and agent brief that build the reference index
blogs/<topic>/article.md       blog post;  script.md = narration script (written by build_script.py there)
blogs/evaluation/, blogs/reference/   the website's other pages
blogs/tape_comparison/         the comparisons of recordings of real tapes
site/                          the website: site.yml (pages, order, what is open), sources/, templates/, static/, data/
tools/sitegen/                 the website's build; tools/build_site.py, serve_site.py, check_links.py, publish_site.py run it
viz/end_card.py                the card at the end of each video (its panels: avlib/endcard.py, on the grid in avlib/endcard_layout.py)
tools/youtube_meta.py          each video's YouTube title, description, chapters and end screen notes (tools/sitegen/youtube.py)
tools/source_names.py          the naming standard of the files under sources/: its words, a reader and a check (tests/test_source_names.py)
tools/tape_media.py            makes a tape comparison's clips and freeze frames from its matrix site/data/tape_<name>/recordings.yml (--tape NAME)
docs/reference_index.md        how the reference index is organised and rebuilt
```

## Rules

1. **Clean room.** Do not open `../claude`, `../codex`, `../fable` or
   `/wintmp/analog_video/blog_old`. This attempt is independent of them.
2. **Numbers come from the reference index**, cited to document and page. Start
   at `_index/INDEX.md` and `_index/facts/ntsc_facts.md`. Do not re-read a PDF
   for something the index already answers; if the index lacks it, add it.
3. **One clock.** Every animated panel is a pure function of one model clock.
   Panels that share an axis share one mapping object. Nothing is positioned by eye.
4. **Legibility.** Noto Sans only. No text with a cap height under 24 px at
   1080p (Manim `font_size` 18 or more). Labels never ride on moving marks.
5. **A render is not done until it has been looked at.** Run the layout lint,
   pull stills, read them at full and half size. Tests passing is not enough.
   Run `tools/qa/stalls.py` and `tools/qa/flashes.py` on the finished file.
6. Commit at milestones. **Push only when the author says so** (the remote
   is `origin`, the GitHub repo `digitalmacgyver/analog-video-explained`;
   sources on `main`, the built site on `gh-pages`). The first push was
   2026-12-24.

## Commands

Always run from the repo root with the venv's interpreter.

```bash
./venv/bin/python -m pytest                         # model, layout and command-line tests (about 25 minutes; pytest.ini already passes -q, and a second -q hides the pass count)
./venv/bin/python viz/crt_illustration.py --help    # usage for episode 1
./venv/bin/python viz/crt_illustration.py --act 3 --stills-only --quality medium --out /wintmp/analog_video/blog/simple_cvbs_signals/drafts
                                                    # one act's beat stills in seconds: the fast way to check layout
./venv/bin/python viz/crt_illustration.py --quality draft --out /wintmp/analog_video/blog/simple_cvbs_signals/drafts
                                                    # whole video, 480p15, about a minute
./venv/bin/python viz/crt_illustration.py --jobs 3  # final 1080p60 to the share, about 9 minutes
./venv/bin/python viz/helical_scan.py --help        # chapter 2: the same options, plus --drum --tape --stretch --wobble
./venv/bin/python viz/helical_scan.py --act 5 --stills-only --quality medium --out /wintmp/analog_video/blog/helical_scan_timing/drafts
./venv/bin/python viz/helical_scan.py --jobs 3      # final 1080p60 to the share, about 12 minutes
./venv/bin/python viz/time_base_corrector.py --help # chapter 3: the same options, plus --store --bigger --slip --wobble
./venv/bin/python viz/time_base_corrector.py --act 3 --stills-only --quality medium --out /wintmp/analog_video/blog/time_base_correction/drafts
./venv/bin/python viz/time_base_corrector.py --jobs 3   # final 1080p60 to the share
./venv/bin/python viz/tbc_kinds.py --help           # appendix A: the same options, plus --store --drift --wobble
./venv/bin/python viz/tbc_kinds.py --jobs 2         # final 1080p60 to the share, about 15 minutes
./venv/bin/python viz/ntsc_color.py --help          # appendix B1: the same options, plus --ripples --slip
./venv/bin/python viz/ntsc_color.py --jobs 2        # final 1080p60 to the share, about 14 minutes
./venv/bin/python viz/comb_filters.py --help        # appendix B2: the same options, plus --ripples --step --frames
./venv/bin/python viz/comb_filters.py --jobs 2      # final 1080p60 to the share, about 25 minutes
./venv/bin/python viz/s_video.py --help             # appendix B3: the same options, plus --ripples --picture
./venv/bin/python viz/s_video.py --jobs 2           # final 1080p60 to the share, about 16 minutes
./venv/bin/python viz/rf_broadcast.py --help        # appendix C: the same options, plus --cycles --swing
./venv/bin/python viz/rf_broadcast.py --jobs 2      # final 1080p60 to the share, about 10 minutes
./venv/bin/python viz/color_under.py --help         # appendix D: the same options, plus --cycles --swing --weak
./venv/bin/python viz/color_under.py --jobs 2       # final 1080p60 to the share, about 11 minutes
./venv/bin/python viz/end_card.py --video comb --stills-only --quality medium --out /wintmp/analog_video/blog/youtube/drafts
                                                    # one video's end card as a still (--video takes a page's id in site.yml)
./venv/bin/python viz/end_card.py --jobs 3          # every end card at 1080p60, each joined to its video -> /wintmp/analog_video/blog/youtube/<video>/ (about 2 minutes)
./venv/bin/python tools/youtube_meta.py             # each video's title.txt, description.txt and end_screen.txt beside its card (--print VIDEO shows one)
./venv/bin/python blogs/helical_scan_timing/build_script.py   # rebuild a chapter's script.md after any render that changes timing
./venv/bin/python tools/qa/stalls.py VIDEO.mp4 BEATS.json   # list every stretch of a finished 60 fps video in which nothing moves
./venv/bin/python tools/qa/flashes.py VIDEO.mp4 [...]       # list every stretch that flashes more than three times a second (must be none)
./venv/bin/python -m pytest tests/test_site_*.py    # the website's tests alone (seconds)
./venv/bin/python tools/build_site.py --check       # build the website to /wintmp/analog_video/blog/site and check it (--no-media skips the videos)
./venv/bin/python tools/build_site.py --todo        # what is still open on the site; builds nothing
./venv/bin/python tools/serve_site.py               # preview at http://127.0.0.1:8765/ (serves parts of files, so videos can be jumped about in)
./venv/bin/python tools/check_links.py              # fetch every outside link once -> site/link_check.json
./venv/bin/python tools/publish_site.py             # the built folder as one commit on gh-pages; never pushes (then, on the author's word: git push --force origin gh-pages)
./venv/bin/python tools/tape_media.py --list        # the tape comparison: every recording, whether it is used, and how its file name is read
./venv/bin/python tools/tape_media.py               # make the clip and freeze frame of each used recording that has none (about 10 minutes for all; --force, --only ID, --scan, --clipping)
./venv/bin/python tools/tape_media.py --tape twister   # the same for the commercial tape (whole pictures; about 10 minutes for all; --list, --scan, --only ID and --force work on it too)
./venv/bin/python tools/tape_media.py --tape twister --clipping   # copy the clipping and levels out of the owner's reports on the original captures (seconds)
./venv/bin/python tools/source_names.py             # check that every file under sources/ follows the naming standard (--read NAME says one in words; --guide prints sources/NAMING.md; --rename OLD NEW --why TEXT gives a recording another name)
./venv/bin/python tools/docs_index/extract_pages.py # (re)extract reference pages
./venv/bin/python tools/docs_index/build_index.py   # regenerate INDEX.md, topics/ and all_facts.json from every entry
```

## How a scene is put together

- Both chapters run on one engine, `avlib.scene.ActScene`; each script
  subclasses it. `avlib/production.py` holds the command-line plumbing
  (argument types, rendering acts side by side, joining, the timing file) and
  `avlib/narration.py` builds a narration script from a timing file.
- A stage builds the panels for one model and owns the clock:
  `avlib.stage.Stage` for chapter 1's fixed set of panels,
  `avlib.scene.PanelStage` for any dict of panels (chapter 2). A scene only
  says what happens:
  `say(caption)`, `watch(phase=...)`, `run_on(phase)`, `linger(seconds)`,
  `fade(panel)`, `beat(name)`, `card_in(card)`. Do not position anything in a
  scene; put it on the layout grid (`avlib/layout.py`) and give it lint items.
- **The clock never stops while the stage can be seen** (the author's rule,
  2026-12-21). Captions, cards and curtains come and go over a running
  picture; the clock waits only while a full-screen card hides the stage. A
  test fails if any stretch of any act stands still. So never freeze to point
  something out: loop the model on the idea instead (`FieldLoop`,
  `ParkedDot(period=...)`, `Switched.add`) and ask for a landmark with
  `watch` or `run_on` ("the next time the dot is mid-line").
- `--hz` (default 0.5) is how fast the model runs; `--pace` (default 1.5)
  multiplies every caption's reading time and every `linger`. Write acts so
  they hold at any value of either: landmarks, not fixed times.
- Every `beat()` writes a still and runs the layout lint; results go to
  `<out>/beats/<name>.json` with each caption's start and end time. The tests
  fail if any beat has a lint problem or any caption is up too briefly.
- A caption that does not fit the caption band raises. Reword it; do not
  shrink the type.
- A card covers the whole stage, caption band included. `card_in` first gives
  the caption that is up its reading time, then takes it out as the card
  arrives. Captions said while a card is up are drawn on top of the card, and
  `card_out` takes the last of them away with it.
- When a run finishes, any layout problems are printed as a warning naming
  the act and the beat. The run still exits 0, so read the output.
- `ScopeTrace.SLIDING` (`avlib/charts.py`) switches the incoming-signal plot
  from the moving write-head to a strip that slides left. Ask a plot where a
  moment of signal is with `x_of` or `span_box`; do not assume the fixed window.
- A change that a caption announces is scheduled before the caption is said,
  with `moment_after(seconds)`: the model time that many seconds after the
  next caption can be up. The words then always arrive first.
- Chapter 2's machine is `avlib/tape.py`: `Deck` (drum and tape speeds as
  `Rate`s, stretch, wobble), `OffTape` (the signal as it comes off the tape)
  and `SteadyTV` (a television that sweeps to its own beat). A demonstrated
  fault must leave the deck back in step: use `slow_drum`, `fast_tape` with
  `settle_tape`, and `stretch_patch`, which size themselves to do so. Its
  panels are in `avlib/tape_panels.py` on the grid in `avlib/tape_layout.py`.
- Chapter 3's machine is `avlib/tbc.py`: `Store(deck, room)`, which stands
  where a `Deck` stands for `OffTape` and `SteadyTV` (both ask it for
  `stretches` and `noise_spans`). The clock is the beat the corrector sends
  lines out on, and the deck runs `lead` lines ahead of it
  (`Deck(field, lead=room / 2)`), so a store kept half full is simply a tape
  that is early. To make a store run dry use `Deck.fall_behind(start, late,
  over)`, a slip that ends back in step; `Deck.calm(at)` stills the wobble
  (the picture a coping corrector gives). Its panels are in
  `avlib/tbc_panels.py` on the grid in `avlib/tbc_layout.py`.
- Appendix A's machine is `avlib/tbc_kinds.py`: `Machine(Deck)` (`drift` for
  good, `behind`, `dry_from`, `steer`), `PictureStore` (stands where a `Deck`
  stands for `SteadyTV`; call `forget()` after giving its machine a new
  change of speed), `Capture` and `Program` (record, find, redraw). Its
  panels are in `avlib/tbc_kinds_panels.py` on the grid in
  `avlib/tbc_kinds_layout.py`.
- A class that stands where a `Deck` stands must not use the names `lost` or
  `patched_spans` for anything else: `OffTape` looks them up and paints black
  where `lost` is true.
- At full speed, start a fault in one step (within one picture), not over a
  ramp: a ramp tears every video frame differently, which flashes.
- Pass a shared panel's heading outright if its words matter; defaults change.
- What the two tape chapters' scripts share is `avlib/tape_scene.py`: an
  `ActScene` built round one deck, the everyday wobble (`wobble_parts`) and
  the television's stage (`screen_panels`). A new video about tape starts from
  it.
- Two plots on one stage need different names (`OffTapeTrace(name=...)`): the
  lint tells panels' items apart by name.
- The videos about color start from `avlib/color_scene.py`: an `ActScene`
  round one `ColorSignal` (`avlib/color.py`: `ColorPicture`, `encode`,
  `decode`, and the `Separator`s a television takes the signal apart with),
  its panels in `avlib/color_panels.py` on the grid in `avlib/color_layout.py`.
  The color is "a ripple" in every caption; it is drawn far fatter than the
  real one (`--ripples`, 36.5 to a line against the real 227.5).
- Appendix B2's machine is `avlib/comb.py`: `Film` and `MovingSignal` (a
  picture that changes by row and from one picture to the next), and
  `LineComb`, `Comb2D`, `FrameComb` and `AdaptiveComb`, each a `Separator`
  that also answers `weights` and `compared`. Its panels are in
  `avlib/comb_panels.py` on the grid in `avlib/comb_layout.py`.
- To change one set of panels for another, do it in one stretch
  (`CombAct.hand_over` in `viz/comb_filters.py`). Two lingers, one fading out
  and one fading in, leave the stage empty between them, and the stall check
  reports it.
- Side-by-side screens of whole pictures run at two pictures a second
  whatever `--hz` is (`fast_speed` in `viz/comb_filters.py`): slow enough not
  to flash, fast enough that the dot is seen sweeping.
- A still of a fault should be taken on a line that shows it: ask for the
  kind of line by a landmark (`CombAct.top`, `sliding_back`), and show the
  cure on the same kind of line.
- Appendix B3's machine is `avlib/svideo.py`: `Pair` (the two signals a color
  picture starts as, and their sum), `Mix.join(at, over)` (the adding, as
  something watched), `Feed.change(at, way)` (what a television is handed, by
  the clock) and `Rewired(first)` (a picture that was on one wire first). Its
  panels are in `avlib/svideo_panels.py` on the grid in
  `avlib/svideo_layout.py`. No stage runs above `svideo_panels.FASTEST`
  pictures a second.
- A change shown on a pen-written plot is seen only where the pen is.
  Schedule it over whole lines (`whole_lines` and `hold_until` in
  `viz/s_video.py`), and if it moves a curve, draw what is ahead of the pen
  moving too.
- Frame-by-frame tests of a screen can build it small (`tempconfig` at 480 by
  270): a flash is found just the same, in about a seventh of the time.
- To change one act of a finished video, render it with `--act N` and join
  the clips again with `production.join` and `write_combined_beats`, as each
  script's `main` does. There is no join-only option yet.
- The videos about radio start from `avlib/rf_scene.py`: an `ActScene` with
  `sweep`, `reveal`, `swap` and `bring`. The model is `avlib/rf.py` (`Carrier`,
  `Station`, `Air`, `Tuner`; `Band` and `Morph` for a band that is moved or
  reshaped), the panels `avlib/rf_panels.py` (`WaveTrace`, `BandMap`) on the
  grid in `avlib/rf_layout.py`.
- Appendix D's machine is `avlib/color_under.py`: `Recorder(scan, slow, fast,
  weak)` (one `Tape` with a weak patch; the signal recorded on it as it is,
  `Direct`, and as a `SpeedCarrier` whose `read` and `counted` give it back;
  `Painted` televisions), plus the bands of signal and tape (`signal_bands`,
  `tape_bands`, `color_slide`). Its acts start from `TapeAct` in
  `viz/color_under.py` (on `rf_scene.ActScene`); panels in
  `avlib/color_under_panels.py` on the grid in `avlib/color_under_layout.py`.
- A plot that shows more than one line at a time needs a still in which no
  line in view has vertical sync: `TapeAct.sweep` asks for that. It can make
  an act wait, so choose `opens_on` to suit.
- A change that starts far off a map cannot be seen until it reaches the
  map's edge: bring it to the edge quickly and make the change proper from
  there (`Act2` in `viz/color_under.py`).
- On two-column PDF pages the index's page text interleaves the columns, so
  a quotation cannot be found by plain search: read the page.
- Never give a `Change` the stage's own `dynamic` group; give it the panel's.
  Panels that share a place on the grid swap in turn (`swap`), the first gone
  before the second arrives.
- A still should not land on a line of vertical sync: it shows a flat plot
  beside a dark screen. Ask for an ordinary line (`sweep` does, or pass `ok=`).
- A steady picture at full speed is the same on every frame, and the stall
  check reports it. Run a screen slowly enough for the dot to be seen.
- **Nothing may flash more than three times a second** over more than a small
  part of the frame (WCAG 2.3.1; `tools/qa/flashes.py` checks the finished
  file, `tests/test_flash_safety.py` the panels). A toy television flashes
  once for every repaint, so `CRTScreen` and `ColorScreen` hold a whole
  picture once they repaint more than 2.5 times a second (`crt.held`), and
  the stage tells every panel how fast the clock runs
  (`Panel.lines_per_second`) so
  that anything else that would strobe at speed (marks racing past a head:
  `WritingStrip.drawn`) can blur itself the same way. A new panel with
  stripes, dots or a glow that moves or repaints fast needs the same care.
- Facts found on the web go in the reference index too: the pages as read
  under `/wintmp/analog_video/docs/web_sources/<slug>/`, and an entry
  `_index/docs/<slug>/` (`manifest.json` with each URL and license,
  `summary.md`, `facts.json`), then `build_index.py`.
- Each project plan (`viz/<name>_project_plan.md`) ends with "As built" (what
  changed from the plan, and why) and "Known loose ends".
- User-facing text uses American spelling (color, colorburst, labeled).
- **The written posts follow `blogs/STYLE_GUIDE.md`** (the author's, begun
  2026-12-24; mandatory for every page under `blogs/`, optional for the
  videos). Its first rule: a heading describes its section as an outline
  would, and is never a beat in a story or a question. A test holds the
  posts to it. Read the guide before writing or renaming a heading.

## The website

- `site/site.yml` is the record of pages, their order and what is open. A
  page is `published`, `draft` (not built) or `planned` (named, not written).
  Anything not ready (a YouTube id, a planned page, the site's address) is a
  placeholder there, never loose text; `build_site.py --todo` lists them.
- A claim is cited as `[@key p.8]` (`[@a p.3; @b pp.5-6]`), `key` being a
  file in `site/sources/`. The build stops on an unknown key or an
  unreadable `{{placeholder}}`. In a table cell a citation is written out by
  name, for a Source column.
- **Links go only to acceptable hosts**: the publisher or maker, standards
  bodies, government sites, patent offices, archive.org, TekWiki, Bitsavers,
  World Radio History, an open-source project's own pages. Never manualslib,
  scribd or similar. A link counts only after it was fetched and shown to be
  the same document; otherwise the source is cited in full with no link.
- **No measured figure on an evaluation page is typed.** Write
  `{{m capture measure}}`, `{{span ...}}`, `{{results ...}}` and the rest
  (`tools/sitegen/evaldata.py`); a test fails on a typed number with a unit
  that is not one of the allowed constants in `devices.yml`. An explainer
  states no figure from the evaluation at all: it links to the page.
  A count of captures is looked up as well (`{{count figure band-or-words
  rows=...}}`); the one typed count on the site was the one that was wrong.
  A manual's own figure may be quoted: the test leaves alone a quotation
  that is followed at once by its citation (`"-3 dB ..."[@key p.2]`), so
  put the citation straight after the closing quotation mark.
- **Say only what a recording can show.** A figure belongs to a recording,
  not to a device's design: two devices (Panasonic ES35V, DataVideo
  standards converter) reached the capture card through its analog
  component inputs, so their levels, clipping and color include the card's
  share. "The false color" on still detail is the worse of two slanted
  bursts and on upright detail the worst of five; a pair of captures that
  differ in a setting may differ in other things too. Word a cause as
  possible unless it was measured.
- Every page about the test chart opens with the notice that it is a perfect
  signal and does not test time base correction. The build puts it there
  (`NOTICES` in `tools/sitegen/render.py`).
  Keep measured and inferred apart (the kind of decoder is inferred); never
  word Rank as a buying guide or the bands as industry standards. Nothing is
  added from general knowledge.
- **A device is named by its maker and model** (the author's rule,
  2026-12-24): `models` in `devices.yml`, exactly as the owner gave them,
  never the short label in a file name ("Harris X75-A3D", not "Leitch
  X75-A3d"). A unit recorded with more than one group of settings has a
  number after its name ("Harris X50 (2)"). Type the name in full in prose,
  captions and chart titles. The build finds every name on an evaluation
  page and gives it a box of that capture's settings, shown on hover, tap
  or focus (`Evaluation.tipped` and `finish`; the script is in
  `site/static/site.js`), so a name must be spelled exactly. A test fails on
  an old label or a model without its maker. Capture ids
  (`leitch-x75-2/composite`) keep the file names' labels. After changing a
  maker or model, run `tools/sitegen/eval_extract.py --index` (it rewrites
  `device_index.md`, the recordings by file name).
- **Each mark in a file name is spelled out** in `devices.yml` (`marks`:
  `ctiOff` is the control "Analog CTI" in the state "Off"); a mark that is
  not there stops the build. The control's name is the maker's where a
  document of the maker's has it, and otherwise the owner's word. What each
  control does is on "Device settings in each capture"
  (`blogs/evaluation/device_settings.md`): one entry for each setting,
  opening with the control and state in bold exactly as `marks` has them,
  quoted from the device's manual or the maker's list of its settings and
  cited to the page (`site/sources/manuals.yml`). A test fails if a setting
  has no entry, or an entry neither cites a source nor says none was found.
  Where no manual was found on an acceptable host, the entry says so and
  describes nothing, and `settings_open` in `devices.yml` lists it in
  `--todo`. The data is checked as it is loaded (`Evaluation.check`): a
  label in `marks` or `settings_open` that no device has, or a numbered
  name whose captures differ in their settings, stops the build.
- A device's name and its number are typed as one run of text
  ("the Harris X50 (2)"): bold or a link round the name alone would part
  them, and the build stops on it.
- The X75's and X50's settings are documented only in parameter lists on
  the maker's documentation disc, kept whole on the share
  (`web_sources/leitch_harris_manuals/harris_broadcast_documentation_dvd_2013/`,
  4.3 GB; it holds manuals for many other Leitch, DPS and Harris units).
- **What one setting changes** is its own page (`one_setting.md`), from
  the owner's report on all 66 recordings of the chart (`sw2_report_all`),
  less the six dim ones the owner set aside.
  `tools/sitegen/eval_extract.py --settings` copies the figures to
  `site/data/sw2_2026-12-25/settings.json` and the crops to
  `/wintmp/analog_video/blog/evaluation/by_setting/`. It refuses a figure
  that differs from the one the site already shows for a capture. The
  shortcodes are in `tools/sitegen/evalsettings.py`: `{{one-setting
  dps470:syncmode in=composite cols=ring}}` (pairs of recordings that differ in
  that setting alone, by their file names), `{{changed A B measure}}`,
  `{{setting A measure}}`, `{{alike}}` (how far figures differ where nothing
  that matters was changed), `{{setting-crops}}`. "same" in a table is a
  change no larger than between frames of one recording. A device's name
  there has a box with no settings, because its recordings differ in them
  (`settings_vary_on` in `devices.yml`).
- **The recordings that page adds are on that page only.** The other pages' tables,
  counts and Rank stay with the 34 captures of the earlier report: Rank
  depends on what is in the set.
- The glossary is gathered at build time from each explainer's
  `## Glossary` table (plain words, the engineers' word,
  an optional Source column). Rows that start with the same word before a
  semicolon share a row, so word a table's cells to match.
- No personal name, email or local path on any page: the check reads the
  name and email from `git config` and fails if either appears.
- **The comparison on a real tape** (the author's request of 2026-12-24,
  `site/prompt_2026-12-24_tbc_comparison.txt`) is two pages under
  `blogs/tape_comparison/`: the left edge of one scene of a home tape
  through many decks and processors, shown side by side for the reader to
  judge, and how much of the picture each path cut off at black and at
  white (its own entry, below).
  **No figure of stability is given**: the owner tried to measure the edge
  and set the figures aside.
- **`site/data/tape_clip04/recordings.yml` is the matrix**: one row for
  each recording, with `use: yes` or `use: no` (and `why`). After changing
  a switch run `tools/tape_media.py`, then build. A recording's deck, its
  settings and its path are read from its file name by the rules in
  `tools/sitegen/tape.py` (`parse_name`; the rules are the owner's); a name
  that is wrong is corrected on its row with `as:`. Decks, devices and
  settings are spelled out in the same file, and a device whose model the
  owner has not confirmed has `open:` and is shown under the word its file
  name uses. Never guess a model: ask.
- **The files were renamed and gathered under `sources/` on 2026-12-25**
  (the owner's request, `site/prompt_2026-12-25_file_names.txt`). A name
  follows the signal: content, player, then a cable and a device for each
  analog leg, then the version
  (`clip04_ag1980-tbcOn_svideo_fora_orig.avi`). It ends at the last device
  that was given an analog signal, and the capture card is named only where
  an analog cable went into it. `tools/source_names.py` holds the words and
  refuses any other; its guide is `sources/NAMING.md`, so after adding a
  device or a setting write that again (`--guide`). Repeats of one path at
  the same settings are takes (`take2`; the first has no number). To change
  a name use `--rename`: it renames every version and keeps both records
  right. **The matrices keep the
  names the recordings were made under**, because the rules read those and
  the clips' addresses come from them: `moved` under `scene` names
  `source-history.csv`, and `Matrix.file_of` and `Matrix.found` look up
  where a file is now. A recording that has only a new name cannot be put in
  a matrix yet (`--scan` looks in the old folders). `derived-index.csv`
  beside the record ties the clips that stayed where they were to the file
  each was made from. Both are private: they hold the home tape's title.
  `publish_site.py` refuses to run when neither the record nor the old
  folder can be read, because the check for that title would find nothing.
- **What a name leaves out is the owner's rule or nothing** (the owner's
  answers of 2026-12-24, `site/prompt_2026-12-24_answers_2.txt`). The last
  processor reached the capture card by SDI unless a name says component
  (`reach_of` in `tools/sitegen/tape.py`). The Panasonic ES35V, the
  DataVideo STC-100 and the Sony MPU-F100A have no SDI output: where a name
  is silent their component output went to the capture card's component
  inputs (`COMPONENT_OUT`; the owner confirmed it on 2026-12-25). **A
  connection that a name does give is taken as it stands**, the name of the
  original capture included (the owner, 2026-12-25,
  `site/prompt_2026-12-25_answers_5.txt`): four recordings have S-Video out
  of the ES35V that way, by `as: {path: ...}` and a note. A test holds each
  row's cables and devices to the new file name. Nothing is
  assumed of a deck used as a processor. A DPS 470
  with no mode named was at Sync Mode TBC and TBC Mode Normal, and a
  Leitch X75-PQM with no TBC named had it off (`unsaid:` on the device in
  a matrix; `unsaid_not_if:` keeps the rule off a name it does not fit).
  `Row.path` stays what the name says and `Row.reach` is what the rule
  adds; a recording's box shows both and says which lines are the rule's.
  The table of recordings gives the path to the card (`whole_label`); a
  list or a band of words leaves the card off (`shown_label`); the table
  of what is left out has no boxes, so it gives the path as the name has
  it. A changed label makes the home tape's clips again.
- **"Part" is for the video explainers only** (the owner, 2026-12-25,
  `site/prompt_2026-12-25_answers_9.txt`). The measurements are "Measurements
  on a test chart" (shelf `evaluation`, notice `test-chart`) and "Comparisons
  on real tapes" (shelf `real-tapes`, notices `home-tape` and
  `tape-commercial`). A test fails if a page of either says Part 1 or Part 2
  of itself. The overview and the home page list both with `{{shelf ...}}`.
- **Say what is known, and leave out what is not** (the same message; style
  guide 9), on every page of measurements: no sentence whose only news is
  that something was not recorded. A limit that stops a wrong conclusion
  stays. A test holds the pages to the phrases that were taken out.
- **The pedestal and Sync Mode of nine MACH HD recordings of the chart were
  read from the picture** (the same message) and are in the files' names
  since then: a raised black is `pedOff`, a loss of detail from line to line
  is `syncOff`. The report `sw2_report_all` has the names from before;
  `eval_extract.names_now` ties them to the present ones. The recording
  played back by the Red Pitaya was left as it is.
- **Six dim recordings of the MACH HD are left out** (the owner, 2026-12-26,
  `site/prompt_2026-12-26_answers_10.txt`: "probably misconfigured or
  experimental runs"). They are named under `left_out_recordings` in
  `devices.yml`; `eval_extract.py --settings` keeps them out of every table,
  count, picture and the published data, and works the measuring spread out
  again without them. No two recordings of the chart with the same settings
  are left, so nothing on the site says how closely a device repeats itself.
- **Say nothing of settings that no name gives** (the owner, 2026-12-25,
  `site/prompt_2026-12-25_answers_4.txt`): a setting thought to matter is in
  the file name, and the rest is not worried about. So a tape page has no
  "not recorded", no word on factory defaults and no list of controls whose
  position is unknown; a table leaves the cell empty. A test holds the
  pages to it.
- **The original captures' names say more than the prepared copies'.** The
  AG-DS555's noise reduction (`nr0`, `dnr0` and `nd0` all mean off) is filled
  in from them on 15 rows of the home tape's matrix (`as: {nr: "off"}` and
  the shared note `*nr_off`, which the recording's box shows).
- **A capture's color does not show which of the card's analog inputs it
  came in by.** That was tried on 2026-12-25 and does not hold: the home
  tape's recordings through the Sony MPU-F100A and the STC-100 look like
  captures by S-Video, and the owner confirmed the same day that they were
  component on the last leg (`site/prompt_2026-12-25_answers_6.txt`). By the
  owner's account the likely reason is that the signal left the deck by
  S-Video, so its marks were in it before the device made component of it.
  Take a connection from the name, then from the owner's rule, and never
  from the picture. (`sdivdeio` in two names is a misspelling of S-Video,
  as the owner confirmed on 2026-12-25.)
- **An answer is applied only to what it was asked about.** The owner's
  answers come numbered against a list of questions, some about one tape
  and some about the other. Where an answer is stretched to a case it was
  not asked about, the page says the reading is its own and the question
  stays open (`dpstbc1` on the home tape, 2026-12-24; the owner confirmed
  the reading the next day, and only then was the question taken out).
- **Where the owner puts a file name right**, the row says so in the
  matrix (`as:` for what the name should have said, `note:` for the words)
  and the recording's box shows the note
  (`htsab srmv50tbc1 04`, which should have had `direct`).
- **A page lists what is open only while something is.** `{{tape-open}}`
  stops the build when its matrix has nothing open, so the heading over it
  goes when the last question is answered (both tapes, 2026-12-25) and
  comes back with the next one.
- **The clips** (`tools/sitegen/tape_media.py`): each recording is matched
  to one reference recording by the content of its pictures, all are cut to
  the same stretch (what they share, held to `shown` under `scene` in the
  matrix), and each becomes the left 64 columns, six times
  as wide, at a quarter speed, with a band of words above (H.264, about
  2 MB), and a freeze frame of one picture taken before compression. What
  was made is recorded in `media.json`, which the pages are built from:
  each clip's entry says what it was made with (`made`), a clip is made
  again when its cut or its band changes, and the build stops on a clip
  that is behind the matrix (after `--only`, or a changed label). A device
  may put the whole picture a little to one side, and in a panning scene
  that pulls a match a frame off, so the match tries the picture moved
  sideways too (`offset`; one recording needs it). The band is drawn in
  Noto Sans, which has no arrow: a test fails on a character the font lacks.
- **Two streams that ffmpeg stacks must carry exactly the same time
  stamps** (`STAMP` in `tools/sitegen/tape_media.py`). A time worked out
  with `setpts=N*.../TB` is cut short to a whole tick, so it can land one
  tick before the other stream's; the stack then holds that picture twice,
  and anything counted in it (`select=eq(n,...)`) comes out early. The
  home tape's freeze frames were eight pictures early until 2026-12-25. A
  test compares a freeze frame with the pictures of its own clip.
- **Nothing counted or measured on those pages is typed**:
  `{{tape-count ...}}`, `{{tape-fact ...}}`, `{{tape-clipping ...}}`
  (`tools/sitegen/tapepages.py`). Clipping figures come only from the
  owner's reports on the raw captures (`tape_media.py --clipping` copies
  them to `clipping.json` without file names or paths); the prepared copies
  the clips are made from cannot show clipping. A test holds each sentence
  on the clipping page to the figures.
- **The home tape's clipping page** (`clipping.md`; the owner's message of
  2026-12-25, `site/prompt_2026-12-25_home_clipping.txt`) **compares what
  each path lost, not which has the right brightness**: a level that is
  off can be put right later, and what was clipped is gone. Since the
  evening of 2026-12-25 all its figures are from one table of the original
  captures (`clipping_clip04.csv`, made at this project's request; the
  commercial tape has `clipping_twister.csv`), a row for each recording
  under `sources/` by its name there, the same frames and area counted in
  all. `tapepages.clipping_from_table` reads it and refuses a shown
  recording that is missing, has not the whole scene or was counted over
  another number of frames. Shortcodes: `{{tape-levels ds555}}` (the
  chart, with what is stuck beside each bar), `{{tape-pairs ds555 ag1980 srmv50}}`
  (each path with the deck's corrector off and on), `{{tape-change ds555
  middle fall}}`, `{{tape-takes}}` (a table of the paths captured more than
  once), `{{tape-takes middle}}` (the most two takes differ by), and
  `{{tape-span of=ID,ID black}}` for the recordings named.
- **A difference is claimed only where it is larger than two takes of one
  path differ by.** That took two claims off the page on 2026-12-25: what
  the corrector of the AG-1980 and of the JVC does to the level cannot be
  told, because two takes of one path differ by more. The AG-DS555's
  effect stands. The owner's explanation of why a
  corrector moves the level (new sync and blanking, then the next device's
  gain control) is on the page as a possible cause: nobody measured the
  sync, and the page says what fits it and what does not settle it.
- **It is a home video.** One file's name holds the tape's title, so the
  matrix finds that file by the shape of its name and no word of it is
  written in the repo, a test included: the words are read from the folder
  when a check needs them (`Matrix.private_words`), and `build_site.py
  --check` and `publish_site.py` look for them in every page beside the
  author's name. Most of the scene has a face in the left columns, so
  `shown` cuts every clip to the stretch that has none (floor, chairs, a
  walker's feet). After changing `shown`, `still_at` or which recordings
  are used, look at the clips again: `tape_media.py --sheet ID` draws one
  recording's left columns through the whole scene. Nothing of the clips is
  pushed without the author's word, and whole frames never go on
  the site. The freeze frame is a moment with only floor at the left edge,
  and the viewer opens on it.
- The built folder is published whole, so the build takes out of
  `media/tape/` and `media/tape-whole/` every clip that no page shows: a
  recording switched off in the matrix, or a page made a draft, leaves the
  site at the next build. The same is done for every picture under
  `assets/img/`.
- What the pages say of the preparation and of compression is only what
  the owner's briefing measured or what can be checked on the page. A word
  in a file name that is not known to be a device or a setting is shown
  as the name has it and listed as open. `bmasdi` was one, until its owner
  said on 2026-12-25 that it is a Blackmagic Mini Converter Analog to SDI.
- **Each recording's name on those pages opens a box of its settings**
  (`TapePages.tip`: the deck, each device and each setting in the signal's
  order). The box on a page about the
  chart belongs to a device and gives its settings in the chart's captures, so
  the tape pages do not use those. What a setting stands
  for, where the words do not tell, is the owner's and is in the matrix
  (`settings_say`; `note` on a device), and the page's section "Settings
  named in the recordings" quotes the makers' manuals.
- **A device its owner sets aside** goes in `left_out` in `devices.yml`
  with the reason (the Hotronic AT61, 2026-12-24). It is then in no table,
  chart, count or published data file; the pages say so with
  `{{left-out}}`. A count of captures or devices in prose is
  `{{how-many captures|devices|composite|svideo}}`, never typed.
- The viewer is `{{tape-compare}}` with `site/static/compare.js`: two
  videos kept on the same picture, any recording on either side, in one
  order everywhere (deck by deck). Without scripts each video plays by its
  own controls.
- **The comparison on a commercial tape** (the author's request of
  2026-12-24, `site/prompt_2026-12-24_commercial_tape.txt`) is two more
  pages under `blogs/tape_comparison/`: one scene of a retail VHS copy of a
  film on four decks with no processor (`commercial_decks.md`), and from
  one deck through a set of processors (`commercial_processors.md`).
  Nothing is measured on those two; a third page has the figures (the next
  entry). Its matrix is
  `site/data/tape_twister/recordings.yml`: one file for both pages, because
  one recording is in both. `sets` there says which page a set of the
  recordings is on, and `Matrix.view(name)` is one set as a matrix of its
  own. `tapepages.Tapes` hands each page its comparison (a page that no set
  names is given the home tape's), so one set of shortcodes serves every
  tape page. A line of `open:` may be about one set only (`sets:`).
- **The commercial tape's clipping and levels** (`commercial_clipping.md`;
  the owner's message of 2026-12-25, `site/prompt_2026-12-25_clipping.txt`)
  are from the owner's table of the captures as they were made
  (`clipping_twister.csv`, read as the home tape's is).
  `tools/tape_media.py --tape twister --clipping` copies the figures to
  `site/data/tape_twister/clipping.json` (`tapepages.clipping_of`), a list
  for each set, naming each capture by its recording in the matrix; no file
  name or folder is copied. The
  page is given every recording of the tape (`clipping: pages:` in the
  matrix) and shows a set with `{{tape-clipping vcrs}}`,
  `{{tape-levels vcrs}}` (a chart) and `{{tape-span vcrs bright tbc=off}}`
  (a range of one figure, for a sentence). **Clipping is compared only
  between recordings at the same level**, so the page gives no order of
  merit, as the report gives no score. Codes 64 and 940 are the limits of
  the capture card's analog inputs, by the report's reading: a pile there
  belongs to the pairing of an output with that input, not to a deck. A
  test holds each sentence of the page to the figures; write the test
  before the sentence (one sentence was wrong until its test ran). The
  owner's figures for the picture's edge, for noise and for detail are not
  used.
- **Its file names are joined by underscores** and read by
  `tape.parse_marked`
  (`twister_<deck>tbc<0|1>[_deck settings]_svideo_<path>_trimmed[NN]`). A
  deck's own settings (`sharpMAX`, `pcEdit`, `r3On`) are spelled out under
  the deck's `settings:` in the matrix, by the manual's name for the
  control. A word that is no setting (`b2`, the owner's number for a
  batch of recordings) is kept as a `mark`, and `marks:` in the matrix
  says what it is for the recording's box; a mark with no entry there is
  shown as unexplained. `trimmed01` is `trimmed` (the owner, 2026-12-25).
  A new deck or processor needs a line in `MARKED_DECK` or
  `MARKED_DEVICES`.
- **Its clips are whole pictures** (`kind: whole` in the matrix): the
  recordings' own size and speed, no band of words, no sound, H.264 at CRF
  21 with a stand-alone picture every second. `moments` in the matrix names
  the pictures kept as lossless freeze frames, and for each the part
  (`crop`) that is shown from every recording in its own pixels. Changing a
  moment or a crop makes every clip again (about 10 minutes). The viewer
  has three views of whole pictures (side by side, one picture split at a
  line, one at a time) and a narrow screen starts on the last.
- **The film's pictures are someone else's copyright.** The owner decided
  on 2026-12-25 that the clips and stills may be shown and the film named,
  as fair use for research: one short scene, silent, for comparing
  equipment. Keep it to that: no sound, no more of the film, and each page
  says the film belongs to its owners. `shown` in the matrix shortens the
  clips, as it does for the home tape. A push is still only on the
  owner's word.
- **A deck's manual is quoted for what a setting does**
  (`site/sources/decks.yml`). Where a mark in a name may not be the
  manual's control (`tbc1` on a deck whose one button is "TBC/NR"), the
  page says "if the mark stands for that button" until the owner says it
  does (the JVC and the Mitsubishi, confirmed 2026-12-25), and the deck's
  `note:` in the matrix says the same in the box of each of its
  recordings. A manual in another language is not quoted as if it were
  the deck's English one. A manual that exists only as a scan is quoted
  after the page itself was read, not from its OCR text.
- A source that is a large scan on archive.org links to the page in the
  archive's reader (`.../details/<item>/page/n{n}/mode/1up` with
  `page_offset: -1`, since the reader counts leaves from 0), not to a file
  of 180 MB.
- Two entries of the reference index may share one folder of saved files:
  each manifest then names it (`files_under`), and `build_index.py` lists
  the entry with that folder.
- Each tape's pages carry the notice of their series (`tape-part-2` for
  the home tape, `tape-commercial`; `NOTICES` in `tools/sitegen/render.py`).
- The line rate is written 15,734.26 everywhere on the site.
- The site's icon is drawn by the build, not kept as a file
  (`tools/sitegen/favicon.py`): the wobbling picture that opens chapters 2
  and 3, as `favicon.ico` at the site's root and `assets/icon.svg`. Every
  page names both, because a browser looks for `/favicon.ico` by itself
  only at the root of a domain and this site sits in a folder of one.
- **Every page but the home page has the way back beside it**: under "On
  this page" in the side rail (and in the folded list a narrow screen has)
  are the page before and after on its shelf, the home page and its
  sections (`site_links` in `site/templates/page.html`, `Builder._step`).
  An explainer's neighbors are called videos, any other page's pages.
  Only the list of sections scrolls (`.rail-scroll`), so those links are
  always in view; do not put them inside it.
- **The section of measurements and its first page have different names**
  ("Measuring VCRs, TBCs and video processors", "Measurements" in the
  menu; the page is "Overview of the measurements"). `NAV` in
  `tools/sitegen/build.py` holds the menu's words and the anchor of each
  section's heading on the home page: change a heading in `blogs/home.md`
  and the anchor there together.
- **A count typed in `site/site.yml`** (a page's title, a shelf's line)
  needs a test that ties it to the data; everywhere else a count is a
  shortcode. `blogs/STYLE_GUIDE.md` entries 2 to 8 hold the reasons behind
  the wording of titles and summaries, with a test for each.
- **A page's title is its video's title, and its label is on the video's
  opening** (`VIDEO_TITLE`, `VIDEO_SUBTITLE`; a test holds them
  together). Renaming or relettering a page means rendering that video's
  opening act again, and any act whose captions name it, then joining,
  the narration script, the end cards and `youtube_meta.py`. A page's
  address (`slug`) is not changed: links and the cards' codes point at it.
- Looking at a page: `serve_site.py`, then a browser at desktop and phone
  widths, light and dark. A full-page screenshot shows pictures far down the
  page as black boxes (they are decoded lazily); scroll to them instead.
- `publish_site.py` makes a local branch only. It is sent with
  `git push --force origin gh-pages` (the branch is replaced each time), and
  like every push only on the author's word. Before one, look at what it
  makes public: no local path, login name or private address in any file or
  commit, and no camera metadata in a picture (the history was cleaned of
  all three before the first push).

## End cards and YouTube

- **A video's end card is a clip of its own** (`viz/end_card.py`), joined
  to the finished video without re-encoding (`end_card.joined`, which
  refuses two files of different formats, checks that no picture is lost
  and plays the end of the result back). The finished videos and the site's copies are never changed: the
  joined copy is a new file under `/wintmp/analog_video/blog/youtube/`, the
  one to upload. A card is joined only at quality `high`, the videos' own.
- What a card says comes from `site/site.yml` (`sitegen.youtube.videos`):
  the series' name, the article's title, the site's address, a QR code of
  the article's address, and the next video (the last goes back to the
  first). Nothing on it is typed.
- The card is a stage, not a `Card`: the clock runs, and the series' mark
  (the site's icon, a wobbling picture) keeps moving, so the stall check
  finds nothing. It is `--seconds` long (15) whatever the pace, with no
  fade out: YouTube's end screen lies over it to the last frame.
- **The right of the card is kept for YouTube's end screen**
  (`avlib/endcard_layout.py`): an empty frame where YouTube's picture of
  the next video goes, and clear space under it. YouTube's help pages give
  no size or place for those elements, so the frame is this project's
  choice; `end_screen.txt` tells the uploader where it is in pixels.
- The QR code is drawn on whole pixels of a 1080-line frame (a square of it
  is 8 pixels) and is one size on every card. Tests read it back from a
  drawn card and from a heavily compressed copy (`zxing-cpp`; `segno`
  writes it). After any change to the card, read the code back from the
  finished file as well.
- **Titles, descriptions and chapters** are written by
  `tools/youtube_meta.py` from `site.yml` and each video's timing file
  (the joined video's, where that file is in the folder: the card is then
  the last chapter, and `end_screen.txt` gives the card's own length; so
  run it after `end_card.py`). An act shorter than ten seconds joins the
  chapter before it.
  YouTube's rules for them (a chapter list starts at 00:00, has at least
  three times, no chapter under 10 seconds; a description of at most 5,000
  characters; an end screen over the last 5 to 20 seconds) are in the
  reference index under `youtube_help`, read on 2026-12-24. A video's id
  goes in `site.yml` when it is uploaded; run `youtube_meta.py` again then.
- A helper that only says where things sit (`avlib/endcard_layout.py`,
  `avlib/layout.py`) imports no Manim, so the site's tools can read it.
- A reader makes out a QR code that is mirrored or turned, so reading a
  code back does not show that it was drawn the right way round. The test
  that does compares the drawn picture with the code square for square.

## Verified environment facts (2026-12-21)

- Ubuntu 24.04 VM, 4 cores, no GPU. Python 3.12.3. Manim Community 0.22.1 with
  the Cairo renderer. ffmpeg 6.1.1 and a LaTeX install are present. Poppler,
  mutool, tesseract and ImageMagick are present.
- Noto Sans renders with correct spacing through Manim `Text`. At 1080p a
  `font_size` of 24 gives a cap height of about 32 px (1.34 px per unit).
- The root disk is nearly full (under 7 GB free). Keep `media/` small; put
  finished output on `/wintmp`, which has plenty of room.
- `/wintmp` is a VMware shared folder (vmhgfs-fuse). File locking is
  unreliable there, so no SQLite; use flat files.
- Running several `tesseract` processes without `OMP_THREAD_LIMIT=1` is
  drastically slower. `extract_pages.py` sets it.
- The shell's working directory persists between commands and can drift onto
  the share after a `cd`. Begin commands with `cd` to the repo root, or use
  absolute paths.
- Two Manim renders in the same working directory can collide on the shared
  `media/` cache. Give parallel renders separate `--media-dir`s (`--jobs` does).
- The same holds for the tests: run in parts side by side, they fail by the
  dozen on the shared cache with nothing wrong in the code. Give each part its
  own with the plugin `tools/qa/own_media.py` (its header has the command)
  and its own `--basetemp`. Four parts take about 15 minutes. A run that is
  stopped half way can leave an empty `.svg` in `media/texts/`, and whatever
  draws those words next fails with "no element found": delete the empty file.
- Manim `Text.text` has its spaces removed; the glyph list does not. Match
  letters to glyphs with `Text.original_text` (see `style.baseline_y`).
- `Scene.wait()` is a frozen frame unless a mobject has an updater with a
  parameter literally named `dt`. A play of k frames needs
  `run_time = k/fps - 1e-9`; `ActScene` handles this.
- Whatever comes after the first animated or updater-carrying mobject in a
  scene is redrawn every frame; everything before it is drawn once. To fade a
  panel's fixed parts they must be the target of an animation (`ActScene.fade`).
