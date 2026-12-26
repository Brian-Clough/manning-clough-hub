"""How each person is feeling. No UI here.

Rules:
- Everyone's status is visible to everyone in the family.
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


def set_status(member: dict, icon: str, label: str) -> None:
    member["icon"] = icon
    member["status"] = label


def raise_card(member: dict, card_id: str) -> bool:
    if card(card_id) is None:
        return False
    member["support"] = card_id
    return True


def take_down_card(member: dict) -> None:
    member["support"] = None


def what_viewer_sees(viewer_id: str, member: dict) -> dict:
    """What `viewer_id` sees of `member`: their status and any raised support card, the same for
    everyone. (`viewer_id` is kept so the rule can change in one place.)"""
    return {
        "status": (member["icon"], member["status"]),
        "card": card(member.get("support") or ""),
    }
