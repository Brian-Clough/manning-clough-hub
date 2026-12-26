"""Settings read from the environment, with local-development defaults.

HUB_DB_PATH        SQLite file (default data/household.db). In production, point this at a
                   persistent volume.
HUB_TIMEZONE       IANA timezone for "today" and calendar times (default America/Chicago).
HUB_PORT           Port to serve on (default 8080).
HUB_BACKUP_DIR     Where nightly database copies go (default: a "backups" folder next to the database).
HUB_PHOTO_DIR      Where event photos are kept (default: a "photos" folder next to the database).
HUB_BACKUPS        Set to "off" to switch automatic backups off (used by the tests).
HUB_BACKUP_KEEP    How many copies to keep (default 14).
HUB_STORAGE_SECRET  Signs the cookie that keeps a device signed in. If unset, one is generated
                   on first start and kept in the database (so sign-ins survive restarts).
HUB_DEV            Set to 1 for auto-reload while developing. Leave unset in production.
CALENDAR_FEEDS     JSON list of feeds, e.g. [{"owner": "Amy", "url": "https://.../basic.ics"}].
CALENDAR_ICS_URL   A single shared feed (kept for backwards compatibility).
"""

import json
import os
from pathlib import Path


def _feeds() -> list[dict[str, str]]:
    raw = os.getenv("CALENDAR_FEEDS", "").strip()
    feeds: list[dict[str, str]] = []
    if raw:
        try:
            loaded = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"CALENDAR_FEEDS is not valid JSON: {exc}") from exc
        if not isinstance(loaded, list) or not all(
            isinstance(f, dict) and "url" in f for f in loaded
        ):
            raise ValueError('CALENDAR_FEEDS must be a JSON list of {"owner": ..., "url": ...}')
        feeds = [{"owner": str(f.get("owner", "Household")), "url": str(f["url"])} for f in loaded]
    single = os.getenv("CALENDAR_ICS_URL", "").strip()
    if single:
        feeds.append({"owner": "Household", "url": single})
    return feeds or [{"owner": "Household", "url": ""}]


DB_PATH = Path(os.getenv("HUB_DB_PATH", "data/household.db"))
TIMEZONE = os.getenv("HUB_TIMEZONE", "America/Chicago")
PORT = int(os.getenv("HUB_PORT", "8080"))
DEV = os.getenv("HUB_DEV", "") == "1"
CALENDAR_FEEDS = _feeds()
STORAGE_SECRET = os.getenv("HUB_STORAGE_SECRET", "").strip()
BACKUP_DIR = Path(os.getenv("HUB_BACKUP_DIR", "") or DB_PATH.parent / "backups")
BACKUP_KEEP = max(1, int(os.getenv("HUB_BACKUP_KEEP", "14")))
BACKUPS_ENABLED = os.getenv("HUB_BACKUPS", "on").lower() != "off"
PHOTO_DIR = Path(os.getenv("HUB_PHOTO_DIR", "") or DB_PATH.parent / "photos")
