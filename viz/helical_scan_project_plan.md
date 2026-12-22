# Chapter 2: helical scan and time-base errors. Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task (native execution, one fresh review at the end). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A second video, with article and narration script, that shows a newcomer how a videotape machine reads a picture off tape with spinning heads, and why the moment each line arrives wobbles (tape speed, drum speed, tape stretch), ending on what that does to the television picture from chapter 1.

**Architecture:** The same shape as chapter 1. A model that is a pure function of one clock (`avlib/tape.py`: the deck's drum and tape, what comes off the tape, and a television that sweeps to its own steady beat), panels that only draw the model (`avlib/tape_panels.py`), and scenes that only say what happens (`viz/helical_scan.py`). The scene engine and the render plumbing that chapter 1 keeps in `viz/crt_illustration.py` move into `avlib/` first, unchanged in behavior, so both chapters run on one engine.

**Tech Stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/helical_scan_prompt.txt` (the author's request, verbatim, and how it was read), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global Constraints

- Audience: no signal theory, no electronics. One idea per act. Nothing an engineer would want but a newcomer does not need. FM, color-under and azimuth are not mentioned.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article comes from the reference index and is cited below to document and PDF page.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and must hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- A render is not done until it has been looked at, at full and half size.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 9`. American spelling in everything a viewer or reader sees.
- Output goes to `/wintmp/analog_video/blog/helical_scan_timing/`; keep `./media` small; commit at milestones; never push.

## Review Focus

Inputs and failure modes most likely to bite, each pinned by a test in the task named:

1. A fault is asked for at an odd size (`--drum 0.9`, `--tape 1.25`, `--stretch 3`, `--wobble 0.01`): every act must still end back in step (head on its stripe, lines back on the beat), lint-clean, with every caption readable. (Task 6: the all-acts test runs a second set of fault sizes.)
2. `--hz` and `--pace` far from the defaults, and `--lines` 5 and 13: landmark waits must still be reachable and no caption may be cut short. (Task 6.)
3. A sync edge in the off-tape plot, the head crossing a line boundary on the tape, and a row's displacement on the screen must be the same moment and the same amount, whatever the faults. (Tasks 2 and 4: alignment tests.)
4. The off-tape waveform while the head is between stripes: no exception, no garbage polyline, a noise band exactly where the model says the head is off its stripe. (Tasks 2 and 4.)
5. Chapter 1 must come out of the engine move frame-for-frame the same. (Task 1: its timing file before and after must be identical.)

## Design

### The story

"A tape is a ruler of time. Playback turns distance back into time. Anything that changes a speed or a length changes the time."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | a picture from tape wobbles, though the picture itself is fine | chapter 1's screen at full speed, a white post on gray; the wobble eases in |
| 1 · Why the head spins | marks can only be so small, so a fast signal needs fast head-to-tape motion | a signal level bobbing at a fixed head; marks flowing out along a tape; they blur when the signal speeds up; the tape races to keep up; numbers card |
| 2 · A slanted stripe | two heads on a spinning drum, tape wrapped half-way round on a slant: long slanted stripes side by side | drum (front view) and the tape laid flat, recording; numbers card |
| 3 · One stripe, one field | playback follows the stripes; a stripe is one field; distance along a stripe is time; the control track | the same, playing, with the signal coming off the tape (one plot sweep per stripe) |
| 4 · Staying on the stripe | tape too fast: the head cuts across stripes and the signal breaks up; the machine trims the tape speed from the control-track ticks, but small quick slips get through | tape at double speed; noise where the head crosses; then back in step |
| 5 · Distance becomes time | drum slow: every line late and long. Tape stretched: the same. Everyday leftovers: lines a little early, a little late: a time base error | stripes laid in a straight row with the head moving along them, over the off-tape signal, a ghost of the on-time signal and the steady beat |
| 6 · What the television does | a television sweeps to its own steady beat, so a late line is painted too far right; at speed, straight edges wobble; the cure is to catch each line and send it out on the beat | chapter 1's screen at slow speed with displaced rows, a chart of when each row's line arrived, then back up to full speed |

### The miniature and its sources

All from `/wintmp/analog_video/docs/_index`. "Ampex" is `ampex_videotape_recording_1986`; page numbers are PDF pages.

| Fact | Real machine | Toy | Source |
|---|---|---|---|
| Why rotate heads | bandwidth needs high head-to-tape speed; wavelength on tape = speed / frequency | marks blur below a fixed size | Ampex p.14-15 |
| Head-to-tape speed, home video | 220 in/s, highest frequency 7 MHz | shown as numbers only | Ampex p.15 Table 1 |
| Audio cassette | 1 7/8 in/s, 20 kHz | shown as numbers only | Ampex p.15 Table 1 |
| Tape wraps the drum in a helix; track is a straight slanted line | yes | drawn | Ampex p.64, p.99 |
| Half wrap, two heads opposite, one field per head pass | drum 30 turns a second (1800 rpm) for 525 lines | one pass per field: 4.5 lines, 9 s at 0.5 lines/s | Ampex p.99, p.100 Fig.102 |
| Heads hand over while both touch the tape | no gap | hand-over at the stripe boundary | Ampex p.99 |
| Lines on one stripe | 262.5 | lines/2 (4.5) | Ampex p.99-100 |
| Head scans from the tape's bottom edge to its top; in cassette machines the tape moves the same way as the head, so the track is steeper than the helix | yes | drawn so | Ampex p.100 |
| Slant of a VHS track | about 6 degrees | about 27 degrees on screen (exaggerated, said in the article) | `video_signal_dropouts` p.10 |
| Control track: pulses along the tape's edge from a fixed head, one cycle per drum turn; capstan servo uses it to center the heads on the tracks | yes | one tick per two stripes, a fixed control head | Ampex p.113, p.116 |
| Where the timing errors come from | tape friction (slow), head and guide geometry (once per head pass), bearings (rapid); tension stretches the flexible tape; motor torque, tape slipping | drum speed, tape stretch, and a leftover wobble with a once-per-pass part and a quicker part | Ampex p.78, p.145; `adi_an850_adllt` p.5 |
| Servos fix only slow errors | sampled 50 or 60 times a second | said in a caption | Ampex p.78 |
| A television's sideways sweep is a phase-locked oscillator: it follows slow timing changes, not fast ones | yes | the toy television sweeps at exactly the nominal rate | Ampex p.78 |
| What it looks like | jagged vertical edges; line starts displaced (jitter), line lengths changed by drum speed | rows displaced by their lateness | `tbc_description_pngs` p.52-53, Fig 3.44 |
| Helical machines were unusable on air until digital time-base correction (1973) | yes | article only | Ampex p.66 |

Simplifications, each to be listed in the article: the angle is exaggerated; the hand-over between heads sits exactly at the start of vertical sync (a real VCR switches a few lines before it); guard bands, audio tracks, FM and color handling are not drawn; faults are tens of percent where real ones are small fractions of a percent; a fast tape is shown only cutting across stripes (its small direct effect on line length is left out); the television's beat is perfectly steady (a real one slowly follows).

### The model (`avlib/tape.py`), all in line periods

- `Rate`: a speed made of straight ramps, with its exact running total. `ramp(t0, t1, value)` appends a change (after the last one, so the past never changes).
- `Deck(field_len)`: `drum` and `tape` are `Rate`s, both 1.0 when all is well.
  - `passes(tau) = drum.total / F` (F = `field_len`); `sweep = frac(passes)` is how far the head on the tape is along its sweep; `head = floor(passes) % 2` (0 is head A, 1 is head B); `turns = passes / 2`.
  - `pitches(tau) = tape.total / F`: stripes' worth of tape gone by.
  - `slip = round(pitches - passes)`: whole stripes the tape has run ahead; `off_track = (pitches - passes) - slip`, from -0.5 to 0.5; `quality = clip((0.45 - |off_track|) / 0.2, 0, 1)`.
  - `stretch(s0, s1, factor)`: recorded lines s0..s1 are `factor` times as long on the tape. `place(sigma)` is where recorded moment sigma lies along the tape (line lengths); piecewise linear, exact inverse.
  - `wobble(start, parts, ramp)`: from `start` the head runs late by `sum(a * sin(2*pi*(tau - start)/p + ph))`, eased in over `ramp` lines. `parts` is `[(a, p, ph), ...]`.
  - `travel(tau) = drum.total + F * slip - wobble`: how far along the recording the head has read.
  - `tape_time(tau) = place^-1(travel)`: the recorded moment under the head. `lag(tau) = tau - tape_time(tau)`; positive is late. `time_of(sigma)`: the inverse (bisection; unique while `slip` holds).
  - Demonstrations, each returning the time it is over and each leaving the deck exactly back in step:
    - `slow_drum(start, factor, back_in_step, ramp=1.0)`: drum and tape together (the capstan follows the drum, so the head stays on its stripe) slide to `factor`, hold, and return; the hold is sized so the lag ends at exactly `back_in_step` lines (a whole number, so lines land on the beat again).
    - `fast_tape(start, factor, stripes, ramp=1.0)`: the tape alone runs at `factor`; the hold is sized so the tape ends exactly `stripes` whole stripes ahead.
    - `stretch_patch(start_sigma, factor, back_in_step)`: a stretch long enough to add exactly `back_in_step` lines of lag.
- `OffTape(recording, deck)`: what a panel reads as "the signal". `level`, `burst_amp`, `luma` are the recording's at `tape_time`; `waveform_vertices(t0, t1)` and `burst_spans` are the recording's, moved to playback time through `time_of`, split wherever `slip` changes; `noise_spans(t0, t1)` is where `quality < 1`.
- `SteadyTV(raster, deck)`: an `OffTape` that is also the television: beam position, paint spans and persistence are the nominal `MiniRaster`'s (its own steady beat); brightness is what is coming off the tape at that moment. `phosphor` is chapter 1's, with each point's brightness taken from the signal when the beam last passed it.
- `Writing`: act 1's fixed head. `pitch` (wiggles per line period) and `tape` (tape lengths per line period) are `Rate`s; `mark(length)` is the signal as it was when that point of the tape passed the head, averaged over the smallest mark a head can make (`BLUR`).
- `raster.MiniRaster(lines, picture=...)` and `LineLoop(..., picture=...)` gain a picture: pieces `(x0, x1, ire0, ire1)` across the line. Default is chapter 1's ramp. Chapter 2 uses `POST`: gray (35 IRE) with a white post from 0.42 to 0.58.

### Layout (`avlib/tape_layout.py`; frame 14.222 x 8, safe x +-6.4, caption band and title as chapter 1)

```
 Machine stage (acts 2-4)                      Timing stage (act 5)
 title                                         title
 "Spinning drum"   "Signal off the tape"       "Spinning drum"  "Along the stripes"
 +---------+  +------------------------+       +---------+  [ ruler: cells and head       ]
 | DRUM    |  | SCOPE_M (one stripe    |       | DRUM    |  "Signal off the tape"
 |         |  |  per sweep)            |       |         |  +---------------------------+
 +---------+  +------------------------+       +---------+  | SCOPE_T: same x axis as    |
 "Tape, laid flat"            [tape speed]      "Drum speed"  |  the ruler; ghost; beat    |
 +--------------------------------------+      [ gauge ]     +---------------------------+
 | TAPE: stripes, head path, ticks      |
 +--------------------------------------+
 Screen stage (hook, act 6): chapter 1's CRT box and signal plot box; "When each line arrived" where chapter 1 had its Lines table.
```

`DRUM` is the same box in both stages. The ruler and `SCOPE_T` share one `AxisMap` (`RULER_AXIS`), three line lengths wide.

### Command line (`viz/helical_scan.py`)

`--lines` (odd, 5 to 63, default 9), `--hz` (0.5), `--pace` (1.5), `--drum F` (0 < F < 1, default 0.5), `--tape F` (F > 1, at most 4, default 2), `--stretch F` (1 < F <= 3, default 1.5), `--wobble F` (0 < F <= 0.2, default 0.12), `--act` (all, hook, 1 to 6, capstone), `--frames K` (drum turns in the capstone, default 2), `--quality`, `--out` (default `/wintmp/analog_video/blog/helical_scan_timing`), `--media-dir`, `--jobs`, `--stills-only`, `-h`. File names: `helical_scan[_PART][_linesN][_hzF][_paceF][_drumF][_tapeF][_stretchF][_wobbleF][_QUALITY]`, each piece only when not the default.

## File structure

```
viz/avlib/scene.py          ActScene (engine), Change, Settings, reading_time, PanelStage      (moved from crt_illustration.py)
viz/avlib/production.py     qualities, argument types, render_act, side-by-side jobs, join, beats, layout_problems
viz/avlib/narration.py      build a narration script from a timing file                        (moved from blogs/simple_cvbs_signals)
viz/avlib/tape.py           Rate, Deck, OffTape, SteadyTV, Writing
viz/avlib/tape_layout.py    boxes and shared axes for chapter 2
viz/avlib/tape_panels.py    DrumView, TapeView, StripeRuler, OffTapeTrace, SpeedGauge, WritingStrip, LineStarts
viz/avlib/overlay.py        + TableCard (a heading, column heads, rows)
viz/helical_scan.py         the acts and the command line
tests/test_tape.py  tests/test_tape_panels.py  tests/test_helical_cli.py
blogs/helical_scan_timing/  article.md, build_script.py, script.md, media -> the share
```

## Tasks

### Task 1: One engine for both chapters

**Files:** Create `viz/avlib/scene.py`, `viz/avlib/production.py`, `viz/avlib/narration.py`. Modify `viz/crt_illustration.py`, `blogs/simple_cvbs_signals/build_script.py`. Test: the existing suite, plus `tests/test_scene.py`.

**Interfaces (produces):**
- `scene.Settings(out: Path, stem: str, hz: float, pace: float, record: dict, **more)`; `scene.SETTINGS`; `scene.Change`; `scene.reading_time(text, pace)`; `scene.ActScene` with `use_stage(stage)`, `say`, `watch`, `run`, `run_to`, `run_on`, `linger`, `line_after`, `after(seconds)`, `drive`, `fade`, `card_in/more/out`, `beat`, `open`, `close`; `scene.PanelStage(panels: dict[str, Panel], period: float, clock: float = 0.0, hidden=())` with `clock`, `exposure`, `model.period`, `mobjects()`, `refresh()`, `lint_items()`, and each panel as an attribute.
- `production.QUALITIES`, `positive(name)`, `count(name)`, `fraction(name, low, high)`, `render_act(scene_class, stem, settings, args)`, `render_side_by_side(script, args, out, acts, options)`, `join`, `write_combined_beats(out, stems, whole, record)`, `layout_problems`, `writable`, `finish(...)`.
- `narration.build(record, lines, header)`, `narration.main(argv, beats, out, lines, header)`.

- [ ] Step 1: Keep chapter 1's timing file from the final render as the reference (`beats/crt_illustration.json`).
- [ ] Step 2: Write `tests/test_scene.py`: a `PanelStage` of two stub panels refreshes both from one clock, hides a hidden one from the lint, and an `ActScene` on it never plays a stretch with the clock standing still. Run: fails (no module).
- [ ] Step 3: Move the code. `crt_illustration.py` keeps its acts, its `make_stage`, its parser and thin names (`ActScene`, `reading_time`, `join`, `layout_problems`, `_writable`, `output_stem`, `main`) so its tests are untouched.
- [ ] Step 4: Run the whole suite: all pass. Run chapter 1 `--stills-only --quality high --jobs 3` to a scratch folder: its timing file equals the reference.
- [ ] Step 5: Commit.

### Task 2: The tape model

**Files:** Create `viz/avlib/tape.py`. Modify `viz/avlib/raster.py` (the `picture` argument). Test: `tests/test_tape.py`, `tests/test_raster.py`.

- [ ] Step 1: Tests first, then run them red. They pin, with exact numbers:
  - `Rate`: total of a ramp is the trapezoid; a change before the last one is refused.
  - A deck with no faults: `tape_time(t) == t`, `off_track == 0`, `sweep == frac(t/F)`, heads alternate every F.
  - `slow_drum(10, 0.5, back_in_step=3)`: half speed in the hold; `lag(end) == 3`; `off_track` stays 0 throughout.
  - `stretch(6, 12, 1.5)`: `place(12) - place(6) == 9`; lines there take 1.5 line periods; `lag` after is 3.
  - `fast_tape(9, 2, stripes=2)`: `slip` steps 0, 1, 2; `tape_time` jumps by F at each step; `quality` is 0 at each crossing and 1 on a stripe; at the end `off_track == 0`.
  - `wobble`: `lag` equals the sum of sines once eased in; `tape_time` never runs backward.
  - `time_of(tape_time(t)) == t` with all three kinds of fault at once.
  - `OffTape`: `level(t) == recording.level(tape_time(t))`; the sync edge of recorded line k appears in `waveform_vertices` at `time_of(k)`; noise spans are exactly where `quality < 1`; nothing raises across a stripe crossing.
  - `SteadyTV` with no faults paints exactly `MiniRaster`'s picture; with a constant lag e the post sits e / (AE - AS) of the width further right.
  - `MiniRaster(9, picture=POST)`: level is 100 IRE inside the post and 35 either side, on full and half lines; the default picture is unchanged.
- [ ] Step 2: Implement. Run green. Whole suite green. Commit.

### Task 3: Layout and panels

**Files:** Create `viz/avlib/tape_layout.py`, `viz/avlib/tape_panels.py`. Modify `viz/avlib/charts.py` (`ScopeTrace(label_x=...)`), `viz/avlib/overlay.py` (`TableCard`). Test: `tests/test_tape_panels.py`.

- [ ] Step 1: Tests first, red: boxes do not overlap and sit in the safe frame; the drum's front head is at `cx + R*sin(pi*(sweep - 1/2))`; the tape view's head lies on the scan path and, in step, inside the stripe it is reading, and at double tape speed it is in the next stripe by the end of a pass; ruler and scope share one axis object, so the head on the ruler and the write-head in the plot have the same x when nothing is wrong, and a cell boundary on the ruler has the x at which its sync edge is drawn; each panel's lint items are clean at several times; a hidden panel leaves the lint.
- [ ] Step 2: Implement the panels. Run green.
- [ ] Step 3: Render one still of each stage with `qa.render_still`, look at them at full and half size, fix what is wrong. Commit.

### Task 4: The acts and the command line

**Files:** Create `viz/helical_scan.py`. Test: `tests/test_helical_cli.py`.

- [ ] Step 1: Tests first (mirroring `tests/test_cli.py`), red: `--help` is the header and names every option; defaults; bad arguments refused with a reason; file names; every act lint-clean with every caption readable at three settings of lines, hz, pace and fault sizes; the clock never stands still; pace stretches; side-by-side jobs give the same timing file; each fault act ends back in step (`off_track == 0`, lag a whole number of lines).
- [ ] Step 2: Write the acts. For each act: `--act N --stills-only --quality medium`, look at the stills, fix. Commit when all acts are clean.
- [ ] Step 3: Draft render of the whole video; run the stall check over it; look at frames around every fault. Commit.

### Task 5: Final render and review of the stills

- [ ] Final 1080p60 render with `--jobs 3`; `ffprobe` frame count equals the timing file; no layout problems; stall check; frames looked at, full and half size. A fresh reviewer given only stills and a checklist hunts for overlap, illegible text, misalignment and anything a newcomer would not follow. Fix and re-render what it finds.

### Task 6: Words and index

- [ ] `blogs/helical_scan_timing/article.md`, `build_script.py` (narration keyed by caption) and the generated `script.md`; the `media` symlink; README index row and roadmap; CLAUDE.md (new files, commands, facts learned); this plan's "As built". Commit.

### Task 7: Final code review

- [ ] One fresh reviewer over the whole branch; one fix pass, each fix test-first; final report with rulings and deferred minors.

## Risks

- Three new kinds of picture (drum, flat tape, ruler) are three chances for clutter. Each stage shows at most three panels, and each act adds at most one.
- The chapter is longer than chapter 1 (about seven minutes at the default pace). The acts are cut so that acts 5 and 6 could become their own video.
- Front-view drum drawing is hand-projected; if it does not read, fall back to a top view.
