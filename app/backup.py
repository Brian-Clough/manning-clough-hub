"""Consistent copies of the household database, kept as dated files."""

import sqlite3
from datetime import datetime
from pathlib import Path

PREFIX = "household-"


def backup_database(db_path: Path, dest_dir: Path, keep: int = 14, now: datetime | None = None) -> Path:
    """Copy the live database to dest_dir using SQLite's online backup (safe while the app is
    running), then delete all but the newest `keep` copies. Returns the new file."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = (now or datetime.now()).strftime("%Y-%m-%d_%H%M%S")
    target = dest_dir / f"{PREFIX}{stamp}.db"
    partial = target.with_suffix(".partial")
    src = sqlite3.connect(db_path)
    try:
        dst = sqlite3.connect(partial)
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()
    partial.replace(target)
    for old in sorted(dest_dir.glob(f"{PREFIX}*.db"))[:-keep]:
        old.unlink()
    return target
