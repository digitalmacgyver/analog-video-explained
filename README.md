# Analog video explainers

Animations, articles and narration scripts that explain analog video to people
with no electronics background. The series builds up to one question: what
does a time-base corrector (TBC) do to a messy videotape signal? Animations
are made with [Manim Community Edition](https://www.manim.community/).

## Index

| # | Topic | Video | Article | Script | Code | Plan |
|---|---|---|---|---|---|---|
| 1 | How a television draws a picture: the video signal, the two sweeps, interlace | `simple_cvbs_signals/crt_illustration.mp4` | [article](blogs/simple_cvbs_signals/article.md) | [script](blogs/simple_cvbs_signals/script.md) | [`viz/crt_illustration.py`](viz/crt_illustration.py) | [plan](viz/crt_illustration_project_plan.md) |
| 2 | Why videotape playback wobbles: spinning heads, slanted stripes, and how speed and stretch become timing errors | `helical_scan_timing/helical_scan.mp4` | [article](blogs/helical_scan_timing/article.md) | [script](blogs/helical_scan_timing/script.md) | [`viz/helical_scan.py`](viz/helical_scan.py) | [plan](viz/helical_scan_project_plan.md) |
| 3 | The time base corrector: make every line wait in a store, then let each one go on a steady beat; why the size of the store matters; how it patches a gap where the tape lost the signal | `time_base_correction/time_base_corrector.mp4` | [article](blogs/time_base_correction/article.md) | [script](blogs/time_base_correction/script.md) | [`viz/time_base_corrector.py`](viz/time_base_corrector.py) | [plan](viz/time_base_corrector_project_plan.md) |
| A | Kinds of time base corrector: a tape that keeps losing time drains any small store, and the three ways out. Steer the machine (the studio corrector), store a whole picture (the frame synchronizer), or record first and correct afterwards (software); a ladder by how much each stores | `tbc_kinds/tbc_kinds.mp4` | [article](blogs/tbc_kinds/article.md) | [script](blogs/tbc_kinds/script.md) | [`viz/tbc_kinds.py`](viz/tbc_kinds.py) | [plan](viz/tbc_kinds_project_plan.md) |
| B | Color on one wire: color rides on the black-and-white signal as a small fast ripple (its size is how strong, its timing is which color), and why a television has trouble pulling the two apart again | `ntsc_color/ntsc_color.mp4` | [article](blogs/ntsc_color/article.md) | [script](blogs/ntsc_color/script.md) | [`viz/ntsc_color.py`](viz/ntsc_color.py) | [plan](viz/ntsc_color_project_plan.md) |
| C | Comb filters: a television tells color from fine detail by comparing each line with the line before, with the neighbor most like it (2D), with the picture before (3D), or with whichever suits each spot (adaptive) | `comb_filters/comb_filters.mp4` | [article](blogs/comb_filters/article.md) | [script](blogs/comb_filters/script.md) | [`viz/comb_filters.py`](viz/comb_filters.py) | [plan](viz/comb_filters_project_plan.md) |
| D | S-Video: brightness and color start as two signals and are added only to fit on one wire; a cable with a wire for each leaves the television nothing to guess, so no false color and no dots; the four-pin plug; and what two wires cannot undo | `s_video/s_video.mp4` | [article](blogs/s_video/article.md) | [script](blogs/s_video/script.md) | [`viz/s_video.py`](viz/s_video.py) | [plan](viz/s_video_project_plan.md) |
| E | Sending the picture through the air: the picture signal sets the strength of a much faster wave, every station has a slot of the dial, what is inside one slot, and how a tuner picks one | `rf_broadcast/rf_broadcast.mp4` | [article](blogs/rf_broadcast/article.md) | [script](blogs/rf_broadcast/script.md) | [`viz/rf_broadcast.py`](viz/rf_broadcast.py) | [plan](viz/rf_broadcast_project_plan.md) |
| F | Fitting a color picture onto tape: why a recorder writes brightness as the speed of a wave and not its strength, why a home tape is a narrow road, and how the color is slid down to the empty slow end of it ("color under") | `color_under/color_under.mp4` | [article](blogs/color_under/article.md) | [script](blogs/color_under/script.md) | [`viz/color_under.py`](viz/color_under.py) | [plan](viz/color_under_project_plan.md) |

Rendered media is not kept in git. It lives under
`/wintmp/analog_video/blog/<topic>/` (videos, a still per story beat, and a
timing file per video). Each article's `media` folder is a symlink to its
topic folder there:

```bash
ln -s /wintmp/analog_video/blog/simple_cvbs_signals blogs/simple_cvbs_signals/media
ln -s /wintmp/analog_video/blog/helical_scan_timing blogs/helical_scan_timing/media
ln -s /wintmp/analog_video/blog/time_base_correction blogs/time_base_correction/media
ln -s /wintmp/analog_video/blog/tbc_kinds blogs/tbc_kinds/media
ln -s /wintmp/analog_video/blog/ntsc_color blogs/ntsc_color/media
ln -s /wintmp/analog_video/blog/comb_filters blogs/comb_filters/media
ln -s /wintmp/analog_video/blog/s_video blogs/s_video/media
ln -s /wintmp/analog_video/blog/rf_broadcast blogs/rf_broadcast/media
ln -s /wintmp/analog_video/blog/color_under blogs/color_under/media
```

## The website

The articles are also a website, **Analog video from the ground up**: the
nine explainers with their videos, a set of pages that measure real video
processors on a perfect test signal, comparisons of recordings of two real
tapes through decks and processors, a glossary, the NTSC numbers on one
page, and every source with a link. It is served by GitHub Pages at
<https://digitalmacgyver.github.io/analog-video-explained/> from the branch
`gh-pages` of this repo. Its plan is
[site/master_plan.md](site/master_plan.md).

```bash
./venv/bin/python tools/build_site.py --check   # build all of it to /wintmp/analog_video/blog/site and check it
./venv/bin/python tools/build_site.py --todo    # what is still open (YouTube ids, planned pages)
./venv/bin/python tools/serve_site.py           # look at it: http://127.0.0.1:8765/
./venv/bin/python tools/check_links.py          # fetch every outside link once; the record is site/link_check.json
./venv/bin/python tools/publish_site.py         # make the branch gh-pages from the built folder; it never pushes
```

The pages are plain files with relative links, so the built folder also
opens straight from disk. Use `serve_site.py` to try the videos: it answers
a browser's request for part of a file, as GitHub Pages does, and without
that the act buttons cannot jump.

| What | Where |
|---|---|
| Pages, their order and what is still open | `site/site.yml` |
| Every source, with the link that was checked | `site/sources/*.yml` |
| Template, stylesheet, script, fonts | `site/templates/`, `site/static/` |
| The site's icon (drawn by the build) | `tools/sitegen/favicon.py` |
| The measurements behind the evaluation pages | `site/data/sw2_2026-12-20/` |
| Each device's maker and model, and its settings spelled out | `site/data/sw2_2026-12-20/devices.yml` |
| The evaluation and reference pages | `blogs/evaluation/`, `blogs/reference/` |
| The comparisons on real tapes: their pages | `blogs/tape_comparison/` |
| Which recordings of the home tape are shown, and how each was made | `site/data/tape_clip04/recordings.yml` |
| The same for the commercial tape | `site/data/tape_twister/recordings.yml` |
| The tool that makes their clips and freeze frames | `tools/tape_media.py` (`--tape twister` for the commercial tape) |
| The build | `tools/sitegen/` |

An article cites a source as `[@key p.8]`; the build numbers it, links it
to the page where the host allows, and stops on a key it does not know. No
measured figure on an evaluation page is typed by hand: each is looked up in
the data when the site is built. A device is named there by its maker and
model, and each name opens a small box with the settings of that capture;
"Device settings in each capture" says what each control does, from the
device's manual where one was found, and "The effect of each setting, one at
a time" gives the figures of recordings that differ in one setting
(`tools/sitegen/eval_extract.py --settings` copies them from the owner's
report on all the recordings of the chart).

The comparison on a home tape shows the left edge of the picture, widened
and slowed, for any two recordings side by side. The comparison on a
commercial tape shows the whole picture: four decks on one page, one deck
through a set of processors on another, with freeze frames of chosen
moments stored without loss. A third page has what was counted in those
recordings as they were captured: how much of each is cut off at black and
at white, and where its picture sits between the two
(`tools/tape_media.py --tape twister --clipping` copies the figures from the
owner's table). The home tape has such a page as well, which also
sets each path with the deck's own corrector off beside the same path with
it on (`tools/tape_media.py --clipping`). Each row of a tape's
`recordings.yml` has a switch, `use`, that puts a recording in or leaves it out;
`tools/tape_media.py` then makes what is missing, and
`tools/tape_media.py --list` shows how every file name is read.

## Roadmap

Three chapters, each one video with an article and a narration script:

1. **How a television draws a picture** (done). One dot, voltage is
   brightness, timing is position, sync pulses, two sweeps, two fields.
2. **Why videotape playback wobbles** (done). Why video needs a spinning head, the
   slanted stripes it lays down, one field per stripe, and what tape speed,
   drum speed and stretch do to the moment each line arrives. It opens with
   "why spin the heads" and closes with what a late line does on the screen
   from chapter 1, so no separate bridging chapter is needed.
3. **The time base corrector (TBC)** (done). A late line cannot be hurried, but any
   line can be made to wait: every line goes into a store and leaves on a
   steady beat. A slip bigger than the store's reserve gets through; a bigger
   store rides it out. A gap where the tape lost the signal is patched from
   the line before. What a corrector mends (timing, and gaps) and what it
   cannot (a noisy picture).

Appendices go further than a newcomer needs. Each is a video of its own with
an article and a narration script, and has a row in the index above:

| | Appendix | Status |
|---|---|---|
| A | Kinds of time base corrector (TBC), by the size of the store: a sliver of a line, a few lines, a whole field or frame, and software that corrects a whole capture after the fact | done |
| B1 | Color and brightness on one wire: color in the composite signal, and the problem of getting it back out (Y/C separation) | done |
| B2 | Color and brightness, comb filters: separating color from brightness with one line, with neighboring lines (2D), with neighboring frames (3D), and adaptively | done |
| B3 | Color and brightness, S-Video: keeping brightness and color on separate wires | done |
| C | Broadcasting the signal: carriers, channels and what is inside one | done |
| D | Color-under: how a home video recorder shifts the color down to fit on tape | done |

B1 to B3 are one subject in three steps and are watched in order. Until
2026-12-25 the appendices were lettered A to F; the prompts and project
plans of that time keep those letters.

A note on names. "Line", "2D", "3D" and "adaptive" are terms for comb
filters, the circuits that separate color from brightness (appendix B2). Time
base correctors are told apart by how much they can store (appendix A). The
two are often built into one box, which is why the terms get mixed up.

## Setup

```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/python -m pytest -q
```

System tools needed: ffmpeg, cairo and pango (for Manim), the Noto Sans font,
and poppler plus tesseract if you rebuild the reference index.

## Making the videos

```bash
./venv/bin/python viz/crt_illustration.py --help             # every option
./venv/bin/python viz/crt_illustration.py --quality draft    # whole video, small and quick (about a minute)
./venv/bin/python viz/crt_illustration.py --jobs 3           # whole video at 1080p60
./venv/bin/python viz/crt_illustration.py --act 3 --stills-only   # one act, stills only, for checking layout
./venv/bin/python viz/crt_illustration.py --pace 1 --quality medium   # a brisker cut, to compare paces
./venv/bin/python viz/crt_illustration.py --act capstone --lines 13 --hz 0.25

./venv/bin/python viz/helical_scan.py --help                 # chapter 2 takes the same options, plus the fault sizes
./venv/bin/python viz/helical_scan.py --jobs 3               # whole video at 1080p60
./venv/bin/python viz/helical_scan.py --act 5 --drum 0.7 --stretch 2 --quality medium   # milder or wilder faults

./venv/bin/python viz/time_base_corrector.py --help          # chapter 3: the same options, plus the sizes of the stores and of the slip
./venv/bin/python viz/time_base_corrector.py --jobs 3        # whole video at 1080p60
./venv/bin/python viz/time_base_corrector.py --act 4 --bigger 4 --slip 1.2 --quality medium   # a bigger store, a bigger slip

./venv/bin/python viz/comb_filters.py --help                 # every appendix takes the same options, plus a few of its own
./venv/bin/python viz/comb_filters.py --jobs 2               # whole video at 1080p60
```

Two settings govern how a video feels. `--hz` is how fast the demonstration
itself runs (default 0.5: a line every two seconds). `--pace` is how long each
sentence, card and idea stays on screen (default 1.5; 1.0 is brisk, 2.0 is
leisurely). A pace that is not the default is added to the file name, so cuts
can be compared side by side. The picture never pauses while it is on screen:
captions change over it.

**For YouTube.** Each video ends, in the copy made for uploading, with a
card that names its article, gives the site's address and a QR code to the
article, and says which video is next. The finished videos themselves are
left as they are.

```bash
./venv/bin/python viz/end_card.py --video comb --stills-only --quality medium   # one card as a still, to look at
./venv/bin/python viz/end_card.py --jobs 3      # every card, each joined to its video (about 2 minutes)
./venv/bin/python tools/youtube_meta.py         # each video's title, description with chapters, and end screen notes
```

The files go to `/wintmp/analog_video/blog/youtube/<video>/`:
`<name>_with_end_card.mp4` is the one to upload, `title.txt` and
`description.txt` are what to type and paste, and `end_screen.txt` says what
to put where on YouTube's end screen. Once a video is uploaded, its id goes
in `site/site.yml` (`youtube:` on its page) and `youtube_meta.py` is run
again, so that every description links the uploaded videos.

Chapter 2 also lets you size each fault it demonstrates: `--drum` (the drum's
speed while it runs slow, default 0.5), `--tape` (the tape's speed while it
runs fast, default 2), `--stretch` (default 1.5) and `--wobble` (how early or
late a line may be, as a share of a line, default 0.12). They are deliberately
huge so that the effect can be seen.

Chapter 3 has `--store` (lines of store in the first corrector, default 1),
`--bigger` (in the second, default 3), `--slip` (how far behind the tape
falls, in lines, default 0.8) and `--wobble`. The slip must be more than the
small store can make up for and less than the bigger one can; the script
refuses anything else and says what would work.

## How it is built

```
viz/<name>.py                 one animation: scenes plus a command line (--help prints the file header)
viz/<name>_prompt.txt         the request it was built from
viz/<name>_project_plan.md    its design: storyboard, layout grid, model, checks; ends with what changed while building
viz/avlib/                    shared library
    ntsc.py                   real NTSC numbers, cited to the standard
    raster.py                 the signal and the beam as pure functions of one clock
    tape.py                   the tape machine on the same clock: drum, tape, stretch, what comes off the tape
    tbc.py                    a store between the tape and the television: what waits, what leaves, and when
    style.py, layout.py, tape_layout.py, tbc_layout.py    palette, type, and the grids every panel sits on
    crt.py, charts.py, table.py, tape_panels.py, tbc_panels.py, overlay.py, stage.py    the panels and cards
    scene.py                  the scene engine: captions, cards, beats, "run until the next landmark"
    tape_scene.py             what the two tape chapters' scripts share: the deck, the everyday wobble, the television's stage
    production.py             command-line plumbing, rendering acts side by side, joining them
    narration.py              builds a narration script from a video's timing file
    qa.py                     layout lint, stills, contact sheets
tests/                        model invariants, alignment between panels, layout lint, command line
blogs/<topic>/                article.md, script.md, and build_script.py, which writes script.md
blogs/evaluation/, blogs/reference/    the website's other pages
blogs/tape_comparison/        the comparison of recordings of a real tape
site/                         the website: pages and order (site.yml), sources, template, the evaluation's data
tools/sitegen/                the website's build: citations, placeholders, charts, tables from the data
tools/build_site.py, serve_site.py, check_links.py, publish_site.py    build, preview, link check, publish
tools/tape_media.py           the tape comparison's clips and freeze frames
viz/end_card.py               the card at the end of each video, joined to the copy for YouTube
tools/youtube_meta.py         each video's YouTube title, description, chapter list and end screen notes
tools/docs_index/             scripts that build the reference index
docs/reference_index.md       how the reference index is organised
```

Three rules keep the pictures honest:

- **One clock.** Every moving thing on screen is computed from a single model
  time. Panels that share an axis share one mapping object, so a peak in one
  panel is level with the same peak in the next.
- **Numbers come from the references.** Signal proportions are constants in
  `viz/avlib/ntsc.py`, each cited to a page of SMPTE 170M-2004. Each article
  ends with a table of the real numbers and the page each came from.
- **Looked at, not just tested.** Every story beat writes a still and is
  checked by an automatic layout lint (text size, overlaps, safe frame) and
  then by eye.

## Reference index

The source documents (standards, manuals, textbooks) and a page-level index of
them live in `/wintmp/analog_video/docs/`. Start at `_index/INDEX.md` there.
See [docs/reference_index.md](docs/reference_index.md).

## License

MIT, for the code, the articles and the videos alike. See [LICENSE](LICENSE).
Passages quoted from the cited sources, and the Snell & Wilcox test chart
that appears in the evaluation's pictures, belong to their owners.
