"""The comparison on a real tape: what its pages are given by the build.

    {{tape-compare}}             two recordings side by side, each chosen from every recording that is used
    {{tape-stills}}              the freeze frame of every recording, the same picture in each
    {{tape-strip}}               a drawing of what an edge clip is cut from
    {{tape-recordings}}          a table of the recordings that are used and how each was made
    {{tape-left-out}}            the recordings that are switched off, and why
    {{tape-open}}                what the recordings' owner has not confirmed
    {{tape-count used}}          a count: used, all, left-out, decks, clipping (add `words` for "three")
    {{tape-fact columns}}        a fact of the clips, from what the media tool recorded
    {{tape-clipping 10-25}}      the clipping figures of one stretch of the scene

Which recordings are used is the matrix's business (`tape.Matrix`,
`site/data/tape_clip04/recordings.yml`); the clips are `tape_media.py`'s. No
count or figure on a page is typed: each is looked up here.
"""

from __future__ import annotations

import json
from fractions import Fraction
from html import escape
from pathlib import Path

from . import tape, tape_media
from .evaldata import in_words
from .render import Context, RenderError, Shortcode

WHERE = "media/tape"               # where the clips and stills go in the built site
# Where the settings that the recordings' names give are explained: the page, and its section.
SETTINGS_ON, SETTINGS_AT = "tape-edge", "#settings-named-in-the-recordings"
SPEEDS = [("0.5", "an eighth of real speed"), ("1", "a quarter of real speed"), ("2", "half of real speed"),
          ("4", "real speed")]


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


class TapePages:
    def __init__(self, matrix: tape.Matrix, made: dict, clipping: dict, edge: Path):
        self.matrix, self.made, self.clipping, self.edge = matrix, made, clipping, edge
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
        behind |= {row.id for row in self.matrix.used if clips.get(row.id, {}).get("label") != self.matrix.label(row)}
        return [key for key in used if key in behind]

    def open_items(self) -> list[str]:
        return self.matrix.open_items()

    # ---- helpers ----------------------------------------------------------------------------

    def _need(self, ctx: Context) -> None:
        missing = self.missing()
        if missing:
            raise RenderError(f"{ctx.page.id}: the clip of {', '.join(missing[:4])}"
                              f"{' and others' if len(missing) > 4 else ''} is missing or was made with another "
                              f"cut or label than the matrix now gives; run tools/tape_media.py")

    def _files(self, row: tape.Row, ctx: Context) -> tuple[str, str]:
        """Where a recording's clip and still are in the site, as this page links to them."""
        out = []
        for ext in ("mp4", "png"):
            where = f"{WHERE}/{row.id}.{ext}"
            self.media.append((self.edge / f"{row.id}.{ext}", where))
            out.append(ctx.link_to(where))
        return out[0], out[1]

    def groups(self) -> list[tuple[str, list[tape.Row]]]:
        """The recordings that are used, under their deck and its settings, in the matrix's order."""
        found: dict[str, list[tape.Row]] = {}
        for row in self.matrix.used:
            found.setdefault(self.matrix.deck_label(row), []).append(row)
        return list(found.items())

    def ordered(self) -> list[tape.Row]:
        """The recordings that are used, in the order a reader meets them: deck by deck."""
        return [row for _, rows in self.groups() for row in rows]

    def _option(self, row: tape.Row) -> str:
        take = f" (take {row.take.split('.')[1]})" if "." in row.take and self._takes(row) > 1 else ""
        return self.matrix.path_label(row) + take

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
        out += [said(words) for words in deck] or ['<p class="tip-none">No settings are recorded in the file name.</p>']
        notes: list[str] = []
        steps = row.steps
        for i, step in enumerate(steps):
            if step.kind == "link":
                continue
            before = steps[i - 1].key if i and steps[i - 1].kind == "link" else ("S-Video" if i == 0 else "")
            if step.key == "card" and not i:
                before = "S-Video"                       # the deck was plugged into the capture card
            if before:
                out.append(f'<p class="tip-in">{escape(before, quote=False)} to</p>')
            out.append(f'<p class="tip-head">{escape(matrix.device_name(step.key), quote=False)}</p>')
            out += [said(matrix.setting(step.key, name, value)) for name, value in step.settings.items()]
            for name in step.settings:
                if matrix.says(name):
                    notes.append(f"{matrix.setting(step.key, name, '')}: {matrix.says(name)}")
            if matrix.device_note(step.key):
                notes.append(f"{matrix.device_name(step.key)}: {matrix.device_note(step.key)}")
        if not steps:
            out.append(f'<p class="tip-none">{escape(matrix.path_label(row), quote=False)}</p>')
        out += [f'<p class="tip-note">{escape(note, quote=False)}</p>' for note in dict.fromkeys(notes)]
        about = ctx.site.pages.get(SETTINGS_ON) if ctx.site is not None else None
        if about is not None and about.status == "published":
            href = SETTINGS_AT if about.id == ctx.page.id else ctx.link_to(about.url) + SETTINGS_AT
            out.append(f'<p class="tip-more"><a href="{escape(href)}">What these settings are</a></p>')
        return f"rec-{row.id}", "".join(out)

    def _named(self, row: tape.Row, ctx: Context, focus: bool = False, also: str = "") -> str:
        """A recording's path as the pages write it, carrying its box of settings."""
        key, html = self.tip(row, ctx)
        ctx.tips[key] = html
        stop = ' tabindex="0"' if focus else ""
        return (f'<span class="dev{also}" data-tip="{key}" aria-describedby="tip-{key}"{stop}>'
                f'{escape(self._option(row))}</span>')

    def _takes(self, row: tape.Row) -> int:
        return sum(1 for other in self.matrix.used
                   if (other.deck, other.deck_tbc, other.deck_nr, other.path) == (row.deck, row.deck_tbc, row.deck_nr, row.path))

    # ---- the viewer -------------------------------------------------------------------------

    def _compare(self, args: list[str], ctx: Context) -> str:
        self._need(ctx)
        made, scene = self.made, self.matrix.scene
        width, height = made["width"], made["height"]
        clips = []
        for row in self.ordered():
            video, still = self._files(row, ctx)
            self._named(row, ctx)                          # any recording may be put on either side: every box is on the page
            clips.append({"id": row.id, "deck": self.matrix.deck_label(row), "path": self._option(row),
                          "video": video, "still": still, "mb": round(made["clips"][row.id]["bytes"] / 1e6, 1)})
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

        def panel(side: str) -> str:
            clip = by_id[scene[side]]
            words = f"The left edge of the picture, widened and slowed: {clip['deck']}, then {clip['path']}"
            return (f'<div class="compare-panel" data-side="{side}">'
                    f'<video controls muted playsinline preload="metadata" width="{width}" height="{height}" '
                    f'poster="{escape(clip["still"])}" aria-label="{escape(words, quote=True)}">'
                    f'<source src="{escape(clip["video"])}" type="video/mp4"></video>'
                    f'<p class="compare-about"><span class="compare-deck">{escape(clip["deck"])}</span> '
                    f'{self._named(self.matrix.row(clip["id"]), ctx, focus=True, also=" compare-path")} '
                    f'<span class="compare-file"><a href="{escape(clip["still"])}">Freeze frame</a>, '
                    f'clip of {clip["mb"]} MB</span></p></div>')

        speeds = "".join(f'<option value="{value}"{" selected" if value == "1" else ""}>{escape(words)}</option>'
                         for value, words in SPEEDS)
        last = made["frames"]
        now = f'picture {made["still"] + 1} of {last}'       # the videos' posters are the freeze frames
        bar = ('<div class="compare-bar" hidden>'
               '<button type="button" class="compare-play" data-play aria-pressed="false">Play</button>'
               '<button type="button" data-frame="-1" aria-label="Back one picture">&#x2039; Picture</button>'
               '<button type="button" data-frame="1" aria-label="On one picture">Picture &#x203A;</button>'
               f'<input type="range" class="compare-scrub" min="1" max="{last}" step="1" value="{made["still"] + 1}" '
               f'aria-label="Which picture of the scene is shown" aria-valuetext="{now}">'
               f'<span class="compare-at">{now}</span>'
               f'<label class="compare-speed">Speed <select data-speed>{speeds}</select></label>'
               '<button type="button" data-still>Freeze frame</button>'
               '<button type="button" data-full>Full screen</button></div>')
        data = {"fps": float(Fraction(made["rate"])), "frames": made["frames"], "still": made["still"], "clips": clips}
        return ('<figure class="compare" data-compare>'
                f'<div class="compare-pick">{chooser("left")}'
                '<button type="button" class="compare-swap" data-swap aria-label="Swap the two sides">Swap</button>'
                f'{chooser("right")}</div>'
                f'<div class="compare-stage" role="group" tabindex="0" aria-label="The two clips. Space plays and stops them; '
                f'the left and right arrow keys step one picture.">{panel("left")}{panel("right")}</div>'
                f'{bar}'
                f'<script type="application/json" class="compare-data">{json.dumps(data, separators=(",", ":"))}</script>'
                f'<script src="{escape(ctx.link_to("assets/compare.js"))}" defer></script>'
                '</figure>')

    # ---- the freeze frames --------------------------------------------------------------------

    def _stills(self, args: list[str], ctx: Context) -> str:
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

    def _recordings(self, args: list[str], ctx: Context) -> str:
        body = []
        for row in self.ordered():
            cells = [self.matrix.deck_name(row.deck), row.deck_tbc or "not recorded", row.deck_nr or "not recorded",
                     self._round(row)]
            body.append(f'<tr><th scope="row">{escape(cells[0])}</th>'
                        + "".join(f"<td>{escape(cell)}</td>" for cell in cells[1:-1])
                        + f"<td>{self._named(row, ctx, focus=True)}</td>"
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
                what = [self.matrix.deck_label(row), self.matrix.path_label(row), row.take]
            body.append(f'<tr><th scope="row">{escape(what[0])}</th><td>{escape(what[1])}</td><td>{escape(what[2])}</td>'
                        f'<td>{escape(row.why)}</td></tr>')
        return ('<div class="table-wrap"><table class="recordings">\n<thead><tr><th scope="col">Deck and its settings</th>'
                '<th scope="col">From the deck to the recording</th><th scope="col">Take</th>'
                '<th scope="col">Why it is left out</th></tr></thead>\n<tbody>\n' + "\n".join(body)
                + "\n</tbody></table></div>")

    def _open(self, args: list[str], ctx: Context) -> str:
        prefix = "tape comparison: the owner has not said "
        items = [line[len(prefix):] if line.startswith(prefix) else line for line in self.matrix.open_items()]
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
                  "windows": len(self.clipping.get("windows", [])),
                  "clipping": len({clip["recording"] for window in self.clipping.get("windows", [])
                                   for clip in window["clips"]})}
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
        sizes = [clip["bytes"] for clip in (made.get("clips") or {}).values() if "bytes" in clip]
        rate = Fraction(made.get("rate", "1"))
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
        }
        if not args or args[0] not in facts:
            raise RenderError(f"{ctx.page.id}: {{{{tape-fact}}}} gives one of {', '.join(facts)}")
        return facts[args[0]]()

    # ---- clipping --------------------------------------------------------------------------------

    def _clipping(self, args: list[str], ctx: Context) -> str:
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
                "tape-recordings": self._recordings, "tape-left-out": self._left_out, "tape-open": self._open,
                "tape-count": self._count, "tape-fact": self._fact, "tape-clipping": self._clipping}
