import sqlite3
from datetime import datetime, timedelta

import config
import storage
from backup import backup_database


def test_backup_is_a_readable_copy_with_the_same_data():
    storage.save_section("todos", [{"id": 1, "text": "Buy stamps", "note": "", "done": False}])
    copy = backup_database(config.DB_PATH, config.DB_PATH.parent / "backups")
    rows = dict(sqlite3.connect(copy).execute("SELECT section_key, payload FROM sections").fetchall())
    assert "Buy stamps" in rows["todos"]


def test_only_the_newest_copies_are_kept(tmp_path):
    storage.ensure_seeded()
    dest = tmp_path / "b"
    start = datetime(2026, 1, 1)
    for day in range(5):
        backup_database(config.DB_PATH, dest, keep=3, now=start + timedelta(days=day))
    names = sorted(p.name for p in dest.iterdir())
    assert names == [f"household-2026-01-0{d}_000000.db" for d in (3, 4, 5)]


def test_no_partial_files_are_left_behind(tmp_path):
    storage.ensure_seeded()
    backup_database(config.DB_PATH, tmp_path / "b")
    assert not list((tmp_path / "b").glob("*.partial"))


def test_default_backup_folder_sits_next_to_the_database():
    assert config.BACKUP_DIR == config.DB_PATH.parent / "backups"
