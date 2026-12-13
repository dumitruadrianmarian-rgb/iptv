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

import re
def norm(s):
    s = re.sub(r"\b(hd|fhd|uhd|4k|tv)\b", "", s.lower())
    return re.sub(r"[^a-z0-9]", "", s)

LOGO, BYNAME = {}, {}
try:
    logos = {}
    for l in get("https://iptv-org.github.io/api/logos.json"):
        logos.setdefault(l["channel"], l["url"])
    for ch in get("https://iptv-org.github.io/api/channels.json"):
        url = logos.get(ch["id"])
        if not url:
            continue
        for nm in [ch["name"]] + ch.get("alt_names", []):
            k = norm(nm)
            if k:
                LOGO.setdefault((k, ch["country"].lower()), url)
                BYNAME.setdefault(k, set()).add(url)
except Exception:
    pass

def logo_for(name, country):
    k = norm(name)
    u = LOGO.get((k, country))
    if not u and len(BYNAME.get(k, ())) == 1:
        u = next(iter(BYNAME[k]))
    return u or ""

codes = sorted(p["path"][13:-5] for p in get(TREE)["tree"]
               if p["path"].startswith("tv/countries/") and p["path"].endswith(".json"))
codes = [c for c in FIRST if c in codes] + [c for c in codes if c not in FIRST]
lines, n, nl = ["#EXTM3U"], 0, 0
for c in codes:
    try:
        chans = get(BASE + c + ".json")
    except Exception:
        continue
    group = NAMES.get({"UK": "GB"}.get(c.upper(), c.upper()), c.upper())
    for ch in chans:
        streams = (ch.get("sources") or {}).get("streams") or []
        if not streams or ch.get("isGeoBlocked"):
            continue
        name = ch.get("name", "?").replace(",", " ")
        logo = logo_for(ch.get("name", ""), c)
        if logo: nl += 1
        lines.append(f'#EXTINF:-1 tvg-id="{ch.get("nanoid","")}" tvg-logo="{logo}" group-title="{group}",{name}')
        lines.append(streams[0])
        n += 1
if n > 100:
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{n} canale, {nl} cu logo, {len(codes)} tari")
