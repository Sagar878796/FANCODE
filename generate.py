
import requests
import re
from pathlib import Path

# ================= CONFIG =================

SOURCE_URL = "https://df6d.short.gy/ccxcvm.m3u"

OUTPUT_FILE = "SAGAR_DAZZ.m3u"

PLAYLIST_NAME = "SAGAR INFO"

# Upload your logo to GitHub and put its raw URL here
LOGO_URL = "https://raw.githubusercontent.com/Sagar878796/FANCODE/main/assets/sdtvlive.png"

# ==========================================

HEADERS = {
    "User-Agent": "Mozilla/5.0"
}


def set_attribute(line, key, value):
    pattern = rf'{re.escape(key)}="[^"]*"'
    replacement = f'{key}="{value}"'

    if re.search(pattern, line, re.IGNORECASE):
        return re.sub(
            pattern,
            lambda m: replacement,
            line,
            count=1,
            flags=re.IGNORECASE
        )

    return re.sub(
        r'(#EXTINF:[^ ]+)',
        lambda m: m.group(1) + " " + replacement,
        line,
        count=1
    )


def generate_playlist():

    print("Downloading source playlist...")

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

    # New branded header
    result = [
        "#EXTM3U",
        "# SAGAR INFO"
    ]

    changed = 0
    removed = 0

    # Metadata to remove
    unwanted = re.compile(
        r"^\s*#\s*(Playlist Name|Developer|Telegram|"
        r"Website|Channels Amount|Live Count|Last Update)\s*:",
        re.IGNORECASE
    )

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Remove duplicate M3U header
        if line.startswith("#EXTM3U"):
            continue

        # Remove original developer information
        if unwanted.match(line):
            removed += 1
            continue

        # Replace target channel name and logo
        if line.startswith("#EXTINF:"):

            if (
                "AMARIA INFO" in line.upper()
                or "KASHURSTB" in line.upper()
            ):

                line = set_attribute(
                    line, "tvg-name", "SDTVLIVE"
                )

                line = set_attribute(
                    line, "tvg-logo", LOGO_URL
                )

                # Preserve attributes, replace display name
                if "," in line:
                    line = line.rsplit(",", 1)[0] + ",SDTVLIVE"

                changed += 1

        # Preserve all other channel and DRM lines
        result.append(line)

    if changed == 0:
        raise ValueError(
            "AMARIA INFO / KashurStb channel not found. "
            "Check the source playlist."
        )

    Path(OUTPUT_FILE).write_text(
        "\n".join(result) + "\n",
        encoding="utf-8"
    )

    channel_count = sum(
        1 for line in result
        if line.startswith("#EXTINF:")
    )

    print("================================")
    print("SAGAR INFO PLAYLIST GENERATED")
    print("================================")
    print("Renamed channels:", changed)
    print("Removed metadata:", removed)
    print("Total channels:", channel_count)
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    generate_playlist()
