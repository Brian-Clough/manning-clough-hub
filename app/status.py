"""How each person is feeling, and who gets to see it. No UI here.

Rules:
- A status is private unless its owner shares it. Others see only the name.
- Only the owner can change their own status or card.
- A support card ("I need quiet") is a message the person chooses to send, so it is shown to
  everyone until they take it down. Nothing is recorded as history.
"""

# Wording is a starting point to be rewritten with the kids who will use it.
SUPPORT_CARDS = [
    {
        "id": "quiet",
        "icon": "🤫",
        "title": "I need quiet",
        "note": "You don't need to answer. Thank you for the space.",
    },
    {
        "id": "words",
        "icon": "💬",
        "title": "Words are hard right now",
        "note": "Yes or no questions, pointing and waiting are all okay.",
    },
    {
        "id": "company",
        "icon": "🫂",
        "title": "Company, no talking",
        "note": "I'd like you near me. We don't have to talk.",
    },
    {
        "id": "help",
        "icon": "🙋",
        "title": "I need a hand",
        "note": "Please check in gently. I may not be able to explain yet.",
    },
]


def card(card_id: str) -> dict | None:
    return next((c for c in SUPPORT_CARDS if c["id"] == card_id), None)


def set_status(member: dict, icon: str, label: str, shared: bool) -> None:
    member["icon"] = icon
    member["status"] = label
    member["status_shared"] = bool(shared)


def share_status(member: dict, shared: bool) -> None:
    member["status_shared"] = bool(shared)


def raise_card(member: dict, card_id: str) -> bool:
    if card(card_id) is None:
        return False
    member["support"] = card_id
    return True


def take_down_card(member: dict) -> None:
    member["support"] = None


def what_viewer_sees(viewer_id: str, member: dict) -> dict:
    """What `viewer_id` may see of `member`: their own status always; someone else's only if
    shared; a raised support card always. Returns {"status": (icon, label) | None, "card": dict | None,
    "private_note": bool} where private_note is true when the viewer is the owner and it is not shared."""
    own = viewer_id == member["id"]
    shared = bool(member.get("status_shared"))
    status = (member["icon"], member["status"]) if (own or shared) else None
    return {
        "status": status,
        "card": card(member.get("support") or ""),
        "private_note": own and not shared,
    }
