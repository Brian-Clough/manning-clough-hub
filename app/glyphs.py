"""Showing the hub's drawn icons in the page. See icons.py for the drawings themselves."""

from nicegui import ui

import icons


def show_icon(what: str, size: int = 28) -> None:
    """Draw `what` (an emoji or an icon key) at `size` px. Emoji we have no drawing for stay emoji."""
    key = what if what in icons.ICONS else icons.glyph_key(what)
    if key is None:
        ui.label(what).style(f"font-size:{round(size * 0.85)}px;line-height:1")
        return
    ui.html(
        f'<img src="/icons/{key}.svg" alt="" width="{size}" height="{size}" style="display:block">',
        sanitize=False,
    ).classes("shrink-0")


def show_face(member: dict, size: int = 28) -> None:
    show_icon(icons.face_key(member) or member.get("avatar", ""), size)
