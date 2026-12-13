#!/usr/bin/env python3
"""Build tvgarden.m3u from famelack-data (ex TV Garden) country JSONs."""
import json, urllib.request
try:
    from babel import Locale
    NAMES = Locale("ro").territories
except Exception:
    NAMES = {}
from pathlib import Path

BASE = "https://raw.githubusercontent.com/famelack/famelack-data/main/tv/countries/"
TREE = "https://api.github.com/repos/famelack/famelack-data/git/trees/main?recursive=1"
OUT = Path(__file__).resolve().parent / "tvgarden.m3u"
FIRST = ["ro", "md", "gb", "us", "fr", "de", "it", "es"]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "m3u-builder"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())

codes = sorted(p["path"][13:-5] for p in get(TREE)["tree"]
               if p["path"].startswith("tv/countries/") and p["path"].endswith(".json"))
codes = [c for c in FIRST if c in codes] + [c for c in codes if c not in FIRST]
lines, n = ["#EXTM3U"], 0
for c in codes:
    try:
        chans = get(BASE + c + ".json")
    except Exception:
        continue
    group = NAMES.get(c.upper(), c.upper())
    for ch in chans:
        streams = (ch.get("sources") or {}).get("streams") or []
        if not streams or ch.get("isGeoBlocked"):
            continue
        name = ch.get("name", "?").replace(",", " ")
        lines.append(f'#EXTINF:-1 tvg-id="{ch.get("nanoid","")}" group-title="{group}",{name}')
        lines.append(streams[0])
        n += 1
if n > 100:
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{n} canale, {len(codes)} tari")
