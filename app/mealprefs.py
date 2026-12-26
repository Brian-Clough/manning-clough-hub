"""Meal votes and safe foods. No UI here.

Everyone has a say on every meal card: "Yes please", "Fine", or "Can't do this one". A "can't"
is a veto: the meal can't be added to the week until that person changes their mind, and nobody
is asked why. Vetoes are shown as a count, not a name. "Safe for me" marks a meal the person
can always eat, so the plan can make sure everyone has something.

prefs = {"votes": {meal_name: {member_id: "yes" | "fine" | "no"}}, "safe": {member_id: [meal_name]}}
"""

VOTES = ("yes", "fine", "no")


def empty() -> dict:
    return {"votes": {}, "safe": {}}


def cast(prefs: dict, meal: str, member_id: str, vote: str) -> None:
    """Record a vote; casting the same vote again takes it back."""
    if vote not in VOTES:
        raise ValueError(f"vote must be one of {VOTES}")
    by_member = prefs.setdefault("votes", {}).setdefault(meal, {})
    if by_member.get(member_id) == vote:
        del by_member[member_id]
    else:
        by_member[member_id] = vote
    if not by_member:
        del prefs["votes"][meal]


def my_vote(prefs: dict, meal: str, member_id: str) -> str | None:
    return prefs.get("votes", {}).get(meal, {}).get(member_id)


def toggle_safe(prefs: dict, meal: str, member_id: str) -> None:
    safe = prefs.setdefault("safe", {}).setdefault(member_id, [])
    if meal in safe:
        safe.remove(meal)
    else:
        safe.append(meal)


def is_safe_for(prefs: dict, meal: str, member_id: str) -> bool:
    return meal in prefs.get("safe", {}).get(member_id, [])


def tally(prefs: dict, meal: str) -> dict:
    votes = prefs.get("votes", {}).get(meal, {})
    return {
        "yes": sum(v == "yes" for v in votes.values()),
        "fine": sum(v == "fine" for v in votes.values()),
        "no": sum(v == "no" for v in votes.values()),
        "safe_for": [m for m, meals in prefs.get("safe", {}).items() if meal in meals],
    }


def can_add_to_week(prefs: dict, meal: str) -> tuple[bool, str]:
    n = tally(prefs, meal)["no"]
    if n:
        who = "Someone" if n == 1 else f"{n} people"
        return False, f"{who} can't do this one. It can go in the week once that changes."
    return True, ""


def without_a_safe_option(prefs: dict, week_meals: list[str], member_ids: list[str]) -> list[str]:
    """People who have named safe foods but have none in this week's plan. People who have not
    named any are left out: we don't know yet, and it isn't a gap to point at."""
    result = []
    for m in member_ids:
        named = prefs.get("safe", {}).get(m, [])
        if named and not any(meal in named for meal in week_meals):
            result.append(m)
    return result
