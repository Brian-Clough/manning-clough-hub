import together as tg

EVERYONE = ["m1", "m2", "m3", "m4"]


def make(affects=None):
    data = tg.empty()
    return data, tg.propose(data, "m1", "Pizza night on Fridays", "", affects or EVERYONE, EVERYONE)


def test_blank_title_refused_and_empty_affects_means_everyone():
    data = tg.empty()
    assert tg.propose(data, "m1", "  ", "", EVERYONE, EVERYONE) is None
    p = tg.propose(data, "m1", "Movie night", "", [], EVERYONE)
    assert p["affects"] == EVERYONE


def test_ids_are_never_reused():
    data, p1 = make()
    p2 = tg.propose(data, "m2", "Another", "", EVERYONE, EVERYONE)
    topic = tg.add_topic(data, "m3", "Screens at dinner")
    assert len({p1["id"], p2["id"], topic["id"]}) == 3


def test_agreed_only_when_everyone_affected_has_said_in_or_ok():
    data, p = make()
    for m in ("m1", "m2", "m3"):
        tg.answer(p, m, "in")
    assert tg.state(p) == "open" and tg.progress(p) == (3, 4)
    tg.answer(p, "m4", "ok")
    assert tg.state(p) == "agreed"


def test_unsure_or_no_goes_to_the_agenda_even_before_everyone_answers():
    data, p = make()
    tg.answer(p, "m3", "unsure")
    assert tg.state(p) == "talk" and p in tg.agenda(data)["proposals"]
    tg.answer(p, "m3", "unsure")  # taken back
    assert tg.state(p) == "open"
    tg.answer(p, "m3", "no")
    assert tg.state(p) == "talk"


def test_changing_your_mind_after_talking_can_make_it_agreed():
    data, p = make()
    for m in ("m1", "m2", "m4"):
        tg.answer(p, m, "in")
    tg.answer(p, "m3", "no")
    assert tg.state(p) == "talk"
    tg.answer(p, "m3", "no")  # take it back
    tg.answer(p, "m3", "ok")
    assert tg.state(p) == "agreed" and tg.agenda(data)["proposals"] == []


def test_only_affected_people_answer_and_only_the_proposer_withdraws():
    data, p = make(affects=["m1", "m3"])
    assert not tg.answer(p, "m2", "in")
    assert p["answers"] == {}
    assert tg.answer(p, "m3", "in")
    assert not tg.withdraw(p, "m3") and tg.withdraw(p, "m1")
    assert tg.state(p) == "withdrawn" and not tg.answer(p, "m1", "in")


def test_needs_my_answer():
    data, p = make(affects=["m1", "m3"])
    assert tg.needs_my_answer(p, "m3") and not tg.needs_my_answer(p, "m2")
    tg.answer(p, "m3", "ok")
    assert not tg.needs_my_answer(p, "m3")


def test_bad_answer_refused():
    data, p = make()
    assert not tg.answer(p, "m1", "maybe")


def test_topics_can_be_settled_with_a_note_and_reopened():
    data = tg.empty()
    t = tg.add_topic(data, "m2", "Who picks the music in the car")
    assert tg.add_topic(data, "m2", "   ") is None
    assert tg.agenda(data)["topics"] == [t]
    tg.settle_topic(data, t["id"], " Take turns by day ")
    assert tg.agenda(data)["topics"] == [] and t["note"] == "Take turns by day"
    tg.reopen_topic(data, t["id"])
    assert tg.agenda(data)["topics"] == [t]
