# Narration script: How a television draws a picture

Narration for `crt_illustration.mp4`, keyed to the video's clock. Times are minutes:seconds.

This file is generated. The narration text is in `build_script.py` beside it, and the times come from
`media/beats/crt_illustration.json`, which the renderer writes. After changing either, run
`./venv/bin/python blogs/simple_cvbs_signals/build_script.py`.

- Length: 5:12.2. Default settings: 9 lines, one line every two seconds, pace 1.5, 1080p60.
- The picture never pauses. Captions change while it keeps running, so a line may be started a little early or
  finished a little late without anything on screen waiting for it.
- Each narration line fits the time its caption is on screen at an unhurried 2.6 words a second.
- The caption column is the text on screen; the narration says the same thing in a speaking voice.
- Say IRE as three letters. Say NTSC as four letters.
- There is no recorded voice-over yet. The video is complete without sound: the captions carry it.

## Opening  (0:00.0 to 0:31.7)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 0:00.9 to 0:07.8 | The toy screen alone, showing a steady picture of eight stripes. The speed scale sits at 15,734. | This is a television picture. A tiny one, drawn very fast. | This is a television picture. A very small one, drawn very fast. |
| 0:08.3 to 0:21.8 | The marker slides down the speed scale. The stripes flicker, break into rolling bands, then a single dot appears. | Slow it down about 31,000 times... | Let's slow it down. Not a little: about thirty-one thousand times. Watch the steady picture start to flicker, then roll. |
| 0:22.3 to 0:31.1 | The dot sweeps left to right, row after row, leaving a trail that fades. | ...and it turns out to be one moving dot. | And there it is. The whole picture was one moving dot. |

## 1 · Voltage in, brightness out  (0:31.7 to 0:57.5)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 0:32.6 to 0:40.1 | The dot is parked mid-screen. On the right, the signal plot draws a voltage rising and falling. | A video signal is a voltage that changes over time. | A video signal is a voltage that changes over time. One number, up and down. |
| 0:40.6 to 0:48.5 | Same again: the dot brightens as the trace climbs and dims as it falls. | Higher voltage, brighter dot. Lower voltage, darker dot. | The dot simply follows it. Higher voltage, brighter dot. Lower voltage, darker dot. |
| 0:49.0 to 0:56.9 | The 100 and 0 labels on the plot brighten. | Engineers count it in IRE units: near 0 is black, 100 is white. | Engineers measure it in I-R-E units. Near zero is black. One hundred is white. |

## 2 · When becomes where  (0:57.5 to 1:31.8)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 0:58.4 to 1:06.7 | The dot crosses the screen once every two seconds. A gauge above the screen shows its sideways position. | Now sweep the dot from left to right while the voltage climbs. | Now sweep the dot from left to right while the voltage climbs. |
| 1:07.2 to 1:14.7 | The stripe: dark at the left, bright at the right, fading before the dot returns. | The screen keeps glowing briefly where the dot has been. | The screen glows briefly wherever the dot has been, leaving a stripe. |
| 1:15.2 to 1:24.7 | A second copy of the signal appears above the screen, drawn against position. Its marker rides exactly above the dot. | Earlier in the signal lands further left. Later lands further right. | Early in the signal lands on the left. Late in the signal lands on the right. |
| 1:25.2 to 1:31.2 | A few more sweeps. | Timing decides position. Hold on to that idea. | Timing decides position. Hold on to that idea; we will need it. |

## 3 · Getting back  (1:31.8 to 2:34.9)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 1:32.7 to 1:41.0 | The dot keeps snapping back to the left at the end of each sweep. | At the right edge the dot has to get back. How does it know when? | At the right edge the dot must return. How does it know when? |
| 1:41.5 to 1:49.0 | A dip to -40 appears at the start of every line in the signal plot. | The signal tells it: a sharp dip below black, the sync pulse. | The signal tells it, with a sharp dip below black: the sync pulse. |
| 1:49.5 to 1:57.7 | Each time the dot snaps back it shows only as a hollow ring, while the signal sits at the bottom of the dip. | The dot is switched off for the trip back, so nothing is drawn. | The dot is switched off for the trip back, so nothing is drawn. |
| 1:58.2 to 2:05.1 | A small ripple has joined the dip. A box marks the gap in the signal plot, then the view changes to an enlargement of it. | Now look closely at the gap between one line and the next. | Look closely at the gap between one line and the next. |
| 2:08.2 to 2:16.3 | Enlargement of the gap. Labels appear: front porch, sync pulse, back porch. | The dip is the sync pulse. The flat steps beside it are called porches. | The dip is the sync pulse. The flat steps beside it are called porches. |
| 2:16.8 to 2:24.9 | The colorburst label appears over the nine ripples. | The ripple is the colorburst: a reference the television uses for color. | The little ripple is the colorburst, a reference the television uses for color. |
| 2:25.8 to 2:34.3 | Back to the screen. The plot above it becomes the horizontal sweep history, scrolling upward. | Plot the dot's sideways position over time and you get a sawtooth. | Plot the dot's sideways position over time and you get a sawtooth: slow ramp, quick snap back. |

## 4 · Stacking lines  (2:34.9 to 3:06.6)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 2:35.8 to 2:47.3 | A vertical gauge and its history appear at the left. The dot steps down two rows after each line, returns to the top, and starts again. | One stripe is not a picture. A second, slower sweep moves the dot down. | One stripe is not a picture. A second, slower sweep moves the dot down. |
| 2:47.8 to 2:57.3 | The Lines table appears: one small copy of the signal per row, level with the row it painted. The same rows are drawn again and again; the rows between stay dark. | Each line of signal becomes one row of the picture. Notice the gaps. | Each line of signal becomes one row of the picture. Notice the gaps. |
| 2:57.8 to 3:06.0 | The pass ends, the long pulse arrives in the signal plot, and the dot, switched off, glides back up. | At the bottom a much longer dip arrives: vertical sync. Back to the top. | At the bottom, a much longer dip arrives. Vertical sync: back to the top. |

## 5 · Two passes  (3:06.6 to 4:02.9)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 3:07.5 to 3:16.9 | The first pass finishes. After the long pulse the dot starts half-way along the top row, then paints rows 3, 5 and 7. | The first pass skipped every other row. The second pass fills them in. | That first pass skipped every other row. The second pass fills them in. |
| 3:17.4 to 3:26.1 | The Right now column appears and the row numbers take the two fields' colors. | Each pass is called a field. Two fields make one complete picture. | Each pass is called a field. Two fields make one complete picture. |
| 3:26.6 to 3:35.5 | The second field again, with its indicator lit. | Two quick half-pictures flicker less than one slow full one. | Why bother? Two quick half-pictures flicker less than one slow full one. |
| 3:36.4 to 3:44.4 | Full-screen aside: the true path of the first field, as sloping rows. | On a real screen the dot sinks steadily, so every row slopes a little. | On a real screen the dot sinks steadily, so every row slopes a little. |
| 3:44.9 to 3:53.1 | The second field is added, starting at the top center. | A field is 4½ lines long, so the next one starts half-way along a line... | A field is four and a half lines, so the next starts mid-line. |
| 3:53.6 to 4:01.7 | Both fields together, interleaved. | ...so field 2's rows land half-way between field 1's rows: in the gaps. | So the second field's rows land half-way between the first's: in the gaps. |

## 6 · The whole machine  (4:02.9 to 5:12.2)

| Time | On screen | Caption | Narration |
|---|---|---|---|
| 4:03.8 to 4:20.1 | Every panel running together for one complete picture. | Signal in. Two sweeps steering. One dot painting. | Here is the whole machine. The signal comes in. Two sweeps steer. And one dot does all the painting. |
| 4:20.6 to 4:38.9 | A second complete picture. | Watch one thing at a time: the dot, the two sweeps, the signal, the rows. | Watch one thing at a time: the dot, the two sweeps, the signal, the rows filling in. They never fall out of step. |
| 4:39.8 to 4:48.8 | Table: the toy beside real NTSC (525 lines, 262½ in each field, 15,734 lines a second). | A real television does the same, with more lines and far faster. | A real television does the same thing, with more lines, and enormously faster. |
| 4:49.7 to 5:02.9 | The other panels fade away. The speed scale returns and its marker climbs back to 15,734. | Now speed it back up, and the dot becomes a picture again. | Now speed it back up. The dot blurs into bands, and the bands into a steady picture. |
| 5:03.4 to 5:11.6 | The steady picture holds, then fades out. | It all depends on exact timing. Next: what happens when the timing slips. | It all depends on exact timing. Next time: what happens when the timing slips. |
