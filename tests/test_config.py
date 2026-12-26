import importlib

import pytest

import config


def reload_config(monkeypatch, **env):
    for k in ("CALENDAR_FEEDS", "CALENDAR_ICS_URL", "HUB_TIMEZONE", "HUB_PORT", "HUB_DEV", "HUB_DB_PATH"):
        monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    return importlib.reload(config)


def test_defaults(monkeypatch):
    c = reload_config(monkeypatch)
    assert c.TIMEZONE == "America/Chicago" and c.PORT == 8080 and c.DEV is False
    assert c.CALENDAR_FEEDS == [{"owner": "Household", "url": ""}]
    assert str(c.DB_PATH) == "data/household.db"


def test_feeds_from_json_and_single_url(monkeypatch):
    c = reload_config(
        monkeypatch,
        CALENDAR_FEEDS='[{"owner": "Amy", "url": "https://a/x.ics"}, {"url": "https://b/y.ics"}]',
        CALENDAR_ICS_URL="https://shared/z.ics",
    )
    assert c.CALENDAR_FEEDS == [
        {"owner": "Amy", "url": "https://a/x.ics"},
        {"owner": "Household", "url": "https://b/y.ics"},
        {"owner": "Household", "url": "https://shared/z.ics"},
    ]


def test_bad_feed_settings_fail_loudly(monkeypatch):
    with pytest.raises(ValueError, match="not valid JSON"):
        reload_config(monkeypatch, CALENDAR_FEEDS="[nope")
    with pytest.raises(ValueError, match="must be a JSON list"):
        reload_config(monkeypatch, CALENDAR_FEEDS='{"url": "x"}')
    reload_config(monkeypatch)  # leave the module in its default state for other tests


def test_overrides(monkeypatch):
    c = reload_config(monkeypatch, HUB_TIMEZONE="America/New_York", HUB_PORT="9000", HUB_DEV="1", HUB_DB_PATH="/data/h.db")
    assert (c.TIMEZONE, c.PORT, c.DEV, str(c.DB_PATH)) == ("America/New_York", 9000, True, "/data/h.db")
    reload_config(monkeypatch)
