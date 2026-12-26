# Manning Clough Hub

A household organiser for our family: who is where, today's plans, routines, meals and groceries, to-dos, packing lists and a shared calendar. Built to be calm and low-demand, friendly to neurodivergent households and to kids who bristle at being told what to do.

Everyone has their own sign-in. The app shows nothing until someone picks who they are.

## What is in it

- **Look**: soft hand-drawn icons for tabs, people, feelings, support cards, routine steps and the "What could I do now?" menu (`app/icons.py`). An emoji with no drawing, such as one a person types, shows as the emoji.
- **Home**: announcements, and everyone's cards. Everyone sees how everyone feels, but only you can change your own. One tap puts up a support card (*I need quiet*, *Words are hard right now*, and others).
- **Schedules**: your own routines, which only you can see, change and tick (rename, reorder, hide, *Not today*). A menu of things you could do now, with *Surprise me*. A gentle timer that shows words and a bar, never a sound.
- **Items**: meals (everyone votes; *Can't do this one* is a veto; *Safe for me* marks foods you always eat), groceries, to-dos, packing lists.
- **Together**: ideas that need agreement from the people they affect, the family meeting list, and thank-you notes.
- **Calendar**: shared calendar with *What to expect* for each event (who, how long, can we leave early, how loud, a picture).
- **Settings**: text size, contrast, easier-to-read letters, calmer colours, less movement; a *low-demand day* switch that tucks routines and to-dos away until midnight; helping someone sign in again.

By design there are no red marks, streaks, scores, overdue warnings, reminders or notifications, and no screen where an adult can see how a child is doing.

## Run it on your own computer

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python app/main.py          # http://localhost:8080
```

Data is kept in `data/household.db` (ignored by git). Tests: `pip install pytest pytest-asyncio` then `pytest`.

## Settings

All optional. Set as environment variables (on the host, as "secrets" or "env").

| Variable | What it does | Default |
|---|---|---|
| `HUB_DB_PATH` | The SQLite file. On a host, put it on the persistent volume. | `data/household.db` |
| `HUB_TIMEZONE` | Timezone for "today" and calendar times. | `America/Chicago` |
| `HUB_PORT` | Port to serve on. | `8080` |
| `HUB_STORAGE_SECRET` | Signs the cookie that keeps a device signed in. If unset, one is generated once and kept in the database. | generated |
| `HUB_BACKUP_DIR` | Where nightly database copies go. | `backups/` next to the database |
| `HUB_PHOTO_DIR` | Where event pictures are kept. | `photos/` next to the database |
| `HUB_BACKUPS` | Set to `off` to stop automatic backups (the tests do this). | `on` |
| `HUB_BACKUP_KEEP` | How many copies to keep. | `14` |
| `CALENDAR_FEEDS` | Calendars to show, as JSON: `[{"owner":"Amy","url":"https://.../basic.ics"}]`. Treat the URLs like passwords. | none |
| `CALENDAR_ICS_URL` | One shared calendar link (older setting). | none |

## Put it online (Fly.io)

You need to do these yourself, because they involve your account and payment details. Fly bills by usage; this setup (one small machine and a 1 GB volume) is a few dollars a month.

1. Install the Fly command line tool and sign in: <https://fly.io/docs/flyctl/install/>, then `fly auth login`.
2. In this folder, pick a unique app name and create the app without deploying yet:
   `fly launch --no-deploy --copy-config --name YOUR-APP-NAME`
   (This reuses `fly.toml`. Say no to a database when asked.)
3. Create the volume that holds the database. Use the same region as in `fly.toml`:
   `fly volumes create hub_data --size 1 --region iad`
4. Add your calendar links as a secret (skip if you have none):
   `fly secrets set CALENDAR_FEEDS='[{"owner":"Amy","url":"https://..."}]'`
5. Deploy: `fly deploy`
6. Open `https://YOUR-APP-NAME.fly.dev`, and have everyone claim their name straight away (see "First day").

Keep it to **one machine**. The app holds live screens in memory and stores data in a single file on that machine's volume, so it is not built to run as several copies.

To update later: merge to `main`, then `fly deploy`.

## First day

- Each person taps their name and chooses how to sign in: four pictures or a password (8+ characters).
- Whoever opens a name first sets that person's sign-in, so do this together right after deploying.
- Four pictures is easy for kids and fine at home, but guessable by a determined stranger. If the site is public and that worries you, use passwords.
- There is no "forgot my sign-in" button yet. To reset one, delete that person's entry from the `credentials` section of the database (ask for help; it is a two-minute job).

## A trial run with the family

1. Deploy (above) and open the address on your own phone first.
2. Add it to each person's home screen: on iPhone use Share, then *Add to Home Screen*; on Android use the browser menu, then *Install app* or *Add to Home screen*. It then opens full screen with a leaf icon.
3. Sit down together and have everyone claim their name. Kids can pick four pictures; adults can pick either.
4. Look at **Settings** together. Let each person set how it looks for them.
5. Let the kids rewrite what they will see: the steps in their routines (*Make it mine*), their *What could I do now?* menu, and the wording of the four support cards (`SUPPORT_CARDS` in `app/status.py`, if you want to change them for everyone).
6. Try for a week. Keep a list of what annoys anyone. Anything that feels like being told what to do is a bug.

If someone forgets their sign-in, a person who signs in with a password can clear it in **Settings**. The person is told who did it.

## Backups

- Every 24 hours, and each time the app starts, it makes a consistent copy of the database in the backups folder and keeps the newest 14.
- Those copies live on the same volume as the database. They protect against mistakes, not against losing the volume. Once in a while, download one:
  `fly ssh sftp shell` then `get /data/backups/household-YYYY-MM-DD_HHMMSS.db`
  (or take a Fly volume snapshot: `fly volumes snapshots create <volume-id>`).
- Event pictures are stored on the same volume in `photos/` but are not included in the nightly database copies. They are small; download them when you download a backup.
- To restore: stop the app (`fly scale count 0`), put the chosen file at `/data/household.db`, then `fly scale count 1`.

## Checking it is healthy

`/healthz` answers `{"ok": true}` when the app is up and the database can be read. Fly checks it every 30 seconds, and the Docker image checks it too.
