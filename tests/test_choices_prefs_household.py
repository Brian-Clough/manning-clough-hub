import random

import choices as ch
import household as hld
import prefs as pf


def test_choice_board_seeds_per_person_and_edits_stay_private():
    all_choices: dict = {}
    amy = ch.mine(all_choices, "m1")
    merlin = ch.mine(all_choices, "m3")
    ch.add(amy, "Bake bread", "🍞")
    assert len(merlin) == len(ch.DEFAULT_CHOICES) and len(amy) == len(ch.DEFAULT_CHOICES) + 1
    assert ch.mine(all_choices, "m1") is amy


def test_choice_add_hide_remove_and_blank():
    items = ch.seed()
    assert ch.add(items, "  ") is None
    ch.set_hidden(items, 1, True)
    assert 1 not in [c["id"] for c in ch.visible(items)]
    ch.remove(items, 2)
    assert 2 not in [c["id"] for c in items]


def test_surprise_picks_only_from_what_is_showing():
    items = ch.seed()
    for c in items[1:]:
        c["hidden"] = True
    assert ch.surprise(items, random.Random(1))["id"] == 1
    items[0]["hidden"] = True
    assert ch.surprise(items) is None


def test_prefs_fill_in_defaults_and_validate():
    allp: dict = {}
    assert pf.get(allp, "m1") == pf.DEFAULTS
    assert pf.set_pref(allp, "m1", "text_size", "large")
    assert not pf.set_pref(allp, "m1", "text_size", "enormous")
    assert not pf.set_pref(allp, "m1", "reduced_motion", "yes")  # must be a real true/false
    assert not pf.set_pref(allp, "m1", "unknown", True)
    assert pf.get(allp, "m1")["text_size"] == "large" and pf.get(allp, "m3") == pf.DEFAULTS


def test_prefs_become_css_classes():
    assert pf.css_classes(pf.DEFAULTS) == []
    p = {**pf.DEFAULTS, "reduced_motion": True, "contrast": "high", "text_size": "xlarge", "font": "easy", "theme": "calm"}
    assert set(pf.css_classes(p)) == {
        "pref-calm-motion", "pref-contrast", "pref-text-xlarge", "pref-easy-font", "pref-theme-calm"
    }


def test_low_demand_day_ends_itself_the_next_day():
    d = hld.empty()
    assert not hld.is_low_demand(d, "2026-12-26")
    hld.set_low_demand(d, "2026-12-26", True)
    assert hld.is_low_demand(d, "2026-12-26") and not hld.is_low_demand(d, "2026-12-27")
    hld.set_low_demand(d, "2026-12-26", False)
    assert not hld.is_low_demand(d, "2026-12-26")


def test_reset_notes():
    d = hld.empty()
    hld.note_reset(d, "m3", "m1")
    assert hld.reset_by(d, "m3") == "m1"
    hld.clear_reset_note(d, "m3")
    assert hld.reset_by(d, "m3") is None


def test_thank_you_notes_privacy_and_limits():
    import gratitude as gr

    d = gr.empty()
    assert gr.send(d, "m1", "m3", "   ", "2026-12-26") is None
    n1 = gr.send(d, "m1", "m3", "Thank you for helping with the dishes", "2026-12-26")
    gr.send(d, "m2", "everyone", "Thanks for a good dinner", "2026-12-26")
    gr.send(d, "m3", "m1", "x" * 500, "2026-12-26")
    assert [n["by"] for n in gr.for_me(d, "m3")] == ["m1"]
    assert gr.for_me(d, "m4") == []  # nobody else's mail
    assert [n["by"] for n in gr.for_everyone(d)] == ["m2"]
    assert len(gr.for_me(d, "m1")[0]["text"]) == gr.MAX_LENGTH
    assert not gr.delete(d, n1["id"], "m4")
    assert gr.delete(d, n1["id"], "m3")  # the person it was to can remove it
    assert gr.for_me(d, "m3") == []


def test_event_previews_keep_only_allowed_values_and_a_photo():
    from datetime import datetime

    import previews as pv

    data: dict = {}
    e = {"id": "app_1_5"}
    assert pv.event_key(e) == "app_1_5"
    ext = {"owner": "Amy", "title": "Dentist", "start": datetime(2026, 12, 28, 9, 0)}
    assert pv.event_key(ext) == "Amy|Dentist|2026-12-28T09:00:00"
    entry = pv.save(data, "k", who=[" Grandma ", ""], how_long="  about 1 hour ", leave_early="sure", loudness="deafening", note="n" * 900)
    assert entry["who"] == ["Grandma"] and entry["how_long"] == "about 1 hour"
    assert entry["leave_early"] == "" and entry["loudness"] == "" and len(entry["note"]) == pv.MAX_NOTE
    pv.set_photo(data, "k", "abc.png")
    again = pv.save(data, "k", who=[], how_long="", leave_early="yes", loudness="quiet", note="")
    assert again["photo"] == "abc.png" and again["leave_early"] == "yes"  # saving details keeps the photo
    assert pv.has_anything(data["k"]) and not pv.has_anything({})


def test_only_real_pictures_are_accepted_and_names_are_random():
    import previews as pv

    assert pv.sniff_image(b"\x89PNG\r\n\x1a\n....") == ".png"
    assert pv.sniff_image(b"\xff\xd8\xff\xe0..") == ".jpg"
    assert pv.sniff_image(b"RIFF\x00\x00\x00\x00WEBPVP8 ") == ".webp"
    assert pv.sniff_image(b"<script>alert(1)</script>") is None
    assert pv.sniff_image(b"GIF89a") is None
    assert pv.new_photo_name(".png") != pv.new_photo_name(".png")
