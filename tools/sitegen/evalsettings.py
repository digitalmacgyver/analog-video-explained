"""The test chart recorded at settings that differ in one control: what each setting changes.

The page `blogs/evaluation/one_setting.md` types no figure. It writes

    {{setting cvbs_x50-combOff-tbcOff cc_still}}     one figure of one capture, as the report prints it
    {{changed FIRST SECOND luma_4p2}}                how far a figure moved between two captures that are one setting
                                                     apart, repeat each other, or differ in their source: "-9.92 dB"
    {{changed FIRST SECOND luma_4p2 size}}           the same without its sign
    {{one-setting x50:comb machhd:comb in=composite cols=cc_still,black}}   a row for each pair that differs in that setting
    {{gain NAME BESIDE}}                             the one gain that takes the brightness of BESIDE to that of NAME: "0.895";
                                                     with db "\u22120.96 dB", with step the nearest 0.2 dB, and with black
                                                     where that gain puts the black of BESIDE
    {{alike}}                                        how far each figure moves when nothing was changed
    {{playback}}                                     the signal played back, against the two captures of it sent directly
    {{setting-span cc_moving in=composite}}          the lowest and highest of a figure over the captures of one input
    {{setting-crops burst_300TVL NAME NAME label=cc_still say=comb caption="..."}}   pictures side by side
    {{setting-count pairs words}}                    captures, shown, more, pairs, repeats, frame-captures or frames

and the build fills each in from site/data/sw2_2026-12-25/settings.json, which `eval_extract.py --settings` copied
from the report of every capture. A capture goes by its file's name under sources/, without the words for the chart
and the generator. A setting is named by its mark in that name without its state (`comb` of `combOn`).
"""

from __future__ import annotations

import json
import math
import re
from html import escape
from pathlib import Path

from PIL import Image

from .evaldata import CROPS, NAMES, Evaluation, in_words
from .render import Context, RenderError, Shortcode

FOLDER = Path("site") / "data" / "sw2_2026-12-25"
UNITS = {"luma_4p2": (2, " dB"), "luma_gain": (2, "%"), "black": (2, " IRE"), "cc_still": (2, "%"), "cc_moving": (2, "%"),
         "diag_luma": (2, " dB"), "c_gain": (2, "%"), "hue": (2, "\u00b0"), "c_err": (2, "%"), "yc_delay": (1, " ns"),
         "ring": (2, "%"), "v300": (2, "%")}           # the figures whose change is a number
STATES = re.compile(r"(On|Off|Syn|Tbc|Normal|Extreme)$")


class Settings:
    def __init__(self, data: dict, ev: Evaluation, folder: Path | None = None):
        self.data, self.ev, self.folder = data, ev, folder
        self.captures = data["captures"]
        every = [*data["pairs"], *data["repeats"]["pairs"], *data["level_too"], *data["source"]]
        self._changes = {(pair["first"], pair["second"]): pair["changes"] for pair in every}

    @classmethod
    def load(cls, root: Path, ev: Evaluation) -> "Settings":
        folder = Path(root) / FOLDER
        return cls(json.loads((folder / "settings.json").read_text(encoding="utf-8")), ev, folder)

    # ---- one capture, one pair ------------------------------------------------------------

    def capture(self, name: str) -> dict:
        if name not in self.captures:
            raise RenderError(f"the report of every capture has none called {name!r}")
        return self.captures[name]

    def _measure(self, measure: str) -> str:
        if measure not in self.ev.measure_ids:
            raise RenderError(f"the evaluation has no measure called {measure!r}")
        return measure

    def stem(self, label: str, control: str) -> str:
        """The word for a control in a file name: `comb` for the Harris X50's "3D Comb Decoding"."""
        for mark, said in self.ev.devices["marks"][label].items():
            if said["control"] == control:
                return STATES.sub("", mark)
        raise RenderError(f"devices.yml has no mark for {control!r}")

    def word(self, label: str) -> str:
        """A device's word in the file names, read from the names themselves."""
        return next(re.sub(r"^redpitaya_", "", name).split("_")[1].split("-")[0]
                    for name, cap in self.captures.items() if cap["device"] == label)

    def cell(self, pair: dict, measure: str) -> str:
        """What a figure went from and to; 'same' where it moved no more than it does between the frames of one
        capture, or where both are printed alike."""
        change, noise = pair["changes"][measure], self.data["noise"][measure]
        texts = [self.capture(pair[which])["figures"][measure]["text"] for which in ("first", "second")]
        small = change["change"] is not None and noise is not None and abs(change["change"]) <= noise
        return "same" if small or texts[0] == texts[1] else " \u2192 ".join(texts)

    # ---- the shortcodes -------------------------------------------------------------------

    def _changed(self, args: list[str], ctx: Context) -> str:
        if len(args) not in (3, 4) or args[3:] not in ([], ["size"]):
            raise RenderError(f"{ctx.page.id}: {{{{changed}}}} needs two captures and a figure")
        first, second, measure = self.capture(args[0]) and args[0], self.capture(args[1]) and args[1], self._measure(args[2])
        if (first, second) not in self._changes:
            raise RenderError(f"{ctx.page.id}: {first} and {second} are not one setting apart, and the report does not compare them")
        text = self._changes[first, second][measure]["text"]
        return escape(text.lstrip("+\u2212") if args[3:] else text)

    def _gain(self, args: list[str], ctx: Context) -> str:
        """A linear gain, worked out from the distance from black to white in two recordings."""
        if len(args) not in (2, 3) or args[2:] not in ([], ["db"], ["step"], ["black"]):
            raise RenderError(f"{ctx.page.id}: {{{{gain}}}} needs two captures and then db, step, black or nothing")
        one, beside = self.capture(args[0]), self.capture(args[1])
        setting = lambda cap: dict(map(tuple, cap["settings"])).get("Analog pedestal in")
        if (one["device"], one["input"], setting(one)) != (beside["device"], beside["input"], setting(beside)):
            raise RenderError(f"{ctx.page.id}: {args[0]} and {args[1]} are not of one device, input and pedestal setting")
        span = lambda cap: 100 + cap["figures"]["luma_gain"]["value"]
        gain = span(one) / span(beside)
        decibels = 20 * math.log10(gain)
        signed = lambda value, places: f"{value:+.{places}f}".replace("-", "\u2212") if round(value, places) else f"{0:.{places}f}"
        if args[2:] == ["black"]:
            return signed(beside["figures"]["black"]["value"] * gain, 1) + " IRE"
        if args[2:] == ["step"]:                           # the unit's Contrast has steps of 0.2 dB
            return signed(round(decibels / 0.2) * 0.2, 1) + " dB"
        return signed(decibels, 2) + " dB" if args[2:] else f"{gain:.3f}"

    def _one_setting(self, args: list[str], ctx: Context) -> str:
        named = dict(arg.split("=", 1) for arg in args if "=" in arg)
        cols = [self._measure(col) for col in named.get("cols", "").split(",") if col]
        pairs = []
        for want in (arg for arg in args if "=" not in arg):
            word, _, stem = want.partition(":")
            found = [pair for pair in self.data["pairs"] if self.word(pair["device"]) == word
                     and self.stem(pair["device"], pair["control"]) == stem
                     and named.get("in", "").lower() in ("", self.captures[pair["first"]]["input"].lower())]
            if not found:
                raise RenderError(f"{ctx.page.id}: no pair of captures differs in {want!r}")
            pairs += found
        if not pairs or not cols:
            raise RenderError(f"{ctx.page.id}: {{{{one-setting}}}} needs a device:setting and cols=")
        both = "in" not in named and len({self.captures[pair["first"]]["input"] for pair in pairs}) > 1
        body, group = [], None
        for pair in pairs:
            cap = self.captures[pair["first"]]
            changed = (pair["device"], pair["control"], pair["from"], pair["to"])
            if changed != group:                           # a heading for each setting, over its pairs
                group = changed
                body.append(f'<tr class="group"><th scope="colgroup" colspan="{len(cols) + 1}">'
                            f'{self.ev.tipped(self.ev.unit(pair["device"]), ctx, focus=True)}. '
                            f'{escape(pair["control"])}: {escape(pair["from"])} \u2192 {escape(pair["to"])}</th></tr>')
            kept = "; ".join(f"{control}: {state}" for control, state in cap["settings"] if control != pair["control"])
            kept = (f'{cap["input"][0].upper()}{cap["input"][1:]}' + ("; " if kept else "") if both else "") + kept
            cells = [f'<th scope="row" class="kept">{escape(kept) or "no other setting is named"}</th>']
            for col in cols:
                words = self.cell(pair, col)
                cells.append('<td class="num quiet">same</td>' if words == "same" else f'<td class="num">{escape(words)}</td>')
            body.append("<tr>" + "".join(cells) + "</tr>")
        inputs = "" if both else f", {self.captures[pairs[0]['first']]['input']} input"
        return ('<div class="table-wrap"><table class="settings-pairs">\n'
                f'<caption>One setting changed at a time{inputs}: each figure before and after</caption>\n<thead><tr>'
                '<th scope="col">Kept the same</th>'
                + "".join(f'<th scope="col" class="num">{escape(self._head(col))}</th>' for col in cols)
                + "</tr></thead>\n<tbody>\n" + "\n".join(body) + "\n</tbody></table></div>")

    @staticmethod
    def _head(col: str) -> str:
        return NAMES[col][0].upper() + NAMES[col][1:]

    def _spread(self, value: float | None, col: str) -> str:
        places, unit = UNITS[col]
        return f"{value:.{places}f}{unit}"

    def _alike(self, args: list[str], ctx: Context) -> str:
        spreads = [self.data["frames"]["largest"], self.data["idle"]]

        def twice(col: str) -> str:
            """In the report's own words, which it rounded from the full figure: the ones a sentence quotes."""
            most = max(self.data["repeats"]["pairs"], key=lambda pair: abs(pair["changes"][col]["change"]))
            return escape(most["changes"][col]["text"].lstrip("+\u2212"))

        body = [f'<tr><th scope="row">{escape(NAMES[col])}</th>'
                + "".join(f'<td class="num">{self._spread(spread[col], col)}</td>' for spread in spreads)
                + f'<td class="num">{twice(col)}</td></tr>'
                for col in self.ev.measure_ids if col in UNITS]
        return ('<div class="table-wrap"><table class="settings-pairs">\n<caption>The most by which each figure differed where no '
                'setting that matters was changed</caption>\n<thead><tr><th scope="col">Figure</th>'
                '<th scope="col" class="num">Frames of one recording</th>'
                '<th scope="col" class="num">Idle comb off and on</th>'
                '<th scope="col" class="num">Same settings twice</th></tr></thead>\n<tbody>\n'
                + "\n".join(body) + "\n</tbody></table></div>")

    def _playback(self, args: list[str], ctx: Context) -> str:
        cols = [col for col in self.ev.measure_ids if col in UNITS]
        names = [source["first"] for source in self.data["source"]] + [self.data["source"][0]["second"]]
        pedestal = [dict(map(tuple, self.captures[name]["settings"]))["Analog pedestal in"].lower() for name in names[:2]]
        body = ["<tr>" + f'<th scope="row">{escape(NAMES[col])}</th>'
                + "".join(f'<td class="num">{escape(self.captures[name]["figures"][col]["text"])}</td>' for name in names) + "</tr>"
                for col in cols + ["clipping"]]
        return ('<div class="table-wrap"><table class="settings-pairs">\n<caption>The chart sent by its generator and played back from '
                'a recording, through the Snell &amp; Wilcox MACH HD, composite input</caption>\n<thead><tr>'
                '<th scope="col">Figure</th><th scope="col" class="num">Generator, pedestal ' + pedestal[0] + '</th>'
                '<th scope="col" class="num">Generator, pedestal ' + pedestal[1] + '</th><th scope="col" class="num">Played back</th></tr></thead>\n<tbody>\n'
                + "\n".join(body) + "\n</tbody></table></div>")

    def _span(self, args: list[str], ctx: Context) -> str:
        named = dict(arg.split("=", 1) for arg in args if "=" in arg)
        plain = [arg for arg in args if "=" not in arg]
        found = [cap["figures"][self._measure(plain[0])] for name, cap in self.captures.items()
                 if (not plain[1:] or name in plain[1:]) and named.get("in", "").lower() in ("", cap["input"].lower())]
        if not found or len(found) < len(plain[1:]):
            raise RenderError(f"{ctx.page.id}: {{{{setting-span}}}} found no such captures")
        low, high = min(found, key=lambda fig: fig["value"]), max(found, key=lambda fig: fig["value"])
        return escape(low["text"] if low["text"] == high["text"] else f'{low["text"]} to {high["text"]}')

    def _crops(self, args: list[str], ctx: Context) -> str:
        named = dict(arg.split("=", 1) for arg in args if "=" in arg)
        kind, *names = [arg for arg in args if "=" not in arg]
        if kind not in CROPS or not names:
            raise RenderError(f"{ctx.page.id}: {{{{setting-crops}}}} needs a kind of picture and captures")
        blocks, scale, say = [], float(named.get("scale", 1.25)), [s for s in named.get("say", "").split(",") if s]
        for name in names:
            cap = self.capture(name)
            path = self.ev.media / "by_setting" / f"{name}_{kind}.png"
            if not path.exists():
                raise RenderError(f"the picture {path.name} is not on the share (run tools/sitegen/eval_extract.py --settings)")
            out = f"assets/img/evaluation/by_setting/{path.name}"
            ctx.assets.append((path, out))
            with Image.open(path) as picture:
                width, height = picture.width, picture.height
            unit = self.ev.unit(cap["device"])
            told = "; ".join(f"{control}: {state}" for control, state in cap["settings"]
                             if not say or self.stem(cap["device"], control) in say)
            told += " (second recording)" if name.endswith("_take2") else ""
            alt = f"{CROPS[kind].capitalize()} as recorded through the {unit}, {cap['input']} input, {told}"
            under = f'<span class="crop-name">{self.ev.tipped(unit, ctx, focus=True)}</span> <span class="crop-input">{escape(told)}</span>'
            if named.get("label"):
                label = self._measure(named["label"])
                under += f' <span class="crop-fig">{escape(NAMES[label])}: {escape(cap["figures"][label]["text"])}</span>'
            blocks.append(f'<div class="crop"><img src="{escape(ctx.link_to(out))}" width="{round(width * scale)}" '
                          f'height="{round(height * scale)}" alt="{escape(alt, quote=True)}" loading="lazy">'
                          f'<div class="crop-under" style="max-width:{max(round(width * scale), 170)}px">{under}</div></div>')
        caption = f"<figcaption>{self.ev.tipped(named['caption'], ctx)}</figcaption>" if named.get("caption") else ""
        return f'<figure class="crops crops-{kind}"><div class="crop-row">{"".join(blocks)}</div>{caption}</figure>'

    def _count(self, args: list[str], ctx: Context) -> str:
        shown = sum(1 for cap in self.captures.values() if cap["site"])
        counts = {"captures": len(self.captures), "shown": shown, "more": len(self.captures) - shown,
                  "pairs": len(self.data["pairs"]), "repeats": len(self.data["repeats"]["pairs"]),
                  "frame-captures": self.data["frames"]["captures"], "frames": self.data["frames"]["each"]}
        if not args or args[0] not in counts:
            raise RenderError(f"{ctx.page.id}: {{{{setting-count}}}} counts one of {', '.join(counts)}")
        words = in_words(counts[args[0]]) if "words" in args else str(counts[args[0]])
        return words.capitalize() if "capital" in args else words

    def _data(self, args: list[str], ctx: Context) -> str:
        out = "data/sw2_2026-12-25/settings.json"
        ctx.assets.append((self.folder / "settings.json", out))
        return f'<a href="{escape(ctx.link_to(out))}">{escape(" ".join(args))}</a>'

    def shortcodes(self) -> dict[str, Shortcode]:
        def figure(args: list[str], ctx: Context) -> str:
            if len(args) != 2:
                raise RenderError(f"{ctx.page.id}: {{{{setting}}}} needs a capture and a figure")
            return escape(self.capture(args[0])["figures"][self._measure(args[1])]["text"])

        return {"setting": figure, "changed": self._changed, "gain": self._gain, "one-setting": self._one_setting, "alike": self._alike,
                "playback": self._playback, "setting-span": self._span, "setting-crops": self._crops,
                "setting-count": self._count, "setting-data": self._data}
