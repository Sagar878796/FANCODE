
import requests
import re
from pathlib import Path

SOURCE_URL = "https://df6d.short.gy/ccxcvm.m3u"

LOGO_URL = (
    "https://raw.githubusercontent.com/"
    "YOUR_USERNAME/YOUR_REPO/main/assets/sdtvlive.png"
)

OUTPUT = "SAGAR_DAZZ.m3u"

response = requests.get(
    SOURCE_URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=60
)
response.raise_for_status()

lines = response.text.lstrip("\ufeff").splitlines()

if not lines or not lines[0].strip().startswith("#EXTM3U"):
    raise ValueError("Invalid M3U source")

result = []
changed = 0

def set_attribute(line, key, value):
    pattern = rf'{key}="[^"]*"'
    replacement = f'{key}="{value}"'

    if re.search(pattern, line):
        return re.sub(pattern, replacement, line)

    return line.replace("#EXTINF:", f'#EXTINF: {replacement} ', 1)

for line in lines:
    if line.startswith("#EXTINF:") and (
        "AMARIA INFO" in line.upper()
        or "KASHURSTB" in line.upper()
    ):
        line = set_attribute(line, "tvg-name", "SDTVLIVE")
        line = set_attribute(line, "tvg-logo", LOGO_URL)

        if "," in line:
            line = line.rsplit(",", 1)[0] + ",SDTVLIVE"

        changed += 1

    result.append(line)

if changed == 0:
    raise ValueError("AMARIA INFO / KashurStb entry not found")

Path(OUTPUT).write_text(
    "\n".join(result) + "\n",
    encoding="utf-8"
)

print("SDTVLIVE playlist generated")
print("Updated entries:", changed)
