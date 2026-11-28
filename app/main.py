import os
from datetime import datetime
from zoneinfo import ZoneInfo
from nicegui import app, ui
from calendar_sync import fetch_upcoming_events
from storage import DEFAULT_HOUSEHOLD_ID, load_section, save_section

LOCAL_TZ = "America/Chicago"
HOUSEHOLD_ID = os.getenv("HOUSEHOLD_ID", DEFAULT_HOUSEHOLD_ID)

os.makedirs("app/assets", exist_ok=True)
app.add_static_files("/assets", "app/assets")

PRESET_STATUSES = [
    {"icon": "🌿", "label": "Calm / Steady"},
    {"icon": "🔋", "label": "Low Battery"},
    {"icon": "🎧", "label": "Need Quiet"},
    {"icon": "⚡", "label": "High Energy"},
    {"icon": "😊", "label": "Happy / Sillies"},
    {"icon": "💬", "label": "Words Are Hard"},
]

state = {
    "household_id": HOUSEHOLD_ID,
    "active_tab": "home",  # home | schedules | items | calendar
    "selected_member_id": None,
    "board_page": 0,  # 0 = Today's Plans, 1 = Family Board
    "active_schedule": "Morning",
    "active_schedule_member": "m3",
    "items_subtab": "meals",  # meals | todos | packing
    "active_packing_list": "Day Trip",
    "calendar_feeds": [
        {"owner": "Household", "url": os.getenv("CALENDAR_ICS_URL", "")},
    ],
    "events": [],
    "members": load_section("members", HOUSEHOLD_ID),
    "announcements": load_section("announcements", HOUSEHOLD_ID),
    "schedules": load_section("schedules", HOUSEHOLD_ID),
    "schedule_progress": load_section("schedule_progress", HOUSEHOLD_ID),
    "schedules": load_section("schedules", HOUSEHOLD_ID),
    "schedule_progress": load_section("schedule_progress", HOUSEHOLD_ID),
    "calendar_events": load_section("calendar_events", HOUSEHOLD_ID),
    "meals": load_section("meals", HOUSEHOLD_ID),
    "meals": load_section("meals", HOUSEHOLD_ID),
    "groceries": load_section("groceries", HOUSEHOLD_ID),
    "todos": load_section("todos", HOUSEHOLD_ID),
    "packing_lists": load_section("packing_lists", HOUSEHOLD_ID),
}


def persist(section_key: str) -> None:
    save_section(section_key, state[section_key], state["household_id"])


def refresh_calendar() -> None:
    state["events"] = fetch_upcoming_events(
        state["calendar_feeds"], days_ahead=7, local_tz_name=LOCAL_TZ
    )
    render_main.refresh()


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
    state["active_tab"] = tab_name
    state["selected_member_id"] = None
    render_main.refresh()


# --- Status & Announcements ---
def open_status_editor(member_id: str | None) -> None:
    state["selected_member_id"] = member_id
    render_main.refresh()


def apply_status(member: dict, icon: str, label: str) -> None:
    member["icon"] = icon
    member["status"] = label
    state["selected_member_id"] = None
    persist("members")
    render_main.refresh()


def add_custom_status(member: dict, input_el) -> None:
    text = (input_el.value or "").strip()
    if not text:
        return
    entry = {"icon": "✨", "label": text}
    member["custom_statuses"].append(entry)
    apply_status(member, entry["icon"], entry["label"])


def add_announcement(input_el) -> None:
    text = (input_el.value or "").strip()
    if not text:
        return
    state["announcements"].insert(0, {"author": "Family", "text": text})
    input_el.value = ""
    state["board_page"] = 1
    persist("announcements")
    render_main.refresh()


# --- Schedules (Per-Person + Daily Auto-Reset) ---
def ensure_today_schedule_progress() -> dict:
    today_str = datetime.now(ZoneInfo(LOCAL_TZ)).date().isoformat()
    progress = state["schedule_progress"]
    if progress.get("date") != today_str:
        state["schedule_progress"] = {"date": today_str, "completed": {}}
        persist("schedule_progress")
    return state["schedule_progress"]


def get_member_completed_steps(member_id: str, sched_name: str) -> list[int]:
    progress = ensure_today_schedule_progress()
    return progress["completed"].setdefault(member_id, {}).setdefault(sched_name, [])


def toggle_schedule_step(step_id: int) -> None:
    member_id = state["active_schedule_member"]
    sched_name = state["active_schedule"]
    done_ids = get_member_completed_steps(member_id, sched_name)
    if step_id in done_ids:
        done_ids.remove(step_id)
    else:
        done_ids.append(step_id)
    persist("schedule_progress")
    render_main.refresh()


def reset_active_schedule() -> None:
    member_id = state["active_schedule_member"]
    sched_name = state["active_schedule"]
    progress = ensure_today_schedule_progress()
    progress["completed"].setdefault(member_id, {})[sched_name] = []
    persist("schedule_progress")
    render_main.refresh()


# --- Meals & Groceries ---
def add_meal_ingredients(meal: dict) -> None:
    existing = {g["item"].lower() for g in state["groceries"]}
    added = 0
    for ing in meal["ingredients"]:
        if ing.lower() not in existing:
            state["groceries"].append({"item": ing, "aisle": "Meal Card", "checked": False})
            existing.add(ing.lower())
            added += 1
    persist("groceries")
    ui.notify(f"Added {added} item(s) from {meal['name']}")
    render_main.refresh()


def add_meal_card(name_el, ingredients_el) -> None:
    name = (name_el.value or "").strip()
    raw_ings = (ingredients_el.value or "").strip()
    if not name or not raw_ings:
        return
    ingredients = [x.strip() for x in raw_ings.split(",") if x.strip()]
    if not ingredients:
        return
    state["meals"].append({"name": name, "ingredients": ingredients})
    name_el.value = ""
    ingredients_el.value = ""
    persist("meals")
    render_main.refresh()


def add_grocery_item(input_el) -> None:
    name = (input_el.value or "").strip()
    if not name:
        return
    state["groceries"].append({"item": name, "aisle": "Basics", "checked": False})
    input_el.value = ""
    persist("groceries")
    render_main.refresh()


def toggle_grocery_item(entry: dict, checked: bool) -> None:
    entry["checked"] = checked
    persist("groceries")


def clear_checked_groceries() -> None:
    state["groceries"] = [g for g in state["groceries"] if not g["checked"]]
    persist("groceries")
    render_main.refresh()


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
    render_main.refresh()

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
    render_main.refresh()


def add_packing_item(name: str, input_el) -> None:
    label = (input_el.value or "").strip()
    if not label:
        return
    state["packing_lists"].setdefault(name, []).append({"label": label, "checked": False})
    input_el.value = ""
    persist("packing_lists")
    render_main.refresh()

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
    render_main.refresh()


def delete_native_event(event_id: str) -> None:
    state["calendar_events"] = [e for e in state["calendar_events"] if e.get("id") != event_id]
    persist("calendar_events")
    render_main.refresh()


# --- Renderers ---
def render_status_strip() -> None:
    with ui.row().classes("w-full gap-3 overflow-x-auto pb-1"):
        for m in state["members"]:
            with (
                ui.card()
                .classes(
                    f"flex-1 min-w-[130px] p-3 border-2 {m['color']} cursor-pointer "
                    "hover:shadow-sm transition-shadow items-center text-center"
                )
                .on("click", lambda _, mid=m["id"]: open_status_editor(mid))
            ):
                with ui.row().classes("items-center justify-center gap-2"):
                    ui.label(m["avatar"]).classes("text-2xl")
                    ui.label(m["name"]).classes("font-semibold text-base text-slate-800")
                with ui.row().classes("items-center justify-center gap-1 mt-1"):
                    ui.label(m["icon"]).classes("text-xl")
                    ui.label(m["status"]).classes("text-xs font-medium text-slate-700")


def render_status_editor(member_id: str) -> None:
    member = next((m for m in state["members"] if m["id"] == member_id), None)
    if not member:
        state["selected_member_id"] = None
        return

    with ui.card().classes("w-full p-5 border border-slate-200"):
        with ui.row().classes("w-full items-center justify-between mb-3"):
            with ui.row().classes("items-center gap-2"):
                ui.label(member["avatar"]).classes("text-3xl")
                ui.label(f"How is {member['name']} feeling?").classes("text-xl font-bold")
            ui.button("Done", on_click=lambda: open_status_editor(None)).props("flat")

        all_options = PRESET_STATUSES + member["custom_statuses"]
        with ui.grid().classes("w-full grid-cols-2 sm:grid-cols-3 gap-3 mb-4"):
            for opt in all_options:
                is_current = member["status"] == opt["label"]
                btn_cls = (
                    "p-4 items-center text-center border-2 border-slate-700 bg-slate-100 cursor-pointer"
                    if is_current
                    else "p-4 items-center text-center border border-slate-200 hover:bg-slate-50 cursor-pointer"
                )
                with (
                    ui.card()
                    .classes(btn_cls)
                    .on("click", lambda _, m=member, o=opt: apply_status(m, o["icon"], o["label"]))
                ):
                    ui.label(opt["icon"]).classes("text-3xl")
                    ui.label(opt["label"]).classes("text-sm font-medium mt-1")

        with ui.row().classes("w-full items-center gap-2 mt-2"):
            custom_in = ui.input(placeholder="Or type your own status...").classes("flex-grow")
            custom_in.on("keydown.enter", lambda _, m=member, el=custom_in: add_custom_status(m, el))
            ui.button("Save", on_click=lambda _, m=member, el=custom_in: add_custom_status(m, el))


def render_announcement_board() -> None:
    todays_events = get_todays_events()
    page = state["board_page"]

    with ui.card().classes("w-full p-5 bg-slate-50/70 border border-slate-200"):
        with ui.row().classes("w-full items-center justify-between mb-3"):
            with ui.row().classes("gap-2"):
                ui.button(
                    f"Today's Plans ({len(todays_events)})",
                    on_click=lambda: (state.update({"board_page": 0}), render_main.refresh()),
                ).props("unelevated" if page == 0 else "outline")
                ui.button(
                    f"Family Board ({len(state['announcements'])})",
                    on_click=lambda: (state.update({"board_page": 1}), render_main.refresh()),
                ).props("unelevated" if page == 1 else "outline")
            ui.button("Sync", on_click=refresh_calendar).props("flat dense")

        if page == 0:
            if not todays_events:
                ui.label("Nothing scheduled on the calendar today.").classes("text-base text-slate-600 py-4")
            else:
                first = todays_events[0]
                with ui.card().classes("w-full p-4 bg-white border-l-4 border-sky-500 mb-3"):
                    ui.label("TODAY'S FOCUS / UP NEXT").classes("text-xs font-bold tracking-wide text-sky-700")
                    ui.label(first["title"]).classes("text-lg font-semibold text-slate-900 mt-1")
                    ui.label(f"{format_event_time(first)} · {first['owner']}").classes("text-sm text-slate-500")

                for ev in todays_events[1:]:
                    with ui.row().classes("w-full items-center justify-between py-2 border-b border-slate-200"):
                        ui.label(ev["title"]).classes("text-base text-slate-800")
                        ui.label(format_event_time(ev)).classes("text-sm text-slate-500")
        else:
            with ui.row().classes("w-full items-center gap-2 mb-3"):
                note_in = ui.input(placeholder="Leave a note for the family...").classes("flex-grow bg-white")
                note_in.on("keydown.enter", lambda _, el=note_in: add_announcement(el))
                ui.button("Post", on_click=lambda _, el=note_in: add_announcement(el))

            for idx, note in enumerate(state["announcements"]):
                with ui.row().classes(
                    "w-full items-center justify-between p-3 bg-white rounded border border-slate-200 mb-2"
                ):
                    ui.label(note["text"]).classes("text-base text-slate-800")
                    ui.button(
                        "✕",
                        on_click=lambda _, i=idx: (
                            state["announcements"].pop(i),
                            persist("announcements"),
                            render_main.refresh(),
                        ),
                    ).props("flat dense color=grey")


def render_schedules_view() -> None:
    ensure_today_schedule_progress()
    sched_name = state["active_schedule"]
    member_id = state["active_schedule_member"]
    steps = state["schedules"].get(sched_name, [])

    if not any(m["id"] == member_id for m in state["members"]) and state["members"]:
        member_id = state["members"][0]["id"]
        state["active_schedule_member"] = member_id

    done_ids = set(get_member_completed_steps(member_id, sched_name))

    with ui.card().classes("w-full p-5 border border-slate-200"):
        ui.label("Who is checking off?").classes(
            "text-xs font-semibold uppercase tracking-wide text-slate-500 mb-2"
        )
        with ui.row().classes("gap-2 flex-wrap mb-4"):
            for m in state["members"]:
                is_selected = m["id"] == member_id
                ui.button(
                    f"{m['avatar']} {m['name']}",
                    on_click=lambda _, mid=m["id"]: (
                        state.update({"active_schedule_member": mid}),
                        render_main.refresh(),
                    ),
                ).props("unelevated" if is_selected else "outline")

        with ui.row().classes("w-full items-center justify-between mb-4 flex-wrap gap-2"):
            with ui.row().classes("gap-2 flex-wrap"):
                for name in state["schedules"]:
                    ui.button(
                        name,
                        on_click=lambda _, n=name: (state.update({"active_schedule": n}), render_main.refresh()),
                    ).props("unelevated" if name == sched_name else "outline")
            ui.button("Reset Mine", on_click=reset_active_schedule).props("flat dense")

        with ui.grid().classes("w-full grid-cols-2 sm:grid-cols-2 md:grid-cols-4 gap-3"):
            for step in steps:
                is_done = step["id"] in done_ids
                card_cls = (
                    "bg-emerald-100 opacity-75 cursor-pointer p-4 items-center text-center border border-emerald-300"
                    if is_done
                    else "bg-amber-50 hover:bg-amber-100 cursor-pointer p-4 items-center text-center border border-amber-200"
                )
                with ui.card().classes(card_cls).on("click", lambda _, sid=step["id"]: toggle_schedule_step(sid)):
                    ui.label(step["icon"]).classes("text-4xl")
                    ui.label(step["label"]).classes("text-base font-semibold mt-1 text-slate-800")
                    ui.label("Done" if is_done else "Tap when done").classes("text-xs text-slate-500")


def render_items_view() -> None:
    sub = state["items_subtab"]

    with ui.card().classes("w-full p-5 border border-slate-200"):
        with ui.row().classes("gap-2 mb-4 flex-wrap"):
            for key, label in [("meals", "Meals & Groceries"), ("todos", "To-Dos"), ("packing", "Packing Lists")]:
                ui.button(
                    label,
                    on_click=lambda _, k=key: (state.update({"items_subtab": k}), render_main.refresh()),
                ).props("unelevated" if sub == key else "outline")

        if sub == "meals":
            ui.label("Tap a meal card to add its ingredients to groceries:").classes("text-sm text-slate-600 mb-2")
            with ui.row().classes("gap-2 flex-wrap mb-4"):
                for meal in state["meals"]:
                    ui.button(
                        meal["name"],
                        on_click=lambda _, m=meal: add_meal_ingredients(m),
                    ).props("outline")

            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-3 gap-2 mb-5"):
                m_name = ui.input(placeholder="New meal name...").classes("bg-white")
                m_ings = ui.input(placeholder="Ingredients (comma-separated)...").classes("bg-white")
                ui.button("Add Meal Card", on_click=lambda _, n=m_name, i=m_ings: add_meal_card(n, i))

            ui.separator().classes("my-3")
            with ui.row().classes("w-full items-center justify-between mb-2"):
                ui.label("Grocery List").classes("text-lg font-bold")
                ui.button("Clear Checked", on_click=clear_checked_groceries).props("flat dense")

            with ui.row().classes("w-full items-center gap-2 mb-3"):
                g_in = ui.input(placeholder="Add basic or extra item...").classes("flex-grow")
                g_in.on("keydown.enter", lambda _, el=g_in: add_grocery_item(el))
                ui.button("Add", on_click=lambda _, el=g_in: add_grocery_item(el))

            for entry in state["groceries"]:
                ui.checkbox(
                    f"{entry['item']} · {entry['aisle']}",
                    value=entry["checked"],
                    on_change=lambda e, g=entry: toggle_grocery_item(g, e.value),
                )

        elif sub == "todos":
            ui.label("Low-pressure list for projects and appointments—no due dates or overdue alerts.").classes(
                "text-sm text-slate-600 mb-3"
            )
            with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-3 gap-2 mb-4"):
                t_text = ui.input(placeholder="What to keep in mind...").classes("bg-white")
                t_note = ui.input(placeholder="Optional context (e.g., May, dentist)...").classes("bg-white")
                ui.button("Add", on_click=lambda _, x=t_text, y=t_note: add_todo_item(x, y))

            for todo in state["todos"]:
                with ui.row().classes("w-full items-center justify-between py-2 border-b border-slate-100"):
                    ui.checkbox(
                        todo["text"],
                        value=todo["done"],
                        on_change=lambda e, item=todo: toggle_todo_item(item, e.value),
                    )
                    if todo.get("note"):
                        ui.label(todo["note"]).classes("text-xs text-slate-500")

        elif sub == "packing":
            pack_name = state["active_packing_list"]
            with ui.row().classes("w-full items-center justify-between mb-3 flex-wrap gap-2"):
                with ui.row().classes("gap-2 flex-wrap"):
                    for name in state["packing_lists"]:
                        ui.button(
                            name,
                            on_click=lambda _, n=name: (state.update({"active_packing_list": n}), render_main.refresh()),
                        ).props("unelevated" if name == pack_name else "outline")
                ui.button("Uncheck All", on_click=lambda _, n=pack_name: reset_packing_list(n)).props("flat dense")

            with ui.row().classes("w-full items-center gap-2 mb-3"):
                p_in = ui.input(placeholder=f"Add item to {pack_name}...").classes("flex-grow")
                p_in.on("keydown.enter", lambda _, n=pack_name, el=p_in: add_packing_item(n, el))
                ui.button("Add", on_click=lambda _, n=pack_name, el=p_in: add_packing_item(n, el))

            for item in state["packing_lists"].get(pack_name, []):
                ui.checkbox(
                    item["label"],
                    value=item["checked"],
                    on_change=lambda e, it=item: toggle_packing_item(it, e.value),
                )


@ui.refreshable
def render_main() -> None:
    with ui.column().classes("w-full max-w-4xl mx-auto p-4 pb-24 gap-4"):
        render_status_strip()

        if state["selected_member_id"]:
            render_status_editor(state["selected_member_id"])
            return

        tab = state["active_tab"]
        if tab == "home":
            render_announcement_board()
        elif tab == "schedules":
            render_schedules_view()
        elif tab == "items":
            render_items_view()
        elif tab == "calendar":
            today_iso = datetime.now(ZoneInfo(LOCAL_TZ)).date().isoformat()
            owner_options = ["Household"] + [m["name"] for m in state["members"]]
            merged = get_merged_events(days_ahead=7)

            with ui.card().classes("w-full p-5 border border-slate-200"):
                with ui.row().classes("w-full items-center justify-between mb-3"):
                    ui.label("Shared Family Calendar (Next 7 Days)").classes("text-xl font-bold")
                    ui.button("Sync Now", on_click=refresh_calendar).props("flat dense")

                # Add native in-app event form
                with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-5 gap-2 mb-4 p-3 bg-slate-50 rounded border border-slate-200"):
                    ev_title = ui.input(placeholder="New event title...").classes("sm:col-span-2 bg-white")
                    ev_date = ui.input(value=today_iso).props("type=date").classes("bg-white")
                    ev_time = ui.input().props("type=time").classes("bg-white")
                    ev_owner = ui.select(owner_options, value="Household").classes("bg-white")

                with ui.row().classes("w-full items-center justify-between mb-4"):
                    ev_all_day = ui.checkbox("All day", value=False)
                    ui.button(
                        "Add Event",
                        on_click=lambda: add_native_event(
                            ev_title, ev_date, ev_time, ev_all_day.value, ev_owner.value
                        ),
                    )

                # Combined list of external + native app events
                if not merged:
                    ui.label("No events in the next 7 days.").classes("text-sm text-slate-500 py-2")
                for ev in merged[:25]:
                    when_str = (
                        ev["start"].strftime("%a %b %d · All day")
                        if ev["all_day"]
                        else ev["start"].strftime("%a %b %d · %I:%M %p").lstrip("0")
                    )
                    with ui.row().classes("w-full items-center justify-between py-2 border-b border-slate-100"):
                        ui.label(f"[{ev['owner']}] {ev['title']}").classes("text-sm font-medium")
                        with ui.row().classes("items-center gap-2"):
                            ui.label(when_str).classes("text-xs text-slate-500")
                            if ev.get("source") == "app" and ev.get("id"):
                                ui.button(
                                    "✕",
                                    on_click=lambda _, eid=ev["id"]: delete_native_event(eid),
                                ).props("flat dense color=grey")

with ui.footer().classes("bg-white border-t border-slate-200 px-4 py-2"):
    with ui.row().classes("w-full max-w-4xl mx-auto justify-around items-center"):
        ui.button("🏠 Home", on_click=lambda: set_tab("home")).props("flat size=lg")
        ui.button("📋 Schedules", on_click=lambda: set_tab("schedules")).props("flat size=lg")
        ui.button("🧺 Items", on_click=lambda: set_tab("items")).props("flat size=lg")
        ui.button("📅 Calendar", on_click=lambda: set_tab("calendar")).props("flat size=lg")


state["events"] = fetch_upcoming_events(
    state["calendar_feeds"], days_ahead=7, local_tz_name=LOCAL_TZ
)
ui.timer(900.0, refresh_calendar)
render_main()
ui.run(title="Household Hub", port=8080, reload=True)