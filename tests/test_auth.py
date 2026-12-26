import pytest

import auth
from storage import load_section


@pytest.fixture(autouse=True)
def clean_failures():
    auth.reset_failures()
    yield
    auth.reset_failures()


def test_password_round_trip_and_wrong_password():
    auth.set_credential("m1", "password", "correct horse battery")
    assert auth.check("m1", "correct horse battery")
    assert not auth.check("m1", "wrong horse battery")


def test_secrets_are_stored_hashed_not_in_clear():
    auth.set_credential("m1", "password", "correct horse battery")
    stored = str(load_section("credentials"))
    assert "correct horse battery" not in stored
    entry = load_section("credentials")["m1"]
    assert set(entry) == {"kind", "salt", "hash"}


def test_same_password_gets_different_salts():
    auth.set_credential("m1", "password", "same-password-1")
    auth.set_credential("m2", "password", "same-password-1")
    creds = load_section("credentials")
    assert creds["m1"]["salt"] != creds["m2"]["salt"]
    assert creds["m1"]["hash"] != creds["m2"]["hash"]


def test_short_password_refused():
    with pytest.raises(ValueError):
        auth.set_credential("m1", "password", "short")
    assert not auth.has_credential("m1")


def test_cannot_overwrite_an_existing_sign_in():
    auth.set_credential("m1", "password", "first-password")
    with pytest.raises(ValueError):
        auth.set_credential("m1", "password", "second-password")
    assert auth.check("m1", "first-password")


def test_picture_pin_round_trip():
    picks = ["🐻", "🌙", "🚀", "🐙"]
    assert auth.valid_pin(picks)
    auth.set_credential("kid", "pin", auth.pin_to_secret(picks))
    assert auth.credential_kind("kid") == "pin"
    assert auth.check("kid", auth.pin_to_secret(picks))
    assert not auth.check("kid", auth.pin_to_secret(["🐻", "🌙", "🚀", "🍎"]))


def test_pin_must_be_four_known_pictures():
    assert not auth.valid_pin(["🐻", "🌙", "🚀"])
    assert not auth.valid_pin(["🐻", "🌙", "🚀", "💩"])


def test_pin_and_password_secrets_cannot_be_confused():
    auth.set_credential("m1", "password", "pin:0,1,2,3")
    assert auth.check("m1", "pin:0,1,2,3")  # it is just a (valid) password for this person


def test_lockout_after_repeated_misses_then_expires():
    auth.set_credential("m1", "password", "right-password")
    for i in range(auth.MAX_FAILURES):
        assert not auth.check("m1", "nope", now=100.0 + i)
    assert auth.seconds_locked("m1", now=105.0) > 0
    assert not auth.check("m1", "right-password", now=105.0)  # locked, even with the right one
    assert auth.check("m1", "right-password", now=100.0 + auth.LOCKOUT_SECONDS + 10)


def test_unknown_person_never_checks_true():
    assert not auth.check("nobody", "anything")


def test_reset_removes_the_sign_in_so_a_new_one_can_be_chosen():
    auth.set_credential("m3", "password", "old-password-1")
    for _ in range(auth.MAX_FAILURES):
        auth.check("m3", "wrong")
    assert auth.seconds_locked("m3") > 0
    auth.reset_credential("m3")
    assert not auth.has_credential("m3") and auth.seconds_locked("m3") == 0
    auth.set_credential("m3", "pin", auth.pin_to_secret(["🐻", "🌙", "🚀", "🐙"]))
    assert auth.credential_kind("m3") == "pin"
    auth.reset_credential("nobody")  # harmless
