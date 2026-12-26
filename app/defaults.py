"""Starting content for a new household database. Edit freely; existing data is never overwritten."""

DEFAULT_HOUSEHOLD_DATA = {
    "members": [
        {
            "id": "m1",
            "name": "Amy",
            "avatar": "👩",
            "color": "bg-teal-100 border-teal-300",
            "icon": "🌿",
            "status": "Calm / Steady",
            "custom_statuses": [],
            "status_shared": False,
            "support": None,
        },
        {
            "id": "m2",
            "name": "Brian",
            "avatar": "🧑",
            "color": "bg-sky-100 border-sky-300",
            "icon": "🌿",
            "status": "Calm / Steady",
            "custom_statuses": [],
            "status_shared": False,
            "support": None,
        },
        {
            "id": "m3",
            "name": "Merlin",
            "avatar": "🧒",
            "color": "bg-amber-100 border-amber-300",
            "icon": "⚡",
            "status": "High Energy",
            "custom_statuses": [],
            "status_shared": False,
            "support": None,
        },
        {
            "id": "m4",
            "name": "Sylvan",
            "avatar": "🧒",
            "color": "bg-indigo-100 border-indigo-300",
            "icon": "😊",
            "status": "Happy / Sillies",
            "custom_statuses": [],
            "status_shared": False,
            "support": None,
        },
    ],
    "announcements": [
        {"author": "Household", "text": "Library books go in the backpack tonight."},
        {"author": "Household", "text": "Easy leftovers for dinner."},
    ],
    "schedules": {
        "Morning": [
            {"id": 1, "icon": "🪥", "label": "Brush Teeth"},
            {"id": 2, "icon": "👕", "label": "Get Dressed"},
            {"id": 3, "icon": "👟", "label": "Shoes On"},
            {"id": 4, "icon": "🎒", "label": "Pack Backpack"},
        ],
        "After School": [
            {"id": 1, "icon": "🍎", "label": "Snack & Water"},
            {"id": 2, "icon": "🎒", "label": "Unpack Bag"},
            {"id": 3, "icon": "🎧", "label": "Quiet / Reset Time"},
        ],
        "Bedtime": [
            {"id": 1, "icon": "🛁", "label": "Bath / Wash Up"},
            {"id": 2, "icon": "🛌", "label": "Pajamas On"},
            {"id": 3, "icon": "🦷", "label": "Brush Teeth"},
            {"id": 4, "icon": "📖", "label": "Story / Wind Down"},
        ],
    },
    "schedule_progress": {
        "date": "",
        "completed": {},
    },
    "meals": [
        {
            "name": "Tacos",
            "ingredients": ["Beans", "Tortillas", "Shredded cheese", "Sour cream", "Salsa", "Avocados"],
            "recipe_ref": "",
        },
        {
            "name": "Sticky miso salmon bowl",
            "ingredients": ["Salmon", "Sushi rice", "White miso", "Fresh ginger", "Lemons", "Butter", "Cucumber"],
            "recipe_ref": "https://cooking.nytimes.com/recipes/1025510-sticky-miso-salmon-bowl",
        },
        {
            "name": "Spaghetti and meatballs",
            "ingredients": ["Pasta", "Marinara Sauce", "Frozen meatballs"],
            "recipe_ref": "",
        },
    ],
    "weekly_meals": [],
    "groceries": [
        {"item": "Bananas", "aisle": "Produce", "checked": False, "sources": []},
        {"item": "Milk", "aisle": "Dairy", "checked": False, "sources": []},
    ],
    "on_hand": [],
    "todos": [
        {"id": 1, "text": "Schedule pediatric dental checkup", "note": "Spring or early summer", "done": False},
        {"id": 2, "text": "Sort winter coats bin", "note": "No rush", "done": False},
    ],
    "packing_lists": {
        "Day Trip": [
            {"label": "Water bottles", "checked": False},
            {"label": "Snacks", "checked": False},
            {"label": "Extra layers", "checked": False},
        ],
        "Pool": [
            {"label": "Swimsuits", "checked": False},
            {"label": "Towels", "checked": False},
            {"label": "Sunscreen", "checked": False},
            {"label": "Goggles", "checked": False},
        ],
        "Overnight": [
            {"label": "Pajamas", "checked": False},
            {"label": "Toothbrush & paste", "checked": False},
            {"label": "Comfort item / stuffie", "checked": False},
        ],
        "Camping": [
            {"label": "Flashlights / headlamps", "checked": False},
            {"label": "Warm sleeping layers", "checked": False},
            {"label": "Bug spray & first aid", "checked": False},
        ],
    },
    "calendar_events": [
        {
            "id": "evt_1",
            "title": "Library storytime",
            "date": "2026-11-28",
            "time": "10:30",
            "all_day": False,
            "owner": "Household",
            "source": "app",
        }
    ],
    "credentials": {},
    "routines": {},
    "meal_prefs": {"votes": {}, "safe": {}},
    "together": {"proposals": [], "topics": [], "next_id": 1},
    "prefs": {},
    "household": {"low_demand_date": "", "resets": {}},
    "choices": {},
    "gratitude": {"notes": [], "next_id": 1},
    "previews": {},
}
