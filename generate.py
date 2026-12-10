
import requests
import re
from pathlib import Path

# =========================================
# SAGAR INFO - SDTVLIVE PLAYLIST GENERATOR
# =========================================

SOURCE_URL = "https://df6d.short.gy/ccxcvm.m3u"

OUTPUT_FILE = "SAGAR_DAZZ.m3u"

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

# =========================================

UNWANTED_INFO = re.compile(
    r"^\s*#\s*(Playlist Name|Developer|Telegram|"
    r"Website|Channels Amount|Live Count|Last Update)\s*:",
    re.IGNORECASE
)

TARGET_NAMES = (
    "SDTVLIVE",
    "AMARIA INFO",
    "AMAIRA INFO",
    "KASHURSTB"
)


def is_target_channel(line):

    if not line.startswith("#EXTINF:"):
        return False

    # Read display name
    display_name = (
        line.rsplit(",", 1)[-1].strip().upper()
        if "," in line else ""
    )

    # Read tvg-name
    match = re.search(
        r'tvg-name="([^"]*)"',
        line,
        re.IGNORECASE
    )

    tvg_name = match.group(1).strip().upper() if match else ""

    return (
        display_name in TARGET_NAMES
        or tvg_name in TARGET_NAMES
    )


def update_category(line):

    # Update AMAIRA / AMARIA categories
    if line.startswith("#EXTINF:"):

        line = re.sub(
            r'group-title="[^"]*(?:AMAIRA|AMARIA|AMARA)[^"]*"',
            'group-title="LIVE EVENTS"',
            line,
            flags=re.IGNORECASE
        )

    # Update EXTGRP categories
    elif line.upper().startswith("#EXTGRP:"):

        if re.search(
            r"AMAIRA|AMARIA|AMARA",
            line,
            re.IGNORECASE
        ):
            line = "#EXTGRP:LIVE EVENTS"

    return line


def generate_playlist():

    print("Downloading source M3U...")

    response = requests.get(
        SOURCE_URL,
        headers=HEADERS,
        timeout=60,
        allow_redirects=True
    )

    response.raise_for_status()

    content = response.text.lstrip("\ufeff")
    lines = content.splitlines()

    if not lines or not any(
        line.strip().startswith("#EXTM3U")
        for line in lines
    ):
        raise ValueError("Invalid M3U playlist")

    result = [
        "#EXTM3U",
        "# SAGAR INFO"
    ]

    skip_channel = False
    deleted = False
    removed_info = 0
    updated_categories = 0

    for raw_line in lines:

        line = raw_line.strip()

        if not line:
            continue

        # Start of a new channel entry
        if line.startswith("#EXTINF:"):

            # Previous channel block ends here
            skip_channel = False

            # Delete only the first matching channel
            if not deleted and is_target_channel(line):

                skip_channel = True
                deleted = True

                print("Deleted channel:", line.rsplit(",", 1)[-1])
                continue

            old_line = line
            line = update_category(line)

            if line != old_line:
                updated_categories += 1

            result.append(line)
            continue

        # Delete all lines belonging to target channel
        # This includes KODIPROP, license metadata and URL
        if skip_channel:
            continue

        # Remove original owner information
        if UNWANTED_INFO.match(line):
            removed_info += 1
            continue

        # Remove duplicate M3U header
        if line.startswith("#EXTM3U"):
            continue

        # Update standalone category metadata
        old_line = line
        line = update_category(line)

        if line != old_line:
            updated_categories += 1

        result.append(line)

    if not deleted:
        raise ValueError(
            "Target channel not found. "
            "No output playlist was generated."
        )

    # Save final playlist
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
    print("Deleted target channel: 1")
    print("Removed owner details:", removed_info)
    print("Updated category lines:", updated_categories)
    print("Remaining channels:", total_channels)
    print("Output file:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_playlist()
