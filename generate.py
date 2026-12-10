
import requests
import re
from pathlib import Path

# ==========================================
# SAGAR INFO - SDTVLIVE M3U GENERATOR
# ==========================================

SOURCE_URL = "https://df6d.short.gy/ccxcvm.m3u"

OUTPUT_FILE = "SAGAR_DAZZ.m3u"

LOGO_URL = (
    "https://raw.githubusercontent.com/"
    "Sagar878796/FANCODE/main/assets/sdtvlive.png"
)

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# ==========================================

def set_attribute(line, key, value):

    pattern = rf'{re.escape(key)}="[^"]*"'

    replacement = f'{key}="{value}"'

    if re.search(pattern, line, re.IGNORECASE):
        return re.sub(
            pattern,
            replacement,
            line,
            count=1,
            flags=re.IGNORECASE
        )

    return re.sub(
        r'(#EXTINF:[^,]*)',
        lambda m: m.group(1) + " " + replacement,
        line,
        count=1
    )


def update_channel(line):

    # Replace old channel name
    if (
        "AMARIA INFO" in line.upper()
        or "AMAIRA INFO" in line.upper()
        or "KASHURSTB" in line.upper()
    ):

        line = set_attribute(
            line, "tvg-name", "SDTVLIVE"
        )

        line = set_attribute(
            line, "tvg-logo", LOGO_URL
        )

        line = set_attribute(
            line, "group-title", "LIVE EVENTS"
        )

        if "," in line:
            line = line.rsplit(",", 1)[0] + ",SDTVLIVE"

    # Replace unwanted category names
    match = re.search(
        r'group-title="([^"]*)"',
        line,
        re.IGNORECASE
    )

    if match:

        category = match.group(1).upper()

        if any(word in category for word in (
            "AMAIRA",
            "AMARIA",
            "AMARA"
        )):

            line = re.sub(
                r'group-title="[^"]*"',
                'group-title="LIVE EVENTS"',
                line,
                count=1,
                flags=re.IGNORECASE
            )

    # Also handle EXTGRP metadata
    if line.upper().startswith("#EXTGRP:"):

        category = line.split(":", 1)[1].upper()

        if any(word in category for word in (
            "AMAIRA",
            "AMARIA",
            "AMARA"
        )):
            line = "#EXTGRP:LIVE EVENTS"

    return line


def generate_playlist():

    print("Downloading M3U...")

    response = requests.get(
        SOURCE_URL,
        headers=HEADERS,
        timeout=60,
        allow_redirects=True
    )

    response.raise_for_status()

    content = response.text.lstrip("\ufeff")

    lines = content.splitlines()

    if not lines or not lines[0].strip().startswith("#EXTM3U"):
        raise ValueError("Invalid M3U playlist")

    result = [
        "#EXTM3U",
        "# SAGAR INFO"
    ]

    removed = 0
    renamed = 0
    category_changed = 0

    unwanted_info = re.compile(
        r'^\s*#\s*(Playlist Name|Developer|Telegram|'
        r'Website|Channels Amount|Live Count|Last Update)\s*:',
        re.IGNORECASE
    )

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Remove duplicate M3U headers
        if line.startswith("#EXTM3U"):
            continue

        # Remove original developer details
        if unwanted_info.match(line):
            removed += 1
            continue

        old_line = line

        # Update channel and categories
        if line.startswith("#EXTINF:"):
            line = update_channel(line)

            if (
                "SDTVLIVE" in line
                and any(x in old_line.upper()
                        for x in ("AMARIA INFO", "AMAIRA INFO", "KASHURSTB"))
            ):
                renamed += 1

            if (
                any(x in old_line.upper()
                    for x in ("AMAIRA", "AMARIA", "AMARA"))
                and 'group-title="LIVE EVENTS"' in line
            ):
                category_changed += 1

        elif line.upper().startswith("#EXTGRP:"):
            line = update_channel(line)

        result.append(line)

    if renamed == 0:
        raise ValueError(
            "Target channel not found: AMARIA INFO / KashurStb"
        )

    Path(OUTPUT_FILE).write_text(
        "\n".join(result) + "\n",
        encoding="utf-8"
    )

    total_channels = sum(
        line.startswith("#EXTINF:")
        for line in result
    )

    print("================================")
    print("SAGAR INFO PLAYLIST GENERATED")
    print("================================")
    print("Renamed channels:", renamed)
    print("Categories updated:", category_changed)
    print("Metadata removed:", removed)
    print("Total channels:", total_channels)
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_playlist()
