# Appendix B: color on one wire. Implementation Plan

> **The appendices were relettered on 2026-12-25.** This video is now appendix B1; it was B when this plan was written. B, C, D, E and F became B1, B2, B3, C and D. The text below is a record and keeps the old letters.

> **For whoever picks this up:** the task list near the end is kept up to date in the same commits as the work. A ticked box means the thing is done, tested and committed. Work top to bottom.

**Goal:** One video, with article and narration script, that shows a newcomer how a color picture rides on the black-and-white signal of parts 1 to 3 (a small fast ripple on top of the brightness: its size is how strong the color is, its timing against the colorburst is which color), and why getting the two apart again inside the television is hard.

**Architecture:** The same shape as chapters 1 to 3. A toy composite encoder and three ways of taking the signal apart again are pure functions of the one clock (`avlib/color.py`). New panels only draw what the model says (`avlib/color_panels.py`, on the grid in `avlib/color_layout.py`). Scenes only say what happens (`viz/ntsc_color.py`). Nothing that already exists is edited: other people are building chapter 3 and the other appendices in the same repository.

**Tech stack:** Python 3.12, Manim Community 0.22.1 (Cairo), NumPy, Pillow, pytest, ffmpeg.

**Spec:** `viz/ntsc_color_prompt.txt` (the author's request, verbatim, and the brief built from it), under the series brief `INITIAL_VIZ_PROMPT.txt` and the project guide `CLAUDE.md`.

## Global constraints

- Audience: no signal theory, no electronics. One idea per act. On screen: ripple, bigger, smaller, earlier, later, in step. Never: formulas, "quadrature", "I and Q", "vector", "heterodyne", "spectrum", "subcarrier", "phase", "chroma", "luma". The article names the engineers' words once, in an aside.
- Clean room: never open `../claude`, `../codex`, `../fable`, `/wintmp/analog_video/blog_old`.
- Every number on screen or in the article comes from the reference index and is cited below to document and PDF page.
- One clock. Panels that share an axis share one mapping object. Nothing is positioned by eye.
- The clock never stops while the stage can be seen. Acts ask for landmarks, never fixed times, and must hold at any `--hz` and `--pace`.
- Noto Sans only; Manim `font_size` 18 or more; labels never ride on moving marks; a caption that does not fit is reworded.
- Hues: every color added to the palette passes the contrast check against the background; anything told apart by hue alone also has a name or a position.
- A render is not done until it has been looked at, at full and half size.
- Defaults: `--hz 0.5`, `--pace 1.5`, `--lines 9`. American spelling in everything a viewer or reader sees.
- Output goes to `/wintmp/analog_video/blog/ntsc_color/`; keep `./media` small; commit at milestones; never push.
- No existing file is edited. Anything needed from a shared module is wrapped or subclassed here.

## Review focus

1. The encoder is the real one, to the fourth decimal: the toy's 75% color bars must come out at the brightness, ripple size and timing of SMPTE 170M's own table (p.18). Only the ripple's rate and the burst's length are exaggerated.
2. What a television "paints" is always computed from the signal on the wire, never from the picture that was sent. A flat patch of color must come back exactly; the two failures must come out of the arithmetic, not be drawn in.
3. The plot of the signal, the row painted under it and the dot are one axis: the dot on the row is under the pen on the plot at every moment the dot is lit.
4. `--hz` and `--pace` far from the defaults, `--lines` 5 and 13, `--ripples` at both ends: no caption cut short, every still lint-clean, every announced change still going on when its words have been read.
5. Nothing stands still except behind the one full-screen card.

## Design

### The story

"The brightness signal was full. So the color rides on top of it, as a ripple, and its timing is the message."

| Act | The viewer learns | On screen |
|---|---|---|
| Hook | a color picture travels on the same one wire as a black-and-white one | the toy screen at full speed, gray bars; color comes in; a pair of lamps says what the signal carries |
| 1 · A ripple on top | the brightness signal was left exactly as it was; color was added as a small fast ripple riding on it; a black-and-white television paints the brightness and never notices; the toy's ripple is drawn fat | one line of color bars: the signal's plot; under it, on the same axis, the row a color television paints and the row a black-and-white one paints |
| 2 · How big | the ripple's size is how strong the color is; no ripple is gray; the brightness underneath does not move | a picture that goes from gray to strong red across the line: the ripple grows, the color row goes from gray to vivid, the black-and-white row stays one flat gray |
| 3 · When | the ripple's timing is which color; timing is measured against the colorburst, the bare ripple that starts every line; the television keeps a steady ripple of its own going, in step with the burst | a picture whose ripple arrives steadily later across the line; a close-up of the ripple against the television's own; a band of color above the close-up, so that where the crest falls is literally a color; then the color bars |
| 4 · Getting it back out | the television gets one signal and must pull it apart; the simple way (smooth part is brightness, fast part is color) is fooled by fine detail (false color) and leaves ripple behind where colors meet (dots); sped up, the false color shimmers and the dots crawl; three ways out | the picture sent and the picture painted, side by side; the signal, what is taken as brightness and what is taken as color, stacked on one axis; a card with the three doors |
| 5 · Timing is color | color is told by timing, so a timing error is a color error; a few billionths of a second is enough; a tape cannot hold timing that steady | one flat color; its ripple slips a tenth of a cycle late and early; the row changes color while nothing else about the signal looks any different |

Changes of order from the brief's starting list: its item 2 (size and timing) is two acts, because each needs its own picture; its item 4's link back to tape is a whole short act, shown and not only said, and comes after the doors so the video ends pointing at the main chapters.

### The miniature and its sources

All from `/wintmp/analog_video/docs/_index` (the survey for this video is `_index/coverage/part3_and_appendices.md`, section D). Page numbers are PDF pages. Every quote was checked against `docs/<slug>/pages/pNNN.txt`.

| Fact | The real thing | The toy | Source |
|---|---|---|---|
| Color was added without changing the black-and-white signal | hue and saturation information "is added in such a way that it is ignored by a black-and-white receiver" | a black-and-white row that paints the brightness only | `us_color_tv_fundamentals` p.73 |
| When | approved 17 December 1953; regular service from 23 January 1954 | article only | `us_color_tv_fundamentals` p.67 |
| It had to fit in the same channel | "composite video has to be viewed as an early form of compression" | article only | `engineer_guide_encoding_decoding` p.5 |
| The ripple's rate | 3.579545 million cycles a second; 227.5 cycles to a line | 36.5 cycles to a line (`--ripples`), so 18¼ a second at the default speed | `smpte_170m` p.7, p.8 |
| Why the odd half | the ripple flips from one line to the next, which hides it on black-and-white sets | the toy keeps the half; it is what makes the dots crawl | `gvg_ntsc_studio_timing` p.24; `engineer_guide_encoding_decoding` p.6, p.24 |
| How a color becomes a signal | brightness is 0.299 red + 0.587 green + 0.114 blue; the ripple is 0.4552 (blue less brightness) on one beat and 0.8115 (red less brightness) a quarter cycle away; brightness scaled by 0.925 and raised 7.5 | the same arithmetic, exactly (`color.encode`) | `smpte_170m` p.4, p.7, p.16 |
| Color bars | 75% bars: brightness, ripple size and timing of each bar | the test picture; the model is tested against the table | `smpte_170m` p.18 (Table 3) |
| Size is strength, timing is which color | "The radius of the dot is the chroma amplitude which is proportional to the saturation, and the angle is the phase." | acts 2 and 3 | `engineer_guide_encoding_decoding` p.9 |
| The colorburst | 9 cycles of bare ripple after each sync pulse, starting 19 cycles after the sync edge, 40 IRE from trough to crest | 2 cycles, starting where part 1's burst starts, the same 40 IRE | `smpte_170m` p.8 (Table 1), p.9 (Table 2), p.10 (Fig. 6) |
| What the burst is for | "it is necessary to send a reference subcarrier separately. This is the purpose of the burst" | "the television keeps a ripple of its own going, in step with it" | `engineer_guide_encoding_decoding` p.10 |
| The two parts cannot be pulled apart perfectly | "Ideal separation is impossible and there is always some crosstalk." | act 4 | `engineer_guide_encoding_decoding` p.34 |
| The simple way | "a notch filter centred around subcarrier frequency which removed chroma from the composite signal as well as removing high frequency luminance. The resulting picture was quite soft" | `color.SimpleSeparator`: the average over one ripple is brightness, the rest is color | `engineer_guide_encoding_decoding` p.35 |
| False color on fine detail | "Herringbone suits and zebras at the right distance from the camera" give detail "indistinguishable from chroma frequencies" | fine black-and-white stripes, a little coarser than the ripple | `engineer_guide_encoding_decoding` p.35; `composite_decoder_wp` p.4 |
| Dots where colors meet, and they crawl | "The dots are quite apparent at color-bar transitions" (under the heading "Dot Crawl") | a green block against a magenta one | `ennes_tv_broadcasting_systems_maintenance` p.167 |
| The two faults' names | "cross-color" and "cross-luma" (or "cross-luminance") | article's aside only | `composite_decoder_wp` p.4; `engineer_guide_encoding_decoding` p.34 |
| Doors out | line combs ("The delays needed are of one line period"); Y and C on separate wires | one card | `engineer_guide_encoding_decoding` p.38; `tek_ntsc_video_measurements` p.40 |
| How steady the timing must be | "a signal time-base accuracy of a few nanoseconds"; a color error "becomes noticeable at ±10°" | act 5: the ripple a tenth of a cycle (36 degrees) late, `--slip` | `ennes_tv_broadcasting_systems_maintenance` p.150 |
| One ripple lasts | 279.37 billionths of a second; one degree of it is 0.776 billionths | article's table | `gvg_ntsc_studio_timing` p.30 |
| Why tape and color fought | "The stability required of the color subcarrier is orders of magnitude greater than an electromechanical servo can deliver." | act 5's last captions | `ampex_videotape_recording_1986` p.78 |

Nothing the video says needed a source outside the index, so nothing was added to the knowledge base.

### The model (`avlib/color.py`), all in line periods and IRE units

- `encode(rgb) -> (ire, size, angle)` and `decode(ire, size, angle) -> rgb`: SMPTE 170M's arithmetic, both ways. `angle` is in degrees on the standard's own scale (the burst is at 180). `late_of(angle)` is the same thing in the video's words: what fraction of a cycle after the burst's crests this ripple's crests come.
- `ColorPicture`: pieces across the width of a picture, each with a brightness, a ripple size and a ripple timing at its two ends (so a patch of flat color, a color growing stronger and a color going round the wheel are all one kind of thing). `BARS`, `STRENGTH`, `WHEEL`, `DETAIL`, `FLAT` are the five the acts use.
- `ColorSignal(scan, picture, cycles)`: the signal on the wire. `scan` is one of part 1's models (`LineLoop`, `MiniRaster`) built from the picture's brightness, so sync, blanking, the beam and the rows are part 1's, untouched. On top of its `level(tau)` the signal adds `wave(tau)`: the burst after each sync pulse, and during the picture the ripple the picture asks for at the place the beam has reached. `composite = level + wave`. `ripple(tau) -> (size, angle)`. `rgb(tau)` is what a television that could separate perfectly would paint, `gray(tau)` what a black-and-white one paints. `fade_in(at, over)` brings the color in; `show(at, picture)` changes the picture; `slip(at, late, period)` makes the picture's ripple swing late and early against the burst (act 5).
- `repeat`: line periods after which the whole signal repeats (two lines for a line loop, two pictures for a raster, because of the odd half cycle).
- `Separator(signal)`: a television's way of pulling the two apart, tabulated once over one repeat. `brightness(tau)`, `color_part(tau)`, `ripple(tau)`, `rgb(tau)`. Three kinds, same questions answered:
  - `SimpleSeparator`: the average over exactly one ripple is the brightness; the rest is the color. Exact on flat color; fooled by detail; leaves a bump at a color edge.
  - `LineComb`: half the sum of this line and the line before is the brightness; half the difference is the color. Not used on screen; it is Appendix C's starting point and is tested here.
  - `TwoWires`: brightness and color never mixed. Not used on screen; Appendix D's starting point.

### Layout (`avlib/color_layout.py`; frame, margins, title and caption band as chapters 1 to 3)

```
 Line stage (acts 1, 2, 3, 5)                                 Separation stage (act 4)
 title                                                        title
 "Signal on the wire"                                         "Picture sent"   "Signal on the wire"
 +-------------------------------------------------------+    +----------+     +--------------------------+
 | PLOT  one line across (LINE_AXIS)                      |    | screen   |     | WIRE                     |
 +-------------------------------------------------------+    +----------+     +--------------------------+
 "A color television paints"                                  "Picture painted" "Taken as brightness"
 [      |  ROW: the line being painted, same axis        ]    +----------+     +--------------------------+
          white  yellow  cyan  green  magenta  red  blue      | screen   |     | BRIGHT                   |
 "A black-and-white television paints"  (acts 1, 2)           +----------+     +--------------------------+
 [      |  ROW                                            ]                     "Taken as color"
   or  "The ripple, up close"  (acts 3, 5)                                      +--------------------------+
 +------------------------------+   -- the television's own                    | COLOR                    |
 | names, color band, close-up  |   -- arriving now                            +--------------------------+
 +------------------------------+                                               (all three on SEP_AXIS)
 caption                                                      caption
```

- One `AxisMap` for the plot and the rows under it (a line period across). The rows' picture area runs from the moment the picture starts to the moment it ends on that axis, so each stretch of signal is directly over what it paints.
- One `AxisMap` for the three plots of the separation stage.
- The close-up shows two cycles of the television's own ripple (fixed) and, over it, the ripple arriving now. A band of color above it runs from one crest of the television's own ripple to the next: a crest of the arriving ripple falls under the color it means. Six names sit over the band, in two rows.
- The hook uses chapter 1's screen box and title block.

### Command line (`viz/ntsc_color.py`)

`--lines` (odd, 5 to 63, default 9: the hook and act 4), `--hz` (0.5), `--pace` (1.5), `--ripples F` (ripples to a line: a whole number and a half, 34.5 to 60.5, default 36.5), `--slip F` (act 5: how far the ripple slips, in cycles; more than 0, at most 0.25; default 0.1), `--act` (all, hook, 1 to 5, capstone), `--frames K` (pictures in the capstone, default 2), `--quality`, `--out` (default `/wintmp/analog_video/blog/ntsc_color`), `--media-dir`, `--jobs`, `--stills-only`. The capstone is the separation stage running with no captions.

## File structure

```
viz/avlib/color.py           encode, decode, ColorPicture, ColorSignal, Separator and its three kinds
viz/avlib/color_layout.py    boxes and shared axes for the two stages; this video's palette
viz/avlib/color_panels.py    WavePlot, ColorScreen, BarNames, CloseUp
viz/ntsc_color.py            the acts and the command line
tests/test_color.py  tests/test_color_panels.py  tests/test_ntsc_color_cli.py
blogs/ntsc_color/            article.md, build_script.py, script.md, media -> the share
```

## Tasks

### Task 0: Plan

- [x] Read the project guide, the briefs, the newest chapter and the engine; look at finished stills.
- [x] Read section D of the coverage file; check every quote to be used against its page text.
- [x] Write `viz/ntsc_color_prompt.txt` and this plan. Commit.

### Task 1: The model

**Files:** Create `viz/avlib/color.py`. Test: `tests/test_color.py`.

- [x] Step 1: Tests first, red. `encode` gives SMPTE 170M's 75% bars to four decimals and its 100% bars to one; `decode` undoes `encode`; gray has no ripple; `late_of`. `ColorPicture` refuses gaps; `BARS` has seven bars of equal width; the three teaching pictures are what they say. `ColorSignal`: the level is part 1's; the burst is 2 whole cycles of 20 IRE starting where part 1's burst starts and in step with the standard's reference; the ripple flips from line to line; over a bar the wave has that bar's size and crests when the table says; `composite = level + wave`; `vertices` is exact at steps; `rgb` gives back the bars' colors and `gray` their grays; `fade_in`, `show`, `slip`; `repeat`. `SimpleSeparator`: exact on the middle of a flat bar; stripes come out as color (and out of the brightness); a bump is left at a color edge, of opposite sign on the next line; refuses a signal that never repeats. `LineComb`: exact on a picture that is the same on every line, stripes and all. `TwoWires`: exact everywhere.
- [x] Step 2: Implement. Run green. Commit. (50 tests, under a second.)

### Task 2: Layout and panels

**Files:** Create `viz/avlib/color_layout.py`, `viz/avlib/color_panels.py`. Test: `tests/test_color_panels.py`.

- [x] Step 1: Tests first, red: boxes sit in the safe frame and do not overlap; the plot and the rows hold one axis object, and the dot on a row is under the pen on the plot whenever it is lit; a bar's name is centered under its bar; the three plots of the separation stage hold one axis object; the close-up's crest marker is under the band's color for that ripple, and at the band's left end during the burst; a row paints what the model says (pixel checks: the bars' colors in order; a gray row for the black-and-white television); the new palette passes the contrast and color-blind checks; every stage is lint-clean while it runs.
- [x] Step 2: Implement. Run green. (23 tests.)
- [x] Step 3: Render one still of each stage, look at them at full and half size, fix what is wrong. Commit.

### Task 3: The acts and the command line

**Files:** Create `viz/ntsc_color.py`. Test: `tests/test_ntsc_color_cli.py`.

- [x] Step 1: Tests first (mirroring `tests/test_tbc_cli.py`, kept lean), red: `--help` is the header and names every option; defaults; bad arguments refused with a reason; file names; a tiny real render has the promised length and format; every act lint-clean with every caption readable at three settings; forbidden words never appear in a caption; the clock never stands still; each announced change (the color coming in, the slip) starts after its words; pace stretches captions and the card.
- [x] Step 2: Write the acts. For each: `--act N --stills-only --quality medium`, look at the stills, fix. Commit as each act runs clean.
- [x] Step 3: Draft render of the whole video; stall check; look at frames around each change. (Act 4 and the opening were rendered at low quality and their frames read; the whole video went straight to the final render. See "As built".)

### Task 4: Final render and review of the stills

- [x] Render 1080p60 to `/wintmp/analog_video/blog/ntsc_color/` with `--jobs 2`. `ffprobe` frame count equals the timing file. `tools/qa/stalls.py`. Read every beat still at full and half size; fix; render again if anything changed. Commit.

### Task 5: Words

- [x] `blogs/ntsc_color/article.md`, `build_script.py`, generated `script.md`, the `media` symlink. Every picture the article links to exists. Commit.

### Task 6: Finish

- [x] Whole test suite once. Fill in "As built" and "Known loose ends". Commit. (622 passed in 16 min 54 s, with two other jobs running on the machine.)

## Risks

- **A wide, densely sampled plot redrawn on every frame is slow.** The composite of one line is about a thousand points; the separators are tabulated once per act, not per frame.
- **The toy's fat ripple makes its side effects fat too.** A black-and-white television really does show the ripple, faintly; drawn at the toy's scale it would be bold stripes and would contradict "never notices". The black-and-white row therefore paints the brightness alone, and the article says so under "What we simplified".
- **Blue on black is dim.** The bars' colors are the standard's; they are a picture, not marks, and every bar is also named in text under the row.
- **The small screens of act 4 are small.** Stripes about six pixels wide at 1080p. If the stills do not read, widen the left column.

## As built

Built 2026-12-22 on branch `worktree-agent-aa5e85469cde60cc5`. The video is 4:59.4 at the default settings (17,964 frames at 60 a second): the opening and five acts, 31 captions, one card.

What changed from the plan above, and why:

- **The order is the plan's**, which already differed from the brief's starting list: its item 2 (size and timing) is acts 2 and 3, because each needs its own picture, and its one-caption link back to tape is act 5, shown and not only said, after the three ways out.
- **Four captions were cut or merged to reach five minutes.** The first cut ran 5:46. Act 1 lost "A color television reads the ripple as color" (the row's heading says it). Act 3's introduction of the close-up and of the sliding ripple became one caption. Act 5 lost the caption giving a ripple's length as 279 billionths of a second; the figure is in the article's table. Act 5's still of the ripple at its earliest is taken under the next caption, so nothing waits for it.
- **What is left of the last sweep is drawn as the dimmed trace, not as a band.** The plan feared that the ripple turning over from line to line would flicker. It does not: the old trace is rubbed out a little ahead of the pen and the new one is written behind it, so the two are never side by side. A band looked like a different kind of thing. `ColorSignal.band` is still in the model, tested and unused.
- **The close-up is as wide as the plot** and shows 1.6 cycles, so the six color names fit over the band in one row at the places their crests fall. Its key sits on the heading's line.
- **The rows keep their glow longer** (0.8 of it is left when the dot comes round, not 0.5). At 0.5 the older half of a row was too dim for its colors to be told apart.
- **Act 4 has a third screen.** At five pictures a second the three plots are a blur, so they fade out and a large copy of the painted picture takes their place (`color_layout.BIG`). The false color and the dots are much easier to see on it than on the small screen. The two share an area: a scene shows one or the other.
- **"The dots crawl" became "the dots flicker".** With eight rows the toy's dots change from picture to picture but do not march up the screen as real ones do. The article gives the engineers' name, dot crawl, in its aside.
- **The opening's two lamps are one column with one lit at a time** ("Brightness" / "Brightness and color"), the existing `tape_panels.ChipColumn`.
- **The opening does not run at full speed.** It was first built that way, as chapter 1's opening is. The stall check on the first 1080p60 render listed seven still stretches in it, 24 seconds in all: a steady picture at full speed is the same picture on every frame, however fast the clock is running. The opening now runs at eight lines a second (`Hook.SPEED`): the dot is seen painting the bars about once a second, and its two trips back to the top of the screen (1.17 lines with nothing lit) are over in 0.15 seconds. The screen's glow is longer there (0.8) so the picture stays whole. A test holds the speed and the longest dark stretch.
- **`DETAIL` became `color.detail(cycles)`**: the stripes' width follows `--ripples`, so that they stay a little coarser than the ripple at any setting.
- **The final video was joined from two runs.** Acts 1 to 5 are from the first full render (`--jobs 2`, 14 minutes). The opening was rendered again by itself after the change above, and the six were joined and the timing file rebuilt with the script's own `join` and `production.write_combined_beats`, as `main` does. Nothing in acts 1 to 5 changed between the two runs.
- **No draft of the whole video was made.** Every act's stills were read at medium quality, act 4 and the opening were rendered at low quality and their frames read, and the whole video was then rendered once at 1080p60 and checked.
- **No web research was needed** and nothing was added to the knowledge base. Every number on screen (227½; a tenth of a cycle is the toy's own) and in the article is from the index.
- **"S-Video" is the brief's word.** The index has no document about S-Video. That brightness and color can travel on two wires is sourced (`tek_ntsc_video_measurements` p.40, `composite_decoder_wp` p.2); the name is used on the card and in one caption because the series calls appendix D by it.
- **Nothing that already existed was edited.** `ColorScreen` subclasses `crt.CRTScreen`, the acts subclass `scene.ActScene` directly, and the lamps, the card and the title block are the existing ones.
- **Tests first, with one lapse.** The model's and the panels' tests were written and seen to fail before their code. The command-line tests were written before the script but first run after it; they failed then for a real reason (the large screen did not exist yet). There is no test that `--jobs 2` gives the same result as one job (the other chapters have one; it was left out to keep this file's run under two minutes); the final render used `--jobs 2`.

**Rendered again in part on 2026-12-25** (the author's changes to titles and letters, `site/prompt_2026-12-25_answers_3.txt` and `site/prompt_2026-12-25_editorial.txt`): the title became "Color and brightness on one wire", the label Appendix B1, and act 4's captions name B2 and B3. The opening and act 4 were rendered again at 1080p60 and joined with the other acts as they were: 17,975 pictures where there were 17,964: two captions of act 4 are a little longer. The flash check reports nothing. Every still stretch the stall check finds is behind a card. Frames of the new title and of each changed caption were looked at, at full and half size. The video as it was is in `before_relabel_2026-12-25/` beside it on the share. The end card and the YouTube files were made again.

### Known loose ends

- **The dots are small.** On the small painted screen the mark where green meets magenta is about twelve pixels wide at 1080p. The large screen helps; a picture with more color edges would help more.
- **The black-and-white television is too good**: it paints the brightness alone. A real one shows the ripple faintly. The article says so.
- **The burst is in the close-up for a tenth of a second per line.** The close-up draws the ripple arriving now, and the toy's burst is two ripples long. The caption about the burst points at it in the plot instead.
- **In act 3 the bars go by quickly in the close-up** (a quarter of a second each at the default speed). Timing is taught on the slow picture before them.
- **`LineComb` and `TwoWires` are tested but never drawn.** They are appendix C's and D's starting points. `LineComb` is exact here because every line of the toy's pictures is the same; a picture that changes from line to line needs a `ColorPicture` that does, which does not exist yet.
- **The article does not link to part 3 or to appendices C and D**: closed once they were in the tree (2026-12-22); it links all three.
- **S-Video has no source of its own**: closed by appendix D (`web_s_video` in the index); the article now links to it.
- **Color flicker: checked and fixed (2026-12-22).** `tools/qa/flashes.py` reported act 4's large screen at five pictures a second (210 to 215 seconds; about six flashes a second over a fifth of the frame). `ColorScreen` now holds a whole picture once it repaints more than 2.5 times a second, as the black-and-white television does (`crt.held`, see part 1's plan): the false color still changes from picture to picture, but the screen no longer goes dark between repaints. The opening and act 4 were rendered again and joined with the rest; the timing file is the same to the frame (17,964 frames); the flash check reports nothing and the stall check what it did before. The earlier file is kept in `before_flash_fix/`.
- **Gamma is ignored.** The colors are the signal's own values shown directly.
- **No recorded narration.** `blogs/ntsc_color/script.md` is the script for one.
