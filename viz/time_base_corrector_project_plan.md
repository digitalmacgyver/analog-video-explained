# Chapter 3: the time base corrector. Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task (native execution, one fresh review at the end). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A third video, with article and narration script, that shows a newcomer what a time base corrector does to the early-and-late lines of chapter 2: it makes every line wait in a store and sends each one out on a steady beat, and the size of the store sets how big an error it can absorb.

**Architecture:** The same shape as chapters 1 and 2. The corrector is one more pure function of the clock (`avlib/tbc.py`: a `Store` between the tape machine and the television) that answers the questions a `Deck` answers, so chapter 2's signal plot and television show its output unchanged. New panels only draw the model (`avlib/tbc_panels.py` on the grid in `avlib/tbc_layout.py`); scenes only say what happens (`viz/time_base_corrector.py`).

**Tech Stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/time_base_corrector_prompt.txt` (the author's request, verbatim, and what the chapter has to leave the viewer with), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global Constraints

- Audience: no signal theory, no electronics. One idea per act. The corrector is a black box that stores and re-times (the brief's "Note 2"): no sampling, no clocks called by name, no burst, no velocity error. Those belong to the appendix on kinds of corrector.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article comes from the reference index and is cited below to document and PDF page.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and must hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- A render is not done until it has been looked at, at full and half size.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 9`, `--wobble 0.12` (as chapter 2). American spelling in everything a viewer or reader sees.
- Output goes to `/wintmp/analog_video/blog/time_base_correction/`; keep `./media` small; commit at milestones; never push.

## Review Focus

1. The store runs dry or fills at an odd size of slip or store (`--slip 0.6`, `--slip 1.2`, `--store 2 --bigger 4`): the output must be late by exactly the excess and by nothing when the store copes; the act must still end with the store back at half full. (Task 1 model tests; Task 3 all-acts test at a second set of sizes.)
2. A line's bar in the store, its sync edge in the plot above and its sync edge in the plot below must be the same moments: the bar starts under the edge coming in and ends over the edge going out. (Task 2.)
3. `--hz` and `--pace` far from the defaults, `--lines` 5 and 13: the slip must still be going on when its caption has been read, and no caption may be cut short. (Task 3.)
4. The switch in the last act happens while nothing is being painted, so no row is half one thing and half the other. (Task 3.)
5. Chapter 2 must come out of the model changes the same: its timing file before and after is identical, and its tests are untouched. (Task 1.)

## Design

### The story

"No machine can hurry a line that is late. But any line can be made to wait."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | the same tape, through a box, is steady | chapter 2's wobbling picture at full speed; a switch; the wobble stops |
| 1 · Late lines, early lines | where chapter 2 left off: lines arrive early and late, the television paints them where its own beat is, the post bends; a late line cannot be hurried, but any line can wait | chapter 2's last stage, slowed down: screen, sweep, signal, arrival chart |
| 2 · Make every line wait | the corrector spots each line by its sync pulse and holds it back; early lines wait longer, late ones less; every wait ends on the beat; what comes out is the same signal, a little later, and steady | the signal off the tape; under it one bar per line, from the moment it arrives to the moment it leaves; under that the signal sent on; a small television showing a straight post |
| 3 · When the store runs dry | the place lines wait is a store, kept half full; it can make up for half its size either way and no more; a bigger slip runs it dry and the lateness gets through | the same, with a gauge of how full the store is; the tape falls 0.8 of a line behind; bars shrink to nothing; the post kinks |
| 4 · A bigger store | three times the store rides out the same slip; real correctors and their stores | the same slip with a store of three lines; a numbers card |
| 5 · Patching a gap (added after the review: see "As built") | a tape also loses pieces of signal outright; the gap goes through the store untouched; the corrector fills it from the line it sent before; a lost sync pulse is replaced by the corrector's own | act 4's stage; a scratch once every sweep, first across the post, then across a sync pulse; a soft band on the corrected signal where it was patched |
| 6 · A steady picture | through the corrector every row is painted in place; at full speed the picture is steady; beside it the same tape uncorrected; what a corrector does not mend | chapter 2's last stage; a switch; marks snap to the center line; speed-up; a second television |

### The miniature and its sources

All from `/wintmp/analog_video/docs/_index` (the survey for this chapter is `_index/coverage/part3_and_appendices.md`, section A). "Ampex" is `ampex_videotape_recording_1986`; page numbers are PDF pages.

| Fact | Real machine | Toy | Source |
|---|---|---|---|
| What a corrector does | "written into the memories at a rate containing the timebase error, but read out of them at a stable reference rate" | a store written as lines arrive, read on the beat | `avr2tbc` p.3; Ampex p.81; `ampex_tbc6_manual_pal` p.18 |
| Where the steady beat comes from | the studio's sync generator | "a steady beat of its own" | Ampex p.81 |
| The store is kept half full | "the average delay through the TBC is half the total available, maximizing the correction range" | `lead` = half the store's room | Ampex p.81 |
| An early digital corrector's range | plus or minus half a line period (Ampex AVR-2, 1981 handout) | acts 2 and 3: a store of 1 line, half a line either way | `avr2tbc` p.3 |
| A later one | 32 lines of store, a 28-line range (Ampex TBC-6, 1985; the PAL edition of the manual) | card only | `ampex_tbc6_manual_pal` p.17, p.21, p.24 |
| A whole picture of store | a frame synchronizer: a field or a frame; with no input it shows the last good frame | card only | Ampex p.92, p.93 |
| When | digital time base correction 1973; before it helical machines were hardly used on air | card and article | Ampex p.66 |
| Before memory | a variable delay line with a range of about a microsecond | article only | Ampex p.79, p.112 |
| Beyond the range | a synchronizer repeats or drops a field; a corrector in overload repeats or deletes lines | toy: the excess lateness gets through (simplified; said in the article) | Ampex p.92; `ampex_tbc6_manual_pal` p.51, p.60 |
| What it cannot fix | noise is the tape machine's own | one caption | `ampex_tbc6_manual_pal` p.21 (footnote) |
| How a television copes without one | its sweep follows slow changes, not quick ones | chapter 2's television | Ampex p.78 |

### The model (`avlib/tbc.py`, with additions to `avlib/tape.py`), all in line periods

- The clock is the beat the corrector sends lines out on. The tape machine is run `lead` lines ahead of it: `Deck(field_len, lead=0.0)` starts both of its `Rate`s with that much already run up (`Rate(value, start=0.0)`), so drum, tape and reading stay consistent.
- `Store(deck, room)`: `hold = deck.lead`; `written(tau) = deck.tape_time(tau)`; `tape_time(tau) = clip(tau, written - room, written)` (what is read out: the beat's, unless the store is dry or full); `waiting = written - tape_time`, from 0 to `room`; `lag = tau - tape_time` (0 while the store copes; otherwise exactly the excess); `dry`, `full`; `arrives(sigma) = deck.time_of(sigma)`; `time_of(sigma) = clip(sigma, arrives(sigma), deck.time_of(sigma + room))`; `window = (hold - room, hold)`.
- So that `OffTape` and `SteadyTV` can take a `Store` where they take a `Deck`, what a plot needs moves behind two methods both have: `stretches(t0, t1) -> [(a, b, sigma_a, sigma_b, to_time)]` and `noise_spans(t0, t1)`. No change in behavior for a `Deck`.
- `Deck.fall_behind(start, late, over) -> end`: one slow slip, a raised-cosine lag of `late` lines that is back to nothing after `over`; refuses a slip that would run the head backward. (Chapter 2's `slow_drum` leaves the tape a whole number of lines late for good; a store would stay dry.)
- `Deck.calm(at, ramp=1.0)`: the wobbles die away from `at`. The last act's television is fed from a deck that calms at the moment of the switch: the output of a corrector that copes is exactly a tape with no wobble. The corrector's delay is left out there (a television locks to whatever it is fed; said in the article).

### Layout (`avlib/tbc_layout.py`; frame, margins, title and caption band as chapters 1 and 2)

```
 Store stage (acts 2 to 4)                                   Screen stage (hook, acts 1 and 5)
 title                                                       chapter 2's: sweep, screen, signal,
 "What the television shows"  "Signal off the tape"          "Arrival time" chart, and where
 +-----------+                +--------------------------+   chapter 2 had its three lamps,
 | small     |                | IN   (3 lines, same axis) |   two: "Straight off the tape" and
 | screen    |                +--------------------------+   "Through the corrector".
 +-----------+                "How long each line waits"
 "In the store"               [ SHELF: one bar per line  ]
 [ gauge ]                    "Signal sent on"
  empty    full               +--------------------------+
                              | OUT                      |
                              +--------------------------+
                                legend
 caption
```

- One `AxisMap` (three line periods across) for IN, SHELF and OUT. The corrector's beat (whole line periods) is ruled through SHELF and OUT; the tape's own beat (`hold` earlier) is marked in IN.
- SHELF has as many rows as lines can overlap in the store (`ceil(hold + 1/2)`): line k's bar runs from `arrives(k)` to `time_of(k)` on row `k mod rows`, and grows while the line waits.
- The small screen is `CRTScreen` given a box (it is fixed to chapter 1's place today): a television fed from the store, painting the same one-line recording the plots show.
- The corrected signal gets a color of its own (`style.STEADY`), used for the OUT trace, the right-hand end of each bar and the "Through the corrector" lamp.

### Command line (`viz/time_base_corrector.py`)

`--lines` (odd, 5 to 63, default 9), `--hz` (0.5), `--pace` (1.5), `--wobble F` (0 < F <= 0.2, default 0.12), `--store F` (lines of store in acts 2 and 3; 0.5 to 2, default 1), `--bigger F` (lines of store in act 4; more than `--store`, at most 6, default 3), `--slip F` (how far behind the tape falls in acts 3 and 4, in lines; must run the small store dry and fit in the bigger one; default 0.8), `--act` (all, hook, 1 to 5, capstone), `--frames K` (pictures in the capstone, default 2), `--quality`, `--out` (default `/wintmp/analog_video/blog/time_base_correction`), `--media-dir`, `--jobs`, `--stills-only`. The capstone is the store stage running with the everyday wobble and no captions.

## File structure

```
viz/avlib/tbc.py            Store
viz/avlib/tape.py           + Rate(start=), Deck(lead=), fall_behind, calm, stretches, noise_spans
viz/avlib/tbc_layout.py     boxes and the shared axis for the store stage
viz/avlib/tbc_panels.py     Shelf (the bars), store_gauge, path_column (the two lamps)
viz/avlib/crt.py            CRTScreen(box=, picture=)
viz/avlib/tape_panels.py    OffTapeTrace(color=, beat_at=, legend words)
viz/avlib/style.py          + STEADY
viz/time_base_corrector.py  the acts and the command line
tests/test_tbc.py  tests/test_tbc_panels.py  tests/test_tbc_cli.py
blogs/time_base_correction/ article.md, build_script.py, script.md, media -> the share
```

## Tasks

### Task 1: The model

**Files:** Create `viz/avlib/tbc.py`. Modify `viz/avlib/tape.py`. Test: `tests/test_tbc.py`, `tests/test_tape.py`.

- [x] Step 1: Tests first, red. `Rate(start=)`; `Deck(lead=)` reads `tau + lead`, stays on its stripes, drum where the reading says; `fall_behind` peaks at `late` half-way, is zero before and after, never runs the head backward, refuses one that would; `calm`; `Deck.stretches` and `noise_spans`. `Store`: a perfect tape leaves it `hold` full and the output on the beat; a wobble inside the window never reaches the output and `waiting == hold - lateness`; a slip beyond `hold` gets through by exactly the excess and the store recovers; a bigger store rides the same slip; too early fills it; `time_of` undoes `tape_time`, and nothing leaves before it arrives; the output's sync edges fall on whole line periods; a television fed from the store paints exactly a perfect tape's picture; bad sizes are refused.
- [x] Step 2: Implement. Run green. Whole suite green; chapter 2's timing file (`--stills-only`) identical to the one from its final render. Commit.

### Task 2: Layout and panels

**Files:** Create `viz/avlib/tbc_layout.py`, `viz/avlib/tbc_panels.py`. Modify `viz/avlib/crt.py`, `viz/avlib/tape_panels.py`, `viz/avlib/style.py`. Test: `tests/test_tbc_panels.py`, `tests/test_style.py`.

- [x] Step 1: Tests first, red: boxes do not overlap and sit in the safe frame; the three panels of the store stage hold one axis object; a bar starts at the x of its line's sync edge in the IN plot and ends at the x of its sync edge in the OUT plot, on the corrector's beat while the store copes and off it by the excess when dry; bars on one row never overlap; a bar grows while its line waits; the gauge's marker is at `waiting / room`; the small screen's rows are painted inside its box; the new color passes the palette's contrast and color-blind checks; every stage is lint-clean while it runs.
- [x] Step 2: Implement. Run green.
- [x] Step 3: Render one still of each stage, look at them at full and half size, fix what is wrong. Commit.

### Task 3: The acts and the command line

**Files:** Create `viz/time_base_corrector.py`. Test: `tests/test_tbc_cli.py`.

- [x] Step 1: Tests first (mirroring `tests/test_helical_cli.py`), red: `--help` is the header and names every option; defaults; bad arguments refused with a reason (including a `--slip` the small store absorbs or the bigger one cannot); file names; every act lint-clean with every caption readable at three settings; the clock never stands still; act 3's slip outlasts its words and the store is dry at the still named for it; act 4's store never runs dry; act 5's switch falls in vertical sync and every mark is on the center line a picture later.
- [x] Step 2: Write the acts. For each: `--act N --stills-only --quality medium`, look at the stills, fix. Commit when all are clean.
- [x] Step 3: Draft render of the whole video; stall check; look at frames around the slip and the switch.

### Task 4: Final render, words and index

- [x] Final 1080p60 render with `--jobs 3`; `ffprobe` frame count equals the timing file; no layout problems; stall check; stills looked at, full and half size.
- [x] `blogs/time_base_correction/article.md`, `build_script.py` and the generated `script.md`; the `media` symlink; README row and roadmap; CLAUDE.md; this plan's "As built". Commit.

### Task 5: Final review

- [x] One fresh reviewer over the whole branch and the stills; one fix pass, each fix test-first; rulings and deferred minors reported.

## Risks

- The store stage has five panels. It is built up one panel at a time across act 2, and the plots are half the height of chapter 2's.
- "The excess lateness gets through" is gentler than what real correctors do when overloaded (they repeat or drop lines). It is the simplest true-in-spirit picture; the article says so.
- A store of one line and a hold of half a line put the output half a line behind the input. That is deliberate: the delay can then be seen.

## As built (2026-12-22)

The story, the model and the layout are as designed. What changed while building, and why:

- **What chapters 2 and 3 share moved to `avlib/tape_scene.py`.** Chapter 3 opens and closes on chapter 2's television stage. The act built round one deck, the everyday wobble (`wobble_parts`) and the stage (`screen_panels`) were moved out of `viz/helical_scan.py` instead of being copied. Chapter 2's timing file is identical before and after, to the last digit.
- **The corrected signal's color is `#66FFBF`**, not the teal first chosen: the teal was too close to the signal's amber for viewers with the commonest kinds of color blindness (`style.cvd_distance`).
- **Two plots on one stage need names.** `OffTapeTrace` takes a `name`, because the lint tells panels' items apart by it.
- **The slip's length is worked out, not typed in.** `ActScene.slip_plan` sizes the slow fall behind so that "watch the tape fall further behind" has been read before the small store empties, and "the store has run dry" can be read while it is dry, at any `--hz` and `--pace`; and never so steeply that the head would nearly stop. Act 4 uses the same length, so it really is "the same slip again".
- **The stills of the slip are taken late in a sweep of the plots** (`worst_of_slip`), while the small store is certainly dry. At the slip's exact peak the plots had usually just been wiped and showed almost nothing.
- **The lamps read "Straight in" and "Corrected"** in the last act (the opening spells them out as "Straight from the tape" and "Through a corrector"), and the plot there is headed "Signal to the television": after the switch it is no longer the signal off the tape.
- **The ending is a comparison.** After the speed-up the plan left the steady picture alone on screen under the last three captions. A steady picture at full speed does not move at all, so the stall check found 25 seconds of a still frame. A second television now comes in beside the first, fed straight from the same tape and still wobbling (`bp.beside_screen`, `bl.BESIDE`), and the closing words are said over the pair.
- **Words.** The numbers card names its real corrector "a studio corrector of 1985" (the Ampex TBC-6; the manual in the reference folder is its PAL edition, which the article says).
- **An act on patching was added after the review (act 5).** The brief's second note describes the corrector as a box that takes in a signal that is badly timed *or corrupted* ("missing a line entirely, or a blank/burst area that is missing, or signal dropouts midline") and repairs it. The video as first finished showed only timing, and its last captions said the corrector "cannot mend what the tape has lost". Act 5 now shows a scratch wiping out part of a line (`Deck.lose`), the gap going through the store untouched, the corrector patching it from the line it sent before (`Store.mend`; Ampex 1986, p.84), and a lost sync pulse replaced by the corrector's own (Tektronix, p.25). The old act 5 is act 6, and its closing words now say what a corrector does not mend: a noisy picture.
- **The opening ends on a comparison too.** Its last caption used to be said over a steady picture, which at full speed is a still frame. The lamps now give way to a second television fed straight from the same tape.
- **The switch in the last act comes a second after the words that announce it.** As first built the words came up a whole field (up to nine seconds) before the switch, because the switch waits for a field to end. The act now starts so that a field ends just after its first caption arrives, takes its still of the bent post there, and says "Now the signal goes through the corrector first" one second before the next field ends.
- **The strip of bars is headed "How long each line waits".** It was headed "Waiting in the store", but a bar is a wait, not an amount: the strip is empty for half of each line while the gauge reads half full.
- **The numbers card gives a frame synchronizer "a whole picture in all"**, not "any amount": its source calls it "a time-base corrector having a correction range of one field or one frame".
- **Task 3's draft render was skipped.** The acts were checked from their stills and by the tests, and the stall check and the look at the frames were done on the final render instead.

**Checks that were run on the final files** (after the review's fix pass)

- Final render, 1080p60, `--jobs 2` on a machine shared with other jobs: 30 minutes. The last act was rendered again after its switch was retimed, and the seven parts joined again. `ffprobe`: 1920x1080, 60 frames a second, 26,055 frames, which is the timing file's 434.25 seconds (7 minutes 14 seconds) to the frame.
- No layout problem at any of the 36 beats. No caption up for less than 6.9 seconds.
- The stall check over the finished file (`tools/qa/stalls.py`) finds the picture standing still for seven seconds in the opening, where the corrected picture is steady at full speed under "the picture holds still" (10 to 17 seconds); behind the full-screen card; and for half a second as the speed scale gives way to the second television.
- The whole test suite before the last one-line change: 534 passed, 1 failed (the last act's switch came ten seconds after its caption at `--lines 13 --hz 0.25 --pace 2`). After the change, chapter 3's tests and the tape model's: 123 passed. The whole suite is run again when the appendices are merged.
- Every still of the final render was read at half size in contact sheets (acts 2 to 4 at a third), and the new and changed ones at 720p while the acts were written. All 28 pictures the article links to exist.
- The narration script was generated from the final timing file: 704 words, every line fitting its caption's time on screen at 2.6 words a second.

**Nothing flashes (2026-12-22, after the above).** `tools/qa/flashes.py` reported nothing in this video even before the shared television was changed to hold a whole picture at speed (`crt.held`, see part 1's plan). The opening and the last act run that television at speed, so they were rendered again to look as the other parts now do, and joined with the other acts as they were. The timing file is the same to the frame (26,055 frames). The flash check reports nothing. The stall check reports exactly what it did on the earlier file (the opening's steady picture from 10 to 19 seconds, the card, and half a second at 410.5). The earlier file is kept in `before_flash_fix/`.

**Rendered again in part on 2026-12-25** (the author's changes to titles and letters, `site/prompt_2026-12-25_answers_3.txt` and `site/prompt_2026-12-25_editorial.txt`): the title gained "(TBC)". The opening was rendered again at 1080p60 and joined with the other acts as they were: 26,055 pictures, as before. The flash check reports nothing. The stall check reports what it did before (the opening's steady corrected picture, behind the card, and half a second near the end). Frames of the new title and of each changed caption were looked at, at full and half size. The video as it was is in `before_relabel_2026-12-25/` beside it on the share. The end card and the YouTube files were made again.

### Known loose ends

- The opening holds a steady picture for about seven seconds under "the picture holds still" (10 to 17 seconds). It is the point of the opening, but nothing moves. (Appendix B's opening avoids the same thing by running slowly enough to see the dot paint.)
- Act 5's patch is perfect because every line of the toy's picture is the same; a real patch is only nearly right. Its gaps are far bigger and more regular than real ones. The article says both.
- At default settings act 5's first gap falls in the vertical sync, so its first still shows no hole on the small television yet; the next still does.
- The band that marks a patched stretch has no entry in the plot's key; the caption names it.
- Typed-in offsets in the script and panels (`tl.SOURCE.top + 0.31`, `CHIP_HEIGHT + 0.28`, `OUT_HEADING_Y - 0.20`) are not on the layout grid.
- In the last act the signal's trace stays amber after the switch to "Corrected".
- In the store stage's top plot, a slip of more than half a line can look slightly early against the faint "on time" trace, which repeats every line.
- What a real corrector does past its range (repeat or skip lines) is said in the article and not shown.
- The store is only ever shown running dry, never overflowing.
- The corrector's delay is left out of the opening and the last act: the corrected picture replaces the uncorrected one on the spot.
- The numbers card's studio corrector is from the PAL edition of its manual.
- With `--hz` well above the default, the last act's row-by-row still is taken after the whole picture has been repainted.
- The last act's still of the bent post is taken a second after its caption arrives, before the caption can have been read, so that the switch can follow the next caption promptly.
- `main`, `output_stem`, `render_act` and `render_side_by_side` are nearly the same in all three chapter scripts.
- Never rendered at final quality: any setting but the defaults. The tests run every act at three settings as stills.
