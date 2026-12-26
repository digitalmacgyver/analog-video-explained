"""The comparison on a real tape: which recordings there are, what each file name says, and which are shown.

One scene of one home tape was played on three decks and recorded through many
processors. A recording's file name is the only record of how it was made:

    hstab <deck and its settings> <the processors, in signal order> <take>_VIEW_NOIVTC.mov

("htsab" is the same word, mistyped.) `parse_name` reads a name by the owner's
rules of 2026-12-24 (`site/prompt_2026-12-24_tbc_comparison.txt`). The matrix,
`site/data/tape_clip04/recordings.yml`, has one row for each recording with a
switch, `use`, that puts it in the report or leaves it out; it also spells out
every deck, processor and setting, and lists what the owner has not confirmed.

A second tape has a matrix of its own (`site/data/tape_twister/`): one scene
of a commercial tape, played on four decks and through a set of processors.
Its files are named by another scheme, which `parse_marked` reads, and its
recordings fall into two sets, each shown on a page of its own
(`Matrix.view`).

Nothing here touches a video file: `tape_media.py` does that.
"""

from __future__ import annotations

import copy
import csv
import fnmatch
import functools
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DATA = Path("site") / "data" / "tape_clip04"
SUFFIX = "_VIEW_NOIVTC.mov"
ARROW = " \u2192 "


class NameError_(ValueError):
    """A file name that the rules cannot read."""


class MatrixError(ValueError):
    """A matrix that contradicts itself or names something it does not spell out."""


@dataclass
class Parsed:
    id: str
    deck: str
    deck_tbc: str          # "on", "off", or "" where the name does not say
    deck_nr: str
    path: list[str]        # "device key=value flag", or a connection: "component", "composite", "svideo", "sdi"
    take: str
    deck_more: dict[str, str] = field(default_factory=dict)     # the deck's other settings, by their marks
    marks: list[str] = field(default_factory=list)              # words that are kept and not read
    reach: list[str] = field(default_factory=list)              # how the card was reached, where the name is silent


MONTHS = {"january", "february", "march", "april", "june", "july", "august", "september", "october", "november",
          "december"}
DECK = re.compile(r"^(ag1980|ds555|srmv50)(?:tbc([01]))?(?:d?nr([01]))?$", re.I)
TAKE = re.compile(r"^\d\d(?:\.\d\d)?$")
ON_OFF = {"0": "off", "1": "on", "on": "on", "off": "off"}
CONNECTIONS = ("component", "composite", "svideo", "sdi")
LINK_WORDS = {"sdi": "SDI", "svideo": "S-Video"}        # how a connection is written on a page, where not as in the name
# Units used as a processor in pass-through: S-Video in, and the component output on to the next processor
# unless the name gives another connection (the owner's rule for each, 2026-12-24).
PASS_ON_COMPONENT = ("es35v", "lg")
# Units whose output is taken to be component where a name names one last and does not say. By the owner's
# account (2026-12-24) the Panasonic ES35V and the DataVideo STC-100 have no SDI output; of the LG RC199H
# the owner said earlier that its component output was used unless a name says otherwise. That it was the
# component output that was recorded is this site's reading of those words, and a box says so.
# The Sony MPU-F100A has analog outputs only, and the owner says it was component video into the card
# (2026-12-25).
COMPONENT_OUT = ("es35v", "stc100", "lg", "sonyframestore")
# One word of the processors' part -> a step of the path. Longer spellings first.
WORDS: list[tuple[re.Pattern, str]] = [(re.compile(p, re.I), step) for p, step in [
    (r"^direct$", "card"),
    (r"^aja$", "fs1"),
    (r"^dpstbc([01])$", "dps470 tbc={0}"),
    (r"^dps(normal|extreme)$", "dps470 syncmode=tbc tbcmode={0}"),      # the owner: sync mode TBC, and that TBC mode
    (r"^dvstc100setup([01])$", "stc100 setup={0}"),
    (r"^dvtbc([01])$", "se900 tbc={0}"),
    (r"^dv$|^datavideo$", "se900"),
    (r"^es35v?$", "es35v"),
    (r"^fora$", "fa9100"),
    (r"^leitchtbc([01])(tuned)?$", "leitch tbc={0}{1}"),
    (r"^leitch$", "leitch"),
    (r"^machhd((?:_[a-z]+(?:on|off))*)$", "machhd{marks}"),
    (r"^leitch-x50((?:_[a-z]+(?:on|off))*)$", "x50{marks}"),
    (r"^leitch-x75-a3d((?:_[a-z]+(?:on|off))*)$", "x75a3d{marks}"),
    (r"^sonyframestore$", "sonyframestore"),
    (r"^sw(?:finetune_([a-z]))?$", "sw{finetune}"),
    (r"^lg$", "lg"),
    (r"^bmasdi$", "bmasdi"),
]]


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _deck(word: str) -> tuple[str, str, str] | None:
    m = DECK.match(word)
    if not m:
        return None
    tbc, nr = m.group(2), m.group(3)
    if tbc == "0" and nr == "1":
        raise NameError_(f"{word!r}: a deck's noise reduction cannot be on with its corrector off (tbc0 with nr1)")
    # with nothing said of the corrector and a word on noise reduction, the corrector was on (the owner's rule)
    return m.group(1).lower(), ON_OFF[tbc] if tbc else ("on" if nr else ""), ON_OFF[nr] if nr else ""


def _marks(text: str) -> str:
    """'_syncOn_combOn' -> ' sync=on comb=on'."""
    out = ""
    for mark in filter(None, text.split("_")):
        m = re.match(r"^([a-z]+?)(on|off)$", mark, re.I)
        out += f" {m.group(1).lower()}={m.group(2).lower()}"
    return out


def _step(word: str) -> str | None:
    for pattern, step in WORDS:
        m = pattern.match(word)
        if not m:
            continue
        if "{marks}" in step:
            return step.replace("{marks}", _marks(m.group(1)))
        # TUNED and FINETUNE_A are the owner's labels for groups of settings: one flag, "enhanced"
        if "{finetune}" in step:
            return step.replace("{finetune}", " enhanced" if m.group(1) else "")
        groups = [g for g in m.groups()]
        if "{1}" in step:
            return step.format(ON_OFF.get(groups[0], groups[0]), " enhanced" if groups[1] else "")
        if "{0}" in step:                                           # a corrector is on or off; a setup is the figure given
            value = groups[0].lower()
            return step.format(ON_OFF.get(value, value) if "tbc=" in step else value)
        return step
    return None


def reach_of(path: list[str]) -> list[str]:
    """How the last processor's output reached the capture card, where a name does not say.

    The owner's rule (2026-12-24): by SDI from any processor, unless the name says component. A unit in
    `COMPONENT_OUT` is taken to have sent its component output. Nothing is assumed for a name with no
    processor in it, or for one whose last word is a deck used as a processor: the rule is about processors."""
    if not path or path[-1] == "card":
        return []
    if path[-1] in CONNECTIONS:
        return ["card"]
    last = path[-1].split()[0]
    if _deck(last) is not None:
        return []
    return ["component" if last in COMPONENT_OUT else "sdi", "card"]


def parse_name(name: str) -> Parsed:
    """Read a recording's file name: the deck, its settings, the path its signal took, and the take."""
    core = name[:-len(SUFFIX)] if name.endswith(SUFFIX) else name
    words = core.split()
    if not words or words[0].lower() not in ("hstab", "htsab"):
        raise NameError_(f"{name!r} does not start with hstab")
    words = words[1:]
    if not words or not TAKE.match(words[-1]):
        raise NameError_(f"{name!r} does not end with a take such as 04 or 04.01")
    take, words = words[-1], words[:-1]
    deck = _deck(words[0]) if words else None
    if deck is None:
        raise NameError_(f"{name!r}: {words[0] if words else ''!r} is not a deck these rules know")
    path: list[str] = []
    i = 1
    while i < len(words):
        word = words[i]
        low = word.lower()
        second = _deck(word)
        if low in CONNECTIONS:
            step = low
        elif second is not None:                                   # a deck used as a processor
            step = second[0] + (f" tbc={second[1]}" if second[1] else "") + (f" nr={second[2]}" if second[2] else "")
        elif low == "leitch" and i + 1 < len(words) and re.match(r"^tbc[01]$", words[i + 1], re.I):
            step = f"leitch tbc={ON_OFF[words[i + 1][-1]]}"
            i += 1
        elif low == "sw" and i + 1 < len(words) and re.match(r"^finetune_[a-z]$", words[i + 1], re.I):
            step = "sw enhanced"
            i += 1
        else:
            step = _step(word)
            if step is None:
                raise NameError_(f"{name!r}: the rules do not know the word {word!r}")
        # the ES35V and the LG unit pass their component output on to whatever processor follows (the owner's rule)
        if path and path[-1] in PASS_ON_COMPONENT and step not in CONNECTIONS and step != "card":
            path.append("component")
        path.append(step)
        i += 1
    return Parsed(_slug(core.split(None, 1)[1]), deck[0], deck[1], deck[2], path, take, reach=reach_of(path))


# ---- names with their marks joined by underscores (the commercial tape) --------------------

MARKED_DECK = re.compile(r"^(ag1980|ds555|jvc|mitsu)tbc([01])$", re.I)
MARKED_NR = re.compile(r"^dnr(on|off)$", re.I)
# A deck's other settings: the mark in the name -> the key the matrix spells out, and its value.
DECK_MARKS = [(re.compile(r"^sharp(max|min)$", re.I), "sharp"), (re.compile(r"^pc([a-z]+)$", re.I), "pc"),
              (re.compile(r"^r3(on|off)$", re.I), "r3")]
MARKED_DEVICES = {"aja": "fs1", "dps": "dps470", "dvsc": "stc100", "dv": "se900", "es35v": "es35v", "fora": "fa9100",
                  "leitch-x50": "x50", "leitch-x75-a3d": "x75a3d", "leitch-x75-pqm": "leitch", "machhd": "machhd",
                  "snellmsc": "sw"}
MARKED_SETTING = re.compile(r"^([a-z]+?)(on|off)$", re.I)
# A word in some names that is no setting: the owner's number for a batch of recordings ("b2", 2026-12-25).
# It is kept as a mark, and the matrix says what a mark is (`marks:`).
UNREAD = re.compile(r"^b\d+$", re.I)
# `trimmed01` is `trimmed`: what an earlier run of the owner's script left in a name (2026-12-25). The
# figures stay in a recording's id, which is its clip's address, and are no take.
TRIMMED = re.compile(r"^trimmed(\d\d)?$", re.I)


def parse_marked(name: str, scene: dict) -> Parsed:
    """Read a name of the form `<tape>_<deck>tbc<0|1>[_<deck settings>]_svideo_<path>_trimmed[NN]`.

    `svideo` is the deck's output. The path is `direct` (the capture card's S-Video input) or a processor,
    its settings, and the connection its output reached the card by."""
    prefix, suffix = str(scene["prefix"]), str(scene["suffix"])
    core = name[:-len(suffix)] if name.endswith(suffix) else name
    if not core.startswith(prefix):
        raise NameError_(f"{name!r} does not start with {prefix}")
    words = core[len(prefix):].split("_")
    last = TRIMMED.match(words[-1])
    if not last:
        raise NameError_(f"{name!r} does not end with `trimmed`")
    take, words = last.group(1) or "", words[:-1]
    deck = MARKED_DECK.match(words[0]) if words else None
    if deck is None:
        raise NameError_(f"{name!r}: {words[0] if words else ''!r} is not a deck these rules know")
    nr, more = "", {}
    i = 1
    while i < len(words) and words[i].lower() != "svideo":
        word = words[i]
        found = next(((key, m.group(1).lower()) for pattern, key in DECK_MARKS if (m := pattern.match(word))), None)
        if MARKED_NR.match(word):
            nr = MARKED_NR.match(word).group(1).lower()
        elif found:
            more[found[0]] = found[1]
        else:
            raise NameError_(f"{name!r}: {word!r} is not a deck's setting these rules know, and no `svideo` comes before it")
        i += 1
    if i == len(words):
        raise NameError_(f"{name!r} does not name the deck's output (`svideo`)")
    path: list[str] = []
    marks: list[str] = []
    for word in words[i + 1:]:
        low = word.lower()
        device = bool(path) and path[-1] not in CONNECTIONS and path[-1] != "card"
        if low == "direct":
            path.append("card")
        elif low in MARKED_DEVICES:
            path.append(MARKED_DEVICES[low])
        elif low in CONNECTIONS and device:
            path += [low, "card"]
        elif UNREAD.match(low):
            marks.append(low)
        elif MARKED_SETTING.match(low) and device:
            setting = MARKED_SETTING.match(low)
            path[-1] += f" {setting.group(1).lower()}={setting.group(2).lower()}"
        else:
            raise NameError_(f"{name!r}: the rules do not know the word {word!r}")
    if not path or path[-1] != "card":
        raise NameError_(f"{name!r} does not say how the signal reached the capture card")
    kept = [word for word in words if word.lower() != "svideo"] + ([take] if take else [])
    return Parsed(_slug("-".join(kept)), deck.group(1).lower(), ON_OFF[deck.group(2)], nr, path, "", more, marks)


# ---- the matrix ----------------------------------------------------------------------------

@dataclass
class Step:
    kind: str                      # "device" or "link"
    key: str                       # a device's key, or the connection's word
    settings: dict[str, str] = field(default_factory=dict)     # setting -> value ("" for a bare flag)


def steps_of(path: list[str]) -> list[Step]:
    out = []
    for text in path:
        if text in CONNECTIONS:
            out.append(Step("link", text))
            continue
        key, *rest = text.split()
        out.append(Step("device", key, {part.partition("=")[0]: part.partition("=")[2] for part in rest}))
    return out


@dataclass
class Row:
    file: str                      # the file's name without the suffix every file has ("" if found by a pattern)
    use: bool
    why: str
    id: str
    deck: str
    deck_tbc: str
    deck_nr: str
    path: list[str]
    take: str
    start_s: float = 0.0
    pattern: str = ""              # a file found by a pattern, because its name must not be written down
    corrected: bool = False        # the row says something other than its file name does
    note: str = ""
    deck_more: dict[str, str] = field(default_factory=dict)     # the deck's other settings, by their marks
    marks: list[str] = field(default_factory=list)              # words of the name that are kept and not read
    folder: str = ""               # which of the matrix's folders the file is in ("" where there is one)
    sets: list[str] = field(default_factory=list)               # the sets of recordings it belongs to
    reach: list[str] = field(default_factory=list)              # how the card was reached, by the owner's rule

    @property
    def steps(self) -> list[Step]:
        """The path as the file name has it."""
        return steps_of(self.path)

    @property
    def whole(self) -> list[Step]:
        """The path to the capture card: what the name says, then what the owner's rule adds."""
        return steps_of(self.path + self.reach)


class Matrix:
    def __init__(self, raw: dict, models: dict | None = None):
        self.raw = raw
        self.models = models or {}
        self.decks: dict = raw.get("decks") or {}
        self.devices: dict = raw.get("devices") or {}
        self.settings: dict = raw.get("settings") or {}
        self.values: dict = {str(k): str(v) for k, v in (raw.get("values") or {}).items()}
        self.scene: dict = raw.get("scene") or {}
        self.data = DATA                                      # where the matrix and what is made from it are kept
        self.rows = [self._row(entry) for entry in raw.get("recordings") or []]
        self.check()

    @classmethod
    def load(cls, root: Path, data: Path = DATA) -> "Matrix":
        """The matrix in the folder `data` of the repo: the home tape's, unless another is named."""
        root = Path(root)
        raw = yaml.safe_load((root / data / "recordings.yml").read_text(encoding="utf-8"))
        devices = root / "site" / "data" / str(raw.get("models_from", "")) / "devices.yml"
        models = yaml.safe_load(devices.read_text(encoding="utf-8")).get("models", {}) if devices.is_file() else {}
        matrix = cls(raw, models)
        matrix.data = Path(data)
        return matrix

    def _row(self, entry: dict) -> Row:
        use, why = bool(entry.get("use")), str(entry.get("why") or "")
        start = float(entry.get("start") or 0)
        if entry.get("pattern"):
            return Row("", use, why, str(entry["id"]), "", "", "", [], "", start, pattern=str(entry["pattern"]),
                       note=str(entry.get("note") or ""))
        marked = self.scene.get("names") == "marked"
        got = parse_marked(entry["file"], self.scene) if marked else parse_name(entry["file"])
        over = entry.get("as") or {}
        folder = str(entry.get("in") or "")
        sets = entry.get("sets") if "sets" in entry else ([folder] if folder else [])
        path = list(over.get("path", got.path))
        return Row(entry["file"], use, why, got.id, over.get("deck", got.deck), over.get("tbc", got.deck_tbc),
                   over.get("nr", got.deck_nr), path, got.take, start,
                   corrected=bool(over), note=str(entry.get("note") or ""), deck_more=dict(got.deck_more),
                   marks=list(got.marks), folder=folder, sets=[str(name) for name in sets or []],
                   reach=[] if marked else reach_of(path))

    def view(self, name: str) -> "Matrix":
        """One set of the recordings as a matrix of its own: its rows, and the scene with what the set
        says of itself (the pages it is shown on, the pair its comparison opens on, how its lists read)."""
        sets = self.raw.get("sets") or {}
        if name not in sets:
            raise MatrixError(f"the matrix has no set of recordings called {name!r}")
        one = copy.copy(self)
        one.rows = [row for row in self.rows if name in row.sets]
        one.scene = {**self.scene, **sets[name], "set": name}
        return one

    def only(self, ids: list[str]) -> "Matrix":
        """Some of the recordings as a matrix of their own, in the order given."""
        one = copy.copy(self)
        one.rows = [self.row(row_id) for row_id in ids]
        return one

    def file_of(self, row: Row) -> Path:
        """Where a recording's file is: in the scene's folder, or in the one of its folders the row names, or
        where it has been moved to since."""
        folder = self.scene["folders"][row.folder] if row.folder else self.scene["folder"]
        return self._now(Path(str(folder)) / (row.file + str(self.scene.get("suffix", SUFFIX))))

    @functools.cached_property
    def moves(self) -> dict[str, str]:
        """Where each file that was moved is now, by the path it had. The record is the owner's
        (`moved` under `scene`): the rows keep the names the recordings were made under, which the rules read."""
        record = Path(str(self.scene.get("moved") or ""))
        if not record.is_file():
            return {}
        with record.open(encoding="utf-8", newline="") as lines:
            return {line["original_path"]: line["new_path"] for line in csv.DictReader(lines)}

    def _now(self, path: Path) -> Path:
        return Path(self.moves.get(str(path), path))

    def _named_like(self, row: Row) -> list[Path]:
        """The files a pattern finds, by the names they had when the matrix was written."""
        folder = Path(str(self.scene.get("folder") or ""))
        here = [path for path in folder.glob(row.pattern)] if folder.is_dir() else []
        gone = [path for path in map(Path, self.moves) if path.parent == folder and fnmatch.fnmatchcase(path.name, row.pattern)]
        return sorted({*here, *gone})

    def found(self, row: Row) -> list[Path]:
        """Where the files are that a row's pattern finds."""
        return [self._now(path) for path in self._named_like(row)]

    def check(self) -> None:
        seen: set[str] = set()
        for row in self.rows:
            if row.id in seen:
                raise MatrixError(f"two recordings share the id {row.id!r}")
            seen.add(row.id)
            if not row.use and not row.why:
                raise MatrixError(f"{row.id}: a recording that is switched off must say why")
            if row.pattern:
                if row.use:
                    raise MatrixError(f"{row.id}: a file found by a pattern cannot be switched on: nothing is read "
                                      f"from its name, so there is nothing to say of it")
                continue
            if row.deck not in self.decks:
                raise MatrixError(f"{row.file!r}: the matrix does not spell out the deck {row.deck!r}")
            for name in row.deck_more:
                if name not in (self.decks[row.deck].get("settings") or {}):
                    raise MatrixError(f"{row.file!r}: the matrix does not spell out the deck's setting {name!r}")
            if row.folder and row.folder not in (self.scene.get("folders") or {}):
                raise MatrixError(f"{row.file!r}: the matrix has no folder called {row.folder!r}")
            for name in row.sets:
                if name not in (self.raw.get("sets") or {}):
                    raise MatrixError(f"{row.file!r}: the matrix has no set of recordings called {name!r}")
            for step in row.steps:
                if step.kind != "device":
                    continue
                if step.key not in self.devices:
                    raise MatrixError(f"{row.file!r}: the matrix does not spell out the device {step.key!r}")
                for name in step.settings:
                    if name not in self.settings and name not in (self.devices[step.key].get("settings") or {}):
                        raise MatrixError(f"{row.file!r}: the matrix does not spell out the setting {name!r}")
        for name in self.raw.get("settings_say") or {}:
            if name not in self.settings and not any(name in (d.get("settings") or {}) for d in self.devices.values()):
                raise MatrixError(f"`settings_say` explains {name!r}, which is not a setting here")
        for key, stated in self.devices.items():
            label = stated.get("label")
            if label and self.models and label not in self.models:
                raise MatrixError(f"device {key!r} points at {label!r}, which devices.yml does not have")
            if stated.get("deck") and stated["deck"] not in self.decks:
                raise MatrixError(f"device {key!r} points at the deck {stated['deck']!r}, which is not a deck here")
            for name in stated.get("unsaid") or {}:
                if name not in self.settings and name not in (stated.get("settings") or {}):
                    raise MatrixError(f"device {key!r} has a rule for {name!r}, which the matrix does not spell out")

    def unreadable(self) -> list[str]:
        """The rows whose file name must not be written down and cannot be read either, so that no check can
        look for its words."""
        return [row.id for row in self.rows if row.pattern and not self._named_like(row)]

    def private_words(self) -> list[str]:
        """The words of each file name that is found by a pattern because it must not be written down.

        They are read from the recordings' folder, or from the record of what was moved out of it, so that a
        check can look for them in a page without any file here holding them; there are none where neither is.
        Months and years are left out."""
        words: list[str] = []
        for row in self.rows:
            if not row.pattern:
                continue
            for path in self._named_like(row):
                name = path.name[:-len(SUFFIX)] if path.name.endswith(SUFFIX) else path.stem
                rest = name.split(" ", 1)[1] if " " in name else name            # without "hstab"
                words += [word for word in re.findall(r"[A-Za-z0-9]{4,}", rest)
                          if word.lower() not in MONTHS and not re.fullmatch(r"(?:19|20)\d\d", word)]
        return list(dict.fromkeys(words))

    def row(self, row_id: str) -> Row:
        for row in self.rows:
            if row.id == row_id:
                return row
        raise MatrixError(f"the matrix has no recording {row_id!r}")

    @property
    def used(self) -> list[Row]:
        return [row for row in self.rows if row.use]

    # ---- names ---------------------------------------------------------------------------

    def deck_name(self, key: str) -> str:
        stated = self.decks[key]
        return f"{stated['maker']} {stated['model']}".strip()

    def device_name(self, key: str) -> str:
        """A processor by its maker and model, as its owner gave them; or what is known of it, if they are open."""
        stated = self.devices[key]
        if stated.get("label"):
            model = self.models[stated["label"]]
            return f"{model['maker']} {model['model']}".strip()
        if stated.get("deck"):
            return self.deck_name(stated["deck"])
        if stated.get("maker"):                              # a device that is in no recording of the chart
            return f"{stated['maker']} {stated['model']}".strip()
        return str(stated["name"])

    def deck_note(self, key: str) -> str:
        """What a deck's manual adds to a setting in its names, where the words of the setting alone would
        mislead (one control that works two things)."""
        return str(self.decks[key].get("note", ""))

    def device_note(self, key: str) -> str:
        """What the owner says of how a device was used in these recordings, where the matrix has a remark."""
        return str(self.devices[key].get("note", ""))

    def says(self, setting: str) -> str:
        """What the owner says a setting stands for, where a word needs it ('' otherwise)."""
        return str((self.raw.get("settings_say") or {}).get(setting, ""))

    def setting(self, device: str, name: str, value: str) -> str:
        """'TBC Mode: On'. A device may call a setting by its own name; a setting's words may hold {value}."""
        words = (self.devices[device].get("settings") or {}).get(name, self.settings.get(name, name))
        shown = self.values.get(value, value)
        if "{value}" in words:
            return words.format(value=shown)
        return f"{words}: {shown}" if value else words

    def deck_setting(self, deck: str, name: str, value: str) -> str:
        """'Picture Control: Edit': one of a deck's other settings, by the name the matrix gives its mark."""
        return f"{self.decks[deck]['settings'][name]}: {self.values.get(value, value)}"

    def deck_settings(self, row: Row) -> list[str]:
        """What a recording's name says of how its deck was set, in the words a list of recordings uses."""
        parts = [f"TBC {row.deck_tbc}"] if row.deck_tbc else []
        if row.deck_nr:
            parts.append(f"noise reduction {row.deck_nr}")
        return parts + [self.deck_setting(row.deck, name, value) for name, value in row.deck_more.items()]

    def deck_label(self, row: Row) -> str:
        return ", ".join([self.deck_name(row.deck)] + self.deck_settings(row))

    def step_label(self, step: Step) -> str:
        if step.kind == "link":
            return LINK_WORDS.get(step.key, step.key)
        words = [self.device_name(step.key)]
        after = self.devices[step.key].get("after")              # "S-Video input", for the card with nothing before it
        words += [self.setting(step.key, name, value) for name, value in step.settings.items()]
        return ", ".join(words + ([after] if after else []))

    def unsaid(self, step: Step) -> list[str]:
        """The settings of a device that its name leaves out and its owner has given a rule for
        ('Sync Mode: TBC'): `unsaid` on the device in the matrix. A setting the name gives is not among them."""
        if step.kind != "device":
            return []
        stated = self.devices[step.key]
        if any(step.settings.get(name) == str(value) for name, value in (stated.get("unsaid_not_if") or {}).items()):
            return []                                    # the name says something the rule does not fit
        rule = stated.get("unsaid") or {}
        return [self.setting(step.key, name, str(value)) for name, value in rule.items() if name not in step.settings]

    def _chain(self, steps: list[Step]) -> str:
        if not steps:
            return str(self.scene.get("no_processor_named", "no processor is named"))
        out = []
        for i, step in enumerate(steps):
            if step.kind == "device" and step.key == "card" and i and steps[i - 1].kind == "link":
                out.append(self.device_name("card"))                 # its input is the link just named
            else:
                out.append(self.step_label(step))
        return ARROW.join(out)

    def path_label(self, row: Row) -> str:
        """The processors in signal order, as the file name has them:
        'For.A FA-9100 -> component -> Leitch ..., TBC: On'."""
        return self._chain(row.steps)

    def whole_label(self, row: Row) -> str:
        """The path to the capture card, with what the owner's rule adds where the name is silent."""
        return self._chain(row.whole)

    def shown_label(self, row: Row) -> str:
        """The path with the connection the card was reached by, and the card left off: every path ends at
        it. For a list or a band of words. A path that is the card alone keeps it."""
        steps = row.whole
        if len(steps) > 1 and steps[-1].key == "card" and steps[-2].kind == "link":
            steps = steps[:-1]
        return self._chain(steps)

    def label(self, row: Row) -> str:
        return self.deck_label(row) + ARROW + self.whole_label(row)

    # ---- what is open ----------------------------------------------------------------------

    @property
    def said(self) -> str:
        """How each line of what is open begins: which tape it is about."""
        return f"{self.raw.get('open_about', 'tape comparison')}: the owner has not said "

    def mark_says(self, mark: str) -> str:
        """What a word of a file name that is no setting stands for, where the owner has said ("" if not)."""
        return str((self.raw.get("marks") or {}).get(mark, ""))

    def open_items(self) -> list[str]:
        """What the devices' owner has not confirmed, each as a line for the list of what is open."""
        said = self.said
        used_keys = {step.key for row in self.rows for step in row.steps if step.kind == "device"}
        lines = [said + stated["open"] for key, stated in self.devices.items() if stated.get("open") and key in used_keys]
        lines += [said + str(question) for question in (self.raw.get("settings_open") or {}).values()]
        for text in self.raw.get("open") or []:
            if isinstance(text, dict):                       # a line about some sets of the recordings only
                if self.scene.get("set") and self.scene["set"] not in text.get("sets", []):
                    continue
                text = text["say"]
            lines.append(said + str(text))
        return lines
