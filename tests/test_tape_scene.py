"""What the tape chapters' scripts share (`avlib.tape_scene`): the everyday wobble and the television's stage."""

import numpy as np
import pytest

from avlib import tape_scene
from avlib.raster import POST, MiniRaster
from avlib.tape import Deck, SteadyTV


@pytest.mark.parametrize("field", [2.5, 4.5, 6.5])
def test_the_everyday_wobble_never_makes_a_line_more_than_the_amount_early_or_late(field):
    deck = Deck(field)
    deck.wobble(0.0, tape_scene.wobble_parts(0.12, field, 0.0), ramp=1.0)
    late = deck.lag(np.linspace(2.0, 2.0 + 40 * field, 4001))
    assert late.max() <= 0.12 + 1e-9 and late.min() >= -0.12 - 1e-9
    assert late.max() > 0.08 and late.min() < -0.08                        # and it does get close to it, both ways


def test_the_everyday_wobble_has_the_same_shape_whichever_field_it_starts_with():
    field = 4.5
    first, later = Deck(field), Deck(field)
    first.wobble(0.0, tape_scene.wobble_parts(0.1, field, 0.0), ramp=1.0)
    later.wobble(3 * field, tape_scene.wobble_parts(0.1, field, 3 * field), ramp=1.0)
    since = np.linspace(1.0, 4.0, 50)
    assert later.lag(since + 3 * field) == pytest.approx(first.lag(since), abs=1e-9)


def test_the_television_stage_has_the_screen_its_sweep_the_signal_and_how_each_line_arrived():
    tv = SteadyTV(MiniRaster(9, picture=POST, afterglow=tape_scene.AFTERGLOW), Deck(4.5))
    assert list(tape_scene.screen_panels(tv)) == ["crt", "h_gauge", "h_history", "signal", "starts", "verdict"]


def test_chapter_2_is_built_from_the_shared_pieces():
    import helical_scan
    assert helical_scan.wobble_parts is tape_scene.wobble_parts
    assert helical_scan.screen_panels is tape_scene.screen_panels
    assert helical_scan.AFTERGLOW == tape_scene.AFTERGLOW
    assert issubclass(helical_scan.ActScene, tape_scene.ActScene)


def test_the_television_stage_can_say_where_its_signal_comes_from():
    # Chapter 3 ends on this stage with the signal coming through a corrector: "off the tape" would then be wrong.
    tv = SteadyTV(MiniRaster(9, picture=POST, afterglow=tape_scene.AFTERGLOW), Deck(4.5))
    heading = lambda panels: next(item.mobject.original_text for item in panels["signal"].lint_items()      # noqa: E731
                                  if item.name == "signal:heading0")
    assert heading(tape_scene.screen_panels(tv)) == "Signal off the tape"
    assert heading(tape_scene.screen_panels(tv, signal_heading="Signal to the television")) == "Signal to the television"
