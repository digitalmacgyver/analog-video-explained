"""The naming standard for the captures under sources/: what a name says, and that no two readings of one are possible."""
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
