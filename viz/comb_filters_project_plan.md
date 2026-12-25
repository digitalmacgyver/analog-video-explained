# Appendix C: comb filters. Implementation Plan

> **The appendices were relettered on 2026-12-25.** This video is now appendix B2; it was C when this plan was written. B, C, D, E and F became B1, B2, B3, C and D. The text below is a record and keeps the old letters.

> **For whoever picks this up:** the task list near the end is kept up to date in the same commits as the work. A ticked box means the thing is done, tested and committed. Work top to bottom.

**Goal:** One video, with article and narration script, that picks up where appendix B ("Color on one wire") stops. A television that takes color out of the signal the simple way paints fine stripes in false color and leaves dots where colors meet. This video shows the cure, a comb filter, in the four kinds an engineer names: comparing one line with the next, comparing with the lines above and below (2D), comparing with the picture before (3D), and choosing between them spot by spot (adaptive).

**Architecture:** The same shape as appendix B, and built on it. New pictures that change down the screen and from one picture to the next, the signal they make, and four comb filters are pure functions of the one clock (`avlib/comb.py`, on top of `avlib/color.py`). New panels only draw what the model says (`avlib/comb_panels.py`, on the grid in `avlib/comb_layout.py`, which starts from `avlib/color_layout.py`). Scenes only say what happens (`viz/comb_filters.py`, from `avlib.color_scene.ActScene`). Nothing that already exists is edited: appendix D is being built from the same color modules at the same time.

**Tech stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/comb_filters_prompt.txt` (the author's request, how it was read, and the design direction; its sections 2 and 5 are decided), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global constraints

- Audience: someone who has just watched appendix B. No signal theory, no electronics. One idea per act, shown before it is named. On screen: ripple, brightness, taken as brightness, taken as color, false color, dots, alike, neighbor. "Line comb", "1D", "2D", "3D" and "adaptive" appear only after the thing has been shown, as the names an engineer uses. Never in a caption: luma, chroma, subcarrier, phase, bandpass, notch, spatial, temporal, correlation. The article names each once, in an aside.
- "Line, 2D, 3D, adaptive" are kinds of comb filter. Nothing here calls any of them a kind of time base corrector, says a 3D comb looks ahead to fix timing, or says a comb adds detail that was not sent.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article comes from the reference index and is cited below to document and page, or to slug and saved file for a web source.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and must hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- A fault that is shown comes out of the model: the dots at an edge, the false color on stripes and the mess behind movement are what the comb models make of the toy signal, and are tested with exact numbers.
- **Flash safety** (WCAG 2.x, criterion 2.3.1; `tools/qa/flashes.py`). Nothing flashes more than three times in any one second over more than a small part of the frame. A point of a toy screen brightens once each time the dot repaints it and fades once in between, so a screen run at P pictures a second makes P flashes a second there, whatever is painted; and a comb's fault that differs from one picture to the next (false color, the mess behind movement) swaps P times a second. The series' screens now lengthen their shutter as they speed up (`avlib.crt.held`), holding a whole picture from 2.5 repaints a second. This video's pay-offs run at two pictures a second: under the limit on both counts, and slow enough that the sweep of the dot can still be seen, so nothing stands still. A test drives each fast run through the flash check, and the finished file is checked too.
- A steady picture at full speed is the same on every frame: screens run slowly enough for the sweep of the dot to be seen. No still lands on a line of vertical sync.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 15`, `--ripples 36.5`. American spelling in everything a viewer or reader sees.
- Output goes to `/wintmp/analog_video/blog/comb_filters/`; keep `./media` small; commit at milestones; never push.
- No existing file is edited. Anything needed from a shared module is wrapped or subclassed here.

## Review focus

1. What a television "paints" is always computed from the signal on the wire, never from the picture that was sent. Each comb's own measure of "alike" uses the signal alone.
2. The ladder is honest in both directions: each comb is exact where the story says it is (to rounding), and wrong where the story says it is wrong, by amounts the tests pin down.
3. The plots of one line share one axis, and the dot on the small screen is at the pen's place in the line at every moment it is lit. The marks for "the line it is compared with" sit on that line of the screen.
4. `--hz` and `--pace` far from the defaults, `--lines` 9 and 17, `--ripples` at both ends, `--step` at both ends: no caption cut short, every still lint-clean, every still of a fault taken with the dot on the line that shows it.
5. Nothing stands still except behind the one full-screen card, and nothing flashes more than three times a second.

## Design

### The story

"The signal was built with a clue in it. The ripple turns upside down from one line to the next, and from one picture to the next. Whatever is the same in both is picture; whatever turned over is color."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | where appendix B stopped: false color on fine stripes, dots where colors meet; a television that compares lines paints neither | chapter 1's screen, appendix B's last picture painted the simple way; a lamp moves from "the simple way" to "a comb filter" and the picture comes clean as the dot repaints it |
| 1 · The clue in the signal | 227½ ripples to a line: because of the half, the ripple on the next line is upside down while the picture is nearly the same. Add two lines and the ripple cancels; take one from the other and the brightness cancels. A comb filter working a line at a time: a line comb | the picture sent; this line's signal drawn over the line before it; a close-up of the two ripples, mirror images; their sum; their difference; then the simple way's picture beside the line comb's |
| 2 · Where two lines differ | at the top and bottom edge of a patch of color the two lines are not alike: half the ripple is left in the brightness (dots) and half the color is lost. The cure: look at the line after as well, and lean on whichever is more alike. A 2D comb | the same picture with the colored patches cut short; the dot on a patch's top line, the line before gray; rings on the screen show which neighbor is leaned on; the line comb's picture beside the 2D comb's |
| 3 · Back in time | stripes that lean are different on every line, so no neighbor is alike and the false color is back. One more place to look: the same spot one picture earlier, where the ripple is upside down again (a picture has an odd number of lines, 525). If nothing moved, adding and subtracting two pictures is perfect. A 3D comb | leaning stripes; this line over its most alike neighbor (they do not match); this line over the same line one picture before (they do); the 2D comb's picture beside the 3D comb's |
| 4 · When something moves | where something moved, this picture and the one before are not alike, and the 3D comb leaves a mess that trails the movement | the colored patches slide across the stripes and back; the picture sent beside what a 3D comb paints from it |
| 5 · Spot by spot | a good comb decides spot by spot: still, the picture before; moved, the neighboring lines; where even those are not alike, the simple way. An adaptive comb. The names count directions. Two doors out: all of it needs steady timing (part 3), and none of it is needed if brightness and color never share a wire (appendix D) | a map of which way was used at each spot, with a key, beside the picture an adaptive comb paints; a card of the four kinds and their names |

Changes of order from the brief's starting list: its item 1 (where appendix B left it) is the opening rather than an act, because the picture says it at once; the cure for the line comb's failure (its item 3) is one act with the failure, so the fault and the fix are seen on the same picture.

### The miniature and its sources

All from `/wintmp/analog_video/docs/_index`. Page numbers are PDF pages; a web source is cited to its slug and the saved file. Every quote was checked against `docs/<slug>/pages/pNNN.txt` or the fact's entry in `docs/decode_projects/facts.json`.

| Fact | The real thing | The toy | Source |
|---|---|---|---|
| Ripples to a line | "227.5 subcarrier cycles per video line" | 36½ (`--ripples`) | `smpte_170m` p.8 |
| The ripple turns over every line | "there are 227.5 subcarrier cycles per horizontal line, so subcarrier phase reverses every line" | the same, exactly: tested | `gvg_ntsc_studio_timing` p.24 |
| Lines to a picture | "525 lines per frame, 2:1 interlace" | 15 (`--lines`), in two fields as in part 1 | `smpte_170m` p.8 |
| The ripple turns over every picture | "with 525 lines per frame, there are 119437.5 subcarrier cycles each frame. This causes subcarrier phase to reverse every frame." | 15 × 36½ = 547½: the same, tested | `gvg_ntsc_studio_timing` p.24 |
| Comparing lines | "Because the phase of the chroma signal changes by 180 degrees from line to line, subtracting two adjacent lines that contain the same information will give you just the chroma signal." "The delays needed are of one line period." | `comb.LineComb`: half the sum is brightness, half the difference is color | `decode_projects` (39_src_ld-chroma-decoder_comb-cpp.md); `engineer_guide_encoding_decoding` p.38 |
| Lines are compared within a field | line combs "work by correlating information in adjacent lines within video fields" | the toy is interlaced, so "the line before" is the next row but one up the screen | `composite_decoder_wp` p.5 |
| Where the line comb fails | "vertical transitions in the picture can cause artefacts such as 'hanging dots'"; "uncancelled chroma breaks through onto the luminance signal and causes dots at vertical transitions" | patches of color with a top and a bottom edge | `composite_decoder_wp` p.5; `engineer_guide_encoding_decoding` p.40 |
| The 2D comb | "The 2D decoder is an adaptive 3-line decoder that uses a heuristic to combine information from adjacent lines within a single field." | `comb.Comb2D`: the lines above and below, each trusted as far as the lines around it say it is like this one | `decode_projects` (22_ld-decode-tools_docs_ld-analyse.md) |
| When no line is alike | "In practical line combs, it is necessary to revert to simple Y/C separation when comb mesh failure occurs." | where neither neighbor is alike, `Comb2D` uses the simple way | `engineer_guide_encoding_decoding` p.40 |
| Fine detail that leans | with a field comb "the cross color on diagonals is reduced" (so a line comb has it) | stripes that lean an eighth of a pair a row (`comb.LEAN`) | `composite_decoder_wp` p.5 |
| The 3D comb on a still picture | "frame-comb filtering can actually provide perfect decoding but only if there is no movement"; "A frame comb takes a still picture's chroma exactly (NTSC's subcarrier inverts from one frame to the next)" | `comb.FrameComb`: half the sum and half the difference of this picture and the one before | `composite_decoder_wp` p.5; `decode_projects` (44_src_decode-orc_ntsc3d-comb-h.md) |
| The 3D comb on a moving one | "This will produce horrible results for moving images, but essentially perfect output for a still image"; "With still images separation is perfect. However, even the slightest image motion will result in cross effects and blur." | the patches slide `--step` of the width each picture | `decode_projects` (22_ld-decode-tools_docs_ld-analyse.md); `engineer_guide_encoding_decoding` p.36 |
| The adaptive comb | "temporal-comb filters need to be switched off if there is movement. The alternative would be to use line comb filters. If the line-comb filter has a problem, typically in the case of sharp, vertical changes in color, then a simpler low-pass filter can be used."; "Each pixel is then individually considered" | `comb.AdaptiveComb`: still, the picture before; else `Comb2D`, with its own fall-back | `composite_decoder_wp` p.5 |
| The same, in software | "Motion adaptive: a frame comb against the neighbouring frames where the picture is still ...; elsewhere a 2D line comb" | the same order of preference | `decode_projects` (25_decode-orc_docs_chroma-decoder-guide.md) |
| The switch can show | "The switch between operating modes can be visible in an adaptive filter. It is particularly noticeable on moving objects" | false color on the leaning stripes just behind the moving patches | `engineer_guide_encoding_decoding` p.40 |
| The names | "1D/2D/3D NTSC ... Chroma-Decoders (Comb-Filter)"; "The 1D decoder is a simple notch filter" | the card in act 5 | `decode_projects` (01_vhs-decode_wiki_home.md, 22_ld-decode-tools_docs_ld-analyse.md) |
| It needs steady timing | "Line and field based separation cannot be used on PAL or NTSC signals unless they are perfectly stable. Unstable signals such as from colour-under VCRs can only be separated with a notch filter."; "Chroma decoding cannot correct ... poor time-base correction" | one caption | `engineer_guide_encoding_decoding` p.36; `decode_projects` (25_decode-orc_docs_chroma-decoder-guide.md) |
| Two wires | "A choice of Y/C input can help maintain the quality if the VTR is equipped with an S-VHS connector or equivalent Y/C feed." | one caption | `composite_decoder_wp` p.2 |
| Half a ripple at an edge (added 2026-12-22) | the sum of a plain line and a colored one carries "a chrominance ripple thereon having an amplitude C/2" | the line comb's error at an edge is half the ripple: tested | `web_comb_filters` (01_us_patent_4845547_non_linear_comb_filter.md) |
| Picking a neighbor (added) | "an adaptive filter which selects the line above or the line below for combining with the line of interest in accordance with the color transitions about the line of interest" | `comb.Comb2D` | `web_comb_filters` (01) |
| A frame comb, still and moving (added) | "For still pictures, luminance and chrominance separation is substantially perfect."; under movement "dual images in the areas of image feature motion"; the line comb's share "varies from zero for no motion to one for a large degree of motion" | `comb.FrameComb`, `comb.AdaptiveComb` and its smooth weights | `web_comb_filters` (02_us_patent_4617589_adaptive_frame_comb_filter.md) |
| The names on things you can buy (added) | "Supports 3D Y/C Separation, or 2D 5-Line (5H) Adaptive Comb and Chroma Trap Filter"; the same list has "Line-Based Time Base Correction (TBC)" as a feature of its own; a television's menu item "3D Y/C filter" | the article only | `web_comb_filters` (03_ti_tvp5160_product_page.md, 05_panasonic_plasma_tv_manual_3d_yc_filter.md) |
| Why "comb" (added) | the ideal response is a row of "teeth" | the article only | `engineer_guide_encoding_decoding` p.37 |
| Pictures a second (added) | "NTSC, 525 lines, 59.94 fields, 2:1 interlace" | the pay-offs run at two pictures a second | `smpte_170m` p.1 |

### The model (`avlib/comb.py`), all in line periods and IRE units

- `Film(rows, frames, row_of)`: what is sent. For each picture of a loop of `frames` pictures and each row of the screen, a `color.ColorPicture` (patches across the width). `still_film(picture, rows)` is one of appendix B's pictures on every row. `patch_film(cycles, rows, lean, path)` is appendix B's `detail` picture with its green and magenta patches cut to the middle half of the rows, its stripes leaning `lean` pairs a row, and the patches at `path[f]` of the width to the left in picture `f`.
- `MovingRaster(lines, film)`: part 1's `MiniRaster` (the scan, the two fields, the glow) with a signal level that follows the film.
- `MovingSignal(lines, film, cycles)`: a `color.ColorSignal` whose picture depends on the row and the picture number. Everything else (the burst, `wave`, `composite`, `rgb`, `vertices`) is appendix B's. `repeat` is the film's loop, doubled if the ripple needs it.
- The combs, each a `color.Separator` (so `brightness`, `color_part`, `ripple`, `rgb`, `vertices` are appendix B's), each also answering `weights(tau)` (how much each way was used) and `offset(tau)` (which line it is compared with):
  - `LineComb`: half the sum of this line and the line before is brightness, half the difference is color. The first line of each field has no line before it and uses the line after.
  - `Comb2D`: the line above and the line below. Lines next to each other carry the ripple opposite ways up, so they cannot be compared directly; lines two apart carry it the same way up and can. The line above is trusted where the lines above and below are alike (this line is in the middle of something), or where this line is like the one two above (it is the last line of something); the line below likewise. What neither can vouch for goes to the simple way. All of it is worked out from the signal alone, over one ripple at a time; "alike" is a mean difference under 1 IRE, "not alike" over 5, smooth in between.
  - `FrameComb`: the same spot one picture earlier, always.
  - `AdaptiveComb`: where this spot is as it was two pictures ago (the nearest picture with the ripple the same way up), `FrameComb`; elsewhere `Comb2D`.
  - Each comb also says what it held a moment against: `compared(tau)` (how far away) and `other(tau)` (the signal there), for the plot that draws the two lines over each other.

Why 15 lines and an eighth: with 13 lines the first line of the second field, which a line comb must compare with the line after it, was the top row of the patches, so the line comb's fault and the first-line rule were tangled together; 15 lines gives four plain rows above and below the patches and three lines of patch in each field. With stripes leaning a quarter of a pair a row, the lines above and below a line are identical (two rows of a field are half a pair apart), and a comb that trusts them is fooled rather than left without a neighbor; at an eighth no line within two is alike, and the 2D comb falls back to the simple way, as the brief's story has it.

### Layout (`avlib/comb_layout.py`; frame, margins, title and caption band as every chapter)

```
 Comb stage (the arithmetic, slow)                              Pair stage (the pay-off, two pictures a second)
 title                                                          title
 "Picture sent"      "This line, and the line before"           "Comparing with the line before"   "Comparing with the lines above and below"
 +----------+        +------------------------------+           +---------------------------+     +---------------------------+
 | screen   |        | TWO  two lines, one axis      |           |                           |     |                           |
 +----------+        +------------------------------+           |  LEFT                     |     |  RIGHT                    |
 "The ripple,        "The two added: taken as brightness"       |                           |     |                           |
  up close"          +------------------------------+           +---------------------------+     +---------------------------+
 +----------+        | SUM                           |             key (act 5: which way was used at each spot)
 | MIRROR   |        +------------------------------+
 +----------+        "One taken from the other: taken as color"
  key                +------------------------------+
                     | DIFFERENCE                    |
                     +------------------------------+
 caption                                                        caption
```

- The comb stage is appendix B's separation stage: same boxes, same shared time axis for the three plots. The top plot's heading is its legend: "This line" in the signal's amber, the line compared with in a new teal (`comb_layout.OTHER_LINE`), which is also the color of the ring on the screen and of the neighbor's ripple in the close-up.
- The close-up shows this line's ripple, the ripple of the line it is compared with, and (for a comb that simply adds the two) half their sum, drawn as the television sees them (against its own ripple), so they stand still.
- The pair stage has two large screens. Several panels can share a box; a scene shows one at a time and cross-fades.
- The opening uses chapter 1's screen box and title block, with a pair of lamps, as appendix B's does.

### Command line (`viz/comb_filters.py`)

`--lines` (odd, 15 to 63, default 15), `--hz` (0.5), `--pace` (1.5), `--ripples F` (a whole number and a half, 34.5 to 60.5, default 36.5), `--step F` (acts 4 and 5: how far the patches move from one picture to the next, as a share of the picture's width; more than 0, at most 0.1; default 0.08), `--act` (all, hook, 1 to 5, capstone), `--frames K` (pictures in the capstone, default 10: once across and back), `--quality`, `--out` (default `/wintmp/analog_video/blog/comb_filters`), `--media-dir`, `--jobs`, `--stills-only`. The capstone is act 5's stage running with no captions.

## File structure

```
viz/avlib/comb.py            Film, MovingRaster, MovingSignal, LineComb, Comb2D, FrameComb, AdaptiveComb
viz/avlib/comb_layout.py     boxes and shared axes for the two stages; this video's colors
viz/avlib/comb_panels.py     TwoLinePlot, Mirror, Screen (with its ring), Key, map_paint, the stage builders
viz/comb_filters.py          the acts and the command line
tests/test_comb.py  tests/test_comb_panels.py  tests/test_comb_filters_cli.py
blogs/comb_filters/          article.md, build_script.py, script.md, media -> the share
```

## Tasks

### Task 0: Plan

- [x] Read the project guide, the briefs, appendix B (script, plan, model, panels, tests, article) and the engine; look at finished stills.
- [x] Read the sources named in the brief; check every quote to be used against its page text.
- [x] Write this plan. Commit.

### Task 1: The model

**Files:** Create `viz/avlib/comb.py`. Test: `tests/test_comb.py`.

- [x] Step 1: Tests first, red. The toy has the clue: the ripple on the next line, and at the same spot one picture later, is exactly upside down. `Film`: rows and loop; `patch_film` has patches with a top and a bottom edge, stripes that lean, patches that move. `MovingSignal`: level and ripple follow the row and the picture; it repeats. `LineComb`: exact on a picture whose lines are alike (stripes included); at an edge its error is confined to the lines at the edge, and is half the ripple. `Comb2D`: exact at those edges; falls back to the simple way on leaning stripes. `FrameComb`: exact on a still picture, leaning stripes included; on a moving one its error is nonzero exactly where the picture changed. `AdaptiveComb`: equals `FrameComb` where the picture is still and `Comb2D` where it moved; its weights say so.
- [x] Step 2: Implement. Run green. Commit.

### Task 2: Layout and panels

**Files:** Create `viz/avlib/comb_layout.py`, `viz/avlib/comb_panels.py`. Test: `tests/test_comb_panels.py`.

- [x] Step 1: Tests first, red: boxes in the safe frame and clear of each other; the three plots hold one axis object and their pens are level; the plot of two lines draws the neighbor whole and this line up to the pen; the echo ring is on the neighbor's row at the dot's place; the close-up's two ripples are mirror images where the lines are alike and their sum is flat; the pair's screens paint what their separators say; the map paints the key's colors; new colors pass the contrast and color-blind checks; every stage lint-clean while it runs.
- [x] Step 2: Implement. Run green.
- [x] Step 3: Render one still of each stage, look at them at full and half size, fix what is wrong. Commit.

### Task 3: The acts and the command line

**Files:** Create `viz/comb_filters.py`. Test: `tests/test_comb_filters_cli.py`.

- [x] Step 1: Tests first (mirroring `tests/test_ntsc_color_cli.py`, kept lean), red: `--help` is the header and names every option; defaults; bad arguments refused with a reason; file names; a tiny real render has the promised length and format; every act lint-clean with every caption readable at three settings; forbidden words never appear in a caption and the engineers' names come after the thing; the clock never stands still; stills of a fault are taken on the line that shows it; every fast run passes the flash check (`flashes.flashing`, as `tests/test_flash_safety.py` does it).
- [x] Step 2: Write the acts. For each: `--act N --stills-only --quality medium`, look at the stills, fix. Commit as each act runs clean.
  - [x] hook
  - [x] act 1
  - [x] act 2
  - [x] act 3
  - [x] act 4
  - [x] act 5
- [x] Step 3: A 1080p60 render of the opening, which runs at speed throughout; frames around the change looked at; stall and flash checks run on it.

### Task 4: Final render and checks

- [x] Render 1080p60 to `/wintmp/analog_video/blog/comb_filters/` with `--jobs 2`. Commit.
- [x] Checks, each with its result written under "Checks" below: `ffprobe` frame count equals the timing file; `tools/qa/stalls.py`; `tools/qa/flashes.py`; every beat still read at full and half size.

### Task 5: Words

- [x] `blogs/comb_filters/article.md`, `build_script.py`, generated `script.md`, the `media` symlink. Every picture the article links to exists. Commit.

### Task 6: Finish

- [x] The three new test files with `tests/test_shared_scenes.py`, `tests/test_scene.py`, `tests/test_color.py`, `tests/test_color_panels.py`, `tests/test_ntsc_color_cli.py`, `tests/test_flash_safety.py` and `tests/test_flashes.py`. Fill in "Checks", "As built" and "Known loose ends". Commit.

## Checks

Run on 2026-12-22, on the finished file `/wintmp/analog_video/blog/comb_filters/comb_filters.mp4` and the code as committed.

- **Tests.** 211 passed, none failed, in ten files:
  - this video's three, 81 passed in 155 s: `tests/test_comb.py` 32, `tests/test_comb_panels.py` 20, `tests/test_comb_filters_cli.py` 29;
  - `tests/test_shared_scenes.py` 3, `tests/test_color_panels.py` 24, `tests/test_ntsc_color_cli.py` 26 and `tests/test_flash_safety.py` 11: 64 passed in 159 s;
  - `tests/test_color.py` 50, `tests/test_scene.py` 6 and `tests/test_flashes.py` 10: 66 passed in 13 s.
  The whole suite was not run: no file that existed before this branch was edited.
- **Layout lint.** 33 beats, no problem at any of them; the render printed no layout warning. 33 captions, none up for less than its reading time.
- **`ffprobe`.** h264, 1920 by 1080, yuv420p, 60 frames a second, 20,306 frames, 338.43 s (5:38.4), 47.3 MB. The timing file says 338.4333 s, which is 20,306 frames.
- **Stall check** (`tools/qa/stalls.py`). Eight still runs of 0.2 s or more, every one behind the closing card (310.5 s to the end). None with the stage in view.
- **Flash check** (`tools/qa/flashes.py`). "0 stretches flash more than 3 times a second over too large an area", exit 0. The opening alone, rendered at 1080p60 before the acts were finished, gave the same answer, and `tests/test_comb_filters_cli.py` puts each act's fast run through the same check (five acts, at the test's small size).
- **Stills read.** All 33 beat stills at half size, four to a sheet, and at full size: every act's pay-off, the three plots of act 2, the map and the closing card from this render, and the rest from the first render (the sheets of every act but act 2 are the same in both, pixel for pixel). Six frames across act 1's change from plots to screens (93.8 to 95.1 s) were read too: the plots fade out, the screens fade in, the dot keeps sweeping.
- **Two final renders.** The first (27 min 4 s with `--jobs 2`; 334.0 s, 20,041 frames) passed `ffprobe` and the lint, but the stall check listed three stretches of 0.48 s with the stage in view (at 94.0, 145.0 and 208.2 s): an empty stage between one set of panels and the next. It was not put through the flash check. After the fix ("As built") the video was rendered again (24 min 50 s) and every check above is of that second file.
- **Reference entry.** A script compared every quotation in the four pages kept as files with the text as fetched: 38 quotations, none missing. Each of the 21 facts' quotations was checked against its page. The fifth page (a television manual) could not be kept as a file and is marked medium confidence.
- **Disk.** Manim's `media/` in the worktree was removed after each render; the scratch files were removed at the end.

## Risks

- **The toy has few rows.** With 15 lines a patch of color is three lines tall in each field, so "the lines at its edge" are two thirds of it: the dots are plain to see, and so is the one clean line between them. Fewer lines tangle the edges with the first line of a field, so `--lines` starts at 15.
- **The toy is interlaced**, as the real signal is, so the line a comb compares with is two rows away on the screen. A ring on the screen marks it.
- **Dots are fine.** Half a ripple left in the brightness is a pattern about 26 pixels long on the large screens at 1080p, and 12 on the small one. The pay-off is on the large screens for that reason.
- **Screens at speed flash.** See "Flash safety" above: two pictures a second, tested on the panels and checked on the finished file.
- **Many panels on one stage.** An act's stage holds the comb stage and the pair stage at once, one of them hidden. A hidden panel does no work.

## As built

What changed from the plan above, and why.

- **Fifteen lines, not nine or thirteen; stripes that lean an eighth of a pair a row, not a quarter.** Both are explained under "The model". `--lines` therefore starts at 15, and "Review focus" item 4's "9 and 17" was tested as 15 and 21.
- **The 2D comb's rule looks at five lines.** Lines next to each other carry the ripple opposite ways up and cannot be compared as they stand, so the comb judges likeness from lines two apart: it trusts the line above if the lines above and below match, or if this line matches the line two above; the line below likewise. The brief asked only that it "lean on whichever is more alike"; this is the simplest rule found that does so from the signal alone.
- **Whole pictures run at two a second,** whatever `--hz` is (`fast_speed`). A steady picture at full speed stands still (the stall check), and false color that changes from one picture to the next flashes (the flash check). The speed was settled by a trial of the five pay-off stages at 1080p size before the acts were written: no flashing on any screen, and the least change from one frame to the next was 7 to 13 gray levels, so the dot is always seen sweeping.
- **Act 5 shows the 3D comb beside the adaptive comb first, and then puts the map where the 3D comb was.** The plan had the map from the start. The comparison is the pay-off of act 4's fault, and the map means more once the viewer has seen that the right-hand picture is the better one.
- **The still of the map is taken on the slide back** (`CombAct.sliding_back`), the one part of the loop in which all three ways are in use: the patches uncover leaning stripes that are new (so the picture before is no use) and lean (so the neighboring lines are no use). On the slide out the adaptive comb is all but exact and the map has no yellow in it.
- **Act 2 shows the fault and the cure on the same kind of line,** the top line of a patch (`CombAct.top`). The fault was first shown on the line under a patch and the cure on a patch's last line, where the 2D comb leans on the line above, exactly as a line comb does: the still did not show the new thing. It costs about four seconds of waiting for a top line to come round.
- **One stage hands over to the next in one stretch** (`CombAct.hand_over`). The first 1080p60 render had three half-second stretches of an empty stage, where the plots had faded out and the two large screens had not yet faded in; the stall check listed them. The two fades are now one stretch with the change-over in the middle, and the command-line tests report any stretch that begins or ends with nothing on the stage.
- **`--frames` defaults to 10,** one whole slide across and back, not 2.
- **Each act has a static `build(lines, ripples, step)`** that returns its signal, combs and panels. The scene calls it, and so do the tests (the flash test builds an act's panels without rendering the act).
- **An act starts its clock so that its first landmarks come without a wait** (`start_on`, `lead_line`): the slow acts want a particular kind of line (inside a patch, at its top), and the clock is started where that line is the next to come.
- **The opening says more than the storyboard's row:** after the cure is seen, two captions name it ("a comb filter: it compares each line of the signal with its neighbors") and say there are several kinds, each mending a fault of the one before. The viewer has the word and the shape of the video before act 1.
- **Caption reworded after the first render:** "If nothing has moved, the two pictures cancel exactly, fine stripes and all" became "If nothing has moved, the result is exact: no false color, fine stripes and all". Pictures do not cancel; the ripple does.
- **A reference entry was added,** `web_comb_filters` (two U.S. patents, a chip maker's two product pages, a television's manual page; 21 facts, topic `yc_separation`). The index already held everything on screen. The entry adds primary sources for what the toy does in acts 2 to 5 (half the ripple left at an edge; choosing the line above or below; a frame comb still and moving; changing over by degrees) and for the article's statement that "2D", "3D" and "adaptive" are on things one can buy, with time base correction listed beside them as a different feature. `build_index.py` was not run: it is to be run once after the merge.
- **Task 3's draft render of the whole video was skipped.** The opening was rendered alone at 1080p60 and put through the stall and flash checks; the rest went straight to the final render, which was then done twice (see "Checks").
- **The command-line tests were written before the script but first run after it existed,** so they were not watched failing on a missing module as the other two test files were. Each later change of behavior (the map's still, the empty stage, act 2's lines) was put in the tests first and seen to fail.

**Rendered again in part on 2026-12-25** (the author's changes to titles and letters, `site/prompt_2026-12-25_answers_3.txt` and `site/prompt_2026-12-25_editorial.txt`): the title became "Color and brightness: comb filters", the label Appendix B2, and the captions name B1 and B3. The opening and act 5 were rendered again at 1080p60 and joined with the other acts as they were: 20,311 pictures where there were 20,306: one caption is a little longer. The flash check reports nothing. Every still stretch the stall check finds is behind a card. Frames of the new title and of each changed caption were looked at, at full and half size. The video as it was is in `before_relabel_2026-12-25/` beside it on the share. The end card and the YouTube files were made again.

### Known loose ends

- **The adaptive comb is far from perfect on the slide back.** Over the whole loop its mean error in the brightness is 0.5 IRE against the 3D comb's 1.6, but on the four pictures of the slide back it is 0.7 to 1.6 against about 2.1: the strip of leaning stripes the patches have just uncovered is painted the simple way, in bright false color. It is honest (Watkinson, p.40: the switch "can be visible") and the caption says so, but a viewer may judge that picture no better than the 3D comb's. A toy whose stripes did not lean under the patches would flatter the adaptive comb; it was not built.
- **A moving picture shows each patch in two places on alternate rows.** The two fields of a picture are painted a quarter of a second apart at two pictures a second, and the patches move between them. A real set does the same, sixty times a second. It is in "Picture sent" too, so it is not taken for a fault of the comb, and the article says what it is.
- **The first line of each field has no line before it.** `LineComb` compares it with the line after. The half lines at the top right and bottom left of the picture are next to a blank half, and the line comb leaves a small colored smudge at their ends (a few pixels, in every picture it paints).
- **Large `--lines` make long waits.** The slow acts wait for a patch's top line, which comes round twice a picture: at 63 lines and the default speed that can be a minute under one caption. The help text says so.
- **Only the default cut has been through the flash check as a finished file.** The tests put every fast run through it at the default settings, and whole pictures run at two a second at any `--hz`. But a very large `--hz` also speeds the line-at-a-time plots, whose ripple turns over on every line: a cut made at an unusual speed should be put through `tools/qa/flashes.py` before it is shown.
- **The screens are not optimized.** A frame of two large screens takes 0.14 to 0.2 s to draw; the whole video takes 25 to 27 minutes to render with `--jobs 2`.
- **The television manual page in the reference entry** was read through a fetch tool and could not be kept as a file (medium confidence). No video recorder's own menu or brochure naming a "3D" comb was found on a page that could be checked, so the article says "the chips inside televisions and recorders" and "television menus", not "video recorders".
- **The README's row and the project guide's lines for this video**: closed at the merge (2026-12-22). Both are written, the `blogs/comb_filters/media` symlink is made in the main checkout (git ignores it; the README gives the command), the reference index is rebuilt with `web_comb_filters`, and the finished file passed the flash and stall checks again there.
