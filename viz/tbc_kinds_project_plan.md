# Appendix A: kinds of time base corrector. Implementation Plan

> **The appendices were relettered on 2026-12-25.** This video is still appendix A. B, C, D, E and F became B1, B2, B3, C and D. The text below is a record and keeps the old letters.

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

- `Machine(Deck)`: `drift(start, slow, ramp)` runs drum and tape `slow` of full speed too slow from `start`, for good. `behind(tau)` is how far behind the beat that has put it. `dry_from(hold, wobble)` is the moment from which a store with `hold` lines in hand is dry whatever the wobble does. `steer(start, over, ramp)` holds the machine to the beat: it runs fast for exactly as long as it takes to make up what it had lost, and is back in step, at full speed, `over` later.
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
- [x] Draft render of the whole video; stall check; fixes. (Two drafts. The first had a still picture in the opening's steady stretch and in act 5 on either side of the card; the second, after the store's gauge went into the opening and act 5 onto the running corrector, is still only behind the card. 5,033 frames at 15 a second, as its timing file says.)
- [x] Final 1080p60 render (`--jobs 2`); `ffprobe` frame count equals the timing file; stall check; stills read at full and half size. (And the flash check, which sent the opening back for one change: see "As built".)
- [x] `blogs/tbc_kinds/article.md`, `build_script.py`, `script.md`, the `media` symlink. Whole test suite. "As built". Commit. (`script.md`: 554 words of narration over 34 captions, every line within its caption's time at 2.6 words a second; a test holds the default cut to that.)

## As built (2026-12-22)

Everything above was written before the build. These are the places where the finished code differs, each with its reason. The numbers that count are the ones in the code.

**The story**

- A hook and five acts, as planned. The default cut is 5:34.6 long (20,076 frames at 60 a second): hook 28.4 s, act 1 36.35 s, act 2 62.8 s, act 3 87.4 s, act 4 56.4 s, act 5 63.2 s.
- The hook has two lamps beside the big screen ("The tape: Keeps time, slips and catches up / Loses time, always a little slow") and under them the store's gauge. The lamps say what changed when the picture tears. The gauge is there for two reasons: it shows the store going from half full to empty for good, which is the whole point of the opening, and without it the steady picture was a frame that did not change for eight seconds, which the series does not allow (the draft's stall check found it). At full speed the gauge's marker trembles about the middle.
- The hook's tape does not lose exactly `--drift`. At full speed any drift but a special one is a blur, so `tear_drift` takes the nearest drift that loses a whole number of lines each picture and a shade more: the tear then crawls sideways at 0.6 of a picture width a second.
- The hook's machine is at its slow speed within one picture, not eased down over half a second as first built. While it slowed, every frame of video showed a different tear, and the flash check (`tools/qa/flashes.py`, WCAG 2.3.1) found the big screen flashing for 0.9 s from 11.23 s, over up to 54% of its window. Now the picture goes from steady to the crawling tear in one step, and the check finds nothing. No other act runs fast enough for this: act 3, the fastest, repaints its small television once every two seconds.
- Act 2 opens with the machine already slow and the store draining, timed so that it is dry just as the first sentence has been read. Starting in step and draining again would have repeated act 1.
- The steered machine runs exactly as much too fast as it had run too slow (`CATCH_UP = 1`), so the machine gauge's "slow" and "fast" marks are where the marker really sits. `Machine.steer` gained `gain=` for this: say how fast it runs and it works out how long that takes.
- Act 3 opens with a tape that keeps time. With a slow tape from the start, the first still showed a picture sent twice before the idea had been brought in. The tape then runs slow, later fast, later stops; `change_for` tries moments a quarter of a picture apart and takes the one that shows the wanted thing (a picture sent twice, a picture left out) soonest after its sentence can be read.
- Act 3 shows how full the store is as a plot between the two strips of pictures ("Waiting in the store", from empty to full), not as a bar for each picture as the story table has it. A level that falls and jumps back is the thing the act is about, and it is the quantity the gauge beside it shows.
- Act 3's caption on the cost says "one picture shown twice, a thirtieth of a second". The plan's "nobody sees one repeated picture" is not what the source says (Ampex p.92: "sometimes visible, depending on the picture content"); the article says so.
- Act 4 is in three steps, and the model knows which one it is in (`Program.start`, `Program.step`): the recording slides in from the right while it is being recorded, with nothing marked; then the program's first search for sync pulses, slowed to the time its sentence takes to read; then finding and redrawing, four lines at a time. The first version showed sync marks before any program had been mentioned.
- Act 4's recording has a tape that runs a fifth slow and one slow swing nine lines long, not part 3's quick wobble: a smooth curve through the line starts follows a slow swing to a hundredth of a line and a quick one only to 0.03. So the lines in the recording are long, and unevenly long.
- Act 4's two plots are the same width with different scales (6.25 line periods of recording above, 4 lines of the grid below). The plan had a narrower grid box; equal boxes keep part 3's grid, and what the viewer compares is uneven line ends above with even ones below. The caption says "squeezed or stretched until it fits its place exactly", which is true of both scales.
- Act 5 runs on part 3's corrector, at work with its machine in step, before and after the card. The plan's "steady picture" was a still frame (the draft's stall check again).
- The ladder has four rungs, not three: the adjustable delay of the first correctors is the bottom one. It is not in the acts; it is there because it makes "how much is stored" a ladder with a foot.
- The words "the box" are in no caption. Part 3 says "the corrector".

**The models**

- `Machine(Deck)`: `drift`, `dry_from`, `steer` as planned, plus `steer(gain=)`. How far behind the beat it has fallen is `behind`, not `lost` as first written: while this was being built part 3's `Deck` took the word `lost` for tape that cannot be read, and its signal paints black wherever `deck.lost` is true. Under the old name every picture off a machine that had fallen behind would have gone black once the two were merged (checked against the main checkout's code; a test now holds it).
- `PictureStore`: as planned, plus `forget()` (called after the machine is given a new change of speed, because the store keeps a table of what it has worked out), `gaps`, and a level (`waiting`) that is kept within the store's room by whole pictures after a gap.
- The picture store has room for a picture and a bit (`(1 + drift)` pictures and half a line). It may send a picture that is still arriving, if every line of it will have arrived by the time that line is wanted.
- `Program(capture, lines, scan, width, before)`: `start(begins, first_scan)` and the step "record" are new; so is `before`, the stretch of recording shown ahead of the first line's sync pulse.

**Panels and layout**

- `machine_gauge` is chapter 2's `SpeedGauge` in chapter 2's tape-speed slot, with marks at the speeds the machine really takes.
- The store stage's strip of bars is headed "How long each line waits", passed outright (`tbc_kinds_panels.WAITS`): part 3 changed its default from "Waiting in the store" while this was being built, and the viewer should meet the strip under the name part 3 last gave it. Act 3's plot of how full the store of pictures is keeps "Waiting in the store", which is what it shows.
- `PictureStrip`, `LevelChart`, `RecordingTrace`, `Joins`, `GridTrace`, `steps_column`, `LadderCard` are new, in `avlib/tbc_kinds_panels.py`. Everything else on screen is a part 3 or chapter 2 panel used as it is.
- No file that existed before this appendix was changed.

**Tests**

- Three files: `tests/test_tbc_kinds.py` (23 tests, the models), `tests/test_tbc_kinds_panels.py` (29, layout and panels), `tests/test_tbc_kinds_cli.py` (28, the command line and every act at three settings). All 80 also pass against the main checkout's shared modules (a scratch copy of them with these files laid over it), run twice on 2026-12-22: once when part 3 gained its act on patching gaps, which is how the clash over `lost` was found, and again at the end, by when `crt.py`, `scene.py`, `draw.py` and `tape_panels.py` had changed there as well. The whole suite, once, at the end: 602 passed, none failed or skipped, in 17 minutes 10 seconds on a machine three other jobs were using.
- Not every test was seen to fail first. `Program.start`, the sliding recording, the rename to `behind`, the strip's heading and the opening's one-step slow-down were; `steer(gain=)`, `forget()`, `Program(before=)`, `gaps`, the hook's layout test and the hook-gauge and act 5 assertions were written in the same edit as their code.
- The six acts were written in one sitting and committed together.

**Checks on the finished video**

- The final render (1080p60, `--jobs 2`) took 15 minutes 17 seconds. After the flash check the opening alone was rendered again (1 minute 30 seconds) and the six act files were rejoined with the script's own `join` and `write_combined_beats`, so acts 1 to 5 in the finished file are from the first render and the opening from the second. The checks below are on the rejoined file.
- `ffprobe -count_frames`: 20,076 frames, 1920 by 1080, 60 a second; the timing file says 334.6 s, which is 20,076 frames. Each act's file matches its own record too (1,704, 2,181, 3,768, 5,245, 3,384 and 3,794 frames).
- Layout lint: none of the 33 beats has a problem; the shortest caption is up 7.0 s.
- `tools/qa/stalls.py`: ten still stretches, all behind the ladder card (281.6 s to 322.6 s), where the clock waits by rule. Nothing else stands still.
- `tools/qa/flashes.py` (from the main checkout): no stretch flashes more than three times a second over too large an area. Before the opening was changed it reported one, described above.
- All 33 stills were read at full size and again at half size (sheets of 960 by 540 tiles). Nothing was changed as a result of the final read; what the earlier reads changed is above.

**Rendered again in part on 2026-12-25** (the author's changes to titles and letters, `site/prompt_2026-12-25_answers_3.txt` and `site/prompt_2026-12-25_editorial.txt`): the title gained "(TBC)", and act 5's caption names the comb filter video by its new letter, B2. The opening and act 5 were rendered again at 1080p60 and joined with the other acts as they were: 20,076 pictures, as before. The flash check reports nothing. The stall check finds ten still stretches, all behind the ladder card, as before. Frames of the new title and of each changed caption were looked at, at full and half size. The video as it was is in `before_relabel_2026-12-25/` beside it on the share. The end card and the YouTube files were made again.

## Known loose ends

- **The store of a few lines never repeats or drops a line.** A dry store in acts 1 and 2 passes lines on late; the ladder card says a real one sends lines twice or leaves them out. Showing that needs a model of a store that slips by whole lines, which part 3 does not have.
- **The toy's television does not follow a drift.** A real set would pull in a tape that is merely slow. The article says so under "What we simplified"; the video does not.
- **Stretching and squeezing is shown only in software.** Hardware with a line or more in store does a simpler version (Ampex p.83). The article says so; the video's act 4 could be read as saying only software can.
- **"The rest gets through"** (the adjustable delay, past its range) is an inference from a correction range of a millionth of a second, not a sentence in a source.
- **"1 to 32 lines"** joins two sources: Ampex p.81 ("from one horizontal line time to several lines") and the TBC-6, a PAL machine, which stores 32.
- **"The studio's beat"** is on the card; the captions say "the corrector's beat". The article explains that the beat is the studio's. A caption could.
- **Act 3 is at one speed** (`--hz` times `--lines`), so a picture takes two seconds at the defaults. With `--lines 63` it is very fast per line but the same per picture.
- **The level after a gap** is shown within the store's room by whole pictures; a real store has no such thing to show.
- **`--drift` below 0.1 or above 0.25 is refused.** Smaller, and a store takes too long to drain to be watched; larger, and act 4's lines as recorded would not fit their plot.
- **The narration was written, not timed aloud.** `build_script.py` checks each line against 2.6 words a second.
- **Appendix C does not exist yet**: closed (2026-12-22). `viz/comb_filters.py` is in the tree and the article links to it where the last caption points.
- **While the signal is stopped, act 3's level plot saws**: each time the last good picture goes out again the level jumps up, then falls as it is read. That is the same rule as for a picture sent twice, but a viewer may wonder why a store fills with nothing arriving.
- **The finished file was joined from three renders.** Acts 1 to 5 are from the first final render. The opening was rendered again on the branch after the flash fix there, and once more after the merge (2026-12-22), on the main checkout, where the shared television holds a whole picture at speed (`crt.held`, see part 1's plan). Acts 1 to 5 never repaint the television more than once a second, so that change leaves them as rendered. After the last join: 20,076 frames, the timing file the same to the frame, the flash check reporting nothing, the stall check the same ten stretches behind the ladder card, and frames across the opening's tear read. The file before the last join is kept in `before_flash_fix/`.
