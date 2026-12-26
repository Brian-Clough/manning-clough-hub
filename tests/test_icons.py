import icons


def test_every_mapped_emoji_has_a_drawing():
    assert set(icons.EMOJI_TO_KEY.values()) <= set(icons.ICONS)
    assert set(icons.MEMBER_FACES.values()) <= set(icons.ICONS)


def test_every_drawing_is_valid_svg_text():
    for key in icons.ICONS:
        body = icons.svg(key)
        assert body.startswith("<svg") and body.endswith("</svg>") and 'viewBox="0 0 48 48"' in body


def test_variation_selector_is_ignored_and_unknown_emoji_stay_emoji():
    assert icons.glyph_key("🛋️") == icons.glyph_key("🛋") == "sofa"
    assert icons.glyph_key("🦄") is None and icons.svg("nope") is None


def test_each_family_member_gets_their_own_face():
    assert len({icons.face_key({"id": i}) for i in ("m1", "m2", "m3", "m4")}) == 4
    assert icons.face_key({"id": "m9", "avatar": "👩"}) == "face_long"
