# CRT Illustration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

> **As built:** this plan was written before the build and is kept as the record of the design. Where it and the finished code disagree, the code is right, and the section "As built" at the end of this file says what changed and why.

**Goal:** A staged, 3Blue1Brown-style Manim video showing a newcomer how a CRT turns an NTSC composite signal into a picture, ending in the five-panel layout of `animation_sketch.jpeg`.

**Architecture:** A pure NumPy model of a scaled-down NTSC raster gives every quantity (signal level, beam position, beam on/off, phosphor glow) as a function of one clock measured in line periods. Manim panels are thin views of that model which share axis-mapping objects, so anything that should line up does so by construction. Each act is a Manim `Scene` built from the same `Stage`; a CLI renders acts and joins them.

**Tech Stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/crt_illustration_prompt.txt` (recorded prompt and agreed decisions) and `animation_sketch.jpeg`. Reference facts: `/wintmp/analog_video/docs/_index/` (see `docs/reference_index.md`).

## Global Constraints

- Audience has no signal or electronics background. Big ideas only; no detail an engineer would want but a newcomer does not need. Chroma gets one sentence.
- `--lines` is odd and at least 5, default 9. `--hz` is a positive float, default 1.0 (lines per second).
- Fields are drawn in NTSC order: field 1 starts with a full line at top-left and ends on a half line at the bottom; field 2 starts with a half line at the top.
- The video frame is 16:9. The CRT is 4:3 and sits on the left; signal views sit on the right.
- Noto Sans only. Manim `font_size` is never below 18 (cap height 24 px at 1080p). Labels never ride on moving marks.
- Everything stays inside a 5% safe margin: x within ±6.40, y within ±3.60 Manim units.
- Panels that share an axis use the same mapping object. No coordinate is typed twice.
- Signal numbers come from SMPTE 170M-2004 and are cited in `avlib/ntsc.py`.
- No audio. Short on-screen captions carry the explanation; `script.md` carries the narration.
- Finished media goes to `/wintmp/analog_video/blog/simple_cvbs_signals/`; Manim's cache stays in `./media/`.

## Review Focus

1. `--lines` other than 9 (5, 13, 21): rows shrink but text may not. Row numbers are thinned, never shrunk below the minimum; layout lint must pass at 5, 9 and 13.
2. `--hz` far from 1 (0.25, 4): durations scale as frames × lines / hz; captions keep their own fixed reading time; nothing is cut off.
3. Bad arguments (`--lines 8`, `3`, `-5`, `abc`; `--hz 0`, `-1`): rejected with a one-line reason and the usage text; nothing renders.
4. The clock landing exactly on a boundary (integer and half-integer line times, frame wrap): no NaN, no jump in beam position, signal level is right-continuous.
5. Output folder missing or not writable (share not mounted): fail before rendering with a message naming the path.

---

## The miniature raster (design reference)

Time is `tau`, in line periods; `tau = 0` is the start of field 1's vertical interval. With `N = lines` (default 9) a frame lasts `N`, each field `N/2`. Each field is one line period of vertical sync followed by `N/2 - 1` picture lines. The screen has `N - 1` rows, numbered from 1 at the top; the top and bottom rows are half rows.

| tau (N = 9) | Signal | Beam | Row (1 = top) |
|---|---|---|---|
| 0 – 1 | field 1 vertical sync: two broad pulses | off; returns to the top | – |
| 1 – 4 | three full lines | on | 2, 4, 6 |
| 4 – 4.5 | half line (picture ends 1.5 µs-equivalent before mid-line) | on | 8, left part |
| 4.5 – 5.5 | field 2 vertical sync, starting mid-line | off; returns to the top | – |
| 5.5 – 6 | half line (picture starts exactly at mid-line) | on | 1, right part |
| 6 – 9 | three full lines | on | 3, 5, 7 |

Inside a line, as fractions of the line period measured from the leading edge of sync (SMPTE 170M Table 2; line = 63.5556 µs):

| Part | Fraction | Level |
|---|---|---|
| sync tip | 0 – 0.07395 (4.7 µs) | −40 IRE |
| breezeway | to 0.08352 (19 subcarrier cycles) | 0 |
| colorburst | 0.08352 – 0.12308 (9 cycles) | 0 ± 20 |
| back porch | to 0.14476 (9.2 µs) | 0 |
| picture | 0.14476 – 0.97640 | ramp 7.5 → 100 |
| front porch | 0.97640 – 1 (1.5 µs) | 0 |

Vertical sync, per half line: −40 IRE for the first `0.5 − 0.07395`, then a serration at 0 IRE for 0.07395. No burst. The real nine-line block (equalizing pulses, three lines of broad pulses, then blank lines) is reduced to these two broad pulses.

Beam. Horizontal deflection `x` is 0 at the picture's left edge and 1 at its right. It rises linearly from picture start to the next sync edge (reaching 1.0284 through the front porch), then flies back along a half-cosine during 0 – 0.14476 of the next line. It never stops, including during vertical sync. Vertical position `y` is in row units, stepped: constant while a line is painted, moving to the next row of the field during horizontal flyback, and easing back to the top across the whole vertical-sync line. Mid-line is 42.7% of the way across the picture, not 50%, because blanking sits at the start of the line.

Phosphor. Brightness at a point is its painted luminance times `exp(-age / T)`, with `T = N / ln(33.3)` so a row has faded to 3% when it is next painted.

Sources: SMPTE 170M Tables 1–3 and Figure 7 (pp.8–13); field geometry confirmed by AT&T *Television Signal Analysis* 1963 PDF p.10 and Grass Valley *NTSC Studio Timing* PDF p.8.

## Layout grid (Manim units; frame is 14.222 × 8)

```
y  3.42  act title (muted)                        font 18
y  2.95  panel headings                           font 22
   +---------------------------+   +-----------------------------------------+
   | H history  x:-4.68..-0.88 |   | INCOMING SIGNAL  x: 0.30..6.40          |
   |            y: 0.47.. 2.60 |   |   slot A 0.30..3.35 | slot B 3.35..6.40 |
   +---------------------------+   |   y: 0.47..2.60   IRE labels x<0.22     |
   [ H gauge  y: 0.07..0.35    ]   +-----------------------------------------+
 V history   V gauge   CRT                LINES (y as CRT)      status column
 -6.40..-5.20 -5.08..-4.80 -4.68..-0.88   cells 0.30..3.35      3.75..6.40
 y:-2.90..-0.05 (all four)                numbers x -0.38..0.22
y -3.33  caption band  (y -3.60..-3.05)           font 24, one line, max 12.8 wide
```

- CRT is 3.80 × 2.85 (4:3). The LINES cells span exactly slot A of the incoming-signal panel, so a sync tip in the table sits directly under the sync tip in the signal.
- Type scale: title 18 muted, heading 22, label 20, caption 24, minimum 18.
- Palette: background `#0B0E13`; panel stroke `#2B3442`; text `#E8EDF2`; muted text `#9AA7B4`; signal amber `#FFC24B`; horizontal sky `#4CC9F0`; vertical coral `#FF6B6B`; field 1 green `#7EE787`; field 2 violet `#B794F6`; phosphor `#EAF4FF`.

## Storyboard

Captions are final-draft; each stays up at least 3 s. The clock may pause under a caption; every panel freezes together.

| Act | Model | On screen | Captions |
|---|---|---|---|
| Hook | raster, fast → 1 line/s | CRT only | "This is a television picture. A tiny one, drawn very fast." / "Slow it down about 16,000 times..." / "...and it turns out to be one moving dot." |
| 1 Brightness follows voltage | parked dot, demo voltage | CRT, signal | "A video signal is a voltage that changes over time." / "Higher voltage, brighter dot. Lower voltage, darker dot." / "Engineers count it in IRE units: near 0 is black, 100 is white." |
| 2 When becomes where | one-row loop | + aligned trace above the CRT, + H gauge | "Now sweep the dot from left to right while the voltage climbs." / "The screen keeps glowing briefly where the dot has been." / "Earlier in the signal lands further left. Later lands further right." / "Timing decides position. Hold on to that idea." |
| 3 Going back | one-row loop | aligned trace → H history; anatomy card | "At the right edge the dot has to get back. How does it know when?" / "The signal tells it: a sharp dip below black, the sync pulse." / "The beam is switched off for the trip back, so nothing is drawn." / card: front porch · sync pulse · colorburst · back porch / "Plot the dot's sideways position over time and you get a sawtooth." |
| 4 Stacking lines | raster, field 1 | + V gauge, V history, LINES | "One stripe is not a picture. A second, slower push moves the dot down." / "Each line of signal becomes one row of the picture." / "At the bottom a much longer dip arrives: vertical sync. Back to the top." |
| 5 Two passes | raster, field 2 | + status column; interlace card | "The first pass skipped every other row. The second pass fills them in." / "Each pass is called a field. Two fields make one complete picture." / "The glow fades fast, so two quick half-pictures flicker less than one slow full one." / card: why 4½ lines per pass makes the second pass land in the gaps |
| 6 The whole machine | raster, 2 frames | everything; numbers card | "Signal in. Two sweeps steering. One dot painting." / "Watch one thing at a time: the dot, the sawtooths, the signal, the rows." / card: toy TV versus real NTSC / "Everything depends on the timing being exact. Next: what happens when it is not." |

## File structure

```
viz/crt_illustration.py      CLI, timeline helpers, one Scene per act
viz/avlib/ntsc.py            real NTSC constants, cited
viz/avlib/raster.py          ScanModel, MiniRaster, LineLoop (pure NumPy)
viz/avlib/style.py           palette, type scale, label(), contrast helpers
viz/avlib/layout.py          grid constants, AxisMap, safe frame
viz/avlib/crt.py             CRTScreen (phosphor image + beam spot)
viz/avlib/charts.py          DeflectionGauge, StripChart, ScopeTrace
viz/avlib/table.py           LinesTable, StatusColumn
viz/avlib/overlay.py         Caption, ActTitle, cards (anatomy, interlace, numbers)
viz/avlib/stage.py           Stage: builds and wires the panels
viz/avlib/qa.py              layout lint, still extraction, contact sheets
tests/test_ntsc.py test_raster.py test_style.py test_stage.py test_cli.py
```

---

### Task 1: Signal and scan model

**Files:** Create `viz/avlib/__init__.py`, `viz/avlib/ntsc.py`, `viz/avlib/raster.py`; Test `tests/test_ntsc.py`, `tests/test_raster.py`.

**Interfaces (produces):**

```python
# ntsc.py: FSC_HZ, FH_HZ, LINE_US, FIELD_HZ, LINES_PER_FRAME, IRE_WHITE, IRE_BLACK,
#   IRE_BLANK, IRE_SYNC, IRE_BURST_PEAK, SYNC_END, BURST_START, BURST_END,
#   ACTIVE_START, ACTIVE_END, SERRATION, BURST_CYCLES   (the last seven are line fractions)

class ScanModel:                      # all array-in, array-out; tau in line periods
    period: float                     # one repeat of the pattern
    rows: int
    def level(tau) -> ndarray         # IRE without burst, right-continuous
    def burst_amp(tau) -> ndarray     # 0 or 20
    def cvbs(tau) -> ndarray          # level + burst sine
    def waveform_vertices(t0, t1) -> tuple[ndarray, ndarray]   # exact polyline of level
    def burst_spans(t0, t1) -> list[tuple[float, float]]
    def beam_x(tau) -> ndarray        # 0 = picture left, 1 = picture right
    def beam_y(tau) -> ndarray        # row units, 0 = centre of top row
    def beam_on(tau) -> ndarray       # bool
    def luma(tau) -> ndarray          # 0..1 brightness being painted (0 when off)
    def field(tau) -> ndarray         # 1 or 2
    def in_vsync(tau) -> ndarray      # bool
    def phosphor(tau, width, t_start=0.0, exposure=0.0, samples=1) -> ndarray  # (rows, width) 0..1
    def row_spans() -> list[PaintSpan]        # per period: t0, t1, row, x0, x1, field
    def row_last_painted(tau, t_start=0.0) -> ndarray   # tau when each row was last finished, nan if never
    def decay(age) -> ndarray

class MiniRaster(ScanModel):  __init__(self, lines: int = 9)      # ValueError unless odd and >= 5
class LineLoop(ScanModel):    __init__(self, rows: int = 8, row: int = 3)   # same line forever on one row
X_OVERSCAN: float             # beam_x at the sync edge (1.0284)
```

- [ ] Write `tests/test_ntsc.py`: `LINE_US` ≈ 63.5556; `FH_HZ` ≈ 15734.2657; `ACTIVE_START` ≈ 0.144755; `ACTIVE_END` ≈ 0.976399; `BURST_END − BURST_START` = 9/227.5.
- [ ] Write `tests/test_raster.py` covering, for `lines` in (5, 9, 13): field length is exactly `lines/2`; rows = `lines − 1`; row order per the table above (N = 9 paints rows 1,3,5,7 then 0,2,4,6 zero-based, with rows 7 and 0 partial); `beam_x` flyback begins exactly at every integer tau including inside vertical sync, equals 0 at picture start and 1 at picture end; half lines: field 1's ends at fraction `0.5 − (1 − ACTIVE_END)`, field 2's starts at 0.5; `beam_on` is false throughout vertical sync and blanking; `luma` equals `(level − 7.5)/92.5` wherever `beam_on`; `level` is −40 for the first `SYNC_END` of every picture line and takes only the values −40 and 0 in vertical sync; `beam_y` ends vertical sync at the field's first row; every function is periodic with `period`; values at integer and half-integer tau are finite; `waveform_vertices` reproduces `level` to 1e-9 at 2000 random points; `phosphor` of a row just before repaint ≤ 0.05 and just after is its luminance; `MiniRaster(8)`, `(3)`, `(-5)` raise `ValueError`.
- [ ] Run tests, see them fail; implement; run until green; commit.

### Task 2: Style and layout

**Files:** Create `viz/avlib/style.py`, `viz/avlib/layout.py`; Test `tests/test_style.py`.

**Interfaces (produces):**

```python
# style.py
BG, PANEL, TEXT, MUTED, SIGNAL, HDEF, VDEF, FIELD1, FIELD2, PHOSPHOR: str
FONT = "Noto Sans"; MIN_FONT = 18; SIZE_TITLE, SIZE_HEADING, SIZE_LABEL, SIZE_CAPTION: int
def label(text: str, size: int = SIZE_LABEL, color: str = TEXT, weight: str = "NORMAL") -> Text  # raises below MIN_FONT
def contrast_ratio(fg: str, bg: str) -> float
def cvd_distance(a: str, b: str) -> float      # smallest Lab distance across normal, protan, deutan, tritan
# layout.py
SAFE_X = 6.40; SAFE_Y = 3.60
class Box: left, right, bottom, top; width, height, center      # frozen dataclass
class AxisMap: __init__(v0, v1, p0, p1); __call__(v) -> float; inverse(p) -> float
CRT, H_GAUGE, H_HISTORY, V_GAUGE, V_HISTORY, SIGNAL_PLOT, LINES_CELLS, STATUS, CAPTION_BAND: Box
```

- [ ] Tests: every text colour has contrast ≥ 7 on `BG`, every trace colour ≥ 4.5; every pair of trace colours has `cvd_distance` ≥ 15; `label("x", size=17)` raises; all boxes lie inside the safe frame; no two boxes overlap; `LINES_CELLS` shares left/right with slot A of `SIGNAL_PLOT` and bottom/top with `CRT`; `CRT.width / CRT.height == 4/3`.
- [ ] Fail, implement, pass, commit.

### Task 3: Panels and stage

**Files:** Create `viz/avlib/crt.py`, `charts.py`, `table.py`, `overlay.py`, `stage.py`, `qa.py`; Test `tests/test_stage.py`.

**Interfaces (produces):**

```python
class Stage:
    def __init__(self, model: ScanModel, hz: float = 1.0, panels: Iterable[str] = ALL_PANELS, t_start: float = 0.0)
    clock: ValueTracker                       # tau
    x_map, y_map: AxisMap                     # beam_x -> scene x; row units -> scene y
    crt, h_gauge, h_history, v_gauge, v_history, signal, table, status, caption, title
    def mobjects() -> list[Mobject]           # in paint order, for scene.add
    def refresh() -> None                     # push clock value into every panel (also installed as an updater)
    def lint_items() -> list[LintItem]        # name, mobject, kind ('text' | 'panel'), parent panel name
# qa.py
def lint(items, pixel_height=1080) -> list[str]     # empty when clean
def extract_stills(video: Path, times: list[float], out_dir: Path) -> list[Path]
def contact_sheet(stills: list[Path], out: Path, columns: int = 3, labels: list[str] | None = None) -> Path
```

Each panel class takes its `Box`, the shared maps and the model, exposes `refresh(tau)`, and draws nothing outside its box. `CRTScreen` renders phosphor through one `ImageMobject`; it averages `samples` sub-steps when the clock moved more than 0.05 line since the last frame and hides the spot when it moved more than 0.25. `ScopeTrace` draws the burst as a band when a cycle is narrower than 3 px.

- [ ] Tests: `Stage(MiniRaster(n))` builds for n in (5, 9, 13); `lint(stage.lint_items())` is empty for each; gauge marker, spot and history head share x (and y) to 1e-9 at 50 sampled taus; table row centres equal CRT row centres; the table's sync-tip x equals the signal panel's slot-A sync-tip x; every caption string in the storyboard fits the caption band at `SIZE_CAPTION`.
- [ ] Fail, implement, pass. Render one poster still per panel set, look at it, fix, commit.

### Task 4: CLI and capstone

**Files:** Create `viz/crt_illustration.py`; Test `tests/test_cli.py`.

**Interfaces (produces):** `parse_args(argv) -> argparse.Namespace`; `main(argv=None) -> int`; scene class `Capstone`. Options: `--lines`, `--hz`, `--act {all,hook,1,2,3,4,5,6,capstone}` (default `all`), `--frames` (capstone frames, default 2), `--quality {draft,low,medium,high,4k}` (default `high`; draft = 854×480 @ 15), `--out DIR`, `--media-dir DIR`, `--poster TAU` (write one PNG of the full layout at that clock value and exit).

- [ ] Tests: the module docstring equals the `--help` text body; `--lines 8`, `--lines 3`, `--lines abc`, `--hz 0`, `--hz -1` exit with status 2 and print the reason; an unwritable `--out` fails before rendering and names the path; `--poster 2.5 --quality draft` writes a PNG of the right size.
- [ ] Fail, implement, pass. Render the capstone at draft quality, pull stills, look, fix, commit.

### Task 5: The acts

**Files:** Modify `viz/crt_illustration.py`, `viz/avlib/overlay.py`.

One Scene per act following the storyboard, each writing `beats.json` (caption text and scene time for every beat) beside its video. `--act all` renders each act and joins them with ffmpeg's concat demuxer.

- [ ] Implement acts in order; after each, render at draft quality, extract a still 0.5 s after every beat, build a contact sheet, read it, fix. Commit per act.

### Task 6: QA and final render

- [ ] `pytest` green; lint clean at lines 5, 9, 13.
- [ ] Checklist on every still, at full and half size: no overlap; all text readable; nothing outside the safe frame; marker, spot and history head aligned; sync edge in the signal coincides with flyback start; table rows level with CRT rows; colours carry one meaning each.
- [ ] A fresh reviewer agent gets only the stills and the checklist and hunts for defects. Fix what it finds.
- [ ] Render 1080p60 to `/wintmp/analog_video/blog/simple_cvbs_signals/`; `ffprobe` duration, rate, size; re-pull stills from the final file and re-check. Also render `--lines 13 --hz 0.5` capstone and check it.

### Task 7: Words and index

**Files:** Create `blogs/simple_cvbs_signals/article.md`, `script.md`, `docs/reference_index.md`; Modify `README.md`.

- [ ] Article explains the visualization for the same audience, with stills; includes an honest "what we simplified" section. Script is narration keyed to the beats' timestamps. README becomes the project index and roadmap. Commit.

## Risks

- **Render time.** About 4 minutes at 1080p60 is roughly 14,000 frames on 4 CPU cores. Acts render separately so only a changed act is re-rendered; drafts are 480p15.
- **Per-frame cost of redrawn panels.** Polylines are rebuilt with `set_points_as_corners`; the phosphor image is one small array. If a panel proves slow, cache its static parts.
- **Motion cannot be judged from stills.** Pacing needs the author's eyes on the draft.

---

## As built (2026-12-21)

Everything above was written before the build. These are the places where the finished code differs, each with its reason. The numbers that count are the ones in the code.

**Model (`avlib/raster.py`, `avlib/ntsc.py`)**

- The picture starts 14.5% of the way along a line (`ACTIVE_START = 0.144755`, SMPTE 170M Table 1: blanking ends 9.2 µs after the sync edge), not 14.8% as first written.
- `latest_pass(tau)` returns each row's most recent paint span and replaces `row_last_painted`; the table needs the start, end and progress of a line, not just its end. It switches rows at the sync edge that begins a line, so a table row starts drawing with its sync pulse. `paint_spans`, `vsync_spans`, `x_knots` and `y_knots` were added for exact drawing over a window of time, and `waveform_vertices` gives the exact corners of the waveform, so nothing takes a `samples` argument.
- `VBLANK_LINES_PER_FIELD = 20` was added (SMPTE 170M section 13.3 and Table 3) for the numbers card.

**Layout and look (`avlib/layout.py`, `avlib/style.py`)**

- The grid was redrawn after looking at stills. The screen is 4.40 × 3.30 with the picture inset inside the glass, the top row of panels is shorter, and a gutter holds the row numbers and the IRE figures. `layout.py` holds the numbers; the diagram above is the first draft.
- Palette as built: signal `#FFB000`, horizontal `#7DD3FC`, vertical `#FF7B72`, field 1 `#9BE564`, field 2 `#B794F6`; panel outlines `#3A4658`. The first palette only just passed the color-blind separation test, and the pass mark was raised from 12 to 15.
- Text is placed by its baseline (`style.put`), not by its bounding box, so neighbors sit level.
- Headings read "Horizontal sweep" and "Vertical sweep" (plainer than "deflection"). Each history plot carries a small "time" arrow pointing from its older end to its newer one, as in the sketch. The status column is headed "Right now" and lights exactly one of its three chips.
- The vertical history shows half a picture plus one line, not a whole picture.
- A finished table row fades to a faint ghost (`table.GHOST = 0.18`) rather than to black, so the table never looks empty.
- The signal plot always draws the colorburst as a band: at every width the stage uses, one cycle is under 2 px wide. The real nine cycles are drawn in the zoomed card.
- The incoming signal is written by a moving head over a fixed two-line window. `ScopeTrace.SLIDING = True` (`avlib/charts.py`) is the one switch that turns it into a strip sliding to the left with the present at its right-hand edge. Nothing else needs changing; the plot's left-hand line then no longer sits over the table's cells.

**Screen (`avlib/crt.py`)**

- At speeds too fast to follow, the screen is drawn as a camera would record it, from an explicit `Stage.exposure` value (an exact integral of the glow over the shutter time). The plan's "blur by how far the clock moved since the last frame" would have made one frame depend on the one before it, which the one-clock rule forbids.

**Scenes and command line (`viz/crt_illustration.py`)**

- Each act is its own scene, fading in from and out to the background; the acts are joined with ffmpeg. Acts can therefore be rendered alone or side by side (`--jobs N`).
- A still is taken and the layout check run at every story beat, by the scene itself. Results go to `DIR/beats/<name>.json` with the start and end time of every caption and card. Layout problems are also printed as a warning when a render finishes.
- A caption stays up for `max(3 s, 1.2 s + 1 s per 17 characters)`; a hold is added when the action under it is shorter. A card covers the whole stage, caption band included, so the caption that is up gets its reading time and then leaves as the card arrives.
- Captions were reworded while building (the storyboard table above is the first draft; the code has the final words). One name is kept for each thing: "dot" not "beam", "television" not "TV", "sweep" not "push" or "sawtooths", and "field" not "pass" once the word has been introduced. A test enforces it. On-screen text uses American spelling.
- The hook shows the video title and a fixed scale of "lines drawn each second" from 1 to 15,734, and its slow-down is timed to end exactly on the start of a line. Act 1's plot shows the whole demonstration in one sweep. Act 4 opens with one stripe already drawn.
- Act 6 ends with the plan's first stretch item: the other panels fade and the clock speeds back up to the real line rate until the picture holds steady. The second stretch item, a teaser showing the timing wobbling, was not built: the model has no timing error yet, and a wobble drawn by hand would break the one-clock rule.
- Added options: `--stills-only`, `--jobs N`, `--poster TAU`. `--lines` is refused above 63 (a row would be under 7 px). `--frames` applies to the capstone only. An output folder that does not exist is created; one that cannot be written stops the run before anything is rendered. An act empties its own stills folder before it runs.

**Words (`blogs/simple_cvbs_signals/`)**

- `script.md` is written by `build_script.py` from the renderer's beats file, so its times cannot go stale. It refuses a caption with no narration and a line too long for its slot.

### Second cut: pace and motion (2026-12-21)

The author's feedback on the first cut (recorded as items 15 to 17 in `crt_illustration_prompt.txt`) changed how an act is timed. The storyboard and the pictures are the same; the timing rules above are replaced by these.

- **The clock never stops while the stage can be seen.** Captions, cards and the fades between acts come and go over a running picture. The first cut froze every panel while the words changed, and held still to point things out; that is gone. The clock waits only while a full-screen card hides the stage. A test watches every stretch of every act and fails if the clock stands still with the stage showing.
- **An act asks for moments of the model, not for fixed times.** `say` changes the caption; `watch` lets the clock run for the caption's reading time and then on to a landmark ("the next time the dot is mid-line", "the end of the second pass"); `run_on` runs to a landmark without waiting for the caption; `linger` stays for a set time. `beat` takes its still without pausing. Acts therefore stay in step at any `--hz` and `--pace`.
- **`--pace F`**, default 1.5, multiplies each caption's reading time and the time each card and steady shot stays up. 1.0 is the first cut's reading time. Fades are not stretched. The file name carries a pace that is not the default.
- **`--hz` defaults to 0.5**, a line every two seconds, so that a viewer can see each event coming. The hook's caption is now "Slow it down about 31,000 times...".
- **The demonstration loops on the idea being explained.** Act 1's rise and fall of voltage lasts one caption, whatever the speed (`ParkedDot(period=...)`). Act 3's signal gains its sync pulse and then its colorburst just after the caption that announces each (`Switched.add`). Act 4 draws the first field over and over (`FieldLoop`: the real first field plus half a line of nothing), so the rows, the gaps and the return to the top can be explained while they keep happening; the second field arrives with Act 5.
- Act 3's "look here" frame belongs to the signal plot (`ScopeTrace.look_at`, `show_look`), stays with the signal while the clock runs, works on a sliding strip, and is checked by the layout lint.
- A card takes the caption said over it with it when it leaves, as it takes the caption under it when it arrives.
- Length at the defaults: 5:12, half as long again as the first cut's 3:27.

### Third cut: nothing flashes (2026-12-22)

- **What was wrong.** A toy television flashes once for every repaint. While the opening slows it down (13 to 17 seconds) and the finale speeds it up (297 to 300 seconds) it repainted up to 25 times a second, over about a twentieth of the frame. `tools/qa/flashes.py`, written that day, reported both stretches. `tools/qa/flashes.py` is stricter than the guideline it follows (WCAG 2.3.1, no more than three flashes in any second over more than a small part of the view): it counts flicker that is out of step in different parts of the frame as one flashing area.
- **The fix.** A screen that repaints more than 2.5 times a second holds a whole picture; between one repaint a second and 2.5 its glow lengthens smoothly (`crt.held`, used by `CRTScreen.shutter`). The stage tells every panel how fast the clock is running (`Panel.lines_per_second`). The clock and the timing are untouched.
- **What was rendered again.** The opening and act 6, joined with the other acts as they were. The timing file is the same to the frame: 18,734 frames, 312.23 seconds.
- **Checks.** The flash check reports nothing. The stall check reports what it did before: the steady picture at full speed in the opening and in the last eight seconds, and the cards. Frames across the slow-down were read at full size: a whole steady picture that gives way to the painting dot in the last second. `tests/test_flash_safety.py` holds the rule for the panels. The second cut is kept beside the new file in `before_flash_fix/`.
- The first version of the fix called the stage's attribute `speed`, which parts 2 and 3 already use as the name of a panel; their last acts would not build. It is `lines_per_second`, and a test holds that a panel may still be called "speed".

### Known loose ends

Small things found by the final review and left as they are. None affects the default video.

- `--hz` has no upper limit. Above about 15 lines a second at 60 frames a second the dot is drawn as a blur while the captions still talk about a dot.
- An act empties its stills folder before it runs, so a run that crashes leaves that act's stills missing until the next good run. With the default `--out` these are the article's pictures. The layout-check command in the README writes to the default folder too (it rewrites the same stills).
- An unwritable `--media-dir` fails with a Manim traceback rather than a one-line message. With the share unmounted the message names the path but gives the reason as "File exists".
- With 13 to 23 lines (and 37 to 45, 59 to 63) the thinned row numbers all fall on field 1's rows, so only one field color shows beside the table.
- `build_script.py` would print a time just under a minute boundary as "0:60.0". No such time occurs now.
- The numbers card rounds for the viewer (64 millionths of a second, 1/60 of a second); the article's reference table gives 63.6 µs and 1/59.94.
- The interlace card draws the nine-line toy, whose rows slope steeply, under a caption saying a real screen's rows slope "a little".
- Code: the colorburst sine is written in both `overlay.py` and `raster.py`; card and speed-scale positions are written in `overlay.py` rather than on the layout grid; `AlignedTrace` is given a fresh `row_axis` rather than the stage's own; `layout.PX_PER_UNIT` and `qa.extract_stills` are unused; two docstrings are out of date (`layout.py` still says "Now drawing", `avlib/__init__.py` lists two modules).
- Tests write Manim's text cache into `./media/texts`.
- `docs/reference_index.md` says `python3` where the venv's interpreter is meant.
- With a landmark only just missed, a caption waits for the next one: up to one line, or in Acts 4 to 6 up to one pass or one picture. At the default settings no caption waits more than 3 seconds beyond its reading time, except the two in Act 6 that are meant to last a whole picture each.

Closed by the second cut: the "look here" frame now has a layout-check entry; `--help` names every output file; the unused `Settings.stills_only`, the unreachable branch in `main` and the reused variable name are gone.
