#!/usr/bin/env python3
"""The naming standard for the captures and viewing copies under /wintmp/analog_video/sources/.

    ./venv/bin/python tools/source_names.py                    check every file in the folder against the standard
    ./venv/bin/python tools/source_names.py --read NAME [...]  say in words what a name means
    ./venv/bin/python tools/source_names.py --guide            print the guide (sources/NAMING.md is this text)
    ./venv/bin/python tools/source_names.py --rename OLD NEW --why TEXT
                                                               give a recording another name: every version of it, and
                                                               its rows in the two records (OLD and NEW end before the version)

A name follows the signal, from the tape or the generator to the last device that was given an analog signal:

    <content>_<played by>[-<setting>...](_<cable>_<device>[-<setting>...])..._[take<N>_][part<N>_]<version>.<ext>

The words that may stand in a name are the tables below. To add a device or a setting, add its line here,
then write the guide again. Everything before the version is the recording; all versions of one recording
share it. The makers and models are their owner's. Nothing here is a guess: a word whose meaning nobody has
given is kept from the old name, and its line says so.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

HOME = Path("/wintmp/analog_video/sources")
HISTORY, DERIVED = "source-history.csv", "derived-index.csv"      # the two records in the folder

CONTENT = {
    "clip04": "the home video, the \"wild\" source",
    "twister": "the scene of the commercial VHS tape of the film Twister",
    "sw2": "the Snell & Wilcox Test Chart #2",
}
SOURCES = {
    "ag1980": "Panasonic AG-1980 (VCR)",
    "ds555": "Panasonic AG-DS555 (VCR)",
    "srmv50": "JVC SRMV50 (VCR)",
    "s9600": "JVC HR-S9600U (VCR)",
    "hd2000": "Mitsubishi HS-HD2000U (VCR)",
    "tpg21": "Snell & Wilcox TPG21 (test pattern generator)",
    "redpitaya": "Red Pitaya Stemlab 125-14, playing back a recorded signal",
    "lab": "a transfer made by a video company; its deck and path are not known",
}
LINKS = {
    "cvbs": "composite",
    "svideo": "S-Video",
    "ypbpr": "component",
    "unk": "a cable that was not noted: the old name does not give it",
}
PROCESSORS = {
    "decklink": "Blackmagic Design DeckLink Studio 4K, by its analog inputs (\"direct\" in the old names)",
    "fora": "For.A FA-9100",
    "aja": "AJA FS1",
    "dps470": "DPS 470",
    "machhd": "Snell & Wilcox MACH HD",
    "machmsc": "Snell & Wilcox MACH I M.Sc",
    "iqdec05": "Snell & Wilcox IQDEC05",
    "x75pqm": "Leitch X75-PQM",
    "x75a3d": "Harris X75-A3D",
    "x50": "Harris X50",
    "se900": "DataVideo SE-900",
    "stc100": "DataVideo STC-100",
    "es35v": "Panasonic ES35V (DVD and VCR unit, passing the signal through)",
    "rc199h": "LG RC199H (DVD and VCR unit, passing the signal through)",
    "mpuf100": "Sony Frame Memory Unit MPU-F100A",
    "at61": "Hotronic AT61",
    "ds555": "Panasonic AG-DS555, a VCR passing another deck's signal through",
    "bmasdi": "Blackmagic Design Mini Converter Analog to SDI (\"BM ASDI\" in an old name)",
    "dsr45a": "Sony DSR-45A (DVCAM player, tried as a corrector with the signal passing through; \"sonydv\" in the old names)",
}


def _switch(word: str, what: str) -> dict[str, str]:
    return {f"{word}On": f"{what}: on", f"{word}Off": f"{what}: off"}


_TBC = _switch("tbc", "time base corrector")
_DECK = {**_TBC, **_switch("nr", "noise reduction")}
_ENHANCED = {"enhOn": "sharpening, noise reduction and similar controls in use (TUNED or FINETUNE_A in the old names)"}
SETTINGS: dict[str, dict[str, str]] = {
    "ag1980": {**_TBC, "sharpMax": "picture control at its sharpest", "sharpMin": "picture control at its softest"},
    "ds555": _DECK,
    "srmv50": _TBC,
    "s9600": {**_TBC, "pcEdit": "Picture Control: Edit", "pcAuto": "Picture Control: Auto", **_switch("r3", "Digital R3"),
              "defaults": "the deck's default settings (jvcdefault in the old names)"},
    "hd2000": _TBC,
    "decklink": _switch("ped", "pedestal (setup) expected in the signal"),
    "dps470": {"syncmodeTbc": "Sync Mode: TBC", "syncmodeSyn": "Sync Mode: Synchronizer",
               "tbcNormal": "TBC Mode: Normal", "tbcExtreme": "TBC Mode: Extreme"},
    "machhd": {**_switch("ped", "analog pedestal in"), **_switch("comb", "comb filter"), **_switch("acc", "analog ACC"),
               **_switch("cti", "analog CTI"), **_switch("nr", "analog noise reduction"), **_switch("sync", "Sync Mode"),
               **_switch("hvenh", "horizontal and vertical enhancement")},
    "machmsc": _ENHANCED,
    "x75pqm": {**_TBC, **_ENHANCED, "3dY": "3D comb filter on, for brightness only (Y)",
               "3dC": "3D comb filter on, for color only (C)", "3dYC": "3D comb filter on, for both brightness and color (YC)"},
    "x75a3d": {**_switch("frameComb", "frame comb"), **_switch("fieldComb", "field comb"),
               **_switch("lineComb", "line comb"), **_TBC},
    "x50": {**_switch("comb", "3D comb decoding"), **_TBC},
    "se900": _TBC,
    "stc100": {"setup0": "Setup: 0", "setup1": "Setup: 1"},
    "at61": {**_switch("normal", "Normal"), **_switch("field", "Field"), **_switch("frame", "Frame")},
}
VERSIONS = {
    "orig": "the capture as it was made (10-bit 4:2:2, 720 x 486, interlaced)",
    "trim": "a stretch cut from an original capture, its pictures untouched",
    "view": "a viewing copy: a capture, whole or trimmed, made progressive, with square pixels, in Rec.709",
    "viewtrim": "a stretch cut from a viewing copy",
}
FOLDERS = {"orig": "orig", "trim": "trimmed", "view": "view", "viewtrim": "view"}
DETAILS = {
    "24p": "24 (23.976) pictures a second: a film source with its pulldown removed (IVTC in the old names)",
    "30p": "30 (29.97) pictures a second",
    "60p": "60 (59.94) pictures a second: one for every field (NOIVTC in the old names)",
    "half": "plays at half speed: one picture for every field, but marked as 29.97 a second",
    "safe": "cropped to about the action safe area (ACTION_SAFE in the old names)",
}
RATES = ("24p", "30p", "60p")
EXTENSIONS = (".avi", ".mov")
EXAMPLES = {
    "clip04_ag1980-tbcOn_svideo_fora_orig.avi":
        "the home video, played on the AG-1980 with its corrector on, by S-Video to the For.A FA-9100. "
        "The For.A sent digital video from there on, so the name ends with it.",
    "clip04_ds555-tbcOff-nrOff_svideo_es35v_ypbpr_x75pqm-tbcOn-enhOn_trim.avi":
        "from the AG-DS555 by S-Video to the ES35V, on by component to the X75-PQM: two devices, "
        "each given an analog signal. A trimmed capture.",
    "twister_s9600-tbcOn-pcAuto-r3On_svideo_decklink_view-24p-safe.mov":
        "the deck's S-Video output straight into the capture card, which is named like any other device. A viewing copy.",
    "sw2_tpg21_cvbs_dps470-syncmodeTbc-tbcExtreme_orig.avi":
        "the test chart, from the generator by composite to the DPS 470.",
    "clip04_ag1980-tbcOff_svideo_machhd_take2_viewtrim-60p.mov":
        "the second recording of that deck, path and settings; a stretch of its viewing copy.",
}


class BadName(ValueError):
    """A name that does not follow the standard."""


@dataclass(frozen=True)
class Leg:
    link: str
    device: str
    settings: tuple[str, ...] = ()

    def __str__(self) -> str:
        return "_".join([self.link, "-".join([self.device, *self.settings])])


@dataclass(frozen=True)
class Name:
    content: str
    source: str
    settings: tuple[str, ...]
    legs: tuple[Leg, ...]
    version: str
    ext: str
    take: int = 1
    part: int = 0
    copy: int = 1                         # `trim2`: a second file that would otherwise have the same name
    details: tuple[str, ...] = ()

    @property
    def recording(self) -> str:
        """What every version of one recording has in common: the name up to its version."""
        words = [self.content, "-".join([self.source, *self.settings]), *map(str, self.legs)]
        return "_".join(words + ([f"take{self.take}"] if self.take > 1 else []) + ([f"part{self.part}"] if self.part else []))

    @property
    def folder(self) -> str:
        return FOLDERS[self.version]

    def __str__(self) -> str:
        version = self.version + (str(self.copy) if self.copy > 1 else "")
        return f"{self.recording}_{'-'.join([version, *self.details])}{self.ext}"


def _control(setting: str) -> str:
    """The control a setting belongs to: `tbcOn` and `tbcOff` are one, `syncmodeTbc` and `tbcNormal` are two."""
    return re.match(r"\d*[a-z]+", setting)[0]


def _device(word: str, known: dict[str, str], kind: str) -> tuple[str, tuple[str, ...]]:
    device, *settings = word.split("-")
    if device not in known:
        raise BadName(f"{device!r} is not {kind} the standard has: add it to tools/source_names.py, or correct the name")
    allowed = SETTINGS.get(device, {})
    for setting in settings:
        if setting not in allowed:
            raise BadName(f"{setting!r} is not a setting the standard has for {device!r}")
    controls = [_control(setting) for setting in settings]
    twice = next((c for c in controls if controls.count(c) > 1), None)
    if twice:
        raise BadName(f"{word!r} sets {twice!r} twice")
    return device, tuple(settings)


def parse(name: str) -> Name:
    """Read a file's name, or say what is wrong with it."""
    stem, dot, ext = name.rpartition(".")
    ext = dot + ext
    if ext not in EXTENSIONS:
        raise BadName(f"{name!r}: {ext!r} is not one of {', '.join(EXTENSIONS)}")
    if " " in name:
        raise BadName(f"{name!r} has a space in it")
    words = stem.split("_")
    if words[0] not in CONTENT:
        raise BadName(f"{name!r}: {words[0]!r} is not a content the standard has")
    if len(words) < 3:
        raise BadName(f"{name!r} does not say what played it and which version it is")
    try:
        last, *details = words[-1].split("-")
        found = re.fullmatch(r"([a-z]+?)([2-9]|[1-9]\d)?", last)
        if not found or found.group(1) not in VERSIONS:
            raise BadName(f"{words[-1]!r} is not a version ({', '.join(VERSIONS)})")
        version, copy = found.group(1), int(found.group(2) or 1)
        viewing = version in ("view", "viewtrim")
        for detail in details:
            if not viewing or detail not in DETAILS:
                raise BadName(f"{detail!r} says nothing the standard knows of a version {version!r}")
        if viewing and sum(d in RATES for d in details) != 1:
            raise BadName("a viewing copy gives its rate once (24p, 30p or 60p)")
        source, settings = _device(words[1], SOURCES, "a source")
        middle, take, part = words[2:-1], 1, 0
        if middle and (m := re.fullmatch(r"part(\d+)", middle[-1])):
            part, middle = int(m.group(1)), middle[:-1]
        if middle and (m := re.fullmatch(r"take(\d+)", middle[-1])):
            take, middle = int(m.group(1)), middle[:-1]
            if take < 2:
                raise BadName("take1 is not written: a name with no take is the first")
        if len(middle) % 2:
            raise BadName(f"the path {'_'.join(middle)!r} is not pairs of a cable and a device")
        legs = []
        for link, word in zip(middle[::2], middle[1::2]):
            if link not in LINKS:
                raise BadName(f"{link!r} is not an analog connection the standard has ({', '.join(LINKS)})")
            legs.append(Leg(link, *_device(word, PROCESSORS, "a processor")))
        if not legs and source != "lab":
            raise BadName("no path is given: which cable, into which device?")
    except BadName as problem:
        raise BadName(f"{name!r}: {problem}") from None
    return Name(words[0], source, settings, tuple(legs), version, ext, take, part, copy, tuple(details))


def in_words(name: Name) -> str:
    """What a name says, as a sentence."""
    said = lambda device, settings: f" ({'; '.join(SETTINGS[device][s] for s in settings)})" if settings else ""
    out = [f"{CONTENT[name.content]}; from {SOURCES[name.source]}{said(name.source, name.settings)}"]
    out += [f"by {LINKS[leg.link]} to {PROCESSORS[leg.device]}{said(leg.device, leg.settings)}" for leg in name.legs]
    if name.take > 1:
        out.append(f"recording {name.take} of that kind")
    if name.part:
        out.append(f"part {name.part} of a recording that broke off")
    out.append(VERSIONS[name.version] + (f", number {name.copy}" if name.copy > 1 else ""))
    return "; ".join(out + [DETAILS[d] for d in name.details])


def problems(folder: Path) -> list[str]:
    """What in a folder of sources does not follow the standard: one line for each file."""
    out = []
    for place in sorted(set(FOLDERS.values())):
        for path in sorted((Path(folder) / place).iterdir()) if (Path(folder) / place).is_dir() else []:
            try:
                name = parse(path.name)
            except BadName as problem:
                out.append(f"{place}/{path.name}: {problem}")
                continue
            if name.folder != place:
                out.append(f"{place}/{path.name}: belongs in {name.folder}")
    return out


def _record(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as f:
        read = csv.DictReader(f)
        return list(read.fieldnames or []), list(read)


def rename(folder: Path, old: str, new: str, why: str = "") -> list[tuple[Path, Path]]:
    """Give a recording another name: each version of it in the folder, and its rows in the two records.

    `old` and `new` are names up to the version. The history then gives the place of each file now for every path
    it ever had, the one it is leaving included. Nothing is changed if any part of it cannot be done."""
    folder = Path(folder)
    if re.fullmatch(rf"({'|'.join(VERSIONS)})\d*", new.split("_")[-1].split("-")[0]):
        raise BadName(f"{new!r} ends with a version: give the name up to it")
    moves: dict[Path, Path] = {}
    for place in sorted(set(FOLDERS.values())):
        for path in sorted((folder / place).glob(f"{old}_*")):
            version = path.name[len(old) + 1:]
            if "_" in version:                                       # `..._take2_orig.avi` is another recording
                continue
            name = parse(f"{new}_{version}")
            moves[path] = folder / name.folder / str(name)
    if not moves:
        raise BadName(f"no file in {folder} belongs to {old!r}")
    taken = [to.name for to in moves.values() if to.exists()]
    if taken:
        raise BadName(f"there is already a file {taken[0]!r}: is this a repeat capture (take2)?")
    now = {str(a): str(b) for a, b in moves.items()}
    heads, rows = _record(folder / HISTORY)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    steps = [{**row, "done_at": stamp, "action": "renamed", "original_path": row["new_path"], "new_path": now[row["new_path"]],
              "recording": new, "note": why}
             for row in rows if row["action"] == "moved" and row["new_path"] in now]
    for row in rows:
        if row["new_path"] in now:
            row["new_path"], row["recording"] = now[row["new_path"]], new
    derived_heads, derived = _record(folder / DERIVED)
    for row in derived:
        row["made_from"] = now.get(row["made_from"], row["made_from"])
    ready = []
    for name, fields, written in ((HISTORY, heads, rows + steps), (DERIVED, derived_heads, derived)):
        beside = folder / f"{name}.new"
        with beside.open("w", newline="", encoding="utf-8") as f:
            out = csv.DictWriter(f, fields)
            out.writeheader()
            out.writerows(written)
        ready.append((beside, folder / name))
    for a, b in moves.items():
        a.rename(b)
    for beside, record in ready:
        beside.replace(record)
    return list(moves.items())


def guide() -> str:
    """The standard, as the text of sources/NAMING.md."""
    def table(words: dict[str, str], *heads: str) -> list[str]:
        return [f"| {heads[0]} | {heads[1]} |", "|---|---|", *(f"| `{w}` | {say} |" for w, say in words.items()), ""]
    out = [
        "# How the files in this folder are named", "",
        "<!-- Written by tools/source_names.py --guide in the analog-video-explained repo. Change it there. -->", "",
        "A name follows the signal: what was played, what played it, and each device that was given an **analog** signal.",
        "", "```",
        "<content>_<played by>[-<setting>...]_<cable>_<device>[-<setting>...]..._[take<N>_][part<N>_]<version>.<avi|mov>",
        "```", "",
        "- `_` separates the parts, and `-` ties a setting to the device before it. There are no spaces.",
        "- After the player come pairs: the cable, then the device at its far end. A chain has as many pairs as it needs.",
        "- **The name stops at the last analog input.** Once a device has made the signal digital and sends it on by SDI, "
        "nothing after it is named. The capture card is named, as `decklink`, only where an analog cable went into it.",
        "- A setting is named only where it was noted when the recording was made.",
        "- `take2`, `take3` number the repeats of one path and its settings (below). "
        "`part2` is a piece of a recording that broke off.",
        "- Everything before the version is the recording, so all versions of one recording sort together.",
        "- Where two files would otherwise have the same name, the later one is `trim2`, `view2` or `viewtrim2`.", "",
        "## Repeat captures", "",
        "Two captures of the same content, player, path and settings are takes of one another. They show how much one "
        "path differs from run to run, so they are numbered, in the order they were made. The first has no number:", "",
        "- `sw2_tpg21_cvbs_machhd-pedOn_orig.avi`", "- `sw2_tpg21_cvbs_machhd-pedOn_take2_orig.avi`", "",
        "To gather the takes of a path, take the name up to its version and leave out `_take<N>`.", "",
        "## Examples", ""]
    for name, say in EXAMPLES.items():
        out += [f"- `{name}`", f"  {say}"]
    out += ["", "## Versions and their folders", "", "| Word | Folder | What it is |", "|---|---|---|",
            *(f"| `{w}` | `{FOLDERS[w]}/` | {say} |" for w, say in VERSIONS.items()), "",
            "A viewing copy also gives its rate, and may give more: `view-60p-safe`.", "",
            *table(DETAILS, "Word", "Meaning"),
            "## Content", "", *table(CONTENT, "Word", "Meaning"), "## Players", "", *table(SOURCES, "Word", "Player"),
            "## Cables", "", *table(LINKS, "Word", "Connection"), "## Devices", "", *table(PROCESSORS, "Word", "Device"),
            "## Settings", ""]
    for device, words in SETTINGS.items():
        out += [f"**`{device}`**: " + "; ".join(f"`{w}` {say}" for w, say in words.items()) + ".", ""]
    out += ["## The records in this folder", "",
            "- `source-history.csv`: where each file was before it was moved here and under what name, what was done "
            "(`moved`, or `deleted duplicate` for a byte-identical copy of the file at `new_path`, `renamed` for a name it had here for a "
            "while), and how its name was arrived at. `new_path` is always the place of the file now.",
            "- `derived-index.csv`: clips made from these files that stayed where they were (normalized, annotated, slowed, "
            "enlarged, or made for the website), and the file each was made from.", ""]
    return "\n".join(out).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--read", nargs="+", metavar="NAME", help="say in words what each name means")
    ap.add_argument("--guide", action="store_true", help="print the guide")
    ap.add_argument("--rename", nargs=2, metavar=("OLD", "NEW"), help="give a recording another name (both up to the version)")
    ap.add_argument("--why", default="", help="with --rename: the reason, kept in the history")
    ap.add_argument("--folder", type=Path, default=HOME, help=f"the folder to check, or to rename in (default {HOME})")
    args = ap.parse_args(argv)
    if args.guide:
        print(guide(), end="")
        return 0
    if args.read:
        try:
            for name in args.read:
                print(f"{name}\n  {in_words(parse(Path(name).name))}")
        except BadName as problem:
            print(problem, file=sys.stderr)
            return 1
        return 0
    if not args.folder.is_dir():
        print(f"{args.folder} is not a folder", file=sys.stderr)
        return 1
    if args.rename:
        try:
            for a, b in rename(args.folder, *args.rename, why=args.why):
                print(f"{a.name}\n  is now {b.name}")
        except BadName as problem:
            print(problem, file=sys.stderr)
            return 1
        return 0
    found = problems(args.folder)
    print("\n".join(found) if found else f"Every file in {args.folder} follows the standard.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
