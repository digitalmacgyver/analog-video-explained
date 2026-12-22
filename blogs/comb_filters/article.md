# Comb filters: telling color from detail

*Analog video from the ground up, appendix C.*

[Appendix B](../ntsc_color/article.md) put a color picture on one wire: the
old black-and-white brightness signal, with a small fast ripple on top to
carry the color. It ended with the hard half of the job. A television is
handed the two added together and has to pull them apart, and the simple way
of doing that goes wrong in two places. Fine stripes are painted in color
that was never sent, and dots are left where two colors meet.

This post walks through the animation
[`comb_filters.mp4`](media/comb_filters.mp4), which shows the cure. It is
called a comb filter, and it comes in several kinds. You will meet the names
"2D", "3D" and "adaptive" in television menus, on the chips inside
televisions and recorders, and in capture software. By the end you will know
what each one does, what each still gets wrong, and why they were built in
that order. No electronics background is
needed, but appendix B is: this one starts where it stopped.

The toy is the same as before, with more lines so that a picture can change
from top to bottom: 15 lines to a picture and 36½ ripples to a line, drawn
slowly. What was changed from the real thing is listed under
[What we simplified](#what-we-simplified).

## Where appendix B stopped

![The toy screen painted the simple way: stripes in false color](media/stills/comb_filters_hook/01_where_appendix_b_ended.png)

This is appendix B's last picture, painted by a television that separates
the signal the simple way: whatever changes slowly is brightness, and
whatever is fast is color. The fine black-and-white stripes on the left are
fast, so they are taken for color and painted in bands of it. Where the
green patch meets the magenta one, a piece of ripple is left behind in the
brightness on every row.

![The same screen painted through a comb filter: clean](media/stills/comb_filters_hook/02_a_comb_filter.png)

Here is the same signal painted by a television with a comb filter. Nothing
about the signal has changed. The television has only become cleverer about
which part of it is which.

## The clue in the signal

The simple way looks at one moment of the signal and asks: is this fast? A
comb filter asks a different question. It compares the signal with itself,
one line apart.

![This line of signal drawn over the line before it](media/stills/comb_filters_act1/01_two_lines.png)

The plot shows two lines of the signal at once. The amber one is the line
the dot is painting now. The teal one is the line before it. On the small
screen, the ring marks the place on the line before that the dot's place is
being compared with. It is two rows up, not one, because a picture is sent
as two passes of alternate rows, as in [part 1](../simple_cvbs_signals/article.md), and "the line before" is the
row above in the same pass.

In most of a picture, one line is very like the next. So the two curves lie
on top of each other: across the stripes you can only see the amber. But
look at the short burst of ripple at the start of the line, and at the
colored patches.

![Up close: the two ripples are mirror images](media/stills/comb_filters_act1/02_upside_down.png)

The ripple on this line is upside down compared with the line before. The
close-up shows the two as mirror images.

That was built in. The real signal has exactly 227½ ripples to a line. After
a whole number of ripples the next line would start in step with this one.
The odd half ripple puts it exactly out of step: where one line has a crest,
the next has a trough. The toy has 36½, so it does the same.

Now the arithmetic is easy.

![Adding the two lines: the ripples cancel](media/stills/comb_filters_act1/04_add.png)

**Add the two lines.** A crest lands on a trough and the ripples cancel.
What is left (halved, because there were two lines) is the brightness.

![Taking one line from the other: the brightness cancels](media/stills/comb_filters_act1/05_take_away.png)

**Take one from the other.** Now it is the brightness that cancels, because
it was the same on both lines, and what is left is the ripple: the color.

The fine stripes come through this correctly. They are the same on both
lines, so they stay in the sum and vanish from the difference. They are
never taken for color at all. And nothing was smoothed, so the edge between
green and magenta is clean too.

![Whole pictures: the simple way, and comparing lines](media/stills/comb_filters_act1/07_side_by_side.png)

Engineers call this a **line comb**. The odd name comes from a graph this
post does not need: drawn the engineers' way, what such a filter lets
through looks like the teeth of a comb.

## Where two lines differ

All of that rested on one line being like the next. In appendix B's picture
every line was the same. Real pictures change from top to bottom.

![A patch's edge: the line before is not alike](media/stills/comb_filters_act2/02_an_edge.png)

Here the colored patches have been cut short, so they have a top edge and a
bottom edge. On a line at an edge, the line before is not alike: one of the
two has a colored patch and the other is plain gray. In the picture the dot
is on the top line of a patch. The amber line has a ripple and the teal line
before it has none, so there is nothing to cancel it. Adding the two leaves
half a ripple in the brightness. Taking one from the other finds only half
the color. On the line just under a patch it is the other way about, and the
comb finds color on a line that had none.

On the screen, half a ripple in the brightness is a row of dots. They hang
along the top and bottom edge of anything colored, and engineers call them
hanging dots.

The cure is to stop insisting on the line before.

![The comb leans on whichever neighbor is more alike](media/stills/comb_filters_act2/03_the_more_alike_neighbor.png)

A line has two neighbors: the one above and the one below. On the top line
of a patch, the line above is no use, but the line below is part of the same
patch. On the bottom line it is the other way round. So this comb looks at
both and leans on whichever is more alike. The ring on the small screen
shows which one it has chosen: here, on a top line again, the line below.

![Whole pictures: a line comb, and one that picks its neighbor](media/stills/comb_filters_act2/04_side_by_side.png)

On the left is the line comb: dots along the top and bottom of the patches,
and thin color there. On the right, the comb that picks its neighbor: no
dots.

It looks up and down as well as along the line, and engineers call it a
**2D comb**.

## Back in time

A 2D comb still needs some neighbor that is alike. Here is a picture where
there is none.

![Leaning stripes: no neighbor is alike](media/stills/comb_filters_act3/02_no_neighbor_alike.png)

The stripes now lean. On every line they have moved along a little, so no
line matches the one above or the one below. In the top plot the two sets of
stripes are out of step. An honest comb has nothing to lean on, and it falls
back on the simple way. The false color is back.

There is one more place to look.

![This line over the same line of the picture before](media/stills/comb_filters_act3/03_one_picture_earlier.png)

A television picture is sent again and again, about thirty times a second.
So for every spot on the screen there is the same spot, one whole picture
earlier. If nothing has moved, it is exactly alike: stripes, edges and all.

And the ripple there is upside down again. A picture has 525 lines, an odd
number. With 227½ ripples to a line, a whole picture holds 119,437½ ripples:
once more, a whole number and a half.

![Up close: this picture's ripple and the last picture's are mirror images](media/stills/comb_filters_act3/04_upside_down_again.png)

So the same arithmetic works. Add this picture to the one before and the
ripple cancels. Take one from the other and the brightness cancels.

![Whole pictures: a 2D comb, and comparing with the picture before](media/stills/comb_filters_act3/05_side_by_side.png)

On a picture that is standing still this is exact. There is no false color
on the leaning stripes and no dots anywhere. It looks back in time as well
as up, down and along, and engineers call it a **3D comb**.

Notice what it has not done. It has not sharpened anything or added any
detail. Every stripe on the right-hand screen was in the signal all along.
The comb only stopped mistaking it for color.

## When something moves

"If nothing has moved" was doing a lot of work in that sentence.

![The patches slide; the 3D comb leaves a mess where they moved](media/stills/comb_filters_act4/03_a_mess.png)

Here the colored patches slide across the stripes and back. Wherever
something has moved, this picture and the one before are not alike, and the
3D comb is in the same trouble as the line comb at an edge, only worse. It
adds and subtracts two different pictures. The result is a mess of dots and
false color, and the mess follows the movement around. Everything that kept
still is as clean as before.

## Spot by spot

No one way of comparing is right everywhere. So a good comb does not pick
one. It decides again at every spot of the picture.

![A map of which way was used at each spot, beside the picture](media/stills/comb_filters_act5/04_moved.png)

The left-hand screen is a map of what this comb did. Each spot is colored by
which way it leaned:

- **Where nothing has moved**, it compares with the picture before. That is
  most of the picture, and there the result is exact.
- **Where something has moved**, it falls back on the lines above and below,
  like the 2D comb.
- **Where even those are not alike**, it falls back on the simple way.

Engineers call this an **adaptive comb**. It is not perfect. Look at the
strip just behind the moving patches, where leaning stripes have just been
uncovered. They are new, so the picture before is no use, and they lean, so
the neighboring lines are no use either. That strip is painted the simple
way, false color and all. But the patches themselves are clean, and the mess
of the plain 3D comb is gone.

![The four kinds and their names](media/stills/comb_filters_act5/06_the_names.png)

The numbers in the names count directions. Working along one line is one
direction. Looking up and down as well makes two. Looking back in time makes
three.

## Two doors out

Two things about all this lead to other parts of the series.

**Every line has to arrive on time.** A comb lays one line over another, or
one picture over another, and expects each spot to fall exactly on the same
spot. The signal off a videotape does not do that: its lines arrive early
and late, as [part 2](../helical_scan_timing/article.md) showed. Until that
is put right there is nothing to compare. Putting it right is the job of the
time base corrector of [part 3](../time_base_correction/article.md). The two
are separate machines doing separate jobs. A comb filter does not correct
timing, and "2D" and "3D" are not kinds of time base corrector. One chip
made for televisions and recorders does both jobs, and its maker lists them
as two separate features.

**None of it is needed if the two never share a wire.** The whole problem
comes from adding brightness and color together. Keep them on two wires all
the way and there is nothing to pull apart. That is S-Video, and [appendix D](../s_video/article.md).

## The ladder in numbers

How far out is each television's idea of the brightness, on average over
the whole picture? This is measured on the toy, in the signal's own units,
where white is 100. A zero means exact.

| | Patches with edges | Leaning stripes, still | Leaning stripes, patches sliding |
|---|---|---|---|
| The simple way | 8.1 | 8.3 | 7.5 |
| Line comb | 1.8 | 6.4 | 5.8 |
| 2D comb | 0 | 7.5 | 6.8 |
| 3D comb | 0 | 0 | 1.6 |
| Adaptive comb | 0 | 0 | 0.5 |

Each rung is exact where the story says it is, and wrong where the story
says it is wrong. One figure looks out of order: on the leaning stripes the
plain line comb does a little better than the 2D comb. The toy's 2D comb
refuses to lean on a neighbor that is not alike, and on those stripes that
leaves it with the simple way. The line comb leans regardless, which
happens to help a little there and is what makes the dots at an edge.

## What the engineers call it

The video uses plain words. If you read further you will meet these:

| In the video | The engineers' word |
|---|---|
| brightness | luminance, or luma; written Y |
| the color part of the signal | chrominance, or chroma; written C |
| the ripple | the color subcarrier |
| upside down | reversed in phase, or 180 degrees out of phase |
| pulling the two apart | Y/C separation; in capture software, chroma decoding |
| the simple way | a notch filter for the brightness and a bandpass filter for the color |
| fine detail | high spatial frequencies |
| color that was never sent | cross-color |
| ripple left in the brightness | cross-luminance; along an edge, hanging dots |
| two lines being alike | correlation between lines |
| comparing with the line before | a line comb |
| comparing with the picture before | a frame comb, or temporal comb |
| the lines above and below | 2D |
| the picture before as well | 3D |
| choosing spot by spot | adaptive, or motion adaptive |

The names are used loosely. In the ld-decode tools, which decode captured
video in software, "2D" is a three-line comb that weighs the lines above and
below, and "3D" already chooses spot by spot; the plain kind that always
uses the picture before is a separate setting. Their "1D" works along one
line only, which is this series' simple way.

## What we simplified

- **The toy is coarse.** It has 15 lines to a picture where the real signal
  has 525, and 36½ ripples to a line where the real one has 227½. A colored
  patch is only three lines tall in each pass, so the lines at its edges are
  most of it. Real dots and real false color are far finer.
- **In the side-by-sides, pictures run at two a second,** where a real set
  paints about thirty. That is slow enough to see the dot sweep, and slow
  enough that nothing on screen flashes faster than is safe to watch. On the sliding patches it has
  a side effect: alternate rows show the patch in two places at once,
  because the two passes that make a picture are painted a quarter of a
  second apart. A real set does the same thing, too quickly to notice.
- **The first line of each pass has no line before it.** The toy's line comb
  compares that one line with the line after instead.
- **"Alike" is the toy's own test.** Two lines next to each other carry the
  ripple opposite ways up, so the toy's 2D comb judges likeness from lines
  two apart, which carry it the same way up: it trusts the line above if the
  lines above and below match, or if this line matches the line two above.
  It calls two stretches alike if they differ by less than 1 unit on
  average, and not alike above 5. Real combs each have their own rule, and
  the documentation of one calls its rule a heuristic.
- **The leaning stripes lean at an awkward angle on purpose:** one where no
  line within two is alike. How a real 2D comb fares on leaning detail
  depends on the angle and on its rule.
- **The toy's 3D comb looks one picture back and no further.** Real ones may
  use pictures on both sides, and the two passes within a picture: one chip
  works across three pictures, and one software decoder across five passes.
- **The toy decides that something has moved** by comparing a spot with
  itself two pictures back, the nearest picture whose ripple is the same way
  up. Real combs detect movement in many ways and change over by degrees,
  and the join between their ways of working can itself be seen.
- **The movement is in steps,** about a twelfth of the picture's width at a
  time, out and back.
- **Nothing here has noise or timing error.** Both make lines less alike and
  make every comb's job harder.
- **Everything else is appendix B's:** the same fat ripple, the same short
  burst, and a television that reads the color out of the ripple perfectly
  once it has been separated.

## The real numbers, and where they come from

| Quantity | Value | Source |
|---|---|---|
| Ripples to a line | 227½ | SMPTE 170M-2004, p. 8 |
| The ripple turns over every line | "there are 227.5 subcarrier cycles per horizontal line, so subcarrier phase reverses every line" | Grass Valley Group, *NTSC Studio Timing* (1988), p. 24 |
| Lines to a picture | 525, in two interlaced passes | SMPTE 170M-2004, p. 8 |
| Pictures a second | 59.94 passes a second, two to a picture: about 30 | SMPTE 170M-2004, p. 1 |
| The ripple turns over every picture | "with 525 lines per frame, there are 119437.5 subcarrier cycles each frame. This causes subcarrier phase to reverse every frame." | Grass Valley Group, p. 24 |
| The simple way | "A bandpass filter centred on subcarrier was used to produce the chroma"; "older TV receivers wherein a 3.58 MHz trap is used" | Watkinson, *The Engineer's Guide to Decoding & Encoding* (1994), p. 35; U.S. patent 4,845,547 |
| Why "comb" | the graph of what the filter lets through is a row of evenly spaced "teeth" | Watkinson, p. 37 |
| Comparing lines | "The delays needed are of one line period"; "subtracting two adjacent lines that contain the same information will give you just the chroma signal" | Watkinson, p. 38; ld-decode tools, source of the chroma decoder (index entry `decode_projects`) |
| Lines are compared within one pass | line combs "work by correlating information in adjacent lines within video fields" | Schiller, *The Use of Ultimate Quality Composite Decoding* (Snell & Wilcox), p. 5 |
| Dots at an edge | "vertical transitions in the picture can cause artifacts such as 'hanging dots'"; "uncancelled chroma breaks through onto the luminance signal and causes dots at vertical transitions" | Schiller, p. 5; Watkinson, p. 40 |
| Half a ripple is left | the sum of a plain line and a colored one is the average brightness "with a chrominance ripple thereon having an amplitude C/2" | U.S. patent 4,845,547 (North American Philips, 1989) (index entry `web_comb_filters`, file 01) |
| Picking a neighbor | "an adaptive filter which selects the line above or the line below for combining with the line of interest in accordance with the color transitions about the line of interest" | U.S. patent 4,845,547 |
| The 2D comb | "an adaptive 3-line decoder that uses a heuristic to combine information from adjacent lines within a single field" | ld-decode tools, documentation of ld-analyse (index entry `decode_projects`) |
| When no line is alike | "it is necessary to revert to simple Y/C separation when comb mesh failure occurs" | Watkinson, p. 40 |
| The 3D comb on a still picture | "frame-comb filtering can actually provide perfect decoding but only if there is no movement" | Schiller, p. 5 |
| The 3D comb on a moving one | "With still images separation is perfect. However, even the slightest image motion will result in cross effects and blur."; "horrible results for moving images, but essentially perfect output for a still image" | Watkinson, p. 36; ld-decode tools, documentation of ld-analyse |
| Choosing spot by spot | "temporal-comb filters need to be switched off if there is movement. The alternative would be to use line comb filters. If the line-comb filter has a problem, typically in the case of sharp, vertical changes in color, then a simpler low-pass filter can be used."; "Each pixel is then individually considered" | Schiller, p. 5 |
| The same, in software | "a frame comb against the neighbouring frames where the picture is still ...; elsewhere a 2D line comb" | decode-orc, chroma decoder guide (index entry `decode_projects`) |
| The switch can show | "The switch between operating modes can be visible in an adaptive filter. It is particularly noticeable on moving objects" | Watkinson, p. 40 |
| Changing over by degrees | a line comb's share that "varies from zero for no motion to one for a large degree of motion" | U.S. patent 4,617,589 (RCA, 1986) (index entry `web_comb_filters`, file 02) |
| Pictures on both sides | "3-frame NTSC and PAL color separation"; "The 3D decoder uses a heuristic that combines information from lines across five fields." | Texas Instruments, product page of the TVP5160 decoder (index entry `web_comb_filters`, file 03); ld-decode tools, documentation of ld-analyse |
| The names | "1D/2D/3D NTSC ... Chroma-Decoders (Comb-Filter)"; "The 1D decoder is a simple notch filter" | vhs-decode wiki; ld-decode tools, documentation of ld-analyse (index entry `decode_projects`) |
| The names on things you can buy | "Supports 3D Y/C Separation, or 2D 5-Line (5H) Adaptive Comb and Chroma Trap Filter"; a television's menu item "3D Y/C filter" | Texas Instruments, product page of the TVP5160; Panasonic, operating instructions of a plasma television (index entry `web_comb_filters`, files 03 and 05) |
| Fine detail | "high spatial frequencies" | Schiller, p. 2 |
| It needs steady timing | "Line and field based separation cannot be used on PAL or NTSC signals unless they are perfectly stable. Unstable signals such as from colour-under VCRs can only be separated with a notch filter." | Watkinson, p. 36 |
| A comb does not correct timing | "Chroma decoding cannot correct ... poor time-base correction"; the chip above lists "Line-Based Time Base Correction (TBC)" as a feature of its own | decode-orc, chroma decoder guide (index entry `decode_projects`); Texas Instruments, product page of the TVP5160 |
| Two wires | "A choice of Y/C input can help maintain the quality if the VTR is equipped with an S-VHS connector or equivalent Y/C feed." | Schiller, p. 2 |

Page numbers are pages of the PDF files in the project's reference library.
The software projects' pages, the two patents, the chip maker's pages and
the television's manual were read on 22 December 2026 and are kept, with
their addresses, in the reference index under `decode_projects` and
`web_comb_filters`.

119,437½ is 525 times 227½. The toy keeps both halves: 15 lines of 36½
ripples make 547½, so its ripple also turns over from one line to the next
and from one picture to the next. The model is tested for exactly that, and
the table of "The ladder in numbers" is tested figure by figure
(`tests/test_comb.py`).

## Make it yourself

```bash
./venv/bin/python viz/comb_filters.py --help
./venv/bin/python viz/comb_filters.py --quality draft          # a quick look at the whole video
./venv/bin/python viz/comb_filters.py --act 2 --stills-only --quality medium   # one act's stills, in seconds
./venv/bin/python viz/comb_filters.py --act 4 --step 0.04      # slower movement
./venv/bin/python viz/comb_filters.py --ripples 60.5 --act 1   # a finer ripple
./venv/bin/python viz/comb_filters.py --jobs 2                 # the full 1080p60 video
./venv/bin/python blogs/comb_filters/build_script.py           # rebuild script.md after a render
```

The narration script, timed to the video, is [`script.md`](script.md). The
design, the storyboard and the build plan are in
`viz/comb_filters_project_plan.md`.
