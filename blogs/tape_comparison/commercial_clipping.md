# Black and white clipping on a commercial tape

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 2.*

A device that takes in analog video has to fit it into a fixed range of
numbers. Whatever is darker than the bottom of that range, or brighter than
its top, is cut off and cannot be put back.
[Clipping: the fault that cannot be mended](../evaluation/levels_and_clipping.md#clipping-the-fault-that-cannot-be-mended)
shows it on a test chart, where every level is known in advance.

This page has what was counted of it in the recordings of one scene of a
commercial tape: the {{tape-count clipping vcrs words}} recordings on
{{page tape-commercial-vcrs "A commercial tape, deck by deck"}} and the
{{tape-count clipping processors words}} on
{{page tape-commercial-processors "A commercial tape, processor by processor"}}.
The recording of the deck alone is on both pages. The clips on those pages
were prepared for viewing. The figures here are from the same recordings as
they were captured, before any of that was done.

Two things are given for each recording: how much of its picture is stuck
at the darkest and at the brightest number the recording holds, and where
its picture sits between black and white. The second matters as much as the
first. A picture that sits low never comes near the top of the range, so it
cannot be cut off there, whatever the same device would do to a brighter
one.

## Method: samples stuck at the end of the range

The figures come from a report that the recordings' owner made with the
program they use to check captures.[@capture-eval] A recording stores the
brightness of each point of the picture as a whole number, called a code
here. For each recording the program counts how often each code occurs,
over the picture area of every frame. Then it looks at the lowest code
present and at the highest. If either holds far more samples than the codes
next to it, that pile is picture that would have been darker or brighter
and was stopped there. A table on this page gives a pile as the number of
samples stuck in each frame, with their share of the area measured. It has
"none" where the picture tails off with no pile. A pile of less than one
sample in a frame is not counted.

Every recording was counted over the same {{tape-fact clipping-frames}}
frames, which is {{tape-fact clipping-seconds}} seconds of the scene, after
the recordings had been matched frame for frame. The area measured is
rows {{tape-fact clipping-rows}} and columns {{tape-fact clipping-columns}}
of each frame: {{tape-fact clipping-samples}} samples. The first rows and
the leftmost columns are kept out of it, because some paths leave the first
rows of the picture blank or start the picture further to the right, and a
blank edge inside the area would be counted as picture stuck at black. The
same count was made for color. No recording has any color stuck at its
limit.

**Levels.** The report also says where each recording's picture sits. It
gives a level as a percentage of the range from code
{{tape-fact range-black}} to code {{tape-fact range-white}}: the first
counts as zero and the second as one hundred. Three levels are given for
each recording. The darkest one percent of the
picture lies under the first, half of the picture lies under the second,
and the brightest one percent lies over the third.

## Results: each deck with no processor

Each deck's S-Video output went straight to the S-Video input of the
capture card. A recording's settings in the table open a box that lists
them in full.

{{tape-clipping vcrs}}

**The two ends are the capture card's.** In all
{{tape-count clipping vcrs words}} recordings the lowest code is
{{tape-span vcrs lowest}}, and each has a pile on it. No recording holds a
code above {{tape-fact range-white}}. The owner's report reads those two
limits as the capture card's own: they are the same whichever deck feeds
the card's analog input, and however the deck is set. So a pile in this
table is picture that was cut off where the card turned the signal into
numbers. It shows that the deck's output, as it was set, went beyond what
that input takes in. It does not show that the deck cut anything off.

**With a deck's corrector off there is no pile at white, and the picture
sits lower.** No recording made with a deck's time base corrector off has a
pile at white. All but one of those made with it on have one. The chart
shows why the two groups cannot be compared.

{{tape-levels vcrs}}

On every deck the picture sits higher with the corrector on. With it off,
the brightest one percent of the picture lies over a level of
{{tape-span vcrs bright tbc=off}}%. With it on, that level is
{{tape-span vcrs bright tbc=on}}%. A picture that stops well short of the
top of the range has nothing to pile up there. So the recordings with the
corrector off show no clipping at white because their picture never reached
white, and they say nothing of what would happen if it did. The recordings
show that the level changes with the corrector. They do not show why.
The page on the home tape describes
[a possible cause](clipping.md#possible-cause-replaced-sync-pulses-and-automatic-gain-control).

**The dark end follows the level too.** The recordings of the JVC HR-S9600U
and the Mitsubishi HS-HD2000U sit lower at the dark end than those of the
two Panasonic decks, and each has more of its picture stuck at black than
any recording of a Panasonic deck, with the corrector on or off.

**One pair is at the same level.** The Panasonic AG-1980 was recorded with
its corrector on and its sharpness control at Min and at Max. The two
recordings sit at nearly the same levels, so their piles can be compared.
With the control at Max, more of the picture is stuck at black, and there
is a pile at white where the recording at Min has none.

## Results: one deck through each processor

The Panasonic AG-DS555 played the tape with its own corrector off, and its
S-Video output went to one processor at a time. The first row is the deck
with no processor, the same recording as in the table above.

{{tape-clipping processors}}

**How a recording reached the capture card decides where its range ends.**
Three of these recordings came in through an analog input of the card: the
deck alone, and the two whose processor was connected to the card's
component inputs. None of the three holds a code below
{{tape-fact range-black}}, or more than a few stray samples above
{{tape-fact range-white}}. The other recordings reached the card by SDI,
which carries the picture as numbers. By the owner's account nothing after
the processor changes a picture sent that way, so the codes in such a
recording are the ones the processor sent. Among those recordings the
lowest code runs from {{tape-span processors lowest reach=sdi}} and the
highest from {{tape-span processors highest reach=sdi}}. Depending on the
recording, {{tape-span processors above reach=sdi}}% of the picture lies
above code {{tape-fact range-white}}, where an analog input of the card
records nothing. Each has its pile at white on its own highest code.

**At black, only the deck alone has a pile.** Through every processor the
dark end of the picture sits higher than it does in the recording of the
deck alone, and nothing piles up at the bottom.

**At white, every recording through a processor has a pile, and the deck
alone has none.** The deck alone is also the recording whose picture sits
lowest. The two recordings that came through the card's component inputs,
from the Panasonic ES35V and the DataVideo STC-100, are piled up on code
{{tape-fact range-white}}, the top of what the card's analog inputs take
in. Their pictures sit higher than any other: the middle level of each is
above that of every recording that came by SDI. Among the recordings that
came by SDI the share stuck at white runs from
{{tape-span processors white reach=sdi}}%. The two recordings of the
Harris X50, with its Analog TBC off and on, differ little.

**Some of these shares read a little high.** By the report's account the
DPS 470, the DataVideo SE-900, the Harris X75-A3D and the Leitch X75-PQM
hand on brightness in coarser steps than the recording can hold. Fewer steps
put more of the picture on each one, so a pile holds more than it would in
finer steps: usually up to a tenth more, and a quarter at most.

{{tape-levels processors}}

The picture sits at a different level through almost every path. Its middle
level runs from {{tape-span processors middle}}% of the range.

## Interpretation of the figures

- **A pile shows that the signal reached the end of a range and was cut off
  there.** It does not say how visible the loss is. Noise, and the
  overshoot at a sharp edge, reach the limits as well as real detail in the
  picture.
- **Clipping can be compared only between recordings at the same level.**
  A recording can have less stuck at white only because its picture sits
  lower. For that reason the owner's report gives no overall score for
  these recordings, and this page puts them in no order of merit. Read
  each table together with the chart under it.
- **A pile belongs to a path, at the levels it was set to.** In a
  recording that came through an analog input of the capture card, the
  ends of the range are the card's, and a pile says that what fed the card
  went beyond them. In a recording that came by SDI, the pile is on the
  highest code the processor sent. Where in the processor the picture was
  stopped, and whether another setting of its levels would have kept it
  whole, the count does not say. The capture card has one setting
  that moves where black lands on its analog inputs, and
  [Settings named in the recordings](commercial_decks.md#settings-named-in-the-recordings)
  says how it was set.
- **What is lost here cannot be repaired afterward.** A difference of
  level that stays inside the range can be.
  [Which faults can be corrected afterward](../evaluation/levels_and_clipping.md#which-faults-can-be-corrected-afterward)
  sets the two apart.

## Source of the figures: the recordings as they were captured

The tape is the VHS copy of the film "Twister" that the two pages of
pictures describe, and the scene is the one they show. The film belongs to
its owners, not to this site. No picture of it is on this page.

The clips on those two pages were prepared for viewing before anything else
was done to them. The figures here were counted on the recordings as the
capture card wrote them, which are the files those clips were made from.
The owner found those files and ran the report on them for this page. The
home tape's recordings show why the count has to be made there:
{{page tape-clipping "Black and white clipping on a home tape"}} has a
case in which the same program found clipping in captures and none at all
in the copies prepared from them.

The owner's report holds more than is used here: figures for the steadiness
of the picture's left edge, for noise and for fine detail. They are left
out. The report itself says that its figures for the edge were not checked
by eye, and that neither its noise figure nor its detail figure says which
picture is better.

## Limitations

This page cannot tell you:

- **How much any of these devices clips on another tape, or at another
  setting.** This is one scene of one tape, and each path was set as it
  was.
- **Whether the loss can be seen.** The count is of samples, not of
  visible damage.
- **Where in the picture the stuck samples are.** No picture of them has
  been made.
- **Which level is right.** There is no known-correct copy of this scene.
  Nothing here shows which recording's brightness is closest to what is on
  the tape.
- **Why two recordings differ.** By the owner's account each recording is
  a separate playback of the tape, and no two playbacks of an analog tape
  are truly identical.
