"""Event previews: what to expect, so an outing isn't a surprise. No UI here.

Anyone can add or change a preview. It is information, not an instruction.
"""

import secrets

LOUDNESS = ("quiet", "some noise", "loud")
LEAVE_EARLY = ("yes", "no", "not sure")
MAX_NOTE = 400
MAX_PHOTO_BYTES = 5_000_000


def event_key(event: dict) -> str:
    """A steady name for an event, for calendar entries that have no id of their own."""
    if event.get("id"):
        return str(event["id"])
    return f"{event.get('owner', '')}|{event.get('title', '')}|{event['start'].isoformat()}"


def get(data: dict, key: str) -> dict:
    return data.get(key, {})


def save(data: dict, key: str, *, who: list[str], how_long: str, leave_early: str, loudness: str, note: str) -> dict:
    """Store a preview, dropping anything not in the allowed choices rather than guessing."""
    entry = {
        "who": [w.strip() for w in who if w.strip()][:20],
        "how_long": how_long.strip()[:60],
        "leave_early": leave_early if leave_early in LEAVE_EARLY else "",
        "loudness": loudness if loudness in LOUDNESS else "",
        "note": note.strip()[:MAX_NOTE],
        "photo": data.get(key, {}).get("photo", ""),
    }
    data[key] = entry
    return entry


def set_photo(data: dict, key: str, filename: str) -> None:
    data.setdefault(key, {"who": [], "how_long": "", "leave_early": "", "loudness": "", "note": "", "photo": ""})
    data[key]["photo"] = filename


def sniff_image(head: bytes) -> str | None:
    """Return a safe file extension if these first bytes are really a PNG, JPEG or WebP picture."""
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if head.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return ".webp"
    return None


def new_photo_name(extension: str) -> str:
    return secrets.token_hex(12) + extension


def has_anything(entry: dict) -> bool:
    return any(entry.get(k) for k in ("who", "how_long", "leave_early", "loudness", "note", "photo"))
