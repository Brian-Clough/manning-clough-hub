from nicegui import ui

# Mock state for Step 1 (we will move this to a real store in later steps)
state = {
    "kids_routine": [
        {"id": 1, "icon": "🪥", "label": "Brush Teeth", "done": False},
        {"id": 2, "icon": "👕", "label": "Get Dressed", "done": False},
        {"id": 3, "icon": "👟", "label": "Shoes On", "done": False},
        {"id": 4, "icon": "🎒", "label": "Pack Backpack", "done": False},
    ],
    "meals": [
        {"name": "Taco Night", "ingredients": ["Tortillas", "Ground Turkey", "Salsa", "Avocados"]},
        {"name": "Sheet-Pan Salmon", "ingredients": ["Salmon", "Broccoli", "Olive Oil", "Lemon"]},
        {"name": "Pasta & Marinara", "ingredients": ["Pasta", "Marinara Sauce", "Parmesan"]},
    ],
    "groceries": [
        {"item": "Bananas", "aisle": "Produce", "checked": False},
        {"item": "Milk", "aisle": "Dairy", "checked": False},
    ],
}


def toggle_routine_item(item: dict) -> None:
    item["done"] = not item["done"]
    render_app.refresh()


def reset_routine() -> None:
    for item in state["kids_routine"]:
        item["done"] = False
    render_app.refresh()


def add_meal_ingredients(meal: dict) -> None:
    existing = {g["item"].lower() for g in state["groceries"]}
    for ing in meal["ingredients"]:
        if ing.lower() not in existing:
            state["groceries"].append({"item": ing, "aisle": "Pantry / Fresh", "checked": False})
    ui.notify(f"Added items from {meal['name']}")
    render_app.refresh()


def add_grocery_item(input_el) -> None:
    name = (input_el.value or "").strip()
    if not name:
        return
    state["groceries"].append({"item": name, "aisle": "General", "checked": False})
    input_el.value = ""
    render_app.refresh()


@ui.refreshable
def render_app() -> None:
    with ui.header().classes("items-center justify-between bg-slate-800 text-white px-4"):
        ui.label("Household Hub").classes("text-lg font-semibold")
        ui.button("Reset Morning Routine", on_click=reset_routine).props("flat color=white")

    with ui.column().classes("w-full max-w-6xl mx-auto p-4 gap-6"):
        # Responsive 2-column grid on tablet/desktop, 1 column on phone
        with ui.grid().classes("w-full grid-cols-1 md:grid-cols-2 gap-6"):
            # Left panel: Kids' Visual Schedule
            with ui.card().classes("w-full p-4"):
                ui.label("Morning Routine").classes("text-xl font-bold mb-3")
                with ui.grid().classes("w-full grid-cols-2 gap-3"):
                    for item in state["kids_routine"]:
                        card_style = (
                            "bg-emerald-100 opacity-70 cursor-pointer p-4 items-center text-center"
                            if item["done"]
                            else "bg-amber-50 hover:bg-amber-100 cursor-pointer p-4 items-center text-center"
                        )
                        with ui.card().classes(card_style).on("click", lambda _, it=item: toggle_routine_item(it)):
                            ui.label(item["icon"]).classes("text-4xl")
                            ui.label(item["label"]).classes("text-base font-medium mt-1")
                            ui.label("Done" if item["done"] else "Tap when done").classes("text-xs text-slate-500")

            # Right panel: Meal Pool + Grocery List
            with ui.column().classes("w-full gap-6"):
                with ui.card().classes("w-full p-4"):
                    ui.label("Low-Pressure Meal Pool").classes("text-xl font-bold mb-1")
                    ui.label("Tap a meal to send its ingredients to groceries").classes("text-xs text-slate-500 mb-3")
                    with ui.row().classes("gap-2 flex-wrap"):
                        for meal in state["meals"]:
                            ui.button(
                                meal["name"],
                                on_click=lambda _, m=meal: add_meal_ingredients(m),
                            ).props("outline")

                with ui.card().classes("w-full p-4"):
                    ui.label("Shared Grocery List").classes("text-xl font-bold mb-3")
                    with ui.row().classes("w-full items-center gap-2 mb-3"):
                        new_item = ui.input(placeholder="Add item...").classes("flex-grow")
                        new_item.on("keydown.enter", lambda _, el=new_item: add_grocery_item(el))
                        ui.button("Add", on_click=lambda _, el=new_item: add_grocery_item(el))

                    for entry in state["groceries"]:
                        ui.checkbox(
                            f"{entry['item']} ({entry['aisle']})",
                            value=entry["checked"],
                            on_change=lambda e, g=entry: g.update({"checked": e.value}),
                        )


render_app()
ui.run(title="Household Hub", port=8080, reload=True)
