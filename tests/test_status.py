import status as st

AMY = {"id": "m1", "icon": "🌿", "status": "Calm / Steady", "support": None}


def member(**over):
    return {**AMY, **over}


def test_everyone_sees_everyones_status():
    for viewer in ("m1", "m2"):
        assert st.what_viewer_sees(viewer, member())["status"] == ("🌿", "Calm / Steady")


def test_set_status():
    m = member()
    st.set_status(m, "🔋", "Low Battery")
    assert (m["icon"], m["status"]) == ("🔋", "Low Battery")


def test_support_card_is_seen_by_everyone_until_taken_down():
    m = member()
    assert st.raise_card(m, "quiet")
    assert st.what_viewer_sees("m2", m)["card"]["title"] == "I need quiet"
    st.take_down_card(m)
    assert st.what_viewer_sees("m2", m)["card"] is None


def test_unknown_card_is_refused():
    m = member()
    assert not st.raise_card(m, "nope") and m["support"] is None


def test_card_wording_is_invitation_not_demand_and_has_no_alarm_words():
    text = " ".join(c["title"] + " " + c["note"] for c in st.SUPPORT_CARDS).lower()
    for word in ("urgent", "must", "now!", "emergency", "warning"):
        assert word not in text
