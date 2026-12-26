import logging
import os
from datetime import datetime
from zoneinfo import ZoneInfo
from nicegui import app, run, ui
from calendar_sync import fetch_upcoming_events
import config
from signin import render_signin, signed_in_member_id, sign_out
import mealprefs as mp
import routines as rt
import auth
import choices as ch
import time
import household as hld
import gratitude as gr
import prefs as pf
import previews as pv
import status as st
import together as tg
import icons
from glyphs import show_face, show_icon
from backup import backup_database
from storage import load_section, save_section, session_secret

LOCAL_TZ = config.TIMEZONE

os.makedirs("app/assets", exist_ok=True)
config.PHOTO_DIR.mkdir(parents=True, exist_ok=True)
app.add_static_files("/photos", str(config.PHOTO_DIR))
app.add_static_files("/assets", "app/assets")

ui.add_head_html(
    """
    <link rel="manifest" href="/manifest.webmanifest">
    <meta name="theme-color" content="#4f6d58">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-title" content="Household Hub">
    <link rel="apple-touch-icon" href="/assets/icon-180.png">
    <link rel="icon" type="image/svg+xml" href="/assets/app-icon.svg">
    <link rel="icon" type="image/png" href="/assets/icon-192.png">
    <style>
      html.pref-text-large { font-size: 18px; }
      html.pref-text-xlarge { font-size: 20px; }
      html.pref-calm-motion *, html.pref-calm-motion *::before, html.pref-calm-motion *::after {
        transition: none !important; animation: none !important; scroll-behavior: auto !important;
      }
      html.pref-easy-font body, html.pref-easy-font .font-serif-title, html.pref-easy-font h1,
      html.pref-easy-font h2, html.pref-easy-font h3, html.pref-easy-font button, html.pref-easy-font input {
        font-family: 'Lexend', 'Plus Jakarta Sans', sans-serif !important;
      }
      html.pref-contrast body { color: #000; }
      html.pref-contrast [class*="text-[#6b645b]"], html.pref-contrast [class*="text-[#7d7568]"],
      html.pref-contrast [class*="text-[#544e44]"], html.pref-contrast [class*="text-[#5c5549]"] { color: #1d1a16 !important; }
      html.pref-contrast .q-card { border: 2px solid #2b2823 !important; }
      html.pref-contrast .q-btn--outline { border-width: 2px; }
      html.pref-theme-calm { --q-primary: #5b7a8c; }
      html.pref-theme-calm body { background-color: #eef1f3; background-image: none; }
      html.pref-theme-calm [class*="bg-[#fcfaf5]"] { background-color: #f6f8f9 !important; }
      html.pref-theme-calm [class*="bg-[#f8f4eb]"], html.pref-theme-calm [class*="bg-[#f5efe2]"] { background-color: #eaeff2 !important; }
      html.pref-theme-calm [class*="border-[#e5dec9]"], html.pref-theme-calm [class*="border-[#e2d8c3]"] { border-color: #cfd8dc !important; }
      html.pref-theme-calm .bg-teal-100, html.pref-theme-calm .bg-sky-100, html.pref-theme-calm .bg-amber-100,
      html.pref-theme-calm .bg-indigo-100 { background-color: #e6ecef !important; border-color: #cfd8dc !important; }
    </style>
    """,
    shared=True,
)


ui.add_head_html(
    """
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Lora:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Lexend:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
      :root {
        --q-primary: #4f6d58;
        --q-secondary: #8c6d46;
        --q-accent: #b86b4b;
      }
      body {
        background-color: #f6f2ea;
        background-image: radial-gradient(rgba(110, 98, 78, 0.06) 1px, transparent 0);
        background-size: 22px 22px;
        color: #2b2823;
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        -webkit-font-smoothing: antialiased;
      }
      h1, h2, h3, .font-serif-title {
        font-family: 'Lora', Georgia, serif;
      }
      .q-btn { text-transform: none !important; letter-spacing: 0 !important; }
      .q-btn__content { font-weight: 600; }
      .q-card {
        box-shadow: 0 2px 8px rgba(72, 61, 44, 0.06);
        border-radius: 20px;
      }
      /* Softer family colours than Tailwind's brights; they are stored on each person as class names. */
      .bg-teal-100 { background-color: #e0ece3 !important; } .border-teal-300 { border-color: #b5cdbb !important; }
      .bg-sky-100 { background-color: #dfeaef !important; } .border-sky-300 { border-color: #b7cdd8 !important; }
      .bg-amber-100 { background-color: #f6ebcf !important; } .border-amber-300 { border-color: #e2cf9f !important; }
      .bg-indigo-100 { background-color: #e6e2f0 !important; } .border-indigo-300 { border-color: #c8c0dc !important; }
      .hub-nav .q-btn { border-radius: 16px; color: #5c5549; padding: 4px 0; min-height: 56px; }
      .hub-nav .q-btn .q-icon { font-size: 30px; margin-bottom: 2px; }
      .hub-nav .q-btn__content { font-size: 12px; }
      .hub-nav .hub-nav-active { background: #e3ede5; color: #2f4a38; }
      .hub-nav .hub-nav-active .q-btn__content { font-weight: 700; }
      .q-field--outlined .q-field__control {
        border-radius: 12px;
        background: #fcfaf5;
      }
      .q-checkbox__inner--truthy {
        color: #4f6d58 !important;
      }
    </style>
    """,
    shared=True,
)

PRESET_STATUSES = [
    {"icon": "🌿", "label": "Calm / Steady"},
    {"icon": "🔋", "label": "Low Battery"},
    {"icon": "⚡", "label": "High Energy"},
    {"icon": "😊", "label": "Happy / Sillies"},
]

state = {
    "calendar_feeds": config.CALENDAR_FEEDS,
    "events": [],
    "members": load_section("members"),
    "announcements": load_section("announcements"),
    "schedules": load_section("schedules"),
    "schedule_progress": load_section("schedule_progress"),
    "routines": load_section("routines"),
    "calendar_events": load_section("calendar_events"),
    "meals": load_section("meals"),
    "weekly_meals": load_section("weekly_meals"),
    "meal_prefs": load_section("meal_prefs"),
    "together": load_section("together"),
    "prefs": load_section("prefs"),
    "household": load_section("household"),
    "choices": load_section("choices"),
    "previews": load_section("previews"),
    "gratitude": load_section("gratitude"),
    "groceries": load_section("groceries"),
    "on_hand": load_section("on_hand"),
    "todos": load_section("todos"),
    "packing_lists": load_section("packing_lists"),
}


# What this browser tab is looking at. Kept per connected client so two people using the app at
# once do not move each other's screens. The household's data stays in `state` and is shared.
VIEW_DEFAULTS = {
    "active_tab": "home",  # home | schedules | items | together | settings | calendar
    "selected_member_id": None,
    "board_page": 0,  # 0 = Today's Plans, 1 = Family Board
    "active_routine": None,  # routine id; None = the first visible one
    "routine_edit": False,
    "choice_edit": False,
    "open_event": None,  # key of the calendar event whose details are open
    "edit_preview": False,
    "picked_choice": None,
    "timer_end": None,  # epoch seconds when the gentle timer finishes
    "timer_len": 0,
    "idea_affects": None,  # who a new idea affects; None = everyone
    "me": None,  # set once the page knows who is signed in
    "items_subtab": "meals",  # meals | todos | packing
    "active_packing_list": "Day Trip",
}


def view() -> dict:
    store = app.storage.client
    for key, default in VIEW_DEFAULTS.items():
        store.setdefault(key, default)
    return store


# One re-render function per connected browser tab, so a change made on one screen shows up on
# the others without anyone reloading.
_refreshers: dict[str, object] = {}


def refresh_view() -> None:
    """Re-render only this browser tab (navigation, opening an editor)."""
    refresh = view().get("_refresh")
    if refresh:
        refresh()


def refresh_all(exclude_current: bool = False) -> None:
    """Re-render every connected browser tab, optionally leaving out the one that acted."""
    current = ui.context.client.id if exclude_current else None
    for client_id, refresh in list(_refreshers.items()):
        if client_id != current:
            refresh()


def persist(section_key: str) -> None:
    """Save a shared section and refresh everyone else's screen (the caller refreshes its own)."""
    save_section(section_key, state[section_key])
    refresh_all(exclude_current=True)


async def refresh_calendar() -> None:
    state["events"] = await run.io_bound(
        fetch_upcoming_events, state["calendar_feeds"], 7, LOCAL_TZ
    )
    refresh_all()


def get_todays_events() -> list[dict]:
    today = datetime.now(ZoneInfo(LOCAL_TZ)).date()
    return [ev for ev in get_merged_events(days_ahead=7) if ev["start"].date() == today]


def format_event_time(ev: dict) -> str:
    if ev["all_day"]:
        return "All day"
    hour = ev["start"].hour
    period_icon = "🌅" if hour < 12 else ("☀️" if hour < 17 else "🌆")
    return f"{period_icon} {ev['start'].strftime('%I:%M %p').lstrip('0')}"


def set_tab(tab_name: str) -> None:
    view()["active_tab"] = tab_name
    view()["selected_member_id"] = None
    if "_nav" in view():
        view()["_nav"]()
    refresh_view()


# --- Status & Announcements ---
def open_status_editor(member_id: str | None) -> None:
    if member_id is not None and member_id != my_id():
        return  # only you can change how you are shown
    view()["selected_member_id"] = member_id
    refresh_view()


def _me() -> dict:
    return next(m for m in state["members"] if m["id"] == my_id())


def status_changed(close: bool = False) -> None:
    if close:
        view()["selected_member_id"] = None
    persist("members")
    refresh_view()


def apply_status(icon: str, label: str) -> None:
    me = _me()
    st.set_status(me, icon, label)
    status_changed(close=True)


def add_custom_status(input_el) -> None:
    text = (input_el.value or "").strip()
    if not text:
        return
    entry = {"icon": "✨", "label": text}
    me = _me()
    me["custom_statuses"].append(entry)
    apply_status(entry["icon"], entry["label"])


def raise_support_card(card_id: str) -> None:
    st.raise_card(_me(), card_id)
    status_changed(close=True)


def take_down_support_card() -> None:
    st.take_down_card(_me())
    status_changed()


def add_announcement(input_el) -> None:
    text = (input_el.value or "").strip()
    if not text:
        return
    state["announcements"].insert(0, {"author": "Family", "text": text})
    input_el.value = ""
    view()["board_page"] = 1
    persist("announcements")
    refresh_view()


# --- Routines: each person's own, and only they can change or tick them ---
def my_id() -> str:
    """Who this screen belongs to. Read from this browser tab's own storage, not the session
    cookie: when one person's change refreshes everyone's screen, the cookie in scope would be
    the person who acted, and each screen would briefly show their routines."""
    return view()["me"]


def my_routines() -> list[dict]:
    return rt.mine(state["routines"], my_id(), state["schedules"])


def today_progress() -> dict:
    today_str = datetime.now(ZoneInfo(LOCAL_TZ)).date().isoformat()
    fresh = rt.new_day(state["schedule_progress"], today_str)
    if fresh is not state["schedule_progress"]:
        state["schedule_progress"] = fresh
        persist("schedule_progress")
    return fresh


def routine_changed(*, progress: bool = False) -> None:
    persist("routines")
    if progress:
        persist("schedule_progress")
    refresh_view()


def current_routine() -> dict | None:
    shown = rt.visible_routines(my_routines())
    wanted = view()["active_routine"]
    return next((r for r in shown if r["id"] == wanted), shown[0] if shown else None)


def routine_do(action, routine: dict, step_id: int, *args) -> None:
    action(today_progress(), my_id(), routine["id"], step_id, *args)
    routine_changed(progress=True)


def routine_edit_step(routine: dict, step_id: int, **fields) -> None:
    rt.rename_step(routine, step_id, **fields)
    routine_changed()


def routine_move(routine: dict, step_id: int, direction: int) -> None:
    rt.move_step(routine, step_id, direction)
    routine_changed()


def routine_hide(routine: dict, step_id: int, hidden: bool) -> None:
    rt.set_step_hidden(routine, step_id, hidden)
    routine_changed()


def routine_add_step(routine: dict, label_el, icon_el) -> None:
    if rt.add_step(routine, label_el.value or "", icon_el.value or "✨"):
        label_el.value = ""
        routine_changed()


def routine_add(name_el) -> None:
    new = rt.add_routine(my_routines(), name_el.value or "")
    if new:
        view()["active_routine"] = new["id"]
        name_el.value = ""
        routine_changed()


def routine_show(routine_id: int) -> None:
    view()["active_routine"] = routine_id
    refresh_view()


def routine_set_edit(on: bool) -> None:
    view()["routine_edit"] = on
    refresh_view()


def routine_set_hidden(routine: dict, hidden: bool) -> None:
    rt.set_routine_hidden(routine, hidden)
    if hidden:
        view()["active_routine"] = None
    routine_changed()


# --- Comfort settings, low-demand day, sign-in reset ---
def today_iso() -> str:
    return datetime.now(ZoneInfo(LOCAL_TZ)).date().isoformat()


def low_demand_today() -> bool:
    return hld.is_low_demand(state["household"], today_iso())


def set_low_demand(on: bool) -> None:
    hld.set_low_demand(state["household"], today_iso(), on)
    persist("household")
    refresh_all()


def my_prefs() -> dict:
    return pf.get(state["prefs"], my_id())


def look_script(classes: list[str]) -> str:
    names = ", ".join(f"'{c}'" for c in classes)
    return (
        "const h=document.documentElement;"
        "Array.from(h.classList).filter(c=>c.startsWith('pref-')).forEach(c=>h.classList.remove(c));"
        f"[{names}].forEach(c=>h.classList.add(c));"
    )


def apply_look() -> None:
    """Show this person's comfort settings on this screen right now."""
    ui.run_javascript(look_script(pf.css_classes(my_prefs())))


def set_my_pref(key: str, value) -> None:
    if pf.set_pref(state["prefs"], my_id(), key, value):
        persist("prefs")
        apply_look()


def reset_someones_signin(member_id: str, my_password: str) -> str:
    """Let one household member clear another's sign-in so they can choose a new one. Needs the
    helper's own password, so a child's picture PIN cannot do it, and the person whose sign-in was
    cleared is told who did it."""
    me = my_id()
    if member_id == me:
        return "Use Switch person, then pick your name, to sign in again."
    if auth.credential_kind(me) != "password":
        return "Only someone who signs in with a password can do this."
    if not auth.check(me, my_password):
        return "That password didn't match."
    auth.reset_credential(member_id)
    hld.note_reset(state["household"], member_id, me)
    persist("household")
    return f"Done. {member_name(member_id)} will choose a new sign-in next time."


# --- Choice board and gentle timer ---
def my_choices() -> list[dict]:
    return ch.mine(state["choices"], my_id())


def choices_changed() -> None:
    persist("choices")
    refresh_view()


def pick_choice(choice_id: int | None) -> None:
    view()["picked_choice"] = choice_id
    refresh_view()


def surprise_me() -> None:
    picked = ch.surprise(my_choices())
    pick_choice(picked["id"] if picked else None)


def add_choice(label_el, icon_el) -> None:
    if ch.add(my_choices(), label_el.value or "", icon_el.value or "✨"):
        label_el.value = ""
        choices_changed()


def hide_choice(choice_id: int, hidden: bool) -> None:
    ch.set_hidden(my_choices(), choice_id, hidden)
    choices_changed()


def remove_choice(choice_id: int) -> None:
    ch.remove(my_choices(), choice_id)
    if view()["picked_choice"] == choice_id:
        view()["picked_choice"] = None
    choices_changed()


def set_choice_edit(on: bool) -> None:
    view()["choice_edit"] = on
    refresh_view()


def start_timer(minutes: int) -> None:
    view()["timer_len"] = minutes * 60
    view()["timer_end"] = time.time() + minutes * 60
    refresh_view()


def stop_timer() -> None:
    view()["timer_end"] = None
    refresh_view()


def timer_tick() -> None:
    """Refresh a screen that is showing a running timer, unless the person is in the middle of editing."""
    if view().get("timer_end") and view()["active_tab"] == "schedules" and not view()["routine_edit"] and not view()["choice_edit"]:
        refresh_view()


def render_gentle_timer() -> None:
    with ui.card().classes(CARD_CLS):
        ui.label("A gentle timer").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label("Just for you. It never makes a sound.").classes("text-xs text-[#6b645b] mb-2")
        end, length = view()["timer_end"], view()["timer_len"]
        if end is None:
            with ui.row().classes("gap-2 flex-wrap"):
                for minutes in (5, 10, 15, 30):
                    ui.button(f"{minutes} minutes", on_click=lambda _, m=minutes: start_timer(m)).props(
                        "outline dense rounded"
                    ).mark(f"timer-{minutes}")
            return
        left = max(0.0, end - time.time())
        fraction = left / length if length else 0.0
        if fraction > 0.5:
            words = "Plenty of time"
        elif fraction > 0.2:
            words = "Some time left"
        elif fraction > 0:
            words = "Nearly time"
        else:
            words = "That's the time. No rush."
        ui.linear_progress(value=fraction, show_value=False, size="14px", color="primary").classes("w-full")
        label = words
        if my_prefs()["time_numbers"] and left > 0:
            label += f" · about {max(1, round(left / 60))} min"
        ui.label(label).classes("text-sm text-[#2b2823] mt-2").mark("timer-words")
        ui.button("Put it away", on_click=stop_timer).props("flat dense rounded").classes("mt-1")


def render_choice_board() -> None:
    editing = view()["choice_edit"]
    items = my_choices()
    shown = items if editing else ch.visible(items)
    picked = view()["picked_choice"]
    with ui.card().classes(CARD_CLS):
        with ui.row().classes("w-full items-center justify-between mb-1 flex-wrap gap-2"):
            ui.label("What could I do now?").classes("font-serif-title text-lg font-bold text-[#2b2823]")
            with ui.row().classes("gap-1"):
                if not editing:
                    ui.button("Surprise me", on_click=surprise_me).props("outline dense rounded").mark("surprise-me")
                ui.button(
                    "Done making changes" if editing else "Make it mine",
                    on_click=lambda: set_choice_edit(not editing),
                ).props("flat dense rounded").mark("choices-edit")
        ui.label("Nothing here is a must. Pick one if you like.").classes("text-xs text-[#6b645b] mb-3")
        if editing:
            for c in shown:
                with ui.row().classes("w-full items-center gap-2 mb-1" + (" opacity-50" if c["hidden"] else "")):
                    show_icon(c["icon"], 26)
                    ui.label(c["label"]).classes("flex-1 text-sm")
                    ui.button("Show" if c["hidden"] else "Hide", on_click=lambda _, cid=c["id"], h=c["hidden"]: hide_choice(cid, not h)).props("flat dense size=sm rounded")
                    ui.button("Remove", on_click=lambda _, cid=c["id"]: remove_choice(cid)).props("flat dense size=sm rounded")
            with ui.row().classes("w-full items-center gap-2 mt-2"):
                icon = ui.input(value="✨").props("dense outlined").classes("w-16")
                label = ui.input(placeholder="Add something you like...").props("dense outlined").classes("flex-1")
                ui.button("Add", on_click=lambda _, a=label, b=icon: add_choice(a, b)).props("unelevated dense rounded")
        else:
            with ui.grid().classes("w-full grid-cols-2 md:grid-cols-4 gap-3"):
                for c in shown:
                    chosen = picked == c["id"]
                    with ui.card().mark(f"choice-{c['id']}").classes(
                        "p-3 rounded-2xl items-center text-center cursor-pointer border "
                        + ("bg-[#e6efe8] border-[#9ab8a3]" if chosen else "bg-[#f8f4eb] border-[#e2d8c3] hover:bg-[#f2ece0]")
                    ).on("click", lambda _, cid=c["id"]: pick_choice(None if picked == cid else cid)):
                        show_icon(c["icon"], 40)
                        ui.label(c["label"]).classes("text-sm font-medium mt-1")
            if picked is not None and any(c["id"] == picked for c in shown):
                ui.label("That sounds good. Enjoy.").classes("text-sm text-[#3f5a47] mt-3").mark("choice-picked")


# --- Together: ideas to agree on and things to talk about ---
def _everyone() -> list[str]:
    return [m["id"] for m in state["members"]]


def member_name(member_id: str) -> str:
    return next((m["name"] for m in state["members"] if m["id"] == member_id), "Someone")


def together_changed() -> None:
    persist("together")
    refresh_view()


def toggle_idea_affects(member_id: str) -> None:
    chosen = set(view()["idea_affects"] or _everyone())
    chosen.symmetric_difference_update({member_id})
    view()["idea_affects"] = sorted(chosen) or None
    refresh_view()


def submit_idea(title_el, details_el) -> None:
    affects = view()["idea_affects"] or _everyone()
    if tg.propose(state["together"], my_id(), title_el.value or "", details_el.value or "", affects, _everyone()):
        title_el.value = ""
        details_el.value = ""
        view()["idea_affects"] = None
        together_changed()


def answer_idea(proposal: dict, value: str) -> None:
    tg.answer(proposal, my_id(), value)
    together_changed()


def withdraw_idea(proposal: dict) -> None:
    tg.withdraw(proposal, my_id())
    together_changed()


def submit_topic(text_el) -> None:
    if tg.add_topic(state["together"], my_id(), text_el.value or ""):
        text_el.value = ""
        together_changed()


def settle_topic(topic_id: int, note_el) -> None:
    tg.settle_topic(state["together"], topic_id, note_el.value or "")
    together_changed()


def reopen_topic(topic_id: int) -> None:
    tg.reopen_topic(state["together"], topic_id)
    together_changed()


def talk_about_meal(meal_name: str) -> None:
    text = f"{meal_name}: someone can't do this one"
    if not any(t["text"] == text and not t["done"] for t in state["together"]["topics"]):
        tg.add_topic(state["together"], my_id(), text)
        persist("together")
    ui.notify("Added to the things to talk about.", type="info")


# --- Event previews ---
def open_event_details(key: str | None) -> None:
    view()["open_event"] = None if view()["open_event"] == key else key
    view()["edit_preview"] = False
    refresh_view()


def save_event_preview(key: str, who_el, how_long_el, leave_el, loud_el, note_el) -> None:
    pv.save(
        state["previews"], key,
        who=(who_el.value or "").split(","),
        how_long=how_long_el.value or "",
        leave_early=leave_el.value or "",
        loudness=loud_el.value or "",
        note=note_el.value or "",
    )
    view()["edit_preview"] = False
    persist("previews")
    refresh_view()


async def upload_event_photo(key: str, e) -> None:
    data = await e.file.read()
    ext = pv.sniff_image(data[:16]) if len(data) <= pv.MAX_PHOTO_BYTES else None
    if ext is None:
        ui.notify("That doesn't look like a picture I can use (PNG, JPEG or WebP, under 5 MB).", type="warning")
        return
    name = pv.new_photo_name(ext)
    (config.PHOTO_DIR / name).write_bytes(data)
    old = state["previews"].get(key, {}).get("photo")
    pv.set_photo(state["previews"], key, name)
    if old:
        (config.PHOTO_DIR / old).unlink(missing_ok=True)
    persist("previews")
    refresh_view()


def render_event_preview(ev: dict) -> None:
    key = pv.event_key(ev)
    entry = pv.get(state["previews"], key)
    editing = view()["edit_preview"]
    with ui.column().classes("w-full gap-1 py-2 pl-3 border-l-2 border-[#d7c6a5]").mark(f"preview-{key}"):
        if entry.get("photo"):
            ui.image(f"/photos/{entry['photo']}").classes("w-full max-w-sm rounded-xl")
        if not editing:
            if not pv.has_anything(entry):
                ui.label("No details yet. Add what to expect so it isn't a surprise.").classes("text-xs text-[#6b645b]")
            if entry.get("who"):
                ui.label("Who will be there: " + ", ".join(entry["who"])).classes("text-sm")
            if entry.get("how_long"):
                ui.label("How long: " + entry["how_long"]).classes("text-sm")
            if entry.get("leave_early"):
                ui.label("Can we leave early? " + entry["leave_early"].capitalize()).classes("text-sm")
            if entry.get("loudness"):
                ui.label("How loud: " + entry["loudness"]).classes("text-sm")
            if entry.get("note"):
                ui.label(entry["note"]).classes("text-sm text-[#544e44]")
            ui.button("Add or change details", on_click=lambda: (view().update({"edit_preview": True}), refresh_view())).props(
                "flat dense size=sm rounded"
            ).mark("preview-edit")
        else:
            who = ui.input("Who will be there (commas between names)", value=", ".join(entry.get("who", []))).props("dense outlined").classes("w-full")
            how_long = ui.input("How long (like about 1 hour)", value=entry.get("how_long", "")).props("dense outlined").classes("w-full")
            leave = ui.select(list(pv.LEAVE_EARLY), label="Can we leave early?", value=entry.get("leave_early") or None, clearable=True).classes("w-full")
            loud = ui.select(list(pv.LOUDNESS), label="How loud?", value=entry.get("loudness") or None, clearable=True).classes("w-full")
            note = ui.input("Anything else (food, where to sit, a quiet corner)", value=entry.get("note", "")).props("dense outlined").classes("w-full")
            ui.upload(
                label="Add a picture of the place",
                auto_upload=True,
                max_file_size=pv.MAX_PHOTO_BYTES,
                on_upload=lambda e, k=key: upload_event_photo(k, e),
            ).props("accept=image/* flat bordered").classes("w-full max-w-sm")
            ui.button("Save", on_click=lambda: save_event_preview(key, who, how_long, leave, loud, note)).props(
                "unelevated dense rounded"
            ).mark("preview-save")


# --- Meals & Groceries ---
QUICK_SIDES = ["Broccoli", "Snap Peas", "Rice", "Salad Greens", "Garlic Bread"]


def _format_grocery_label(entry: dict) -> str:
    sources = entry.get("sources") or []
    count_suffix = f" ({len(sources)})" if len(sources) > 1 else ""
    aisle = entry.get("aisle") or "Basics"
    return f"{entry['item']}{count_suffix} · {aisle}"


def _find_on_hand_match(ingredient_name: str) -> dict | None:
    needle = ingredient_name.strip().lower()
    if not needle:
        return None
    for item in state["on_hand"]:
        hay = (item.get("item") or "").strip().lower()
        if hay and (needle == hay or needle in hay or hay in needle):
            return item
    return None


def add_on_hand_item(
    item_name: str,
    location: str = "Fridge",
    note: str = "",
    use_soon: bool = False,
) -> None:
    clean = (item_name or "").strip()
    if not clean:
        return
    existing = next(
        (x for x in state["on_hand"] if (x.get("item") or "").strip().lower() == clean.lower()),
        None,
    )
    if existing:
        existing["location"] = location or existing.get("location") or "Fridge"
        if note.strip():
            existing["note"] = note.strip()
        if use_soon:
            existing["use_soon"] = True
    else:
        next_id = max([x.get("id", 0) for x in state["on_hand"]], default=0) + 1
        state["on_hand"].append(
            {
                "id": next_id,
                "item": clean,
                "location": location or "Fridge",
                "note": (note or "").strip(),
                "use_soon": bool(use_soon),
            }
        )
    persist("on_hand")


def add_on_hand_from_ui(name_el, loc_el, note_el, soon_val: bool) -> None:
    name = (name_el.value or "").strip()
    if not name:
        return
    add_on_hand_item(name, loc_el.value or "Fridge", note_el.value or "", soon_val)
    name_el.value = ""
    note_el.value = ""
    refresh_view()


def toggle_on_hand_use_soon(entry: dict) -> None:
    entry["use_soon"] = not bool(entry.get("use_soon"))
    persist("on_hand")
    refresh_view()


def remove_on_hand_item(item_id: int) -> None:
    state["on_hand"] = [x for x in state["on_hand"] if x.get("id") != item_id]
    persist("on_hand")
    refresh_view()


def clear_all_on_hand() -> None:
    state["on_hand"] = []
    persist("on_hand")
    refresh_view()


def add_meal_ingredients(meal: dict) -> None:
    meal_name = meal["name"]
    added_new = 0
    bumped_existing = 0
    nudges: list[str] = []

    for ing in meal["ingredients"]:
        clean_ing = ing.strip()
        if not clean_ing:
            continue

        matched_on_hand = _find_on_hand_match(clean_ing)
        if matched_on_hand:
            loc = matched_on_hand.get("location") or "On Hand"
            nudges.append(f"{clean_ing} ({loc})")

        existing = next(
            (g for g in state["groceries"] if g["item"].strip().lower() == clean_ing.lower()),
            None,
        )
        if existing:
            sources = existing.setdefault("sources", [])
            if meal_name not in sources:
                sources.append(meal_name)
                bumped_existing += 1
        else:
            state["groceries"].append(
                {
                    "item": clean_ing,
                    "aisle": "Meal Card",
                    "checked": False,
                    "sources": [meal_name],
                }
            )
            added_new += 1

    persist("groceries")
    msg = f"{meal_name}: +{added_new} new, {bumped_existing} updated count"
    if nudges:
        msg += f" · Check first: {', '.join(nudges)}"
    ui.notify(msg)
    refresh_view()


def add_meal_card(name_el, ingredients_el, ref_el=None) -> None:
    name = (name_el.value or "").strip()
    raw_ings = (ingredients_el.value or "").strip()
    recipe_ref = (ref_el.value or "").strip() if ref_el is not None else ""
    if not name or not raw_ings:
        return
    ingredients = [x.strip() for x in raw_ings.split(",") if x.strip()]
    if not ingredients:
        return
    state["meals"].append(
        {"name": name, "ingredients": ingredients, "recipe_ref": recipe_ref}
    )
    name_el.value = ""
    ingredients_el.value = ""
    if ref_el is not None:
        ref_el.value = ""
    persist("meals")
    refresh_view()


def toggle_weekly_meal(meal_name: str) -> None:
    if meal_name in state["weekly_meals"]:
        state["weekly_meals"].remove(meal_name)
        updated_groceries = []
        groceries_changed = False
        for entry in state["groceries"]:
            sources = list(entry.get("sources") or [])
            if meal_name in sources:
                groceries_changed = True
                sources.remove(meal_name)
                if not sources and entry.get("aisle") == "Meal Card":
                    continue
                entry["sources"] = sources
            updated_groceries.append(entry)
        if groceries_changed:
            state["groceries"] = updated_groceries
            persist("groceries")
    else:
        allowed, reason = mp.can_add_to_week(state["meal_prefs"], meal_name)
        if not allowed:
            ui.notify(reason, type="info")
            return
        state["weekly_meals"].append(meal_name)
    persist("weekly_meals")
    refresh_view()


def vote_on_meal(meal_name: str, vote: str) -> None:
    mp.cast(state["meal_prefs"], meal_name, my_id(), vote)
    persist("meal_prefs")
    refresh_view()


def toggle_my_safe_food(meal_name: str) -> None:
    mp.toggle_safe(state["meal_prefs"], meal_name, my_id())
    persist("meal_prefs")
    refresh_view()


def render_meal_say(meal: dict) -> None:
    """Everyone's say on a meal: their own buttons, and a count of what the household thinks."""
    name = meal["name"]
    prefs = state["meal_prefs"]
    mine = mp.my_vote(prefs, name, my_id())
    t = mp.tally(prefs, name)
    with ui.row().classes("w-full items-center gap-1 flex-wrap mt-2"):
        for vote, label in (("yes", "👍 Yes please"), ("fine", "🙂 Fine"), ("no", "✋ Can't do this one")):
            ui.button(label, on_click=lambda _, n=name, v=vote: vote_on_meal(n, v)).props(
                ("unelevated" if mine == vote else "outline") + " dense size=sm rounded"
            ).mark(f"vote-{vote}-{name.replace(' ', '_')}")
        safe = mp.is_safe_for(prefs, name, my_id())
        ui.button(
            "⭐ Safe for me" if safe else "☆ Safe for me",
            on_click=lambda _, n=name: toggle_my_safe_food(n),
        ).props(("unelevated" if safe else "flat") + " dense size=sm rounded").mark(f"safe-{name.replace(' ', '_')}")
    bits = []
    if t["yes"]:
        bits.append(f"{t['yes']} yes")
    if t["fine"]:
        bits.append(f"{t['fine']} fine")
    if t["no"]:
        bits.append("1 person can't do this one" if t["no"] == 1 else f"{t['no']} people can't do this one")
    if t["safe_for"]:
        names = [m["name"] for m in state["members"] if m["id"] in t["safe_for"]]
        bits.append("⭐ safe for " + ", ".join(names))
    if bits:
        ui.label(" · ".join(bits)).classes("text-xs text-[#6b645b]")
    if t["no"]:
        ui.button("Talk about it", on_click=lambda _, n=name: talk_about_meal(n)).props(
            "flat dense size=sm rounded"
        ).mark(f"talk-{name.replace(' ', '_')}")


def clear_weekly_meals(move_to_check: bool = False) -> None:
    if move_to_check and state["weekly_meals"]:
        meal_lookup = {m["name"]: m for m in state["meals"]}
        for m_name in state["weekly_meals"]:
            m_obj = meal_lookup.get(m_name)
            if not m_obj:
                continue
            for ing in m_obj.get("ingredients", []):
                add_on_hand_item(
                    ing,
                    location="Fridge",
                    note=f"From {m_name} last week — check if still around",
                    use_soon=False,
                )
    state["weekly_meals"] = []
    persist("weekly_meals")
    refresh_view()


def add_grocery_item(input_el, aisle: str = "Basics") -> None:
    name = (input_el.value or "").strip()
    if not name:
        return
    existing = next(
        (g for g in state["groceries"] if g["item"].strip().lower() == name.lower()),
        None,
    )
    if existing:
        existing["checked"] = False
    else:
        state["groceries"].append(
            {"item": name, "aisle": aisle, "checked": False, "sources": []}
        )
    input_el.value = ""
    persist("groceries")
    refresh_view()


def add_quick_side(side_name: str) -> None:
    existing = next(
        (g for g in state["groceries"] if g["item"].strip().lower() == side_name.lower()),
        None,
    )
    if existing:
        existing["checked"] = False
    else:
        state["groceries"].append(
            {"item": side_name, "aisle": "Sides / Veggies", "checked": False, "sources": []}
        )
    persist("groceries")
    refresh_view()


def toggle_grocery_item(entry: dict, checked: bool) -> None:
    entry["checked"] = checked
    persist("groceries")


def clear_checked_groceries(move_to_check: bool = False) -> None:
    if move_to_check:
        for g in state["groceries"]:
            if g.get("checked"):
                srcs = g.get("sources") or []
                note_txt = (
                    f"Bought for {', '.join(srcs)} — check if still around"
                    if srcs
                    else "From last grocery list — check if still around"
                )
                add_on_hand_item(g["item"], location="Fridge", note=note_txt, use_soon=False)
    state["groceries"] = [g for g in state["groceries"] if not g["checked"]]
    persist("groceries")
    refresh_view()


def clear_all_groceries() -> None:
    state["groceries"] = []
    persist("groceries")
    refresh_view()


# --- To-Dos & Packing ---
def add_todo_item(text_el, note_el) -> None:
    text = (text_el.value or "").strip()
    note = (note_el.value or "").strip()
    if not text:
        return
    next_id = max([t["id"] for t in state["todos"]], default=0) + 1
    state["todos"].append({"id": next_id, "text": text, "note": note, "done": False})
    text_el.value = ""
    note_el.value = ""
    persist("todos")
    refresh_view()


def toggle_todo_item(todo: dict, checked: bool) -> None:
    todo["done"] = checked
    persist("todos")


def toggle_packing_item(item: dict, checked: bool) -> None:
    item["checked"] = checked
    persist("packing_lists")


def reset_packing_list(name: str) -> None:
    for item in state["packing_lists"].get(name, []):
        item["checked"] = False
    persist("packing_lists")
    refresh_view()


def add_packing_item(name: str, input_el) -> None:
    label = (input_el.value or "").strip()
    if not label:
        return
    state["packing_lists"].setdefault(name, []).append({"label": label, "checked": False})
    input_el.value = ""
    persist("packing_lists")
    refresh_view()


# --- Calendar syncing helpers ---
def _native_event_to_display(ev: dict) -> dict | None:
    tz = ZoneInfo(LOCAL_TZ)
    try:
        y, m, d = [int(part) for part in ev["date"].split("-")]
        if ev.get("all_day") or not ev.get("time"):
            start_dt = datetime(y, m, d, 0, 0, tzinfo=tz)
            all_day = True
        else:
            hh, mm = [int(part) for part in ev["time"].split(":")[:2]]
            start_dt = datetime(y, m, d, hh, mm, tzinfo=tz)
            all_day = False
    except (KeyError, ValueError):
        return None

    return {
        "id": ev.get("id"),
        "title": ev["title"],
        "owner": ev.get("owner") or "Household",
        "start": start_dt,
        "all_day": all_day,
        "source": "app",
    }


def get_merged_events(days_ahead: int = 7) -> list[dict]:
    tz = ZoneInfo(LOCAL_TZ)
    now_date = datetime.now(tz).date()
    end_date = now_date.fromordinal(now_date.toordinal() + days_ahead)

    combined = list(state["events"])
    for raw in state["calendar_events"]:
        norm = _native_event_to_display(raw)
        if not norm:
            continue
        ev_date = norm["start"].date()
        if now_date <= ev_date <= end_date:
            combined.append(norm)

    combined.sort(key=lambda e: (e["start"].date(), 0 if e["all_day"] else 1, e["start"]))
    return combined


def add_native_event(title_el, date_el, time_el, all_day_val: bool, owner_val: str) -> None:
    title = (title_el.value or "").strip()
    date_str = (date_el.value or "").strip()
    time_str = "" if all_day_val else (time_el.value or "").strip()
    if not title or not date_str:
        return

    next_num = len(state["calendar_events"]) + 1
    new_ev = {
        "id": f"app_{next_num}_{int(datetime.now().timestamp())}",
        "title": title,
        "date": date_str,
        "time": time_str,
        "all_day": bool(all_day_val or not time_str),
        "owner": owner_val or "Household",
        "source": "app",
    }
    state["calendar_events"].append(new_ev)
    title_el.value = ""
    persist("calendar_events")
    refresh_view()


def delete_native_event(event_id: str) -> None:
    state["calendar_events"] = [e for e in state["calendar_events"] if e.get("id") != event_id]
    persist("calendar_events")
    refresh_view()


# --- Renderers ---
def render_status_strip() -> None:
    me = my_id()
    with ui.row().classes("w-full gap-3 overflow-x-auto pb-1"):
        for m in state["members"]:
            seen = st.what_viewer_sees(me, m)
            mine = m["id"] == me
            ring_cls = "ring-2 ring-[#4f6d58]" if view()["selected_member_id"] == m["id"] else ""
            card_cls = (
                "bg-[#ece8f4] border-[#c9bfe0]" if seen["card"] else m["color"]
            )
            with ui.card().mark(f"person-{m['id']}").classes(
                f"flex-1 min-w-[136px] p-3.5 rounded-2xl border {card_cls} {ring_cls} "
                f"{'cursor-pointer hover:brightness-[0.99] ' if mine else ''}transition-all items-center text-center"
            ).on("click", lambda _, mid=m["id"]: open_status_editor(mid)):
                with ui.row().classes("items-center justify-center gap-2"):
                    show_face(m, 34)
                    ui.label(m["name"]).classes("font-serif-title font-semibold text-base text-[#2b2823]")
                if seen["card"]:
                    with ui.row().classes("items-center justify-center gap-1.5 mt-1.5"):
                        show_icon(seen["card"]["icon"], 22)
                        ui.label(seen["card"]["title"]).classes("text-xs font-semibold text-[#3d3556]")
                    ui.label(seen["card"]["note"]).classes("text-xs text-[#544e44] mt-1")
                elif seen["status"]:
                    with ui.row().classes("items-center justify-center gap-1.5 mt-1.5"):
                        show_icon(seen["status"][0], 22)
                        ui.label(seen["status"][1]).classes("text-xs font-medium text-[#544e44]")
                elif mine:
                    ui.label("Tap to say how you are").classes("text-xs text-[#7d7568] mt-1.5")


def render_status_editor(member_id: str) -> None:
    member = next((m for m in state["members"] if m["id"] == member_id), None)
    if not member or member_id != my_id():
        view()["selected_member_id"] = None
        return

    with ui.card().classes("w-full p-5 sm:p-6 rounded-2xl bg-[#fcfaf5] border border-[#e5dec9]"):
        with ui.row().classes("w-full items-center justify-between mb-4"):
            with ui.row().classes("items-center gap-2.5"):
                show_face(member, 40)
                ui.label("How are you feeling?").classes("font-serif-title text-xl font-bold text-[#2b2823]")
            ui.button("Done", on_click=lambda: open_status_editor(None)).props("flat rounded")

        ui.label("Everyone in the family can see this. Only you can change it.").classes("text-xs text-[#6b645b] mb-3")

        all_options = PRESET_STATUSES + member["custom_statuses"]
        with ui.grid().classes("w-full grid-cols-2 sm:grid-cols-3 gap-3 mb-4"):
            for opt in all_options:
                is_current = member["status"] == opt["label"]
                btn_cls = (
                    "p-4 rounded-xl items-center text-center border border-[#7c9884] bg-[#e6efe8] cursor-pointer"
                    if is_current
                    else "p-4 rounded-xl items-center text-center bg-[#fcfaf5] border border-[#e5dec9] hover:bg-[#f2ece0] cursor-pointer transition-colors"
                )
                with ui.card().mark(f"preset-{opt['label']}").classes(btn_cls).on(
                    "click", lambda _, o=opt: apply_status(o["icon"], o["label"])
                ):
                    show_icon(opt["icon"], 40)
                    ui.label(opt["label"]).classes("text-sm font-medium text-[#2b2823] mt-1.5")

        with ui.row().classes("w-full items-center gap-2 mt-2"):
            custom_in = ui.input(placeholder="Or type your own...").classes("flex-grow bg-[#efe9dc] rounded-xl")
            custom_in.on("keydown.enter", lambda _, el=custom_in: add_custom_status(el))
            ui.button("Save", on_click=lambda _, el=custom_in: add_custom_status(el)).props("unelevated rounded")

        ui.separator().classes("my-5")
        ui.label("Tell everyone what would help").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label("One tap. Everyone sees it until you take it down.").classes("text-xs text-[#6b645b] mb-3")
        with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-2 gap-3"):
            for c in st.SUPPORT_CARDS:
                active = member.get("support") == c["id"]
                with ui.card().mark(f"support-{c['id']}").classes(
                    "p-4 rounded-xl cursor-pointer border "
                    + ("bg-[#ece8f4] border-[#c9bfe0]" if active else "bg-[#f6f3fa] border-[#e0d9ee] hover:bg-[#ece8f4]")
                ).on("click", lambda _, cid=c["id"]: raise_support_card(cid)):
                    with ui.row().classes("items-center gap-2"):
                        show_icon(c["icon"], 30)
                        ui.label(c["title"]).classes("text-sm font-semibold text-[#3d3556]")
                    ui.label(c["note"]).classes("text-xs text-[#544e44] mt-1")
        if member.get("support"):
            ui.button("Take my card down", on_click=take_down_support_card).props("flat rounded").classes("mt-3")


def render_announcement_board() -> None:
    if low_demand_today():
        with ui.card().classes("w-full p-4 rounded-2xl bg-[#ece8f4] border border-[#c9bfe0]"):
            ui.label("🌿 Low-demand day").classes("font-semibold text-[#3d3556]")
            ui.label("Nothing is expected today. Routines and to-dos are tucked away until tomorrow.").classes(
                "text-sm text-[#544e44]"
            )
    else:
        ui.button("Make today a low-demand day", on_click=lambda: set_low_demand(True)).props(
            "flat dense rounded size=sm"
        ).mark("low-demand-home")
    todays_events = get_todays_events()
    page = view()["board_page"]

    with ui.card().classes("w-full p-5 sm:p-6 rounded-2xl bg-[#fcfaf5] border border-[#e5dec9]"):
        with ui.row().classes("w-full items-center justify-between mb-4 flex-wrap gap-2"):
            with ui.row().classes("gap-2"):
                ui.button(
                    f"Today's Plans ({len(todays_events)})",
                    on_click=lambda: (view().update({"board_page": 0}), refresh_view()),
                ).props("unelevated rounded" if page == 0 else "outline rounded")
                ui.button(
                    f"Family Board ({len(state['announcements'])})",
                    on_click=lambda: (view().update({"board_page": 1}), refresh_view()),
                ).props("unelevated rounded" if page == 1 else "outline rounded")
            ui.button("Sync", on_click=refresh_calendar).props("flat dense rounded")

        if page == 0:
            if not todays_events:
                ui.label("Nothing scheduled on the calendar today.").classes(
                    "text-base text-[#5c5549] py-4"
                )
            else:
                first = todays_events[0]
                with ui.card().classes(
                    "w-full p-4 rounded-xl bg-[#eef4ef] border border-[#c8d8cc] border-l-4 border-l-[#4f6d58] mb-3"
                ):
                    ui.label("TODAY'S FOCUS / UP NEXT").classes(
                        "text-xs font-bold tracking-wider text-[#3f5a47]"
                    )
                    ui.label(first["title"]).classes(
                        "font-serif-title text-lg font-semibold text-[#2b2823] mt-1"
                    )
                    ui.label(f"{format_event_time(first)} · {first['owner']}").classes(
                        "text-sm text-[#5c5549] mt-0.5"
                    )

                for ev in todays_events[1:]:
                    with ui.row().classes(
                        "w-full items-center justify-between py-2.5 px-1 border-b border-[#ece5d5]"
                    ):
                        ui.label(ev["title"]).classes("text-base text-[#2b2823]")
                        ui.label(format_event_time(ev)).classes("text-sm text-[#6b645b]")

            if state["weekly_meals"]:
                with ui.card().classes(
                    "w-full p-3.5 rounded-xl bg-[#f5efe2] border border-[#e0d2b6] mt-3"
                ):
                    with ui.row().classes("w-full items-center justify-between"):
                        ui.label("🍽️ Meals in Rotation This Week").classes(
                            "text-xs font-bold uppercase tracking-wider text-[#7c5c34]"
                        )
                        ui.button(
                            "Edit",
                            on_click=lambda: (
                                view().update({"active_tab": "items", "items_subtab": "meals"}),
                                view()["_nav"](),
                                refresh_view(),
                            ),
                        ).props("flat dense size=sm rounded")
                    ui.label(" · ".join(state["weekly_meals"])).classes(
                        "text-sm font-medium text-[#2b2823] mt-1"
                    )

            soon_items = [x for x in state["on_hand"] if x.get("use_soon")]
            if soon_items:
                soon_labels = [f"{x['item']} ({x.get('location', 'Fridge')})" for x in soon_items]
                with ui.card().classes(
                    "w-full p-3.5 rounded-xl bg-[#fdf3ee] border border-[#e7c3b2] mt-2.5"
                ):
                    ui.label("🥗 Good to Use Soon").classes(
                        "text-xs font-bold uppercase tracking-wider text-[#9a5539]"
                    )
                    ui.label(" · ".join(soon_labels)).classes("text-sm text-[#2b2823] mt-1")
        else:
            with ui.row().classes("w-full items-center gap-2 mb-3"):
                note_in = ui.input(placeholder="Leave a note for the family...").classes(
                    "flex-grow bg-[#efe9dc] rounded-xl"
                )
                note_in.on("keydown.enter", lambda _, el=note_in: add_announcement(el))
                ui.button("Post", on_click=lambda _, el=note_in: add_announcement(el)).props(
                    "unelevated rounded"
                )

            for idx, note in enumerate(state["announcements"]):
                with ui.row().classes(
                    "w-full items-center justify-between p-3.5 bg-[#f7f3ea] rounded-xl border border-[#e6decb] mb-2"
                ):
                    ui.label(note["text"]).classes("text-base text-[#2b2823]")
                    ui.button(
                        "✕",
                        on_click=lambda _, i=idx: (
                            state["announcements"].pop(i),
                            persist("announcements"),
                            refresh_view(),
                        ),
                    ).props("flat dense rounded color=grey")


CARD_CLS = "w-full p-5 sm:p-6 rounded-2xl bg-[#fcfaf5] border border-[#e5dec9]"


def render_schedules_view() -> None:
    if low_demand_today():
        with ui.card().classes(CARD_CLS):
            ui.label("🌿 Low-demand day").classes("font-serif-title text-lg font-bold text-[#2b2823]")
            ui.label("Nothing is expected today. Routines are tucked away until tomorrow.").classes("text-sm text-[#544e44]")
        render_choice_board()
        render_gentle_timer()
        return
    render_routines_card()
    render_choice_board()
    render_gentle_timer()


def render_routines_card() -> None:
    editing = view()["routine_edit"]
    all_routines = my_routines()
    shown = all_routines if editing else rt.visible_routines(all_routines)
    routine = current_routine()
    if editing and routine is None and all_routines:
        routine = all_routines[0]

    with ui.card().classes(CARD_CLS):
        with ui.row().classes("w-full items-center justify-between mb-3 flex-wrap gap-2"):
            ui.label("Your routines").classes("font-serif-title text-lg font-bold text-[#2b2823]")
            if editing:
                ui.button("Done making changes", on_click=lambda: routine_set_edit(False)).props("unelevated rounded dense")
            else:
                ui.button("Make it mine", on_click=lambda: routine_set_edit(True)).props("flat dense rounded")

        if not shown:
            ui.label("Nothing here yet. Tap \"Make it mine\" to add a routine.").classes("text-sm text-[#6b645b]")
        else:
            with ui.row().classes("gap-2 flex-wrap mb-4 pb-3 border-b border-[#ece5d5]"):
                for r in shown:
                    label = r["name"] + (" (hidden)" if r["hidden"] else "")
                    ui.button(label, on_click=lambda _, rid=r["id"]: routine_show(rid)).props(
                        "unelevated rounded" if routine and r["id"] == routine["id"] else "outline rounded"
                    )

        if routine is None:
            pass
        elif editing:
            render_routine_editor(routine)
        else:
            render_routine_steps(routine)

        if editing:
            with ui.row().classes("w-full items-center gap-2 mt-4 pt-3 border-t border-[#ece5d5]"):
                new_name = ui.input(placeholder="A new routine (like After dinner)...").classes("flex-1")
                ui.button("Add routine", on_click=lambda _, el=new_name: routine_add(el)).props("unelevated rounded dense")


def render_routine_steps(routine: dict) -> None:
    progress = today_progress()
    me = my_id()
    steps = rt.visible_steps(routine)
    if not steps:
        ui.label("No steps in this one.").classes("text-sm text-[#6b645b]")
        return
    with ui.grid().classes("w-full grid-cols-2 md:grid-cols-4 gap-3.5"):
        for step in steps:
            done = rt.is_done(progress, me, routine["id"], step["id"])
            skipped = rt.is_skipped(progress, me, routine["id"], step["id"])
            base = "cursor-pointer p-4 rounded-2xl items-center text-center border transition-all "
            if done:
                cls = base + "bg-[#e6efe8] border-[#9ab8a3]"
            elif skipped:
                cls = base + "bg-[#f1eee8] border-[#ddd6c8] opacity-70"
            else:
                cls = base + "bg-[#f8f4eb] hover:bg-[#f2ece0] border-[#e2d8c3]"
            with ui.column().classes("gap-1 items-stretch"):
                with ui.card().mark(f"step-{step['id']}").classes(cls).on(
                    "click", lambda _, sid=step["id"]: routine_do(rt.toggle_done, routine, sid)
                ):
                    show_icon(step["icon"], 48)
                    ui.label(step["label"]).classes("text-base font-semibold mt-2 text-[#2b2823]")
                    ui.label(
                        "Done" if done else ("Not today, that's okay" if skipped else "When you're ready")
                    ).classes("text-xs text-[#6b645b] mt-0.5")
                ui.button(
                    "Bring it back" if skipped else "Not today",
                    on_click=lambda _, sid=step["id"]: routine_do(rt.toggle_skipped, routine, sid),
                ).props("flat dense rounded size=sm")
    with ui.row().classes("w-full justify-end mt-4"):
        ui.button(
            "Start over",
            on_click=lambda: (rt.start_over(today_progress(), me, routine["id"]), routine_changed(progress=True)),
        ).props("flat dense rounded")


def render_routine_editor(routine: dict) -> None:
    ui.label("Change the words, pictures and order however you like. Only you see and change your routines.").classes(
        "text-xs text-[#6b645b] mb-3"
    )
    for step in routine["steps"]:
        with ui.row().classes("w-full items-center gap-2 mb-2" + (" opacity-50" if step["hidden"] else "")):
            ui.input(value=step["icon"]).props("dense outlined").classes("w-16").on(
                "blur", lambda e, sid=step["id"]: routine_edit_step(routine, sid, icon=e.sender.value)
            )
            ui.input(value=step["label"]).props("dense outlined").classes("flex-1").on(
                "blur", lambda e, sid=step["id"]: routine_edit_step(routine, sid, label=e.sender.value)
            )
            ui.button("↑", on_click=lambda _, sid=step["id"]: routine_move(routine, sid, -1)).props("flat dense rounded")
            ui.button("↓", on_click=lambda _, sid=step["id"]: routine_move(routine, sid, 1)).props("flat dense rounded")
            ui.button(
                "Show" if step["hidden"] else "Hide",
                on_click=lambda _, sid=step["id"], h=step["hidden"]: routine_hide(routine, sid, not h),
            ).props("flat dense rounded")
    with ui.row().classes("w-full items-center gap-2 mt-3"):
        new_icon = ui.input(value="✨").props("dense outlined").classes("w-16")
        new_label = ui.input(placeholder="Add a step...").props("dense outlined").classes("flex-1")
        ui.button("Add", on_click=lambda _, a=new_label, b=new_icon: routine_add_step(routine, a, b)).props(
            "unelevated rounded dense"
        )
    ui.button(
        "Show this routine again" if routine["hidden"] else "Hide this whole routine",
        on_click=lambda: routine_set_hidden(routine, not routine["hidden"]),
    ).props("flat dense rounded").classes("mt-3")


def render_items_view() -> None:
    sub = view()["items_subtab"]

    with ui.card().classes("w-full p-5 sm:p-6 rounded-2xl bg-[#fcfaf5] border border-[#e5dec9]"):
        with ui.row().classes("gap-2 mb-5 flex-wrap pb-3 border-b border-[#ece5d5]"):
            for key, label in [
                ("meals", "Meals & Groceries"),
                ("todos", "To-Dos"),
                ("packing", "Packing Lists"),
            ]:
                ui.button(
                    label,
                    on_click=lambda _, k=key: (view().update({"items_subtab": k}), refresh_view()),
                ).props("unelevated rounded" if sub == key else "outline rounded")

        if sub == "meals":
            # 1. Active weekly meal rotation strip
            with ui.card().classes(
                "w-full p-4 rounded-2xl bg-[#f5efe2] border border-[#e0d2b6] mb-5"
            ):
                with ui.row().classes("w-full items-center justify-between mb-2.5 flex-wrap gap-2"):
                    ui.label("In Rotation This Week").classes(
                        "font-serif-title text-base font-bold text-[#2b2823]"
                    )
                    if state["weekly_meals"]:
                        with ui.row().classes("gap-1"):
                            ui.button(
                                "Clear & Check Leftovers",
                                on_click=lambda: clear_weekly_meals(move_to_check=True),
                            ).props("flat dense size=sm rounded")
                            ui.button(
                                "Clear Week",
                                on_click=lambda: clear_weekly_meals(move_to_check=False),
                            ).props("flat dense size=sm rounded")

                if not state["weekly_meals"]:
                    ui.label("Pick a few meal cards below to put in rotation for the week.").classes(
                        "text-sm text-[#5c5549]"
                    )
                else:
                    gaps = mp.without_a_safe_option(
                        state["meal_prefs"], state["weekly_meals"], [m["id"] for m in state["members"]]
                    )
                    if gaps:
                        names = [m["name"] for m in state["members"] if m["id"] in gaps]
                        ui.label(
                            "No safe food for " + ", ".join(names) + " in this week yet. A safe food or a simple side would help."
                        ).classes("text-xs text-[#5c5549] mb-2")
                    meal_lookup = {m["name"]: m for m in state["meals"]}
                    with ui.row().classes("gap-2 flex-wrap"):
                        for name in state["weekly_meals"]:
                            meal_obj = meal_lookup.get(name)
                            with ui.row().classes(
                                "items-center gap-1 bg-[#fcfaf5] px-3 py-1.5 rounded-xl border border-[#d7c6a5]"
                            ):
                                ui.label(name).classes("text-sm font-medium text-[#2b2823]")
                                if meal_obj:
                                    ui.button(
                                        "+ Groceries",
                                        on_click=lambda _, m=meal_obj: add_meal_ingredients(m),
                                    ).props("flat dense size=sm rounded")
                                ui.button(
                                    "✕",
                                    on_click=lambda _, n=name: toggle_weekly_meal(n),
                                ).props("flat dense size=sm rounded color=grey")

            # 2. Full meal library (with optional recipe link/book ref)
            ui.label("Meal Cards").classes("font-serif-title text-base font-bold text-[#2b2823] mb-2.5")
            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-2 gap-3 mb-4"):
                for meal in state["meals"]:
                    in_week = meal["name"] in state["weekly_meals"]
                    ref_val = (meal.get("recipe_ref") or "").strip()
                    card_cls = (
                        "p-3.5 rounded-2xl border border-[#c7ae7e] bg-[#f7f1e3]"
                        if in_week
                        else "p-3.5 rounded-2xl border border-[#e5dec9] bg-[#fcfaf5]"
                    )
                    with ui.card().classes(card_cls):
                        with ui.row().classes("w-full items-start justify-between gap-2"):
                            with ui.column().classes("gap-0.5"):
                                ui.label(meal["name"]).classes(
                                    "text-sm font-semibold text-[#2b2823]"
                                )
                                ui.label(", ".join(meal["ingredients"])).classes(
                                    "text-xs text-[#6b645b]"
                                )
                                if ref_val:
                                    if ref_val.startswith(("http://", "https://")):
                                        ui.link("Recipe link ↗", ref_val, new_tab=True).classes(
                                            "text-xs text-[#4f6d58]"
                                        )
                                    else:
                                        ui.label(f"Ref: {ref_val}").classes(
                                            "text-xs text-[#6b645b] italic"
                                        )
                            with ui.row().classes("items-center gap-1"):
                                ui.button(
                                    "In Week ✓" if in_week else "+ Week",
                                    on_click=lambda _, n=meal["name"]: toggle_weekly_meal(n),
                                ).props(
                                    "unelevated dense size=sm rounded"
                                    if in_week
                                    else "outline dense size=sm rounded"
                                ).mark(f"week-{meal['name'].replace(' ', '_')}")
                                ui.button(
                                    "+ Groceries",
                                    on_click=lambda _, m=meal: add_meal_ingredients(m),
                                ).props("flat dense size=sm rounded")
                        render_meal_say(meal)

            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-3 gap-2 mb-2.5"):
                m_name = ui.input(placeholder="New meal name...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                m_ings = ui.input(placeholder="Ingredients (comma-separated)...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                m_ref = ui.input(placeholder="Recipe URL or cookbook/page...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
            ui.button(
                "Add Meal Card",
                on_click=lambda _, n=m_name, i=m_ings, r=m_ref: add_meal_card(n, i, r),
            ).props("outline rounded").classes("mb-3")

            ui.separator().classes("my-4 bg-[#ece5d5]")

            # 3. Grocery List + Quick Sides / Veggies
            with ui.row().classes("w-full items-center justify-between mb-2 flex-wrap gap-2"):
                ui.label("Grocery List").classes("font-serif-title text-lg font-bold text-[#2b2823]")
                with ui.row().classes("gap-1"):
                    ui.button(
                        "Clear & Move Checked to Check-List",
                        on_click=lambda: clear_checked_groceries(move_to_check=True),
                    ).props("flat dense size=sm rounded")
                    ui.button(
                        "Clear Checked",
                        on_click=lambda: clear_checked_groceries(move_to_check=False),
                    ).props("flat dense size=sm rounded")
                    if state["groceries"]:
                        ui.button(
                            "Clear All",
                            on_click=clear_all_groceries,
                        ).props("flat dense size=sm rounded color=grey")

            ui.label("Quick veggies / sides:").classes("text-xs text-[#6b645b] mb-1.5")
            with ui.row().classes("gap-1.5 flex-wrap mb-3"):
                for side in QUICK_SIDES:
                    ui.button(
                        f"+ {side}",
                        on_click=lambda _, s=side: add_quick_side(s),
                    ).props("outline dense size=sm rounded")

            with ui.row().classes("w-full items-center gap-2 mb-3"):
                g_in = ui.input(placeholder="Add basic, veggie/side, or extra item...").classes(
                    "flex-grow bg-[#efe9dc] rounded-xl"
                )
                g_in.on("keydown.enter", lambda _, el=g_in: add_grocery_item(el))
                ui.button("Add", on_click=lambda _, el=g_in: add_grocery_item(el)).props(
                    "unelevated rounded"
                )

            for entry in state["groceries"]:
                sources = entry.get("sources") or []
                with ui.row().classes(
                    "w-full items-center justify-between py-1.5 px-1 border-b border-[#ece5d5]"
                ):
                    ui.checkbox(
                        _format_grocery_label(entry),
                        value=entry["checked"],
                        on_change=lambda e, g=entry: toggle_grocery_item(g, e.value),
                    )
                    if sources:
                        ui.label(", ".join(sources)).classes("text-xs text-[#7d7568]")

            ui.separator().classes("my-4 bg-[#ece5d5]")

            # 4. Low-pressure "On Hand / Check Before Buying" nudges
            with ui.row().classes("w-full items-center justify-between"):
                ui.label("On Hand / Check Before Buying").classes(
                    "font-serif-title text-lg font-bold text-[#2b2823]"
                )
                if state["on_hand"]:
                    ui.button(
                        "Clear All",
                        on_click=clear_all_on_hand,
                    ).props("flat dense size=sm rounded color=grey")

            ui.label(
                "Light reminders for things already around or from recent meals—no strict inventory."
            ).classes("text-xs text-[#6b645b] mb-2.5")

            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-4 gap-2 mb-2.5"):
                oh_name = ui.input(placeholder="Item to check or use...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                oh_loc = ui.select(["Fridge", "Pantry", "Freezer"], value="Fridge").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                oh_note = ui.input(placeholder="Optional note (e.g., half bag)...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                oh_soon = ui.checkbox("Use soon", value=False)
            ui.button(
                "Add Check Reminder",
                on_click=lambda _, n=oh_name, l=oh_loc, t=oh_note, s=oh_soon: add_on_hand_from_ui(
                    n, l, t, s.value
                ),
            ).props("outline rounded").classes("mb-3")

            if not state["on_hand"]:
                ui.label("Nothing flagged to check right now.").classes("text-xs text-[#7d7568]")
            for item in state["on_hand"]:
                is_soon = bool(item.get("use_soon"))
                row_cls = (
                    "w-full items-center justify-between p-3 rounded-xl border border-[#e7c3b2] bg-[#fdf3ee] mb-2"
                    if is_soon
                    else "w-full items-center justify-between p-3 rounded-xl border border-[#e5dec9] bg-[#f7f3ea] mb-2"
                )
                with ui.row().classes(row_cls):
                    with ui.column().classes("gap-0.5"):
                        badge = " · Use soon" if is_soon else ""
                        ui.label(f"{item['item']} ({item.get('location', 'Fridge')}{badge})").classes(
                            "text-sm font-medium text-[#2b2823]"
                        )
                        if item.get("note"):
                            ui.label(item["note"]).classes("text-xs text-[#6b645b]")
                    with ui.row().classes("items-center gap-1"):
                        ui.button(
                            "Use Soon" if not is_soon else "Use Soon ✓",
                            on_click=lambda _, it=item: toggle_on_hand_use_soon(it),
                        ).props("flat dense size=sm rounded")
                        ui.button(
                            "✕",
                            on_click=lambda _, iid=item["id"]: remove_on_hand_item(iid),
                        ).props("flat dense size=sm rounded color=grey")

        elif sub == "todos" and low_demand_today():
            ui.label("🌿 Low-demand day. To-dos are tucked away until tomorrow.").classes("text-sm text-[#544e44]")
        elif sub == "todos":
            ui.label(
                "Low-pressure list for projects and appointments—no due dates or overdue alerts."
            ).classes("text-sm text-[#5c5549] mb-3")
            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-3 gap-2 mb-4"):
                t_text = ui.input(placeholder="What to keep in mind...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                t_note = ui.input(placeholder="Optional context (e.g., May, dentist)...").classes(
                    "bg-[#efe9dc] rounded-xl"
                )
                ui.button("Add", on_click=lambda _, x=t_text, y=t_note: add_todo_item(x, y)).props(
                    "unelevated rounded"
                )

            for todo in state["todos"]:
                with ui.row().classes(
                    "w-full items-center justify-between py-2 border-b border-[#ece5d5]"
                ):
                    ui.checkbox(
                        todo["text"],
                        value=todo["done"],
                        on_change=lambda e, item=todo: toggle_todo_item(item, e.value),
                    )
                    if todo.get("note"):
                        ui.label(todo["note"]).classes("text-xs text-[#6b645b]")

        elif sub == "packing":
            pack_name = view()["active_packing_list"]
            with ui.row().classes("w-full items-center justify-between mb-3 flex-wrap gap-2"):
                with ui.row().classes("gap-2 flex-wrap"):
                    for name in state["packing_lists"]:
                        ui.button(
                            name,
                            on_click=lambda _, n=name: (
                                view().update({"active_packing_list": n}),
                                refresh_view(),
                            ),
                        ).props("unelevated rounded" if name == pack_name else "outline rounded")
                ui.button("Uncheck All", on_click=lambda _, n=pack_name: reset_packing_list(n)).props(
                    "flat dense rounded"
                )

            with ui.row().classes("w-full items-center gap-2 mb-3"):
                p_in = ui.input(placeholder=f"Add item to {pack_name}...").classes(
                    "flex-grow bg-[#efe9dc] rounded-xl"
                )
                p_in.on("keydown.enter", lambda _, n=pack_name, el=p_in: add_packing_item(n, el))
                ui.button("Add", on_click=lambda _, n=pack_name, el=p_in: add_packing_item(n, el)).props(
                    "unelevated rounded"
                )

            for item in state["packing_lists"].get(pack_name, []):
                ui.checkbox(
                    item["label"],
                    value=item["checked"],
                    on_change=lambda e, it=item: toggle_packing_item(it, e.value),
                )


def render_settings_view() -> None:
    me = my_id()
    prefs = my_prefs()
    with ui.card().classes(CARD_CLS):
        ui.label("Make it comfortable").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label("These are only for you, on every device you sign in on.").classes("text-xs text-[#6b645b] mb-3")
        ui.switch(
            "Less movement", value=prefs["reduced_motion"],
            on_change=lambda e: set_my_pref("reduced_motion", e.value),
        ).mark("pref-reduced_motion")
        ui.switch(
            "Show minutes on the gentle timer", value=prefs["time_numbers"],
            on_change=lambda e: set_my_pref("time_numbers", e.value),
        ).mark("pref-time_numbers")
        for key, label, options in (
            ("text_size", "Text size", [("normal", "Normal"), ("large", "Larger"), ("xlarge", "Largest")]),
            ("contrast", "Contrast", [("normal", "Normal"), ("high", "Stronger")]),
            ("font", "Letters", [("default", "Usual"), ("easy", "Easier to read")]),
            ("theme", "Colours", [("garden", "Garden"), ("calm", "Calm and quiet")]),
        ):
            ui.label(label).classes("text-xs font-semibold uppercase tracking-wider text-[#6b645b] mt-3 mb-1")
            with ui.row().classes("gap-2 flex-wrap"):
                for value, text in options:
                    ui.button(text, on_click=lambda _, k=key, v=value: (set_my_pref(k, v), refresh_view())).props(
                        ("unelevated" if prefs[key] == value else "outline") + " dense rounded"
                    ).mark(f"pref-{key}-{value}")

    with ui.card().classes(CARD_CLS):
        ui.label("Today").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label(
            "A low-demand day hides routines and to-dos for everyone until midnight. Anyone can choose it."
        ).classes("text-xs text-[#6b645b] mb-2")
        ui.switch(
            "Make today a low-demand day", value=low_demand_today(),
            on_change=lambda e: set_low_demand(e.value),
        ).mark("low-demand-switch")

    with ui.card().classes(CARD_CLS):
        ui.label("Help someone sign in again").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label(
            "Clears someone's sign-in so they can pick a new one. You need a password sign-in yourself. "
            "They will see who did it."
        ).classes("text-xs text-[#6b645b] mb-2")
        if auth.credential_kind(me) != "password":
            ui.label("This needs a password sign-in. Yours uses pictures.").classes("text-sm text-[#6b645b]")
        else:
            with ui.row().classes("items-end gap-2 flex-wrap"):
                who = ui.select(
                    {m["id"]: m["name"] for m in state["members"] if m["id"] != me},
                    label="Whose sign-in?",
                ).classes("w-40")
                pw = ui.input("Your password", password=True).classes("w-48")
                ui.button(
                    "Clear it",
                    on_click=lambda: ui.notify(reset_someones_signin(who.value, pw.value or "") if who.value else "Choose a person first.", type="info"),
                ).props("outline rounded dense").mark("reset-go")


# --- Thank-you notes ---
def send_thanks(to_el, text_el) -> None:
    if not to_el.value:
        ui.notify("Choose who it is for.", type="info")
        return
    if gr.send(state["gratitude"], my_id(), to_el.value, text_el.value or "", today_iso()):
        text_el.value = ""
        persist("gratitude")
        refresh_view()
        ui.notify("Sent.", type="positive")


def delete_thanks(note_id: int) -> None:
    gr.delete(state["gratitude"], note_id, my_id())
    persist("gratitude")
    refresh_view()


def render_thanks_card() -> None:
    me = my_id()
    data = state["gratitude"]
    with ui.card().classes(CARD_CLS):
        ui.label("Thank-you notes").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label("Say what you noticed and appreciated. Nothing is counted.").classes("text-xs text-[#6b645b] mb-3")
        options = {m["id"]: m["name"] for m in state["members"] if m["id"] != me}
        options["everyone"] = "Everyone (the whole house sees it)"
        to = ui.select(options, label="Who is it for?").classes("w-full")
        text = ui.input(placeholder="Thank you for...").classes("w-full bg-[#efe9dc] rounded-xl")
        ui.button("Send", on_click=lambda: send_thanks(to, text)).props("unelevated rounded dense").classes("mt-2").mark("thanks-send")

        mine = gr.for_me(data, me)
        everyone = gr.for_everyone(data)
        if mine:
            ui.separator().classes("my-3")
            ui.label("For you").classes("text-sm font-semibold")
            for n in mine:
                with ui.row().classes("items-center gap-2"):
                    ui.label(f"💌 {member_name(n['by'])}: {n['text']}").classes("text-sm")
                    ui.button("Remove", on_click=lambda _, nid=n["id"]: delete_thanks(nid)).props("flat dense size=sm rounded")
        if everyone:
            ui.separator().classes("my-3")
            ui.label("For everyone").classes("text-sm font-semibold")
            for n in everyone[:10]:
                with ui.row().classes("items-center gap-2"):
                    ui.label(f"💌 {member_name(n['by'])}: {n['text']}").classes("text-sm")
                    if me in (n["by"], n["to"]):
                        ui.button("Remove", on_click=lambda _, nid=n["id"]: delete_thanks(nid)).props("flat dense size=sm rounded")


ANSWER_LABELS = {
    "in": "👍 I'm in",
    "ok": "🙂 I can live with it",
    "unsure": "🤔 Not sure yet",
    "no": "✋ Not for me",
}


def render_together_view() -> None:
    me = my_id()
    data = state["together"]
    agenda = tg.agenda(data)

    with ui.card().classes(CARD_CLS):
        ui.label("Ideas to agree on").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label(
            "An idea only asks the people it affects. Answers are private: others see how many have answered, not what."
        ).classes("text-xs text-[#6b645b] mb-3")

        live = [p for p in data["proposals"] if tg.state(p) in ("open", "talk")]
        if not live:
            ui.label("No ideas waiting.").classes("text-sm text-[#6b645b] mb-2")
        for p in live:
            answered, total = tg.progress(p)
            mine = p["answers"].get(me)
            with ui.card().mark(f"idea-{p['id']}").classes(
                "w-full p-4 rounded-xl border border-[#e5dec9] bg-[#f8f4eb] mb-3"
            ):
                ui.label(p["title"]).classes("text-base font-semibold text-[#2b2823]")
                ui.label(f"from {member_name(p['by'])}").classes("text-xs text-[#6b645b]")
                if p["details"]:
                    ui.label(p["details"]).classes("text-sm text-[#544e44] mt-1")
                affects = ", ".join(member_name(m) for m in p["affects"])
                ui.label(f"Affects: {affects}").classes("text-xs text-[#6b645b] mt-1")
                ui.label(f"{answered} of {total} have answered").classes("text-xs text-[#6b645b]")
                if tg.state(p) == "talk":
                    ui.label("Let's talk about this one together.").classes("text-xs font-medium text-[#3d3556] mt-1")
                if me in p["affects"]:
                    with ui.row().classes("gap-1 flex-wrap mt-2"):
                        for value, label in ANSWER_LABELS.items():
                            ui.button(label, on_click=lambda _, pr=p, v=value: answer_idea(pr, v)).props(
                                ("unelevated" if mine == value else "outline") + " dense size=sm rounded"
                            ).mark(f"answer-{p['id']}-{value}")
                else:
                    ui.label("This one isn't about you, so there's nothing to answer.").classes(
                        "text-xs text-[#7d7568] mt-2"
                    )
                if p["by"] == me:
                    ui.button("Take this idea back", on_click=lambda _, pr=p: withdraw_idea(pr)).props(
                        "flat dense size=sm rounded"
                    ).classes("mt-1")

        ui.separator().classes("my-3")
        ui.label("Share an idea").classes("text-sm font-semibold text-[#2b2823] mb-1")
        title = ui.input(placeholder="An idea (like Pizza night on Fridays)...").classes("w-full bg-[#efe9dc] rounded-xl")
        details = ui.input(placeholder="More about it, if you like...").classes("w-full bg-[#efe9dc] rounded-xl mt-2")
        ui.label("Who does this affect?").classes("text-xs text-[#6b645b] mt-3 mb-1")
        chosen = set(view()["idea_affects"] or _everyone())
        with ui.row().classes("gap-2 flex-wrap mb-3"):
            for m in state["members"]:
                ui.button(
                    f"{m['avatar']} {m['name']}",
                    on_click=lambda _, mid=m["id"]: toggle_idea_affects(mid),
                ).props(("unelevated" if m["id"] in chosen else "outline") + " dense rounded").mark(f"affects-{m['id']}")
        ui.button("Share this idea", on_click=lambda _: submit_idea(title, details)).props("unelevated rounded")

        agreed = [p for p in data["proposals"] if tg.state(p) == "agreed"]
        if agreed:
            ui.separator().classes("my-3")
            ui.label("Agreed").classes("text-sm font-semibold text-[#2b2823] mb-1")
            for p in reversed(agreed):
                ui.label(f"✓ {p['title']}").classes("text-sm text-[#3f5a47]")

    with ui.card().classes(CARD_CLS):
        ui.label("Family meeting").classes("font-serif-title text-lg font-bold text-[#2b2823]")
        ui.label("Things to talk about together. Add anything, any time.").classes("text-xs text-[#6b645b] mb-3")

        if not agenda["proposals"] and not agenda["topics"]:
            ui.label("Nothing on the list.").classes("text-sm text-[#6b645b] mb-2")
        for p in agenda["proposals"]:
            ui.label(f"💬 {p['title']} (someone wants to talk about this idea)").classes("text-sm text-[#2b2823] mb-1")
        for t in agenda["topics"]:
            with ui.row().classes("w-full items-center gap-2 mb-1"):
                ui.label(f"💬 {t['text']}").classes("text-sm text-[#2b2823] flex-1")
                note = ui.input(placeholder="What we decided (optional)").props("dense outlined").classes("w-48")
                ui.button("We talked about it", on_click=lambda _, tid=t["id"], n=note: settle_topic(tid, n)).props(
                    "flat dense size=sm rounded"
                ).mark(f"settle-{t['id']}")

        new_topic = ui.input(placeholder="Something to talk about...").classes("w-full bg-[#efe9dc] rounded-xl mt-2")
        new_topic.on("keydown.enter", lambda _, el=new_topic: submit_topic(el))
        ui.button("Add to the list", on_click=lambda _, el=new_topic: submit_topic(el)).props("outline rounded").classes("mt-2")

        done = [t for t in data["topics"] if t["done"]]
        if done:
            ui.separator().classes("my-3")
            ui.label("We talked about").classes("text-sm font-semibold text-[#2b2823] mb-1")
            for t in reversed(done):
                with ui.row().classes("items-center gap-2"):
                    ui.label("✓ " + t["text"] + (f": {t['note']}" if t["note"] else "")).classes("text-sm text-[#3f5a47]")
                    ui.button("Reopen", on_click=lambda _, tid=t["id"]: reopen_topic(tid)).props("flat dense size=sm rounded")

    render_thanks_card()


def render_main() -> None:
    with ui.column().classes("w-full max-w-4xl mx-auto p-4 sm:p-6 pb-24 gap-4"):
        render_status_strip()

        if view()["selected_member_id"]:
            render_status_editor(view()["selected_member_id"])
            return

        tab = view()["active_tab"]
        if tab == "home":
            render_announcement_board()
        elif tab == "schedules":
            render_schedules_view()
        elif tab == "items":
            render_items_view()
        elif tab == "settings":
            render_settings_view()
        elif tab == "together":
            render_together_view()
        elif tab == "calendar":
            today_iso = datetime.now(ZoneInfo(LOCAL_TZ)).date().isoformat()
            owner_options = ["Household"] + [m["name"] for m in state["members"]]
            merged = get_merged_events(days_ahead=7)

            with ui.card().classes("w-full p-5 sm:p-6 rounded-2xl bg-[#fcfaf5] border border-[#e5dec9]"):
                with ui.row().classes("w-full items-center justify-between mb-4"):
                    ui.label("Shared Family Calendar (Next 7 Days)").classes(
                        "font-serif-title text-xl font-bold text-[#2b2823]"
                    )
                    ui.button("Sync Now", on_click=refresh_calendar).props("flat dense rounded")

                # Add native in-app event form
                with ui.grid().classes(
                    "w-full grid-cols-1 sm:grid-cols-5 gap-2.5 mb-3 p-3.5 bg-[#f5efe2] rounded-2xl border border-[#e2d8c3]"
                ):
                    ev_title = ui.input(placeholder="New event title...").classes(
                        "sm:col-span-2 bg-[#fcfaf5] rounded-xl"
                    )
                    ev_date = ui.input(value=today_iso).props("type=date").classes(
                        "bg-[#fcfaf5] rounded-xl"
                    )
                    ev_time = ui.input().props("type=time").classes("bg-[#fcfaf5] rounded-xl")
                    ev_owner = ui.select(owner_options, value="Household").classes(
                        "bg-[#fcfaf5] rounded-xl"
                    )

                with ui.row().classes("w-full items-center justify-between mb-4"):
                    ev_all_day = ui.checkbox("All day", value=False)
                    ui.button(
                        "Add Event",
                        on_click=lambda: add_native_event(
                            ev_title, ev_date, ev_time, ev_all_day.value, ev_owner.value
                        ),
                    ).props("unelevated rounded")

                # Combined list of external + native app events
                if not merged:
                    ui.label("No events in the next 7 days.").classes("text-sm text-[#6b645b] py-2")
                for ev in merged[:25]:
                    when_str = (
                        ev["start"].strftime("%a %b %d · All day")
                        if ev["all_day"]
                        else ev["start"].strftime("%a %b %d · %I:%M %p").lstrip("0")
                    )
                    key = pv.event_key(ev)
                    with ui.row().classes(
                        "w-full items-center justify-between py-2.5 border-b border-[#ece5d5]"
                    ):
                        ui.label(f"[{ev['owner']}] {ev['title']}").classes(
                            "text-sm font-medium text-[#2b2823]"
                        )
                        with ui.row().classes("items-center gap-2"):
                            ui.label(when_str).classes("text-xs text-[#6b645b]")
                            has_details = pv.has_anything(pv.get(state["previews"], key))
                            ui.button(
                                "What to expect" + (" ✓" if has_details else ""),
                                on_click=lambda _, k=key: open_event_details(k),
                            ).props("flat dense size=sm rounded").mark(f"details-{key}")
                            if ev.get("source") == "app" and ev.get("id"):
                                ui.button(
                                    "✕",
                                    on_click=lambda _, eid=ev["id"]: delete_native_event(eid),
                                ).props("flat dense rounded color=grey")
                    if view()["open_event"] == key:
                        render_event_preview(ev)


@ui.page("/")
def index() -> None:
    ui.colors(primary="#4f6d58", secondary="#8c6d46", accent="#b86b4b")
    me_id = signed_in_member_id(state["members"])
    if me_id is None:
        notes = {
            mid: member_name(by) for mid, by in state["household"].get("resets", {}).items()
        }

        def new_signin_done(member_id: str) -> None:
            hld.clear_reset_note(state["household"], member_id)
            save_section("household", state["household"])

        render_signin(state["members"], notes, new_signin_done)
        return
    me = next(m for m in state["members"] if m["id"] == me_id)

    view()["me"] = me_id
    ui.add_head_html(f"<script>{look_script(pf.css_classes(my_prefs()))}</script>")
    main = ui.refreshable(render_main)
    client = ui.context.client
    _refreshers[client.id] = main.refresh
    client.on_delete(lambda: _refreshers.pop(client.id, None))
    view()["_refresh"] = main.refresh
    ui.timer(5.0, timer_tick)

    with ui.header().classes("bg-transparent text-[#2b2823] px-4 pt-3 pb-0 shadow-none"):
        with ui.row().classes("w-full max-w-4xl mx-auto justify-end items-center gap-1 no-wrap"):
            show_face(me, 28)
            ui.label(me["name"]).classes("text-sm font-semibold mr-1")
            ui.button("Settings", on_click=lambda: set_tab("settings")).props(
                'flat dense rounded size=sm color=primary icon="img:/icons/settings.svg"'
            )
            ui.button("Switch person", on_click=sign_out).props(
                'flat dense rounded size=sm color=primary icon="img:/icons/switch.svg"'
            )

    nav_buttons: dict[str, ui.button] = {}

    def mark_active_tab() -> None:
        current = view()["active_tab"]
        for name, btn in nav_buttons.items():
            if name == current:
                btn.classes(add="hub-nav-active")
            else:
                btn.classes(remove="hub-nav-active")

    view()["_nav"] = mark_active_tab

    with ui.footer().classes("bg-[#fcfaf5]/95 backdrop-blur border-t border-[#e5dec9] px-2 py-1"):
        with ui.row().classes("hub-nav w-full max-w-4xl mx-auto no-wrap gap-1 items-stretch"):
            for tab, label in (
                ("home", "Home"),
                ("schedules", "Schedules"),
                ("items", "Items"),
                ("together", "Together"),
                ("calendar", "Calendar"),
            ):
                nav_buttons[tab] = (
                    ui.button(label, on_click=lambda _, t=tab: set_tab(t))
                    .props(f'flat stack no-caps icon="img:/icons/{tab}.svg"')
                    .classes("flex-1 min-w-0")
                )
    mark_active_tab()

    main()


async def nightly_backup() -> None:
    if not config.BACKUPS_ENABLED:
        return
    # A failed backup is logged and retried tomorrow; it must never take the app down.
    try:
        await run.io_bound(backup_database, config.DB_PATH, config.BACKUP_DIR, config.BACKUP_KEEP)
    except Exception:
        logging.getLogger("hub").exception("Database backup failed")


@app.get("/icons/{key}.svg")
def drawn_icon(key: str):
    from fastapi import Response

    body = icons.svg(key)
    if body is None:
        return Response(status_code=404)
    return Response(body, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=86400"})


@app.get("/manifest.webmanifest")
def manifest():
    from fastapi.responses import JSONResponse

    return JSONResponse(
        {
            "name": "Household Hub",
            "short_name": "Hub",
            "start_url": "/",
            "scope": "/",
            "display": "standalone",
            "background_color": "#f6f2ea",
            "theme_color": "#4f6d58",
            "icons": [
                {"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
                {"src": "/assets/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            ],
        },
        media_type="application/manifest+json",
    )


@app.get("/healthz")
def healthz() -> dict:
    """For the host's health check: confirms the app is up and the database can be read."""
    load_section("members")
    return {"ok": True}


app.on_startup(refresh_calendar)
app.on_startup(nightly_backup)
app.timer(900.0, refresh_calendar)
app.timer(24 * 60 * 60.0, nightly_backup, immediate=False)

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(
        title="Household Hub",
        port=config.PORT,
        reload=config.DEV,
        show=False,
        storage_secret=session_secret(config.STORAGE_SECRET),
    )
