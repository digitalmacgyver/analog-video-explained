# Appendix F: fitting color onto tape ("color under"). Implementation Plan

> **The appendices were relettered on 2026-12-25.** This video is now appendix D; it was F when this plan was written. B, C, D, E and F became B1, B2, B3, C and D. The text below is a record and keeps the old letters.

> **For whoever picks this up:** the checkboxes under "Tasks" are kept up to date in the same commits as the work. A ticked box means the step is done, tested and committed on this branch. Start at the first unticked one.

**Goal:** One video, with article and narration script, that shows a newcomer how a home video recorder gets a color picture signal onto tape: brightness rides a carrier whose speed (not strength) follows the signal, so weak tape cannot dim the picture; that carrier and the room it needs fill most of a home tape's narrow road, so the fast end of the picture, where the color lives, is left out; the recorder therefore takes the signal apart and slides the color down to the empty slow end of the road, under the brightness ("color under"); playback runs it backward; and what all of it costs.

**Architecture:** The same shape as appendix E, whose model and panels it builds on. The recorder is one more set of pure functions of the clock (`avlib/color_under.py`: a carrier whose speed follows a signal and the reading of it back, a tape with a weak patch, a signal recorded as it is for comparison, the bands of the signal and of the tape, the color's slide). New panels only draw the model (`avlib/color_under_panels.py` on the grid in `avlib/color_under_layout.py`); scenes only say what happens (`viz/color_under.py`, acts built on `avlib.rf_scene.ActScene`). No existing file is changed.

**Tech stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/color_under_prompt.txt` (the author's request, verbatim, and the design direction), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global constraints

- Audience: someone who has just watched appendix E. No signal theory, no electronics. Frequency is "speed", amplitude is "strength", a band of frequencies is "room" on "the map" or "the road". The words FM, heterodyne, deviation, sideband, mixer, down-convert, luminance, chrominance, luma and chroma never appear on screen; the article names each engineering term once. "Color under" is named on screen only after the slide has been seen.
- Not to be said: that the color is "compressed" or "digitized"; that the tape holds a television channel; that color-under is why tapes wobble.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article is cited below to document and PDF page, or to a web source filed in the knowledge base under `web_color_under`.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and must hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- A render is not done until it has been looked at, at full and half size.
- Flash safety (WCAG 2.3.1): nothing flashes more than three times in a second. Waves are thin lines on a dark ground, moving far less than a wave's width per frame; the finished video is run through `tools/qa/flashes.py`.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 9`. American spelling in everything a viewer or reader sees.
- Output goes to `/wintmp/analog_video/blog/color_under/`; `./media` is deleted after each render; commit at milestones; never push.
- No existing file under `viz/avlib/`, `tests/`, `blogs/`, the other videos' scripts, `README.md` or `CLAUDE.md` is edited.

## Design

### The story

"Brightness rides a carrier's speed; color is slid down underneath it."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | the last appendix's map is what a recorder must get onto tape, and it cannot go on as it is | the tape chapters' television painting; beside it the map of what one picture signal is made of: brightness from slow to fast, color near the fast end |
| 1 · Speed, not strength | tape is poor at holding a signal's strength (a weak patch dims a picture recorded as it is) but its marks stay where they were put; so the recorder writes a carrier whose speed follows the picture signal, faster for white and slower in the sync pulse; playback reads only the speed, so the weak patch does no harm | three plots on one time axis: the signal recorded as it is, the carrier on the tape, the signal read back from the carrier's speed; a shaded weak patch through all three; a small television beside the first and the last; a speed gauge; a numbers card |
| 2 · A narrow road | a tape has only so much room, and a home recorder's slow heads make it a narrow road; on it the carrier sways between 3.4 and 4.4 megahertz and what it carries takes room either side; that fills the road, yet the carrier brings only the slower 3 megahertz of the picture, and the fast end, where the color lives, is left out | two maps on one ruler marked in megahertz: the picture signal above, the tape below; the road narrowing from a studio machine's to a home recorder's; the carrier's mark swaying in step with the television's dot; the brightness band of the signal being cut short |
| 3 · Room for the color | the recorder takes the signal apart, brightness one way and color the other; the color has no room where it is, but the slow end of the road is empty; it is slid down there, under the brightness, and only then is the name "color under" said | a box with one wire in and two out; on the tape's map the color band slides from 3.58 to 0.63 megahertz |
| 4 · Playing it back | playback runs it backward: brightness from the carrier's speed, color slid back up to where a television expects it, the two put together; it costs detail, and the two halves come back out of step; doors to appendices D and A | the same two maps; the color sliding back up in the signal's map; a box with two wires in and one out; outlines of what was broadcast over what came back |

**Order against the brief.** The brief's list runs: narrow road, take apart, brightness by speed, color down, playback, costs. This plan puts brightness-by-speed first and the narrow road second. Reason: the sources do not support the brief's first picture as drawn. A home tape can hold wiggles faster than the whole picture signal (Ampex Table 1: consumer video to 7 MHz; the signal ends at 4.2 MHz). What will not fit is the picture *on its carrier*: the carrier sits at 3.4 to 4.4 MHz and what it carries takes room either side of it (lower side to about 1.2 MHz, upper to about 6.4 MHz), which leaves it able to bring only about 3 MHz of picture. So the carrier has to be on the map before "the fast end will not fit" is true on screen. Each act now answers the question the one before it raised.

### The toy and its sources

Index documents are under `/wintmp/analog_video/docs/_index/docs/<slug>/`; page numbers are PDF pages. `web_color_under` is this appendix's own entry (raw material in `/wintmp/analog_video/docs/web_sources/web_color_under/`): [01] the vhs-decode source file `vhsdecode/format_defs/vhs.py`; [02] Sencore Tech Tip 189, "Comparison of VCR Formats"; [03] Sencore Tech Tip 198, "Troubleshooting VCR Chroma Circuits"; [04] U.S. patent 5,606,423 (read through a fetch tool: "medium").

| Fact | Real system | Toy | Source |
|---|---|---|---|
| Brightness is recorded as the speed of a carrier | "The luminance signal is then used to FM modulate a carrier before it is recorded on the video tape." | `SpeedCarrier`: the signal's level sets the carrier's speed in a straight line | `web_color_under` [02]; `ampex_videotape_recording_1986` pp.68-69 |
| Why speed and not strength | a recording by strength is "excessively sensitive to head-to-tape spacing"; variations in spacing "produce no time jitter" (Fig. 67) | a weak patch halves the carrier's strength; its zero crossings do not move | `ampex_videotape_recording_1986` pp.68-69 |
| The carrier's two speeds on VHS | sync tip 3.4 MHz, peak white 4.4 MHz, a straight line between (1 MHz for 140 IRE) | `speed_of(ire) = 3.4 + (ire + 40) / 140`; the toy carrier makes `--cycles` waves a line in the sync pulse and `--swing` times as many at white | `web_color_under` [01], [02], [04] |
| The toy's swing is exaggerated | 4.4 / 3.4 = 1.29 times faster at white; about 216 and 280 waves in one line | 3 times faster at white (12 and 36 waves a line); said on a card and in the article | arithmetic on the row above and `smpte_170m` pp.7-8 (line rate) |
| Room the brightness takes on tape | "A lower luminance sideband extends downwardly in frequency to about 1.2 MHz"; "an upper luminance sideband extends upwardly to about 6.4 MHz." | `Band(1.2, 3.4, 4.4, 6.4)` on the tape's map | `web_color_under` [04]; [01] (the decoder's filters: color below 1.2 MHz) |
| What a tape can hold | consumer video: head-to-tape speed 220 in/s, highest frequency 7 MHz; Type C studio machine: 1000 in/s, 15 MHz | the road: `Band.flat(0, 7)`, narrowing from a studio machine's `Band.flat(0, 15)` | `ampex_videotape_recording_1986` p.15 Table 1 |
| Picture detail that survives | "the frequency range limits the resolution to 240 lines. The NTSC signal is capable of 330 lines"; "only 2.5 MHz bandwidth was provided for the luminance component as compared with the NTSC ... bandwidth of 4.2 MHz"; record low-pass at 3 MHz | the signal's brightness band is cut from 4.2 to 3 MHz | `web_color_under` [02], [04]; `tbc_description_pngs` p.52; `ennes_tv_broadcasting_systems_maintenance` pp.60-61 (4.2 MHz) |
| Where color sits in the signal | 3.579545 MHz | the color band of appendix E, measured from the slow end | `smpte_170m` pp.7-8; `us_color_tv_fundamentals` p.77 |
| The signal is taken apart first | "the luminance is separated from the chroma information"; "separated from the NTSC composite video signal by a 3.58 MHz bandpass filter or comb filter" | a box with one wire in and two out | `web_color_under` [02], [03] |
| Color is slid down | "heterodyned with a local oscillator signal to down convert the 3.58 MHz frequency"; on VHS to 629 kHz, 40 times the line rate | `SLIDE = 40 x line rate - 3.579545 MHz = -2.950 MHz`; `Morph.move` | `web_color_under` [01], [02], [03]; `decode_projects` section 5 [37] |
| Room the color takes on tape | "AM color sidebands extend outwardly from the color carrier by approximately 500 kHz on both sides thereof." | the color band kept is 0.5 MHz either side of its middle: 0.13 to 1.13 MHz on tape | `web_color_under` [04] |
| Why it is called color under | "Because the color information is recorded at a lower frequency than the luminance, it is called color under." | named on screen after the slide | `web_color_under` [03] |
| Playback runs it backward | "The color-under signal is separated from the FM luminance and then heterodyned back up to its original 3.58 MHz frequency ... added to the baseband luminance" | act 4 | `web_color_under` [03]; `decode_projects` section 5 [36] |
| The two halves come back out of step | the color comes back "relatively stable", the brightness "relatively unstable": "each component of the video signal now contains its own timebase error profile" | one caption; said, not shown | `ampex_videotape_recording_1986` p.90 |
| A relative (article only) | Beta: carrier 3.6 to 4.8 MHz, color at 688 kHz. (The note's table also has 8 mm at 743 kHz, in one machine-read row and nowhere else: filed as medium, left out of the article.) | none | `web_color_under` [02] |

Deliberate simplifications, each said in the article: the toy carrier makes eighteen times too few waves in a line and its swing is exaggerated (3 to 1 against 1.29 to 1); the weak patch comes round on every line and halves the strength; a signal "recorded as it is" could not really be put on tape at all (a recorder gives nothing back for a level that sits still: Ampex p.68, "a null at DC"); playback is shown as perfect; the bands are schematic shapes with to-scale positions, and the little overlap of brightness and color on a real tape is not drawn; the toy picture is black and white, the color is shown only on the maps; the color's line-to-line rotation gets one sentence; "out of step" is said and not shown.

### The model (`avlib/color_under.py`), in line periods, IRE and megahertz

- `speed_of(ire)` and `level_of(mhz)`: the brightness carrier's speed for a signal level and back: 3.4 MHz at the sync tip, 4.4 at white, a straight line.
- `Tape(start, end, weak, every, worn)`: how strongly a tape gives back what was put on it; a weak patch that comes round every line, brought on (`weaken`) and taken off (`mend`) at set times, or there from the start (`worn`).
- `Direct(signal, tape)`: the picture signal recorded as it is and played back: its height above the sync tip is scaled by the tape's strength.
- `SpeedCarrier(signal, slow, fast, tape, following)`: a carrier whose speed follows the signal (`follow_from`), with an exact `phase`, `wave`, `crossings`; `read` (the level its speed stands for) and `counted` (levels measured from the spacing of its zero crossings). Its strength is the tape's.
- `Reading(carrier)`: the picture signal as playback reads it from the carrier's speed, in the shape a signal plot asks for.
- `Painted(scan, source)`: a television's scan painting some other signal (what was read back, or what was recorded directly).
- `Recorder(scan, slow, fast, weak, ...)`: one tape and one picture signal recorded on it both ways (`direct`, `carrier`, `reading`, `tv_direct`, `tv_read`): what every act but the opening is built round.
- Bands: `signal_bands()` (brightness as broadcast and as kept, color as broadcast and as kept), `tape_bands()` (the road of a studio machine and of a home recorder, the brightness carrier's band, the color under it), `SLIDE`, `color_slide()` (a `Morph` that slides down and back).

### Layout (`avlib/color_under_layout.py`; frame, margins, title and caption band as the chapters; appendix E's two columns)

```
 Carrier stage (act 1)                                          Map stage (acts 2 to 4)
 title                                                          title
 "Its picture"     "Recorded as it is, and played back"         "The picture"       "The picture signal" / "Played back"
 [ small TV ]      [ ROW A: signal plot ]        "weak tape"    [ small TV ]        [ SIGNAL MAP: brightness, color ]
 "Carrier speed"   "A carrier, played back off the same tape"   "Taken apart" /                      |__ left out __|
 [ gauge ]         [ ROW B: wave ]                              "Put back together" "On the tape"
 "Its picture"     "Read back from the carrier's speed"         [ box: one wire in, [ TAPE MAP: road, brightness,   ]
 [ small TV ]      [ ROW C: signal plot ]                         two out ]         [ the carrier's mark, color     ]
                                                                                     0  1  2  3  4  5  6  7  8
                                                                                     slower   megahertz: ...   faster
 caption                                                        caption
```

- One `AxisMap` (appendix E's, two line periods across) for the three plots of the carrier stage.
- One `AxisMap` (megahertz, 0 to 8.2) for the two maps of the map stage, so a place in the signal is directly above the same place on the tape. One ruler under the lower map serves both, with "megahertz: millions of waves each second" written out beneath it.
- No new colors: the picture signal keeps `style.SIGNAL`, a carrier appendix E's blue, the color appendix E's green.

### Command line (`viz/color_under.py`)

`--lines` (odd, 5 to 63, default 9: the television's picture), `--hz` (0.5), `--pace` (1.5), `--cycles F` (waves the toy carrier makes in a line at the sync pulse's speed, 6 to 30, default 12), `--swing F` (how many times faster it runs at white, more than 1 and at most 4, default 3; the real figure is 1.29), `--weak F` (how much of its strength the weak patch of tape keeps, more than 0 and less than 1, default 0.5), `--act` (all, hook, 1 to 4, capstone), `--frames K` (pictures shown in the capstone, default 2), `--quality`, `--out` (default `/wintmp/analog_video/blog/color_under`), `--media-dir`, `--jobs`, `--stills-only`. The capstone is the carrier stage running with no captions.

## File structure

```
viz/avlib/color_under.py           the model
viz/avlib/color_under_layout.py    boxes and shared axes
viz/avlib/color_under_panels.py    the maps, the weak patch, the box with wires, and the stages' factories
viz/color_under.py                 the acts and the command line
tests/test_color_under.py  tests/test_color_under_panels.py  tests/test_color_under_cli.py
blogs/color_under/                 article.md, build_script.py, script.md, media -> the share
/wintmp/analog_video/docs/web_sources/web_color_under/     raw material, one file per source
/wintmp/analog_video/docs/_index/docs/web_color_under/     summary.md, facts.json, manifest.json
```

## Tasks

### Task 0: Sources and plan

- [x] Read the project guide, the series brief, this appendix's prompt, appendix E (script, plan, model, panels, tests, article) and the engine; look at finished stills.
- [x] Read the index: `decode_projects` section 5, Ampex pp.15, 68-69, 90-93, `tbc_description_pngs` p.52.
- [x] Research what the index lacks from primary sources (the carrier's two speeds, the widths of the two bands on tape, the detail that survives).
- [x] This plan. Commit.
- [x] Knowledge base: `web_sources/web_color_under/` (4 source files, one raw copy) and `_index/docs/web_color_under/` (`manifest.json`, `summary.md`, `facts.json` with 30 facts of topic `color_under`). 29 quotations cut by script from the text as fetched and checked against it; the patent's 10 came through a fetch tool and are marked medium.
- [x] Merge main (commits dac9437, b3a5d1b: the flash check, screens that hold a picture at speed).

### Task 1: The model

**Files:** Create `viz/avlib/color_under.py`. Test: `tests/test_color_under.py`.

- [x] Tests first, red: the carrier's speed at the sync tip and at white are the two given and every level between maps in a straight line; `level_of` undoes `speed_of`; the toy carrier's phase is exact (waves in a line, continuity, a plain carrier before it follows); reading the speed back returns the picture signal, both at once and counted from zero crossings; a weak patch halves the carrier's strength and moves no crossing, so the reading is unchanged, while a directly recorded signal is halved there; the tape's patch comes and goes when told; the television paints what it is given; the bands (color kept is inside color broadcast; slid down it lies wholly below the brightness carrier's band and inside the road; slid back it is where it began; the brightness kept is 3 of 4.2 MHz; the home road is narrower than the studio's and holds the carrier's band); bad arguments refused.
- [x] Implement. Run green (30 tests then; 31 now). Commit.

### Task 2: Layout and panels

**Files:** Create `viz/avlib/color_under_layout.py`, `viz/avlib/color_under_panels.py`. Test: `tests/test_color_under_panels.py`.

- [x] Tests first: boxes in the safe frame and clear of each other within each stage; the three plots of the carrier stage hold the one time axis and the weak patch is shaded at the same x in each; the carrier's waves are closest together under white and furthest apart under the sync pulse, and half as tall (no closer, no further) in the weak patch; the two maps hold the one megahertz axis; the color's tick is under 3.58 MHz in one and 0.63 MHz in the other; the color band is drawn where the slide says; the carrier's mark stays between 3.4 and 4.4 MHz; labels stay put; the box's wires join its sides; no new colors; every stage lint-clean while it runs and with its later parts hidden; and, as `tests/test_flash_safety.py` does for the other videos, the carrier stage and the sliding color band driven as the acts drive them and put through the flash check.
- [x] Implement. Run green (30 panel tests, 3 of them flash checks; 31 model tests).
- [x] Render one still of each stage (carrier stage, map stage recording and playing back, hook) and look at them; the hook's map was half empty and was given the signal map's proportions. Commit.

### Task 3: The acts and the command line

**Files:** Create `viz/color_under.py`. Test: `tests/test_color_under_cli.py`.

- [x] Tests first (mirroring `tests/test_rf_broadcast_cli.py`, kept lean), red (no script), then green (25 tests): `--help` is the header and names every option; defaults; bad arguments refused with a reason; file names; every act lint-clean with every caption readable at two settings; the clock never stands still; a tiny real render has the promised length and format; the words that must not appear on screen do not; changes come after the words that announce them.
- [x] Hook and act 1 run clean; stills looked at.
- [x] Act 2 runs clean; stills looked at.
- [x] Acts 3 and 4 and the capstone run clean; stills looked at. One commit for all the acts, with `blogs/color_under/build_script.py` (the act test needs the narration to cover every caption).
- [x] Draft render of the whole video (854x480, 15 fps, 75 s to make); 34 frames around every change read on contact sheets. One thing found: the road's narrowing could be seen only in its last 0.7 s. Fixed (two legs) and committed.

### Task 4: Final render

- [x] Final 1080p60 render with `--jobs 2` (10 min 40 s); `ffprobe` frame count equals the timing file; no layout problems; `tools/qa/stalls.py`; `tools/qa/flashes.py`; stills read at full and half size; nothing to fix; commit. Results under "As built".

### Task 5: Words and knowledge base

- [x] `blogs/color_under/article.md`, `build_script.py` and the generated `script.md`; the `media` symlink. Every quotation in the article checked against the saved text of its source. Commit.
- [x] The eight test files named in the brief and the two flash-test files, together; this plan's "As built" and "Known loose ends". Commit.

## Checks (filled in under "As built")

Tests with counts and time; layout lint of every beat; `ffprobe` frame count against the timing file; `tools/qa/stalls.py` (nothing still except behind the card); `tools/qa/flashes.py` (no stretch flashes more than three times a second); stills read at full and half size.

## Risks

- A carrier whose *speed* changes is harder to see than one whose strength changes: the real swing (1.29 to 1) is invisible at toy scale. The toy's is 3 to 1, and `--swing` is the knob; the card and the article own up to it.
- Three plots, two small televisions and a gauge on one stage is the densest frame. It is built up one row at a time.
- Two maps of the same axis ask the viewer to read "same place, different map". The color's slide is always drawn inside one map, with its old place still marked in the other.
- Length: 27 captions and a card must come in under five minutes. (They come in at 4:14.5.)

## As built

Finished 2026-12-22. `/wintmp/analog_video/blog/color_under/color_under.mp4`: 1920x1080, 60 fps, 4:14.5 (254.5 s, 15,270 frames). The opening runs 27.2 s, act 1 67.7 s, act 2 57.2 s, act 3 43.2 s, act 4 59.2 s: 27 captions (one of them over the card) and 27 beats. Beside it are a clip of each act, `stills/` (one per beat) and `beats/` (the timing files). The capstone is not part of the default render; `--act capstone` makes it.

### What changed from the plan, and why

- **The order** is not the brief's (see "Order against the brief" above): brightness-by-speed comes before the narrow road, because a home tape's 7 MHz holds more than the bare 4.2 MHz signal. What does not fit is the picture on its carrier, so the carrier has to be on screen first.
- **The title** is "Fitting a color picture onto tape", not the working "Fitting color onto tape": half the video is about the brightness, and what goes onto the tape is a picture.
- **Act 3 is titled "Room for the color"**, not "Color under". An act's title is on screen from its first frame, and the name may be said only once the slide has been seen. A test holds every title and label to that.
- **The naming caption** is "Engineers count slower as lower, so this is called color under." The maps run from left to right, so "under" is not what the picture shows; the caption says where the word comes from and leaves the picture alone.
- **Megahertz** is used on screen (3.4, 4.4, 3.58, 0.63, "3 megahertz of its 4.2"), always spelled out, and the ruler under the maps says what one is: "megahertz: millions of waves each second".
- **"Out of step" is said and not shown.** The plan had the brightness wire's pulses wobbling while the color's stood still. The box of wires as built is a fixed diagram, and a wobble on it would have needed the tape chapters' deck brought into this stage for one caption. It is the one idea in the video that is named without being shown; the article gives it a full paragraph and the studio handbook's words.
- **One door caption, not two.** Two captions over an unchanged picture read as padding. "Handing the two over apart is S-Video (appendix D). Correctors are appendix A."
- **Stills keep clear of vertical sync more strictly than appendix E's.** These plots show two lines at once, so `TapeAct.sweep` refuses a moment at which a line with vertical sync in it is anywhere in view, not only under the head. That cost waiting time (the first cut ran 296.5 s), so each act has an `opens_on` chosen, by a measured survey of every candidate, to make the default cut's stills fall on ordinary lines without waiting: hook 3, act 1 12, act 2 3, act 3 4, act 4 2.
- **The road narrows in two legs.** A studio machine's road ends at 15 MHz, far off a map that ends at 8.2, so a single change from 15 to 7 was invisible until its last 0.7 s. It now comes to the map's edge in 0.4 s and from there to 7 MHz in 3 s, all of it in view.
- **The lower map is headed "On the tape"**, not "On a home tape": it opens as a studio machine's road.
- **`Recorder`** (one tape, one signal recorded both ways, two televisions) and **`Reading`** were added to the model so that each act builds its machine in one line. `Tape` gained `worn=True` for acts that open with the weak patch already there.
- **The color kept** (half a megahertz either side) is drawn in act 3 as the band is trimmed, with no caption of its own; the article says what the trimming is.
- **"VHS" is on screen only on the card**, as the heading of the real numbers' column. Captions say "a home recorder".
- **Flash safety** arrived while this was being built (main's `tools/qa/flashes.py`, screens that hold a picture at speed, `Panel.lines_per_second`). Main was merged twice (b603716, 2172dde). No panel here needed to blur itself: the carrier is a thin line that moves less than a wave's width in a frame, and the small televisions are `CRTScreen`s, which hold. The panel tests film the carrier stage at `--hz` 0.5 and 2.5 and the sliding color band, and put them through the flash check.
- **No existing file was edited.** Everything this appendix needed from appendix E (`rf.Band`, `rf.Morph`, `rf.PlainRaster`, `rp.BandMap`, `rp.WaveTrace`, `rf_scene.ActScene`) it could use as it stood.

### Checks, and what they found

- **Tests.** 218 passed in 6 min 17 s, the ten files together: this appendix's three (`test_color_under.py` 31, `test_color_under_panels.py` 30, three of them flash checks, `test_color_under_cli.py` 25: 86, which alone take about 2 min 45 s), appendix E's three (`test_rf.py` 42, `test_rf_panels.py` 37, `test_rf_broadcast_cli.py` 23), `test_scene.py` 6, `test_shared_scenes.py` 3, `test_flash_safety.py` 11 and `test_flashes.py` 10. Each of this appendix's files was watched failing before its code was written. The whole suite was not run: no existing file was touched.
- **Layout lint.** No problem in any of the 27 beats of the final render (`beats/color_under.json`), nor at `--swing 1.3` or `--weak 0.2` (act 1, the article's examples).
- **Frame count.** `ffprobe -count_frames`: 15,270 frames at 60 fps, 1920x1080; the timing file says 254.5 s, and 254.5 x 60 = 15,270. The five clips add up to it (1632 + 4062 + 3432 + 2592 + 3552).
- **Stall check** (`tools/qa/stalls.py`): three still runs, all behind the card (84.85 s for 4.00 s, 88.88 s for 4.13 s, 93.05 s for 0.63 s). Nothing stands still while the stage can be seen.
- **Flash check** (`tools/qa/flashes.py`): 0 stretches in the whole video and 0 in each of the five clips.
- **Stills.** All 27 final 1080p stills read at half size, four to a sheet, and 17 of them at full size; 18 frames pulled from the finished file at the act joins and in the middle of each change read on one sheet. Nothing to fix. Before that: 28 medium stills, the draft's 34 frames around every change (which found the road's narrowing), and the stricter stills rule after the first act-1 still showed a line that was mostly sync pulse.
- **Quotations.** A script looked for each of the 38 quoted strings in the article in the saved text of its source and found 28 (two of them only with the scan's missing spaces allowed for, as the article says). Of the other ten, two are not quotations ("as it is", "Out of step") and eight are six passages of the studio handbook, twice over where the table repeats them: its pages 68 and 90 are set in two columns, which a script cannot follow, so each was read on the page text by eye. All six are there word for word.
- **The article's commands** `--act 1 --swing 1.3` and `--act 1 --weak 0.2` were run as stills and looked at.

**Rendered again in part on 2026-12-25** (the author's changes to titles and letters, `site/prompt_2026-12-25_answers_3.txt` and `site/prompt_2026-12-25_editorial.txt`): the label became Appendix D, and act 4's caption names B3. The opening and act 4 were rendered again at 1080p60 and joined with the other acts as they were: 15,270 pictures, as before. The flash check reports nothing. Every still stretch the stall check finds is behind a card. Frames of the new title and of each changed caption were looked at, at full and half size. The video as it was is in `before_relabel_2026-12-25/` beside it on the share. The end card and the YouTube files were made again.

## Known loose ends

- **The reference index does not list this appendix's entry yet.** `_index/docs/web_color_under/` (`manifest.json`, `summary.md`, `facts.json` with 30 facts) is written, but `tools/docs_index/build_index.py` was not run from this branch, because other appendices were adding entries at the same time. Run it once after the merge; until then `INDEX.md`, `topics/` and `all_facts.json` do not know about it.
- **The patent's figures are "medium".** The room the two bands take on tape (brightness from about 1.2 to about 6.4 MHz, color half a megahertz either side of 629 kHz) rests on U.S. patent 5,606,423 alone, read twice through a fetch tool with no raw copy kept. The decoder's filters agree with the 1.2 MHz edge; nothing else read confirms 6.4. The format's own standard (IEC 60774-1) is sold, not published, and was not read.
- **"About 3 megahertz" of brightness** is a round figure between sources that differ: 2.5 MHz (the patent), a 3 MHz filter (`tbc_description_pngs` p.52), 240 lines of 330 (the servicing note; 73 percent of 4.2 is 3.0).
- **How much color detail survives** is only "far less". Half a megahertz either side on tape was not compared with a broadcast's color detail in any source read.
- **"Out of step" is not shown** (see above). If appendix A or D wants the picture, the place for it is a stage with the tape chapters' deck on it.
- **The slide may turn the color band end for end** (a slide made by taking a difference does). No source read says so in as many words, the band drawn is the same either way round, and nothing on screen or in the article depends on it.
- **Per-line details are left out**: the slanted head gaps, the doubled burst, other formats' pilot signals. None was confirmed in a source read. The color wave's turn from line to line has one sentence in the article.
- **`opens_on` is tuned to the default cut.** At other `--hz`, `--pace` or `--lines` the acts still hold (the tests run two settings), but a still may wait some lines for an ordinary one, and a caption then stays up longer than its reading time.
- **The toy picture is black and white**, so what color-under costs the color is seen only on the maps.
- **The doors are plain text**: closed once every appendix was in the tree (2026-12-22). The article now links appendices A, B, C and D.
- **No voice-over.** `script.md` has 550 words of narration, each line fitted to its caption's time at 2.6 words a second.
- **`README.md` and `CLAUDE.md` are untouched**, as the brief asked: the index row, the roadmap's "done" and the guide's lines for this appendix are in the build report, for whoever merges.
