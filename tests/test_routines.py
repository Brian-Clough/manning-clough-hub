from copy import deepcopy

import routines as rt
from defaults import DEFAULT_HOUSEHOLD_DATA

TEMPLATE = DEFAULT_HOUSEHOLD_DATA["schedules"]


def fresh():
    return rt.seed_from_template(deepcopy(TEMPLATE))


def test_seeded_from_the_template_with_nothing_hidden():
    routines = fresh()
    assert [r["name"] for r in routines] == list(TEMPLATE)
    assert all(not r["hidden"] and all(not s["hidden"] for s in r["steps"]) for r in routines)


def test_each_person_gets_their_own_copy():
    by_member: dict = {}
    amy = rt.mine(by_member, "m1", TEMPLATE)
    merlin = rt.mine(by_member, "m3", TEMPLATE)
    rt.rename_step(amy[0], 1, label="Teeth?")
    assert merlin[0]["steps"][0]["label"] == "Brush Teeth"
    assert rt.mine(by_member, "m1", TEMPLATE) is amy  # not re-seeded on the next visit
    assert TEMPLATE["Morning"][0]["label"] == "Brush Teeth"  # the shared template is untouched


def test_rename_and_icon_ignore_blank_input():
    r = fresh()[0]
    rt.rename_step(r, 1, label="  Shoes?  ", icon="👟")
    assert r["steps"][0]["label"] == "Shoes?" and r["steps"][0]["icon"] == "👟"
    rt.rename_step(r, 1, label="   ", icon="")
    assert r["steps"][0]["label"] == "Shoes?" and r["steps"][0]["icon"] == "👟"


def test_move_step_reorders_and_stops_at_the_ends():
    r = fresh()[0]
    first = [s["id"] for s in r["steps"]]
    rt.move_step(r, first[0], -1)
    assert [s["id"] for s in r["steps"]] == first
    rt.move_step(r, first[0], 1)
    assert [s["id"] for s in r["steps"]][:2] == [first[1], first[0]]
    rt.move_step(r, first[-1], 1)
    assert [s["id"] for s in r["steps"]][-1] == first[-1]


def test_hidden_steps_and_routines_are_left_out_of_what_is_shown():
    routines = fresh()
    rt.set_step_hidden(routines[0], 2, True)
    assert 2 not in [s["id"] for s in rt.visible_steps(routines[0])]
    rt.set_routine_hidden(routines[1], True)
    assert routines[1] not in rt.visible_routines(routines)


def test_add_step_and_routine_need_words():
    routines = fresh()
    assert rt.add_step(routines[0], "   ") is None
    step = rt.add_step(routines[0], "Water bottle", "💧")
    assert step["id"] == 5 and routines[0]["steps"][-1] is step
    assert rt.add_routine(routines, "") is None
    new = rt.add_routine(routines, "After dinner")
    assert new["id"] == 4 and new["steps"] == []


def test_done_and_not_today_are_exclusive_and_toggle():
    p = rt.new_day({}, "2026-12-26")
    rt.toggle_done(p, "m3", 1, 2)
    assert rt.is_done(p, "m3", 1, 2)
    rt.toggle_skipped(p, "m3", 1, 2)
    assert rt.is_skipped(p, "m3", 1, 2) and not rt.is_done(p, "m3", 1, 2)
    rt.toggle_done(p, "m3", 1, 2)
    assert rt.is_done(p, "m3", 1, 2) and not rt.is_skipped(p, "m3", 1, 2)
    rt.toggle_done(p, "m3", 1, 2)
    assert not rt.is_done(p, "m3", 1, 2)


def test_progress_is_kept_per_person():
    p = rt.new_day({}, "2026-12-26")
    rt.toggle_done(p, "m3", 1, 1)
    assert not rt.is_done(p, "m4", 1, 1)


def test_new_day_clears_progress_and_old_shape_is_replaced():
    p = rt.new_day({}, "2026-12-26")
    rt.toggle_done(p, "m3", 1, 1)
    assert rt.new_day(p, "2026-12-26") is p
    assert rt.new_day(p, "2026-12-27")["done"] == {}
    old = {"date": "2026-12-26", "completed": {"m3": {"Morning": [1]}}}
    assert rt.new_day(old, "2026-12-26")["done"] == {}


def test_start_over_clears_that_routine_only():
    p = rt.new_day({}, "d")
    rt.toggle_done(p, "m3", 1, 1)
    rt.toggle_done(p, "m3", 2, 1)
    rt.start_over(p, "m3", 1)
    assert not rt.is_done(p, "m3", 1, 1) and rt.is_done(p, "m3", 2, 1)
