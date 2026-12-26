# The articles master plan

The website that goes with the nine videos: what is on it, where each page
comes from, what is still to write, and how the videos will point to it. The
request this answers is `site/prompt_2026-12-24.txt`.

## The site

**Analog video from the ground up.** One public GitHub repo: code, plans and
article sources on `main`, the built site on `gh-pages`, served by GitHub
Pages. The site is plain files with relative links, built by
`tools/build_site.py`, so it opens from a folder exactly as it will online.

Three shelves, all reached from one home page. Status: **live** (built),
**draft** (being written; not built), **planned** (named on the site, not
written). `site/site.yml` is the record; this table is the summary.

| Shelf | Page | Source | Status |
|---|---|---|---|
| Home | The map of everything | `blogs/home.md` | live |
| Explainers | Part 1, How a television draws a picture | `blogs/simple_cvbs_signals/article.md` | live |
| | Part 2, Why videotape playback wobbles | `blogs/helical_scan_timing/article.md` | live |
| | Part 3, The time base corrector (TBC) | `blogs/time_base_correction/article.md` | live |
| | Appendix A, Kinds of time base corrector (TBC) | `blogs/tbc_kinds/article.md` | live |
| | Appendix B1, Color and brightness on one wire | `blogs/ntsc_color/article.md` | live |
| | Appendix B2, Comb filters | `blogs/comb_filters/article.md` | live (the pattern page) |
| | Appendix B3, S-Video | `blogs/s_video/article.md` | live |
| | Appendix C, Sending the picture through the air | `blogs/rf_broadcast/article.md` | live |
| | Appendix D, Fitting a color picture onto tape | `blogs/color_under/article.md` | live |
| Measuring VCRs, TBCs and video processors: measurements on a test chart | The evaluation's own front page ("Overview of the measurements") | `blogs/evaluation/index.md` | live |
| | The test: one chart, one generator, 34 captures | `blogs/evaluation/the_test.md` | live |
| | Reading the measures | `blogs/evaluation/reading_the_measures.md` | live |
| | Composite in: three ways to split color from brightness, measured | `blogs/evaluation/composite_decoding.md` | live (the pattern page) |
| | What "TBC on" does to a clean signal | `blogs/evaluation/what_tbc_on_changes.md` | live |
| | The effect of each setting, one at a time | `blogs/evaluation/one_setting.md` | live |
| | Levels: setup, gain and clipping | `blogs/evaluation/levels_and_clipping.md` | live |
| | S-Video in, and the capture card alone | `blogs/evaluation/s_video_and_the_capture_card.md` | live |
| | All results | `blogs/evaluation/all_results.md` | live |
| | Device settings in each capture | `blogs/evaluation/device_settings.md` | live |
| The same: comparisons on real tapes | The left edge of a home tape, path by path | `blogs/tape_comparison/left_edge.md` | live |
| | Black and white clipping on a home tape | `blogs/tape_comparison/clipping.md` | live |
| | A commercial tape, deck by deck | `blogs/tape_comparison/commercial_decks.md` | live |
| | A commercial tape, processor by processor | `blogs/tape_comparison/commercial_processors.md` | live |
| | Black and white clipping on a commercial tape | `blogs/tape_comparison/commercial_clipping.md` | live |

| Reference | Glossary | `blogs/reference/glossary.md` | live |
| | NTSC in numbers | `blogs/reference/ntsc_numbers.md` | live |
| | Sources | `blogs/reference/sources.md` | live |

**Where it stands (2026-12-24).** The site is published. The 21 pages of
the first push are written and built; the three Part 2 pages are named as planned. The author
made the GitHub repo `digitalmacgyver/analog-video-explained` and asked for
the first push: the sources are on `main` and the built site is the branch
`gh-pages`, served at
<https://digitalmacgyver.github.io/analog-video-explained/>. The build's own
check finds no problem, all 104 outside links answer
(`site/link_check.json`), every page as served is the same file as the one
built, and a video fetched in part answers as a browser needs for jumping
to an act. The whole test suite passed on the tree that was pushed. The
eight evaluation pages were checked sentence by sentence against the
measurement file by a fresh reviewer, and its findings are corrected. The
written pages follow `blogs/STYLE_GUIDE.md`. What is still open is listed
by `tools/build_site.py --todo`: the nine YouTube ids and the Part 2 pages.

**Devices by maker and model, and what their settings mean** (2026-12-24,
at the author's request). The site now has 22 pages. On the
evaluation pages every device is named by the maker and model its owner
gave, and a unit recorded with more than one group of settings has a number
after its name. Each name carries a box with that capture's settings, shown
on hover, tap or keyboard focus. A new page, "Device settings in each
capture" (`blogs/evaluation/device_settings.md`), spells out every mark in
a file name and quotes what the maker's own documents say the control does,
cited to the page (`site/sources/manuals.yml`). What was found:

- Snell & Wilcox MACH HD: the operator's manual, with a paragraph on each
  of the five controls.
- Harris X75-A3D, Leitch X75-PQM and Harris X50: the manuals explain no
  menu setting and send the reader to parameter lists. Those are on the
  maker's documentation disc, an item in the Internet Archive, and give
  each setting one line, its choices and its default.
- Blackmagic Design DeckLink Studio 4K: the manual, which has the setting
  under another name.
- DPS 470: the operator's manual the author added to the references on
  2026-12-24 (`dps_470_manual`; no copy on a host the site links to, so it
  is cited in full without a link). Its Video Configuration menu has "Sync
  Mode" (Synchronizer, TBC, Auto-Switch) and "TBC Mode" (Normal, Head
  Switch). The file names' "Extreme" is read as Head Switch, and that
  reading waits on the owner (`settings_open` in `devices.yml`, so
  `--todo` lists it).

The research is in the reference index: `hotronic_blackmagic_manuals`,
`snell_dps_manuals`, `leitch_harris_manuals`, and the three DPS manuals.

**A device left out (the author, 2026-12-24).** The Hotronic AT61 "wasn't
working properly", so it is in no table, chart or count: `left_out` in
`devices.yml` names it with the reason, the pages say so once
(`{{left-out}}` on "The test", and a note on "All results" that the
report's Ranks were worked out with it included), and the data file the
site publishes leaves its capture out. Counts of captures and devices on
the pages are looked up (`{{how-many captures|devices|composite|svideo}}`);
the few typed ones (a title, the shelf's line in `site.yml`) are held to
the data by a test. The index of recordings by file name still lists it.

**The author's answers of 2026-12-24** (verbatim in
`site/prompt_2026-12-24_answers.txt`), and where each went:
`sw` is the Snell & Wilcox MACH I M.Sc, `lg` the LG RC199H (S-Video in,
component out to the next processor unless a name says otherwise) and
`leitch` the Leitch X75-PQM (`devices` in the tape matrix); TUNED and
FINETUNE_A are shown as "Enhancements Enabled", with the owner's account of
it in each recording's box (`settings_say`); `dpsnormal` and `dpsextreme`
are the DPS 470's Sync Mode at TBC with TBC Mode Normal or Extreme;
`syncOn` is the MACH HD's "Sync Mode: On", quoted from its manual; the
DeckLink's Pedestal is described in the owner's words, and was on wherever
a name does not say.

**A comparison of time base correctors on a real tape** (the author's
request of 2026-12-24, verbatim in
`site/prompt_2026-12-24_tbc_comparison.txt`; written the same day). The material is another agent's: 75 prepared recordings of one
scene of a home tape, and its briefing beside them. Two pages came of it.

- *The left edge of a home tape, path by path.* Any two of the recordings
  that are switched on, side by side and kept on the same picture, in the
  manner of jvccompare.com: a list for each side grouped by deck and its
  settings, swap, play, step by one picture, speed, a freeze frame, full
  screen, and an address that keeps the pair. Below it a freeze frame of
  the same picture from every recording, a table of the recordings, the
  ones left out with the reason, how the clips were made, the risk that
  compression adds something of its own, why no figure of stability is
  given, and what the owner has not yet confirmed.
- *Black and white clipping on a home tape.* The figures of the owner's
  reports on the four recordings whose raw captures exist, in three
  stretches of the scene. One of them was recounted here from the raw
  capture and agrees. (Rewritten on 2026-12-25, when the captures of most
  of the other recordings had been found: see below.)

How it is put together:

- **The matrix** is `site/data/tape_clip04/recordings.yml`: a row for each
  file with `use: yes` or `use: no`. Sixty are on. Off by default, each
  with its reason: repeat takes the owner's review says to ignore, four
  clips much shorter than the rest, a device that was returned, and one
  file whose content is not known.
- **File names are read by rule** (`tools/sitegen/tape.py`), the rules
  being the author's: deck and its corrector, noise reduction, `direct` as
  the capture card on S-Video, the ES35V as a pass-through that hands on
  component. Devices of Part 1 take their maker and model from Part 1's
  list. The owner named the others on 2026-12-24 (above) and the last,
  `bmasdi`, on 2026-12-25.
- **The clips** (`tools/tape_media.py`): recordings are matched to one
  reference by picture content, since they start a picture or two apart,
  and the four of December 2026 are taken from ten seconds in and no
  further than the others run. Left 64 columns, six times as wide, a
  quarter speed, a band of words and a scale of columns above, H.264 at
  about 2 MB a clip (115 MB for sixty), and a freeze frame taken before
  compression. The freeze frame is at 7.8 s, where the left of the picture
  is plain floor from top to bottom and nobody is in it.
- **No detector's marks and no score** are on any clip, by the owner's
  decision. The older annotated clips are not used.
- **A fresh reviewer read the whole change** before it was committed and
  its findings are corrected: one recording, whose picture sits to one
  side, had been matched a picture off; a clip left alone by `--only` could
  pass for one made with a newer cut; withdrawn pages left their clips in
  the built folder; the viewer went back to the start when its left side
  was changed during play; and several sentences said more than the data
  shows (among them that compression does not move an edge, and that the
  owner's preparation leaves the edge alone, where the owner's briefing
  measured that it does not).
- **Privacy.** One file's name holds the tape's title: the matrix finds it
  by a pattern and the name is nowhere in the repo. The widened strip shows
  faces through most of the scene, so the clips are cut to the stretch in
  which none is in the left columns (`shown` under `scene` in the matrix,
  5.95 to 7.6 seconds: floor, chairs and a walker's feet), and the page
  says that the rest is left out and why. Every clip was looked at after
  the cut. The clips still wait for the author's word before any push.
  Whole frames are not on the site at all.

Rulings made while building it, for the author to overturn: which
recordings are on; the two the viewer opens on (the JVC deck through the
For.A FA-9100, its own corrector off and on, because the difference is
plain); the moment of the freeze frame; a clip of 384 by 576 at quality
26; the comparison on the Part 2 shelf beside the three planned pages
and not in place of one of them.

**The comparison on a commercial tape** (the author's request of
2026-12-24, verbatim in `site/prompt_2026-12-24_commercial_tape.txt`;
written the same day). The material is the owner's: 25
files in two folders, one scene of a retail VHS copy of the film "Twister",
each already prepared (inverse telecine, square picture elements, Rec. 709,
a crop to the action safe region: 576 by 436 at 23.976 pictures a second,
about 24.7 seconds). It takes the place of the planned page "A well
mastered commercial tape". The site now has 26 pages, and the built folder
is about 372 MB, of which the commercial tape's clips and freeze frames
are 117 MB (GitHub Pages allows a published site of 1 GB).

- **Two pages, not one.** The request left the choice open. *A commercial
  tape, deck by deck* has the twelve recordings made straight from four
  decks. *A commercial tape, processor by processor* has the thirteen made
  on one deck: twelve through a processor and the one with none. Each page
  asks one question, has one list for its viewer and its own settings to
  explain, and a single page would have carried two viewers and some
  seventy-five freeze frames. The pages link to each other and share one
  recording.
- **One matrix for both** (`site/data/tape_twister/recordings.yml`), since
  the recording of the Panasonic AG-DS555 with no processor is in both
  sets. The processor folder's copy of it under another name is the same
  file, byte for byte, and is switched off with that reason.
- **Whole pictures.** A clip is the recording's own picture at its own
  speed, with no band of words and no sound, compressed to about 4 MB.
  Three moments of the scene are kept from every recording as lossless
  freeze frames, and a part of each (192 by 144 picture elements) is shown
  from every recording in the picture's own pixels, because compression
  changes grain and fine detail first and those are what the comparison is
  about.
- **The viewer** is the home tape's, with what whole pictures need: three
  views (side by side; one picture split at a line that can be dragged; one
  recording in the other's place), buttons that go to the three moments,
  and real speed with slower choices.
- **What the pages say.** Nothing is measured. The owner's account is
  given as the owner's: the path, the preparation, that SDI carries the
  picture to the capture card without loss, and that no two playbacks of a
  tape are identical. The crop means no edge of the picture is in view, so
  the pages say they cannot show what the home tape's page shows.
- **The decks' settings** are quoted from the makers' operating
  instructions (`site/sources/decks.yml`; the reference index entries
  `vcr_manuals_jvc_mitsubishi` and `vcr_manuals_panasonic`). On the JVC
  and the Mitsubishi the corrector and the noise reduction are one control,
  so "TBC on" there is both, if the mark in the name stands for that
  control.
- **Names.** `dvsc` is shown as the name has it until the owner confirms
  that it is the DataVideo STC-100. `b2` in five names and `01` after
  `trimmed` in four are kept and listed as open.

Rulings made while building it, for the author to overturn: two pages; the
pair each viewer opens on; the three moments and the part of each that is
shown; quality 21 with a stand-alone picture every second (about 96 MB of
clips and 21 MB of freeze frames in all); the whole 24.7 seconds shown; the
film named on the pages. **Whether pictures of a commercial film may be
published at all is the author's to decide**, and nothing of them has been
pushed.

**The commercial tape's clipping and levels** (the author's message of
2026-12-25, verbatim in `site/prompt_2026-12-25_clipping.txt`; written the
same day). The owner found the captures the viewing copies
were made from and ran a report on each of the tape's two folders. A third
page, *Black and white clipping on a commercial tape*, has a table and a
chart for each set of recordings: the lowest and the highest code in each
recording, what is piled up on them, and the levels its picture sits at.
The site now has 27 pages.

Rulings made while building it, for the author to overturn:

- **A page of its own, not a section on each page of pictures.** The home
  tape has the same pair (pictures, then clipping), the method is said
  once, and the two sets can be read against each other. Each page of
  pictures has a line that leads to it and a limitation, "Which brightness
  is right", because the level difference in the figures can be seen in
  the clips (the average brightness of six of them was measured to check).
- **Levels beside clipping.** The report says clipping is comparable only
  between captures at the same level, and gives no overall score. The page
  therefore shows the levels as a chart under each table and puts the
  recordings in no order of merit.
- **The report's other figures are not used**: the left edge (the report
  says they were not checked by eye; the home tape's were set aside by the
  owner), noise and detail (the report says neither says which picture is
  better).
- **The Snell & Wilcox MACH HD's level settings in the report are not
  carried over.** The report's script adds them for that unit as what
  holds when "the file name doesn't say disabled", which is an assumption
  of the script and not a record of this recording.
- **The cause of the level difference between a deck's corrector off and
  on is not given.** The recordings show it on all four decks and do not
  show why.
- One capture of each folder was counted again from the file, and the
  counts equal the report's (4,250,557 and 93,027 samples over 705 frames
  for the Panasonic AG-DS555 with its corrector on).

**The icon** (2026-12-24, at the author's request) is the picture the videos
show a tape's fault with: a white post on gray, each line landing early or
late, so the post goes wavy. The build draws it (`tools/sitegen/favicon.py`)
as `favicon.ico` at the site's root and as an SVG, and every page names
both: a browser looks for `/favicon.ico` unasked only at the root of a
domain, and this site sits in a folder of one. The small waveform beside the
site's name in the header is unchanged.

**Before the first push the history was cleaned** (2026-12-24), because a
push shows every old commit as well as the newest:

- every commit's author address is the public one the author chose;
- one line of `tools/docs_index/AGENT_BRIEF.md` that named a local folder
  reads in every commit as it does now;
- the photo of the layout sketch (`animation_sketch.jpeg`) carries no
  camera data in any commit. The picture itself is unchanged, pixel for
  pixel.

Every commit id changed and nothing else did: the old and new histories
were compared commit by commit (messages, dates, parents, and no file
different but those two). The history as it was is kept off the repo, in
`backups/repo_before_first_push_2026-12-24.bundle` beside the rendered
videos on the share.

**To publish again** (only on the author's word):

1. Build with `tools/build_site.py --check`, then `tools/check_links.py`.
2. Look at what the push makes public: no local path, login name or private
   address in a file or a commit message, no camera data in a picture.
3. `git push origin main`.
4. `tools/publish_site.py` makes the branch `gh-pages` as one commit holding
   exactly the built folder; `git push --force origin gh-pages` sends it
   (the branch is replaced each time). GitHub Pages serves it within a
   minute or two.

## The practical discussion of time base correctors

The explainers teach the theory. The evaluation then asks what real machines
do, in two ways that must not be confused with each other. (They were called
Part 1 and Part 2 until 2026-12-25, when the author asked for names that
cannot be taken for the explainers' parts; older entries below keep the old
words.)

**Measurements on a test chart: how a processor performs in ideal
circumstances.**
Thirteen devices were handed a clean, stable test chart from a signal
generator. This finds each one's ceiling: does it pass brightness and color
faithfully, does it keep fine detail, does it add false color, dot crawl or
color noise? It says nothing about time base correction, because a perfect
signal has no timing errors. Every page about the chart opens with a notice saying so;
the build puts it there (`NOTICES` in `tools/sitegen/render.py`), so it
cannot be left off.

**Comparisons on real tapes (begun 2026-12-24): how a processor performs on
them.** Its
first pages are one scene of a home tape through three decks and a set of
processors, compared by eye at the left edge of the picture, with clipping
figures for the four recordings that could be measured. Their notice says
that this is one scene of one tape and no verdict on a device. The high
quality source followed the same day: one scene of a commercially made VHS
tape, on four decks and from one deck through a set of processors (below,
"The comparison on a commercial tape"). The low quality "wild" source of
the first plan is the home tape: its owner said so on 2026-12-24, so no
third tape is planned. A page on method (a chart against measures that need no
reference picture) was named as planned here from the first plan on; it was
this project's idea and not the author's, and it was dropped on 2026-12-25
because the two ways above already say it.

The tape pages carry their own notices (`home-tape` and `tape-commercial` in
`NOTICES`; a new tape may need its own). Nothing about the chart may be
worded as a forecast of what a device does with a tape.

## What every explainer page has

1. The video, with a button for each act (times from the video's timing file).
2. The walk-through of the video, as before, with its stills. Its headings
   describe each section as an outline would (`blogs/STYLE_GUIDE.md`); the
   act buttons keep the video's own titles.
3. A layer of detail ("*Subject* in detail") for readers who want more than
   the video gives: the
   engineers' terms, the real numbers with units, a formula or a diagram
   where it explains something. More technical than the video, never more
   than the reader needs to follow the next page.
4. Every factual claim cited, `[@key p.N]`, to the reference index by
   document and page. The build numbers the notes, links each to an
   authoritative copy where one is verified, and lists the sources.
5. "See also" (made by the build): the next page, the one before, the
   matching evaluation page, the home page.

The rules for writing are in `site/writing_guide.md`.

## Sources and links

Every source is an entry in `site/sources/*.yml`. A source is linked only to
the publisher or maker, a standards body, a government site, a patent
office, the Internet Archive, TekWiki, Bitsavers, World Radio History, or an
open-source project's own pages. Never to a site that copies manuals behind
advertising (the list is `REFUSED_HOSTS` in `tools/sitegen/sources.py`; the
build fails on one). A link counts only after it has been fetched and shown
to be the same document; the entry records the date. A source with no
acceptable copy is cited in full and says "not linked", with the reason.

## Placeholders

Anything not known yet is an empty entry in `site/site.yml`, never loose
text in an article: the site's address, the repo's address, the license,
each video's YouTube id, and every planned page. A page refers to a planned
page by its id (`{{page eval-good-tape}}`), which shows as plain text marked
"planned" until the page exists and as a link from then on.
`./venv/bin/python tools/build_site.py --todo` lists everything open.

## The evaluation's figures

No measured figure is typed into an article. `tools/sitegen/eval_extract.py`
reads the co-agent's report into `site/data/sw2_2026-12-20/captures.json`;
tables are generated from it and a figure in a sentence is looked up by name
(`{{m snell-iq/svideo luma_m6db}}`). A test checks all 35 rows against the
briefing's table.

A device is named by its maker and model, as the owner gave them
(`models` in `devices.yml`), with a number after the name where one unit
was recorded with more than one group of settings. This replaced the short
labels from the file names on 2026-12-24, at the author's request. Every
name on an evaluation page carries a small box with the settings of that
capture (hover, tap or keyboard), and "Device settings in each capture"
(`blogs/evaluation/device_settings.md`) says what each control does, quoted
from the device's manual and cited to the page. Where no manual was found
on an acceptable host, the page says so and `build_site.py --todo` lists it.
Nothing is added from general knowledge.

## Videos

Each page plays its video from the site (the same MP4, rewrapped so it
starts at once; nothing is re-encoded). GitHub Pages serves these free: a
site may be 1 GB, and the traffic limit is a soft 100 GB a month, about
4,000 complete plays of all nine. `player: youtube` in `site/site.yml`
switches every page to a YouTube link if that is ever outgrown. YouTube
appears as a plain link, never an embedded frame, so the pages load nothing
from other sites.

## End cards and YouTube

Built on 2026-12-24, on the author's word that day ("you can start on the
end cards"). The site was live, and each of the nine articles' addresses
answered when the cards were made.

- **End card.** `viz/end_card.py` renders one 15-second card for each
  video: the series' mark and name, the article's title, a QR code of the
  article's address, the site's address, and the next video over an empty
  frame. It is joined to the finished video as a new file
  (`/wintmp/analog_video/blog/youtube/<video>/<name>_with_end_card.mp4`),
  so no act was rendered again and no finished video was changed.
- **YouTube files.** `tools/youtube_meta.py` writes `title.txt`,
  `description.txt` (the article's address, a chapter list from the joined
  video's timing file with the card as its last chapter, the next video,
  the series, the site and the repo) and `end_screen.txt` (what to put
  where on YouTube's end screen) beside each.
- **Reviewed** by a fresh reader before the commit, with the answers'
  change. Its findings were put right test first: a chapter named for an
  act it hardly held, notes that gave 15 seconds whatever the card's
  length, a join that checked too little, and tests of the card that could
  not fail.
- **Ids.** Each video's id goes in `site/site.yml` when it is uploaded; the
  page then shows "Watch on YouTube" under its player, and
  `youtube_meta.py`, run again, links the uploaded videos in every
  description.

As built, against the plan:

- The plan kept "the right-hand third" clear. The card keeps a little more
  (from 56% across), and marks the place for YouTube's picture of the next
  video with an empty frame, because YouTube's help pages give no size or
  place for its elements.
- The card is a running stage, not a still: the mark wobbles. A still card
  of 15 seconds would have been the one stretch of the series in which
  nothing moves.
- **The site's own copies carry no end card.** A reader of the site is
  already on the article the card points to, and the page has its own link
  to the next one. This is a choice the author can reverse: pointing a
  page's `video.file` at the joined copy would do it.
- After the last video the card says "From the start: Part 1".

Known loose ends:

- The cards were read back by a decoder, not scanned with a phone from a
  screen.
- The frame for the next video is empty until the uploader lays YouTube's
  element over it. If no element is placed, the frame stays empty.
- Nothing was uploaded. The descriptions link each video's article until
  its id is in `site.yml`.
- A title of at most 100 characters is assumed; YouTube's help pages that
  were read do not state the limit.

**The home tape's clipping, from the original captures** (the author's
message of 2026-12-25, verbatim in
`site/prompt_2026-12-25_home_clipping.txt`; written the same day). The captures of 45 of the 56 recordings of December 2025 that the
site shows were found, and the owner had a report made on them. The other
eleven were found later that day, among them all of the JVC SRMV50's, and
the report was made again with them in it. The figures of the first 45 are
the same in both.
*Black and white clipping on a home tape* is rewritten round it: what the
comparison is for (what was lost, not the right brightness), a chart for
each deck, each path with the deck's corrector off and on, a possible cause
of the difference, and what an analog input keeps against SDI.

Rulings made while building it, for the author to overturn:

- **The four recordings of December 2026 keep a section of their own.** The
  new report says that its figures and theirs were counted over other
  frames and another area and must not be put in one table.
- **Levels are the middle level** (half of the picture is darker), as on
  the commercial tape's page, where the report's own words use the average.
- **The author's explanation (the corrector's new sync and blanking, then
  the next device's gain control) is given as a possible cause**, with what
  fits it and what does not settle it. Gain alone does not account for the
  AG-DS555: the dark end came down as well, by 6 to 11 points where the
  middle level came down by 6 to 13, so the step between blanking and
  picture changed too.
- **The AG-1980 is said not to follow the AG-DS555.** Its corrector moved the
  level both ways, and only the path through the ES35V lost more at black
  with it on.
- **The two AG-1980 recordings through the ES35V are component** into the
  capture card, as the site had them. Their originals' names
  (`svideo es35v sdivdeio direct`) had raised the question; the report's
  agent came back with component on 2026-12-25.
- **The JVC's recording straight into the card is said to have broken off**,
  as the author asked (`site/prompt_2026-12-25_jvc_dropped.txt`). The page
  gives what the files show: the first part ends with a picture missing as
  the tape begins to play, before the scene, and there was no processor in
  that path. The instability is given as the owner's account.
- Captures were counted again from the files, three of the first report
  and six of the second. Over the frames the report used, the averages and
  the shares stuck at black equal the report's to the last digit.

## Needed from the author

- The nine YouTube ids, when the uploads exist. A page then shows "Watch on
  YouTube" under its player.
- Which recordings to show. The switches in `recordings.yml` are a first
  guess from the owner's review of January 2026.

**The other agents' data came on 2026-12-25** (the author's message:
`site/prompt_2026-12-25_answers_8.txt`), as asked in
`CLIPPING_DATA_NEEDED.md` and `TEST_PATTERN_DATA_NEEDED.md`:

- **One clipping table for each tape.** Every figure the site had was the
  same in them. The recordings of the home tape's later round are in the
  main charts now, and `windows` and the readers of the old reports are gone.
- **The takes changed two claims.** Eight of the paths shown were captured more than
  once, and two takes of one path differ by up to 5.8 points in level. The AG-1980's and the JVC's changes with the corrector are smaller
  than that, so the page says that no effect can be told. The AG-DS555's is
  larger on every path and stands.
- **One report on all 66 recordings of the chart.** It made a new page,
  *The effect of each setting, one at a time*. It settles which setting
  of the DPS 470 costs detail on composite: Sync Mode, and not TBC Mode. And
  the X75-A3D's corrector costs detail by itself, not only through its combs.
- **Still possible:** the two matrices could be written with the new names,
  and `parse_name`, `parse_marked`, most of `as:` and the lookup by
  `source-history.csv` could go. The ids stay, because the clips' addresses
  are made of them.

Answered on 2026-12-25, seventh round (verbatim in
`site/prompt_2026-12-25_answers_7.txt`):

- **`bmasdi`** is a Blackmagic Mini Converter Analog to SDI, which sent its
  SDI to the capture card. Its recording, on the AG-1980 with the corrector
  on, is shown. It lost more, at black and white together, than any other
  recording of that deck with its corrector on, and ends on codes 64 and 940
  though it came by SDI, so the clipping page says that SDI does not give back what the device
  before it cut. The capture with the corrector off holds none of the scene:
  about six seconds of the deck's blue screen ("REW", "CH 03"), then black to
  its end, and its viewing copy is the same. So it is in no matrix (looked at
  on the owner's word, 2026-12-25). No other capture of that path was found.

Answered on 2026-12-25, sixth round (verbatim in
`site/prompt_2026-12-25_answers_6.txt`):

- **The Sony MPU-F100A and the DataVideo STC-100** went into the capture card
  by component in the home tape's recordings, as the site has it. That their
  color looks like S-Video is most likely from the S-Video leg out of the
  deck.
- **Publish twice**: the commits of that day at once, and again when the
  other agents' clipping and test chart data are here and on the pages.

Answered on 2026-12-25, fifth round (verbatim in
`site/prompt_2026-12-25_answers_5.txt`):

- **`snellhd2`, `snellhdSnellGroup` and `snellldRack`** are the Snell &
  Wilcox MACH HD. The four captures are takes of two paths now.
- **`3dY`** on the X75-PQM: its 3D comb filter on, for brightness only.
- **`sonydv`** is a Sony DSR-45A, S-Video in and component out. Its one
  capture is 0.4 seconds long and is on no page.
- **The cable from the For.A FA-9100 to the AJA FS1** is not known, so the
  two recordings with both are switched off for now.
- **A connection that a name gives is trusted**, and component is taken
  where it gives none. So the ES35V sent S-Video to the MACH I M.Sc in two
  recordings and to the capture card in two more, where the site had
  component.
- The emptied folders were cleared away the same evening, and the reports
  on the chart gathered in `tp_compare/` (not by this project). The report
  on the home tape's later round is not on the share any more; its figures
  are in `clipping.json`.

Answered on 2026-12-25, fourth round (verbatim in
`site/prompt_2026-12-25_answers_4.txt`):

- **The Sony MPU-F100A** has analog outputs only, so it was component video
  into the capture card. (The figures had raised the question: its
  recording ends on codes 64 and 940 exactly, as those made through the
  card's analog inputs do.)
- **`nr0`, `dnr0` and `nd0`** in the original captures' names all mean that
  the deck's noise reduction was off. Fifteen recordings that had "not
  recorded" now have it.
- **Settings that no name gives** are not remarked on: one thought to matter
  is in the file name. The lines about such settings, "not recorded" in the
  tables and the sentence about the processors' default settings are gone
  from the tape pages. Part 1's pages were not asked about and are as they
  were (`device_settings.md` has a line of this kind).

Answered on 2026-12-26 (verbatim in `site/prompt_2026-12-26_answers_10.txt`):

- **The dim recordings of the MACH HD are left out.** Six have 0.89 to 0.90 of
  the unit's usual brightness gain, and the owner takes them for misconfigured
  or trial runs. Five were in the row "Dim ones" of the report this answers;
  the sixth, `sw2_tpg21_cvbs_machhd-pedOn`, was missing from that row and has
  the same gain. The page on single settings has 60 recordings and 34 pairs
  since then. What rested on the six is gone with them: the comparison of two
  recordings with the same settings, the seventh finding of the overview, and
  the entry on Contrast. The two recordings with Sync Mode off (0.909) stay.
- **Next:** the author reviews the site page by page, and uploads the videos
  to YouTube after that, among the last changes.

Answered on 2026-12-25, ninth round (verbatim in
`site/prompt_2026-12-25_answers_9.txt`):

- **The pedestal and Sync Mode of the MACH HD's recordings.** Where black is
  raised, the pedestal setting is taken as off; the two recordings that named
  no setting had Sync Mode off. Nine files were renamed, each with a line in
  `source-history.csv`. Two that were second takes became `pedOn`, because
  their black is not raised. The playback by the Red Pitaya was left alone.
- **The gain behind the other difference in brightness**, taking it as
  linear: 0.895, or -0.96 dB, in the dim recordings with Sync Mode on; 0.909,
  or -0.83 dB, in the two with it off; 0.972, or -0.25 dB, in the second
  takes. The unit's Contrast control has steps of 0.2 dB. It also puts black
  where it was measured, except with Sync Mode off, where black is 0.8 IRE
  lower than the gain alone gives. On the page: "Levels, color, noise and
  scaling: the Snell & Wilcox MACH HD".
- **`sdivdeio`** is a misspelling of S-Video.
- **Say what is known, much less what is not.** The sentences that only named
  a gap are gone from every page of measurements (style guide 9).
- **The planned page on two ways to measure** is dropped.
- **The overview lists both groups of pages in one way**, and the
  measurements are not called Part 1 and Part 2.

Answered on 2026-12-25, third round (verbatim in
`site/prompt_2026-12-25_answers_3.txt`):

- **The film** may be shown and named: "Twister", a VHS release from
  Warner Bros. with the number 20100, marked "THX Digitally Mastered". The
  owner's view is that one short silent scene for comparing equipment is
  fair use. Each page says the film belongs to its owners.
- **`b2`** is the owner's number for a batch of recordings and no setting.
  **`trimmed01`** is `trimmed`.
- **`tbc` on the JVC and the Mitsubishi** is the one control each deck has
  for its corrector and its noise reduction together.
- **`bmasdi`**: the owner was not sure what it was, and named it later that
  day (the seventh round, above).
- **`htsab srmv50tbc1 04`** should have had `direct` in its name: its row
  has `as:` and a note that its box shows.
- **`dpstbc1`** is the DPS 470 at Sync Mode TBC and TBC Mode Normal, and
  **the ES35V's and the STC-100's component output** went to the capture
  card's component inputs: the two readings this site had marked as its
  own are the owner's.
- **The home tape:** each recording was a separate playback. The owner's
  script (VapourSynth) made square picture elements, deinterlaced with
  QTGMC and converted SMPTE 170M to Rec. 709.
- **The side rail** has the way back to the rest of the site.
- **Wording.** Taken: "An analog television picture"; a shorter line about
  the articles; the new introduction to the explainers; "interlaced";
  "Why videotape playback wobbles"; a summary of Part 2 that does not open
  on "heads" and does not say "every line"; "A device"; "What it can and
  cannot repair". Declined: "cadence" for "beat", the series' word. The
  reasons are entries 2 to 5 of `blogs/STYLE_GUIDE.md`.
- **The appendices are B1, B2, B3, C and D** where they were B to F, and
  B1 to B3 share the words "Color and brightness" in their titles
  ("Encoding" was not used: entry 5 of the style guide). The videos name
  each other by letter on screen, so the openings of eight videos (the
  two that gained "(TBC)" among them) and the acts with a caption that
  names an appendix were rendered again and joined (14 acts; the videos
  as they were are in each topic's `before_relabel_2026-12-25/` on the
  share), and the narration scripts, end cards and YouTube files made
  again. Pages keep their addresses.

The second list of suggestions and the answer about the home tape's clips,
the same day (verbatim in `site/prompt_2026-12-25_editorial.txt`):

- **The home tape's edge clips may be published.** They are 1.65 seconds
  of the tape, played at a quarter speed, so 6.6 seconds on the page. With
  the film's clips allowed too, the built site is pushed again.
- **"(TBC)" in a title.** Asked for Appendix A; given to Part 3 as well,
  which is the page on the corrector itself. Both openings were rendered
  again (entry 6 of the style guide).
- **Summaries.** Taken: "analog" in B1's and C's; "A comb filter tells
  color from fine detail", not "A television tells"; 'in a scheme named
  "color-under"'. Appendix A's keeps "how much they can store", which is
  the order the video puts them in, where "capabilities" was suggested.
  B3's no longer ends on "what the plug is": it says what the four pins
  of an S-Video plug are for. That S-Video also runs on two separate
  cables in studios is not added: the reference index has no source for
  it, and it is an engineer's detail.
- **One name for the measurements.** The section is "Measuring VCRs, TBCs
  and video processors" ("Measurements" in the menu), and its first page,
  which was called the same as the section, is "Overview of the
  measurements" (entry 7). "Digitizers" was not used: the pages say
  "capture card".
- **Counts.** A count in a page's text is looked up when the site is
  built. The two typed ones (a page's title, the shelf's line in
  `site.yml`) are held to the data by a test (entry 8). The "fourteen" the
  author saw was the published site, which was a commit behind.
- **Out of date.** "Part 2, planned" is gone from the overview's summary
  and from the overview's last section.
- **The side rail.** Only the list of a page's sections scrolls, so the
  links to the rest of the site stay in view under it.
- **The home tape's freeze frames were the wrong picture**, found in the
  last look at every clip before it went public. Each was eight pictures
  (an eighth of a second of tape) before the moment the matrix names, so
  it showed a walker's foot where the matrix says floor and a chair's
  leg. Every recording was early by the same amount, so the freeze frames
  did compare one moment. The cause and the cure are `STAMP` in
  `tools/sitegen/tape_media.py`; all 60 clips and freeze frames were made
  again, and each freeze frame was checked against its own clip. The
  commercial tape's were checked too and were right.

Answered on 2026-12-24, second round (verbatim in
`site/prompt_2026-12-24_answers_2.txt`):

- **Push:** the four commits then on `main` were pushed on the author's
  word. The built site (`gh-pages`) was not, because the two questions about
  publishing pictures above were not answered.
- **`dvsc`** is the DataVideo STC-100.
- **`pc`, `r3` and `sharp`** are the controls the pages took them for.
- **A name that gives no setting:** the DPS 470 was at Sync Mode TBC and TBC
  Mode Normal, and the Leitch X75-PQM had its TBC off (`unsaid` on a device
  in a matrix; a recording's box shows the rule as the owner's).
- **The commercial tape:** each recording was a separate playback; how many
  times the tape had been played is not known.
- **`sonyframestore`** is a Sony Frame Memory Unit MPU-F100A.
- **"Extreme" on the DPS 470** is the word on the unit's own menu, and the
  owner takes it to be the manual's Head Switch.
- **The last connection:** where a name does not say, SDI from any
  processor; component from the Panasonic ES35V and the DataVideo STC-100,
  which have no SDI output (`reach_of` in `tools/sitegen/tape.py`).
- **The file with the tape's title in its name** is a capture made by a
  video company, pipeline unknown. It stays switched off.
- **The home tape is the "wild" tape** of the first plan. The planned third
  tape is taken out.
- **`tbcOn`/`tbcOff` on the X75s and `combOn` on the X50** are the settings
  the pages took them for. The owner doubts that the MACH HD's version
  matters and asked whether a difference is known. The two manuals' text
  was compared: the controls these pages quote read the same in both, and
  the one addition found in version 4 is an optional Dolby E audio decoder.
- **End cards:** begin (step 8 of the first plan). Done the same day: see
  "End cards and YouTube".

Answered on 2026-12-24:

- **License:** the most permissive well-known kind. The MIT License that
  covers the code now covers the articles and videos too (`license` in
  `site/site.yml`; the footer states it). Quotations and the test chart are
  not the author's to license, and the footer says so.
- **Author address:** a public one, set for this repo; the old commits were
  changed before the first push.
- **Repo:** `digitalmacgyver/analog-video-explained`, made by the author,
  who asked for the check for stray files, the merge of `site` into `main`
  and the first push.
- **Devices:** the maker and model of all fourteen, in
  `site/data/sw2_2026-12-20/devices.yml` (`models`) and shown by
  `{{devices}}` on "The test" and "All results". The recordings by file
  name are in `device_index.md` beside it, with the owner's reading of two
  labels that later recordings may carry (`dv`, `_rp_`). Firmware and wiring
  were not given.
