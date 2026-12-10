
import json
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# ================= CONFIG =================

SOURCE_URL = (
    "https://raw.githubusercontent.com/drmlive/"
    "fancode-live-events/refs/heads/main/fancode.json"
)

IST = ZoneInfo("Asia/Kolkata")
M3U_FILE = "fancode.m3u"
JSON_FILE = "upcoming.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# ==========================================


def clean(value):
    return str(value or "").replace(",", " ").replace(
        "\n", " "
    ).strip()


def format_time(value):
    if not value:
        return "Time TBA"

    try:
        if isinstance(value, (int, float)):
            timestamp = value
            if timestamp > 9999999999:
                timestamp = timestamp / 1000

            dt = datetime.fromtimestamp(
                timestamp, timezone.utc
            )
        else:
            dt = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )

        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)

        return dt.astimezone(IST).strftime(
            "%d-%m-%Y %I:%M %p"
        ) + " IST"

    except (ValueError, TypeError, OverflowError, OSError):
        return str(value)


def fetch_data():
    request = urllib.request.Request(
        SOURCE_URL,
        headers=HEADERS
    )

    with urllib.request.urlopen(
        request, timeout=30
    ) as response:
        return json.loads(
            response.read().decode("utf-8")
        )


def get_start_time(match):
    # Supports common source field names
    for key in (
        "startTime",
        "start_time",
        "startDate",
        "start_date",
        "event_start_time"
    ):
        if match.get(key):
            return match[key]

    return None


def main():

    print("Fetching FanCode JSON...")

    data = fetch_data()

    matches = data.get("matches", [])

    if not isinstance(matches, list):
        raise ValueError("Invalid matches array")

    upcoming = []

    for match in matches:

        status = str(
            match.get("status", "")
        ).strip().upper()

        if status != "UPCOMING":
            continue

        start = get_start_time(match)

        title = clean(
            match.get("match_name")
            or match.get("title")
            or match.get("name")
            or "Upcoming Event"
        )

        category = clean(
            match.get("event_category")
            or match.get("category")
            or "Sports"
        )

        tournament = clean(
            match.get("event_name")
            or match.get("tournament")
            or ""
        )

        poster = clean(
            match.get("src")
            or match.get("image")
            or match.get("poster")
            or ""
        )

        match_id = clean(
            match.get("match_id")
            or match.get("id")
            or ""
        )

        event = dict(match)

        event["display_title"] = title
        event["display_category"] = category
        event["display_tournament"] = tournament
        event["display_poster"] = poster
        event["display_time"] = format_time(start)
        event["display_match_id"] = match_id

        upcoming.append(event)

    # Sort by upcoming start time when parseable
    def sort_key(match):
        value = get_start_time(match)
        if value is None:
            return float("inf")

        try:
            if isinstance(value, (int, float)):
                return value / 1000 if value > 9999999999 else value

            dt = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )

            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)

            return dt.timestamp()

        except (ValueError, TypeError, OverflowError, OSError):
            return float("inf")

    upcoming.sort(key=sort_key)

    # ================= M3U GENERATION =================

    lines = [
        "#EXTM3U",
        "#PLAYLIST:SDTV LIVE FanCode Upcoming Events"
    ]

    for match in upcoming:

        title = match["display_title"]
        category = match["display_category"]
        tournament = match["display_tournament"]
        poster = match["display_poster"]
        event_time = match["display_time"]
        match_id = match["display_match_id"]

        lines.append(
            f'#EXTINF:-1 tvg-id="{match_id}" '
            f'tvg-name="{title}" '
            f'tvg-logo="{poster}" '
            f'group-title="{category}",'
            f'{title} | {event_time}'
        )

        lines.append(
            f"#DESCRIPTION:{tournament} | UPCOMING"
        )

        # Official event destination, not direct stream
        lines.append("https://www.fancode.com/")

    with open(
        M3U_FILE, "w", encoding="utf-8"
    ) as file:
        file.write("\n".join(lines) + "\n")

    # ================= JSON GENERATION =================

    output = {
        "name": "SDTV LIVE FanCode Upcoming Events",
        "updated": datetime.now(IST).isoformat(),
        "timezone": "Asia/Kolkata",
        "total": len(upcoming),
        "matches": upcoming
    }

    with open(
        JSON_FILE, "w", encoding="utf-8"
    ) as file:
        json.dump(
            output,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("--------------------------------")
    print("FANCODE UPDATE COMPLETED")
    print("--------------------------------")
    print("Total events:", len(upcoming))
    print("M3U:", M3U_FILE)
    print("JSON:", JSON_FILE)
    print("--------------------------------")


if __name__ == "__main__":
    main()
