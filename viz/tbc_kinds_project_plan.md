# Appendix A: kinds of time base corrector. Implementation Plan

> **For whoever picks this up:** the task boxes below are kept up to date in the same commits as the work. A ticked box means that step is done, tested and committed on this branch.

**Goal:** A fourth video, with article and narration script, that takes someone who has just watched part 3 from "a store and a steady beat" to the kinds of time base corrector there are: they differ in how much they store and in whether the machine feeding them can be steered.

**Architecture:** The same shape as parts 1 to 3. The models are more pure functions of the one clock (`avlib/tbc_kinds.py`), built on part 3's `Deck` and `Store` without changing them. New panels only draw the models (`avlib/tbc_kinds_panels.py` on the grid in `avlib/tbc_kinds_layout.py`); scenes only say what happens (`viz/tbc_kinds.py`). No existing file is edited.

**Spec:** `viz/tbc_kinds_prompt.txt` (the author's request, what the research found, how it was read; its sections 2 and 5 are decided), under `INITIAL_VIZ_PROMPT.txt` and `CLAUDE.md`.

## Global constraints

- Audience: someone who has just watched parts 1 to 3. Every new idea is shown before it is named. Part 3's words for part 3's things: store, steady beat, waiting, runs dry, slip. Not in captions: buffer, memory, clock, sample, servo, PLL, genlock, jitter.
- "Line, 2D, 3D, adaptive" are comb-filter words (appendix C). Here correctors are classed by how much they store and whether their source can be steered. Nothing is called a 2D or 3D corrector.
- Clean room; numbers from the reference index, cited to document and page; one clock; shared axes share one mapping object; the clock never stops while the stage can be seen; Noto Sans, `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded; American spelling.
- A demonstrated fault is sized from the model, never typed in.
- Defaults `--hz 0.5`, `--pace 1.5`, `--lines 9`, `--wobble 0.12`, `--store 1`, `--drift 0.2`. About four to six minutes.
- Output to `/wintmp/analog_video/blog/tbc_kinds/`; keep `./media` small; commit at milestones; never push; existing files are not edited.

## Design

### The story

"Part 3's slip came back. This tape keeps losing time."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | part 3's corrector holds a picture still, until the tape runs slow all the time; there are three ways out | the big television at full speed, fed through a store of one line; the tape starts to lose time; the picture tears and slides |
| 1 · A tape that keeps losing time | a slip comes back, a drift does not: any small store drains for good | part 3's store stage, with a second gauge for the tape machine's speed; the store drains, runs dry and stays dry; the post on the small television is torn into a slant |
| 2 · Steer the tape machine | give the machine the corrector's beat: it holds its average speed to it, the store only has the quick wobble to soak up, a few lines is plenty (the studio corrector) | the same stage, dry; the speed gauge swings from slow through fast to "in step"; the store fills to half and stays there |
| 3 · Store a whole picture | with no say over the source: store a picture; let the store drain; when nothing new is ready send the last whole picture again; every line still leaves on the beat; with no signal it keeps sending the last good picture (the frame synchronizer) | sped up so pictures are the unit: numbered pictures off the tape, bars for how long each waits, numbered pictures sent on (same axis); the gauge; the small television, steady |
| 4 · Correct it afterwards | record the signal as it comes; nothing waits on the output; a program finds every sync pulse, later ones too, and redraws each line between two marks of an even grid, squeezing or stretching it to fit (software) | the recording, drawn whole; marks under every sync pulse; a read mark; each line's stretch joined to its grid slot below; the redrawn signal, every line the same length |
| 5 · The ladder | one ladder by size of store; where "line, 2D, 3D, adaptive" really belong | a card built rung by rung; a steady picture |

### The miniature and its sources

All from `/wintmp/analog_video/docs/_index`. "Ampex" is `ampex_videotape_recording_1986`; "TBC-6" is `ampex_tbc6_manual_pal`; "decode" is `decode_projects` (summary.md, with the raw-material file number). Page numbers are PDF pages. Page text was read for every row.

| Fact | Real machine | Toy | Source |
|---|---|---|---|
| A store is kept half full by steering the machine | "the playback timing of the VTR is adjusted so that the average delay through the TBC is half the total available, maximizing the correction range" | act 2: the machine is given the beat and ends in step with the store half full | Ampex p.81 |
| What is left for the store once the machine is steered | the machine's own control follows only slow changes; "a low bandwidth feedback path ... caused it to adjust the average arrival time"; the electronic corrector treats "short-term errors" | the everyday wobble stays, the drift goes | Ampex p.78, p.79 |
| Size of a studio corrector's store | "from one horizontal line time to several lines"; 32 lines stored, 28 corrected (TBC-6, PAL edition) | card: "1 to 32 lines" | Ampex p.81; TBC-6 p.17, p.21, p.24 |
| One early digital corrector | plus or minus half a line | the toy's store of 1 line | `avr2tbc` p.3 |
| The first electronic correctors | an adjustable delay of 2.5 to 3.5 millionths of a second; "one microsecond TBC" | card: "a sliver of a line" | Ampex p.79, p.112 |
| A synchronizer | "a time-base corrector having a correction range of one field or one frame"; "it cannot be assumed that the synchronizer has any influence over the average timing of the input video" | act 3: a store of a picture fed by a machine that cannot be steered | Ampex p.92 |
| What it does at the brink | slower input: "repeat the field or frame just stored, while some more data is accumulated"; faster: "one field or one frame of video is not output at all" | sends the last whole picture again; leaves one out (model and one caption) | Ampex p.92 |
| Is the repeat seen | "The jerkiness of motion at the time of adjustment is sometimes visible, depending on the picture content" | caption: one repeated picture is a thirtieth of a second | Ampex p.92; frame rate SMPTE 170M (`facts/ntsc_facts.md`) |
| No input | "will present the last good frame stored within it" | act 3: the signal stops, the last good picture keeps going out | Ampex p.93 |
| Past a line store's range | repeats or deletes lines | card | TBC-6 p.51, p.60 (and p.53) |
| Software: order of work | find the pulses; give every line a start; refine; resample onto a fixed grid | act 4: marks under every sync pulse, then each line redrawn | decode [05, 30, 33] |
| Software: the grid | 910 samples on every NTSC line; a field of 263 lines; one field at a time | card: "910 points to a line" | decode [20, 30]; facts decode_projects-007 |
| Software: stretch and squeeze | a curve through "expected vs. actual line locations" gives, for every output sample, where in the capture to read | act 4: a smooth curve through the line starts (the next two as well as the last two) | decode [30, 31, 38] |
| Software: a missing pulse | "the line keeps the estimated location" | card: "a lost pulse: placed by its neighbors" | decode [33] |
| Software is not a synchronizer | "not a frame store" | article only | decode [04] |
| Stretching within a line needs the next line's start | "advance knowledge of the line-by-line error ... a non-causal process which can be performed with some type of video delay of at least one horizontal line" | article aside: the better hardware does a simpler version | Ampex p.83 |

Not said, because no source supports it: "2D" or "3D" correction; that software looks at neighboring frames to fix timing; that an adaptive filter is a corrector; definitions of "line TBC" and "frame TBC".

### The models (`avlib/tbc_kinds.py`), all in line periods, all pure functions of the clock

- `Machine(Deck)`: `drift(start, slow, ramp)` runs drum and tape `slow` of full speed too slow from `start`, for good. `lost(tau)` is how far behind the beat that has put it. `dry_from(hold, wobble)` is the moment from which a store with `hold` lines in hand is dry whatever the wobble does. `steer(start, over, ramp)` holds the machine to the beat: it runs fast for exactly as long as it takes to make up what it had lost, and is back in step, at full speed, `over` later.
- `PictureStore(deck, picture, room)`: the beat is cut into slots of one picture. In each slot it sends the newest picture that is good and can be sent whole (no line asked for before it has arrived, with a small guard). So a slow source gets a picture sent twice, a fast one a picture left out, and a source that stops (`lose(start, end)`) the last good picture again and again. It answers what `SteadyTV` asks of a deck.
- `Capture(deck)` with `Program(capture, lines, scan)`: the recording is the signal off the tape against the time it was recorded. The program lays a grid over it: line k starts at grid point k exactly, and between line starts it reads the recording along a smooth curve through four neighboring starts (one before, two after). `Program` says what the program is doing at each moment of the clock: finding pulses (a scan mark crosses the stretch), then redrawing (one line each line period).

### Layout (`avlib/tbc_kinds_layout.py`)

Part 3's grid (`tbc_layout`): narrow left column, wide right column with three bands on one axis. Acts 1 and 2 are part 3's store stage plus a second gauge in the slot chapter 2 used for tape speed. Act 3 puts numbered pictures where the two signal plots were, on one axis counted in pictures. Act 4 puts the recording at the top and the grid at the bottom on one axis; the grid's box is narrower than the recording's because the same lines take less room once they are the right length.

### Command line (`viz/tbc_kinds.py`)

`--lines`, `--hz`, `--pace`, `--wobble` as part 3; `--store F` (lines of store in acts 1 and 2; 0.5 to 2, default 1); `--drift F` (the share of its speed the tape runs slow; 0.1 to 0.25, default 0.2); `--act` (all, hook, 1 to 5, capstone); `--frames K` (pictures sent in the capstone); `--quality`, `--out` (default `/wintmp/analog_video/blog/tbc_kinds`), `--media-dir`, `--jobs`, `--stills-only`.

## Tasks

### Task 1: The models
- [x] Tests first, red (`tests/test_tbc_kinds.py`): a drifting machine loses exactly what the drift says; a store of half a line in hand is dry from the computed moment on and never before the earlier bound; the output is then late by exactly the excess; steering ends in step at full speed with the store half full, never runs the head backward and refuses a catch-up that is too fast; the picture store never sends a line before it arrives, sends every line on the beat, sends the tape's pictures in order with exactly the predicted repeats (and drops for a fast tape), keeps sending the last good picture through a gap, and a television fed from it paints a perfect tape's picture; the grid puts every line's start on a grid point, is monotonic, and is nearly exact inside a line; the program's schedule.
- [x] Implement; green. Commit. (17 tests. The recording's wobble is one slow swing a picture long: a smooth curve through the line starts then leaves nothing more than a hundredth of a line out; through part 3's quick wobble it left 0.03.)

### Task 2: Layout and panels
- [x] Tests first, red (`tests/test_tbc_kinds_panels.py`): boxes in the frame and clear of each other; shared axes are one object; a picture's box off the tape starts and ends where the model says; a sent picture's box sits exactly on its slot; a wait bar runs from one to the other; repeated pictures are marked; the recording's marks sit under its sync pulses; each line's join runs from its stretch of the recording to its grid slot; the redrawn signal's sync pulses sit on grid lines; the card fits; every stage lint-clean while it runs.
- [x] Implement; green; one still of each stage looked at. Commit. (20 panel tests; the stills moved the picture store's gauge to the lower slot, clear of the level plot's "empty", and showed its level running off the gauge after a gap, now bounded in the model.)

### Task 3: The acts and the command line
- [x] Tests first, red (`tests/test_tbc_kinds_cli.py`): help, defaults, bad arguments, file names, a tiny real render; every act lint-clean and every caption readable at three settings; the clock never stands still; act facts (act 1 dry for good at its still, act 2 ends half full, act 3's stills fall where the captions say, act 4's grid). (Red for want of the script; 28 tests.)
- [x] Hook and act 1. Stills looked at.
- [x] Act 2.
- [x] Act 3.
- [x] Act 4.
- [x] Act 5 and the card. Commit. (The six acts were written in one sitting and are committed together, not act by act as planned. 28 command-line tests green, 22 model tests, 28 panel tests. What the stills changed is under "As built".)

### Task 4: Render, words
- [ ] Draft render of the whole video; stall check; fixes.
- [ ] Final 1080p60 render (`--jobs 2`); `ffprobe` frame count equals the timing file; stall check; stills read at full and half size.
- [ ] `blogs/tbc_kinds/article.md`, `build_script.py`, `script.md`, the `media` symlink. Whole test suite. "As built". Commit.

## As built

(Written when the work is done.)

## Known loose ends

(Written when the work is done.)
