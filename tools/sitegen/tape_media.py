"""The comparison on a real tape: an edge video and a still for each recording that is used.

What a reader is shown of a recording is the left 64 columns of the picture,
six times as wide and at a quarter of the speed, with a band of words above
saying how the recording was made. The widening makes a sideways step of one
pixel six pixels on the screen; the slowing lets the eye follow it.

Every clip is cut to the same pictures first. The recordings start a frame or
two apart, so each is matched to one reference recording by its content
(`offset`), and all are cut to the stretch they share (`window`). A still is
then the same picture in every recording.

The clips are small and much compressed, for playing on a web page. What they
are made from was already deinterlaced and resized by the recordings' owner,
and that leaves its own mark on the edge (the owner's briefing measured it):
each field became a whole picture, so an offset between the two fields of a
frame shows as a step from one picture to the next, and the edge is a little
smoother from line to line than in the capture. The page says so.

Each clip's entry in the manifest records what it was made with (`made`), so
a clip that a run leaves alone is never taken for one made with a newer cut
(`stale`).
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import tape

RATE = Fraction(60000, 1001)       # the recordings: one picture for each field of the tape
SLOW = 4                           # each picture is shown for four pictures' time
OUT_RATE = "15000/1001"
# Picture n of a clip is stamped with exactly n pictures' time. The band of words and the strip of picture are
# stacked by their stamps: stamped a sliver apart (a time worked out in fractions of a second and cut short),
# the stack holds some pictures twice, and a freeze frame counted in it comes out early.
STAMP = "settb=expr=1001/15000,setpts=N"
COLUMNS = 64                       # of the 654 across a recording
WIDE = 6
LINES = 486
WIDTH = COLUMNS * WIDE
CRF = 26                           # how hard the clips are compressed (x264; lower is bigger and closer)
SMALL = (48, 36)                   # the size of the copies that clips are matched by
ASIDE = 2                          # how many cells of such a copy, to either side, a clip's picture is looked for
STRAIGHT_UNLESS = 0.02             # a picture is taken to sit to one side only if that matches better by this much
FONT = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
BAND = (24, 24, 24)
INK, DIM = (240, 240, 240), (170, 170, 170)
NOTE = "left 64 columns, 6\u00d7 wide, \u00bc speed"
NOTE_ABOVE_FOOT, NUMBERS_ABOVE_FOOT = 40, 23      # where the note and the scale's numbers start, up from the band's foot
MEDIA = Path("blogs") / "tape_comparison" / "media"
WHOLE_CRF = 21                     # for clips of the whole picture, where noise and fine detail are what is looked at
WHOLE_GOP = 24                     # a picture that stands alone every second, so stepping back is quick


# ---- which kind of clip a matrix asks for ----------------------------------------------------

def kind_of(matrix: tape.Matrix) -> str:
    """`edge`: the left columns, widened and slowed (the home tape). `whole`: the whole picture at its own speed."""
    return str(matrix.scene.get("kind", "edge"))


def rate_of(matrix: tape.Matrix) -> Fraction:
    """Pictures a second in a matrix's recordings."""
    return Fraction(str(matrix.scene["rate"])) if matrix.scene.get("rate") else RATE


def media_of(matrix: tape.Matrix) -> Path:
    """The folder, under the repo, that a matrix's clips and stills are kept in."""
    return MEDIA / kind_of(matrix)


def size_of(path: Path) -> tuple[int, int]:
    """A video's width and height."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout
    width, height = out.strip().split(",")[:2]
    return int(width), int(height)


# ---- matching clips by their pictures -------------------------------------------------------

def signature(path: Path) -> np.ndarray:
    """A small gray copy of every frame: the middle of the picture, where no recording has an edge."""
    w, h = SMALL
    vf = f"crop=iw*0.8:ih*0.8:iw*0.1:ih*0.1,scale={w}:{h}:flags=area,format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an", "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w)


def _unit(frames: np.ndarray) -> np.ndarray:
    x = frames.reshape(len(frames), -1).astype(np.float32)
    x = x - x.mean(axis=1, keepdims=True)
    size = np.linalg.norm(x, axis=1, keepdims=True)
    return x / np.where(size == 0, 1, size)


@dataclass
class Offset:
    frames: int        # clip[k + frames] is the reference's picture k
    like: float        # 1 is the same pictures; a level or a gain all over does not lower it
    aside: int = 0     # how many cells to the right of the reference's the clip's picture sits


def _in_time(ref: np.ndarray, other: np.ndarray, around: int, span: int) -> Offset:
    best = Offset(around, -1.0)
    for o in range(around - span, around + span + 1):
        k0, k1 = max(0, -o), min(len(ref), len(other) - o)
        if k1 - k0 < min(60, len(ref) // 2):
            continue
        like = float(np.mean(np.sum(ref[k0:k1] * other[k0 + o:k1 + o], axis=1)))
        if like > best.like:
            best = Offset(o, like)
    return best


def offset(reference: np.ndarray, clip: np.ndarray, around: int = 0, span: int = 40) -> Offset:
    """How many frames into `clip` the reference's first picture is, looking `span` frames either side of `around`.

    A device may put the whole picture a little to one side. Where the camera pans, a picture moved
    sideways looks most like a neighboring frame, so the match is tried with the clip's picture moved
    back by a cell or two as well, and the best of them is taken."""
    width = reference.shape[2]
    found = {}
    for aside in range(-ASIDE, ASIDE + 1):
        ref = reference[:, :, max(0, -aside):width - max(0, aside)]
        other = clip[:, :, max(0, aside):width - max(0, -aside)]
        found[aside] = _in_time(_unit(ref), _unit(other), around, span)
        found[aside].aside = aside
    best = max(found.values(), key=lambda o: o.like)
    return best if best.like > found[0].like + STRAIGHT_UNLESS else found[0]


def expected(row_start_s: float, reference_start_s: float, rate: Fraction = RATE) -> int:
    """Where a clip is looked for: the scene starts this far into the clip and that far into the reference,
    and clip[k + frames] is the reference's picture k."""
    return round((row_start_s - reference_start_s) * float(rate))


@dataclass
class Window:
    first: int                         # the reference's first picture that every clip has
    count: int
    offsets: dict[str, int]

    def start_of(self, clip: str) -> int:
        """The frame of `clip` that the shown stretch starts on."""
        return self.first + self.offsets[clip]


def window(reference: int, clips: dict[str, tuple[int, int]], most: int, since: int = 0) -> Window:
    """The stretch of the reference that every clip has, from its picture `since` at the earliest and not past
    its picture `most`. `clips` gives each clip's offset and its length in frames."""
    first = max([since, 0] + [-o for o, _ in clips.values()])
    last = min([reference, most] + [n - o for o, n in clips.values()])
    if last <= first:
        raise ValueError("the clips share no stretch of the scene")
    return Window(first, last - first, {name: o for name, (o, _) in clips.items()})


def shown(matrix: tape.Matrix) -> tuple[int, int]:
    """The pictures of the scene that may be shown, as (first, one past the last): all of it, or the stretch
    the matrix names in seconds (`shown`), which is how the people in the scene are kept out of the clips."""
    rate = float(rate_of(matrix))
    whole = round(float(matrix.scene["seconds"]) * rate)
    part = matrix.scene.get("shown")
    if not part:
        return 0, whole
    since, until = round(float(part[0]) * rate), min(whole, round(float(part[1]) * rate))
    if not 0 <= since < until:
        raise ValueError(f"`shown` in the matrix is not a stretch of the scene: {part}")
    return since, until


# ---- the band of words above each clip ------------------------------------------------------

def _wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + ([line] if line else [])


def _lines(matrix: tape.Matrix, row: tape.Row) -> list[tuple[str, str]]:
    """The band's lines of words, each with the face it is set in."""
    probe = ImageDraw.Draw(Image.new("RGB", (WIDTH, 10)))
    bold, plain = ImageFont.truetype(FONT_BOLD, 13), ImageFont.truetype(FONT, 13)
    out = [(line, "bold") for line in _wrap(probe, matrix.deck_label(row), bold, WIDTH - 12)]
    # Noto Sans has no arrow, so the band joins the steps of a path with the mark it does have
    path = matrix.shown_label(row).replace(tape.ARROW, " \u203a ")
    out += [(line, "plain") for line in _wrap(probe, "\u203a " + path, plain, WIDTH - 12)]
    return out


def band_height(matrix: tape.Matrix) -> int:
    """One height for every clip, so that two play side by side line for line: room for the longest label."""
    most = max(len(_lines(matrix, row)) for row in matrix.used)
    height = 8 + 17 * most + NOTE_ABOVE_FOOT + 2
    return height + height % 2


def band(matrix: tape.Matrix, row: tape.Row, height: int) -> Image.Image:
    """The band above a clip: the deck and its settings, the path, what the picture below is, and a scale of columns."""
    picture = Image.new("RGB", (WIDTH, height), BAND)
    draw = ImageDraw.Draw(picture)
    faces = {"bold": ImageFont.truetype(FONT_BOLD, 13), "plain": ImageFont.truetype(FONT, 13)}
    y = 5
    for words, face in _lines(matrix, row):
        draw.text((6, y), words, font=faces[face], fill=INK)
        y += 17
    small = ImageFont.truetype(FONT, 11)
    draw.text((6, height - NOTE_ABOVE_FOOT), NOTE, font=small, fill=DIM)
    for column in range(0, COLUMNS + 1, 8):                      # a scale: one tick for every eight columns
        x = min(column * WIDE, WIDTH - 1)
        draw.line([(x, height - 6), (x, height - 1)], fill=DIM)
        if 0 < column < COLUMNS:
            words = str(column)
            draw.text((x - draw.textlength(words, font=small) / 2, height - NUMBERS_ABOVE_FOOT), words,
                      font=small, fill=DIM)
    return picture


def band_mark(picture: Image.Image) -> str:
    """A short mark of a band's picture: a clip made with another band has another mark, and is made again."""
    return hashlib.sha256(picture.tobytes()).hexdigest()[:16]


# ---- making a clip and its still ------------------------------------------------------------

def strip_filter(first: int, count: int) -> str:
    """The frames `first` to `first + count - 1`, their left columns, widened without smoothing."""
    return (f"select=between(n\\,{first}\\,{first + count - 1}),{STAMP},"
            f"crop={COLUMNS}:ih:0:0,scale={WIDTH}:{LINES}:flags=neighbor")


def render(clip: Path, band_png: Path, first: int, count: int, video: Path, still_png: Path, still: int,
           crf: int = CRF) -> None:
    """Write the edge video of `count` frames of `clip` from frame `first`, and a still of frame `still` of those.
    Both come from one pass over the clip, and the still is taken before the video is compressed."""
    video.parent.mkdir(parents=True, exist_ok=True)
    graph = (f"[0:v]{strip_filter(first, count)},format=yuv420p[strip];[1:v]{STAMP},format=yuv420p[band];"
             f"[band][strip]vstack=inputs=2:shortest=1,split[a][b];"
             f"[b]select=eq(n\\,{still}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24[one]")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-loop", "1", "-framerate", OUT_RATE, "-i", str(band_png),
         "-filter_complex", graph,
         "-map", "[a]", "-an", "-r", OUT_RATE, "-frames:v", str(count),
         "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-g", "15", "-pix_fmt", "yuv420p",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
         str(video),
         "-map", "[one]", "-frames:v", "1", "-update", "1", str(still_png)], check=True)


def render_whole(clip: Path, first: int, count: int, rate: Fraction, video: Path,
                 stills: list[tuple[int, Path, Path, list[int]]], crf: int = WHOLE_CRF) -> None:
    """Write `count` whole pictures of `clip` from frame `first` as a video with no sound, and for each of
    `stills` (which picture of those, where its still goes, where its crop goes, and the crop's left, top,
    width and height) a still taken before the video is compressed and the part of it the crop names."""
    video.parent.mkdir(parents=True, exist_ok=True)
    graph = (f"[0:v]select=between(n\\,{first}\\,{first + count - 1}),setpts=N/({rate.numerator}/{rate.denominator})/TB,"
             f"split={len(stills) + 1}[a]" + "".join(f"[s{i}]" for i in range(len(stills))))
    for i, (picture, _, _, _) in enumerate(stills):
        graph += (f";[s{i}]select=eq(n\\,{picture}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,"
                  f"format=rgb24[o{i}]")
    command = ["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-filter_complex", graph,
               "-map", "[a]", "-an", "-r", f"{rate.numerator}/{rate.denominator}", "-frames:v", str(count),
               "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-g", str(WHOLE_GOP), "-pix_fmt", "yuv420p",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
               str(video)]
    for i, (_, png, _, _) in enumerate(stills):
        command += ["-map", f"[o{i}]", "-frames:v", "1", "-update", "1", str(png)]
    subprocess.run(command, check=True)
    for _, png, crop_png, (left, top, width, height) in stills:
        with Image.open(png) as opened:
            picture = opened.convert("RGB")
        picture.save(png, optimize=True)                  # the same picture, in a smaller file
        picture.crop((left, top, left + width, top + height)).save(crop_png, optimize=True)


# ---- every recording that is used -----------------------------------------------------------

def source_of(matrix: tape.Matrix, row: tape.Row) -> Path:
    if row.pattern:
        found = sorted(Path(matrix.scene["folder"]).glob(row.pattern))
        if len(found) != 1:
            raise FileNotFoundError(f"{row.id}: the pattern finds {len(found)} files")
        return found[0]
    return matrix.file_of(row)


def _signature_kept(matrix: tape.Matrix, row: tape.Row, work: Path) -> np.ndarray:
    kept = work / "sig" / f"{row.id}.npy"
    if kept.exists():
        return np.load(kept)
    frames = signature(source_of(matrix, row))
    kept.parent.mkdir(parents=True, exist_ok=True)
    np.save(kept, frames)
    return frames


def plan(matrix: tape.Matrix, work: Path, say=print) -> dict:
    """Match every used recording to the reference and find the stretch they share. Returns what the manifest records."""
    rate = float(rate_of(matrix))
    reference = matrix.row(str(matrix.scene["reference"]))
    ref = _signature_kept(matrix, reference, work)
    found: dict[str, Offset] = {}
    lengths: dict[str, int] = {}
    for row in matrix.used:
        frames = _signature_kept(matrix, row, work)
        found[row.id] = offset(ref, frames, around=expected(row.start_s, reference.start_s, rate_of(matrix)),
                               span=int(matrix.scene.get("search_frames", 40)))
        lengths[row.id] = len(frames)
        if found[row.id].aside:
            say(f"  note: the picture of {row.id} sits to one side of the reference's "
                f"({found[row.id].aside:+d} of {SMALL[0]} parts of the middle of the picture); it was matched so")
        if found[row.id].like < float(matrix.scene.get("unlike_below", 0.9)):
            say(f"  note: {row.id} is only {found[row.id].like:.2f} like the reference "
                f"(offset {found[row.id].frames} frames); look at its clip")
    since, until = shown(matrix)
    cut = window(len(ref), {key: (found[key].frames, lengths[key]) for key in found}, most=until, since=since)
    still = round(float(matrix.scene.get("still_at", 5)) * rate) - cut.first
    if not 0 <= still < cut.count:
        raise ValueError(f"the freeze frame (`still_at`) is not in the stretch that is shown: picture {still} "
                         f"of {cut.count}")
    if kind_of(matrix) == "whole":
        moments = []
        for moment in matrix.scene.get("moments") or []:
            picture = round(float(moment["at"]) * rate) - cut.first
            if not 0 <= picture < cut.count:
                raise ValueError(f"the moment {moment['id']!r} is not in the stretch that is shown")
            moments.append({"id": str(moment["id"]), "picture": picture, "crop": [int(n) for n in moment["crop"]]})
        own = rate_of(matrix)
        return {"reference": reference.id, "first": cut.first, "frames": cut.count, "still": still,
                "rate": f"{own.numerator}/{own.denominator}", "seconds": round(cut.count / rate, 3), "moments": moments,
                "clips": {key: {"start": cut.start_of(key), "like": round(found[key].like, 3),
                                "aside": found[key].aside} for key in found}}
    return {"reference": reference.id, "first": cut.first, "frames": cut.count, "still": still,
            "rate": OUT_RATE, "seconds": round(cut.count * SLOW / rate, 3),
            "clips": {key: {"start": cut.start_of(key), "like": round(found[key].like, 3)} for key in found}}


def make(root: Path, only: list[str] | None = None, force: bool = False, jobs: int = 2, crf: int | None = None,
         say=print, data: Path = tape.DATA) -> dict:
    """Make the clip and still of every used recording that has none (or all, with `force`), and write the
    manifest: the home tape's edge clips, or with `data` those of another matrix."""
    from concurrent.futures import ThreadPoolExecutor

    root = Path(root)
    matrix = tape.Matrix.load(root, data)
    if kind_of(matrix) == "whole":
        return _make_whole(root, matrix, only, force, jobs, WHOLE_CRF if crf is None else crf, say)
    crf = CRF if crf is None else crf
    media = root / MEDIA
    work = media / "work"
    planned = plan(matrix, work, say)
    height = band_height(matrix)
    manifest_path = root / tape.DATA / "media.json"
    before = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    planned.update(band=height, crf=crf, width=WIDTH, height=LINES + height, columns=COLUMNS, wide=WIDE, slow=SLOW)
    bands = {row.id: band(matrix, row, height) for row in matrix.used}
    for row in matrix.used:                                         # what each clip should be, asked for or not
        planned["clips"][row.id].update(label=matrix.label(row), band=band_mark(bands[row.id]))

    def one(row: tape.Row) -> str:
        video, still_png = media / "edge" / f"{row.id}.mp4", media / "edge" / f"{row.id}.png"
        was = (before.get("clips") or {}).get(row.id, {})
        wanted = _wanted(planned, row.id)
        fresh = not force and video.exists() and still_png.exists() and was.get("made") == wanted
        if not fresh:
            band_png = work / "band" / f"{row.id}.png"
            band_png.parent.mkdir(parents=True, exist_ok=True)
            bands[row.id].save(band_png)
            render(source_of(matrix, row), band_png, planned["clips"][row.id]["start"], planned["frames"],
                   video, still_png, planned["still"], crf)
        planned["clips"][row.id].update(
            made=wanted, bytes=video.stat().st_size, still_bytes=still_png.stat().st_size,
            sha256=hashlib.sha256(video.read_bytes()).hexdigest()[:16])
        return f"  {'kept' if fresh else 'made'} {row.id} ({video.stat().st_size / 1e6:.2f} MB)"

    rows = [row for row in matrix.used if not only or row.id in only]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for line in pool.map(one, rows):
            say(line)
    for row in matrix.used:                    # a clip not asked for keeps what was recorded of it, `made` included
        if "bytes" not in planned["clips"][row.id]:
            planned["clips"][row.id].update({k: v for k, v in (before.get("clips") or {}).get(row.id, {}).items()
                                             if k in ("made", "bytes", "still_bytes", "sha256")})
    manifest_path.write_text(json.dumps(planned, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    behind = stale(planned, [row.id for row in matrix.used])
    if behind:
        say(f"  {len(behind)} of the clips that were not asked for were made with another cut or band "
            f"and are still to be made: run again without --only")
    return planned


def _make_whole(root: Path, matrix: tape.Matrix, only: list[str] | None, force: bool, jobs: int, crf: int,
                say) -> dict:
    """Clips of the whole picture: for each used recording a video at the recordings' own speed, a still
    of each of the matrix's moments, and the part of each still that the moment's crop names."""
    from concurrent.futures import ThreadPoolExecutor

    media = root / media_of(matrix)
    work = root / MEDIA / "work" / matrix.data.name
    planned = plan(matrix, work, say)
    manifest_path = root / matrix.data / "media.json"
    before = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    width, height = size_of(source_of(matrix, matrix.row(planned["reference"])))
    planned.update(kind="whole", crf=crf, width=width, height=height)
    rate = rate_of(matrix)

    def files(row: tape.Row) -> list[tuple[int, Path, Path, list[int]]]:
        return [(m["picture"], media / f"{row.id}.{m['id']}.png", media / f"{row.id}.{m['id']}.crop.png", m["crop"])
                for m in planned["moments"]]

    def one(row: tape.Row) -> str:
        video, stills = media / f"{row.id}.mp4", files(row)
        was = (before.get("clips") or {}).get(row.id, {})
        wanted = _wanted(planned, row.id)
        there = video.exists() and all(png.exists() and crop.exists() for _, png, crop, _ in stills)
        fresh = not force and there and was.get("made") == wanted
        if not fresh:
            render_whole(source_of(matrix, row), planned["clips"][row.id]["start"], planned["frames"], rate,
                         video, stills, crf)
        planned["clips"][row.id].update(
            made=wanted, bytes=video.stat().st_size,
            stills={m["id"]: png.stat().st_size for m, (_, png, _, _) in zip(planned["moments"], stills)},
            sha256=hashlib.sha256(video.read_bytes()).hexdigest()[:16])
        return f"  {'kept' if fresh else 'made'} {row.id} ({video.stat().st_size / 1e6:.2f} MB)"

    rows = [row for row in matrix.used if not only or row.id in only]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for line in pool.map(one, rows):
            say(line)
    for row in matrix.used:                    # a clip not asked for keeps what was recorded of it, `made` included
        if "bytes" not in planned["clips"][row.id]:
            planned["clips"][row.id].update({k: v for k, v in (before.get("clips") or {}).get(row.id, {}).items()
                                             if k in ("made", "bytes", "stills", "sha256")})
    manifest_path.write_text(json.dumps(planned, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    behind = stale(planned, [row.id for row in matrix.used])
    if behind:
        say(f"  {len(behind)} of the clips that were not asked for were made with another cut or other moments "
            f"and are still to be made: run again without --only")
    return planned


def _wanted(manifest: dict, key: str) -> dict:
    """What the clip of one recording has to have been made with to be the one the manifest describes."""
    clip = manifest["clips"][key]
    if manifest.get("kind") == "whole":
        return {"start": clip["start"], "frames": manifest["frames"], "crf": manifest["crf"],
                "moments": [[m["id"], m["picture"], m["crop"]] for m in manifest["moments"]]}
    return {"start": clip["start"], "frames": manifest["frames"], "still": manifest["still"],
            "crf": manifest["crf"], "band": clip.get("band")}


def stale(manifest: dict, used: list[str]) -> list[str]:
    """The recordings among `used` whose clip is missing or was made with another cut, quality or band."""
    clips = manifest.get("clips") or {}
    return [key for key in used
            if "bytes" not in clips.get(key, {}) or clips[key].get("made") != _wanted(manifest, key)]


def sheet(root: Path, key: str, every: int = 6, say=print) -> Path:
    """Draw one recording's left columns through the whole scene, a strip every few pictures with its second
    above it, and a mark under each strip that is in the stretch the clips show. It is for looking at what
    is in view, and when, before `shown` is set in the matrix. The picture stays on the share."""
    from PIL import ImageFont

    root = Path(root)
    matrix = tape.Matrix.load(root)
    manifest = json.loads((root / tape.DATA / "media.json").read_text(encoding="utf-8"))
    row = matrix.row(key)
    offset_ = manifest["clips"][key]["start"] - manifest["first"]       # picture n of the scene is this clip's n + offset
    whole = round(float(matrix.scene["seconds"]) * float(RATE))
    since, until = shown(matrix)
    wanted = [n for n in range(0, whole, every) if n + offset_ >= 0]
    pick = "+".join(f"eq(n\\,{n + offset_})" for n in wanted)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(source_of(matrix, row)), "-vf", f"select='{pick}',crop={COLUMNS}:{LINES}:0:0",
         "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, LINES, COLUMNS, 3)
    wanted = wanted[:len(frames)]
    font = ImageFont.truetype(FONT, 13)
    per_row, cell_w, cell_h = 28, COLUMNS + 4, LINES + 28
    rows = -(-len(wanted) // per_row)
    out = Image.new("RGB", (per_row * cell_w, rows * cell_h), (60, 60, 60))
    draw = ImageDraw.Draw(out)
    for i, (n, frame) in enumerate(zip(wanted, frames)):
        x, y = (i % per_row) * cell_w, (i // per_row) * cell_h
        out.paste(Image.fromarray(frame), (x, y + 18))
        draw.text((x + 2, y), f"{n / float(RATE):.2f}", fill=(255, 255, 255), font=font)
        if since <= n < until:
            draw.rectangle([x, y + 18 + LINES + 2, x + COLUMNS - 1, y + 18 + LINES + 7], fill=(255, 255, 255))
    target = root / MEDIA / "work" / "sheet" / f"{key}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    out.save(target)
    say(f"{key}: {len(wanted)} strips, one every {every} pictures; a white bar marks those in the shown stretch "
        f"({since / float(RATE):.2f} to {until / float(RATE):.2f} s)")
    return target


def scan(root: Path, data: Path = tape.DATA) -> list[str]:
    """The files in the recordings' folder that the matrix has no row for, each as the row to add."""
    matrix = tape.Matrix.load(Path(root), data)
    if matrix.scene.get("names") == "marked":
        suffix, out = str(matrix.scene["suffix"]), []
        for name, folder in matrix.scene["folders"].items():
            known = {row.file for row in matrix.rows if row.folder == name}
            for path in sorted(Path(folder).glob("*" + suffix)):
                file = path.name[:-len(suffix)]
                if file in known:
                    continue
                try:
                    tape.parse_marked(file, matrix.scene)
                    out.append(f'  - {{use: yes, in: {name}, file: "{file}"}}')
                except tape.NameError_ as problem:
                    out.append(f'  # cannot be read ({problem}): in {name}, "{file}"')
        return out
    folder = Path(matrix.scene["folder"])
    known = {row.file + tape.SUFFIX for row in matrix.rows if row.file}
    by_pattern = {p.name for row in matrix.rows if row.pattern for p in folder.glob(row.pattern)}
    out = []
    for path in sorted(folder.glob("*" + tape.SUFFIX)):
        if path.name in known or path.name in by_pattern:
            continue
        try:
            tape.parse_name(path.name)
            out.append(f'  - {{use: yes, file: "{path.name[:-len(tape.SUFFIX)]}"}}')
        except tape.NameError_ as problem:
            out.append(f'  # cannot be read ({problem}): "{path.name[:-len(tape.SUFFIX)]}"')
    return out
