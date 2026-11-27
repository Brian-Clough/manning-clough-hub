from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import httpx
import icalendar
import recurring_ical_events


def fetch_upcoming_events(
    feeds: list[dict[str, str]],
    days_ahead: int = 7,
    local_tz_name: str = "America/Chicago",
) -> list[dict]:
    """Fetch and merge upcoming events from named .ics feeds.

    Each item in `feeds` should be:
    {"owner": "Alex", "url": "https://.../basic.ics"}
    """
    local_tz = ZoneInfo(local_tz_name)
    now_local = datetime.now(local_tz)
    start_dt = now_local.replace(hour=0, minute=0, second=0, microsecond=0)
    end_dt = start_dt + timedelta(days=days_ahead)

    merged: list[dict] = []

    with httpx.Client(timeout=10.0, follow_redirects=True) as client:
        for feed in feeds:
            owner = feed.get("owner", "Family")
            url = (feed.get("url") or "").strip()
            if not url:
                continue

            try:
                response = client.get(url)
                response.raise_for_status()
                cal = icalendar.Calendar.from_ical(response.content)
                occurrences = recurring_ical_events.of(cal).between(start_dt, end_dt)
            except Exception as exc:
                merged.append(
                    {
                        "owner": owner,
                        "title": f"Calendar sync issue ({exc.__class__.__name__})",
                        "start": now_local,
                        "all_day": False,
                        "is_error": True,
                    }
                )
                continue

            for event in occurrences:
                raw_start = event.get("DTSTART").dt
                all_day = False

                if isinstance(raw_start, datetime):
                    if raw_start.tzinfo is None:
                        start_aware = raw_start.replace(tzinfo=timezone.utc).astimezone(local_tz)
                    else:
                        start_aware = raw_start.astimezone(local_tz)
                else:
                    # All-day events have a `date` rather than `datetime`
                    all_day = True
                    start_aware = datetime(
                        raw_start.year, raw_start.month, raw_start.day, tzinfo=local_tz
                    )

                merged.append(
                    {
                        "owner": owner,
                        "title": str(event.get("SUMMARY", "Untitled Event")),
                        "start": start_aware,
                        "all_day": all_day,
                        "is_error": False,
                    }
                )

    merged.sort(key=lambda item: item["start"])
    return merged