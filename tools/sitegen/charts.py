"""The evaluation's charts, drawn when the site is built.

Two kinds, both from site/data/<report>/captures.json and nothing else:

    response(ev, panels)     luma response against frequency, one line for each capture;
                             several panels share one scale and one legend
    false_color(ev, rows)    false color on the still and the moving pattern, a row for each capture

Under every chart is a table of the same numbers, so nothing can be read only
from a picture. Colors are three slots of a palette checked for color-blind
separation on this site's two surfaces (site.css: --series-1 to --series-3);
a plot never carries more than three lines.
"""

from __future__ import annotations

import json
import math
from html import escape

from .render import RenderError

# One panel's geometry, in the units of its viewBox. Shown at this size on a
# wide screen and scaled down on a narrow one, so type is set for the smaller.
W, H = 440, 300
LEFT, RIGHT, TOP, BOTTOM = 48, 14, 30, 42
X0, X1 = LEFT, W - RIGHT
Y0, Y1 = TOP, H - BOTTOM
F_LO, F_HI = 1.5, 5.5                       # MHz: the span of the chart's frequency wedge
SUBCARRIER, LIMIT = 3.579545, 4.2           # MHz
MOST_LINES = 3
GROUPS = {"3D (frame) comb": "Frame comb", "2D (line) comb": "Line comb", "notch filter": "Notch filter",
          "no composite decoding seen": "No composite decoding seen"}


def _minus(text: str) -> str:
    return text.replace("-", "−")


def _db(value: float) -> str:
    return _minus(f"{value:+.1f}")


def _series_name(ev, cap_id: str) -> str:
    return f"{ev.name(cap_id)}, {ev.capture(cap_id)['input']} in".replace("composite in", "composite in")


def _scale(lowest: float) -> tuple[float, float, int]:
    """The bottom and top of the dB scale and the step between its ticks."""
    if lowest >= -9:
        return -9.0, 3.0, 3
    step = 6 if lowest >= -30 else 12
    return math.floor(lowest / step) * step, 3.0, step


def _x(mhz: float) -> float:
    return X0 + (mhz - F_LO) / (F_HI - F_LO) * (X1 - X0)


def _panel(series: list[dict], lo: float, hi: float, step: int, label: str) -> str:
    def y(db: float) -> float:
        return Y0 + (hi - db) / (hi - lo) * (Y1 - Y0)

    out = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" tabindex="0" '
           f'aria-label="{escape(label, quote=True)}" data-chart="{escape(json.dumps(_hover(series, lo, hi)), quote=True)}">']
    # grid and axes: hairlines, with the 0 dB line a shade stronger
    tick = math.ceil(lo / step) * step
    while tick <= hi + 1e-9:
        cls = "grid zero" if tick == 0 else "grid"
        out.append(f'<line class="{cls}" x1="{X0}" x2="{X1}" y1="{y(tick):.1f}" y2="{y(tick):.1f}"/>')
        out.append(f'<text class="tick-y" x="{X0 - 7}" y="{y(tick) + 4.5:.1f}" text-anchor="end">'
                   f'{_minus(str(int(tick)))}</text>')
        tick += step
    for mhz in (2, 3, 4, 5):
        out.append(f'<line class="tick" x1="{_x(mhz):.1f}" x2="{_x(mhz):.1f}" y1="{Y1}" y2="{Y1 + 5}"/>')
        out.append(f'<text class="tick-x" x="{_x(mhz):.1f}" y="{Y1 + 19}" text-anchor="middle">{mhz}</text>')
    out.append(f'<line class="axis" x1="{X0}" x2="{X1}" y1="{Y1}" y2="{Y1}"/>')
    out.append(f'<text class="axis-title" x="{(X0 + X1) / 2:.1f}" y="{H - 6}" text-anchor="middle">'
               f'Frequency of the detail, MHz</text>')
    out.append(f'<text class="axis-title" x="2" y="{TOP - 12}">Response, dB</text>')
    # reference lines, each ending in its name and number
    out.append(f'<line class="ref" x1="{_x(SUBCARRIER):.1f}" x2="{_x(SUBCARRIER):.1f}" y1="{Y0 - 6}" y2="{Y1}"/>')
    out.append(f'<text class="ref-label" x="{_x(SUBCARRIER) + 2:.1f}" y="{TOP - 12}" text-anchor="end">'
               f'color ripple, 3.58</text>')
    out.append(f'<line class="ref" x1="{_x(LIMIT):.1f}" x2="{_x(LIMIT):.1f}" y1="{Y0 - 6}" y2="{Y1}"/>')
    out.append(f'<text class="ref-label" x="{_x(LIMIT) - 2:.1f}" y="{TOP - 12}">4.2, broadcast limit</text>')
    if lo < -6 < hi:   # named in the legend, where no line can run over the words
        out.append(f'<line class="ref" x1="{X0}" x2="{X1}" y1="{y(-6):.1f}" y2="{y(-6):.1f}"/>')
    # the lines themselves, drawn last so they sit on top
    for s in series:
        d = " ".join(f"{'M' if i == 0 else 'L'}{_x(mhz):.1f},{y(max(db, lo)):.1f}"
                     for i, (mhz, db) in enumerate(s["points"]))
        out.append(f'<path class="series {s["cls"]}" d="{d}"/>')
    # one direct label: the deepest point, if any line falls below half amplitude
    deepest = min(((db, mhz, s) for s in series for mhz, db in s["points"]), key=lambda t: t[0])
    if deepest[0] < -6:
        db, mhz, s = deepest
        px, py = _x(mhz), y(max(db, lo))
        right = px + 150 < X1
        out.append(f'<circle class="dot {s["cls"]}" cx="{px:.1f}" cy="{py:.1f}" r="4"/>')
        out.append(f'<text class="point-label halo" x="{px + (9 if right else -9):.1f}" y="{py - 2:.1f}" '
                   f'text-anchor="{"start" if right else "end"}">{_db(db)} dB at {mhz:.2f} MHz</text>')
    # what follows the pointer: a hairline and a dot on each line
    out.append(f'<line class="crosshair" x1="0" x2="0" y1="{Y0}" y2="{Y1}" visibility="hidden"/>')
    for s in series:
        out.append(f'<circle class="dot follow {s["cls"]}" r="4" visibility="hidden"/>')
    out.append("</svg>")
    return "".join(out)


def _hover(series: list[dict], lo: float, hi: float) -> dict:
    return {"w": W, "x0": X0, "x1": X1, "y0": Y0, "y1": Y1, "min": F_LO, "max": F_HI, "lo": lo, "hi": hi,
            "series": [{"name": s["name"], "cls": s["cls"], "points": s["points"]} for s in series]}


def _curve(ev, cap_id: str) -> list[list[float]]:
    return ev.capture(cap_id)["detail"]["curve"]


def response(ev, panels: list[list[str]], names: list[str] | None = None, titles: list[str] | None = None,
             caption: str = "", ctx=None) -> str:
    """Luma response against frequency. Each panel is a list of captures; `names` renames the lines
    (the first line of every panel gets the first name, and with it the first color)."""
    if not panels or not all(panels):
        raise RenderError("a response chart needs at least one capture in each panel")
    most = max(len(p) for p in panels)
    if most > MOST_LINES:
        raise RenderError(f"a plot carries at most three lines (asked for {most}): use more panels")
    if names and len(names) < most:
        raise RenderError("a response chart was given fewer names than it has lines")
    if titles and len(titles) != len(panels):
        raise RenderError("a response chart needs one title for each panel")
    if len(panels) > 1 and not names and any(len(p) > 1 for p in panels):
        raise RenderError("a chart of several panels needs names= so that a color means one thing throughout")
    built = []
    for panel in panels:
        first = _curve(ev, panel[0])
        series = []
        for i, cap_id in enumerate(panel):
            curve = _curve(ev, cap_id)
            if len(curve) != len(first) or any(abs(a[0] - b[0]) > 0.01 for a, b in zip(curve, first)):
                raise RenderError(f"{cap_id}: its response was measured at other frequencies than {panel[0]}")
            series.append({"id": cap_id, "name": names[i] if names else _series_name(ev, cap_id),
                           "full": _series_name(ev, cap_id), "cls": f"s{i + 1}",
                           "points": [[round(mhz, 3), round(db, 2)] for mhz, db in curve]})
        built.append(series)
    lowest = min(db for series in built for s in series for _, db in s["points"])
    lo, hi, step = _scale(lowest)

    legend_from = max(built, key=len)
    # An entry is a row of two parts, its key and its words. The words stay one part whatever is marked in them.
    legend = "".join(f'<li><span class="key {s["cls"]}"></span>'
                     f'<span class="legend-words">{ev.tipped(s["name"], ctx, focus=True)}</span></li>'
                     for s in legend_from)
    if lo < -6 < hi:
        legend += '<li><span class="key ref"></span><span class="legend-words">half amplitude, −6 dB</span></li>'
    blocks, tables = [], []
    for n, series in enumerate(built):
        title = titles[n] if titles else ""
        low = min(((db, mhz, s) for s in series for mhz, db in s["points"]), key=lambda t: t[0])
        label = (f"Line chart{' for the ' + title if title else ''}: how much of a detail's brightness comes "
                 f"through, in dB, against its frequency from {F_LO:g} to {F_HI:g} MHz, for "
                 + "; ".join(s["full"] if not names else f"{s['name']} ({s['full']})" for s in series)
                 + f". The lowest point is {_db(low[0])} dB at {low[1]:.2f} MHz ({low[2]['name']}). "
                 "The table under the chart has every point.")
        head = f'<div class="chart-panel-title">{ev.tipped(title, ctx)}</div>' if title else ""
        blocks.append(f'<div class="chart-panel">{head}{_panel(series, lo, hi, step, label)}</div>')
        cols = "".join(f'<th scope="col">{escape(s["name"] if names else s["full"])}, dB</th>' for s in series)
        rows = "".join(
            f'<tr><th scope="row">{series[0]["points"][i][0]:.2f}</th>'
            + "".join(f'<td class="num">{_db(_curve(ev, s["id"])[i][1])}</td>' for s in series) + "</tr>"
            for i in range(len(series[0]["points"])))
        cap = f"<caption>{escape(title)}</caption>" if title else ""
        tables.append(f'<div class="table-wrap"><table>{cap}<thead><tr><th scope="col">MHz</th>{cols}</tr></thead>'
                      f"<tbody>{rows}</tbody></table></div>")
    fig = f"<figcaption>{ev.tipped(caption, ctx)}</figcaption>" if caption else ""
    return (f'<figure class="chart chart-response panels-{min(len(panels), 2)}"><ul class="chart-legend">{legend}</ul>'
            f'<div class="chart-panels">{"".join(blocks)}</div>'
            f'<details class="chart-data"><summary>The numbers in this chart</summary>{"".join(tables)}</details>'
            f"{fig}</figure>")


def false_color(ev, rows: str = "composite", caption: str = "", ctx=None) -> str:
    """False color on the still and on the moving pattern, a row for each capture, grouped by
    the kind of decoder the report inferred."""
    caps = ev._rows(rows)
    if not caps:
        raise RenderError("a false-color chart needs at least one capture")
    order = list(GROUPS) + sorted({c["detail"]["decoder_guess"] for c in caps} - set(GROUPS))
    ticks = "".join(f'<span style="left:{t}%">{t}%</span>' for t in (0, 25, 50, 75, 100))
    out = ['<div class="dot-rows">',
           f'<div class="dot-axis" aria-hidden="true"><span class="row-name"></span>'
           f'<span class="track ticks">{ticks}</span></div>']
    table = []
    for guess in order:
        group = sorted((c for c in caps if c["detail"]["decoder_guess"] == guess),
                       key=lambda c: (c["figures"]["cc_still"]["value"], c["figures"]["cc_moving"]["value"]))
        if not group:
            continue
        name = GROUPS.get(guess, guess)
        out.append(f'<div class="group">{escape(name)}</div>')
        for cap in group:
            still, moving = cap["figures"]["cc_still"], cap["figures"]["cc_moving"]
            a, b = sorted((float(still["value"]), float(moving["value"])))
            shown = ev.name(cap["id"]) + ("" if rows in ("composite", "svideo") else f", {cap['input']} in")
            setting = ev.settings(cap["id"])
            tip = {"head": shown, "note": setting, "rows": [["mark-still", still["text"], "still pattern"],
                                                            ["mark-moving", moving["text"], "moving pattern"]]}
            out.append(
                f'<div class="row" tabindex="0" data-tip="{escape(json.dumps(tip), quote=True)}">'
                f'<span class="row-name">{escape(shown)}</span>'
                f'<span class="track"><i class="span" style="left:{a:g}%;width:{b - a:g}%"></i>'
                f'<i class="mark-still" style="left:{float(still["value"]):g}%"></i>'
                f'<i class="mark-moving" style="left:{float(moving["value"]):g}%"></i></span>'
                f'<span class="vh">still pattern {escape(still["text"])}, moving pattern {escape(moving["text"])}'
                f"</span></div>")
            table.append(f'<tr><th scope="row">{ev.tipped(shown, ctx)}</th><td>{escape(setting)}</td><td>{escape(name)}</td>'
                         f'<td class="num">{escape(still["text"])}</td>'
                         f'<td class="num">{escape(moving["text"])}</td></tr>')
    out.append("</div>")
    legend = ('<ul class="chart-legend"><li><span class="key-dot mark-still"></span>Still pattern</li>'
              '<li><span class="key-dot mark-moving"></span>Moving pattern</li></ul>')
    note = ('<p class="chart-note">False color as a share of a fully saturated color. Rows are grouped by the '
            "kind of decoder the report inferred from these same figures; the grouping is a reading of the "
            "measurements, not a fact about the hardware.</p>")
    data = ('<details class="chart-data"><summary>The numbers in this chart</summary><div class="table-wrap"><table>'
            '<thead><tr><th scope="col">Device</th><th scope="col">Settings</th>'
            '<th scope="col">Decoder, as inferred</th>'
            '<th scope="col">Still</th><th scope="col">Moving</th></tr></thead>'
            f'<tbody>{"".join(table)}</tbody></table></div></details>')
    fig = f"<figcaption>{ev.tipped(caption, ctx)}</figcaption>" if caption else ""
    return f'<figure class="chart chart-dots">{legend}{"".join(out)}{note}{data}{fig}</figure>'


def shortcode(ev, args: list[str], named: dict[str, str], ctx=None) -> str:
    """{{chart response a b | c d names="x,y" titles="p,q" caption="..."}} or {{chart false-color rows=composite}}"""
    if not args:
        raise RenderError("{{chart}} needs a kind: response or false-color")
    kind, rest = args[0], args[1:]
    if kind == "response":
        panels: list[list[str]] = [[]]
        for arg in rest:
            if arg == "|":
                panels.append([])
            else:
                panels[-1].append(arg)
        split = lambda key: [v.strip() for v in named[key].split(",")] if named.get(key) else None  # noqa: E731
        return response(ev, panels, split("names"), split("titles"), named.get("caption", ""), ctx)
    if kind == "false-color":
        return false_color(ev, named.get("rows", "composite"), named.get("caption", ""), ctx)
    raise RenderError(f"no kind of chart called {kind!r} (there are: response, false-color)")
