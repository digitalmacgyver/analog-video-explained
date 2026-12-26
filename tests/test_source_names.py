"""The naming standard for the captures under sources/: what a name says, and that no two readings of one are possible."""
import csv
from pathlib import Path

import pytest

import source_names as sn

GOOD = {
    "clip04_ag1980-tbcOn_svideo_fora_orig.avi": "orig",
    "clip04_ds555-tbcOff-nrOff_svideo_es35v_ypbpr_x75pqm-tbcOn-enhOn_trim.avi": "trimmed",
    "clip04_ag1980-tbcOn_svideo_ds555-tbcOn_svideo_decklink_viewtrim-60p.mov": "view",
    "clip04_srmv50-tbcOn_svideo_decklink_part2_orig.avi": "orig",
    "clip04_ag1980-tbcOff_svideo_machhd_take2_view-60p-safe.mov": "view",
    "twister_s9600-tbcOn-pcAuto-r3On_svideo_decklink_view-24p-safe.mov": "view",
    "sw2_tpg21_cvbs_dps470-syncmodeTbc-tbcExtreme_orig.avi": "orig",
    "sw2_tpg21_cvbs_x75a3d-frameCombOn-fieldCombOff-lineCombOn-tbcOff_orig.mov": "orig",
    "clip04_lab_trim.mov": "trimmed",
}


@pytest.mark.parametrize("name", GOOD)
def test_a_good_name_reads_back_as_itself_and_has_one_folder(name):
    read = sn.parse(name)
    assert str(read) == name
    assert read.folder == GOOD[name]


def test_a_name_is_read_in_the_order_the_signal_flows():
    read = sn.parse("clip04_ds555-tbcOff-nrOff_svideo_es35v_ypbpr_x75pqm-tbcOn-enhOn_take2_part3_viewtrim2-60p.mov")
    assert (read.content, read.source, read.settings) == ("clip04", "ds555", ("tbcOff", "nrOff"))
    assert [(leg.link, leg.device, leg.settings) for leg in read.legs] == [
        ("svideo", "es35v", ()), ("ypbpr", "x75pqm", ("tbcOn", "enhOn"))]
    assert (read.take, read.part, read.version, read.copy, read.details) == (2, 3, "viewtrim", 2, ("60p",))


def test_every_version_of_a_recording_starts_with_the_same_words():
    names = ["clip04_ag1980-tbcOn_svideo_fora_take2_orig.avi", "clip04_ag1980-tbcOn_svideo_fora_take2_trim.avi",
             "clip04_ag1980-tbcOn_svideo_fora_take2_view-60p.mov"]
    assert {sn.parse(name).recording for name in names} == {"clip04_ag1980-tbcOn_svideo_fora_take2"}


@pytest.mark.parametrize("name, about", [
    ("clip05_ag1980-tbcOn_svideo_fora_orig.avi", "clip05"),                    # a content nobody has named
    ("clip04_af1980-tbcOn_svideo_fora_orig.avi", "af1980"),                    # a mistyped deck
    ("clip04_ag1980-tbc1_svideo_fora_orig.avi", "tbc1"),                       # the old way of writing a setting
    ("clip04_ag1980-r3On_svideo_fora_orig.avi", "r3On"),                       # a setting of another deck
    ("clip04_ag1980-tbcOn-tbcOff_svideo_fora_orig.avi", "tbc"),                # one control set twice
    ("twister_s9600-tbcOff_svideo_x75pqm-3dY-3dC_orig.avi", "'3d' twice"),           # the same, for a control whose word starts with a figure
    ("sw2_tpg21_cvbs_machhd-pedOn-Rack_orig.avi", "Rack"),                     # the owner, 2026-12-25: nothing but the MACH HD again
    ("clip04_ds555-tbcOff_svideo_sonydv_orig.avi", "sonydv"),                  # a device is named by its model
    ("clip04_ag1980-tbcOn_sdi_fora_orig.avi", "sdi"),                          # a digital leg has no place in a name
    ("clip04_ag1980-tbcOn_svideo_direct_orig.avi", "direct"),                  # the capture card is named like any other
    ("clip04_ag1980-tbcOn_svideo_fora.avi", "version"),
    ("clip04_ag1980-tbcOn_svideo_fora_take1_orig.avi", "take1"),               # the first take has no number
    ("clip04_ag1980-tbcOn_svideo_fora_view.mov", "rate"),                      # a viewing copy says its rate
    ("clip04_ag1980-tbcOn_svideo_fora_orig-60p.avi", "60p"),
    ("clip04_ag1980-tbcOn_orig.avi", "path"),                                  # a known deck went somewhere
    ("clip04_ag1980-tbcOn svideo fora_orig.avi", "space"),
    ("clip04_ag1980-tbcOn_svideo_fora_orig.mkv", "mkv"),
])
def test_a_name_that_breaks_the_standard_is_refused_and_says_where(name, about):
    with pytest.raises(sn.BadName) as said:
        sn.parse(name)
    assert about in str(said.value)


def test_what_the_owner_said_of_the_words_that_were_open():
    """The owner's fifth answers (site/prompt_2026-12-25_answers_5.txt)."""
    said = sn.in_words(sn.parse("clip04_ds555-tbcOff_svideo_dsr45a_ypbpr_decklink_orig.avi"))
    assert "by S-Video to Sony DSR-45A" in said and "by component to Blackmagic" in said
    comb = {word: say for word, say in sn.SETTINGS["x75pqm"].items() if word.startswith("3d")}
    assert set(comb) == {"3dY", "3dC", "3dYC"} and all("3D comb" in say for say in comb.values())
    assert "brightness only" in comb["3dY"] and "color only" in comb["3dC"] and "both" in comb["3dYC"]
    for table in sn.SETTINGS.values():
        assert not [word for word, say in table.items() if "not explained" in say]


def test_the_guide_says_how_repeats_of_one_path_are_told_apart():
    guide = sn.guide()
    assert "## Repeat captures" in guide
    part = guide.split("## Repeat captures")[1].split("\n## ")[0]
    for name in ("sw2_tpg21_cvbs_machhd-pedOn_orig.avi", "sw2_tpg21_cvbs_machhd-pedOn_take2_orig.avi"):
        assert name in part and str(sn.parse(name)) == name


def test_no_word_can_be_read_two_ways():
    words = [*sn.CONTENT, *sn.SOURCES, *sn.LINKS, *sn.PROCESSORS, *sn.VERSIONS]
    both = set(sn.SOURCES) & set(sn.PROCESSORS)
    assert both == {"ds555"}                                                   # a deck that was also used as a processor
    assert len({w.lower() for w in words}) == len(words) - len(both)
    assert not [w for w in words if "_" in w or "-" in w or " " in w]


def test_the_guide_says_what_the_two_records_beside_it_are():
    assert "`source-history.csv`" in sn.guide() and "`derived-index.csv`" in sn.guide()


def test_the_guide_explains_every_word():
    guide = sn.guide()
    for words in (sn.CONTENT, sn.SOURCES, sn.LINKS, sn.PROCESSORS, sn.VERSIONS):
        assert not [w for w in words if f"`{w}`" not in guide]
    for table in sn.SETTINGS.values():
        assert not [w for w in table if f"`{w}`" not in guide]
    for example in sn.EXAMPLES:
        assert example in guide and str(sn.parse(example)) == example


@pytest.mark.skipif(not sn.HOME.is_dir(), reason="the share is not here")
def test_every_file_in_the_sources_folder_follows_the_standard():
    assert sn.problems(sn.HOME) == []


def test_a_folder_is_checked_for_names_and_places(tmp_path):
    for folder in ("orig", "trimmed", "view"):
        (tmp_path / folder).mkdir()
    (tmp_path / "orig" / "clip04_ag1980-tbcOn_svideo_fora_orig.avi").touch()
    assert sn.problems(tmp_path) == []
    (tmp_path / "view" / "clip04_ag1980-tbcOn_svideo_aja_orig.avi").touch()
    (tmp_path / "trimmed" / "holiday.avi").touch()
    said = " ".join(sn.problems(tmp_path))
    assert "belongs in orig" in said and "holiday.avi" in said


HISTORY = "done_at,action,original_path,new_path,version,recording,sha256,size_bytes,modified_utc,note\n"


def folder_with_records(tmp_path):
    """Three files of one recording and one of another, with the two records beside them."""
    old, other = "clip04_ds555-tbcOff_svideo_fora", "clip04_ds555-tbcOff_svideo_fora_take2"
    places = {f"{old}_orig.avi": "orig", f"{old}_trim.avi": "trimmed", f"{old}_viewtrim2-60p.mov": "view", f"{other}_orig.avi": "orig"}
    rows = []
    for name, folder in places.items():
        (tmp_path / folder).mkdir(exist_ok=True)
        (tmp_path / folder / name).write_text(name)
        said = sn.parse(name)
        rows.append(f"t,moved,/was/{name},{tmp_path / folder / name},{said.version},{said.recording},,1,t,\n")
    rows.append(f"t,deleted duplicate,/was/a copy.avi,{tmp_path}/orig/{old}_orig.avi,orig,{old},,1,t,\n")
    (tmp_path / sn.HISTORY).write_text(HISTORY + "".join(rows))
    (tmp_path / sn.DERIVED).write_text(f"derived_path,kind,made_from,note\n/clip.mp4,cut,{tmp_path}/trimmed/{old}_trim.avi,\n")
    return old, other


def test_renaming_a_recording_moves_every_version_and_keeps_both_records_right(tmp_path):
    old, _ = folder_with_records(tmp_path)
    new = "clip04_ds555-tbcOff_svideo_aja"
    done = sn.rename(tmp_path, old, new, why="the owner's word")
    assert len(done) == 3
    for folder, end in (("orig", "orig.avi"), ("trimmed", "trim.avi"), ("view", "viewtrim2-60p.mov")):
        assert (tmp_path / folder / f"{new}_{end}").read_text() == f"{old}_{end}"      # the same file, by a new name
        assert not (tmp_path / folder / f"{old}_{end}").exists()
    rows = list(csv.DictReader((tmp_path / sn.HISTORY).open(newline="")))
    now = {row["original_path"]: row for row in rows}
    assert now["/was/a copy.avi"]["new_path"] == f"{tmp_path}/orig/{new}_orig.avi"     # a deleted copy's row follows too
    assert now[f"/was/{old}_trim.avi"]["recording"] == new
    step = now[f"{tmp_path}/orig/{old}_orig.avi"]                                      # the name in between can be looked up
    assert (step["action"], step["new_path"], step["note"]) == ("renamed", f"{tmp_path}/orig/{new}_orig.avi", "the owner's word")
    assert all(Path(row["new_path"]).is_file() for row in rows) and len(rows) == 5 + 3
    assert f"{tmp_path}/trimmed/{new}_trim.avi" in (tmp_path / sn.DERIVED).read_text()


@pytest.mark.parametrize("new, about", [
    ("clip04_ds555-tbcOff_svideo_fora_take2", "already"),          # another recording has the name
    ("clip04_ds555-tbcOff_svideo_ajja", "ajja"),                   # not a name the standard has
    ("clip04_ds555-tbcOff_svideo_aja_orig", "version"),            # a recording's name has no version in it
])
def test_a_rename_that_cannot_be_right_changes_nothing(tmp_path, new, about):
    old, _ = folder_with_records(tmp_path)
    before = {p: p.read_text() for p in tmp_path.rglob("*") if p.is_file()}
    with pytest.raises(sn.BadName) as said:
        sn.rename(tmp_path, old, new)
    assert about in str(said.value)
    assert {p: p.read_text() for p in tmp_path.rglob("*") if p.is_file()} == before


def test_a_recording_that_is_not_there_cannot_be_renamed(tmp_path):
    folder_with_records(tmp_path)
    with pytest.raises(sn.BadName, match="no file"):
        sn.rename(tmp_path, "clip04_ds555-tbcOn_svideo_fora", "clip04_ds555-tbcOn_svideo_aja")
