"""Sign-in for household members: hashing, first-time setup, and throttling. No UI here.

Each person picks how they sign in the first time: a password, or a picture PIN (four emoji).
Neither is tied to age; it is the person's own choice. Secrets are stored only as salted scrypt
hashes in the `credentials` section, which is never sent to browsers.
"""

import hashlib
import hmac
import secrets
import time

from storage import load_section, save_section

SECTION = "credentials"

# Twelve distinct, easy-to-tell-apart pictures for the picture PIN.
PIN_EMOJI = ["🐻", "🌙", "🚀", "🐙", "🍎", "🎸", "🦊", "⚽", "🌵", "🐳", "🍕", "⭐"]
PIN_LENGTH = 4
MIN_PASSWORD_LENGTH = 8

MAX_FAILURES = 5
LOCKOUT_SECONDS = 60

_failures: dict[str, list[float]] = {}


def _hash(secret: str, salt: bytes) -> str:
    return hashlib.scrypt(secret.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32).hex()


def pin_to_secret(emoji_picks: list[str]) -> str:
    """Turn a list of chosen emoji into the string that is hashed."""
    return "pin:" + ",".join(str(PIN_EMOJI.index(e)) for e in emoji_picks)


def valid_pin(emoji_picks: list[str]) -> bool:
    return len(emoji_picks) == PIN_LENGTH and all(e in PIN_EMOJI for e in emoji_picks)


def has_credential(member_id: str) -> bool:
    return member_id in load_section(SECTION)


def credential_kind(member_id: str) -> str | None:
    entry = load_section(SECTION).get(member_id)
    return entry["kind"] if entry else None


def set_credential(member_id: str, kind: str, secret: str) -> None:
    """Save a first credential. Refuses to overwrite one that exists."""
    if kind not in ("password", "pin"):
        raise ValueError("kind must be 'password' or 'pin'")
    if kind == "password" and len(secret) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Passwords need at least {MIN_PASSWORD_LENGTH} characters.")
    creds = load_section(SECTION)
    if member_id in creds:
        raise ValueError("This person already has a sign-in.")
    salt = secrets.token_bytes(16)
    creds[member_id] = {"kind": kind, "salt": salt.hex(), "hash": _hash(secret, salt)}
    save_section(SECTION, creds)


def reset_credential(member_id: str) -> None:
    """Remove someone's sign-in so they can choose a new one. The caller must check who is asking."""
    creds = load_section(SECTION)
    creds.pop(member_id, None)
    save_section(SECTION, creds)
    _failures.pop(member_id, None)


def seconds_locked(member_id: str, now: float | None = None) -> int:
    now = time.monotonic() if now is None else now
    recent = [t for t in _failures.get(member_id, []) if now - t < LOCKOUT_SECONDS]
    _failures[member_id] = recent
    if len(recent) >= MAX_FAILURES:
        return int(LOCKOUT_SECONDS - (now - recent[0])) + 1
    return 0


def check(member_id: str, secret: str, now: float | None = None) -> bool:
    """True if the secret matches. Repeated misses lock that person's sign-in for a minute."""
    if seconds_locked(member_id, now):
        return False
    entry = load_section(SECTION).get(member_id)
    ok = False
    if entry:
        candidate = _hash(secret, bytes.fromhex(entry["salt"]))
        ok = hmac.compare_digest(candidate, entry["hash"])
    if not ok:
        _failures.setdefault(member_id, []).append(time.monotonic() if now is None else now)
    else:
        _failures.pop(member_id, None)
    return ok


def reset_failures() -> None:
    _failures.clear()
