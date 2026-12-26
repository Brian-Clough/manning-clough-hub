"""Thank-you notes. A way to say 'I noticed what you did', in place of stars or rewards. No UI here.

A note is to one person (only they see it) or to everyone (the whole house sees it). Nothing is
counted, ranked or tracked.
"""

MAX_LENGTH = 280


def empty() -> dict:
    return {"notes": [], "next_id": 1}


def send(data: dict, by: str, to: str, text: str, date: str) -> dict | None:
    """`to` is a member id, or "everyone"."""
    text = text.strip()[:MAX_LENGTH]
    if not text:
        return None
    note = {"id": data["next_id"], "by": by, "to": to, "text": text, "date": date}
    data["next_id"] += 1
    data["notes"].append(note)
    return note


def for_me(data: dict, member_id: str) -> list[dict]:
    """Notes meant for this person, newest first."""
    return [n for n in reversed(data["notes"]) if n["to"] == member_id]


def for_everyone(data: dict) -> list[dict]:
    return [n for n in reversed(data["notes"]) if n["to"] == "everyone"]


def delete(data: dict, note_id: int, member_id: str) -> bool:
    """The person who wrote it, or the person it was to, can remove it."""
    before = len(data["notes"])
    data["notes"] = [n for n in data["notes"] if not (n["id"] == note_id and member_id in (n["by"], n["to"]))]
    return len(data["notes"]) < before
