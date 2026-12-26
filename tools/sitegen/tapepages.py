"""The comparisons on real tapes: what their pages are given by the build.

    {{tape-compare}}             two recordings side by side, each chosen from every recording that is used
    {{tape-stills}}              the freeze frame of every recording, the same picture in each
    {{tape-stills sign}}         on a page of whole pictures: one moment's freeze frames, the same part of each
    {{tape-moment sign}}         the whole picture at that moment, with that part marked
    {{tape-strip}}               a drawing of what an edge clip is cut from
    {{tape-recordings}}          a table of the recordings that are used and how each was made
    {{tape-left-out}}            the recordings that are switched off, and why
    {{tape-open}}                what the recordings' owner has not confirmed
    {{tape-count used}}          a count: used, all, left-out, decks, clipping (add `words` for "three")
    {{tape-fact columns}}        a fact of the clips, from what the media tool recorded
    {{tape-clipping 10-25}}      the clipping figures of one stretch of the scene
    {{tape-clipping vcrs}}       on a tape with a report for each set of its recordings: that set's figures
    {{tape-levels vcrs}}         a chart of where the picture of each recording of a set sits between black and white
    {{tape-levels ds555}}        on the home tape: one deck's recordings, with what is stuck at each end beside the bar
    {{tape-span vcrs bright tbc=off}}   the lowest and highest of one figure over some recordings of a set (or a deck)
    {{tape-span of=ID,ID below}} the same over the recordings named, or one recording's figure
    {{tape-pairs ds555 ag1980}}  the paths recorded with a deck's own corrector off and on, side by side
    {{tape-change ds555 middle fall}}   how far a level moved over those pairs; `fall` or `rise` says it did in every one
    {{tape-takes middle}}        the most by which two takes of one path differ in a level

Which recordings are used is the matrix's business (`tape.Matrix`,
`site/data/tape_clip04/recordings.yml`); the clips are `tape_media.py`'s. No
count or figure on a page is typed: each is looked up here.

There is a comparison for each tape, and for each set of a tape's recordings
where its matrix has sets (`Tapes`). A page is given the comparison whose
matrix names it (`pages`); any other page is given the home tape's.
"""

from __future__ import annotations

import csv
import json
from fractions import Fraction
from html import escape
from pathlib import Path

from . import tape, tape_media
from .evaldata import in_words
from .render import Context, RenderError, Shortcode

WHERE = "media/tape"               # where the clips and stills go in the built site
WHOLE = "media/tape-whole"         # and those of whole pictures
# Where the settings that the recordings' names give are explained: the page, and its section.
SETTINGS_ON, SETTINGS_AT = "tape-edge", "#settings-named-in-the-recordings"
SPEEDS = [("0.5", "an eighth of real speed"), ("1", "a quarter of real speed"), ("2", "half of real speed"),
          ("4", "real speed")]
WHOLE_SPEEDS = [("0.25", "a quarter of real speed"), ("0.5", "half of real speed"), ("1", "real speed")]
# The ways two whole pictures are looked at: beside each other, as one picture that changes from one
# recording to the other at a line, or one in the place of the other.
VIEWS = [("side", "Side by side"), ("wipe", "One picture, split"), ("flip", "One at a time")]
LEVELS_TOP = 120                   # the right end of the chart of levels, in percent of the range the reports count in
# The two ends of that chart. The home tape's recordings hold codes well below black, the commercial tape's do not.
LEVELS_SPAN = {"whole": (0, LEVELS_TOP), "edge": (-10, 110)}
# What {{tape-span}} can give the range of: where the figure is kept, and how many decimal places it is shown to.
# `dark` and `bright` leave out the last hundredth of the picture at each end, `low` and `high` the last twentieth.
MEASURES = {"dark": ("levels", 0), "middle": ("levels", 0), "bright": ("levels", 0), "low": ("levels", 0),
            "high": ("levels", 0), "above": ("", 1), "below": ("", 2),
            "lowest": ("", 0), "highest": ("", 0), "black": ("share", 2), "white": ("share", 2)}


def clipping_from_reports(folder: Path, matrix: tape.Matrix) -> dict:
    """The clipping figures of the owner's reports on the raw captures, with nothing else of the reports.

    A report names a capture by its file; here it is named by the recording in the matrix that was made
    from that capture, so no file name or folder leaves the reports."""
    spec = matrix.raw["clipping"]
    windows = []
    for window in spec["windows"]:
        report = json.loads((Path(folder) / window["report"] / "bakeoff.json").read_text(encoding="utf-8"))
        clips = []
        for clip in report["clips"]:
            name = Path(clip["file"]).name
            if not (name.startswith(spec["file_prefix"]) and name.endswith(spec["file_suffix"])):
                raise tape.MatrixError(f"{window['report']}: {name!r} is not named as the raw captures are")
            middle = name[len(spec["file_prefix"]):-len(spec["file_suffix"])]
            row = matrix.row(tape.parse_name(f"hstab {spec['deck']} {middle} {spec['take']}").id)
            clips.append({"recording": row.id, "black": round(clip["floor_wall_pxf"], 2),
                          "white": round(clip["ceiling_wall_pxf"], 2), "chroma": round(clip["chroma_clip_pxf"], 2),
                          # what the report says of the processor's settings, with the report's own label for
                          # the device taken out: the matrix names it
                          "settings": ("its settings are not recorded" if "not recorded" in str(clip.get("settings"))
                                       else str(clip.get("settings") or ""))})
        windows.append({"id": window["id"], "seconds": window["seconds"], "clips": clips,
                        "made": report.get("created", "")[:10]})
    return {"windows": windows, "samples": spec["samples"], "codes": spec["codes"], "area": spec["area"]}


def clipping_kept(copied: dict) -> dict:
    """The figures of the reports on the raw captures of the later round, as they were copied earlier, for
    when the reports themselves are not there any more. The owner's one table is not among them."""
    if not copied.get("windows"):
        raise tape.MatrixError("the reports named in the matrix are not there, and there is nothing to keep: no figures were copied before")
    return {key: value for key, value in copied.items() if key != "captures"}


def clipping_from_originals(matrix: tape.Matrix) -> dict:
    """The clipping and the levels in the owner's reports on a tape's captures as they were made, with
    nothing else of the reports: one report for each set of the tape's recordings.

    A report names a capture by its file. Here it is named by the recording in the matrix that was made
    from it, so no file name or folder leaves the reports. A share of the picture can be compared between
    recordings only if each was counted over as many frames of the same area, so reports that differ in
    either are refused."""
    spec = matrix.raw["clipping"]
    low, high = int(spec["range"]["black"]), int(spec["range"]["white"])
    same = spec.get("same") or {}
    sets, counted, made = {}, set(), ""
    for name, folder in spec["reports"].items():
        report = json.loads((Path(str(matrix.scene["folders"][name])) / folder / "bakeoff.json").read_text(encoding="utf-8"))
        rows, columns = report["measured_area"]["rows"], report["measured_area"]["columns"]
        samples = (rows[1] - rows[0]) * (columns[1] - columns[0])
        found = {}
        for clip in report["clips"]:
            stem = Path(clip["file"]).stem
            row = next((row for row in matrix.rows if row.file == stem and row.folder == name), None)
            if row is None:
                raise tape.MatrixError(f"{folder}: the matrix has no recording in the set {name!r} for the capture {stem!r}")
            frames, luma, said = int(clip["histograms"]["frames"]), clip["histograms"]["Y"], clip["clipping"]
            if sum(luma) != samples * frames:
                raise tape.MatrixError(f"{folder}: {stem!r} was not counted over the area the report gives")
            if f"below_{low}_pct" not in said or f"above_{high}_pct" not in said:
                raise tape.MatrixError(f"{folder}: the report does not count what lies outside codes {low} to {high}")
            start, end = clip["window_s"]
            counted.add((frames, round(end - start, 1), (rows[0], rows[1] - 1), (columns[0], columns[1] - 1), samples))
            pile = lambda side: said[side] and {"code": int(said[side]["code"]), "samples": round(said[side]["px_per_frame"], 2),
                                                "share": round(said[side]["pct"], 4)}
            found[same.get(row.id, row.id)] = {
                "black": pile("black"), "white": pile("white"),
                "lowest": int(said["lowest_code"]), "highest": int(said["highest_code"]),
                "below": round(said[f"below_{low}_pct"], 4), "above": round(said[f"above_{high}_pct"], 4),
                "chroma": round(said["chroma_px_per_frame"], 2),
                "levels": {word: round(clip["levels"][key], 2) for word, key in (("dark", "p1"), ("middle", "p50"), ("bright", "p99"))}}
        if len({frames for frames, *_ in counted}) > 1:
            raise tape.MatrixError(f"{folder}: the captures were not all counted over the same number of frames")
        if len(counted) > 1:
            raise tape.MatrixError(f"{folder}: the captures were not all counted over the same area and stretch")
        shown = [row.id for row in matrix.view(name).used]
        without = [key for key in shown if key not in found]
        if without:
            raise tape.MatrixError(f"{folder}: no figures for {', '.join(without)}")
        sets[name] = [{"recording": key, **found[key]} for key in shown]
        made = max(made, str(report.get("created", ""))[:10])
    frames, seconds, rows, columns, samples = counted.pop()
    return {"made": made, "frames": frames, "seconds": seconds, "area": {"rows": list(rows), "columns": list(columns)},
            "samples": samples, "range": {"black": low, "white": high}, "sets": sets}


def clipping_from_table(matrix: tape.Matrix, table: Path | None = None) -> dict:
    """The clipping and the levels in the owner's one table of a tape's captures as they were made (the home
    tape's, 2026-12-25), with nothing else of the table.

    The table has a row for each recording's file, and says for itself what deck and connection the capture
    was made with and how much of the scene it holds. A row that says something else than the matrix does is
    refused: one of the two is wrong. Kept are the recordings that are shown (`clips`), and further takes of
    their paths (`repeats`), which say how far two takes of one path differ. Two files prepared from one
    capture are one playback, not two takes."""
    spec = matrix.raw["clipping"]["captures"]
    low, high = int(spec["range"]["black"]), int(spec["range"]["white"])
    into = {"SDI": "sdi", "component": "component", "S-Video": "S-Video"}
    behind = spec.get("table_behind") or {}              # recordings the table is known to be wrong on, and what it says
    percent = lambda code: round((int(code) - low) / (high - low) * 100, 2)
    with Path(table or spec["table"]).open(newline="", encoding="utf-8") as lines:
        found = {line["eval_file"].removesuffix(tape.SUFFIX): line for line in csv.DictReader(lines)}
    by_file = {row.file: row for row in matrix.rows if row.file}
    unknown = [name for name in found if name not in by_file]
    if unknown:
        raise tape.MatrixError(f"the matrix has no recording for {unknown[0]!r}")

    def figures(row: tape.Row, line: dict) -> dict:
        said = [("deck", line["deck"], matrix.decks[row.deck]["model"]), ("deck's TBC", line["deck_tbc"], row.deck_tbc),
                ("connection to the capture card", into.get(line["into_capture_card"]),
                 behind.get(row.id) or {"direct": "S-Video", "svideo": "S-Video"}.get(reach_word(row), reach_word(row))),
                ("whole scene", line["full_scene"], "yes"),
                ("number of frames", line["frames_measured"], str(spec["frames"]))]
        for what, theirs, ours in said:
            if row.id in behind and what.startswith("connection") and theirs != ours:
                raise tape.MatrixError(f"{row.file!r}: the table no longer has {ours!r} for the {what} but {theirs!r}. "
                                       "If that is right, take the recording out of `table_behind` in the matrix")
            if theirs != ours:
                raise tape.MatrixError(f"{row.file!r}: the table has {theirs!r} for the {what}, and not {ours!r}")
        pile = lambda end: ({"code": int(line[f"stuck_at_{end}_code"]), "share": float(line[f"stuck_at_{end}_pct"])}
                            if line[f"stuck_at_{end}_code"] else None)
        return {"black": pile("black"), "white": pile("white"),
                "lowest": int(line["lowest_code"]), "highest": int(line["highest_code"]),
                "below": float(line["below_video_black_pct"]), "above": float(line["above_video_white_pct"]),
                # the noise reduction of the deck, where the capture's own name says how it was set
                "nr": line["deck_noise_reduction"] if line["deck_noise_reduction"] in ("on", "off") else "",
                "levels": {word: percent(line[key]) for word, key in (
                    ("dark", "p1_code"), ("low", "p5_code"), ("middle", "median_code"), ("high", "p95_code"), ("bright", "p99_code"))}}

    clips = [{"recording": row.id, **figures(row, found[row.file])} for row in matrix.used if row.file in found]
    same = lambda a, b: (a.deck, a.deck_tbc, a.deck_nr, a.path) == (b.deck, b.deck_tbc, b.deck_nr, b.path)
    repeats, seen = [], {found[row.file]["original_capture"] for row in matrix.used if row.file in found}
    for row in matrix.rows:
        shown = next((other for other in matrix.used if other.file in found and row.file and same(row, other)), None)
        if row.use or shown is None or row.file not in found or found[row.file]["full_scene"] != "yes":
            continue
        if found[row.file]["original_capture"] not in seen:
            seen.add(found[row.file]["original_capture"])
            repeats.append({"recording": shown.id, "take": row.take, **figures(row, found[row.file])})
    (top, bottom), (left, right) = spec["area"]["rows"], spec["area"]["columns"]
    return {"made": str(spec["made"]), "frames": int(spec["frames"]), "seconds": float(spec["seconds"]),
            "area": {"rows": [top, bottom], "columns": [left, right]},
            "samples": (bottom - top + 1) * (right - left + 1), "range": {"black": low, "white": high},
            "clips": clips, "repeats": repeats}


def share_words(pile: dict | None) -> str:
    """A pile's share of the picture, as a table has it: '2.56%', 'under 0.01%' or 'none'."""
    if not pile:
        return "none"
    return "under 0.01%" if pile["share"] < 0.005 else f'{rounded(pile["share"], 2)}%'


def rounded(value: float, places: int) -> str:
    """A figure to so many decimal places, a half rounded up as the owner's reports have it: 3.815 is 3.82,
    although the number Python keeps for it is a hair less."""
    return f"{value + (1e-9 if value > 0 else 0):.{places}f}"


def lost(clip: dict) -> float:
    """The share of a recording's picture that is stuck at either end of its range."""
    return sum(clip[end]["share"] for end in ("black", "white") if clip[end])


def reach_word(row: tape.Row) -> str:
    """How a recording reached the capture card, in one word: `sdi`, `component` or `svideo` after a processor,
    and `direct` where the deck was plugged into the card."""
    links = [step.key for step in row.whole if step.kind == "link"]
    return links[-1] if links else "direct"


def steps_of_reach(row: tape.Row) -> list[tape.Step]:
    """The steps the owner's rule adds to a path whose name does not say how the card was reached."""
    return tape.steps_of(row.reach)


class TapePages:
    def __init__(self, matrix: tape.Matrix, made: dict, clipping: dict, edge: Path, pages: list[str] | None = None):
        self.matrix, self.made, self.clipping, self.edge = matrix, made, clipping, edge
        self.kind = tape_media.kind_of(matrix)             # "edge", or "whole" pictures
        self.where = WHERE if self.kind == "edge" else WHOLE
        self.pages = list(pages or [])                     # the pages this comparison is on ([]: any other page)
        self.settings_on = self.pages[0] if self.pages else SETTINGS_ON
        self.media: list[tuple[Path, str]] = []            # (file, where it goes in the site), for the build to copy

    @classmethod
    def load(cls, root: Path) -> "TapePages":
        root = Path(root)
        data = root / tape.DATA

        def read(name: str) -> dict:
            path = data / name
            return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

        return cls(tape.Matrix.load(root), read("media.json"), read("clipping.json"), root / tape_media.MEDIA / "edge")

    # ---- what is open ---------------------------------------------------------------------

    def missing(self) -> list[str]:
        """Recordings that are used and have no clip, or one that is behind: made with another cut than the
        rest (the media tool was run for some recordings only), or with a band of other words than the
        matrix now has. The media tool has to be run."""
        clips = self.made.get("clips") or {}
        used = [row.id for row in self.matrix.used]
        behind = set(tape_media.stale(self.made, used)) if self.made else set(used)
        if self.kind == "edge":                            # an edge clip has its recording's name drawn into it
            behind |= {row.id for row in self.matrix.used if clips.get(row.id, {}).get("label") != self.matrix.label(row)}
        return [key for key in used if key in behind]

    def open_items(self) -> list[str]:
        return self.matrix.open_items()

    # ---- helpers ----------------------------------------------------------------------------

    def _need(self, ctx: Context) -> None:
        missing = self.missing()
        if missing:
            name = self.matrix.data.name.removeprefix("tape_")
            tool = "tools/tape_media.py" + ("" if self.matrix.data == tape.DATA else f" --tape {name}")
            raise RenderError(f"{ctx.page.id}: the clip of {', '.join(missing[:4])}"
                              f"{' and others' if len(missing) > 4 else ''} is missing or was made with another "
                              f"cut or label than the matrix now gives; run {tool}")

    def _file(self, name: str, ctx: Context) -> str:
        """One file of the comparison: it is handed to the build to copy, and the page's link to it is given."""
        where = f"{self.where}/{name}"
        self.media.append((self.edge / name, where))
        return ctx.link_to(where)

    def _files(self, row: tape.Row, ctx: Context) -> tuple[str, str]:
        """Where a recording's clip and still are in the site, as this page links to them. Of a whole
        picture the still is that of the first moment, which the comparison opens on."""
        still = f"{row.id}.png" if self.kind == "edge" else f"{row.id}.{self.moments()[0]['id']}.png"
        return self._file(f"{row.id}.mp4", ctx), self._file(still, ctx)

    def moments(self) -> list[dict]:
        """The pictures kept as freeze frames: what the matrix says of each, and which picture of the clips it is."""
        made = {m["id"]: m for m in self.made.get("moments") or []}
        return [{**moment, **made.get(str(moment["id"]), {})} for moment in self.matrix.scene.get("moments") or []]

    def _moment(self, args: list[str], ctx: Context, code: str) -> dict:
        found = next((m for m in self.moments() if args and m["id"] == args[0]), None)
        if found is None:
            raise RenderError(f"{ctx.page.id}: {{{{{code}}}}} needs one of the moments "
                              f"{', '.join(m['id'] for m in self.moments()) or '(this comparison has none)'}")
        return found

    def _group(self, row: tape.Row) -> str:
        """What a recording is listed under: its deck and settings; or its deck alone, where the settings
        are what the recordings of a deck differ in; or the deck and its corrector, where the processor is."""
        how = self.matrix.scene.get("option")
        if how == "settings":
            return self.matrix.deck_name(row.deck)
        if how == "processor":
            return self.matrix.deck_name(row.deck) + (f", TBC {row.deck_tbc}" if row.deck_tbc else "")
        return self.matrix.deck_label(row)

    def groups(self) -> list[tuple[str, list[tape.Row]]]:
        """The recordings that are used, under their deck and its settings, in the matrix's order."""
        found: dict[str, list[tape.Row]] = {}
        for row in self.matrix.used:
            found.setdefault(self._group(row), []).append(row)
        return list(found.items())

    def ordered(self) -> list[tape.Row]:
        """The recordings that are used, in the order a reader meets them: deck by deck."""
        return [row for _, rows in self.groups() for row in rows]

    def _option(self, row: tape.Row) -> str:
        how = self.matrix.scene.get("option")
        if how == "settings":                              # the deck's settings: the path is the same for all
            return ", ".join(self.matrix.deck_settings(row)) or "no setting is recorded"
        if how == "processor":                             # the processor, without the capture card all end at
            steps = row.steps[:-1] if row.steps and row.steps[-1].key == "card" else row.steps
            return tape.ARROW.join(self.matrix.step_label(step) for step in steps) or "No processor"
        return self.matrix.shown_label(row) + self._take(row)

    def _take(self, row: tape.Row) -> str:
        return f" (take {row.take.split('.')[1]})" if "." in row.take and self._takes(row) > 1 else ""

    def _words(self, row: tape.Row) -> str:
        """A recording in words, for a picture's description."""
        return self._group(row) + self._join() + self._option(row)

    def _join(self) -> str:
        return {"settings": ", ", "processor": "; "}.get(self.matrix.scene.get("option"), ", then ")

    # ---- a box of settings on a recording's name ----------------------------------------------

    def tip(self, row: tape.Row, ctx: Context) -> tuple[str, str]:
        """The box a recording's name opens: its key, and the deck, each device and each setting in the
        signal's order, with what the owner says of a setting or a device where the words alone do not tell."""
        matrix = self.matrix
        said = lambda words: f'<p class="tip-set">{escape(words.partition(": ")[0], quote=False)}' + (
            f': <b>{escape(words.partition(": ")[2], quote=False)}</b></p>' if ": " in words else "</p>")
        out = [f'<p class="tip-head">{escape(matrix.deck_name(row.deck), quote=False)}</p>']
        deck = [f"{name}: {matrix.values.get(value, value)}" for name, value in
                (("TBC", row.deck_tbc), ("Noise reduction", row.deck_nr)) if value]
        deck += [matrix.deck_setting(row.deck, name, value) for name, value in row.deck_more.items()]
        out += [said(words) for words in deck] or ['<p class="tip-none">No settings are recorded in the file name.</p>']
        out += [f'<p class="tip-note">The file name also has "{escape(mark, quote=False)}"'
                + (f': {escape(matrix.mark_says(mark), quote=False)}' if matrix.mark_says(mark) else
                   ", which the owner has not explained.") + "</p>" for mark in row.marks]
        notes: list[str] = [matrix.deck_note(row.deck)] if matrix.deck_note(row.deck) else []
        if row.note:                                     # where the owner has put a file name right
            notes.append(row.note)
        steps = row.whole
        for i, step in enumerate(steps):
            if step.kind == "link":
                continue
            before = matrix.step_label(steps[i - 1]) if i and steps[i - 1].kind == "link" else ("S-Video" if i == 0 else "")
            if step.key == "card" and not i:
                before = "S-Video"                       # the deck was plugged into the capture card
            if before:
                out.append(f'<p class="tip-in">{escape(before, quote=False)} to</p>')
            out.append(f'<p class="tip-head">{escape(matrix.device_name(step.key), quote=False)}</p>')
            out += [said(matrix.setting(step.key, name, value)) for name, value in step.settings.items()]
            unsaid = matrix.unsaid(step)
            if unsaid:                                   # the owner's rule for what a name leaves out
                out += [said(words) for words in unsaid]
                names = " and ".join(words.partition(": ")[0] for words in unsaid)
                notes.append(f"{matrix.device_name(step.key)}: {names} {'is' if len(unsaid) == 1 else 'are'} not in the "
                             f"file name. The owner says how the unit was set where a name does not.")
            for name in step.settings:
                if matrix.says(name):
                    notes.append(f"{matrix.setting(step.key, name, '')}: {matrix.says(name)}")
            if matrix.device_note(step.key):
                notes.append(f"{matrix.device_name(step.key)}: {matrix.device_note(step.key)}")
        if not steps:
            out.append(f'<p class="tip-none">{escape(matrix.path_label(row), quote=False)}</p>')
        if any(step.kind == "link" for step in steps_of_reach(row)):
            last = row.steps[-1].key
            notes.append("The file name does not say how the signal reached the capture card. "
                         + (f"By the owner's account it was by the {matrix.device_name(last)}'s component output, "
                            f"into the card's component inputs." if last in tape.COMPONENT_OUT else
                            "By the owner's rule it was by SDI, wherever a name does not say."))
        out += [f'<p class="tip-note">{escape(note, quote=False)}</p>' for note in dict.fromkeys(notes)]
        about = ctx.site.pages.get(self.settings_on) if ctx.site is not None else None
        if about is not None and about.status == "published":
            href = SETTINGS_AT if about.id == ctx.page.id else ctx.link_to(about.url) + SETTINGS_AT
            out.append(f'<p class="tip-more"><a href="{escape(href)}">What these settings are</a></p>')
        return f"rec-{row.id}", "".join(out)

    def _named(self, row: tape.Row, ctx: Context, focus: bool = False, also: str = "", words: str = "") -> str:
        """A recording's path as the pages write it (or other `words` for it), carrying its box of settings."""
        key, html = self.tip(row, ctx)
        ctx.tips[key] = html
        stop = ' tabindex="0"' if focus else ""
        return (f'<span class="dev{also}" data-tip="{key}" aria-describedby="tip-{key}"{stop}>'
                f'{escape(words or self._option(row))}</span>')

    def _takes(self, row: tape.Row) -> int:
        return sum(1 for other in self.matrix.used
                   if (other.deck, other.deck_tbc, other.deck_nr, other.path) == (row.deck, row.deck_tbc, row.deck_nr, row.path))

    # ---- the viewer -------------------------------------------------------------------------

    def _compare(self, args: list[str], ctx: Context) -> str:
        self._need(ctx)
        made, scene = self.made, self.matrix.scene
        width, height = made["width"], made["height"]
        whole = self.kind == "whole"
        what = "The whole picture" if whole else "The left edge of the picture, widened and slowed"
        clips = []
        for row in self.ordered():
            video, still = self._files(row, ctx)
            self._named(row, ctx)                          # any recording may be put on either side: every box is on the page
            stills = ([[m["button"], self._file(f"{row.id}.{m['id']}.png", ctx)] for m in self.moments()] if whole
                      else [["Freeze frame", still]])
            clips.append({"id": row.id, "deck": self._group(row), "path": self._option(row), "video": video,
                          "still": still, "stills": stills, "mb": round(made["clips"][row.id]["bytes"] / 1e6, 1)})
        by_id = {clip["id"]: clip for clip in clips}
        for side in ("left", "right"):
            if scene.get(side) not in by_id:
                raise RenderError(f"{ctx.page.id}: the viewer opens on {scene.get(side)!r} ({side}), which is not a "
                                  f"recording that is used; change `{side}` under `scene` in recordings.yml")

        def select(side: str) -> str:
            out = [f'<select id="compare-{side}" data-side="{side}">']
            for deck, rows in self.groups():
                out.append(f'<optgroup label="{escape(deck, quote=True)}">')
                for row in rows:
                    chosen = " selected" if row.id == scene[side] else ""
                    out.append(f'<option value="{row.id}"{chosen}>{escape(self._option(row))}</option>')
                out.append("</optgroup>")
            return "".join(out) + "</select>"

        def chooser(side: str) -> str:
            word = side.capitalize()
            deck = by_id[scene[side]]["deck"]          # a list shows the path it is on; its deck is said beside it
            return (f'<div class="compare-side" data-side="{side}"><label for="compare-{side}">{word}'
                    f'<span class="compare-now">: {escape(deck)}</span></label>'
                    f'{select(side)}<span class="compare-step">'
                    f'<button type="button" data-step="-1" data-side="{side}" aria-label="{word}: the recording before">'
                    f'Before</button>'
                    f'<button type="button" data-step="1" data-side="{side}" aria-label="{word}: the next recording">'
                    f'Next</button></span></div>')

        def links(clip: dict) -> str:
            return ", ".join(f'<a href="{escape(href)}">{escape(word)}</a>' for word, href in clip["stills"])

        def panel(side: str) -> str:
            clip = by_id[scene[side]]
            words = f"{what}: {clip['deck']}{self._join()}{clip['path']}"
            file = (f'Clip of {clip["mb"]} MB. Whole pictures: {links(clip)}' if whole
                    else f'{links(clip)}, clip of {clip["mb"]} MB')
            return (f'<div class="compare-panel" data-side="{side}">'
                    f'<video controls muted playsinline preload="metadata" width="{width}" height="{height}" '
                    f'poster="{escape(clip["still"])}" aria-label="{escape(words, quote=True)}">'
                    f'<source src="{escape(clip["video"])}" type="video/mp4"></video>'
                    f'<p class="compare-about"><span class="compare-deck">{escape(clip["deck"])}</span> '
                    f'{self._named(self.matrix.row(clip["id"]), ctx, focus=True, also=" compare-path")} '
                    f'<span class="compare-file">{file}</span></p></div>')

        speeds = "".join(f'<option value="{value}"{" selected" if value == "1" else ""}>{escape(words)}</option>'
                         for value, words in (WHOLE_SPEEDS if whole else SPEEDS))
        last = made["frames"]
        now = f'picture {made["still"] + 1} of {last}'       # the videos' posters are the freeze frames
        if whole:
            # the pictures kept as freeze frames; the three ways to look; and what the two ways that show
            # one picture need: where the split is, and which recording is in view
            to = ('<span class="compare-moments">Go to ' + "".join(
                f'<button type="button" data-moment="{m["picture"]}" aria-label="Go to the picture: '
                f'{escape(str(m["name"]), quote=True)}">{escape(str(m["button"]))}</button>' for m in self.moments())
                + '</span><label class="compare-view">View <select data-view>' + "".join(
                f'<option value="{value}"{" selected" if value == "side" else ""}>{escape(words)}</option>'
                for value, words in VIEWS) + '</select></label>'
                '<label class="compare-wipe" hidden>Split <input type="range" data-wipe min="0" max="100" step="1" '
                'value="50" aria-label="Where the picture changes from the left recording to the right one, as a '
                'share of its width"></label>'
                '<button type="button" data-flip hidden>Show the other</button>')
        else:
            to = '<button type="button" data-still>Freeze frame</button>'
        bar = ('<div class="compare-bar" hidden>'
               '<button type="button" class="compare-play" data-play aria-pressed="false">Play</button>'
               '<button type="button" data-frame="-1" aria-label="Back one picture">&#x2039; Picture</button>'
               '<button type="button" data-frame="1" aria-label="On one picture">Picture &#x203A;</button>'
               f'<input type="range" class="compare-scrub" min="1" max="{last}" step="1" value="{made["still"] + 1}" '
               f'aria-label="Which picture of the scene is shown" aria-valuetext="{now}">'
               f'<span class="compare-at">{now}</span>'
               f'<label class="compare-speed">Speed <select data-speed>{speeds}</select></label>'
               f'{to}'
               '<button type="button" data-full>Full screen</button></div>')
        data = {"kind": self.kind, "what": what + ": ", "join": self._join(), "fps": float(Fraction(made["rate"])),
                "frames": made["frames"], "still": made["still"], "clips": clips}
        keys = "The two clips. Space plays and stops them; the left and right arrow keys step one picture."
        marks = ""
        if whole:
            keys += (" Where one picture is shown, the up and down arrow keys move the split, or change which "
                     "recording is in view.")
            marks = '<span class="compare-line" hidden></span><span class="compare-which" hidden></span>'
        return (f'<figure class="compare" data-compare data-kind="{self.kind}">'
                f'<div class="compare-pick">{chooser("left")}'
                '<button type="button" class="compare-swap" data-swap aria-label="Swap the two sides">Swap</button>'
                f'{chooser("right")}</div>'
                f'<div class="compare-stage" role="group" tabindex="0" aria-label="{keys}">'
                f'{panel("left")}{panel("right")}{marks}</div>'
                f'{bar}'
                f'<script type="application/json" class="compare-data">{json.dumps(data, separators=(",", ":"))}</script>'
                f'<script src="{escape(ctx.link_to("assets/compare.js"))}" defer></script>'
                '</figure>')

    # ---- the freeze frames --------------------------------------------------------------------

    def _stills_of(self, args: list[str], ctx: Context) -> str:
        """One moment's freeze frames, on a page of whole pictures: the same part of the same picture of
        every recording, in the picture's own pixels, each linked to the whole picture it is cut from."""
        self._need(ctx)
        moment = self._moment(args, ctx, "tape-stills")
        _, _, width, height = moment["crop"]
        big = f"twice-{moment['id']}"
        out = [f'<div class="stills stills-crops" data-moment="{moment["id"]}">'
               f'<input type="checkbox" class="stills-big" id="{big}"><label for="{big}">Twice the size</label>']
        for group, rows in self.groups():
            out.append(f'<section class="stills-group"><p class="stills-deck">{escape(group)}</p><div class="stills-row">')
            for row in rows:
                alt = f"{moment['name']}, the same part of the same picture: {self._words(row)}"
                whole = self._file(f"{row.id}.{moment['id']}.png", ctx)
                crop = self._file(f"{row.id}.{moment['id']}.crop.png", ctx)
                to = "".join(
                    f'<button type="button" data-to="{side}" data-id="{row.id}" data-at="{moment["picture"]}" '
                    f'aria-label="Show on the {side} of the comparison: {escape(alt, quote=True)}">'
                    f'{side.capitalize()}</button>' for side in ("left", "right"))
                out.append(
                    f'<figure class="still" data-id="{row.id}">'
                    f'<a class="still-picture" href="{escape(whole)}">'
                    f'<img src="{escape(crop)}" alt="{escape(alt, quote=True)}" width="{width}" height="{height}" '
                    f'loading="lazy" decoding="async"></a>'
                    f'<figcaption>{self._named(row, ctx)}</figcaption>'
                    f'<span class="still-to">{to}</span></figure>')
            out.append("</div></section>")
        return "".join(out) + "</div>"

    def _whole_moment(self, args: list[str], ctx: Context) -> str:
        """The whole picture at one moment, from the reference recording, with the part marked that the
        moment's freeze frames show."""
        self._need(ctx)
        if self.kind != "whole":
            raise RenderError(f"{ctx.page.id}: {{{{tape-moment}}}} is for a comparison of whole pictures")
        moment = self._moment(args, ctx, "tape-moment")
        width, height = self.made["width"], self.made["height"]
        left, top, wide, high = moment["crop"]
        row = self.matrix.row(self.made["reference"])
        picture = self._file(f"{row.id}.{moment['id']}.png", ctx)
        alt = (f"{moment['name']}: the whole picture, with a box round the part that the freeze frames below show. "
               f"From the recording of the {self._words(row)}.")
        box = (f"left:{left / width * 100:.3f}%;top:{top / height * 100:.3f}%;"
               f"width:{wide / width * 100:.3f}%;height:{high / height * 100:.3f}%")
        return (f'<figure class="moment"><div class="moment-picture">'
                f'<img src="{escape(picture)}" alt="{escape(alt, quote=True)}" width="{width}" height="{height}" '
                f'loading="lazy" decoding="async"><span class="moment-crop" style="{box}"></span></div>'
                f'<figcaption>{escape(str(moment["name"]))}: {escape(str(moment["shows"]))}. The box marks the part '
                f'shown below from every recording. This whole picture is from the {escape(self._group(row))} '
                f'({self._named(row, ctx)}).</figcaption></figure>')

    def _stills(self, args: list[str], ctx: Context) -> str:
        if self.kind == "whole":
            return self._stills_of(args, ctx)
        self._need(ctx)
        width, height, band = self.made["width"], self.made["height"], self.made["band"]
        out = ['<div class="stills">']
        for deck, rows in self.groups():
            out.append(f'<section class="stills-group"><p class="stills-deck">{escape(deck)}</p><div class="stills-row">')
            for row in rows:
                _, still = self._files(row, ctx)
                path = self._option(row)
                alt = f"The left edge of the same picture: {deck}, then {path}"
                out.append(
                    f'<figure class="still" data-id="{row.id}">'
                    f'<a class="still-picture" href="{escape(still)}" style="aspect-ratio:{width}/{height - band}">'
                    f'<img src="{escape(still)}" alt="{escape(alt, quote=True)}" width="{width}" height="{height}" '
                    f'loading="lazy" decoding="async" style="margin-top:-{band / width * 100:.3f}%"></a>'
                    f'<figcaption>{self._named(row, ctx)}</figcaption>'
                    f'<span class="still-to"><button type="button" data-to="left" data-id="{row.id}" '
                    f'aria-label="Show on the left of the comparison: {escape(alt, quote=True)}">Left</button>'
                    f'<button type="button" data-to="right" data-id="{row.id}" '
                    f'aria-label="Show on the right of the comparison: {escape(alt, quote=True)}">Right</button></span>'
                    f'</figure>')
            out.append("</div></section>")
        return "".join(out) + "</div>"

    def _strip(self, args: list[str], ctx: Context) -> str:
        """A drawing: the whole picture with its left columns marked, and those columns as a clip shows them."""
        columns, wide = tape_media.COLUMNS, tape_media.WIDE
        full_w, full_h = 218, 162                      # a third of the recordings' 654 by 486
        cut = round(columns / 3)
        strip_w = round(columns * wide / 3)
        x2 = full_w + 96
        edge = " ".join(f"{x2 + 20 + dx},{y}" for y, dx in
                        zip(range(0, full_h + 1, 18), (9, 6, 2, 0, 1, 3, 2, 0, 1, 2)))
        words = (f"Left: a whole picture, with its left {columns} columns marked. Right: those columns alone, "
                 f"{in_words(wide)} times as wide, with blanking at the far left and a picture edge that is not straight.")
        return (f'<figure class="strip-drawing"><svg viewBox="-2 -22 {x2 + strip_w + 4} {full_h + 48}" role="img" '
                f'aria-label="{escape(words, quote=True)}" width="{(x2 + strip_w + 4) * 1.3:.0f}" '
                f'height="{(full_h + 48) * 1.3:.0f}">'
                f'<rect class="sd-picture" x="0" y="0" width="{full_w}" height="{full_h}"/>'
                f'<rect class="sd-cut" x="0" y="0" width="{cut}" height="{full_h}"/>'
                f'<text x="0" y="-8">the whole picture</text>'
                f'<text class="sd-in" x="{cut + 8}" y="{full_h / 2 + 4:.0f}">its left {columns} columns</text>'
                f'<path class="sd-arrow" d="M{full_w + 14},{full_h / 2:.0f} H{x2 - 16}"/>'
                f'<path class="sd-head" d="M{x2 - 16},{full_h / 2 - 5:.0f} l10,5 l-10,5 z"/>'
                f'<rect class="sd-picture" x="{x2}" y="0" width="{strip_w}" height="{full_h}"/>'
                f'<polygon class="sd-blank" points="{x2},0 {edge} {x2},{full_h}"/>'
                f'<polyline class="sd-edge" points="{edge}"/>'
                f'<text x="{x2}" y="-8">those columns, {in_words(wide)} times as wide</text>'
                f'<text x="{x2}" y="{full_h + 18}">blanking</text>'
                f'<text x="{x2 + 58}" y="{full_h + 18}">picture</text>'
                f'</svg></figure>')

    # ---- tables -------------------------------------------------------------------------------

    def _round(self, row: tape.Row) -> str:
        rounds = self.matrix.raw.get("rounds") or {}
        return str(rounds.get(row.file.split(" ", 1)[0].lower(), "")) if row.file else ""

    def _recordings_whole(self, ctx: Context) -> str:
        """The recordings of a comparison of whole pictures: what each name says of its deck, and the path."""
        heads = ["Deck", "Deck's TBC", "Deck's noise reduction", "Deck's other settings",
                 "From the deck's S-Video output to the recording"]
        body = []
        for row in self.ordered():
            more = "; ".join(self.matrix.deck_setting(row.deck, name, value) for name, value in row.deck_more.items())
            cells = [row.deck_tbc, row.deck_nr, more]
            body.append(f'<tr><th scope="row">{escape(self.matrix.deck_name(row.deck))}</th>'
                        + "".join(f"<td>{escape(cell)}</td>" for cell in cells)
                        + f"<td>{self._named(row, ctx, focus=True, words=self.matrix.path_label(row))}</td></tr>")
        return ('<div class="table-wrap"><table class="sortable recordings">\n<thead><tr>'
                + "".join(f'<th scope="col" data-sort="text">{escape(head)}</th>' for head in heads)
                + "</tr></thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody></table></div>")

    def _recordings(self, args: list[str], ctx: Context) -> str:
        if self.kind == "whole":
            return self._recordings_whole(ctx)
        body = []
        for row in self.ordered():
            cells = [self.matrix.deck_name(row.deck), row.deck_tbc, row.deck_nr, self._round(row)]
            body.append(f'<tr><th scope="row">{escape(cells[0])}</th>'
                        + "".join(f"<td>{escape(cell)}</td>" for cell in cells[1:-1])
                        + f"<td>{self._named(row, ctx, focus=True, words=self.matrix.whole_label(row) + self._take(row))}</td>"
                        + f'<td class="when">{escape(cells[-1])}</td></tr>')
        heads = ["Deck", "Deck's TBC", "Deck's noise reduction", "From the deck's S-Video output to the recording",
                 "Recorded"]
        return ('<div class="table-wrap"><table class="sortable recordings">\n<thead><tr>'
                + "".join(f'<th scope="col" data-sort="text">{escape(head)}</th>' for head in heads)
                + "</tr></thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody></table></div>")

    def _left_out(self, args: list[str], ctx: Context) -> str:
        body = []
        for row in self.matrix.rows:
            if row.use:
                continue
            if row.pattern:
                what = ["one more file", "", ""]
            else:
                what = [self.matrix.deck_label(row), self.matrix.path_label(row), row.take]    # as the name has it: no box here
            body.append(f'<tr><th scope="row">{escape(what[0])}</th><td>{escape(what[1])}</td><td>{escape(what[2])}</td>'
                        f'<td>{escape(row.why)}</td></tr>')
        return ('<div class="table-wrap"><table class="recordings">\n<thead><tr><th scope="col">Deck and its settings</th>'
                '<th scope="col">From the deck to the recording</th><th scope="col">Take</th>'
                '<th scope="col">Why it is left out</th></tr></thead>\n<tbody>\n' + "\n".join(body)
                + "\n</tbody></table></div>")

    def _open(self, args: list[str], ctx: Context) -> str:
        prefix = self.matrix.said
        items = [line[len(prefix):] if line.startswith(prefix) else line for line in self.matrix.open_items()]
        if not items:                                    # a heading with an empty list under it
            raise RenderError(f"{ctx.page.id}: nothing is open about its recordings: take the list off the page")
        return '<ul class="open-list">' + "".join(
            f"<li>{escape(item[:1].upper() + item[1:]).replace('`', '')}.</li>" for item in items) + "</ul>"

    # ---- counts and facts -----------------------------------------------------------------------

    def _rounds(self) -> list[str]:
        """The rounds of recording that used recordings come from, the earlier first."""
        return sorted({self._round(row) for row in self.matrix.used if self._round(row)},
                      key=lambda when: when.split()[-1])

    def _later(self) -> list[tape.Row]:
        """The used recordings of the later round."""
        rounds = self._rounds()
        return [row for row in self.matrix.used if len(rounds) > 1 and self._round(row) == rounds[-1]]

    def _count(self, args: list[str], ctx: Context) -> str:
        counts = {"used": len(self.matrix.used), "all": len(self.matrix.rows),
                  "left-out": len(self.matrix.rows) - len(self.matrix.used),
                  "decks": len({row.deck for row in self.matrix.used}),
                  "groups": len(self.groups()),
                  "later": len(self._later()),
                  "moments": len(self.moments()),
                  "windows": len(self.clipping.get("windows", [])),
                  "clipping": len({clip["recording"] for window in self.clipping.get("windows", [])
                                   for clip in window["clips"]})}
        measured = {clip["recording"] for clip in self.counted.get("clips") or []}
        if measured:                                       # the home tape: one table of figures, and an older report
            counts["measured"] = len(measured)
            if args and args[0] == "pairs":
                counts["pairs"] = len(self._pairs(args[1] if len(args) > 1 and args[1] in self.matrix.decks else None))
        sets = self.clipping.get("sets") or {}
        if sets:                                           # a report for each set: one set's recordings, or all
            named = [name for name in args[1:] if name in sets]
            counts["clipping"] = len({clip["recording"] for name in named or sets for clip in sets[name]})
            args = [word for word in args if word not in named]
        if not args or args[0] not in counts:
            raise RenderError(f"{ctx.page.id}: {{{{tape-count}}}} counts one of {', '.join(counts)}")
        n = counts[args[0]]
        words = in_words(n) if "words" in args[1:] else str(n)
        return words.capitalize() if "capital" in args[1:] else words

    def _deck_names(self) -> str:
        names = [f"a {self.matrix.deck_name(deck)}" for deck in dict.fromkeys(row.deck for row in self.matrix.used)]
        return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]

    def _later_start(self) -> str:
        starts = {row.start_s for row in self._later()}
        if len(starts) != 1 or next(iter(starts)) != int(next(iter(starts))):
            raise RenderError("the recordings of the later round do not all start the same whole second in")
        return in_words(int(next(iter(starts))))

    def _fact(self, args: list[str], ctx: Context) -> str:
        made = self.made
        mine = [(made.get("clips") or {}).get(row.id, {}) for row in self.matrix.used]
        sizes = [clip["bytes"] for clip in mine if "bytes" in clip]
        rate = Fraction(made.get("rate", "1"))

        def crop_size() -> str:
            found = {(m["crop"][2], m["crop"][3]) for m in self.moments()}
            if len(found) != 1:
                raise RenderError(f"{ctx.page.id}: the moments' freeze frames are not all one size")
            return "{} by {}".format(*found.pop())

        if self.kind == "whole":
            facts = {
                "frames": lambda: str(made["frames"]),
                "shown-seconds": lambda: f"{made['seconds']:.1f}",
                "rate": lambda: f"{float(rate):.3f}",
                "size": lambda: f"{made['width']} by {made['height']}",
                "crop-size": crop_size,
                "megabytes": lambda: f"{sum(sizes) / 1e6:.0f} MB",
                "smallest": lambda: f"{min(sizes) / 1e6:.1f} MB",
                "largest": lambda: f"{max(sizes) / 1e6:.1f} MB",
                "still-kilobytes": lambda: f"{max(size for clip in mine for size in clip['stills'].values()) / 1e3:.0f} kB",
                "deck-names": self._deck_names,
            }
            facts.update(self._counted_facts())
            if not args or args[0] not in facts:
                raise RenderError(f"{ctx.page.id}: {{{{tape-fact}}}} gives one of {', '.join(facts)} on this page")
            return facts[args[0]]()
        facts = {
            "columns": lambda: str(made["columns"]),
            "wide": lambda: in_words(made["wide"]),
            "slow": lambda: {4: "a quarter", 2: "half"}[made["slow"]],
            "frames": lambda: str(made["frames"]),
            "scene-seconds": lambda: str(self.matrix.scene["seconds"]),
            # how much of the scene the clips show: their pictures at the recordings' own speed
            "cut-seconds": lambda: f"{made['frames'] * rate.denominator / (rate.numerator * made['slow']):.1f}",
            "shown-seconds": lambda: str(round(made["seconds"])),
            "size": lambda: f"{made['width']} by {made['height']}",
            "megabytes": lambda: f"{sum(sizes) / 1e6:.0f} MB",
            "smallest": lambda: f"{min(sizes) / 1e6:.1f} MB",
            "largest": lambda: f"{max(sizes) / 1e6:.1f} MB",
            "deck-names": self._deck_names,
            "earlier-round": lambda: self._rounds()[0],
            "later-round": lambda: self._rounds()[-1],
            "later-start": self._later_start,
            "samples": lambda: f"{self.clipping['samples']:,}",
            "black-code": lambda: str(self.clipping["codes"]["black"]),
            "white-code": lambda: str(self.clipping["codes"]["white"]),
            **self._counted_facts(),
        }
        if not args or args[0] not in facts:
            raise RenderError(f"{ctx.page.id}: {{{{tape-fact}}}} gives one of {', '.join(facts)}")
        return facts[args[0]]()

    # ---- clipping --------------------------------------------------------------------------------

    @property
    def counted(self) -> dict:
        """The figures of the owner's reports on the captures as they were made, and what they were counted
        over: of every set of a tape's recordings, or the home tape's one table. {} where there are none."""
        return self.clipping if self.clipping.get("sets") else self.clipping.get("captures") or {}

    def _counted_facts(self) -> dict:
        """What those reports counted, and over what."""
        counted = self.counted
        if not counted:
            return {}
        return {
            "clipping-frames": lambda: str(counted["frames"]),
            "clipping-seconds": lambda: f"{counted['seconds']:.1f}",
            "clipping-samples": lambda: f"{counted['samples']:,}",
            "clipping-rows": lambda: "{} to {}".format(*counted["area"]["rows"]),
            "clipping-columns": lambda: "{} to {}".format(*counted["area"]["columns"]),
            "range-black": lambda: str(counted["range"]["black"]),
            "range-white": lambda: str(counted["range"]["white"]),
        }

    def _some(self, ids: list[str]) -> tuple["TapePages", list[dict]]:
        """Some recordings of the home tape's table as a comparison of their own, and their figures."""
        found = {clip["recording"]: clip for clip in self.counted.get("clips") or []}
        without = [row_id for row_id in ids if row_id not in found]
        if without or not ids:
            raise RenderError(f"no clipping figures for {', '.join(without) or 'any recording'}")
        one = TapePages(self.matrix.only(ids), self.made, self.clipping, self.edge, pages=self.pages)
        return one, [found[row.id] for row in one.ordered()]

    def _of_deck(self, deck: str) -> tuple["TapePages", list[dict]]:
        """One deck's recordings: under each setting of the deck, the one that lost least comes first."""
        clips = {clip["recording"]: clip for clip in self.counted["clips"]}
        ids = [row.id for _, rows in self.groups()
               for row in sorted((row for row in rows if row.deck == deck and row.id in clips), key=lambda row: lost(clips[row.id]))]
        return self._some(ids)

    def _of_set(self, args: list[str], ctx: Context, code: str) -> tuple["TapePages", list[dict]]:
        """The set of recordings a shortcode names, as a comparison of its own (for its names and their
        boxes), and that set's figures in the order the set's page lists its recordings."""
        sets = self.clipping.get("sets") or {}
        if args and self.counted.get("clips"):             # the home tape: one deck's recordings, or those named
            if args[0].startswith("of="):
                return self._some(args[0][3:].split(","))
            if args[0] in self.matrix.decks:
                return self._of_deck(args[0])
            raise RenderError(f"{ctx.page.id}: {{{{{code}}}}} needs a deck ({', '.join(self.matrix.decks)}) or of=ID,ID")
        if not args or args[0] not in sets:
            raise RenderError(f"{ctx.page.id}: {{{{{code}}}}} needs one of the sets {', '.join(sets) or '(this tape has none)'}")
        view = self.matrix.view(args[0])
        one = TapePages(view, self.made, self.clipping, self.edge, pages=view.scene.get("pages"))
        found = {clip["recording"]: clip for clip in sets[args[0]]}
        without = [row.id for row in one.ordered() if row.id not in found]
        if without:
            raise RenderError(f"{ctx.page.id}: no clipping figures for {', '.join(without)}: run tools/tape_media.py "
                              f"--tape {self.matrix.data.name.removeprefix('tape_')} --clipping")
        return one, [found[row.id] for row in one.ordered()]

    def _clipping_sets(self, args: list[str], ctx: Context) -> str:
        """One set's recordings: the lowest and the highest code each holds, and what is piled up on them."""
        one, clips = self._of_set(args, ctx, "tape-clipping")
        decks = one.matrix.scene.get("option") == "settings"         # the recordings differ in their deck's settings
        beyond = any(clip["above"] for clip in clips)
        top = self.clipping["range"]["white"]

        def pile(found: dict | None, end: int) -> str:
            if not found:
                return '<td class="num" data-v="0">none</td>'
            where = "" if found["code"] == end else f'<br><span class="at">at code {found["code"]}</span>'
            return (f'<td class="num" data-v="{found["samples"]}">{round(found["samples"]):,} '
                    f'({found["share"]:.2f}%){where}</td>')

        def above(share: float) -> str:
            words = "none" if not share else f"{share:.2f}%" if share < 0.1 else f"{share:.1f}%"
            return f'<td class="num" data-v="{share}">{words}</td>'

        body = []
        for row, clip in zip(one.ordered(), clips):
            name = (f'<th scope="row" class="deck">{escape(one._group(row))}</th><td>{one._named(row, ctx, focus=True)}</td>' if decks
                    else f'<th scope="row">{one._named(row, ctx, focus=True)}</th>')
            body.append(f'<tr>{name}<td class="num">{clip["lowest"]}</td>{pile(clip["black"], clip["lowest"])}'
                        f'<td class="num">{clip["highest"]}</td>{pile(clip["white"], clip["highest"])}'
                        + (above(clip["above"]) if beyond else "") + "</tr>")
        names = ([("Deck", "text"), ("Deck's settings", "text")] if decks
                 else [("From the deck to the capture card", "text")])
        heads = names + [("Lowest code", "num"), ("Stuck at black", "num"), ("Highest code", "num"), ("Stuck at white", "num")]
        heads += [(f"Above code {top}", "num")] if beyond else []
        groups = [group for group, _ in one.groups()]
        whose = ("Each deck into the capture card with no processor" if decks
                 else f"{groups[0]}, through each processor" if len(groups) == 1 else "Each path to the capture card")
        return ('<div class="table-wrap"><table class="sortable clipping wide">\n'
                f'<caption>{escape(whose)}: the lowest and the highest code in the recording, and the samples in '
                f'each frame stuck on them, with their share of the picture measured</caption>\n<thead><tr>'
                + "".join(f'<th scope="col"{" class=\"num\"" if kind == "num" else ""} data-sort="{kind}">{escape(head)}</th>'
                          for head, kind in heads)
                + "</tr></thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody></table></div>")

    def _levels(self, args: list[str], ctx: Context) -> str:
        """Where the picture of each recording of a set sits between black and white: a bar from the level
        its darkest hundredth lies under to the level its brightest hundredth lies over, and its middle.
        On the home tape also the lowest and highest code each recording holds, and what is stuck at each end."""
        one, clips = self._of_set(args, ctx, "tape-levels")
        low, high = self.counted["range"]["black"], self.counted["range"]["white"]
        start, stop = LEVELS_SPAN[self.kind]
        piles = self.kind == "edge"                        # what is stuck stands beside the bar, not in a table of its own
        if any(not start <= level <= stop for clip in clips for level in clip["levels"].values()):
            raise RenderError(f"{ctx.page.id}: a level lies outside the chart's {start} to {stop}%")
        at = lambda level: f"{(level - start) / (stop - start) * 100:.2f}"
        wide = lambda left, right: f"left:{at(left)}%;width:{(right - left) / (stop - start) * 100:.2f}%"
        shown = lambda level: f"{round(level)}%".replace("-", "\u2212")
        percent = lambda code: (code - low) / (high - low) * 100
        by = {clip["recording"]: clip for clip in clips}
        ticks = "".join(f'<span style="left:{at(t)}%">{t}%</span>' for t in range(start + -start % 20, stop + 1, 20))
        heads = '<span class="stuck">Stuck at black</span><span class="stuck">Stuck at white</span>' if piles else ""
        out = [f'<div class="dot-rows levels{" piles" if piles else ""}">',
               f'<div class="dot-axis" aria-hidden="true"><span class="row-name"></span>'
               f'<span class="track ticks">{ticks}</span>{heads}</div>']
        table = []
        for group, rows in one.groups():
            out.append(f'<div class="group">{escape(group)}</div>')
            for row in rows:
                clip = by[row.id]
                level = clip["levels"]
                name = one._option(row)
                tip = {"head": name, "note": group,
                       "rows": [["s1", shown(level["dark"]), "the darkest 1% lies under this"],
                                ["mark-mid", shown(level["middle"]), "the middle level"],
                                ["s1", shown(level["bright"]), "the brightest 1% lies over this"]]}
                limits = "".join(f'<i class="limit" style="left:{at(edge)}%"></i>' for edge in ((0, 100) if piles else (100,)))
                reach = (f'<i class="reach" style="{wide(percent(clip["lowest"]), percent(clip["highest"]))}"></i>' if piles else "")
                stuck = "".join(f'<span class="stuck" data-end="{end}">{share_words(clip[end])}</span>'
                                for end in ("black", "white")) if piles else ""
                out.append(
                    f'<div class="row" tabindex="0" data-tip="{escape(json.dumps(tip), quote=True)}">'
                    f'<span class="row-name">{escape(name)}</span><span class="track">'
                    f'{limits}{reach}<i class="range" style="{wide(level["dark"], level["bright"])}"></i>'
                    f'<i class="mark-mid" style="left:{at(level["middle"])}%"></i></span>{stuck}'
                    f'<span class="vh">darkest 1% under {shown(level["dark"])}, middle {shown(level["middle"])}, '
                    f'brightest 1% over {shown(level["bright"])}</span></div>')
                table.append(f'<tr><th scope="row">{escape(group)}</th><td>{one._named(row, ctx)}</td>'
                             + (self._pile_cells(clip) if piles else "")
                             + "".join(f'<td class="num">{shown(level[key])}</td>' for key in ("dark", "middle", "bright"))
                             + "</tr>")
        out.append("</div>")
        legend = ('<ul class="chart-legend"><li><span class="key-range"></span>The picture, from dark to bright, '
                  'without the darkest 1% and the brightest 1% of it</li>'
                  '<li><span class="key-dot mark-mid"></span>The middle level: half of the picture is darker</li>'
                  + ('<li><span class="key-reach"></span>From the lowest code in the recording to the highest</li>' if piles else "")
                  + "</ul>")
        lines = "The dashed lines are at 0% and 100%." if piles else "The dashed line is at 100%."
        note = (f'<p class="chart-note">Levels are in percent of the range from code {low}, which is 0%, to code {high}, '
                f'which is 100%. {lines} The same frames were counted in every recording.</p>')
        more = ('<th scope="col">Lowest code</th><th scope="col">Stuck at black</th><th scope="col">Highest code</th>'
                f'<th scope="col">Stuck at white</th><th scope="col">Below code {low}</th><th scope="col">Above code {high}</th>'
                if piles else "")
        data = ('<details class="chart-data"><summary>The numbers in this chart</summary><div class="table-wrap"><table>'
                f'<thead><tr><th scope="col">Deck</th><th scope="col">Recording</th>{more}<th scope="col">Darkest 1% under</th>'
                '<th scope="col">Middle</th><th scope="col">Brightest 1% over</th></tr></thead>'
                f'<tbody>{"".join(table)}</tbody></table></div></details>')
        return f'<figure class="chart chart-dots{" chart-piles" if piles else ""}">{legend}{"".join(out)}{note}{data}</figure>'

    @staticmethod
    def _pile_cells(clip: dict) -> str:
        """The cells of one recording's row: the codes it ends on, what is stuck, and what lies beyond black and white."""
        pile = lambda end: share_words(clip[end]) + (f' at code {clip[end]["code"]}' if clip[end] else "")
        beyond = lambda share: "none" if not share else f"{share:.2f}%" if share < 0.1 else f"{share:.1f}%"
        return "".join(f'<td class="num">{words}</td>' for words in (
            clip["lowest"], pile("black"), clip["highest"], pile("white"), beyond(clip["below"]), beyond(clip["above"])))

    # ---- the deck's own corrector, off and on ----------------------------------------------------

    def _pairs(self, deck: str | None = None) -> list[tuple[dict, dict]]:
        """The figures of each path that was recorded with the deck's corrector off and on: (off, on), the
        path whose middle level fell furthest first. Of one deck, or of all."""
        clips = {clip["recording"]: clip for clip in self.counted.get("clips") or []}
        found: dict[tuple, dict[str, dict]] = {}
        for row in self.ordered():
            if row.id in clips and deck in (None, row.deck):
                found.setdefault((row.deck, *row.path, *row.reach), {}).setdefault(row.deck_tbc, clips[row.id])
        both = [(pair["off"], pair["on"]) for pair in found.values() if {"off", "on"} <= set(pair)]
        return sorted(both, key=lambda pair: pair[1]["levels"]["middle"] - pair[0]["levels"]["middle"])

    def _pair_table(self, args: list[str], ctx: Context) -> str:
        """Each path of the decks named that was recorded with the deck's corrector both ways: the middle
        level and what is stuck, off and on."""
        if not args or set(args) - set(self.matrix.decks):
            raise RenderError(f"{ctx.page.id}: {{{{tape-pairs}}}} needs one deck or more of {', '.join(self.matrix.decks)}")
        shown = lambda clip: f'{round(clip["levels"]["middle"])}%'
        body, marked = [], False
        for off, on in (pair for deck in args for pair in self._pairs(deck)):
            row = self.matrix.row(off["recording"])
            changed = off["nr"] == "off" and on["nr"] == "on"
            marked |= changed
            cells = [(clip["levels"]["middle"], shown(clip)) for clip in (off, on)]
            cells += [((clip[end] or {"share": 0})["share"], share_words(clip[end])) for end in ("black", "white") for clip in (off, on)]
            body.append(f'<tr><th scope="row" class="deck">{escape(self.matrix.deck_name(row.deck))}</th>'
                        f'<td>{escape(self.matrix.shown_label(row))}{"<sup>*</sup>" if changed else ""}</td>'
                        + "".join(f'<td class="num{" first" if i % 2 == 0 else ""}" data-v="{value}">{words}</td>'
                                  for i, (value, words) in enumerate(cells)) + "</tr>")
        if not body:
            raise RenderError(f"{ctx.page.id}: no path has figures with the deck's corrector off and on")
        note = ('<p class="chart-note"><sup>*</sup> The deck\'s noise reduction was off in the first recording and on in the '
                'second, so the difference may not be the corrector\'s alone.</p>' if marked else "")
        return ('<div class="table-wrap"><table class="clipping wide pairs">\n<caption>The same path with the deck\'s own time '
                'base corrector off and on: the middle level of the picture, and the share of it stuck at each end</caption>\n'
                '<thead><tr><th scope="col" rowspan="2">Deck</th><th scope="col" rowspan="2">From the deck to the capture card</th>'
                + "".join(f'<th scope="colgroup" colspan="2" class="first">{head}</th>'
                          for head in ("Middle level", "Stuck at black", "Stuck at white"))
                + "</tr>\n<tr>" + '<th scope="col" class="num first">TBC off</th><th scope="col" class="num">TBC on</th>' * 3
                + "</tr></thead>\n<tbody>\n" + "\n".join(body) + f"\n</tbody></table></div>{note}")

    def _change(self, args: list[str], ctx: Context) -> str:
        """How far a level moved when a deck's corrector was switched on, over the paths recorded both ways:
        '\u22122 to +4' points. With `fall` or `rise`, which is then checked for every path, the sizes alone."""
        if not (2 <= len(args) <= 3 and args[0] in self.matrix.decks and MEASURES.get(args[1], ("",))[0] == "levels"
                and set(args[2:]) <= {"fall", "rise"}):
            raise RenderError(f"{ctx.page.id}: {{{{tape-change}}}} needs a deck, a level and, if it holds, fall or rise")
        moved = [on["levels"][args[1]] - off["levels"][args[1]] for off, on in self._pairs(args[0])]
        if not moved:
            raise RenderError(f"{ctx.page.id}: {{{{tape-change}}}}: no path of that deck was recorded both ways")
        if args[2:]:
            sign = 1 if args[2] == "rise" else -1
            if any(sign * step <= 0 for step in moved):
                raise RenderError(f"{ctx.page.id}: {{{{tape-change}}}}: the {args[1]} level did not {args[2]} in every path")
            words = [f"{size:.0f}" for size in (min(map(abs, moved)), max(map(abs, moved)))]
        else:
            words = [f"{step:+.0f}".replace("-", "\u2212") for step in (min(moved), max(moved))]
        return " to ".join(dict.fromkeys(words))

    def _takes_apart(self, args: list[str], ctx: Context) -> str:
        """The most by which two takes of one path differ in a level, in points."""
        if len(args) != 1 or MEASURES.get(args[0], ("",))[0] != "levels" or not self.counted.get("repeats"):
            raise RenderError(f"{ctx.page.id}: {{{{tape-takes}}}} needs a level, on a tape with further takes")
        clips = {clip["recording"]: clip for clip in self.counted["clips"]}
        return f'{max(abs(more["levels"][args[0]] - clips[more["recording"]]["levels"][args[0]]) for more in self.counted["repeats"]):.1f}'

    def _span(self, args: list[str], ctx: Context) -> str:
        """The lowest and the highest of one figure over the recordings of a set, or over those of them
        that a test keeps (`tbc=on`, `reach=sdi`): '75 to 77', or one number where they agree."""
        one, clips = self._of_set(args, ctx, "tape-span")
        plain = [word for word in args[1:] if "=" not in word]
        tests = dict(word.split("=", 1) for word in args[1:] if "=" in word)
        asked = {"tbc": lambda row: row.deck_tbc, "reach": reach_word}
        rows = one.ordered()
        if len(plain) != 1 or plain[0] not in MEASURES or set(tests) - set(asked):
            raise RenderError(f"{ctx.page.id}: {{{{tape-span}}}} gives one of {', '.join(MEASURES)} of a set, over all "
                              f"its recordings or those with {' or '.join(f'{key}=...' for key in asked)}")
        for key, wanted in tests.items():
            if wanted not in {asked[key](row) for row in rows}:
                raise RenderError(f"{ctx.page.id}: {{{{tape-span}}}}: no recording of the set has {key}={wanted}")
        where, places = MEASURES[plain[0]]
        kept = [clip for row, clip in zip(rows, clips) if all(asked[key](row) == wanted for key, wanted in tests.items())]
        if where == "levels":
            values = [clip["levels"][plain[0]] for clip in kept]
        elif where == "share":                              # of those that have a pile at that end
            values = [clip[plain[0]]["share"] for clip in kept if clip[plain[0]]]
        else:
            values = [clip[plain[0]] for clip in kept]
        if not values:
            raise RenderError(f"{ctx.page.id}: {{{{tape-span {' '.join(args)}}}}}: none of those recordings has that figure")
        ends = list(dict.fromkeys(rounded(value, places) for value in (min(values), max(values))))
        return " to ".join(ends)

    def _clipping(self, args: list[str], ctx: Context) -> str:
        if self.clipping.get("sets"):                       # a report for each set of the recordings
            return self._clipping_sets(args, ctx)
        window = next((w for w in self.clipping.get("windows", []) if args and w["id"] == args[0]), None)
        if window is None:
            known = ", ".join(w["id"] for w in self.clipping.get("windows", []))
            raise RenderError(f"{ctx.page.id}: {{{{tape-clipping}}}} needs one of the stretches {known}")
        samples = self.clipping["samples"]

        def cell(count: float) -> str:
            return f'<td class="num" data-v="{count}">{round(count):,} ({count / samples * 100:.2f}%)</td>'

        body = []
        for clip in window["clips"]:
            row = self.matrix.row(clip["recording"])
            chroma = "none" if clip["chroma"] == 0 else f"{round(clip['chroma']):,}"
            body.append(f'<tr><th scope="row">{escape(self.matrix.path_label(row))}</th>{cell(clip["black"])}'
                        f'{cell(clip["white"])}<td class="num">{chroma}</td></tr>')
        codes = self.clipping["codes"]
        start, end = window["seconds"]
        return ('<div class="table-wrap"><table class="sortable clipping">\n'
                f'<caption>Seconds {start} to {end} of the recordings: samples in each frame stuck at the end of the '
                f'range, and their share of the picture measured</caption>\n'
                '<thead><tr><th scope="col" data-sort="text">From the deck to the recording</th>'
                f'<th scope="col" class="num" data-sort="num">Black (code {codes["black"]})</th>'
                f'<th scope="col" class="num" data-sort="num">White (code {codes["white"]})</th>'
                '<th scope="col" class="num">Color</th></tr></thead>\n<tbody>\n' + "\n".join(body)
                + "\n</tbody></table></div>")

    def shortcodes(self) -> dict[str, Shortcode]:
        return {"tape-compare": self._compare, "tape-stills": self._stills, "tape-strip": self._strip,
                "tape-moment": self._whole_moment,
                "tape-recordings": self._recordings, "tape-left-out": self._left_out, "tape-open": self._open,
                "tape-count": self._count, "tape-fact": self._fact, "tape-clipping": self._clipping,
                "tape-levels": self._levels, "tape-span": self._span, "tape-pairs": self._pair_table,
                "tape-change": self._change, "tape-takes": self._takes_apart}


class Tapes:
    """Every comparison on a real tape, and the page each is on.

    A tape has a folder `site/data/tape_<name>/` with its matrix. A matrix with sets of recordings gives a
    comparison for each set, on the pages the set names; one without gives a single comparison, which
    every other page is given (the home tape's). A matrix with sets may also name pages that are given
    every recording of the tape (`clipping: pages:`): the figures of all its sets are on one page."""

    def __init__(self, comparisons: list[TapePages]):
        self.comparisons = comparisons

    @classmethod
    def load(cls, root: Path) -> "Tapes":
        root = Path(root)
        found = []
        for yml in sorted((root / "site" / "data").glob("tape_*/recordings.yml")):
            data = yml.parent.relative_to(root)
            matrix = tape.Matrix.load(root, data)

            def read(name: str) -> dict:
                path = root / data / name
                return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

            made, clipping, folder = read("media.json"), read("clipping.json"), root / tape_media.media_of(matrix)
            sets = matrix.raw.get("sets") or {}
            for name in sets:
                view = matrix.view(name)
                found.append(TapePages(view, made, clipping, folder, pages=view.scene.get("pages")))
            if not sets:
                found.append(TapePages(matrix, made, clipping, folder))
            elif (matrix.raw.get("clipping") or {}).get("pages"):      # a page of figures for every set together
                found.append(TapePages(matrix, made, clipping, folder, pages=matrix.raw["clipping"]["pages"]))
        return cls(found)

    def of(self, page: str) -> TapePages:
        """The comparison a page is given: the one that names it, or else the one that names no page."""
        for one in self.comparisons:
            if page in one.pages:
                return one
        for one in self.comparisons:
            if not one.pages:
                return one
        raise RenderError(f"{page}: no comparison on a tape is for this page")

    @property
    def media(self) -> list[tuple[Path, str]]:
        return [item for one in self.comparisons for item in one.media]

    def folders(self) -> list[str]:
        """The folders of the built site that the comparisons' clips and stills go in."""
        return sorted({WHERE, WHOLE} | {one.where for one in self.comparisons})

    def open_items(self) -> list[str]:
        return list(dict.fromkeys(line for one in self.comparisons for line in one.open_items()))

    def private_words(self) -> list[str]:
        return list(dict.fromkeys(word for one in self.comparisons for word in one.matrix.private_words()))

    def shortcodes(self) -> dict[str, Shortcode]:
        def given(name: str) -> Shortcode:
            return lambda args, ctx: self.of(ctx.page.id).shortcodes()[name](args, ctx)

        names = dict.fromkeys(name for one in self.comparisons for name in one.shortcodes())
        return {name: given(name) for name in names}
