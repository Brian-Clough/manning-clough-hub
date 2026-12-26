"""Ideas the household agrees on together, and things to talk about. No UI here.

A proposal is visible to everyone, but it only asks the people it affects. Each affected person
answers in their own words:  "in" (👍 I'm in), "ok" (🙂 I can live with it), "unsure" (🤔 Not sure
yet) or "no" (✋ Not for me). It counts as agreed when every affected person has answered "in" or
"ok". Any "unsure" or "no" puts it on the list of things to talk about. Answers are private to the
person who gave them: everyone else sees only how many have answered. There are no deadlines,
no reminders and nothing turns red.

together = {"proposals": [...], "topics": [...], "next_id": 1}
"""

ANSWERS = ("in", "ok", "unsure", "no")
AGREEING = ("in", "ok")


def empty() -> dict:
    return {"proposals": [], "topics": [], "next_id": 1}


def _take_id(data: dict) -> int:
    n = data.get("next_id", 1)
    data["next_id"] = n + 1
    return n


def propose(data: dict, by: str, title: str, details: str, affects: list[str], everyone: list[str]) -> dict | None:
    title = title.strip()
    if not title:
        return None
    affected = [m for m in everyone if m in affects] or list(everyone)
    p = {
        "id": _take_id(data),
        "title": title,
        "details": details.strip(),
        "by": by,
        "affects": affected,
        "answers": {},
        "withdrawn": False,
    }
    data["proposals"].append(p)
    return p


def find(data: dict, proposal_id: int) -> dict | None:
    return next((p for p in data["proposals"] if p["id"] == proposal_id), None)


def answer(proposal: dict, member_id: str, value: str) -> bool:
    """Record or take back an answer. Only affected people can answer; the same answer again
    takes it back. Returns False if it was refused."""
    if value not in ANSWERS or member_id not in proposal["affects"] or proposal["withdrawn"]:
        return False
    if proposal["answers"].get(member_id) == value:
        del proposal["answers"][member_id]
    else:
        proposal["answers"][member_id] = value
    return True


def withdraw(proposal: dict, member_id: str) -> bool:
    if member_id != proposal["by"]:
        return False
    proposal["withdrawn"] = True
    return True


def state(proposal: dict) -> str:
    """'withdrawn', 'agreed', 'talk' (someone is unsure or says no) or 'open' (still hearing)."""
    if proposal["withdrawn"]:
        return "withdrawn"
    answers = proposal["answers"]
    if any(v not in AGREEING for v in answers.values()):
        return "talk"
    if all(m in answers for m in proposal["affects"]):
        return "agreed"
    return "open"


def progress(proposal: dict) -> tuple[int, int]:
    """(how many affected people have answered, how many are affected)"""
    return sum(m in proposal["answers"] for m in proposal["affects"]), len(proposal["affects"])


def needs_my_answer(proposal: dict, member_id: str) -> bool:
    return (
        member_id in proposal["affects"]
        and member_id not in proposal["answers"]
        and not proposal["withdrawn"]
    )


# --- topics to talk about ---
def add_topic(data: dict, by: str, text: str) -> dict | None:
    text = text.strip()
    if not text:
        return None
    topic = {"id": _take_id(data), "text": text, "by": by, "done": False, "note": ""}
    data["topics"].append(topic)
    return topic


def settle_topic(data: dict, topic_id: int, note: str = "") -> None:
    topic = next(t for t in data["topics"] if t["id"] == topic_id)
    topic["done"] = True
    topic["note"] = note.strip()


def reopen_topic(data: dict, topic_id: int) -> None:
    next(t for t in data["topics"] if t["id"] == topic_id)["done"] = False


def agenda(data: dict) -> dict:
    """What to talk about: proposals where someone is unsure or says no, plus open topics."""
    return {
        "proposals": [p for p in data["proposals"] if state(p) == "talk"],
        "topics": [t for t in data["topics"] if not t["done"]],
    }
