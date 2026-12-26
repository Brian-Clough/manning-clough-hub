"""The 'who's using this?' screen: pick yourself, then sign in or set up your sign-in."""

from nicegui import app, ui

import auth
from glyphs import show_face
import icons

CARD = "w-full max-w-md mx-auto p-6 rounded-2xl bg-[#fcfaf5] border border-[#e5dec9]"


def signed_in_member_id(members: list[dict]) -> str | None:
    member_id = app.storage.user.get("member_id")
    return member_id if any(m["id"] == member_id for m in members) else None


def sign_out() -> None:
    app.storage.user.pop("member_id", None)
    ui.navigate.to("/")


def _finish(member_id: str) -> None:
    app.storage.user["member_id"] = member_id
    ui.navigate.to("/")


def _pin_pad(on_complete) -> None:
    """Twelve pictures; tap four. Calls on_complete(list_of_emoji) after the fourth."""
    picks: list[str] = []
    shown = ui.label("").classes("text-4xl h-12 tracking-widest text-center w-full")

    def tap(emoji: str) -> None:
        picks.append(emoji)
        shown.text = " ".join(picks)
        if len(picks) == auth.PIN_LENGTH:
            chosen = picks.copy()
            picks.clear()
            shown.text = ""
            on_complete(chosen)

    def clear() -> None:
        picks.clear()
        shown.text = ""

    with ui.grid(columns=4).classes("gap-2 w-full"):
        for emoji in auth.PIN_EMOJI:
            ui.button(emoji, on_click=lambda _, e=emoji: tap(e)).props("flat rounded size=xl").classes(
                "bg-white border border-[#e5dec9]"
            )
    ui.button("Start again", on_click=clear).props("flat dense rounded")


def render_signin(members: list[dict], reset_notes: dict | None = None, on_new_signin=None) -> None:
    reset_notes = reset_notes or {}
    box = ui.column().classes("w-full max-w-md mx-auto p-4 gap-4")

    def pick_person() -> None:
        box.clear()
        with box:
            ui.label("Who's using this?").classes("font-serif-title text-2xl font-bold text-center w-full mt-6")
            with ui.row().classes("w-full justify-center gap-3 flex-wrap"):
                for m in members:
                    ui.button(m["name"], on_click=lambda _, mem=m: open_person(mem)).props(
                        f'flat rounded size=lg no-caps text-color=dark icon="img:/icons/{icons.face_key(m) or "smile"}.svg"'
                    ).classes(f"border {m['color']} text-[#2b2823] font-serif-title")

    def open_person(member: dict) -> None:
        kind = auth.credential_kind(member["id"])
        if kind is None:
            choose_kind(member)
        elif kind == "pin":
            enter_pin(member)
        else:
            enter_password(member)

    def header(member: dict, text: str) -> None:
        with ui.row().classes("items-center gap-2"):
            show_face(member, 40)
            ui.label(member["name"]).classes("font-serif-title text-2xl font-bold")
        ui.label(text).classes("text-sm text-[#6b645b]")

    def back_button() -> None:
        ui.button("← Not me", on_click=pick_person).props("flat dense rounded")

    def locked_message(member: dict) -> bool:
        wait = auth.seconds_locked(member["id"])
        if wait:
            ui.notify(f"Let's try again in {wait} seconds.", type="info")
        return bool(wait)

    # --- first time: choose how to sign in ---
    def choose_kind(member: dict) -> None:
        box.clear()
        with box, ui.card().classes(CARD):
            header(member, "First time here. How would you like to sign in?")
            if member["id"] in reset_notes:
                ui.label(f"Your sign-in was cleared by {reset_notes[member['id']]}, so you can choose a new one.").classes(
                    "text-xs text-[#6b645b]"
                )
            ui.button("🐻 🌙 🚀 🐙  Pictures", on_click=lambda: setup_pin(member)).props("unelevated rounded").classes("w-full")
            ui.button("🔑  A password", on_click=lambda: setup_password(member)).props("outline rounded").classes("w-full")
            back_button()

    def setup_pin(member: dict) -> None:
        first: list[list[str]] = []
        box.clear()
        with box, ui.card().classes(CARD):
            header(member, "Tap four pictures to make your sign-in.")
            prompt = ui.label("Pick your four pictures").classes("text-sm font-medium")

            def done(chosen: list[str]) -> None:
                if not first:
                    first.append(chosen)
                    prompt.text = "Now tap the same four again to check"
                    return
                if chosen != first[0]:
                    first.clear()
                    prompt.text = "Those didn't match. Pick your four pictures"
                    return
                auth.set_credential(member["id"], "pin", auth.pin_to_secret(chosen))
                if on_new_signin:
                    on_new_signin(member["id"])
                _finish(member["id"])

            _pin_pad(done)
            back_button()

    def setup_password(member: dict) -> None:
        box.clear()
        with box, ui.card().classes(CARD):
            header(member, f"Choose a password (at least {auth.MIN_PASSWORD_LENGTH} characters).")
            pw1 = ui.input("Password", password=True, password_toggle_button=True).classes("w-full")
            pw2 = ui.input("Type it again", password=True).classes("w-full")

            def save() -> None:
                if pw1.value != pw2.value:
                    ui.notify("The two passwords don't match.", type="warning")
                    return
                try:
                    auth.set_credential(member["id"], "password", pw1.value or "")
                except ValueError as exc:
                    ui.notify(str(exc), type="warning")
                    return
                if on_new_signin:
                    on_new_signin(member["id"])
                _finish(member["id"])

            ui.button("Save and go in", on_click=save).props("unelevated rounded").classes("w-full")
            back_button()

    # --- returning: enter it ---
    def enter_pin(member: dict) -> None:
        box.clear()
        with box, ui.card().classes(CARD):
            header(member, "Tap your four pictures.")

            def done(chosen: list[str]) -> None:
                if locked_message(member):
                    return
                if auth.check(member["id"], auth.pin_to_secret(chosen)):
                    _finish(member["id"])
                else:
                    ui.notify("Not quite. Try again.", type="info")

            _pin_pad(done)
            back_button()

    def enter_password(member: dict) -> None:
        box.clear()
        with box, ui.card().classes(CARD):
            header(member, "Welcome back.")
            pw = ui.input("Password", password=True, password_toggle_button=True).classes("w-full")

            def go() -> None:
                if locked_message(member):
                    return
                if auth.check(member["id"], pw.value or ""):
                    _finish(member["id"])
                else:
                    pw.value = ""
                    ui.notify("That didn't match. Try again.", type="info")

            pw.on("keydown.enter", go)
            ui.button("Sign in", on_click=go).props("unelevated rounded").classes("w-full")
            back_button()

    pick_person()
