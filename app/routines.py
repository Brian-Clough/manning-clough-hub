"""Each person's own routines, and what they have ticked today. No UI here.

A routine is {"id", "name", "hidden", "steps": [{"id", "icon", "label", "hidden"}]}.
The owner decides everything about theirs: order, wording, icons, what is hidden, what to skip
today. Nothing here lets one person change another's routines or progress: every function takes
the owner's id and touches only that person's data.
"""

from copy import deepcopy

EMPTY_PROGRESS = {"date": "", "done": {}, "skipped": {}}


def seed_from_template(template: dict) -> list[dict]:
    """Starting routines for a new person, copied from the household's shared template
    ({"Morning": [{"id", "icon", "label"}, ...], ...}). After this they are the person's own."""
    routines = []
    for rid, (name, steps) in enumerate(template.items(), start=1):
        routines.append(
            {
                "id": rid,
                "name": name,
                "hidden": False,
                "steps": [
                    {"id": s["id"], "icon": s["icon"], "label": s["label"], "hidden": False}
                    for s in steps
                ],
            }
        )
    return routines


def mine(routines_by_member: dict, member_id: str, template: dict) -> list[dict]:
    """This person's routines, creating them from the template the first time."""
    if member_id not in routines_by_member:
        routines_by_member[member_id] = seed_from_template(deepcopy(template))
    return routines_by_member[member_id]


def find(routines: list[dict], routine_id: int) -> dict | None:
    return next((r for r in routines if r["id"] == routine_id), None)


def _next_id(items: list[dict]) -> int:
    return max((i["id"] for i in items), default=0) + 1


def visible_routines(routines: list[dict]) -> list[dict]:
    return [r for r in routines if not r["hidden"]]


def visible_steps(routine: dict) -> list[dict]:
    return [s for s in routine["steps"] if not s["hidden"]]


# --- editing (owner only) ---
def add_routine(routines: list[dict], name: str) -> dict | None:
    name = name.strip()
    if not name:
        return None
    routine = {"id": _next_id(routines), "name": name, "hidden": False, "steps": []}
    routines.append(routine)
    return routine


def set_routine_hidden(routine: dict, hidden: bool) -> None:
    routine["hidden"] = hidden


def add_step(routine: dict, label: str, icon: str = "✨") -> dict | None:
    label = label.strip()
    if not label:
        return None
    step = {"id": _next_id(routine["steps"]), "icon": icon.strip() or "✨", "label": label, "hidden": False}
    routine["steps"].append(step)
    return step


def rename_step(routine: dict, step_id: int, label: str | None = None, icon: str | None = None) -> None:
    step = next(s for s in routine["steps"] if s["id"] == step_id)
    if label is not None and label.strip():
        step["label"] = label.strip()
    if icon is not None and icon.strip():
        step["icon"] = icon.strip()


def move_step(routine: dict, step_id: int, direction: int) -> None:
    """Move one place earlier (-1) or later (+1) among all steps, hidden ones included."""
    steps = routine["steps"]
    i = next(k for k, s in enumerate(steps) if s["id"] == step_id)
    j = i + direction
    if 0 <= j < len(steps):
        steps[i], steps[j] = steps[j], steps[i]


def set_step_hidden(routine: dict, step_id: int, hidden: bool) -> None:
    next(s for s in routine["steps"] if s["id"] == step_id)["hidden"] = hidden


# --- today's progress (owner only) ---
def new_day(progress: dict, today: str) -> dict:
    """Progress is per day; a new day starts empty. Returns the progress to use."""
    if progress.get("date") != today or "done" not in progress:
        return {"date": today, "done": {}, "skipped": {}}
    return progress


def _bucket(progress: dict, kind: str, member_id: str, routine_id: int) -> list[int]:
    return progress.setdefault(kind, {}).setdefault(member_id, {}).setdefault(str(routine_id), [])


def is_done(progress: dict, member_id: str, routine_id: int, step_id: int) -> bool:
    return step_id in _bucket(progress, "done", member_id, routine_id)


def is_skipped(progress: dict, member_id: str, routine_id: int, step_id: int) -> bool:
    return step_id in _bucket(progress, "skipped", member_id, routine_id)


def toggle_done(progress: dict, member_id: str, routine_id: int, step_id: int) -> None:
    done = _bucket(progress, "done", member_id, routine_id)
    skipped = _bucket(progress, "skipped", member_id, routine_id)
    if step_id in done:
        done.remove(step_id)
    else:
        done.append(step_id)
        if step_id in skipped:
            skipped.remove(step_id)


def toggle_skipped(progress: dict, member_id: str, routine_id: int, step_id: int) -> None:
    """'Not today': set a step aside for today without it counting for or against anything."""
    done = _bucket(progress, "done", member_id, routine_id)
    skipped = _bucket(progress, "skipped", member_id, routine_id)
    if step_id in skipped:
        skipped.remove(step_id)
    else:
        skipped.append(step_id)
        if step_id in done:
            done.remove(step_id)


def start_over(progress: dict, member_id: str, routine_id: int) -> None:
    _bucket(progress, "done", member_id, routine_id).clear()
    _bucket(progress, "skipped", member_id, routine_id).clear()


def migrate_old_progress(old: dict) -> dict:
    """Old shape was {"date", "completed": {member: {routine_name: [ids]}}}; start fresh instead,
    since progress only lasts a day."""
    return {"date": old.get("date", ""), "done": {}, "skipped": {}}
