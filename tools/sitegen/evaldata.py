"""The processor evaluation's figures, looked up by name.

An evaluation article never types a measured figure. It writes

    {{m leitch-x75-2/composite luma_m6db}}        a headline figure, as the report prints it
    {{m leitch-x75-2/composite luma_m6db tvl}}    the same in TV lines, where the report gives it
    {{m leitch-x75-2/composite yc.notch_depth_db}}   a figure from the capture's measurement file
    {{m leitch-x75-2/composite resp.3.58}}        the luma response at a frequency (3, 3.58, 4.2, 5)
    {{m leitch-x75-2/composite curve.low}}        the lowest point of the response curve (curve.low_mhz: where)
    {{m leitch-x75-2/composite luma_m6db tv-lines}}   "143 TV lines", for a sentence
    {{m snell-iq/composite place}}                "8th"; also rank, position, settings, name
    {{m hotronic-at61/composite note "white is clipped"}}   one of the report's notes on a capture, by its first words
    {{results rows=composite cols=luma_m6db,cc_still}}   a table (rows: all, composite, svideo or ids)
    {{crops radial a/composite b/svideo label=cc_still caption="..."}}   pictures side by side
    {{span cc_still a/composite b/composite}}     the lowest and highest of a figure: "0.0% to 0.3%" (or rows=svideo)
    {{count luma_m6db ">5.4 MHz" rows=svideo}}    how many captures print a figure as these words, or have it in a
                                                  band (good, warn, out), as a word: "fourteen"
    {{bands}}                                     the fifteen measures and their bands
    {{devices}}                                   each name in the tables with its maker and model, as their owner gives them
    {{examples db caption="..."}}                 the report's drawings of one unit (db, mhz, levels, rms, ns, color, ringing)
    {{overview caption="..."}}                    one whole frame, small, with each measured part numbered and named
    {{data "the figures as a file"}}              a link to captures.json, which is published with the site
    {{positions}}                                 where the chart sits, for every capture in which it is not in place
    {{settings}}                                  the settings behind each numbered device
    {{chart response a/composite b/composite}}    luma response against frequency (see charts.py)
    {{chart false-color rows=composite}}          false color, still and moving, a row for each capture

and the build fills each in from site/data/sw2_2026-12-20/captures.json, which
tools/sitegen/eval_extract.py copied from the report. An unknown name stops the build.
"""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

import yaml
from PIL import Image

from . import charts
from .render import CITE, CODE, SHORTCODE, Context, RenderError, Shortcode

REPORT = "sw2_2026-12-20"
SHORT = {"luma_m6db": "−6 dB", "luma_4p2": "4.2 MHz", "luma_gain": "gain", "black": "black",
         "clipping": "clipping", "cc_still": "CC still", "cc_moving": "CC moving", "diag_luma": "diag luma",
         "c_gain": "C gain", "hue": "hue", "c_err": "C err", "c_m3db": "C −3 dB", "yc_delay": "Y/C dly",
         "ring": "ring", "v300": "V 300"}
NAMES = {"luma_m6db": "luma −6 dB point", "luma_4p2": "luma at 4.2 MHz", "luma_gain": "luma gain",
         "black": "black level", "clipping": "clipping", "cc_still": "cross-color, still",
         "cc_moving": "cross-color, moving", "diag_luma": "diagonal luma", "c_gain": "color gain", "hue": "hue",
         "c_err": "color error", "c_m3db": "chroma −3 dB point", "yc_delay": "Y/C delay", "ring": "2T ringing",
         "v300": "vertical 300 TVL"}
WORDED = {"clipping"}       # the figures that are a verdict in words
BAND_WORDS = {"good": "", "warn": "in the warning band", "out": "outside both bands"}
# A column's meaning for when the column it refers to ("the same on ...") may not be beside it.
ALONE = {"cc_moving": "Color created from luma detail on the moving zone plate, as a percentage of a 100% color."}
CROPS = {
    "wedge": "the frequency wedge",
    "radial": "the radial pattern",
    "levels": "the white, gray and black cells",
    "chroma_bursts": "the color bursts at 0.5, 1.0 and 1.5 MHz, from left to right",
    "pulses": "the pulse and bar",
    "vertical": "the vertical bursts",
    "burst_3p58": "the 3.58 MHz burst",
    "burst_300TVL": "the 300 TV-line burst",
    "burst_400TVL": "the 400 TV-line burst",
    "zone": "the moving zone plate",
    "diagonals": "the diagonal bursts",
    "frame": "the whole chart",
}
# The parts of the chart that Part 1 measures, and where each is in the frame (fractions across and down).
# A number is put beside its part, on plain gray, not on top of it.
PARTS = [
    ("Frequency wedge", [(0.715, 0.495)]),
    ("Slanted and upright bursts at 300 and 400 TV lines", [(0.34, 0.265), (0.665, 0.265)]),
    ("Upright burst at 3.58 MHz", [(0.042, 0.165)]),
    ("Moving zone plate", [(0.48, 0.38)]),
    ("Color patches and gray steps", [(0.086, 0.052)]),
    ("Color bursts at 1.0, 0.5 and 1.5 MHz", [(0.30, 0.936)]),
    ("Pulses", [(0.882, 0.463)]),
    ("Nearly level stripes at 100, 200 and 300 TV lines", [(0.108, 0.494)]),
]
TYPED = re.compile(r"(?<![\w.])[+\-−]?\d+(?:\.\d+)?\s?(?:%|dB\b|MHz\b|kHz\b|IRE\b|ns\b|°|TV lines\b|TVL\b|px\b|pixels?\b)")


def _minus(text: str) -> str:
    return text.replace("-", "−")


def in_words(n: int) -> str:
    """A count as a sentence writes it: 14 -> 'fourteen'."""
    small = ("none one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
             "sixteen seventeen eighteen nineteen").split()
    tens = "twenty thirty forty fifty sixty seventy eighty ninety".split()
    if not 0 <= n < 100:
        raise ValueError(f"{n} is not a count these pages write as a word")
    if n < 20:
        return small[n]
    return tens[n // 10 - 2] + (f"-{small[n % 10]}" if n % 10 else "")


def _ordinal(n: int) -> str:
    if 10 <= n % 100 <= 20:
        return f"{n}th"
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th') }"


def typed_figures(markdown: str, allowed: list[str]) -> list[str]:
    """Figures with a unit that were typed into an article's text, apart from the allowed constants."""
    text = "".join(part for i, part in enumerate(CODE.split(markdown)) if i % 2 == 0)
    text = CITE.sub("", SHORTCODE.sub("", text))
    ok = {_minus(a).replace(" ", "") for a in allowed}
    return [m.group(0) for m in TYPED.finditer(text) if _minus(m.group(0)).replace(" ", "") not in ok]


class Evaluation:
    def __init__(self, data: dict, devices: dict, media: Path, explain: list[dict] | None = None,
                 bands: str = ""):
        self.folder: Path | None = None                 # where the figures were read from, once loaded
        self.explain = {e["id"]: e for e in explain or []}
        # The briefing's table of the fifteen figures, a row for each in the order of the results table.
        self.bands = [[c.strip() for c in line.strip().strip("|").split("|")] for line in bands.splitlines()[2:]]
        self.report = data["report"]
        self.measures = data["measures"]
        self.measure_ids = [m["id"] for m in self.measures]
        self.captures = data["captures"]
        self.devices = devices
        self.media = media
        self._by_id = {c["id"]: c for c in self.captures}
        places = [c["place"] for c in self.captures]
        self._tied = {p for p in places if places.count(p) > 1}

    @classmethod
    def load(cls, root: Path) -> "Evaluation":
        folder = Path(root) / "site" / "data" / REPORT
        ev = cls(json.loads((folder / "captures.json").read_text(encoding="utf-8")),
                   yaml.safe_load((folder / "devices.yml").read_text(encoding="utf-8")),
                   Path(root) / "blogs" / "evaluation" / "media",
                   json.loads((folder / "explain.json").read_text(encoding="utf-8"))
                   if (folder / "explain.json").exists() else None,
                   (folder / "briefing_bands.md").read_text(encoding="utf-8")
                   if (folder / "briefing_bands.md").exists() else "")
        ev.folder = folder
        return ev

    @property
    def constants(self) -> list[str]:
        return [str(c) for c in self.devices.get("constants", [])]

    @property
    def landmarks(self) -> list[str]:
        """Figures that only the page explaining the units may type: what -12 dB is, and the like."""
        return [str(c) for c in self.devices.get("landmarks", [])]

    # ---- one capture ---------------------------------------------------------------

    def capture(self, cap_id: str) -> dict:
        if cap_id not in self._by_id:
            raise RenderError(f"the evaluation has no capture called {cap_id!r}")
        return self._by_id[cap_id]

    def name(self, cap_id: str) -> str:
        """The device as a sentence names it: 'Leitch X75 (2)'."""
        label = self.capture(cap_id)["device"]
        base, _, number = label.partition(" (")
        shown = self.devices["names"].get(base)
        if shown is None:
            raise RenderError(f"devices.yml has no name for {base!r}")
        return shown + (f" ({number}" if number else "")

    def settings(self, cap_id: str) -> str:
        return self.devices["settings"].get(self.capture(cap_id)["device"], "")

    def _model(self, label: str) -> dict:
        """What the owner states of the device behind a file-name label ('Leitch-X50')."""
        stated = self.devices.get("models", {}).get(label)
        if stated is None:
            raise RenderError(f"devices.yml gives no maker and model for {label!r}")
        return stated

    def model(self, cap_id: str) -> tuple[str, str]:
        """The maker and model of a capture's device, as their owner gave them: ('Harris', 'X50')."""
        stated = self._model(self.capture(cap_id)["device"].partition(" (")[0])
        return stated["maker"], stated["model"]

    def open_models(self) -> list[str]:
        """Devices whose model is still in question, each as a line for the list of what is open."""
        return [f"the model of {self.devices['names'][label]!r} is not settled: {stated['open']}"
                for label, stated in self.devices.get("models", {}).items() if stated.get("open")]

    def figure(self, cap_id: str, what: str, form: str = "") -> str:
        cap = self.capture(cap_id)
        if what in cap["figures"]:
            fig = cap["figures"][what]
            if form in ("tvl", "tv-lines"):
                if "tvl" not in fig:
                    raise RenderError(f"{cap_id} {what}: the report gives no TV-line figure")
                text = fig["tvl"].replace(">", "beyond ")
                return text.replace("TVL", "TV lines") if form == "tv-lines" else text
            return fig["text"].replace(">", "beyond ")
        if what == "place":
            return _ordinal(cap["place"])
        if what == "rank":
            return f"{cap['rank']:.1f}"
        if what == "position":
            return cap["position"]
        if what == "settings":
            return self.settings(cap_id)
        if what == "name":
            return self.name(cap_id)
        if what == "decoder_guess":
            return cap["detail"]["decoder_guess"]
        if what == "note":
            if not form:
                raise RenderError(f"{cap_id}: say which note, by its first words")
            found = [n for n in cap["notes"].split(" · ") if n.startswith(form)]
            if len(found) != 1:
                raise RenderError(f"{cap_id}: no note, or more than one, begins {form!r}")
            return found[0]
        detail = cap["detail"]
        if what in ("curve.low", "curve.low_mhz"):
            mhz, db = min(detail["curve"], key=lambda point: point[1])
            return f"{mhz:.2f} MHz" if what.endswith("_mhz") else _minus(f"{db:.1f} dB")
        if what.startswith("resp."):
            at = what[len("resp."):]
            if at not in detail["response_at"]:
                raise RenderError(f"{cap_id}: no luma response recorded at {at} MHz")
            return _minus(f"{detail['response_at'][at]:+.1f} dB").lstrip("+")
        if what.startswith("yc.") and "yc" in detail and what[3:] in detail["yc"]:
            value, key = detail["yc"][what[3:]], what[3:]
            if value is None:
                raise RenderError(f"{cap_id}: {what} was not measured")
            if key.endswith("_pct"):
                return f"{value:g}%"
            if key.endswith("_mhz"):
                return f"{value:.2f} MHz"
            return _minus(f"{value:.1f} dB")
        raise RenderError(f"{cap_id}: the evaluation has no figure called {what!r}")

    def _number(self, cap_id: str, what: str) -> float:
        cap = self.capture(cap_id)
        if what in ("curve.low", "curve.low_mhz"):
            mhz, db = min(cap["detail"]["curve"], key=lambda point: point[1])
            return float(mhz if what.endswith("_mhz") else db)
        if what in cap["figures"]:
            return float(cap["figures"][what]["value"])
        detail = cap["detail"]
        if what.startswith("resp.") and what[5:] in detail["response_at"]:
            return float(detail["response_at"][what[5:]])
        if what.startswith("yc.") and detail.get("yc", {}).get(what[3:]) is not None:
            return float(detail["yc"][what[3:]])
        raise RenderError(f"{cap_id}: the evaluation has no number called {what!r}")

    def span(self, what: str, ids: list[str]) -> str:
        """The lowest and the highest of one figure among some captures: '0.0% to 0.3%'."""
        if not ids:
            raise RenderError("a span needs at least one capture")
        ordered = sorted(ids, key=lambda cap_id: self._number(cap_id, what))
        low, high = self.figure(ordered[0], what), self.figure(ordered[-1], what)
        return low if low == high else f"{low} to {high}"

    def count(self, what: str, wanted: str, rows: str = "all") -> str:
        """How many captures have this figure in a band ('good', 'warn', 'out') or printed as these
        exact words, as a word: 'fourteen'. Finding none is an error, so a slip cannot read as 'none'."""
        if what not in self.measure_ids:
            raise RenderError(f"the evaluation has no measure called {what!r}")
        key = "band" if wanted in BAND_WORDS else "text"
        n = sum(cap["figures"][what][key] == wanted for cap in self._rows(rows))
        if n == 0:
            raise RenderError(f"no capture among {rows!r} has {what} {key} {wanted!r}")
        return in_words(n)

    # ---- tables --------------------------------------------------------------------

    def _rows(self, rows: str) -> list[dict]:
        if rows == "all":
            return list(self.captures)
        if rows in ("composite", "svideo"):
            want = "composite" if rows == "composite" else "S-Video"
            return [c for c in self.captures if c["input"] == want]
        ids = [r.strip() for r in rows.split(",") if r.strip()]
        for cap_id in ids:
            self.capture(cap_id)
        return [c for c in self.captures if c["id"] in ids]

    def results_table(self, rows: str = "all", cols: list[str] | None = None) -> str:
        cols = cols or self.measure_ids
        for col in cols:
            if col not in self.measure_ids:
                raise RenderError(f"the evaluation has no measure called {col!r}")
        by_id = {m["id"]: m for m in self.measures}
        head = ['<th scope="col" data-sort="num">#</th>', '<th scope="col" data-sort="text">Device</th>',
                '<th scope="col" data-sort="text">Input</th>',
                '<th scope="col" data-sort="num" title="The average of a capture\'s place in each of the fifteen '
                'figures. Lower is better.">Rank</th>']
        for col in cols:
            m = by_id[col]
            title = escape(f"{NAMES[col]}. {ALONE.get(col, m['meaning'])} {m['band']}".strip(), quote=True)
            head.append(f'<th scope="col" data-sort="num" title="{title}">{escape(SHORT[col])}</th>')
        body = []
        for cap in self._rows(rows):
            place = f"{cap['place']}=" if cap["place"] in self._tied else str(cap["place"])
            setting = self.settings(cap["id"])
            title = f' title="{escape(setting, quote=True)}"' if setting else ""
            cells = [f'<td class="num" data-v="{cap["place"]}">{place}</td>',
                     f'<th scope="row"{title}>{escape(self.name(cap["id"]))}</th>',
                     f'<td data-v="{cap["input"].lower()}">{cap["input"]}</td>',
                     f'<td class="num" data-v="{cap["rank"]}">{cap["rank"]:.1f}</td>']
            for col in cols:
                fig = cap["figures"][col]
                words = BAND_WORDS[fig["band"]]
                extra = f' title="{words}"' if words else ""
                mark = f'<span class="vh"> ({words})</span>' if words else ""
                kind = "words" if col in WORDED else "num"      # a verdict in words may wrap; a number may not
                cells.append(f'<td class="{kind} band-{fig["band"]}" data-v="{fig["value"]}"{extra}>'
                             f'{escape(fig["text"])}{mark}</td>')
            body.append("<tr>" + "".join(cells) + "</tr>")
        return ('<div class="table-wrap results"><table class="sortable">\n<thead><tr>' + "".join(head)
                + "</tr></thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody></table></div>")

    def bands_table(self) -> str:
        """The fifteen figures with their bands, as the briefing states them, and where each band comes
        from in its authors' words (the report prints that beside twelve of them; for the other three
        devices.yml gives the measuring code's word, with this site's own words in square brackets)."""
        if len(self.bands) != len(self.measures):
            raise RenderError("the briefing's table of bands is missing (run tools/sitegen/eval_extract.py)")
        stated = self.devices.get("band_sources", {})
        rows = []
        for m, (_, meaning, good, warn) in zip(self.measures, self.bands):
            printed = re.match(r".*?: good .*?, warn .*? \((.*)\)$", m["band"])
            source = printed.group(1) if printed else stated.get(m["id"], "")
            rows.append(f"<tr><th scope=\"row\">{escape(NAMES[m['id']])}</th><td>{escape(meaning)}</td>"
                        f"<td>{escape(good)}</td><td>{escape(warn)}</td><td>{escape(source)}</td></tr>")
        return ('<div class="table-wrap"><table>\n<thead><tr><th scope="col">Figure</th><th scope="col">What it '
                'is</th><th scope="col">Good</th><th scope="col">Warning</th><th scope="col">Where the band '
                'comes from</th></tr></thead>\n<tbody>\n' + "\n".join(rows)
                + "\n</tbody></table></div>\n"
                '<p class="table-note">The last column is in the words of the measuring project. Words in '
                'square brackets are this site\'s.</p>')

    def settings_table(self) -> str:
        rows = []
        seen = set()
        for cap in sorted(self.captures, key=lambda c: c["device"]):
            if cap["device"] in seen or not self.settings(cap["id"]):
                continue
            seen.add(cap["device"])
            rows.append(f'<tr><th scope="row">{escape(self.name(cap["id"]))}</th>'
                        f'<td>{escape(self.settings(cap["id"]))}</td></tr>')
        return ('<div class="table-wrap"><table>\n<thead><tr><th scope="col">Device in the tables</th>'
                '<th scope="col">Settings</th></tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>")

    def devices_table(self) -> str:
        """Each name in the tables with the maker and model its owner gives, in the order of the names."""
        rows = []
        for label, shown in self.devices["names"].items():
            stated = self._model(label)
            model = escape(stated["model"]) if stated["model"] else "<em>to be confirmed</em>"
            rows.append(f'<tr><th scope="row">{escape(shown)}</th><td>{escape(stated["maker"])}</td>'
                        f'<td>{model}</td><td>{escape(stated.get("note", ""))}</td></tr>')
        return ('<div class="table-wrap"><table>\n<thead><tr><th scope="col">Name in the tables</th>'
                '<th scope="col">Maker</th><th scope="col">Model</th><th scope="col">What its owner adds</th>'
                '</tr></thead>\n<tbody>\n' + "\n".join(rows) + "\n</tbody></table></div>")

    def positions_table(self) -> str:
        """Where the chart was found, for every capture in which it is not exactly in place and whole."""
        moved = sorted((cap for cap in self.captures if cap["position"] != "in place, whole"),
                       key=lambda cap: (self.name(cap["id"]).lower(), cap["input"].lower()))
        rows = [f'<tr><th scope="row">{escape(self.name(cap["id"]))}</th><td>{cap["input"]}</td>'
                f'<td>{escape(cap["position"])}</td></tr>' for cap in moved]
        return ('<div class="table-wrap"><table>\n<thead><tr><th scope="col">Device</th><th scope="col">Input</th>'
                '<th scope="col">What the report found</th></tr></thead>\n<tbody>\n' + "\n".join(rows)
                + "\n</tbody></table></div>")

    # ---- pictures -------------------------------------------------------------------

    def crops(self, kind: str, ids: list[str], ctx: Context, label: str = "", caption: str = "",
              scale: float = 2.0) -> str:
        if kind not in CROPS:
            raise RenderError(f"no kind of crop called {kind!r} (there are: {', '.join(CROPS)})")
        folder = "frames" if kind == "frame" else "crops"
        blocks = []
        for cap_id in ids:
            cap = self.capture(cap_id)
            stem = cap_id.replace("/", "_")
            name = f"{stem}.png" if kind == "frame" else f"{stem}_{kind}.png"
            path = self.media / folder / name
            if not path.exists():
                raise RenderError(f"the picture {folder}/{name} is not on the share (run tools/sitegen/eval_extract.py)")
            out_rel = f"assets/img/evaluation/{folder}/{name}"
            ctx.assets.append((path, out_rel))
            with Image.open(path) as picture:
                w, h = picture.width, picture.height
            alt = f"{CROPS[kind].capitalize()} as recorded through the {self.name(cap_id)}, {cap['input']} input"
            under = f'<span class="crop-name">{escape(self.name(cap_id))}</span> ' \
                    f'<span class="crop-input">{cap["input"]} in</span>'
            if label:
                under += f'<span class="crop-fig">{escape(NAMES.get(label, label))}: ' \
                         f'{escape(self.figure(cap_id, label))}</span>'
            blocks.append(f'<div class="crop"><img src="{escape(ctx.link_to(out_rel))}" width="{round(w * scale)}" '
                          f'height="{round(h * scale)}" alt="{escape(alt, quote=True)}" loading="lazy">'
                          f'<div class="crop-under">{under}</div></div>')
        cap_html = f"<figcaption>{caption}</figcaption>" if caption else ""
        return f'<figure class="crops crops-{kind}"><div class="crop-row">{"".join(blocks)}</div>{cap_html}</figure>'

    def examples(self, unit: str, ctx: Context, caption: str = "") -> str:
        """The report's own drawings of one unit: the ideal chart with a known amount of a fault put on it."""
        if unit not in self.explain:
            raise RenderError(f"there are no examples called {unit!r} (there are: {', '.join(self.explain)})")
        entry = self.explain[unit]
        blocks = []
        for picture in entry["pictures"]:
            path = self.media / "explain" / picture["file"]
            if not path.exists():
                raise RenderError(f"the picture explain/{picture['file']} is not on the share "
                                  "(run tools/sitegen/eval_extract.py)")
            out_rel = f"assets/img/evaluation/explain/{picture['file']}"
            ctx.assets.append((path, out_rel))
            with Image.open(path) as image:
                w, h = image.width, image.height
            alt = f"{entry['title']}: {picture['label']} (drawn from the ideal chart, not recorded)"
            blocks.append(f'<div class="crop"><img src="{escape(ctx.link_to(out_rel))}" width="{w}" height="{h}" '
                          f'alt="{escape(alt, quote=True)}" loading="lazy">'
                          f'<div class="crop-under">{escape(picture["label"])}</div></div>')
        cap_html = f"<figcaption>{caption}</figcaption>" if caption else ""
        return (f'<figure class="crops examples"><div class="crop-row" style="--n:{len(blocks)}">'
                f'{"".join(blocks)}</div>{cap_html}</figure>')

    def data_link(self, ctx: Context, words: str) -> str:
        """A link to the figures themselves, published with the site as one file."""
        if self.folder is None:
            raise RenderError("the evaluation was not loaded from a folder, so it has no file to offer")
        out_rel = f"data/{REPORT}/captures.json"
        ctx.assets.append((self.folder / "captures.json", out_rel))
        return f'<a href="{escape(ctx.link_to(out_rel))}">{escape(words or "the figures as a data file")}</a>'

    def overview(self, ctx: Context, caption: str = "") -> str:
        """One whole frame, small, with a number beside each part of the chart and the parts named below."""
        path = self.media / "overview.png"
        if not path.exists():
            raise RenderError("the picture overview.png is not on the share (run tools/sitegen/eval_extract.py)")
        out_rel = "assets/img/evaluation/overview.png"
        ctx.assets.append((path, out_rel))
        with Image.open(path) as picture:
            w, h = picture.width, picture.height
        pins = "".join(f'<span class="pin" aria-hidden="true" style="left:{x * 100:.1f}%;top:{y * 100:.1f}%">{n}</span>'
                       for n, (_, places) in enumerate(PARTS, start=1) for x, y in places)
        key = "".join(f"<li>{escape(name)}</li>" for name, _ in PARTS)
        cap_html = f"<figcaption>{caption}</figcaption>" if caption else ""
        return (f'<figure class="overview"><div class="overview-picture">'
                f'<img src="{escape(ctx.link_to(out_rel))}" width="{w}" height="{h}" '
                f'alt="The whole test chart in one recorded frame, with a number beside each part that is measured">'
                f'{pins}</div><ol class="overview-key">{key}</ol>{cap_html}</figure>')

    # ---- placeholders ---------------------------------------------------------------

    def shortcodes(self) -> dict[str, Shortcode]:
        def split(args: list[str]) -> tuple[list[str], dict[str, str]]:
            plain = [a for a in args if "=" not in a or a.startswith("=")]
            named = dict(a.split("=", 1) for a in args if "=" in a and not a.startswith("="))
            return plain, named

        def m(args: list[str], ctx: Context) -> str:
            if len(args) < 2:
                raise RenderError(f"{ctx.page.id}: {{{{m}}}} needs a capture and a figure")
            return escape(self.figure(args[0], args[1], args[2] if len(args) > 2 else ""))

        def results(args: list[str], ctx: Context) -> str:
            _, named = split(args)
            cols = named["cols"].split(",") if named.get("cols") else None
            return self.results_table(named.get("rows", "all"), cols)

        def crops(args: list[str], ctx: Context) -> str:
            plain, named = split(args)
            if len(plain) < 2:
                raise RenderError(f"{ctx.page.id}: {{{{crops}}}} needs a kind and at least one capture")
            return self.crops(plain[0], plain[1:], ctx, named.get("label", ""), named.get("caption", ""),
                              float(named.get("scale", 2)))

        def span(args: list[str], ctx: Context) -> str:
            plain, named = split(args)
            if not plain:
                raise RenderError("{{span}} needs a figure, then captures or rows=")
            ids = plain[1:] or [c["id"] for c in self._rows(named.get("rows", "all"))]
            left_out = [i.strip() for i in named.get("not", "").split(",") if i.strip()]
            for cap_id in left_out:
                self.capture(cap_id)
            return escape(self.span(plain[0], [i for i in ids if i not in left_out]))

        def chart(args: list[str], ctx: Context) -> str:
            plain, named = split(args)
            return charts.shortcode(self, plain, named)

        def count(args: list[str], ctx: Context) -> str:
            plain, named = split(args)
            if len(plain) != 2:
                raise RenderError("{{count}} needs a figure and a band or the figure's printed words")
            return self.count(plain[0], plain[1], named.get("rows", "all"))

        def devices(args: list[str], ctx: Context) -> str:
            if ctx is not None:
                ctx.todos.extend(self.open_models())
            return self.devices_table()

        return {"m": m, "results": results, "crops": crops, "chart": chart, "span": span, "count": count,
                "devices": devices,
                "bands": lambda args, ctx: self.bands_table(),
                "positions": lambda args, ctx: self.positions_table(),
                "data": lambda args, ctx: self.data_link(ctx, " ".join(split(args)[0])),
                "examples": lambda args, ctx: self.examples(split(args)[0][0] if split(args)[0] else "", ctx,
                                                            split(args)[1].get("caption", "")),
                "overview": lambda args, ctx: self.overview(ctx, split(args)[1].get("caption", "")),
                "settings": lambda args, ctx: self.settings_table()}
