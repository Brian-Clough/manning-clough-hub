from collections.abc import Callable

from nicegui import ui
from nicegui.testing import User


async def go(user: User, label: str, expect: str | None = None) -> None:
    user.find(kind=ui.button, content=label).click()
    if expect:
        await user.should_see(expect)


async def join(user: User, name: str = "Amy", password: str = "a-long-password") -> None:
    """Open the app and get past the sign-in screen the first time someone uses it."""
    await user.open("/")
    await user.should_see("Who's using this?")
    await go(user, name, "First time here")
    await go(user, "A password", "Choose a password")
    user.find("Password").type(password)
    user.find("Type it again").type(password)
    await go(user, "Save and go in", "Switch person")


async def open_todos(user: User) -> None:
    await go(user, "Items", "Meals & Groceries")
    await go(user, "To-Dos", "What to keep in mind")


async def test_each_tab_renders(user: User):
    await join(user)
    for label, expect in (("Schedules", "Brush Teeth"), ("Items", "Tacos"), ("Calendar", "Shared Family Calendar")):
        await go(user, label)
        await user.should_see(expect)


async def test_two_people_do_not_move_each_others_screens(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)
    await join(other, "Brian")
    await go(user, "Calendar")
    await user.should_see("Shared Family Calendar")
    await other.should_not_see("Shared Family Calendar")
    await other.should_see("Calm / Steady")
    await go(other, "Schedules")
    await other.should_see("Brush Teeth")
    await user.should_not_see("Brush Teeth")


async def test_a_change_by_one_person_appears_on_the_others_screen(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)
    await join(other, "Brian")
    for u in (user, other):
        await open_todos(u)
    user.find("What to keep in mind...").type("Renew passports")
    user.find(kind=ui.button, content="Add").click()
    await user.should_see("Renew passports")
    await other.should_see("Renew passports")


async def test_the_change_survives_a_reload(user: User):
    await join(user)
    await open_todos(user)
    user.find("What to keep in mind...").type("Buy stamps")
    user.find(kind=ui.button, content="Add").click()
    await user.should_see("Buy stamps")
    await user.open("/")  # a fresh page load: still signed in, saved data still there
    await user.should_see("Calm / Steady")
    await open_todos(user)
    await user.should_see("Buy stamps")


async def test_picture_pin_sign_up_sign_out_and_back_in(user: User):
    await user.open("/")
    await go(user, "Sylvan", "First time here")
    await go(user, "Pictures", "Tap four pictures")
    for _ in range(2):  # pick, then confirm
        for emoji in ("🐻", "🌙", "🚀", "🐙"):
            await go(user, emoji)
    await user.should_see("Switch person")
    await go(user, "Switch person", "Who's using this?")
    await go(user, "Sylvan", "Tap your four pictures")
    for emoji in ("🐻", "🌙", "🚀", "🍎"):  # wrong last picture
        await go(user, emoji)
    await user.should_not_see("Switch person")
    for emoji in ("🐻", "🌙", "🚀", "🐙"):
        await go(user, emoji)
    await user.should_see("Switch person")


async def test_wrong_password_is_refused_and_nothing_is_shown(user: User):
    await join(user)
    await go(user, "Switch person", "Who's using this?")
    await go(user, "Amy", "Welcome back")
    user.find("Password").type("not-the-password")
    await go(user, "Sign in")
    await user.should_not_see("Calm / Steady")
    await user.should_see("Welcome back")


async def test_the_app_is_not_visible_before_signing_in(user: User):
    await user.open("/")
    await user.should_see("Who's using this?")
    await user.should_not_see("Calm / Steady")
    await user.should_not_see("Brush Teeth")


async def test_health_check_answers_without_signing_in(user: User):
    response = await user.http_client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"ok": True}


async def test_you_only_see_your_own_routines_and_your_changes_stay_yours(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)  # Amy
    await join(other, "Brian")
    await go(user, "Schedules", "Your routines")
    await user.should_see("Brush Teeth")
    # nobody else's name or a "who is checking off" picker is on the screen
    await user.should_not_see("Who is checking off?")

    # Amy renames a step in her own routine
    await go(user, "Make it mine", "Change the words")
    user.find(kind=ui.input, content="Brush Teeth").type(" now?").trigger("blur")
    await go(user, "Done making changes", "Make it mine")
    await user.should_see("Brush Teeth now?")

    # Brian's copy is unchanged
    await go(other, "Schedules", "Your routines")
    await other.should_see("Brush Teeth")
    await other.should_not_see("Brush Teeth now?")


async def test_ticking_a_step_and_setting_it_aside_for_today(user: User):
    await join(user)
    await go(user, "Schedules", "Your routines")
    await user.should_see("When you're ready")
    user.find(marker="step-2").click()
    await user.should_see("Done")
    user.find(kind=ui.button, content="Not today").click()
    await user.should_see("Not today, that's okay")
    await user.should_not_see("overdue")


async def open_meals(user: User) -> None:
    await go(user, "Items", "Meals & Groceries")
    await user.should_see("Meal Cards")


async def test_a_veto_blocks_the_week_and_is_counted_not_named(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)  # Amy
    await join(other, "Brian")
    await open_meals(user)
    await open_meals(other)

    user.find(marker="vote-no-Tacos").click()
    await other.should_see("1 person can't do this one")
    await other.should_not_see("Amy can't")

    other.find(marker="week-Tacos").click()
    await other.should_see("Pick a few meal cards below")  # still nothing in the week

    user.find(marker="vote-no-Tacos").click()  # Amy lifts it
    await other.should_not_see("1 person can't do this one")
    other.find(marker="week-Tacos").click()
    await other.should_see("In Week")


async def test_safe_foods_are_named_so_the_cook_knows(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)
    await join(other, "Brian")
    await open_meals(user)
    await open_meals(other)
    user.find(marker="safe-Tacos").click()
    await other.should_see("safe for Amy")


async def test_status_is_private_until_shared_and_only_you_can_change_yours(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)  # Amy
    await join(other, "Brian")
    # Merlin's and Sylvan's seeded statuses are private: Brian sees names, not their feelings
    await other.should_not_see("High Energy")
    await other.should_not_see("Happy / Sillies")
    await user.should_see("Only you can see this")

    # Brian cannot open Amy's editor
    other.find(marker="person-m1").click()
    await other.should_not_see("How are you feeling?")

    # Amy picks a status while private: Brian still can't see it
    user.find(marker="person-m1").click()
    await user.should_see("Only you see this unless you choose to show it.")
    user.find(marker="preset-Low Battery").click()
    await user.should_see("Low Battery")
    await other.should_not_see("Low Battery")

    # Amy shares it: now Brian sees it, live
    user.find(marker="person-m1").click()
    await user.should_see("Show others")
    user.find(kind=ui.switch, content="Show others").click()
    await other.should_see("Low Battery")


async def test_support_card_shows_to_everyone_and_can_be_taken_down(user: User, create_user: Callable[[], User]):
    other = create_user()
    await join(user)
    await join(other, "Brian")
    user.find(marker="person-m1").click()
    await user.should_see("Tell everyone what would help")
    user.find(marker="support-quiet").click()
    await other.should_see("I need quiet")
    await other.should_see("You don't need to answer.")
    user.find(marker="person-m1").click()
    await user.should_see("Take my card down")
    await go(user, "Take my card down")
    await other.should_not_see("I need quiet")


async def open_together(user: User) -> None:
    await go(user, "Together", "Ideas to agree on")


async def test_an_idea_only_asks_the_people_it_affects_and_answers_stay_private(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)  # Amy
    await join(brian, "Brian")
    await open_together(user)
    await open_together(brian)

    user.find(kind=ui.input, content="An idea").type("Pizza night on Fridays")
    user.find(marker="affects-m2").click()  # untick Brian: it affects Amy, Merlin, Sylvan
    await user.should_see("Share this idea")
    await go(user, "Share this idea")
    await brian.should_see("Pizza night on Fridays")
    await brian.should_see("isn't about you")
    await brian.should_not_see("I'm in")
    await user.should_see("0 of 3 have answered")

    user.find(marker="answer-1-in").click()
    await brian.should_see("1 of 3 have answered")
    await brian.should_not_see("Amy is in")


async def test_not_sure_puts_it_on_the_list_to_talk_about_then_agreement_clears_it(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)  # Amy
    await join(brian, "Brian")
    await open_together(user)
    await open_together(brian)
    user.find(kind=ui.input, content="An idea").type("Screens off at dinner")
    user.find(marker="affects-m3").click()
    user.find(marker="affects-m4").click()  # affects Amy and Brian
    await go(user, "Share this idea")
    await brian.should_see("Screens off at dinner")

    brian.find(marker="answer-1-unsure").click()
    await user.should_see("Let's talk about this one together.")
    await user.should_see("someone wants to talk about this idea")

    brian.find(marker="answer-1-unsure").click()  # takes it back
    brian.find(marker="answer-1-ok").click()
    user.find(marker="answer-1-in").click()
    await user.should_see("✓ Screens off at dinner")
    await user.should_not_see("someone wants to talk about this idea")


async def test_a_vetoed_meal_can_be_put_on_the_family_meeting_list_without_naming_anyone(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)  # Amy
    await join(brian, "Brian")
    await open_meals(user)
    await open_meals(brian)
    user.find(marker="vote-no-Tacos").click()
    await brian.should_see("1 person can't do this one")
    brian.find(marker="talk-Tacos").click()
    await go(brian, "Together", "Family meeting")
    await brian.should_see("Tacos: someone can't do this one")
    await brian.should_not_see("Amy can't")


async def test_comfort_settings_are_saved_for_you_alone(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)
    await join(brian, "Brian")
    await go(user, "Settings", "Make it comfortable")
    user.find(marker="pref-text_size-large").click()
    user.find(marker="pref-contrast-high").click()
    user.find(marker="pref-theme-calm").click()
    await user.should_see("Make it comfortable")
    from storage import load_section

    saved = load_section("prefs")
    assert saved["m1"] == {"text_size": "large", "contrast": "high", "theme": "calm"}
    assert "m2" not in saved


async def test_low_demand_day_tucks_routines_and_todos_away_for_everyone(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)
    await join(brian, "Brian")
    await go(brian, "Schedules", "Your routines")
    user.find(marker="low-demand-home").click()
    await brian.should_see("Low-demand day")
    await brian.should_see("Routines are tucked away")
    await brian.should_see("What could I do now?")  # the optional menu stays
    await go(brian, "Items", "Meals & Groceries")
    await go(brian, "To-Dos", "Low-demand day. To-dos are tucked away")
    await user.should_see("Low-demand day")


async def test_choice_board_is_yours_and_surprise_me_suggests_one(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)
    await join(brian, "Brian")
    await go(user, "Schedules", "What could I do now?")
    await go(brian, "Schedules", "What could I do now?")
    user.find(marker="choices-edit").click()
    await user.should_see("Remove")
    user.find("Add something you like...").type("Bake bread")
    await go(user, "Add")
    user.find(marker="choices-edit").click()
    await user.should_see("Surprise me")
    await user.should_see("Bake bread")
    await brian.should_not_see("Bake bread")
    user.find(marker="surprise-me").click()
    await user.should_see("That sounds good. Enjoy.")


async def test_gentle_timer_shows_words_not_numbers_unless_asked(user: User):
    await join(user)
    await go(user, "Schedules", "A gentle timer")
    user.find(marker="timer-10").click()
    await user.should_see("Plenty of time")
    await user.should_not_see("about")
    await go(user, "Put it away", "10 minutes")


async def test_thank_you_notes_reach_only_the_person_they_are_for(user: User, create_user: Callable[[], User]):
    brian = create_user()
    merlin = create_user()
    await join(user)  # Amy
    await join(brian, "Brian")
    await join(merlin, "Merlin")
    for u in (user, brian, merlin):
        await open_together(u)
    user.find(kind=ui.select).elements.pop().set_value("m2")
    user.find("Thank you for...").type("Thank you for fixing the bike")
    user.find(marker="thanks-send").click()
    await brian.should_see("Thank you for fixing the bike")
    await merlin.should_not_see("Thank you for fixing the bike")


async def test_what_to_expect_on_a_calendar_event(user: User):
    await join(user)
    await go(user, "Calendar", "Shared Family Calendar")
    user.find("New event title...").type("Dentist")
    await go(user, "Add Event")
    await user.should_see("Dentist")
    await go(user, "What to expect")
    await user.should_see("No details yet")
    await go(user, "Add or change details")
    await user.should_see("How long")
    user.find("Who will be there").type("Dr. Lee")
    user.find("How long").type("about 30 minutes")
    user.find(marker="preview-save").click()
    await user.should_see("Who will be there: Dr. Lee")
    await user.should_see("How long: about 30 minutes")


async def test_a_password_holder_can_clear_someones_sign_in_and_they_are_told_who(user: User, create_user: Callable[[], User]):
    brian = create_user()
    await join(user)  # Amy, password
    await join(brian, "Brian")
    await go(user, "Settings", "Help someone sign in again")
    user.find(kind=ui.select).elements.pop().set_value("m2")
    user.find("Your password").type("a-long-password")
    user.find(marker="reset-go").click()
    from storage import load_section

    await user.should_see("Done. Brian will choose a new sign-in")
    assert "m2" not in load_section("credentials")
    await go(brian, "Switch person", "Who's using this?")
    await go(brian, "Brian", "First time here")
    await brian.should_see("cleared by Amy")


async def test_it_can_be_added_to_a_homescreen(user: User):
    response = await user.http_client.get("/manifest.webmanifest")
    assert response.status_code == 200
    body = response.json()
    assert body["display"] == "standalone" and body["name"] == "Household Hub"
    assert {i["sizes"] for i in body["icons"]} >= {"192x192", "512x512"}
