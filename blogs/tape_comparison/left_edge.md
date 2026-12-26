# The left edge of a home tape, path by path

*Analog video from the ground up. Measuring VCRs, TBCs and video processors, part 2.*

Part 1 gave each device a perfect signal. A perfect signal has no timing
errors, so Part 1 could not test the thing a time base corrector is for.
This page uses a videotape. One scene of one VHS home recording was played
on {{tape-count decks words}} decks and recorded through a set of
processors, alone and in chains. {{tape-count used}} of those recordings
are here.

The lines of a picture played from tape do not all start on time, and
{{page videotape "Why videotape playback wobbles"}} shows why. The place to see it
is the left edge of the picture, where every line begins. If each line
starts when it should, the edge is straight and stands still. If lines
start early or late, the edge bends. If that changes from one picture to
the next, the edge shimmers. A corrector's job, described in
{{page tbc "The time base corrector (TBC)"}}, is to make it stand still.

No figure of steadiness is given on this page. The recordings' owner tried
to find the edge by program and score it, and set the scores aside. The
reasons are under
[Reasons no stability figure is given](#reasons-no-stability-figure-is-given).
Each recording is shown instead as a clip of its left edge, widened and
slowed, for you to judge by eye.

## Comparison of two recordings side by side

Choose a recording for each side. The two clips show the same pictures of
the scene and are kept in step, so whatever differs between the sides
differs between the recordings.

{{tape-compare}}

- **Left** and **Right** list every recording under its deck and the deck's
  settings. **Before** and **Next** go through the list one recording at a
  time, which is a quick way to hold one side and try the other against it.
- **Swap** changes the two sides over. If a difference follows the
  recording and not the side of the screen, it is in the recording.
- **Play** runs both clips. **Picture** steps both by one picture. The
  slider goes to any picture of the scene.
- **Speed** is a quarter of real speed to begin with, which is how the
  clips are made. Real speed shows what a viewer of the tape would see.
- **Freeze frame** stops both sides on one picture chosen for a plain left
  edge, the same picture as in the freeze frames below. The comparison
  opens on it.
- The page's address keeps the pair you chose, so a comparison can be sent
  to someone as a link.

## Contents of an edge clip

{{tape-strip}}

A clip shows the left {{tape-fact columns}} columns of the picture and
nothing else. They are drawn {{tape-fact wide}} times as wide as they are,
and no wider than that from top to bottom, so a line that starts one column
late stands {{tape-fact wide}} columns to the right on the screen. Nothing
is smoothed in the widening. The clip runs at {{tape-fact slow}} of real
speed.

At the far left of a clip is the dark gap between lines, which engineers
call blanking and
{{page television "How a television draws a picture"}} explains. To its
right the picture begins. The boundary between the two is the edge to
watch. The scale along the bottom of the band of words counts columns of
the recording, so the edge's place can be read off it.

Things an edge can do:

- stand straight and still;
- lean or bend;
- ripple, with the ripples moving up or down from picture to picture;
- step sideways between one picture and the next;
- break, with a group of lines torn away from the rest.

Which of these matters most is a judgment, and it is left to you. A small
step sideways from one picture to the next has a second possible cause, in
how the recordings were prepared. It is described under
[Preparation of the clips](#preparation-of-the-clips). A dark picture hides
its own edge, because there is nothing bright to mark where the line
begins.

## Freeze frames of the same picture

Each freeze frame below is the same picture of the scene, taken from each
recording before its clip was compressed. That picture was chosen because
the left of it is floor for most of its height, so the edge shows nearly
from top to bottom. A freeze frame shows the shape of an edge within one
picture. It cannot show movement from picture to picture, which is what the
clips are for.

**Left** and **Right** under a freeze frame put that recording into the
comparison above. The picture itself opens at full size.

{{tape-stills}}

## The recordings: the scene, the decks and the paths

The tape is a VHS home recording. The same scene of it, about
{{tape-fact scene-seconds}} seconds long, was played each time. The clips
show {{tape-fact cut-seconds}} seconds of that scene, in which the camera
passes over a floor and the legs of chairs. For the rest of the scene
people's faces are in the left columns of the picture. That part is left out
for their sake.

**The decks.** {{tape-count decks words capital}} machines played the
tape: {{tape-fact deck-names}}. Each has a time base corrector of its
own that can be switched off, and a recording's name says which way it was
set. For many recordings on the Panasonic AG-DS555 the table also gives the
deck's noise reduction, from the recording's name or from the name of the
capture it was prepared from. By the owner's account each recording is a
separate playback of the tape.

**The paths.** Unless a name says otherwise, the deck's S-Video output went
to the S-Video input of the first device after it. Where a path names
"component" or "composite" between two devices, that is the connection
between them. A path that is only the Blackmagic Design DeckLink Studio 4K
has no processor in it: the deck was connected to the capture card's
S-Video input. The Panasonic ES35V and the LG RC199H are combined DVD and
VCR units, used here as processors. Where one of them comes before another
processor, it was a pass-through: S-Video in, and its component output on to
the next device.

**A recording that broke off.** The JVC SRMV50 was recorded straight into the
capture card, with no processor in the path and the deck's own corrector on.
That recording is in two parts. The first ends with a picture missing, just
as the deck goes from its blue screen to the tape and before the scene
begins. By the owner's account the deck's signal was too unstable to be
captured, and the card ends a recording when it loses a picture. The clip
here is from the second part. Through the For.A FA-9100 the same deck passes
that moment without losing a picture, with its corrector off and with it on.

**The last connection.** Every path ends at the capture card, and most file
names do not say how the last device's output reached it. The owner's rule
fills that in: by SDI, a digital connection, unless a name says
"component". The Panasonic ES35V, the DataVideo STC-100 and the Sony Frame
Memory Unit MPU-F100A have no SDI output. By the owner's account, where one
of them is the last device named its component output went to the capture
card's component inputs, and the card made the signal digital itself. A box
of settings says where the owner's rule, and not the file name, gives the
connection.

**Two rounds.** Most of the recordings were made in
{{tape-fact earlier-round}}. {{tape-count later words capital}} were made
in {{tape-fact later-round}}, all on the Panasonic AG-DS555 with its own
corrector off. The files those later ones were prepared from have "sdi" in
their names, for a recording made from the processor's digital (SDI)
output.

{{tape-recordings}}

### Settings named in the recordings

Hold the pointer over a recording's path, or tap it, and a box lists the
deck, each device and each setting of that recording. The same box opens
from the names under the comparison and under the freeze frames. Most of
its lines are what the file name gives. A few come from the owner's rule
for what a name leaves out, and the box says which lines those are.

- **Enhancements Enabled.** The owner's label for a group of a processor's
  settings: by the owner's account, a catch-all for sharpening, noise
  reduction, edge improvement and similar dials. The file names mark it
  TUNED or FINETUNE_A. A recording with it and one without therefore differ
  in more than one thing.
- **TBC Mode, on the Leitch X75-PQM and the Harris X75-A3D, and Analog TBC,
  on the Harris X50.** Each is the unit's own time base corrector, on or
  off. Part 1's page of settings quotes the makers' documents on them:
  [Leitch X75-PQM](../evaluation/device_settings.md#leitch-x75-pqm),
  [Harris X75-A3D](../evaluation/device_settings.md#harris-x75-a3d),
  [Harris X50](../evaluation/device_settings.md#harris-x50).
- **Sync Mode and TBC Mode, on the DPS 470.** The names of the later
  recordings have "normal" or "extreme". By the owner's account both mean
  the unit's Sync Mode at TBC, with its TBC Mode at Normal or at Extreme.
  The unit's manual says of that Sync Mode: "TBC: used for heterodyned
  signals (i.e., from a VTR)."[@dps-470-manual p.28] A VTR is a videotape
  recorder, so this is the mode meant for a deck. The manual's TBC Mode has
  two choices, "Normal (Default): used for high-end broadcast
  VCRs."[@dps-470-manual p.32] and "Head Switch used for home type or
  extreme head switch VCRs."[@dps-470-manual p.32] The manual has no choice
  called Extreme. By the owner's account the menu on the unit's front panel
  does, and the owner takes it to be the manual's Head Switch. The names of
  the earlier recordings say only that the unit's TBC was on. By the owner's
  account the unit was then at Sync Mode TBC and TBC Mode Normal, as it was
  wherever a name gives no mode, and the box of each such recording says
  so.
  [DPS 470](../evaluation/device_settings.md#dps-470) on Part 1's page has
  more from the manual.
- **Sync Mode, Comb filter and Analog ACC, on the Snell & Wilcox MACH HD.**
  Of the first the unit's manual says: "When Sync Mode is On, the scaling
  filters are disabled giving transparent operation while using the unit as
  a synchronizer. This control is only effective if the input and output
  formats are identical."[@snell-mach-hd p.37] By the owner's account they
  were identical in every recording here.
  [Snell & Wilcox MACH HD](../evaluation/device_settings.md#snell--wilcox-mach-hd)
  on Part 1's page has the other two.
- **TBC, on the DataVideo SE-900, and Setup, on the DataVideo STC-100.**
  These are shown as the file names have them. No document of the maker's
  was read for either.
- **The capture card.** No name on this page records a setting of the
  Blackmagic Design DeckLink Studio 4K. By the owner's account its Pedestal
  setting was on wherever a name does not say, and
  [Blackmagic Design DeckLink Studio 4K](../evaluation/device_settings.md#blackmagic-design-decklink-studio-4k)
  on Part 1's page says what that setting is.

### Recordings left out

{{tape-count all}} recordings of the scene exist.
{{tape-count left-out}} are left out of this page:

{{tape-left-out}}

## Preparation of the clips

The clips went through two rounds of processing on the way here, and
neither is the processor under test.

**Before this site, by the recordings' owner.** By the owner's account
every recording went through a VapourSynth script, VapourSynth being a
program for processing video, that did three things. It deinterlaced the
recording with a filter called QTGMC, so that each of the two passes that
make up a television picture became a whole picture of its own, at twice
as many pictures a second. It resized the picture to square picture
elements, 654 across and 486 down. And it converted the colors from SMPTE
170M, the standard of the television signal, to Rec. 709, the standard
that computer screens expect. Brightness was confined to the legal range.
The owner's reason: this comparison is about what a viewer sees, so every
recording is brought to one form that screens and players all treat alike.

**For this page.** The recordings do not all start on the same picture, so
each was matched to one reference recording by the content of its pictures
and all were cut to the same {{tape-fact frames}} pictures: the part of the
scene with no face in view.
The recordings of {{tape-fact later-round}} are longer than the others. The
scene the others open on is {{tape-fact later-start}} seconds into them,
and nothing after the others end is used. Then the left
{{tape-fact columns}} columns were kept, widened,
slowed and given a band of words saying which recording it is. Last, each
clip was compressed hard, to between {{tape-fact smallest}} and
{{tape-fact largest}} for {{tape-fact shown-seconds}} seconds of video, so
that two can play at once over a slow connection. All the clips together
are {{tape-fact megabytes}}.

**What the owner's preparation does to an edge.** The owner measured the
left edge in the later recordings both as captured and after preparation,
and noted two differences. First, a captured television picture holds two
passes down the screen, made a sixtieth of a second apart on alternate
lines. Where the two passes sit at slightly different places sideways, the
captured picture shows it as a fine comb along the edge. After preparation
each pass is a picture of its own, so the same offset shows as the edge
stepping sideways between one picture and the next. The owner's notes put
that offset down to the playback, since it had the same shape through two
of the processors. Second, the edge is a little smoother from line to line
after preparation than before. Both are in every clip on this page.

## Limits of a small, compressed clip

Compressing video this hard carries a risk: some of what you see in a clip
may come from the compression and not from the recording. What the
compression did to these clips was not measured. So judge nothing fine
here: not noise, not texture, not color.

The clips were already a long way from the recordings before they were
compressed. They had been deinterlaced and resized, cut down to their left
edge, widened and slowed. They are fit for one purpose, which is to see
whether the left edge of the picture stands still. In a clip one column of
the recording is {{tape-fact wide}} columns wide, so a movement of the edge
is a large thing on the screen.

A clip can be checked against its freeze frame. The freeze frames were
taken before compression and are stored without loss. **Freeze frame** in
the comparison shows the same picture from the compressed clip, and the
link under each side opens the uncompressed one.

## Reasons no stability figure is given

A number for "how steady is the edge" would be convenient, and the
recordings' owner tried twice to get one from a program. The owner then
checked the results against the pictures and decided not to publish them.
The program's documentation describes how it looks for the edge and where
that fails.[@capture-eval] The reasons say something about the problem:

- **The edge is not a step.** The picture rises out of blanking over
  several columns, and where the rise seems to start depends on how bright
  the picture is there. Dark lines appear to start further left than bright
  ones. A program that looks for the edge therefore measures the picture's
  content along with its timing.
- **A dark scene has no edge to find.** A program that looks for the first
  bright thing on a line finds something inside the picture instead.
- **Some pictures start off the screen.** In at least one recording the
  picture begins at or beyond the left end of the recorded line on many
  lines, and there is no edge on them to measure.
- **There is no correct answer to compare with.** A test chart is known
  exactly. A home recording is not, so a measurement can show that two
  recordings place their lines differently and cannot show which of them is
  right.

The clips leave the judgment to an eye. An eye is no better placed on the
last point, and it too loses the edge in a dark picture. What it can do is
see whether an edge that it can find moves.

## Limitations

This page cannot tell you:

- **How any device does on another tape.** This is one scene of one tape.
  Another tape, or another part of this one, may behave differently.
- **What happens in the rest of the scene.** The clips show
  {{tape-fact cut-seconds}} seconds of tape. A fault that comes and goes,
  such as a tear every few seconds, may not fall inside them.
- **Why two recordings differ.** Each recording is a playback of its own,
  by the owner's account, and no two playbacks of an analog tape are
  identical. Two recordings whose names differ in one setting may differ in
  other things too.
- **Which device in a path did the work.** Many paths have a deck with its
  own corrector on and a processor after it, or two processors. The clip
  shows what came out of the end.
- **Which edge is right.** A steadier edge is easier to watch. Nothing here
  shows that it is closer to what the camera recorded.
- **Anything about sharpness, noise, color or levels.** The preparation and
  the compression both change them.
  {{page tape-clipping "Black and white clipping on a home tape"}} has what
  was measured of levels, on the original captures of most of these
  recordings.

## Details not yet confirmed

The names on this page come from the recordings' file names. Their owner
has not yet said:

{{tape-open}}
