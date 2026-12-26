from collections.abc import Callable

from nicegui import ui
from nicegui.testing import User


async def go(user: User, label: str, expect: str | None = None) -> None:
    user.find(kind=ui.button, content=label).click()
    if expect:
        await user.should_see(expect)


async def open_todos(user: User) -> None:
    await go(user, "Items", "Meals & Groceries")
    await go(user, "To-Dos", "What to keep in mind")


async def test_each_tab_renders(user: User):
    await user.open("/")
    await user.should_see("Calm / Steady")
    for label, expect in (("Schedules", "Brush Teeth"), ("Items", "Tacos"), ("Calendar", "Shared Family Calendar")):
        await go(user, label)
        await user.should_see(expect)


async def test_two_people_do_not_move_each_others_screens(user: User, create_user: Callable[[], User]):
    other = create_user()
    await user.open("/")
    await other.open("/")
    await go(user, "Calendar")
    await user.should_see("Shared Family Calendar")
    await other.should_not_see("Shared Family Calendar")
    await other.should_see("Calm / Steady")
    await go(other, "Schedules")
    await other.should_see("Brush Teeth")
    await user.should_not_see("Brush Teeth")


async def test_a_change_by_one_person_appears_on_the_others_screen(user: User, create_user: Callable[[], User]):
    other = create_user()
    for u in (user, other):
        await u.open("/")
        await open_todos(u)
    user.find("What to keep in mind...").type("Renew passports")
    user.find(kind=ui.button, content="Add").click()
    await user.should_see("Renew passports")
    await other.should_see("Renew passports")


async def test_the_change_survives_a_reload(user: User):
    await user.open("/")
    await open_todos(user)
    user.find("What to keep in mind...").type("Buy stamps")
    user.find(kind=ui.button, content="Add").click()
    await user.should_see("Buy stamps")
    await user.open("/")  # a fresh page load reads the saved data
    await open_todos(user)
    await user.should_see("Buy stamps")
