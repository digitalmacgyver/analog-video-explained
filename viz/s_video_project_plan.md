# Appendix D: S-Video. Implementation Plan

> **The appendices were relettered on 2026-12-25.** This video is now appendix B3; it was D when this plan was written. B, C, D, E and F became B1, B2, B3, C and D. The text below is a record and keeps the old letters.

> **For whoever picks this up:** the task list near the end is kept up to date in the same commits as the work. A ticked box means the thing is done, tested and committed. Work top to bottom. The session that started this can be cut off without warning, so "As built" at the very end always says where things stand.

**Goal:** One video, with article and narration script, that shows a newcomer why a color picture carried on one wire comes out damaged (brightness and color are added together, and the television has to guess them apart again), and how S-Video sidesteps the guess by never adding them: two wires in one cable, one for brightness with the sync pulses, one for the color ripple with its burst.

**Architecture:** The same shape as appendix B, which this video continues. The model (`avlib/svideo.py`) wraps appendix B's `ColorSignal` and `Separator`s: the two signals before they are added, their sum, the adding as something that can be watched, a television whose feed changes at a set moment, and a picture that went through one wire before it was put on two. New panels only draw what the model says (`avlib/svideo_panels.py`, on the grid in `avlib/svideo_layout.py`). Scenes only say what happens (`viz/s_video.py`, acts built on `avlib.color_scene.ActScene`). Nothing that already exists is edited: appendix C is being built from the same color modules at the same time.

**Tech stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/s_video_prompt.txt` (the author's request and the design direction; its section 4 is decided), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global constraints

- Audience: someone who has just watched appendix B. No electronics. One idea per act, shown before it is named. On screen the two wires are "brightness" and "color". "Y" and "C" are given once, as the letters printed on equipment; "S-Video" is the name of the plug and cable; "composite" is given once as the name of the one-wire signal. Never in a caption: "luma", "chroma", "subcarrier", "phase", "bandwidth", "crosstalk".
- Never said, because it would mislead: that S-Video is digital; that it carries more picture than was recorded; that it improves a tape's own quality; that the two wires carry red, green and blue.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article is cited below to a document and page of the reference index, or to a web source saved under the slug `web_s_video`.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- Appendix B's colors for appendix B's things: amber for the signal on one wire, white for brightness, `color_layout.COLOR_PART` for color. Any new color is checked for contrast and for color-blind viewers.
- Flash safety (added to the brief on 2026-12-22): nothing may flash more than three times in a second over more than a small part of the frame. Screens run slowly; the opening never runs faster than two pictures a second, whatever `--hz` says. The finished video is checked with `tools/qa/flashes.py`.
- A render is not done until it has been looked at, at full and half size.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 9`, `--ripples 36.5`. American spelling.
- Output goes to `/wintmp/analog_video/blog/s_video/`; keep `./media` small; commit at milestones; never push.

## Review focus

1. What each television paints comes out of the model. The one-wire picture is what `SimpleSeparator` makes of the sum; the two-wire picture is what `TwoWires` makes of the pair; the picture that was on one wire first is what a two-wire television makes of the simple separator's two outputs. None of it is drawn in.
2. The one-wire signal is exactly the sum of the two. The brightness wire has the sync pulses and no ripple; the color wire has the burst and no sync.
3. The adding is one continuous family of curves, a pure function of the clock: the ripple's own flat line bends onto the brightness as the two slide together, and ends as exactly the sum.
4. The three lanes share one time axis object and one scale of signal size, so a moment of signal is at the same place across in each, and a ripple is as tall in each.
5. `--hz` and `--pace` far from the defaults, `--lines` 5 and 13, `--ripples` at both ends: no caption cut short, every still lint-clean, every announced change after its words.
6. Nothing stands still; nothing flashes.

## Design

### The story

"The two were only ever added together to fit on one wire. Leave them apart, and the television has nothing to guess."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | the same picture that defeated appendix B's television comes out clean down a different cable | chapter 1's screen painting the picture of fine stripes and two colors about once a second, with false color; a pair of lamps, "One wire" and "Two wires"; the lamp moves and the dot repaints the picture clean |
| 1 · Added together | a color picture starts as two signals, brightness (with the sync pulses) and color (a ripple, with its burst); to travel on one wire they are added; the sum's name is composite video | the picture sent; three lanes on one time axis: brightness on top, color at the bottom, and in the middle the one wire, into which a copy of each slides until they are the sum |
| 2 · Guessed apart | the far end gets only the sum and has to guess the two apart; the simple way takes fine stripes for color and leaves ripple in the brightness (appendix B, in brief) | the two originals fade away, leaving the sum; the television's two guesses arrive in the lanes above and below it, each over a thin line showing what was sent; the picture painted, with false color and dots |
| 3 · Two wires | the adding was only for the sake of the one wire (or the one channel); a cable between two boxes can hold two wires, so the two are never added; one wire has brightness and sync, the other color and burst; the television has nothing to pull apart | the middle lane and the guesses go; the lanes are now the two wires; the picture painted is repainted, row by row, without false color or dots |
| 4 · The plug | four pins, a signal and its return for each of the two; the letters Y and C; the sizes of the two signals; and what has not changed: the color is still a ripple told by its timing | the plug drawn between the two wires' lanes, its four pins named; a note of size on each lane |
| 5 · Side by side | one wire and the simple way against two wires, on the same picture; two wires cannot undo an adding that already happened; where it earns its keep (a recorder keeps the two apart on its tape: appendix F) | two large screens painting in step; then the right-hand one is handed a picture that was on one wire first, and matches the left; then back |

Changes from the brief's starting list: its item 6 (the plug) comes before the side-by-side, so that the video ends on the painted pictures and on the door to appendix F. Its item 4 is split: "the color is still a ripple" is said over the color wire's lane, where the ripple and its burst can be seen (act 4), and "it cannot undo a mixing" is shown on the large screens (act 5).

Screen title: **"S-Video: color on a wire of its own"** (the working title was "S-Video: two wires in place of one"; this one answers appendix B's "Color on one wire"). Subtitle: `Analog video from the ground up · Appendix D`.

### The miniature and its sources

From `/wintmp/analog_video/docs/_index` unless marked "web", which is the entry `_index/docs/web_s_video/` made for this video (pages as read in `web_sources/web_s_video/`). Page numbers of index documents are PDF pages.

| Fact | The real thing | The toy | Source |
|---|---|---|---|
| The sum, and its name | brightness and color added on one wire: "composite video" | the middle lane; "composite" said once | `engineer_guide_encoding_decoding` p.5; `smpte_170m` (title) |
| The guess goes wrong | "Ideal separation is impossible and there is always some crosstalk." | `color.SimpleSeparator` on the sum (appendix B's act 4) | `engineer_guide_encoding_decoding` p.34, p.35 |
| Two wires | "2-wire (Y/C)" systems; "an S-VHS connector or equivalent Y/C feed" | `color.TwoWires` on the pair | `tek_ntsc_video_measurements` p.40; `composite_decoder_wp` p.2 |
| What each wire carries | "a Y-signal, consisting of luminance + blanking + sync, and a C-signal, the same as the modulated chrominance signal of the composite video signal" | brightness wire: part 1's signal with sync and no ripple; color wire: the ripple with its burst and no sync | web: IEC 60933-5:1992, abstract (file 01) |
| Why it helps | the two "can be input through this connector, eliminating the interference between the two signals, which tends to occur in a composite video signal" | the two televisions side by side | web: Sony PVM-14L4 operating instructions, p.5 (file 02) |
| The faults avoided, by name | it "eliminates interference effects such as cross-color and cross-luminance which otherwise could occur if the luminance and chrominance signals were to be combined as a composite video signal" | article's aside | web: US patent 5,032,900 (file 05) |
| The plug | "Y/C IN connector (4-pin mini-DIN)"; pins: Y-input, CHROMA-input, GND for Y-input, GND for CHROMA-input | the drawing in act 4: four pins, a signal and its return for each | web: Sony PVM-14L4 operating instructions, p.25 (file 02); "S-video cable (4-pin)", JVC HR-S3800U instructions (file 04) |
| Size of the brightness signal | "1 Vp-p, sync negative, 75 ohms" | "1 volt, sync pulse to white", beside the plug: the lane's own scale, 140 units | web: file 02, p.25; `smpte_170m` p.19 (140 IRE units = 1.0 V) |
| Size of the color signal | "286 mVp-p (NTSC) / 300 mVp-p (PAL), burst" | "burst: 0.286 volt", beside the plug: 40 of the lane's units | web: file 02, p.25; `smpte_170m` p.8 (burst 40 IRE) |
| The letters | "S VIDEO (Y/C separate signals)"; "VIDEO (composite)" | "Y" and "C", once | web: JVC HR-S3800U instructions (file 04) |
| Where it came from | a recorder with "a so-called S (super) output terminal arrangement through which the luminance signal and the carrier chrominance signal are separately provided to a monitor receiver" (priority date 23 June 1987); "commonly known as the 'SVHS' video format which stands for 'super VHS'" (1990) | article only | web: US patent 4,922,331 (file 06); US patent 5,032,900 (file 05) |
| A recorder keeps the two apart on tape | "a luminance signal and a carrier chrominance signal are separated and then recorded on the magnetic tape", then "mixed or added to each other in the reproducing system of the VTR to provide a composite color video signal" | one caption, with the door to appendix F | web: US patent 4,922,331 (file 06); `decode_projects` summary section 5; `ampex_videotape_recording_1986` p.90 |
| What two wires save | "the risk that the quality of the color video signal will be deteriorated in the course of the repeated separation and mixing together" | the picture that was on one wire first (act 5) | web: US patent 4,922,331 (file 06) |
| It cannot undo a mixing | a Y/C source "has already done that separation" | `svideo.Rewired`: the simple separator's two outputs sent on two wires | `decode_projects` summary section 5 (file 25 there) |
| Timing still matters | "a signal time-base accuracy of a few nanoseconds" | one caption over the color wire's lane | `ennes_tv_broadcasting_systems_maintenance` p.150 |

Not confirmed in a primary source, and so not said on screen: the year and maker of the first S-VHS recorder (the encyclopedias say JVC, April 1987; the maker's own history page refused the request), and the pin numbers of the standard itself (IEC 60933-5 is sold, not published; the maker's manual read here numbers the pins its own way). The video names the pins by what they carry and gives no numbers.

### The model (`avlib/svideo.py`), in line periods and IRE units like `avlib/color.py`

- `Pair(signal)`: the two signals a color picture starts as. `brightness(tau)` is the signal's `level` (sync, blanking and picture; no ripple). `color(tau)` is its `wave` (burst and ripple about zero; no sync). `one_wire(tau)` is their sum. `vertices(t0, t1)` gives one list of moments with both signals' values at each, exact at every step, so plots of the two and of the sum are drawn through the same points.
- `Mix(pair)`: the adding as something that can be watched. `join(at, over)` schedules it. `amount(tau)` runs from 0 (apart) to 1 (added). `partly(tau, amount)` is the color with that share of the brightness under it: the color alone at 0, exactly the one-wire signal at 1.
- `Feed(first)`: what a television is being handed, as a function of the clock: one `Separator` until `change(at, way)`, another after. `rgb`, `brightness`, `color_part`, `vertices`, `name_at`.
- `Rewired(first)`: a picture that was on one wire, was taken apart by `first`, and was only then put on two wires. A `Separator` whose two parts are `first`'s two outputs; a two-wire television paints from them exactly what `first` would have painted.
- `damage(way, tau)`: how far what a television paints is from the picture sent, for tests.

### Layout (`avlib/svideo_layout.py`; frame, margins, title and caption band as appendix B)

```
 Wires stage (acts 1 to 4)                                      Side-by-side stage (act 5)
 title                                                          title
 "Picture sent"    "Brightness" / "Taken as brightness" / "Wire 1: ..."   "One wire, the simple way"   "Two wires"
 +----------+      +---------------------------------+          +-----------------+  +-----------------+
 | SENT     |      | LANE_TOP                        |          | LEFT            |  | RIGHT           |
 +----------+      +---------------------------------+          |                 |  |                 |
 "Picture painted" "One wire: the two, added"  or the plug      |                 |  |                 |
 +----------+      +---------------------------------+          +-----------------+  +-----------------+
 | PAINTED  |      | LANE_MID                        |            stripes  green magenta (under each)
 +----------+      +---------------------------------+
                   "Color" / "Taken as color" / "Wire 2: ..."
                   +---------------------------------+
                   | LANE_LOW                        |
                   +---------------------------------+
 caption                                                        caption
```

- The three lanes are appendix B's three plot boxes and hold its one time axis object (`color_layout.SEP_AXIS`). An IRE is as tall in each.
- The opening uses chapter 1's screen box and title block, with a pair of lamps, as appendix B's does.
- The plug is drawn in the middle lane's box: a round shell, four pins, a name beside each pin.

### Command line (`viz/s_video.py`)

`--lines` (odd, 5 to 63, default 9), `--hz` (0.5), `--pace` (1.5), `--ripples F` (34.5 to 60.5, default 36.5), `--picture F` (seconds the two large screens of act 5 take over one picture, 0.5 to 60, default 4), `--act` (all, hook, 1 to 5, capstone), `--frames K` (pictures in the capstone, default 2), `--quality`, `--out` (default `/wintmp/analog_video/blog/s_video`), `--media-dir`, `--jobs`, `--stills-only`. The capstone is the side-by-side stage running with no captions. No screen is run at more than two pictures a second, whatever `--hz` or `--picture` asks for (`svideo_panels.FASTEST`).

## File structure

```
viz/avlib/svideo.py           Pair, Mix, Feed, Rewired, damage, volts
viz/avlib/svideo_layout.py    the lanes, the large screens, the plug's place
viz/avlib/svideo_panels.py    LanePlot, MixPlot, Plug, Words, Names, and the three stages
viz/s_video.py                the acts and the command line
tests/test_svideo.py  tests/test_svideo_panels.py  tests/test_s_video_cli.py
blogs/s_video/                article.md, build_script.py, script.md, media -> the share
/wintmp/analog_video/docs/web_sources/web_s_video/       the pages as read
/wintmp/analog_video/docs/_index/docs/web_s_video/       manifest.json, summary.md, facts.json
```

## Tasks

### Task 0: Plan and sources

- [x] Read the project guide, the briefs, appendix B and the engine; look at appendix B's finished stills.
- [x] Find primary sources on the web for the plug, its pins, the sizes of the two signals and where it came from.
- [x] Write this plan. Commit.
- [x] File the web sources in the knowledge base (`web_sources/web_s_video/`, `_index/docs/web_s_video/`), every quotation cut from the text as fetched.

### Task 1: The model

**Files:** Create `viz/avlib/svideo.py`. Test: `tests/test_svideo.py`.

- [x] Step 1: Tests first, red. The one-wire signal is exactly the sum of the two; the brightness wire has the sync pulses and no ripple, the color wire the burst and no sync; `vertices` is exact at steps; the mix runs from apart to added and ends as exactly the sum; a television on two wires gets the brightness back exactly everywhere and the color exactly except within half a ripple of a color edge, fine stripes included; the simple way on one wire is wrong on every stripe and at the color edge and right everywhere farther than one ripple from a change in the picture; a picture taken apart the simple way and then sent on two wires is painted exactly as the simple way paints it; a feed changes at its moment and not before.
- [x] Step 2: Implement. Run green. Commit.

### Task 2: Layout and panels

**Files:** Create `viz/avlib/svideo_layout.py`, `viz/avlib/svideo_panels.py`. Test: `tests/test_svideo_panels.py`.

- [x] Step 1: Tests first, red: boxes in the safe frame and clear of each other; the three lanes hold one time axis object and one scale; while the two slide together the moving curves start on the originals and end as the sum; the ghost line is what was sent; the plug has four pins, each named, the names clear of the shell; the two large screens paint what their televisions say (pixel checks: gray stripes on the right, colored ones on the left); the lamps follow the feed; every stage lint-clean while it runs.
- [x] Step 2: Implement. Run green.
- [x] Step 3: Render one still of each stage, look at them at full and half size, fix what is wrong. Commit.

### Task 3: The acts and the command line

**Files:** Create `viz/s_video.py`. Test: `tests/test_s_video_cli.py`.

- [x] Step 1: Tests first, red (mirroring `tests/test_ntsc_color_cli.py`, kept lean): `--help` is the header and names every option; defaults; bad arguments refused; file names; a tiny real render; every act lint-clean with every caption readable at more than one setting; forbidden words never in a caption, "Y", "C", "composite" given once; the clock never stands still; each announced change after its words.
- [x] Step 2: Hook. Stills, look, fix. Commit.
- [x] Step 3: Act 1. Stills, look, fix. Commit.
- [x] Step 4: Act 2. Stills, look, fix. Commit.
- [x] Step 5: Act 3. Stills, look, fix. Commit.
- [x] Step 6: Act 4. Stills, look, fix. Commit.
- [x] Step 7: Act 5 and the capstone. Stills, look, fix. Commit.
- [x] Step 8: Draft render of the whole video; look at frames around each change.

### Task 4: Final render and review

- [x] Render 1080p60 to `/wintmp/analog_video/blog/s_video/` with `--jobs 2`. `ffprobe` frame count equals the timing file. `tools/qa/stalls.py`. `tools/qa/flashes.py`. Read every beat still at full and half size; fix; render again if anything changed. Commit.

### Task 5: Words

- [x] `blogs/s_video/article.md`, `build_script.py`, generated `script.md`, the `media` symlink. Every picture the article links to exists. Commit.

### Task 6: Finish

- [x] The three new test files with `test_shared_scenes.py`, `test_scene.py`, `test_color.py`, `test_color_panels.py`, `test_ntsc_color_cli.py`, `test_flash_safety.py` and `test_flashes.py`. Fill in "As built" and "Known loose ends". Commit.

## Checks (as run on 2026-12-22, on the code and the file as committed)

| Check | Result |
|---|---|
| `tests/test_svideo.py` | 31 passed |
| `tests/test_svideo_panels.py` | 45 passed |
| `tests/test_s_video_cli.py` | 22 passed |
| The shared tests named in task 6 (`test_shared_scenes.py` 3, `test_scene.py` 6, `test_color.py` 50, `test_color_panels.py` 24, `test_ntsc_color_cli.py` 26, `test_flash_safety.py` 11, `test_flashes.py` 10) | 130 passed |
| All ten files in one run | 228 passed in 5 min 46 s |
| The whole suite | not run: no file that existed before this appendix was edited |
| Layout lint on every beat | 25 beats, none with a problem (the timing file's `lint` lists are all empty; the run printed no warning) |
| `tools/qa/stalls.py` on the final video | 14,616 frames, 0 still runs of 0.2 s or more |
| `tools/qa/flashes.py` on the final video | 0 stretches (also 0 on each of the six act clips) |
| `ffprobe` frame count against the timing file | 14,616 frames at 60 a second, 1920 by 1080; the timing file says 243.6001 s, which is 14,616 frames |
| Stills read at full and half size | all 25 beat stills at 1080p, and each act's stills as a sheet at half size; act 4's again after its label changed |
| Every quotation in the article is in the source it is credited to | 31 checked by script against the saved pages, none missing |
| Every picture and file the article links to exists | 11 stills and the video, all found |

## Risks

- **Three lanes, two screens and a plug are a lot for one stage.** Only what the act is about is showing; the rest is faded out, and the lint checks only what shows.
- **The sliding curves cross a heading on their way.** They are in flight for about two seconds. If the stills show a muddle, the copies fade in as they go.
- **A two-wire television still reads the color off a ripple**, so a color edge is soft by half a ripple each side (in the toy, where a ripple is fat, about one sixtieth of the picture's width). Brightness is exact, so there are no dots. The captions say "nothing to pull apart", not "a perfect picture"; the article says the rest.
- **The small screens repaint slowly** (18 seconds a picture at the default speed), so the clean picture of act 3 arrives row by row. That is the point of the toy; the act is long enough for a whole picture.
- **Flashing.** The false color swaps on every picture. At the default speed that is once in 18 seconds on the stages and less than once a second in the opening. The opening's speed is capped.

## As built

The video is 4:03.6 at the default settings (14,616 frames at 60 a second): opening 27 s, acts 1 and 2 39 s each, acts 3 and 4 41 s each, act 5 55 s. 25 captions, 25 beats. What changed from the plan above, and why:

- **The color lane arrives with its caption.** Act 1 opens on the picture and the brightness lane alone; the color lane comes in as "The other is the color" is said. Two things to look at, one at a time.
- **The slide runs over whole lines, and waits for them.** A pen-written plot only shows a change where the pen is, so a slide that crossed the line of vertical sync showed half of it as a flat line. `ActScene.whole_lines(earliest, run)` finds the next run of ordinary lines and `hold_until(at)` keeps the caption before it up until then; act 1 starts on the picture's last line so that at the default settings the wait is about a line and a half. The cost is that act 1's second caption is up 12.5 seconds where its reading time is under 8.
- **What is ahead of the pen flies too.** `MixPlot` draws the dim remainder of the previous sweep under the copies as well (`old_under`), brought up over the first twentieth of the slide (`LIFTOFF`) and taken down over the last tenth (`LANDING`), so that the whole width of both curves is seen to move and nothing pops at either end. The middle lane's frame comes in between 35% and 75% of the way through (`Act1.ARRIVING`), so it is all there before the two land in it.
- **The sizes are beside the plug, not on the lanes.** A note on each lane would have sat on a moving curve. `Plug` writes them under the two names ("1 volt, sync pulse to white", "burst: 0.286 volt"), from `svideo.BRIGHTNESS_VOLTS` and `svideo.BURST_VOLTS`. The planned `Sizes` panel was not needed; `Words` and `Names` are the lamps of the opening and the names under the two large screens.
- **Act 3 goes straight from one to the other.** The sum and the two guesses fade out over 0.6 s ending exactly as the cable changes (`Act3.GOING`), at the start of a whole line, and the two wires come in from that line on. An earlier draft left the stage empty for a second.
- **`--picture` and the cap on speed.** The two large screens of act 5 need a picture every few seconds to be compared, far quicker than `--hz 0.5` gives; `--picture` (default 4 seconds) sets it. After the flash rule (2026-12-22) no stage is run at more than `svideo_panels.FASTEST` = 2 pictures a second whatever `--hz` or `--picture` asks for (`ActScene.calm`), which keeps every screen below the 2.5 repaints a second at which `ColorScreen` starts holding a whole picture. The opening runs at 8 lines a second: a picture in 1.1 s.
- **Captions reworded after looking.** "Appendix B ended here" became "Appendix B showed this" (appendix B ends on timing, not on false color). "one volt, as in part 1" lost its second half (part 1 never gave the size). The plug's label said "sync tip"; it now says "sync pulse", as the caption beside it does, and act 4 was rendered again for it.
- **The model lost nothing and gained nothing** beyond the plan: `Pair`, `Mix`, `Feed`, `Rewired`, `damage`, `volts`. Every picture painted comes from a `Feed`; the right-hand screen's "one wire first" picture is `Rewired(SimpleSeparator)`, and a test holds that it is painted exactly as the left-hand one.
- **Tests build their screens small.** The frame-by-frame flash tests in `tests/test_svideo_panels.py` build the stage at 480 by 270 (`coarse()`), which cut them from about 130 s to about 18 s. The same test fails if the screens are not told the stage's speed (a flash at six pictures a second is then found), so it is known to bite.
- **The final file was made in two goes.** All six clips were rendered with `--jobs 2`; act 4 alone was then rendered again for the label, and the six joined again with the script's own `join`. The other five clips are the first render's. Stall and flash checks were run on the joined file after that.

No file that existed before this appendix was edited. Main was merged in twice at the coordinator's request (the flash fix, then `lines_per_second`).

**Rendered again in part on 2026-12-25** (the author's changes to titles and letters, `site/prompt_2026-12-25_answers_3.txt` and `site/prompt_2026-12-25_editorial.txt`): the title became "Color and brightness: S-Video", the label Appendix B3, and the captions name B1 and D. The opening and acts 1 and 5 were rendered again at 1080p60 and joined with the other acts as they were: 14,616 pictures, as before. The flash check reports nothing. The stall check finds nothing standing still. Frames of the new title and of each changed caption were looked at, at full and half size. The video as it was is in `before_relabel_2026-12-25/` beside it on the share. The end card and the YouTube files were made again.

### Known loose ends

- **The `ripples` argument type is written twice**, in `viz/ntsc_color.py` and in `viz/s_video.py`: moving it to `avlib/production.py` would have meant editing shared files. Appendix C will want it too.
- **`blogs/s_video/media` is a symlink that git ignores.** In a fresh checkout: `ln -s /wintmp/analog_video/blog/s_video blogs/s_video/media`.
- **The reference index does not list `web_s_video` yet.** The entry is filed (`_index/docs/web_s_video/`, 27 facts) but `build_index.py` was left for whoever merges, since others were writing entries at the same time. A trial run on a copy of the index succeeded.
- **Three sources were read through a fetch tool, not saved as raw bytes** (the IEC abstract and the two patents: files 01, 05 and 06). Each was asked for twice and gave the same words; their facts are marked medium. A direct download of the patents' pages failed (the site answered 503).
- **Not confirmed, and so not said:** the maker and month of the first S-VHS recorder, and the pin numbers of IEC 60933-5 itself (the standard is sold, not published). The plug is drawn from Sony's figure, with the pins named by what they carry and no numbers.
- **At `--lines 5` the slide of act 1 cannot avoid a line of sync** (that raster has no run of three whole lines); it runs, and passes its tests, but part of the slide is over a flat line.
- **Only the screens are capped for flashing.** A plot at a very high `--hz` is not flash-tested; the default is nowhere near it.
- **A two-wire television's color edges are soft by half a ripple each side** (the color is still read off a ripple). Brightness is exact. The captions claim "no false color, no dots", not a perfect picture; the article says the rest.
- **Appendix B's article** says the reference index "has no document about S-Video itself" and that appendix D "is where it will be sourced properly". With `web_s_video` filed, that sentence can be brought up to date. Not touched here: it is another video's article.
- **No narration is recorded.** `blogs/s_video/script.md` has the words and the times.
