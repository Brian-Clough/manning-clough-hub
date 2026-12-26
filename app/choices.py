"""'What could I do now?': each person's own board of things they like to do. No UI here.

Nobody is told what to pick. The board is a menu the person edits, plus a 'surprise me' for
when choosing is hard.
"""

import random

DEFAULT_CHOICES = [
    ("🎨", "Draw or colour"),
    ("🧱", "Build something"),
    ("🌳", "Go outside"),
    ("🎧", "Listen to music"),
    ("📚", "Look at a book"),
    ("🧩", "Do a puzzle"),
    ("🍎", "Have a snack"),
    ("🛋️", "Rest somewhere cosy"),
]


def seed() -> list[dict]:
    return [{"id": i, "icon": icon, "label": label, "hidden": False} for i, (icon, label) in enumerate(DEFAULT_CHOICES, 1)]


def mine(all_choices: dict, member_id: str) -> list[dict]:
    if member_id not in all_choices:
        all_choices[member_id] = seed()
    return all_choices[member_id]


def visible(items: list[dict]) -> list[dict]:
    return [c for c in items if not c["hidden"]]


def add(items: list[dict], label: str, icon: str = "✨") -> dict | None:
    label = label.strip()
    if not label:
        return None
    item = {"id": max((c["id"] for c in items), default=0) + 1, "icon": icon.strip() or "✨", "label": label, "hidden": False}
    items.append(item)
    return item


def set_hidden(items: list[dict], choice_id: int, hidden: bool) -> None:
    next(c for c in items if c["id"] == choice_id)["hidden"] = hidden


def remove(items: list[dict], choice_id: int) -> None:
    items[:] = [c for c in items if c["id"] != choice_id]


def surprise(items: list[dict], rng: random.Random | None = None) -> dict | None:
    shown = visible(items)
    return (rng or random).choice(shown) if shown else None
