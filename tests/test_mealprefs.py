import pytest

import mealprefs as mp


def test_vote_and_take_it_back():
    p = mp.empty()
    mp.cast(p, "Tacos", "m1", "yes")
    assert mp.my_vote(p, "Tacos", "m1") == "yes"
    mp.cast(p, "Tacos", "m1", "no")  # changing your mind replaces it
    assert mp.my_vote(p, "Tacos", "m1") == "no"
    mp.cast(p, "Tacos", "m1", "no")  # tapping the same again clears it
    assert mp.my_vote(p, "Tacos", "m1") is None
    assert "Tacos" not in p["votes"]


def test_bad_vote_refused():
    with pytest.raises(ValueError):
        mp.cast(mp.empty(), "Tacos", "m1", "maybe")


def test_tally_counts_without_naming_who_said_what():
    p = mp.empty()
    mp.cast(p, "Tacos", "m1", "yes")
    mp.cast(p, "Tacos", "m2", "fine")
    mp.cast(p, "Tacos", "m3", "no")
    assert mp.tally(p, "Tacos") == {"yes": 1, "fine": 1, "no": 1, "safe_for": []}


def test_a_veto_blocks_adding_to_the_week_until_it_is_lifted():
    p = mp.empty()
    assert mp.can_add_to_week(p, "Tacos") == (True, "")
    mp.cast(p, "Tacos", "m3", "no")
    ok, why = mp.can_add_to_week(p, "Tacos")
    assert not ok and "can't do this one" in why and "m3" not in why
    mp.cast(p, "Tacos", "m3", "no")  # lifted
    assert mp.can_add_to_week(p, "Tacos")[0]


def test_a_yes_from_others_does_not_override_a_veto():
    p = mp.empty()
    for m in ("m1", "m2", "m4"):
        mp.cast(p, "Tacos", m, "yes")
    mp.cast(p, "Tacos", "m3", "no")
    assert not mp.can_add_to_week(p, "Tacos")[0]


def test_safe_foods_toggle_and_show_in_tally():
    p = mp.empty()
    mp.toggle_safe(p, "Tacos", "m4")
    assert mp.is_safe_for(p, "Tacos", "m4") and mp.tally(p, "Tacos")["safe_for"] == ["m4"]
    mp.toggle_safe(p, "Tacos", "m4")
    assert not mp.is_safe_for(p, "Tacos", "m4")


def test_week_check_flags_only_people_who_have_named_safe_foods():
    p = mp.empty()
    mp.toggle_safe(p, "Pasta", "m4")
    members = ["m1", "m3", "m4"]
    assert mp.without_a_safe_option(p, ["Tacos"], members) == ["m4"]
    assert mp.without_a_safe_option(p, ["Tacos", "Pasta"], members) == []
    assert mp.without_a_safe_option(mp.empty(), ["Tacos"], members) == []  # nobody has named any
