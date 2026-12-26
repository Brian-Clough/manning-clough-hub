"""The hub's own drawn icons. No UI code here.

Every icon is a small SVG on a 48x48 grid: soft pastel fills, one dark sage outline, round ends.
`glyph_key(text)` says whether we have a drawing for an emoji; anything we don't draw (an emoji a
person typed themselves, say) is simply shown as the emoji it is.
"""

INK = "#3d4f43"
SAGE = "#cfe0d2"
SAND = "#f3e6c6"
CLAY = "#f0cdb9"
SKY = "#cfe3ec"
LILAC = "#ddd6ec"
BUTTER = "#f7e9a6"
ROSE = "#f2cfd2"
WHITE = "#fffdf7"
SKIN = "#f6e2cf"

_EYES = f'<circle cx="19" cy="26" r="1.7" fill="{INK}" stroke="none"/><circle cx="29" cy="26" r="1.7" fill="{INK}" stroke="none"/>'
_SMILE = '<path d="M19.5 32 q4.5 4 9 0"/>'


def _face(hair_back: str = "", hair_front: str = "") -> str:
    return f'{hair_back}<circle cx="24" cy="27" r="13" fill="{SKIN}"/>{hair_front}{_EYES}{_SMILE}'


def _dots(*points: tuple[int, int], r: float = 1.8) -> str:
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}" stroke="none"/>' for x, y in points)


ICONS: dict[str, str] = {
    # --- navigation ---
    "home": (
        f'<path d="M10 22 V39 q0 2 2 2 H36 q2 0 2-2 V22" fill="{SAND}"/>'
        f'<path d="M5 24 L24 8 L43 24 Z" fill="{CLAY}"/>'
        f'<path d="M20 41 V31 q0-2 2-2 h4 q2 0 2 2 V41" fill="{SAGE}"/>'
    ),
    "schedules": (
        f'<rect x="10" y="9" width="28" height="32" rx="4" fill="{SKY}"/>'
        f'<rect x="18" y="5" width="12" height="7" rx="2.5" fill="{SAND}"/>'
        '<path d="M16 22 l2.5 2.5 L23 19.5 M27 22.5 h7 M16 32 l2.5 2.5 L23 29.5 M27 32.5 h7"/>'
    ),
    "items": (
        '<path d="M15 20 L21 9 M33 20 L27 9"/>'
        f'<path d="M7 20 H41 L37 38 q-0.5 3-3.5 3 H14.5 q-3 0-3.5-3 Z" fill="{CLAY}"/>'
        '<path d="M18 26 V35 M24 26 V35 M30 26 V35"/>'
    ),
    "together": (
        f'<path d="M24 39 C10 29 7 19 13 14 C17.5 10.5 22 13 24 17.5 C26 13 30.5 10.5 35 14 C41 19 38 29 24 39 Z" fill="{ROSE}"/>'
    ),
    "calendar": (
        f'<rect x="7" y="11" width="34" height="30" rx="5" fill="{WHITE}"/>'
        f'<path d="M7 21 V16 q0-5 5-5 H36 q5 0 5 5 V21 Z" fill="{SAGE}"/>'
        '<path d="M16 7 V14 M32 7 V14"/>'
        + _dots((16, 28), (24, 28), (32, 28), (16, 35), (24, 35))
    ),
    "settings": (
        '<path d="M9 15 H39 M9 24 H39 M9 33 H39"/>'
        f'<circle cx="17" cy="15" r="4" fill="{SAND}"/><circle cx="31" cy="24" r="4" fill="{SKY}"/>'
        f'<circle cx="21" cy="33" r="4" fill="{CLAY}"/>'
    ),
    "switch": (
        '<path d="M10 18 H34 M28 11 L35 18 L28 25 M38 32 H14 M20 25 L13 32 L20 39"/>'
    ),
    # --- people ---
    "face_long": _face(
        hair_back=f'<path d="M11 28 C9 13 17 8 24 8 C31 8 39 13 37 28 C37 35 35 39 31 40 L17 40 C13 39 11 35 11 28 Z" fill="{CLAY}"/>',
        hair_front=f'<path d="M12 25 C14 15 20 13 24 13 C28 13 34 15 36 25 C32 19 28 17 24 17 C20 17 16 19 12 25 Z" fill="{CLAY}"/>',
    ),
    "face_short": _face(
        hair_front='<path d="M11 24 C10 12 18 8 24 8 C31 8 39 12 37 24 C34 18 30 16 24 16 C18 16 14 18 11 24 Z" fill="#b99a7c"/>'
    ),
    "face_curly": _face(
        hair_back=f'<circle cx="13" cy="19" r="6" fill="{BUTTER}"/><circle cx="21" cy="13" r="6.5" fill="{BUTTER}"/>'
        f'<circle cx="30" cy="13" r="6.5" fill="{BUTTER}"/><circle cx="36" cy="20" r="6" fill="{BUTTER}"/>',
    ),
    "face_spiky": _face(
        hair_front=f'<path d="M12 23 L13 12 L18 17 L21 8 L26 16 L31 9 L33 17 L37 12 L36 23 C32 17 16 17 12 23 Z" fill="{SAGE}"/>'
    ),
    # --- how I'm feeling ---
    "leaf": (
        f'<path d="M9 39 C6 20 19 8 41 7 C42 29 31 41 11 39 Z" fill="{SAGE}"/>'
        '<path d="M9 39 C17 29 25 20 35 13"/>'
    ),
    "battery": (
        f'<rect x="5" y="15" width="33" height="18" rx="4.5" fill="{WHITE}"/><path d="M42 21 V27"/>'
        f'<rect x="9" y="19" width="7" height="10" rx="2" fill="{CLAY}" stroke="none"/>'
    ),
    "bolt": f'<path d="M28 5 L11 27 H22 L19 43 L37 20 H26 Z" fill="{BUTTER}"/>',
    "smile": f'<circle cx="24" cy="24" r="17" fill="{BUTTER}"/>' + _dots((18, 20), (30, 20)) + '<path d="M16 28 q8 8 16 0"/>',
    "calm": f'<circle cx="24" cy="24" r="17" fill="{SKY}"/>' + _dots((18, 21), (30, 21)) + '<path d="M18 30 q6 3 12 0"/>',
    "think": (
        f'<circle cx="24" cy="24" r="17" fill="{LILAC}"/>' + _dots((18, 21), (30, 21))
        + '<path d="M17 31 q3-2.5 5 0 t7 0"/>'
    ),
    "thumb": (
        f'<path d="M7 22 H14 V40 H7 Z" fill="{SKY}"/>'
        f'<path d="M14 24 L21 8 q4 0 4.5 4 L24 19 H37 q4.5 0 4 4.5 L39 35 q-1 5-5 5 H14 Z" fill="{SAGE}"/>'
    ),
    "hand": (
        f'<path d="M14 27 L9.5 21 q-1.5-2.5 1-3.5 q2.5-1 4 1.5 L16 22 V13 q0-3 3-3 t3 3 V9 q0-3 3-3 t3 3 V10 q0-3 3-3 t3 3 V15 q0-3 3-3 t3 3 V29 q0 12-12 12 q-8 0-12-9 Z" fill="{SAND}"/>'
    ),
    # --- support cards ---
    "quiet": (
        f'<path d="M30 7 C16 7 8 19 12 31 C16 42 33 44 41 33 C28 35 21 21 30 7 Z" fill="{LILAC}"/>'
        '<path d="M33 13 h6 l-6 7 h6"/>'
    ),
    "words": (
        f'<path d="M8 13 q0-4 4-4 H36 q4 0 4 4 V27 q0 4-4 4 H22 L13 39 V31 H12 q-4 0-4-4 Z" fill="{SKY}"/>'
        + _dots((17, 20), (24, 20), (31, 20))
    ),
    "company": (
        f'<circle cx="17" cy="16" r="6" fill="{CLAY}"/><circle cx="31" cy="16" r="6" fill="{BUTTER}"/>'
        f'<path d="M6 41 q0-14 11-14 q4 0 7 3 q3-3 7-3 q11 0 11 14 Z" fill="{SAGE}"/>'
    ),
    # --- routines & things ---
    "toothbrush": (
        f'<path d="M10 39 L29 20" stroke="{INK}" stroke-width="8.5"/><path d="M10 39 L29 20" stroke="{SKY}" stroke-width="4.2"/>'
        f'<path d="M28 21 L36 13" stroke="{INK}" stroke-width="8.5"/><path d="M28 21 L36 13" stroke="{WHITE}" stroke-width="4.2"/>'
        '<path d="M34 9 l5 5 M37 6 l5 5" stroke-width="1.8"/>'
    ),
    "shirt": f'<path d="M17 7 q7 5 14 0 L42 14 L37 21 L33 19 V40 q0 1-1 1 H16 q-1 0-1-1 V19 L11 21 L6 14 Z" fill="{SKY}"/>',
    "shoe": (
        f'<path d="M5 31 V24 q0-2 2-2 h5 q3 0 5 3 q3 3 8 3 h8 q7 0 10 5 v4 q0 2-2 2 H8 q-3 0-3-4 Z" fill="{CLAY}"/>'
        '<path d="M5 37 H43 M17 24 l3-3 M22 27 l3-3"/>'
    ),
    "backpack": (
        f'<path d="M13 17 q0-10 11-10 t11 10 V38 q0 4-4 4 H17 q-4 0-4-4 Z" fill="{SAGE}"/>'
        f'<rect x="17" y="27" width="14" height="10" rx="3" fill="{SAND}"/>'
        '<path d="M20 8 q4-5 8 0 M18 21 H30"/>'
    ),
    "apple": (
        f'<path d="M24 14 C16 8 7 14 9 26 C11 38 18 43 24 40 C30 43 37 38 39 26 C41 14 32 8 24 14 Z" fill="{CLAY}"/>'
        f'<path d="M24 14 q0-5 3-8"/><path d="M28 10 q5-3 9 0 q-3 4-9 0 Z" fill="{SAGE}"/>'
    ),
    "headphones": (
        '<path d="M9 28 V24 C9 13 16 8 24 8 S39 13 39 24 V28"/>'
        f'<rect x="6" y="26" width="9" height="14" rx="4" fill="{LILAC}"/><rect x="33" y="26" width="9" height="14" rx="4" fill="{LILAC}"/>'
    ),
    "bath": (
        f'<path d="M5 24 H43 V28 q0 11-10 11 H15 Q5 39 5 28 Z" fill="{SKY}"/>'
        '<path d="M12 39 l-2 4 M36 39 l2 4 M12 24 V13 q0-4 4-4"/>'
        f'<circle cx="26" cy="15" r="3" fill="{WHITE}"/><circle cx="33" cy="11" r="2" fill="{WHITE}"/>'
    ),
    "bed": (
        '<path d="M5 38 V12 M5 31 H43 V38"/>'
        f'<rect x="8" y="21" width="13" height="8" rx="4" fill="{WHITE}"/>'
        f'<path d="M23 31 V25 q0-2 2-2 H38 q5 0 5 5 V31 Z" fill="{LILAC}"/>'
    ),
    "tooth": (
        f'<path d="M13 10 C18 7 21 10 24 10 C27 10 30 7 35 10 C40 14 36 24 34 32 C33 38 31 41 29 41 C27 41 27 33 24 33 C21 33 21 41 19 41 C17 41 15 38 14 32 C12 24 8 14 13 10 Z" fill="{WHITE}"/>'
    ),
    "book": (
        f'<path d="M24 12 C18 8 10 8 5 10 V38 C10 36 18 36 24 40 C30 36 38 36 43 38 V10 C38 8 30 8 24 12 Z" fill="{SKY}"/>'
        '<path d="M24 12 V40"/>'
    ),
    "books": (
        f'<rect x="7" y="9" width="10" height="32" rx="2" fill="{CLAY}"/><rect x="19" y="13" width="10" height="28" rx="2" fill="{SKY}"/>'
        f'<rect x="31" y="9" width="10" height="32" rx="2" fill="{SAGE}"/><path d="M7 17 H17 M31 17 H41"/>'
    ),
    "tree": (
        f'<path d="M24 42 V27"/><circle cx="15" cy="23" r="8" fill="{SAGE}"/><circle cx="33" cy="23" r="8" fill="{SAGE}"/>'
        f'<circle cx="24" cy="17" r="11" fill="{SAGE}"/>'
    ),
    "palette": (
        f'<path d="M24 6 C12 6 5 15 6 26 C7 37 17 42 23 40 C28 38 24 33 28 31 C32 29 42 33 42 23 C42 13 34 6 24 6 Z" fill="{SAND}"/>'
        f'<circle cx="16" cy="20" r="3" fill="{CLAY}"/><circle cx="25" cy="14" r="3" fill="{SKY}"/>'
        f'<circle cx="33" cy="20" r="3" fill="{SAGE}"/><circle cx="14" cy="30" r="3" fill="{LILAC}"/>'
    ),
    "puzzle": (
        f'<path d="M8 14 H19 a4 4 0 1 1 8 0 H40 V26 a4 4 0 1 0 0 8 V41 H8 Z" fill="{SAGE}"/>'
    ),
    "blocks": (
        f'<rect x="6" y="27" width="16" height="13" rx="2.5" fill="{CLAY}"/><rect x="26" y="27" width="16" height="13" rx="2.5" fill="{SAND}"/>'
        f'<rect x="16" y="12" width="16" height="13" rx="2.5" fill="{SKY}"/>'
    ),
    "sofa": (
        f'<rect x="9" y="12" width="30" height="16" rx="5" fill="{LILAC}"/>'
        f'<path d="M5 27 q0-4 4-4 q4 0 4 4 V30 H35 V27 q0-4 4-4 q4 0 4 4 V37 H5 Z" fill="{SAGE}"/>'
        '<path d="M10 37 v4 M38 37 v4"/>'
    ),
    "sparkle": (
        f'<path d="M22 8 Q24 24 40 26 Q24 28 22 44 Q20 28 4 26 Q20 24 22 8 Z" fill="{BUTTER}"/>'
        f'<path d="M38 5 Q38.5 9.5 43 10 Q38.5 10.5 38 15 Q37.5 10.5 33 10 Q37.5 9.5 38 5 Z" fill="{BUTTER}"/>'
    ),
    "star": f'<path d="M24 6 L29.5 18 L42.5 19.5 L33 28.5 L35.5 41.5 L24 35 L12.5 41.5 L15 28.5 L5.5 19.5 L18.5 18 Z" fill="{BUTTER}"/>',
    "moon": f'<path d="M31 7 C17 8 9 20 13 32 C17 43 33 44 41 33 C28 35 22 21 31 7 Z" fill="{BUTTER}"/>',
    "sun": (
        f'<circle cx="24" cy="24" r="9" fill="{BUTTER}"/>'
        '<path d="M24 6 V10 M24 38 V42 M6 24 H10 M38 24 H42 M11 11 l3 3 M34 34 l3 3 M37 11 l-3 3 M14 34 l-3 3"/>'
    ),
    "sunrise": (
        f'<path d="M12 32 a12 12 0 0 1 24 0 Z" fill="{BUTTER}"/>'
        '<path d="M5 32 H43 M12 39 H36 M24 12 V16 M10 18 l3 3 M38 18 l-3 3"/>'
    ),
    "sunset": (
        f'<path d="M12 32 a12 12 0 0 1 24 0 Z" fill="{CLAY}"/>'
        '<path d="M5 32 H43 M12 39 H36 M24 12 V16 M10 18 l3 3 M38 18 l-3 3"/>'
    ),
    "plate": (
        f'<circle cx="27" cy="24" r="15" fill="{WHITE}"/><circle cx="27" cy="24" r="8.5"/>'
        '<path d="M6 8 V19 M9.5 8 V19 M6 14 H9.5 M7.75 19 V41"/>'
    ),
    "salad": (
        f'<path d="M12 25 q2-10 10-11 q0 9-10 11 Z" fill="{SAGE}"/><path d="M26 25 q0-10 9-12 q2 9-9 12 Z" fill="{CLAY}"/>'
        f'<path d="M6 25 H42 q0 14-18 14 T6 25 Z" fill="{SAND}"/>'
    ),
    "note": (
        f'<rect x="6" y="11" width="36" height="26" rx="4" fill="{ROSE}"/><path d="M7 14 L24 27 L41 14"/>'
    ),
}

# Emoji (without the variation selector) -> the key of the icon that replaces it.
EMOJI_TO_KEY = {
    "👩": "face_long", "🧑": "face_short", "🧒": "face_curly",
    "🌿": "leaf", "🔋": "battery", "⚡": "bolt", "😊": "smile", "🙂": "smile", "🤔": "think", "👍": "thumb", "✋": "hand", "🙋": "hand",
    "🤫": "quiet", "💬": "words", "🫂": "company",
    "🪥": "toothbrush", "👕": "shirt", "👟": "shoe", "🎒": "backpack", "🍎": "apple", "🎧": "headphones", "🛁": "bath",
    "🛌": "bed", "🦷": "tooth", "📖": "book", "📚": "books", "🌳": "tree", "🎨": "palette", "🧩": "puzzle", "🧱": "blocks",
    "🛋": "sofa", "✨": "sparkle", "⭐": "star", "🌙": "moon", "☀": "sun", "🌅": "sunrise", "🌆": "sunset", "🍽": "plate",
    "🥗": "salad", "💌": "note", "🏠": "home", "📋": "schedules", "🧺": "items", "🤝": "together", "📅": "calendar",
}

# People keep their own face, chosen by member id first so two children never look the same.
MEMBER_FACES = {"m1": "face_long", "m2": "face_short", "m3": "face_curly", "m4": "face_spiky"}


def glyph_key(text: str) -> str | None:
    """The icon that stands in for this emoji, or None if we haven't drawn one."""
    return EMOJI_TO_KEY.get((text or "").replace("\ufe0f", "").strip())


def face_key(member: dict) -> str | None:
    return MEMBER_FACES.get(member.get("id")) or glyph_key(member.get("avatar", ""))


def svg(key: str) -> str | None:
    inner = ICONS.get(key)
    if inner is None:
        return None
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none" '
        f'stroke="{INK}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">{inner}</svg>'
    )
