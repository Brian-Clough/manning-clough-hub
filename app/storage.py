import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/household.db")
DEFAULT_HOUSEHOLD_ID = "default"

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
        },
        {
            "id": "m2",
            "name": "Brian",
            "avatar": "🧑",
            "color": "bg-sky-100 border-sky-300",
            "icon": "🌿",
            "status": "Calm / Steady",
            "custom_statuses": [],
        },
        {
            "id": "m3",
            "name": "Merlin",
            "avatar": "🧒",
            "color": "bg-amber-100 border-amber-300",
            "icon": "⚡",
            "status": "High Energy",
            "custom_statuses": [],
        },
        {
            "id": "m4",
            "name": "Sylvan",
            "avatar": "🧒",
            "color": "bg-indigo-100 border-indigo-300",
            "icon": "😊",
            "status": "Happy / Sillies",
            "custom_statuses": [],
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
    "weekly_meals": [],
    "groceries": [
        {"item": "Bananas", "aisle": "Produce", "checked": False},
        {"item": "Milk", "aisle": "Dairy", "checked": False},
    ],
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
}


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS household_sections (
                household_id TEXT NOT NULL,
                section_key TEXT NOT NULL,
                payload TEXT NOT NULL,
                PRIMARY KEY (household_id, section_key)
            )
            """
        )
        conn.commit()


def ensure_household_seeded(household_id: str = DEFAULT_HOUSEHOLD_ID) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        for key, default_value in DEFAULT_HOUSEHOLD_DATA.items():
            conn.execute(
                """
                INSERT OR IGNORE INTO household_sections (household_id, section_key, payload)
                VALUES (?, ?, ?)
                """,
                (household_id, key, json.dumps(default_value)),
            )
        conn.commit()


def load_section(section_key: str, household_id: str = DEFAULT_HOUSEHOLD_ID):
    ensure_household_seeded(household_id)
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            """
            SELECT payload FROM household_sections
            WHERE household_id = ? AND section_key = ?
            """,
            (household_id, section_key),
        ).fetchone()
    if not row:
        return json.loads(json.dumps(DEFAULT_HOUSEHOLD_DATA[section_key]))
    return json.loads(row[0])


def save_section(section_key: str, value, household_id: str = DEFAULT_HOUSEHOLD_ID) -> None:
    ensure_household_seeded(household_id)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO household_sections (household_id, section_key, payload)
            VALUES (?, ?, ?)
            ON CONFLICT(household_id, section_key)
            DO UPDATE SET payload = excluded.payload
            """,
            (household_id, section_key, json.dumps(value)),
        )
        conn.commit()