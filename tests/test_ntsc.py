"""Real NTSC constants: check the derived values against SMPTE 170M's own numbers."""

import pytest

from avlib import ntsc


def test_rates_match_the_standard():
    assert ntsc.FSC_HZ == pytest.approx(3_579_545.4545, abs=0.01)
    assert ntsc.FH_HZ == pytest.approx(15_734.2657, abs=0.001)
    assert ntsc.LINE_US == pytest.approx(63.5556, abs=0.0001)
    assert ntsc.FIELD_HZ == pytest.approx(59.94006, abs=0.00001)
    assert ntsc.LINES_PER_FRAME == 525


def test_levels():
    assert (ntsc.IRE_SYNC, ntsc.IRE_BLANK, ntsc.IRE_BLACK, ntsc.IRE_WHITE) == (-40.0, 0.0, 7.5, 100.0)
    assert ntsc.IRE_BURST_PEAK == 20.0  # 40 IRE peak to peak


def test_line_fractions():
    assert ntsc.SYNC_END == pytest.approx(4.7 / 63.5556, abs=1e-6)
    assert ntsc.BURST_START == pytest.approx(19 / 227.5)
    assert ntsc.BURST_END - ntsc.BURST_START == pytest.approx(9 / 227.5)
    assert ntsc.ACTIVE_START == pytest.approx(0.144755, abs=1e-6)
    assert ntsc.ACTIVE_END == pytest.approx(0.976399, abs=1e-6)
    assert ntsc.SERRATION == pytest.approx(ntsc.SYNC_END)
    assert ntsc.BURST_CYCLES == 9


def test_parts_of_a_line_are_in_order():
    order = [0.0, ntsc.SYNC_END, ntsc.BURST_START, ntsc.BURST_END, ntsc.ACTIVE_START, ntsc.ACTIVE_END, 1.0]
    assert order == sorted(order)
    assert len(set(order)) == len(order)
