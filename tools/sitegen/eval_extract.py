"""Copies the processor evaluation's figures into the repo, and its pictures onto the share.

Run once per report (it needs the share):

    ./venv/bin/python tools/sitegen/eval_extract.py

It reads the report made by the video-compare tools
(/wintmp/analog_video/tp_compare/sw2_report_2026-12-20/report-02.html):
its at-a-glance table, the scoreboard, and each capture's
measurement file. It writes

    site/data/sw2_2026-12-20/captures.json      every figure the articles use (no local paths)
    site/data/sw2_2026-12-20/briefing_table.md  the results table of the co-agent's briefing, as a cross-check
    /wintmp/analog_video/blog/evaluation/crops/   the report's picture crops, renamed by capture
    /wintmp/analog_video/blog/evaluation/frames/  frame 60 of each capture, whole

With --index it writes only

    site/data/sw2_2026-12-20/device_index.md    each recording's file name with its device's maker and model
                                                and the settings its name records, spelled out

from the record of the recordings (sources/source-history.csv) and devices.yml; run it after changing a
maker or model there, or renaming a recording.

With --settings it writes only

    site/data/sw2_2026-12-25/settings.json      every capture of the chart, with the comparisons between them
                                                (one setting apart, the same settings twice)
    /wintmp/analog_video/blog/evaluation/by_setting/   the crops that the page on one setting at a time shows

from the report of all the captures (tp_compare/sw2_report_all, 2026-12-25), whose data files name each
capture as its file under sources/ is named. The 34 of captures.json are among them, and it stops if a
figure of theirs is not the same in both.

Figures in the articles are looked up in captures.json by name; none is typed.
"""

from __future__ import annotations

import csv
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from bs4 import BeautifulSoup

# Two reports of one day were put into this folder on 2026-12-25. `report-02.html` is the one of the 35
# captures (it was `processor_compare/sw2_report_2026-12-20/report.html`); `report.html` is of another set.
REPORT = Path("/wintmp/analog_video/tp_compare/sw2_report_2026-12-20")
PAGE = REPORT / "report-02.html"
BRIEFING = REPORT.parent / "VIDEO_COMPARE_SUMMARY.md"      # not there since that day; its two tables are in DATA
# The captures were in a folder of this name when the report was made. The record of the move has their names now.
CAPTURES_WERE_IN = "/tp_compare/processor_compare/"
HISTORY = Path("/wintmp/analog_video/sources/source-history.csv")
SHARE = Path("/wintmp/analog_video/blog/evaluation")
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "site" / "data" / "sw2_2026-12-20"

# The report of every capture, made for this site on 2026-12-25 (sources/TEST_PATTERN_DATA_NEEDED.md)
EVERY = REPORT.parent / "sw2_report_all"
SETTINGS = ROOT / "site" / "data" / "sw2_2026-12-25"
SETTING_CROPS = ["overview_burst_300TVL", "overview_levels", "wedge"]

# The fifteen columns of the at-a-glance table, in order, by the names the articles use.
MEASURES = ["luma_m6db", "luma_4p2", "luma_gain", "black", "clipping", "cc_still", "cc_moving", "diag_luma",
            "c_gain", "hue", "c_err", "c_m3db", "yc_delay", "ring", "v300"]
GROUPS = ["Luma resolution"] * 2 + ["Luma levels"] * 3 + ["Y/C separation"] * 3 + ["Color"] * 3 \
    + ["Chroma"] * 2 + ["Transient"] + ["Vertical"]
BANDS = {"g-good": "good", "g-warn": "warn", "g-bad": "out"}
CROP_KINDS = ["wedge", "overview_radial", "overview_levels", "overview_chroma_bursts", "overview_pulses",
              "overview_vertical", "overview_burst_3p58", "overview_burst_300TVL", "overview_burst_400TVL"]
FRAME = 60
OVERVIEW_OF = "snell-iq/svideo"     # the capture whose frame is shown small on "The test"
OVERVIEW_SIZE = (560, 416)          # a 720 by 486 frame as a screen shows it (its pixels are narrower than tall)
ZONE_FIELD = (184, 112, 540, 378)   # the chart's open center in a 720 by 486 frame: where the zone plate travels
ZONE_SIZE = (176, 160)              # the plate with a little room round it


def capture_id(device: str, signal: str) -> str:
    """'Leitch-X75 (2)', 'composite' -> 'leitch-x75-2/composite'."""
    name = re.sub(r"[^a-z0-9]+", "-", device.lower()).strip("-")
    return f"{name}/{'svideo' if signal.lower().startswith('s') else 'composite'}"


def _text(cell) -> str:
    return cell.get_text("", strip=True)


def _unmarked(text: str) -> str:
    return re.sub(r"^[✓▲✕]\s*", "", text).strip()


def first_sentence(title: str) -> str:
    """A column's hover title is its meaning, then its band: the meaning is the first sentence."""
    return title.split(". ")[0].rstrip(".") + "."


def glance_table(report_html: Path) -> tuple[list[dict], list[dict]]:
    """The fifteen measures and the 35 rows of the report's first table."""
    head = report_html.open(encoding="utf-8", errors="replace").read(400_000)
    start = head.find('<table class="data glance sortable">')
    table = BeautifulSoup(head[start:head.find("</table>", start) + 8], "html.parser")
    rows = table.find_all("tr")
    heads = [th for th in rows[1].find_all("th")]
    measures = []
    for mid, group, th in zip(MEASURES, GROUPS, heads, strict=True):
        title = th.get("title", "")
        band = re.search(r"\. ([^.]*?: good .*)$", title)
        measures.append({"id": mid, "group": group, "column": _text(th), "meaning": first_sentence(title),
                         "band": band.group(1) if band else ""})
    captures = []
    body = rows[2:]
    for row, notes in zip(body[0::2], body[1::2], strict=True):
        cells = row.find_all(["th", "td"])
        device, signal = _text(cells[0]), _text(cells[1])
        key = capture_id(cells[0]["data-v"], cells[1]["data-v"])
        figures = {}
        for mid, cell in zip(MEASURES, cells[3:18], strict=True):
            band = next(BANDS[c] for c in cell.get("class", []) if c in BANDS)
            text = _unmarked(_text(cell))
            fig = {"text": re.sub(r"\s*\(.*TVL\)$", "", text), "value": float(cell["data-v"]), "band": band}
            tvl = re.search(r"\((.*TVL)\)$", text)
            if tvl:
                fig["tvl"] = tvl.group(1)
            figures[mid] = fig
        captures.append({
            "id": key,
            "device": device,
            "input": "S-Video" if signal.lower().startswith("s") else "composite",
            "settings_in_file_name": cells[0].get("title", ""),
            "rank": round(float(cells[2]["data-v"]), 4),
            "capture": cells[18]["data-v"],
            "notes": re.sub(r"^Notes\s*", "", notes.get_text(" ", strip=True)),
            "figures": figures,
        })
    return measures, captures


def scoreboard(path: Path) -> dict[str, dict]:
    """Precise Rank and picture position of each capture, from the one-table summary."""
    table = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").find("table")
    out = {}
    for row in table.find_all("tr")[1:]:
        cells = row.find_all(["th", "td"])
        out[capture_id(cells[1]["data-v"], cells[2]["data-v"])] = {
            "rank": float(cells[3]["data-v"]),
            "position": cells[8].get_text(" ", strip=True),
        }
    return out


def _find_json(report: Path, capture: str) -> Path:
    wanted = f"tpgsw2_{capture}_stage2.json"
    for path in report.glob("*_stage2.json"):
        if path.name.lower() == wanted:
            return path
    raise FileNotFoundError(f"no measurement file for {capture}")


def details(path: Path) -> dict:
    """What the articles use from one capture's measurement file, rounded, with nothing local in it."""
    d = json.loads(path.read_text())
    res, yc, raster = d["resolution"], d["yc_separation"], d["_meta"]["raster"]
    out = {
        "frame": d["_meta"]["frame_index"],
        "curve": [[round(p["mhz"], 3), round(p["response_db"], 2)] for p in res["curve"]],
        "response_at": {k: round(v["response_db"], 2) for k, v in res["response_at"].items()},
        "decoder_guess": d["decoder_class"]["label"],
        "raster": {k: raster[k] for k in ("shift_y_lines", "shift_x_px", "field_parity_swapped", "lines_lost",
                                          "lines_off_raster", "lines_blanked", "px_lost")},
    }
    out["raster"]["shift_x_px"] = round(out["raster"]["shift_x_px"], 2)
    if yc.get("applicable"):
        cc, loss, luma = yc["cross_color"], yc["luma_loss"], yc["cross_luma"]
        out["yc"] = {
            "cc_diagonal_pct": round(cc["static_diagonal_pct"], 1),
            "cc_vertical_pct": round(cc["static_vertical_pct"], 1),
            "cc_radial_pct": round(cc["radial_wedge_pct"], 1),
            "cc_moving_pct": round(cc["moving_pct"], 1),
            "diagonal_300_db": round(loss["diagonal_300tvl_db"], 1),
            "diagonal_400_db": round(loss["diagonal_400tvl_db"], 1),
            "notch_depth_db": None if loss.get("notch_depth_db") is None else round(loss["notch_depth_db"], 1),
            "notch_mhz": None if loss.get("notch_mhz") is None else round(loss["notch_mhz"], 2),
            "dot_crawl_pct": round(luma["flat_color_pct"], 2),
            "hanging_dots_pct": round(luma["hanging_dots_pct"], 2),
        }
    return out


def files_now(history: Path) -> dict[str, str]:
    """The name each capture of the report had when the report was made, and the one it has now."""
    with Path(history).open(newline="", encoding="utf-8") as lines:
        return {row["original_path"].rpartition("/")[2]: row["new_path"].rpartition("/")[2] for row in csv.DictReader(lines)
                if row["original_path"].rpartition("/")[0].endswith(CAPTURES_WERE_IN.rstrip("/"))}


def names_now(history: Path) -> dict[str, str]:
    """The name each renamed recording has now, by every name it had under sources/. A report made before a
    renaming has the old one."""
    recording = lambda path: re.sub(r"_[a-z]+\d*\.[a-z0-9]+$", "", path.rpartition("/")[2])
    with Path(history).open(newline="", encoding="utf-8") as lines:
        return {recording(row["original_path"]): row["recording"] for row in csv.DictReader(lines) if row["action"] == "renamed"}


def device_index(files: list[str], captures: list[dict], devices: dict, now: dict[str, str] | None = None) -> str:
    """The recordings by the file names the report has, each with its device's name (the maker and model
    devices.yml gives), the settings its file name records, spelled out, and the name the file has `now`.
    A file that is no capture of the report is an error."""
    if str(ROOT / "tools") not in sys.path:         # run as a script, this file's folder is not a package
        sys.path.insert(0, str(ROOT / "tools"))
    from sitegen.evaldata import Evaluation
    left_out = devices.get("left_out") or {}
    ev = Evaluation({"report": "", "measures": [], "captures": captures}, {**devices, "left_out": {}}, Path("."))
    by_stem = {cap["capture"]: cap for cap in captures}
    rows = []
    for name in files:
        stem = re.sub(r"^tpgsw2_", "", Path(name).stem.lower())
        if stem not in by_stem:
            raise ValueError(f"no capture of the report is called {name!r}")
        cap = by_stem[stem]
        stated = devices["models"][cap["device"].partition(" (")[0]]
        shown = ev.name(cap["id"])
        note = stated.get("note", "")
        if stated.get("open"):
            note = f"Model to be confirmed: {stated['open']}."
        if cap["device"].partition(" (")[0] in left_out:
            note = f"Left out of the pages: {left_out[cap['device'].partition(' (')[0]]}".rstrip(".") + "."
        rows.append((shown.lower(), cap["input"].lower(),
                     f"| `{name}` | {cap['input']} | {shown} | {stated['maker']} | {stated['model'] or '?'} "
                     f"| {ev.settings(cap['id'])} | {note} |" + (f" `{now[name]}` |" if now else "")))
    lines = ["# Which recording is which device", "",
             "Written by `tools/sitegen/eval_extract.py --index` from the record of the recordings and `devices.yml`.",
             "Do not edit it: change `devices.yml` and run that again. A device is named by its maker and model, as",
             "the owner of the devices stated them; the label in each file name is the part after the input. The",
             "settings are the marks in the file name, spelled out.", "",
             "| Recording | Input | Name on the pages | Maker | Model | Settings | Note |" + (" File now |" if now else ""),
             "|---|---|---|---|---|---|---|" + ("---|" if now else "")]
    lines += [row for _, _, row in sorted(rows)]
    lines += ["", "## Equipment that is not a device under test", "", "| Maker | Model | What it is |", "|---|---|---|"]
    lines += [f"| {e['maker']} | {e['model']} | {e['role']} |" for e in devices.get("other_equipment", [])]
    lines += ["", "## Labels in file names to come", "",
              "None of the recordings above has one of these. Their owner reads them so:", "",
              "| In a file name | Means |", "|---|---|"]
    lines += [f"| {rule['mark']} | {rule['means']} |" for rule in devices.get("file_name_rules", [])]
    return "\n".join(lines) + "\n"


def by_setting(report: Path, devices: dict, captures: list[dict], now: dict[str, str], called: dict[str, str]) -> dict:
    """Every capture of the report of all of them, and its comparisons, as the site's page on one setting at
    a time needs them: a capture by its name under sources/ without the chart's and the generator's, its
    settings spelled out by devices.yml, and the page name (`site`) of each that the other pages show. `called`
    gives the present name of a recording that was renamed after the report was made. The recordings that
    devices.yml leaves out are in nothing that comes back but the count of them."""
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    import source_names
    label_of = {source_names.PROCESSORS[word].split(" (")[0].split(",")[0]: word for word in source_names.PROCESSORS}
    label_of = {label_of[name]: label for label, stated in devices["models"].items()
                if (name := f"{stated['maker']} {stated['model']}") in label_of}
    short = lambda recording: re.sub(r"^sw2_(tpg21_)?", "", called.get(recording, recording))
    dropped = set((devices.get("left_out_recordings") or {}).get("names", []))
    kept = lambda pair: not dropped & {short(pair["first"]), short(pair["second"])}
    site = {}
    for cap in captures:
        file = next(new for old, new in now.items() if re.sub(r"^tpgsw2_", "", Path(old).stem.lower()) == cap["capture"])
        site[short(re.sub(r"_orig\.[a-z]+$", "", file))] = cap
    found, seen = {}, set()
    for cap in json.loads((report / "glance.json").read_text(encoding="utf-8"))["captures"]:
        name = short(cap["recording"])
        if name in dropped:
            seen.add(name)
            continue
        cable, path = re.fullmatch(r"(?:redpitaya_)?(cvbs|svideo)_([^_]+)(?:_.*)?", name).groups()
        word, *marks = path.split("-")
        label = label_of[word]
        known = devices.get("marks", {}).get(label, {})
        missing = [mark for mark in marks if mark not in known]
        if missing:
            raise SystemExit(f"devices.yml does not spell out {', '.join(missing)} of {label} ({cap['recording']})")
        same = site.get(name)
        figures = {key: {"text": fig["text"], "value": fig["value"], "band": fig["band"]} for key, fig in cap["figures"].items()}
        for key, fig in figures.items():
            if same and (fig["text"], fig["band"]) != (same["figures"][key]["text"], same["figures"][key]["band"]):
                raise SystemExit(f"{name}: {key} is {fig['text']} here and {same['figures'][key]['text']} in captures.json")
        found[name] = {"device": label, "input": {"cvbs": "composite", "svideo": "S-Video"}[cable], "marks": marks,
                       "settings": [[known[mark]["control"], known[mark]["state"]] for mark in marks],
                       "played_back": name.startswith("redpitaya_"), "site": same["id"] if same else None, "figures": figures}
    if dropped - seen:
        raise SystemExit(f"devices.yml leaves out {', '.join(sorted(dropped - seen))}, which the report does not have")
    said = json.loads((report / "comparisons.json").read_text(encoding="utf-8"))
    changes = lambda pair: {key: {part: value[part] for part in ("change", "from", "to", "text")} for key, value in pair["changes"].items()}

    def compared(pair: dict) -> dict:
        return {"first": short(pair["first"]), "second": short(pair["second"]), "changes": changes(pair)}

    pairs = []
    for pair in filter(kept, said["settings"]):
        one = compared(pair)
        a, b = (dict(map(tuple, found[one[which]]["settings"])) for which in ("first", "second"))
        control = next(control for control in a if a[control] != b[control])
        pairs.append({**one, "device": found[one["first"]]["device"], "control": control, "from": a[control], "to": b[control]})
    frames = [cap for cap in said["frames"]["captures"] if short(cap["recording"]) not in dropped]
    idle = said["comb_with_nothing_to_do"]["largest"]
    # How finely the measuring tells two pictures apart: by the frames of one recording, or an idle comb switched.
    # A figure past the end of the chart has no number and is passed over, as the report does.
    most = lambda *values: max((value for value in values if value is not None), default=None)
    largest = {key: most(*(cap["range"][key] for cap in frames)) for key in idle}
    return {"report": {"made": "2026-12-25", "captures": len(found), "frame": FRAME,
                       "code": "https://github.com/digitalmacgyver/video-compare"},
            "captures": found, "left_out": len(dropped), "pairs": pairs, "idle": idle,
            "frames": {"captures": len(frames), "each": len(frames[0]["frames"]), "largest": largest},
            "noise": {key: most(largest[key], idle[key]) for key in idle},
            "source": [compared(pair) for pair in filter(kept, said["source"])]}


def briefing_table(path: Path) -> str:
    """The 35-row results table of the briefing, with its heading row."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| # | Device | Input | Rank |"))
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return "\n".join(lines[start:end]) + "\n"


def briefing_bands(path: Path) -> str:
    """The briefing's table of the fifteen figures: what each means, and its good and warning bands."""
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| Figure (short name"))
    end = start
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return "\n".join(lines[start:end]) + "\n"


def copy_pictures(captures: list[dict], report: Path, share: Path) -> int:
    (share / "crops").mkdir(parents=True, exist_ok=True)
    (share / "frames").mkdir(parents=True, exist_ok=True)
    copied = 0
    for cap in captures:
        stem = _find_json(report, cap["capture"]).name[:-len(".json")]
        name = cap["id"].replace("/", "_")
        for kind in CROP_KINDS:
            src = report / f"{stem}_{kind}.png"
            if src.exists():
                shutil.copyfile(src, share / "crops" / f"{name}_{kind.replace('overview_', '')}.png")
                copied += 1
        frame = share / "frames" / f"{name}.png"
        if not frame.exists():
            video = next(p for p in CAPTURES.iterdir()
                         if p.suffix in (".avi", ".mov") and p.stem.lower() == f"tpgsw2_{cap['capture']}")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", f"select=eq(n\\,{FRAME})",
                            "-frames:v", "1", str(frame)], check=True)
    return copied


def overview(share: Path) -> Path:
    """A small copy of one whole frame, for the labeled overview of the chart. The site shows the chart
    as crops and this one reduced picture, never as a full-size copy."""
    from PIL import Image
    made = share / "overview.png"
    with Image.open(share / "frames" / f"{OVERVIEW_OF.replace('/', '_')}.png") as picture:
        picture.convert("RGB").resize(OVERVIEW_SIZE, Image.LANCZOS).save(made, optimize=True)
    return made


def explain_pictures(html: str, share: Path) -> list[dict]:
    """The report's appendix "reading the measures" draws each unit on the ideal chart: the burst at
    full contrast and at -6 dB, color 75 ns late, and so on. Pull those pictures out, with their labels."""
    import base64
    start = html.find('<section id="measures">')
    if start < 0:
        raise SystemExit("the report has no section called 'measures'")
    section = BeautifulSoup(html[start:html.find("</section>", start)], "html.parser")
    (share / "explain").mkdir(parents=True, exist_ok=True)
    found = []
    for heading in section.find_all("h3", id=re.compile(r"^measure-")):
        unit = heading["id"][len("measure-"):]
        figs = heading.find_next("div", class_="figs")
        pictures = []
        for n, figure in enumerate(figs.find_all("figure", class_="explain")):
            kind, _, data = figure.find("img")["src"].partition(",")
            if kind != "data:image/png;base64":
                raise SystemExit(f"a picture of {unit} is not an embedded PNG")
            name = f"{unit}_{n}.png"
            (share / "explain" / name).write_bytes(base64.b64decode(data))
            pictures.append({"file": name, "label": figure.find("figcaption").get_text(strip=True)})
        found.append({"id": unit, "heading": heading.get_text(strip=True),
                      "title": figs.find(class_="figs-title").get_text(strip=True), "pictures": pictures})
    return found


def find_zone_plate(frame: Path) -> tuple[int, int]:
    """Where the moving zone plate is in one frame: the middle of the busiest patch of the chart's
    open center. The plate travels, and the captures did not start together, so it is somewhere
    else in each."""
    import numpy as np
    from PIL import Image

    with Image.open(frame) as picture:
        gray = np.asarray(picture.convert("L"), dtype=float)
    left, top, right, bottom = ZONE_FIELD
    field = gray[top:bottom, left:right]
    busy = np.zeros_like(field)
    busy[:, 1:] += np.abs(np.diff(field, axis=1))
    busy[1:, :] += np.abs(np.diff(field, axis=0))
    # the sum over a window the size of the plate, by a running total in each direction
    h, w = ZONE_SIZE[1], ZONE_SIZE[0]
    total = np.cumsum(np.cumsum(np.pad(busy, ((1, 0), (1, 0))), axis=0), axis=1)
    sums = total[h:, w:] - total[:-h, w:] - total[h:, :-w] + total[:-h, :-w]
    y, x = np.unravel_index(int(np.argmax(sums)), sums.shape)
    return left + int(x) + w // 2, top + int(y) + h // 2


def zone_crops(captures: list[dict], share: Path) -> int:
    """Cut the zone plate out of each capture's frame, wherever it was at that moment."""
    from PIL import Image

    made = 0
    for cap in captures:
        name = cap["id"].replace("/", "_")
        frame = share / "frames" / f"{name}.png"
        cx, cy = find_zone_plate(frame)
        with Image.open(frame) as picture:
            w, h = ZONE_SIZE
            x = min(max(cx - w // 2, 0), picture.width - w)
            y = min(max(cy - h // 2, 0), picture.height - h)
            picture.convert("RGB").crop((x, y, x + w, y + h)).save(share / "crops" / f"{name}_zone.png")
        made += 1
    return made


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--no-pictures", action="store_true", help="write the figures only")
    ap.add_argument("--index", action="store_true", help="write only device_index.md, from the folder of "
                                                         "recordings and devices.yml")
    ap.add_argument("--settings", action="store_true", help="write only the comparisons of one setting at a time, "
                                                            "from the report of every capture, and copy their crops")
    args = ap.parse_args(argv)
    if args.settings:
        import yaml
        ours = json.loads((DATA / "captures.json").read_text(encoding="utf-8"))["captures"]
        devices = yaml.safe_load((DATA / "devices.yml").read_text(encoding="utf-8"))
        shown = [cap for cap in ours if cap["device"].partition(" (")[0] not in (devices.get("left_out") or {})]
        called = names_now(HISTORY)
        out = by_setting(EVERY, devices, shown, files_now(HISTORY), called)
        text = json.dumps(out, indent=1, ensure_ascii=False)
        if "/wintmp" in text or "/home/" in text:
            raise SystemExit("a local path got into the figures")
        SETTINGS.mkdir(parents=True, exist_ok=True)
        (SETTINGS / "settings.json").write_text(text + "\n", encoding="utf-8")
        (SHARE / "by_setting").mkdir(parents=True, exist_ok=True)
        before = {new: old for old, new in called.items() if (EVERY / f"{old}_{SETTING_CROPS[0]}.png").exists()}
        for name in out["captures"]:
            full = ("sw2_" if name.startswith("redpitaya_") else "sw2_tpg21_") + name
            full = before.get(full, full)                  # the report's pictures have the names of its day
            for kind in SETTING_CROPS:
                shutil.copyfile(EVERY / f"{full}_{kind}.png", SHARE / "by_setting" / f"{name}_{kind.replace('overview_', '')}.png")
        print(f"{len(out['captures'])} captures, {len(out['pairs'])} pairs one setting apart -> {SETTINGS / 'settings.json'}")
        return 0
    if args.index:
        import yaml
        now = files_now(HISTORY)
        files = sorted(now)
        captures = json.loads((DATA / "captures.json").read_text(encoding="utf-8"))["captures"]
        devices = yaml.safe_load((DATA / "devices.yml").read_text(encoding="utf-8"))
        (DATA / "device_index.md").write_text(device_index(files, captures, devices, now), encoding="utf-8")
        print(f"{len(files)} recordings -> {DATA / 'device_index.md'}")
        return 0
    measures, captures = glance_table(PAGE)
    board = scoreboard(REPORT / "scoreboard.html")
    for cap in captures:
        cap.update(board[cap["id"]])
        cap["detail"] = details(_find_json(REPORT, cap["capture"]))
    # Captures with the same Rank share a place, and the next one counts everyone ahead of it
    # (the scoreboard itself only numbers its rows).
    order = [c["id"] for c in captures]
    for cap in captures:
        cap["place"] = 1 + sum(other["rank"] < cap["rank"] for other in captures)
    captures.sort(key=lambda c: (c["place"], order.index(c["id"])))
    out = {
        "report": {"name": "Snell & Wilcox chart comparison", "made": "2026-12-20", "captures": len(captures),
                   "frame": FRAME, "sampling_mhz": 13.5,
                   "code": "https://github.com/digitalmacgyver/video-compare"},
        "measures": measures,
        "captures": captures,
    }
    text = json.dumps(out, indent=1, ensure_ascii=False)
    for private in ("/wintmp", "/home/"):
        if private in text:
            raise SystemExit(f"a local path ({private}) got into the figures")
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "captures.json").write_text(text + "\n", encoding="utf-8")
    if BRIEFING.is_file():
        (DATA / "briefing_table.md").write_text(briefing_table(BRIEFING), encoding="utf-8")
        (DATA / "briefing_bands.md").write_text(briefing_bands(BRIEFING), encoding="utf-8")
    else:
        print(f"{BRIEFING} is not there: its two tables stay as they were copied")
    print(f"{len(captures)} captures, {len(measures)} measures -> {DATA / 'captures.json'}")
    if not args.no_pictures:
        print(f"{copy_pictures(captures, REPORT, SHARE)} crops and {len(captures)} frames -> {SHARE}")
        print(f"{zone_crops(captures, SHARE)} zone plates cut from the frames")
        print(f"the overview of the chart -> {overview(SHARE)}")
        explained = explain_pictures(PAGE.read_text(encoding="utf-8"), SHARE)
        (DATA / "explain.json").write_text(json.dumps(explained, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{sum(len(e['pictures']) for e in explained)} pictured examples of {len(explained)} units -> {SHARE / 'explain'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
