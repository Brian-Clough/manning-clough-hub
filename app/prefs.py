"""Each person's comfort settings: how the app looks and moves for them. No UI here."""

DEFAULTS = {
    "reduced_motion": False,
    "contrast": "normal",  # normal | high
    "text_size": "normal",  # normal | large | xlarge
    "font": "default",  # default | easy  (Lexend, a font designed to be easy to read)
    "theme": "garden",  # garden | calm  (calm: cooler, paler, fewer colours)
    "time_numbers": False,  # show minutes in the gentle timer (off: words and a bar only)
}

CHOICES = {
    "contrast": ("normal", "high"),
    "text_size": ("normal", "large", "xlarge"),
    "font": ("default", "easy"),
    "theme": ("garden", "calm"),
}


def get(all_prefs: dict, member_id: str) -> dict:
    """This person's settings with anything missing filled in from the defaults."""
    return {**DEFAULTS, **{k: v for k, v in all_prefs.get(member_id, {}).items() if k in DEFAULTS}}


def set_pref(all_prefs: dict, member_id: str, key: str, value) -> bool:
    if key not in DEFAULTS:
        return False
    if key in CHOICES and value not in CHOICES[key]:
        return False
    if key not in CHOICES and not isinstance(value, bool):
        return False
    all_prefs.setdefault(member_id, {})[key] = value
    return True


def css_classes(prefs: dict) -> list[str]:
    """Class names to put on the page for these settings (the stylesheet defines what they do)."""
    classes = []
    if prefs["reduced_motion"]:
        classes.append("pref-calm-motion")
    if prefs["contrast"] == "high":
        classes.append("pref-contrast")
    if prefs["text_size"] != "normal":
        classes.append(f"pref-text-{prefs['text_size']}")
    if prefs["font"] == "easy":
        classes.append("pref-easy-font")
    if prefs["theme"] == "calm":
        classes.append("pref-theme-calm")
    return classes
