import status as st

AMY = {"id": "m1", "icon": "🌿", "status": "Calm / Steady", "status_shared": False, "support": None}


def member(**over):
    return {**AMY, **over}


def test_your_own_status_is_always_visible_to_you_and_flagged_private():
    seen = st.what_viewer_sees("m1", member())
    assert seen["status"] == ("🌿", "Calm / Steady") and seen["private_note"]


def test_others_see_nothing_until_it_is_shared():
    assert st.what_viewer_sees("m2", member())["status"] is None
    assert st.what_viewer_sees("m2", member(status_shared=True))["status"] == ("🌿", "Calm / Steady")
    assert not st.what_viewer_sees("m1", member(status_shared=True))["private_note"]


def test_members_saved_before_this_feature_default_to_private():
    old = {"id": "m1", "icon": "🌿", "status": "Calm / Steady"}  # no status_shared key
    assert st.what_viewer_sees("m2", old)["status"] is None


def test_set_status_and_share_toggle():
    m = member()
    st.set_status(m, "🔋", "Low Battery", shared=True)
    assert (m["icon"], m["status"], m["status_shared"]) == ("🔋", "Low Battery", True)
    st.share_status(m, False)
    assert m["status_shared"] is False


def test_support_card_is_seen_by_everyone_even_if_status_is_private():
    m = member()
    assert st.raise_card(m, "quiet")
    seen = st.what_viewer_sees("m2", m)
    assert seen["card"]["title"] == "I need quiet" and seen["status"] is None
    st.take_down_card(m)
    assert st.what_viewer_sees("m2", m)["card"] is None


def test_unknown_card_is_refused():
    m = member()
    assert not st.raise_card(m, "nope") and m["support"] is None


def test_card_wording_is_invitation_not_demand_and_has_no_alarm_words():
    text = " ".join(c["title"] + " " + c["note"] for c in st.SUPPORT_CARDS).lower()
    for word in ("urgent", "must", "now!", "emergency", "warning"):
        assert word not in text
