"""Household-wide settings that anyone can change, and notes about sign-in resets. No UI here."""


def empty() -> dict:
    return {"low_demand_date": "", "resets": {}}


def is_low_demand(data: dict, today: str) -> bool:
    """A low-demand day lasts only the day it was chosen, so nobody has to remember to turn it off."""
    return data.get("low_demand_date") == today


def set_low_demand(data: dict, today: str, on: bool) -> None:
    data["low_demand_date"] = today if on else ""


def note_reset(data: dict, member_id: str, by_member_id: str) -> None:
    data.setdefault("resets", {})[member_id] = by_member_id


def reset_by(data: dict, member_id: str) -> str | None:
    return data.get("resets", {}).get(member_id)


def clear_reset_note(data: dict, member_id: str) -> None:
    data.get("resets", {}).pop(member_id, None)
