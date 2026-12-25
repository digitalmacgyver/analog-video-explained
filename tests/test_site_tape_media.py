"""The comparison on a real tape: the edge videos and stills made from the recordings.

Every clip is cut to the same pictures (matched by content, since the
recordings start a frame or two apart), reduced to its left edge, widened,
slowed to a quarter speed and labeled. The tests use made-up clips, so they
need no recording.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from sitegen import tape, tape_media

ROOT = Path(__file__).resolve().parents[1]


def moving(frames: int, seed: int = 0) -> np.ndarray:
    """Small gray frames of a picture that changes all the time."""
    rng = np.random.default_rng(seed)
    base = rng.integers(0, 255, size=(frames + 80, 36, 48)).astype(np.float32)
    # each frame is like its neighbors, as a real scene's are
    smooth = np.stack([base[i:i + 6].mean(axis=0) for i in range(frames + 60)])
    return smooth


def test_a_clip_that_starts_later_is_found_by_its_pictures():
    scene = moving(400)
    ref = scene[20:320]
    late = scene[23:330] + 12.0                     # three frames on, and brighter all over
    found = tape_media.offset(ref, late, around=0, span=20)
    assert found.frames == -3 and found.like > 0.9
    far = scene[0:330]
    assert tape_media.offset(ref, far, around=20, span=10).frames == 20


def test_a_clip_that_matches_nothing_is_reported_as_unlike():
    ref = moving(300, seed=1)[:300]
    other = moving(300, seed=2)[:300]
    assert tape_media.offset(ref, other, around=0, span=10).like < 0.5


def panned(first: int, count: int, aside: int = 0, seed: int = 3) -> np.ndarray:
    """Small gray frames `first` onward of a scene the camera pans across, a cell a frame, with something in
    it that changes whatever the camera does. `aside` puts the whole picture that many cells to the right."""
    rng = np.random.default_rng(seed)
    wide = rng.integers(0, 255, size=(36, 400)).astype(np.float32)             # what the camera pans over
    rows = rng.integers(0, 255, size=(400, 36, 1)).astype(np.float32)           # the same all along a row
    return np.stack([wide[:, 8 + k - aside:8 + k - aside + 48] + 0.35 * rows[k] for k in range(first, first + count)])


def test_a_picture_that_sits_to_one_side_is_still_matched_to_the_right_frame():
    """One recording's picture is some ten columns to the right of the others'. In a scene the camera pans
    across, a picture moved sideways looks most like the next frame, so a match that ignores the
    displacement lands a frame off."""
    ref = panned(20, 200)
    clip = panned(15, 220, aside=1)                 # five frames early, and one cell to the right
    found = tape_media.offset(ref, clip, around=0, span=20)
    assert found.frames == 5 and found.like > 0.99 and found.aside == 1
    straight = tape_media.offset(ref, panned(15, 220), around=0, span=20)
    assert straight.frames == 5 and straight.aside == 0


def test_where_a_clip_is_looked_for_allows_for_a_reference_that_starts_late():
    """clip[k + frames] is the reference's picture k: the scene starts `row` seconds into the clip and
    `reference` seconds into the reference, so the clip is ahead by the difference."""
    assert tape_media.expected(10, 0) == 599
    assert tape_media.expected(10, 2) == 480
    assert tape_media.expected(0, 2) == -120


def test_a_clip_left_out_of_a_run_is_not_taken_for_one_made_with_the_new_cut(tmp_path, monkeypatch):
    """`--only` remakes some clips. If the cut has changed since the others were made, they are still to
    be made, and the next run without `--only` must make them."""
    import shutil

    for part in ("tape_clip04/recordings.yml", "sw2_2026-12-20/devices.yml"):
        (tmp_path / "site/data" / part).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "site/data" / part, tmp_path / "site/data" / part)
    used = [row.id for row in tape.Matrix.load(tmp_path).used]
    still = {"at": 100}
    rendered: list[str] = []

    def plan(matrix, work, say=print):
        return {"reference": used[0], "first": 1, "frames": 300, "still": still["at"], "rate": tape_media.OUT_RATE,
                "seconds": 20.0, "clips": {key: {"start": 1, "like": 1.0} for key in used}}

    def render(clip, band_png, first, count, video, still_png, at, crf=tape_media.CRF):
        rendered.append(video.stem)
        video.parent.mkdir(parents=True, exist_ok=True)
        video.write_bytes(b"a clip")
        still_png.write_bytes(b"a still")

    monkeypatch.setattr(tape_media, "plan", plan)
    monkeypatch.setattr(tape_media, "render", render)
    quiet = lambda line: None
    tape_media.make(tmp_path, say=quiet)
    assert sorted(rendered) == sorted(used)
    rendered.clear()
    tape_media.make(tmp_path, say=quiet)
    assert rendered == []                           # nothing has changed: nothing is made again
    still["at"] = 200                               # the freeze frame is moved
    tape_media.make(tmp_path, only=[used[3]], say=quiet)
    assert rendered == [used[3]]
    stale = tape_media.stale(json.loads((tmp_path / tape.DATA / "media.json").read_text(encoding="utf-8")), used)
    assert sorted(stale) == sorted(set(used) - {used[3]})          # and the record says which are behind
    rendered.clear()
    tape_media.make(tmp_path, say=quiet)
    assert sorted(rendered) == sorted(set(used) - {used[3]})
    assert tape_media.stale(json.loads((tmp_path / tape.DATA / "media.json").read_text(encoding="utf-8")), used) == []


def test_the_window_is_the_stretch_every_clip_has():
    # offsets: clip[k + o] is reference[k]
    got = tape_media.window(reference=673, clips={"a": (0, 673), "b": (-2, 672), "c": (597, 1712), "d": (1, 660)},
                            most=659)
    assert got.first == 2                           # clip b has no picture before the reference's third
    assert got.count == 657                         # and the cap of 659 reference frames ends it
    assert got.start_of("b") == 0 and got.start_of("c") == 599 and got.start_of("a") == 2
    short = tape_media.window(reference=673, clips={"a": (0, 673), "e": (0, 300)}, most=659)
    assert short.count == 300


def test_the_filter_takes_the_left_columns_widens_them_and_slows_them():
    chain = tape_media.strip_filter(first=599, count=657)
    assert "between(n\\,599\\,1255)" in chain
    assert "crop=64:ih:0:0" in chain and "scale=384:486:flags=neighbor" in chain
    assert tape_media.OUT_RATE == "15000/1001"       # a quarter of 59.94 pictures a second


def test_the_band_carries_the_label_in_noto_sans_and_is_the_same_size_for_every_clip():
    matrix = tape.Matrix.load(ROOT)
    height = tape_media.band_height(matrix)
    assert height % 2 == 0
    sizes = {tape_media.band(matrix, row, height).size for row in matrix.used}
    assert sizes == {(384, height)}
    picture = tape_media.band(matrix, matrix.row("ag1980tbc1-direct-04-01"), height)
    assert np.asarray(picture.convert("L")).max() > 200          # words are drawn on it


def test_the_bands_note_its_scale_and_its_ticks_stand_clear_of_each_other():
    """Below the label a band has three things, one under another: what the picture is, the scale's
    numbers, and its ticks. Rows of empty band part each from the next."""
    matrix = tape.Matrix.load(ROOT)
    height = tape_media.band_height(matrix)
    row = max(matrix.used, key=lambda r: len(tape_media._lines(matrix, r)))        # the fullest band
    pixels = np.asarray(tape_media.band(matrix, row, height).convert("RGB"), dtype=np.int16)
    inked = (np.abs(pixels - np.array(tape_media.BAND)).sum(axis=2) > 30).any(axis=1)
    below = 5 + 17 * len(tape_media._lines(matrix, row))
    runs, inside = 0, False
    for y in range(below, height):
        if inked[y] and not inside:
            runs += 1
        inside = bool(inked[y])
    assert runs == 3


def test_every_character_a_band_draws_is_one_its_font_has():
    """A character the font lacks is drawn as an empty box. Noto Sans has no arrow, for one."""
    from fontTools.ttLib import TTFont
    matrix = tape.Matrix.load(ROOT)
    have = set(TTFont(tape_media.FONT).getBestCmap()) & set(TTFont(tape_media.FONT_BOLD).getBestCmap())
    drawn = {ch for row in matrix.used for words, _ in tape_media._lines(matrix, row) for ch in words}
    drawn |= set(tape_media.NOTE)
    assert sorted(ch for ch in drawn if ord(ch) not in have) == []


def test_a_clip_is_made_again_when_the_words_on_its_band_change():
    """What tells a clip that is up to date from one that is not: the band it was made with, among other things."""
    matrix = tape.Matrix.load(ROOT)
    row = matrix.used[0]
    height = tape_media.band_height(matrix)
    first = tape_media.band_mark(tape_media.band(matrix, row, height))
    assert first == tape_media.band_mark(tape_media.band(matrix, row, height))
    other = tape_media.band_mark(tape_media.band(matrix, matrix.used[-1], height))
    assert first != other and len(first) == 16


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    """Two made-up clips of the recordings' size and rate, the second two frames late."""
    folder = tmp_path_factory.mktemp("clips")
    out = tmp_path_factory.mktemp("out")
    for name, skip in (("one", 0), ("two", 2)):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=654x486:rate=60000/1001",
                        "-vf", f"select=gte(n\\,{skip}),setpts=N/FRAME_RATE/TB", "-frames:v", "90",
                        "-c:v", "libx264", "-preset", "ultrafast", "-qp", "0", str(folder / f"{name}.mov")], check=True)
    return folder, out


def test_two_clips_are_cut_to_the_same_pictures_and_made_into_edge_videos(made):
    folder, out = made
    sigs = {name: tape_media.signature(folder / f"{name}.mov") for name in ("one", "two")}
    assert len(sigs["one"]) == 90
    late = tape_media.offset(sigs["one"], sigs["two"], around=0, span=10)
    assert late.frames == -2
    cut = tape_media.window(reference=90, clips={"one": (0, 90), "two": (late.frames, 90)}, most=60)
    assert (cut.first, cut.count) == (2, 58)             # from the first picture both have to the scene's end
    label = Image.new("RGB", (384, 40), (24, 24, 24))
    label.save(out / "band.png")
    for name in ("one", "two"):
        tape_media.render(folder / f"{name}.mov", out / "band.png", cut.start_of(name), cut.count,
                          out / f"{name}.mp4", out / f"{name}.png", still=30, crf=30)
    for name in ("one", "two"):
        probe = json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
             "stream=width,height,nb_read_frames,r_frame_rate,codec_name,pix_fmt", "-of", "json", str(out / f"{name}.mp4")],
            capture_output=True, text=True, check=True).stdout)["streams"][0]
        assert (probe["width"], probe["height"]) == (384, 486 + 40)
        assert int(probe["nb_read_frames"]) == 58 and probe["r_frame_rate"] == "15000/1001"
        assert (probe["codec_name"], probe["pix_fmt"]) == ("h264", "yuv420p")
        assert Image.open(out / f"{name}.png").size == (384, 486 + 40)
    # the same picture is in both stills: the clips were cut to the same start
    a = np.asarray(Image.open(out / "one.png").convert("L"), dtype=np.float32)[40:]
    b = np.asarray(Image.open(out / "two.png").convert("L"), dtype=np.float32)[40:]
    assert np.abs(a - b).mean() < 2.0


def pictures_of(video: Path, width: int, height: int) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, height, width).astype(np.float32)


@pytest.mark.parametrize("still", [1, 30, 57])
def test_the_freeze_frame_is_the_picture_of_the_clip_that_was_asked_for(made, still):
    """The clip and its freeze frame come from one pass, and the freeze frame is counted in the clip's own
    pictures. It was once counted in a stream that held some pictures twice (the band and the strip were
    stamped a sliver of time apart), so it came out some pictures early: eight, on the home tape."""
    folder, out = made
    Image.new("RGB", (384, 40), (24, 24, 24)).save(out / "band_s.png")
    tape_media.render(folder / "one.mov", out / "band_s.png", 2, 58, out / f"s{still}.mp4", out / f"s{still}.png",
                      still=still, crf=30)
    clip = pictures_of(out / f"s{still}.mp4", 384, 486 + 40)[:, 40:]
    assert len(clip) == 58
    frozen = np.asarray(Image.open(out / f"s{still}.png").convert("L"), dtype=np.float32)[40:]
    apart = [float(np.abs(picture - frozen).mean()) for picture in clip]
    assert int(np.argmin(apart)) == still, (int(np.argmin(apart)), [round(a, 1) for a in apart[max(0, still - 4):still + 2]])


def test_the_shown_stretch_can_be_held_to_part_of_what_the_recordings_share():
    """The matrix may show less than the recordings share: `shown`, in seconds of the scene."""
    clips = {"a": (0, 700), "b": (-3, 700), "c": (600, 1400)}
    whole = tape_media.window(660, clips, most=660)
    assert (whole.first, whole.count) == (3, 657)
    part = tape_media.window(660, clips, most=480, since=357)
    assert (part.first, part.count) == (357, 123)
    assert part.start_of("c") == 957 and part.start_of("b") == 354
    with pytest.raises(ValueError, match="share no stretch"):
        tape_media.window(660, clips, most=300, since=357)


def test_the_stretch_the_matrix_shows_holds_the_freeze_frame():
    matrix = tape.Matrix.load(ROOT)
    since, until = tape_media.shown(matrix)
    at = round(float(matrix.scene["still_at"]) * float(tape_media.RATE))
    assert 0 <= since < at < until <= round(float(matrix.scene["seconds"]) * float(tape_media.RATE))
