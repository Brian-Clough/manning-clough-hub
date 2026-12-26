import ast
import importlib
import json
import sqlite3
from pathlib import Path

import pytest

import defaults
import storage


@pytest.fixture
def db(tmp_path, monkeypatch):
    path = tmp_path / "household.db"
    monkeypatch.setattr(storage, "DB_PATH", path)
    return path


def test_seed_data_has_no_duplicate_keys():
    tree = ast.parse(Path(defaults.__file__).read_text())
    assign = next(n for n in tree.body if isinstance(n, ast.Assign))
    keys = [k.value for k in assign.value.keys]
    assert len(keys) == len(set(keys)), "a key appears twice and the first copy is silently lost"


def test_every_section_loads_with_its_default(db):
    for key, value in defaults.DEFAULT_HOUSEHOLD_DATA.items():
        assert storage.load_section(key) == value


def test_seed_groceries_carry_the_sources_field():
    for entry in defaults.DEFAULT_HOUSEHOLD_DATA["groceries"]:
        assert entry["sources"] == []


def test_save_then_load_round_trips_and_overwrites(db):
    storage.save_section("todos", [{"id": 1, "text": "a", "note": "", "done": False}])
    assert storage.load_section("todos")[0]["text"] == "a"
    storage.save_section("todos", [])
    assert storage.load_section("todos") == []


def test_loading_does_not_leak_mutations_into_the_defaults(db):
    members = storage.load_section("members")
    members[0]["name"] = "Changed"
    assert defaults.DEFAULT_HOUSEHOLD_DATA["members"][0]["name"] != "Changed"
    assert storage.load_section("members")[0]["name"] != "Changed"  # not saved either


def test_data_from_the_old_multi_household_table_is_carried_over_once(db):
    with sqlite3.connect(db) as conn:
        conn.execute(
            "CREATE TABLE household_sections (household_id TEXT NOT NULL, section_key TEXT NOT NULL, "
            "payload TEXT NOT NULL, PRIMARY KEY (household_id, section_key))"
        )
        rows = [
            ("default", "todos", json.dumps([{"id": 9, "text": "kept", "note": "", "done": False}])),
            ("other", "todos", json.dumps([{"id": 1, "text": "not mine", "note": "", "done": False}])),
        ]
        conn.executemany("INSERT INTO household_sections VALUES (?, ?, ?)", rows)
    assert storage.load_section("todos")[0]["text"] == "kept"
    # edits after the migration stick, and a second start does not re-import over them
    storage.save_section("todos", [])
    storage.init_db()
    assert storage.load_section("todos") == []
