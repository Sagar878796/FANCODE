
import json
import urllib.request
from datetime import datetime, timezone

SOURCE_URL = (
    "https://raw.githubusercontent.com/drmlive/"
    "fancode-live-events/refs/heads/main/fancode.json"
)

def fetch_json():
    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def clean(value):
    return str(value or "").replace(",", " ").replace("\n", " ").strip()

def main():
    data = fetch_json()
    matches = data.get("matches", [])

    upcoming = [
        match for match in matches
        if str(match.get("status", "")).upper() == "UPCOMING"
    ]

    # Generate M3U
    lines = [
        "#EXTM3U",
        "#PLAYLIST:SDTV LIVE FanCode Upcoming Events"
    ]

    for match in upcoming:
        title = clean(match.get("match_name") or match.get("title"))
        category = clean(match.get("event_category", "Sports"))
        tournament = clean(match.get("event_name", ""))
        poster = clean(match.get("src", ""))
        start_time = clean(match.get("startTime", ""))
        match_id = clean(match.get("match_id", ""))

        lines.append(
            f'#EXTINF:-1 tvg-id="{match_id}" '
            f'tvg-logo="{poster}" '
            f'group-title="{category}" '
            f'tvg-name="{title}",{title} - UPCOMING'
        )

        lines.append(
            f'#DESCRIPTION:{tournament} | {start_time}'
        )

        # Official FanCode destination, not a direct video stream
        lines.append("https://www.fancode.com/")

    with open("fancode.m3u", "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")

    # Generate poster and upcoming event JSON
    output = {
        "name": "SDTV LIVE FanCode Upcoming",
        "updated": datetime.now(timezone.utc).isoformat(),
        "total": len(upcoming),
        "matches": upcoming
    }

    with open("upcoming.json", "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print(f"Total upcoming events: {len(upcoming)}")
    print("Generated fancode.m3u and upcoming.json")

if __name__ == "__main__":
    main()
