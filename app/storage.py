import json
import sqlite3

from config import DB_PATH
from defaults import DEFAULT_HOUSEHOLD_DATA


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    """Create the table, and carry over data from the earlier multi-household layout once."""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sections (
                section_key TEXT PRIMARY KEY,
                payload TEXT NOT NULL
            )
            """
        )
        old = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='household_sections'"
        ).fetchone()
        if old:
            conn.execute(
                """
                INSERT OR IGNORE INTO sections (section_key, payload)
                SELECT section_key, payload FROM household_sections WHERE household_id = 'default'
                """
            )
        conn.commit()


def ensure_seeded() -> None:
    init_db()
    with _connect() as conn:
        for key, default_value in DEFAULT_HOUSEHOLD_DATA.items():
            conn.execute(
                "INSERT OR IGNORE INTO sections (section_key, payload) VALUES (?, ?)",
                (key, json.dumps(default_value)),
            )
        conn.commit()


def load_section(section_key: str):
    ensure_seeded()
    with _connect() as conn:
        row = conn.execute(
            "SELECT payload FROM sections WHERE section_key = ?", (section_key,)
        ).fetchone()
    if not row:
        return json.loads(json.dumps(DEFAULT_HOUSEHOLD_DATA[section_key]))
    return json.loads(row[0])


def save_section(section_key: str, value) -> None:
    ensure_seeded()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO sections (section_key, payload) VALUES (?, ?)
            ON CONFLICT(section_key) DO UPDATE SET payload = excluded.payload
            """,
            (section_key, json.dumps(value)),
        )
        conn.commit()


def session_secret(from_env: str = "") -> str:
    """The key that signs sign-in cookies: from the environment if given, else made once and kept."""
    if from_env:
        return from_env
    import secrets

    ensure_seeded()
    with _connect() as conn:
        row = conn.execute("SELECT payload FROM sections WHERE section_key = '_session_secret'").fetchone()
        if row:
            return json.loads(row[0])
        value = secrets.token_hex(32)
        conn.execute("INSERT INTO sections (section_key, payload) VALUES ('_session_secret', ?)", (json.dumps(value),))
        conn.commit()
        return value
