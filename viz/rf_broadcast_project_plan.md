# Appendix E: sending the picture through the air. Implementation Plan

> **For whoever picks this up:** the checkboxes under "Tasks" are kept up to date in the same commits as the work. A ticked box means the step is done, tested and committed on this branch. Start at the first unticked one.

**Goal:** One video, with article and narration script, that shows a newcomer how part 1's picture signal crosses the air: it rides on a much faster wave whose strength it sets (upside down), every station has a carrier of its own speed and a slot of the dial around it, one slot holds picture, color and sound in a fixed arrangement, and a television runs it all backward.

**Architecture:** The same shape as the chapters. Radio is one more set of pure functions of the clock (`avlib/rf.py`: a carrier whose strength follows a signal, the table of channels, a tuner, the map of one channel). New panels only draw the model (`avlib/rf_panels.py` on the grid in `avlib/rf_layout.py`); scenes only say what happens (`viz/rf_broadcast.py`). No existing file is changed: the color-under appendix and the other workers' chapters must merge cleanly.

**Tech stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/rf_broadcast_prompt.txt` (the author's request, verbatim, the build brief and how it was read), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global constraints

- Audience: no signal theory, no electronics. One idea per act. Frequency is "speed", amplitude is "strength", the envelope is "the outline", a band of frequencies is "a slot". No formulas. The words sideband, spectrum, modulation, heterodyne, intermediate frequency and demodulate never appear on screen; the article names each once.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article is cited below to document and PDF page, or to a web source filed in the knowledge base under `web_rf_broadcast`.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and must hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- A render is not done until it has been looked at, at full and half size.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 9`. American spelling in everything a viewer or reader sees.
- Output goes to `/wintmp/analog_video/blog/rf_broadcast/`; `./media` is deleted after each render; commit at milestones; never push.
- No existing file under `viz/avlib/`, `tests/`, `blogs/`, the other chapters' scripts, `README.md` or `CLAUDE.md` is edited.

## Design

### The story

"The picture signal rides on a faster wave, and sets how strong it is."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | a broadcast picture arrives with no wire, riding on a wave | part 1's toy television painting slowly; beside it the signal "down a wire", which gives way to the same line as a wave "through the air" |
| 1 · A wave to ride on | the carrier is a plain fast wave; the picture signal sets its strength; its outline is the picture signal upside down: white is weakest, sync strongest | part 1's line above, the carrier below on the same time axis; the outline drawn in the signal's color; a strength gauge; a numbers card |
| 2 · Sharing the air | each station has a carrier of a different speed; in the air they pile up; sorted by speed along a dial each takes a slot, its channel; a tuner lets one slot through | three carriers stacked, their sum under them; the dial replaces the three; a tuner window on it and what comes through |
| 3 · Inside one channel | one slot is six megahertz wide: picture carrier near the bottom edge, most of the lower side cut off to save room, color in the upper part, sound on a carrier of its own that is nudged faster and slower | the dial with one slot enlarged into a map underneath; the lower side being cut; the sound carrier swaying |
| 4 · Back to a picture | the television runs it backward: tuner, outline, right way up, part 1's signal, the dot; sound comes off separately; another channel, another picture; a video recorder is a tiny station on channel 3; tape needs a different arrangement (the next appendix) | dial, the carrier that comes through, the signal recovered from it, a small television and the sound |

Changes of order against the brief's list: none. The tuner is introduced in act 2 (it is what makes the slots matter) and used in act 4.

### The toy and its sources

Index documents are under `/wintmp/analog_video/docs/_index/docs/<slug>/`; page numbers are PDF pages. "FCC" is the 2008 edition of Title 47 of the Code of Federal Regulations, filed in the knowledge base as `web_rf_broadcast` (raw material in `/wintmp/analog_video/docs/web_sources/web_rf_broadcast/`).

| Fact | Real system | Toy | Source |
|---|---|---|---|
| The outline of the wave is the signal | "the envelope of the transmitted wave contains a component similar to the wave form of the signal to be transmitted" | carrier strength follows the toy line | FCC 73.681, "Amplitude modulation" |
| It is upside down | "An increase in initial light intensity shall correspond to a decrease in the amplitude of the carrier envelope (negative modulation)." | same | `smpte_eg27_2004` p.11; FCC 73.682(a)(10); `ennes_tv_broadcasting_systems_maintenance` p.428 |
| Strength at each level | sync peaks 100%, blanking 75%, reference white 12.5%, zero carrier would be 120 IRE | `rf.strength(ire) = (120 - ire) / 160` | FCC 73.681 (note to "IRE standard scale"); 73.682(a)(12), (13); `smpte_eg27_2004` p.11; `ennes` p.427 Fig. 10-4, p.428 |
| Why upside down | interference adds to the carrier, so it shows as black spots, and "the white spots are usually the more annoying" | article only | US patent 2,254,435 (1941), in `web_rf_broadcast` |
| Channels | channel 2 is 54-60 MHz, 3 is 60-66, 4 is 66-72, 5 is 76-82, 6 is 82-88; 7 to 13 are 174-216; 14 to 69 are 470-806 | the dial shows 2 to 6, to scale, with the real gap between 4 and 5 | FCC 73.603(a) |
| A channel's width | "The width of the television broadcast channel shall be 6 MHz." | slot width | FCC 73.682(a)(1); `smpte_eg27_2004` p.9 |
| Picture carrier | "nominally 1.25 MHz above the lower boundary of the channel" | the map | FCC 73.682(a)(2); `smpte_eg27_2004` p.9; `us_color_tv_fundamentals` p.77 Fig. 21 |
| One side mostly cut off | both sides carry the same information; full to 0.75 MHz below the carrier, gone by 1.25 MHz below; upper side full to 4.2 MHz, gone by 4.5; 9 MHz would be needed otherwise, "almost 50 percent" more channels this way | the map's band changes shape from both sides to one | `ennes` pp.58, 60, 61; `us_color_tv_fundamentals` p.77 Fig. 21 |
| Color | "carried on a subcarrier located at 3.579545 MHz from the picture carrier"; about 0.5 MHz of room on each side of it | a band in the upper part of the picture's | `us_color_tv_fundamentals` p.77; FCC 73.682(a)(5) |
| Sound carrier | "4.5 MHz higher than the visual carrier frequency" | a mark near the top of the slot | FCC 73.682(a)(3); `smpte_eg27_2004` p.10 |
| Sound is sent by frequency | "The sound transmission shall be by frequency modulation, with maximum deviation of ± 25 kilocycles" | the sound mark sways; `--swing` (default 0.1 MHz, four times life size) | `smpte_eg27_2004` p.10; FCC 73.681 "Percentage modulation"; `ennes` p.475 |
| Waves in one line | channel 2's picture carrier is 55.25 MHz, the line rate 15,734.26 Hz: about 3,500 waves to a line | `--cycles` (default 30) for channel 2; the others in proportion to their real carriers | FCC 73.603, 73.682(a)(2), (6); `smpte_170m` pp.7-8 (in `avlib/ntsc.py`) |
| A recorder's output | "your TV will receive signals from the VCR on either channel 3 or 4 ... whichever is not used for normal broadcasts in your area" | the toy town broadcasts on 2, 4 and 5; the recorder appears on 3 | a 2000s video recorder's owner's manual, in `web_rf_broadcast`; FCC 15.3 "TV interface device" |
| Line and field rates after color | 15,734.264 Hz and 59.94 Hz, chosen so the sound carrier could stay at 4.5 MHz | article only | `us_color_tv_fundamentals` p.77; `smpte_eg27_2004` p.10; FCC 73.682(a)(6) |
| A receiver's tuner | it shifts the chosen channel to a fixed place (picture at 45.75 MHz) | a window on the dial; article names the real thing once | `ennes` p.61 Fig. 2-3 |

Deliberate simplifications, each said in the article: all the toy's stations keep the same line timing (real ones do not, and a set locks afresh on each); the tuner's window is exactly one slot wide with nothing between slots; the color band and the sound's swing are drawn bigger than life; the toy carrier is thousands of times slower than a real one, in proportion.

### The model (`avlib/rf.py`), all in line periods and megahertz

- `strength(ire)` and `level_of(strength)`: the carrier's strength for a signal level and back. Sync 1, blanking 0.75, white 0.125.
- `Carrier(signal, cycles)`: `strength(tau)`, `wave(tau) = strength * sin(2 pi cycles tau)`, `outline_vertices(t0, t1)` (exact corners), `wave_vertices(t0, t1)`, `recovered(tau)` (the level the outline gives back: the signal's). `follow_from(at, over)`: before `at` the carrier is plain and steady.
- `ChannelPlan`: `edges(channel)`, `picture_carrier`, `color_carrier`, `sound_carrier`, `channel_at(mhz)`, `waves_per_line(channel)`, `toy_cycles(channel, cycles)`.
- `Station(channel, signal, cycles, since)`: one broadcaster: its signal and its carrier. `Air(stations)`: what an antenna picks up, the sum.
- `Tuner(plan, stations, channel)`: a window one slot wide. `tune(at, channel, over)`, `centre(tau)`, `window(tau)`, `response(station, tau)`, `station(tau)`, and what comes through as a wave and an outline. `Television(tuner, raster)`: a scan model painting whatever station the tuner is on.
- `Band(foot_low, low, high, foot_high)`: a stretch of the slow-to-fast axis with sloping ends. `Morph(band)`: a band that changes shape (`change`) or place (`move`) at set times; `morph(tau)` is the band then. This is the piece the color-under appendix moves its color band with.
- `channel_bands()`: the picture band with both sides and with the lower side cut, the color band, and where the three carriers sit, measured from a channel's lower edge.
- `Sound(period)`: a toy sound wave; `Sway(sound, amount)`: how far a carrier is nudged faster or slower by it.

### Layout (`avlib/rf_layout.py`; frame, margins, title and caption band as the chapters; the two columns of chapters 2 and 3)

```
 Wave stage (act 1)                       Air stage (act 2)                      Map stage (act 3)                Receiver stage (act 4)
 title                                    title                                  title                            title
           "Picture signal"                "Channel 2" [ strip ]   -> [ DIAL  ]    "The air, as a dial"            "The television"  "The air, as a dial"
           +---------------------+         "Channel 4" [ strip ]      numbers      [ DIAL, window on one slot ]    +---------+       [ DIAL, tuner window ]
           | SIGNAL (2 lines)    |         "Channel 5" [ strip ]   -> "Through     \\ lines fan out to the map //  | screen  |        numbers
           +---------------------+                                     the tuner"  "Inside channel 4"              +---------+       "Through the tuner"
 gauge     "The carrier"                   "In the air: all three"     [ MIDDLE ]  +---------------------------+                     [ MIDDLE: carrier + outline ]
 Carrier   +---------------------+         [ LOWER: the sum      ]    (stays)      | MAP: bands and carriers   |   "Sound"           "Picture signal"
 strength  | CARRIER (same axis) |                                                 +---------------------------+   [ strip ]         [ LOWER: recovered signal ]
           +---------------------+                                                   brackets: 4.5 MHz, 6 MHz
             notes
 caption
```

- One `AxisMap` (two line periods across) for every plot against time in the right column.
- One `AxisMap` for the dial (megahertz, 50 to 92) and one for the map (megahertz above the slot's lower edge). The lines that fan out from the tuner window to the map are drawn from those two maps.
- New colors, each checked for contrast and against its neighbors for color-blind viewers: the carrier (blue), the color signal (green), the sound (rose). The picture signal and every outline keep `style.SIGNAL`.

### Command line (`viz/rf_broadcast.py`)

`--lines` (odd, 5 to 63, default 9: the television's picture), `--hz` (0.5), `--pace` (1.5), `--cycles F` (waves of channel 2's toy carrier in one line, 8 to 60, default 30), `--swing F` (how far the sound carrier is nudged, in megahertz, more than 0 and at most 0.3, default 0.1), `--act` (all, hook, 1 to 4, capstone), `--frames K` (pictures in the capstone, default 2), `--quality`, `--out` (default `/wintmp/analog_video/blog/rf_broadcast`), `--media-dir`, `--jobs`, `--stills-only`. The capstone is the receiver stage running with no captions, the tuner stepping round the stations.

## File structure

```
viz/avlib/rf.py              the model
viz/avlib/rf_layout.py       boxes and shared axes
viz/avlib/rf_panels.py       WaveTrace, Outline, Callout, BandMap, TunerWindow, Zoom, and the stages' factories
viz/rf_broadcast.py          the acts and the command line
tests/test_rf.py  tests/test_rf_panels.py  tests/test_rf_broadcast_cli.py
blogs/rf_broadcast/          article.md, build_script.py, script.md, media -> the share
/wintmp/analog_video/docs/web_sources/web_rf_broadcast/     raw material, one file per page
/wintmp/analog_video/docs/_index/docs/web_rf_broadcast/     summary.md, facts.json, manifest.json
```

## Tasks

### Task 0: Sources and plan

- [x] Read the project guide, the series brief, the two newest chapters and the engine; look at finished stills.
- [x] Read section F of the coverage survey and the pages it names; check the quotes used above against the page text.
- [x] Re-establish the URL of each raw download kept from the earlier attempt (six sections of 47 CFR, 2008 edition, from govinfo.gov; one recorder manual from archive.org; one patent). Anything whose URL could not be re-established is not used.
- [x] This plan and `viz/rf_broadcast_prompt.txt`. Commit.
- [ ] Knowledge base: `web_sources/web_rf_broadcast/` and `_index/docs/web_rf_broadcast/` (done with the article, Task 5; the raw downloads are in the scratch folder until then).

### Task 1: The model

**Files:** Create `viz/avlib/rf.py`. Test: `tests/test_rf.py`.

- [x] Tests first, red: strength at sync, blanking, white and zero carrier; `level_of` undoes `strength`; a carrier's outline is the signal upside down, vertex for vertex, and `recovered` is the signal; a carrier that does not yet follow is steady; the wave never exceeds its outline and touches it once a cycle; the channel table's exact edges (2, 4, 5, 6, 7, 13, 14, 37, 69) and the gap between 4 and 5; carriers inside a channel (channel 3: 61.25, 64.83, 65.75); waves per line; toy speeds in proportion; the air is the sum; the tuner on a slot lets exactly that station through and nothing between slots; `tune` slides and locks; the television paints the tuned station's picture; `Band` and `Morph` (change, move, ends exactly); the channel's bands (5.75 of 6 MHz used, both sides would need more than the slot); `Sway` stays within its amount; bad arguments refused.
- [x] Implement. Run green. Commit.

### Task 2: Layout and panels

**Files:** Create `viz/avlib/rf_layout.py`, `viz/avlib/rf_panels.py`. Test: `tests/test_rf_panels.py`.

- [x] Tests first, red: boxes in the safe frame and clear of each other within each stage; every time plot of a stage holds the one axis object; a sync edge in the signal plot and the widest part of the carrier under it have the same x; the outline's points are the wave's peaks; the dial's slots are 6 MHz wide to scale and the tuner window covers exactly one; the map's picture carrier is 1.25 MHz from the slot's edge and the sound mark 4.5 MHz further; a band that moves is drawn where the model says; the fan lines join the window's corners to the map's; new colors pass contrast and color-blind checks; every stage is lint-clean while it runs; a hidden panel leaves the lint.
- [x] Implement. Run green.
- [x] Render one still of each stage, look at them at full and half size, fix what is wrong. Commit.

### Task 3: The acts and the command line

**Files:** Create `viz/rf_broadcast.py`. Test: `tests/test_rf_broadcast_cli.py`.

- [ ] Tests first (mirroring `tests/test_tbc_cli.py`, kept lean), red: `--help` is the header and names every option; defaults; bad arguments refused with a reason; file names; every act lint-clean with every caption readable at two settings; the clock never stands still; a tiny real render has the promised length and format; the words that must not appear on screen do not.
- [ ] Hook and act 1 run clean; stills looked at. Commit.
- [ ] Act 2 runs clean; stills looked at. Commit.
- [ ] Act 3 runs clean; stills looked at. Commit.
- [ ] Act 4 and the capstone run clean; stills looked at. Commit.
- [ ] Draft render of the whole video; stall check; look at frames around every change.

### Task 4: Final render

- [ ] Final 1080p60 render with `--jobs 2`; `ffprobe` frame count equals the timing file; no layout problems; `tools/qa/stalls.py`; stills read at full and half size; fixes; commit.

### Task 5: Words and knowledge base

- [ ] Knowledge base files written (new folders only) and quotes checked by script against the raw material.
- [ ] `blogs/rf_broadcast/article.md`, `build_script.py` and the generated `script.md`; the `media` symlink. Commit.
- [ ] Whole test suite once; this plan's "As built" and "Known loose ends". Commit.

## Risks

- A carrier with enough waves to look like a carrier and few enough to count is a narrow target; `--cycles` is the knob, and the stills decide.
- Two pictures of the same thing (a wave against time, and marks along a dial) is the hard step of the subject. Act 2 makes the step once, with the three waves still on screen as the dial arrives.
- Act 3's map is the densest frame. It is built up one item at a time, and it carries only two numbers.
- Wave polylines are long; four of them on stage at once may make the 1080p60 render slow. Measured at draft before the final render.
