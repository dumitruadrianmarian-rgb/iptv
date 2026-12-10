import os
import sys
import time
import json
import re
import base64
import urllib.request
import urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import subprocess

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://cool-tv.net/'
}
STREAM_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://canale-tv.net/'
}

# Mapping of channel IDs to cool-tv page paths or direct iframe player URLs
COOL_CHANNELS = {
    # --- GENERALE ---
    "protv": {"name": "PRO TV HD", "path": "ch/protv.htm"},

    # --- FILME & SERIALE ---
    "hbo1": {"name": "HBO 1", "path": "ch/hro1-s1.htm"},
    "hbo2": {"name": "HBO 2", "path": "ch/hro2-s1.htm"},
    "hbo3": {"name": "HBO 3", "path": "ch/hro3-s1.htm"},
    "cinemax1": {"name": "Cinemax 1", "path": "ch/cmax1-s1.htm"},
    "cinemax2": {"name": "Cinemax 2", "path": "ch/cmax2-s1.htm"},
    "film_cafe": {"name": "Film Cafe", "path": "ch/film-cafe.htm"},
    "amc": {"name": "AMC", "path": "ch/amc-s1.htm"},
    "epic_drama": {"name": "Epic Drama", "path": "ch/epic-drama-s1.htm"},
    "tv1000": {"name": "TV 1000", "path": "ch/tv100.htm"},
    "viasat_kino": {"name": "Viasat Kino", "path": "ch/tv100.htm"},
    "comedy_central": {"name": "Comedy Central", "path": "ch/comedy-central.htm"},
    "filmbox_extra": {"name": "Filmbox Extra", "path": "ch/filmbox-extra.htm"},
    "filmbox_premium": {"name": "Filmbox Premium", "path": "ch/filmbox-premium-live.htm"},
    "filmbox_family": {"name": "Filmbox Family", "redirect": "https://nosignal1.antenaplay.ro/hls/fb-comedy-hd/index.m3u8"},
    "filmbox_stars": {"name": "Filmbox Stars", "redirect": "https://nosignal1.antenaplay.ro/hls/fb-love-and-crime-sd/index.m3u8"},
    "axn": {"name": "AXN", "path": "https://cronos.mangora1.cfd/000/1axy.html"},
    "axn_black": {"name": "AXN Black", "path": "https://saruman1.tharen001.cfd/000/axblack.html"},
    "axn_white": {"name": "AXN White", "path": "https://onyx1.mofta001.cfd/000/axalb.html"},
    "axn_spin": {"name": "AXN Spin", "path": "https://cronos.mangora1.cfd/000/1spyn.html"},
    "warner_tv": {"name": "Warner TV", "path": "https://atlantida1.aquax001.shop/000/tnnt.html"},
    "scifi": {"name": "Sci-Fi Channel", "path": "https://thor1.syndula001.cfd/000/schi2.html"},
    "diva": {"name": "DIVA Universal", "path": "https://thor1.syndula001.cfd/000/d1va.html"},
    "bollywood_tv": {"name": "Bollywood TV", "path": "https://flash1.bogulus1.cfd/000/1buly.html"},

    # --- SPORT ---
    "digi_sport1": {"name": "Digi Sport 1", "path": "ch/sport1-s1.htm"},
    "digi_sport2": {"name": "Digi Sport 2", "path": "ch/sport2-s1.htm"},
    "digi_sport3": {"name": "Digi Sport 3", "path": "ch/sport3-s1.htm"},
    "digi_sport4": {"name": "Digi Sport 4", "path": "ch/sport4-s1.htm"},
    "prima_sport1": {"name": "Prima Sport 1", "path": "ch/prs-1.htm"},
    "prima_sport2": {"name": "Prima Sport 2", "path": "ch/prs-2.htm"},
    "prima_sport3": {"name": "Prima Sport 3", "path": "ch/prs-3.htm"},
    "prima_sport4": {"name": "Prima Sport 4", "path": "ch/prs-4.htm"},
    "prima_sport5": {"name": "Prima Sport 5", "path": "ch/prs-5.htm"},
    "eurosport1": {"name": "Eurosport 1", "path": "ch/er1-s1.htm"},
    "eurosport2": {"name": "Eurosport 2", "path": "ch/er2-s1.htm"},

    # --- DOCUMENTARE ---
    "discovery": {"name": "Discovery Channel", "path": "ch/discovery-channel-s1.htm"},
    "id_investigation": {"name": "Investigation Discovery", "path": "https://onyx1.mofta001.cfd/000/cry.html"},
    "crime_investigation": {"name": "Crime + Investigation", "path": "https://onyx1.mofta001.cfd/000/cryinvest2.html"},
    "natgeo": {"name": "National Geographic", "path": "ch/natgeo.htm"},
    "natgeo_wild": {"name": "Nat Geo Wild", "path": "ch/nat-geo-wild-live.htm"},
    "history": {"name": "History Channel", "path": "ch/history-live.htm"},
    "hgtv": {"name": "HGTV", "path": "ch/hgtv-hd-live.htm"},
    "tlc": {"name": "TLC", "path": "ch/tlc-s1.htm"},
    "travel": {"name": "Travel Channel", "path": "https://cronos.mangora1.cfd/000/1travil.html"},
    "tv_paprika": {"name": "TV Paprika", "path": "https://galandriel1.thobias001.cfd/000/1papi.html"},
    "bbc_earth": {"name": "BBC Earth", "path": "https://saruman1.tharen001.cfd/000/ert.html"},
    "fishing_hunting": {"name": "Fishing & Hunting", "path": "https://arwen1.panaka001.cfd/000/fishy.html"},
    "viasat_explore": {"name": "Viasat Explore", "path": "ch/via-explorer.htm"},
    "viasat_history": {"name": "Viasat History", "path": "ch/via-his.htm"},
    "viasat_nature": {"name": "Viasat Nature", "path": "ch/via-nature.htm"},

    # --- COPII & ANIMATIE ---
    "cartoon_network": {"name": "Cartoon Network", "path": "ch/cartoon.htm"},
    "cartoonito": {"name": "Cartoonito", "path": "ch/cartoonito-live.htm"},
    "disney_channel": {"name": "Disney Channel", "path": "ch/disney-channel-live.htm"},
    "disney_junior": {"name": "Disney Junior", "path": "ch/disney-junior-live.htm"},
    "nickelodeon": {"name": "Nickelodeon", "path": "ch/nickelodeon.htm"},
    "nicktoons": {"name": "Nicktoons", "path": "ch/nicktoons-live.htm"},
    "nick_jr": {"name": "Nickelodeon Junior", "path": "https://galandriel1.thobias001.cfd/000/1nikijr.html"},
    "minimax": {"name": "Minimax", "path": "ch/minimaxro.htm"},
    "jim_jam": {"name": "Jim Jam", "path": "https://saruman1.tharen001.cfd/000/jimy.html"},
    "duck_tv": {"name": "Duck TV", "path": "https://arwen1.panaka001.cfd/000/duk.html"},
    "boomerang": {"name": "Boomerang", "path": "https://flash1.bogulus1.cfd/000/1bomy.html"},

    # --- MUZICA & DIVERTISMENT ---
    "kiss_tv": {"name": "Kiss TV", "path": "https://arwen1.panaka001.cfd/000/kys.html"},
    "utv": {"name": "UTV", "path": "https://cronos.mangora1.cfd/000/1utivi.html"},
    "hit_music": {"name": "Hit Music Channel", "path": "https://cronos.mangora1.cfd/000/1hitivi.html"},
    "music_channel": {"name": "Music Channel", "path": "https://arwen1.panaka001.cfd/000/much.html"},
    "zu_tv": {"name": "ZU TV", "path": "https://saruman1.tharen001.cfd/000/zzz.html"},
    "taraf_tv": {"name": "Taraf TV", "path": "https://flash1.bogulus1.cfd/000/1tarafy.html"},
    "favorit_tv": {"name": "Favorit TV", "path": "https://arwen1.panaka001.cfd/000/favorit.html"},
    "etno_tv": {"name": "Etno TV", "path": "https://arwen1.panaka001.cfd/000/etno.html"},
    "antena_stars": {"name": "Antena Stars", "path": "https://saruman1.tharen001.cfd/000/astar.html"}
}

# Cache for resolved upstream master URLs: {ch_id: (url, timestamp)}
STREAM_CACHE = {}

def resolve_upstream(ch_id):
    now = time.time()
    if ch_id in STREAM_CACHE:
        url, ts = STREAM_CACHE[ch_id]
        if now - ts < 1800:  # cache for 30 minutes
            return url

    info = COOL_CHANNELS.get(ch_id)
    if not info or "path" not in info:
        return None

    path = info["path"]
    try:
        if path.startswith("http://") or path.startswith("https://"):
            iframe_url = path
        else:
            page_url = f"https://cool-tv.net/{path}"
            req = urllib.request.Request(page_url, headers=HEADERS)
            html = urllib.request.urlopen(req, timeout=5).read().decode('utf-8', errors='ignore')

            m = re.findall(r'const\s+uk1\s*=\s*[\'\"]([^\'\"]+)[\'\"]', html)
            if not m:
                m = re.findall(r'atob\([\'\"]([^\'\"]+)[\'\"]\)', html)
            if not m:
                return None

            b64_val = m[0] + '=' * ((4 - len(m[0]) % 4) % 4)
            iframe_url = base64.b64decode(b64_val).decode('utf-8', errors='ignore')

        req_if = urllib.request.Request(iframe_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36', 'Referer': 'https://www.cool-etv.net/'})
        html_if = urllib.request.urlopen(req_if, timeout=5).read().decode('utf-8', errors='ignore')

        cat_match = re.search(r'var cat1;\(function\(\)\{.*?\}\)\(\)', html_if, re.DOTALL)
        if not cat_match:
            return None

        script = cat_match.group(0)
        script_mod, replaced = re.subn(
            r'var\s+([A-Za-z0-9_]+)=([A-Za-z0-9_]+)\(([A-Za-z0-9_]+),([A-Za-z0-9_]+)\s*\);\s*\1\(\d+\);\s*return\s+\d+\}\)\(\)$',
            r'console.log(\4);})()',
            script,
        )

        if replaced > 0:
            js_file = f"/tmp/res_{ch_id}.js"
            with open(js_file, 'w') as f:
                f.write(script_mod)
            res = subprocess.run(['node', js_file], capture_output=True, text=True)
            jou_str = res.stdout.strip()
            eval_code = jou_str + '; console.log(JSON.stringify(cat1));'
        else:
            eval_code = script + '; console.log(JSON.stringify(cat1));'

        eval_file = f"/tmp/eval_{ch_id}.js"
        with open(eval_file, 'w') as f:
            f.write(eval_code)
        res2 = subprocess.run(['node', eval_file], capture_output=True, text=True)
        streams = json.loads(res2.stdout.strip())
        raw_url = streams[0]

        # Punycode conversion for IDN domains
        parsed = urllib.parse.urlsplit(raw_url)
        hostname = parsed.hostname.encode('idna').decode('ascii')
        netloc = hostname
        if parsed.port:
            netloc += f':{parsed.port}'
        clean_url = urllib.parse.urlunsplit((parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment))

        STREAM_CACHE[ch_id] = (clean_url, now)
        return clean_url
    except Exception as e:
        print(f"[ERROR] Failed to resolve {ch_id}: {e}")
        return None


# --- AUTO FALLBACK CHANNELS (/auto/<id>.m3u8) ---
FALLBACK_CHANNELS = {
    "protv": {"primary": "http://91.235.165.117:8001/play/a08s/index.m3u8", "backup": "protv"},
}
PRIMARY_STATUS = {}  # url -> (alive, timestamp)

def primary_alive(url):
    now = time.time()
    cached = PRIMARY_STATUS.get(url)
    if cached and now - cached[1] < 20:
        return cached[0]
    alive = False
    try:
        req = urllib.request.Request(url, headers={'User-Agent': HEADERS['User-Agent']})
        with urllib.request.urlopen(req, timeout=4) as resp:
            alive = resp.status == 200 and b"#EXTM3U" in resp.read(4096)
    except Exception:
        alive = False
    PRIMARY_STATUS[url] = (alive, now)
    return alive


# --- SUBTITLE TRANSLATION ENGINE & CACHE ---
SUB_CACHE = {}
MAX_SUB_CACHE_SIZE = 1000

def normalize_lang(code):
    if not code:
        return "auto"
    c = code.lower().strip()
    mapping = {
        "eng": "en", "fra": "fr", "fre": "fr", "spa": "es",
        "deu": "de", "ger": "de", "ita": "it", "ron": "ro", "rum": "ro"
    }
    return mapping.get(c, c[:2] if len(c) == 3 else c)

def translate_cues_batch(cues, src="auto", tgt="ro"):
    if not cues:
        return []
    
    clean_src = normalize_lang(src)
    clean_tgt = normalize_lang(tgt)
    
    delimiter = " \n---\n "
    joined_text = delimiter.join(cues)
    
    gtx_sl = clean_src if clean_src and clean_src != "auto" else "auto"
    mm_pair = f"{clean_src}|{clean_tgt}" if clean_src and clean_src != "auto" else f"autodetect|{clean_tgt}"

    # Try Google GTX first
    try:
        url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=" + gtx_sl + "&tl=" + clean_tgt + "&dt=t&q=" + urllib.parse.quote(joined_text)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with urllib.request.urlopen(req, timeout=3.5) as r:
            res = json.loads(r.read().decode())
            translated_joined = "".join([part[0] for part in res[0]])
            parts = translated_joined.split("---")
            if len(parts) == len(cues):
                return [p.strip() for p in parts]
    except Exception:
        pass

    # Fallback to MyMemory
    try:
        url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(joined_text)}&langpair={mm_pair}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=3.5) as r:
            res = json.loads(r.read().decode())
            translated_joined = res.get("responseData", {}).get("translatedText", joined_text)
            parts = translated_joined.split("---")
            if len(parts) == len(cues):
                return [p.strip() for p in parts]
    except Exception:
        pass

    # Fallback to individual
    results = []
    for cue in cues:
        try:
            url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(cue)}&langpair={mm_pair}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=2.5) as r:
                res = json.loads(r.read().decode())
                results.append(res.get("responseData", {}).get("translatedText", cue))
        except Exception:
            results.append(cue)
    return results

def translate_vtt_content(vtt_raw, src="auto", tgt="ro"):
    lines = vtt_raw.splitlines()
    cues_to_translate = []

    i = 0
    while i < len(lines):
        line = lines[i]
        if "-->" in line:
            i += 1
            cue_text_parts = []
            while i < len(lines) and lines[i].strip():
                clean_part = re.sub(r'<[^>]+>', '', lines[i].strip()).strip()
                if clean_part:
                    cue_text_parts.append(clean_part)
                i += 1
            if cue_text_parts:
                cues_to_translate.append(" ".join(cue_text_parts))
        else:
            i += 1

    if not cues_to_translate:
        return vtt_raw

    translated_cues = translate_cues_batch(cues_to_translate, src=src, tgt=tgt)

    result_lines = []
    cue_pos = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        if "-->" in line:
            # Force subtitle cue to the bottom center of the screen
            ts_m = re.search(r'((?:\d{2}:)?\d{2}:\d{2}[\.,]\d{3}\s+-->\s+(?:\d{2}:)?\d{2}:\d{2}[\.,]\d{3})', line)
            if ts_m:
                clean_ts = f"{ts_m.group(1)} line:90% position:50% align:center"
                result_lines.append(clean_ts)
            else:
                result_lines.append(line)
            i += 1
            while i < len(lines) and lines[i].strip():
                i += 1
            if cue_pos < len(translated_cues):
                result_lines.append(translated_cues[cue_pos])
                cue_pos += 1
            result_lines.append("")
            while i < len(lines) and not lines[i].strip():
                i += 1
        else:
            result_lines.append(line)
            i += 1

    return "\n".join(result_lines)


# --- TV RECENTS / FORCE-STOP BRIDGE VIA ADB ---
TV_ADB_TARGET = "192.168.0.6:5555"
PROTECTED_TV_PACKAGES = {
    "com.google.android.apps.tv.launcherx",
    "com.google.android.tvlauncher",
    "com.android.systemui",
    "com.android.tv.settings",
    "com.android.providers.tv",
    "com.android.providers.settings",
    "com.tcl.tv",
    "com.tcl.tvinput",
    "com.tcl.systemserver",
    "com.tcl.globalkeyoverlay",
    "com.tcl.waterfall.overseas",
    "com.tcl.overlay.frameworkres",
    "com.tcl.partnercustomizer",
    "com.tcl.providers.config",
    "com.tcl.inputmethod.international",
    "ro.local.recents.tv",
}
ALLOWED_SYSTEM_MEDIA_APPS = {
    "com.google.android.youtube.tv",
    "com.google.android.youtube.tvmusic",
    "com.google.android.youtube.tvkids",
    "com.google.android.videos",
    "com.google.android.tv",
    "com.android.vending",
    "com.tcl.browser",
    "com.tcl.mediaplayer",
}


def run_tv_adb(shell_cmd, timeout=8):
    res = subprocess.run(
        ["adb", "-s", TV_ADB_TARGET, "shell", shell_cmd],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if res.returncode != 0:
        subprocess.run(
            ["adb", "connect", TV_ADB_TARGET],
            capture_output=True,
            text=True,
            timeout=5,
        )
        res = subprocess.run(
            ["adb", "-s", TV_ADB_TARGET, "shell", shell_cmd],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    return res


def get_tv_recents_data():
    cmd = "pm list packages -3; echo '---RECENTS---'; dumpsys activity recents | grep 'affinity='; echo '---PS---'; ps -A -o NAME,RSS"
    res = run_tv_adb(cmd, timeout=8)
    if res.returncode != 0:
        return {"ok": False, "error": res.stderr.strip() or "ADB connection failed", "apps": []}

    lines = res.stdout.splitlines()
    section = "pkgs"
    user_packages = set(ALLOWED_SYSTEM_MEDIA_APPS)
    recents_order = []
    seen_recents = set()
    rss_kb_by_pkg = {}

    for line in lines:
        s = line.strip()
        if s == "---RECENTS---":
            section = "recents"
            continue
        if s == "---PS---":
            section = "ps"
            continue

        if section == "pkgs":
            if s.startswith("package:"):
                pkg = s[len("package:"):].strip()
                if pkg and pkg not in PROTECTED_TV_PACKAGES:
                    user_packages.add(pkg)
        elif section == "recents":
            m = re.search(r"affinity=\d+:([^\s]+)", s)
            if m:
                pkg = m.group(1).split(":", 1)[0]
                if pkg not in seen_recents and pkg not in PROTECTED_TV_PACKAGES and "." in pkg:
                    seen_recents.add(pkg)
                    recents_order.append(pkg)
        else:
            parts = s.split()
            if len(parts) >= 2 and parts[-1].isdigit():
                proc_name = parts[0].split(":", 1)[0]
                rss_kb = int(parts[-1])
                if proc_name in user_packages:
                    rss_kb_by_pkg[proc_name] = rss_kb_by_pkg.get(proc_name, 0) + rss_kb

    apps = []
    added = set()
    for pkg in recents_order:
        if pkg not in user_packages:
            continue
        kb = rss_kb_by_pkg.get(pkg, 0)
        apps.append({
            "package": pkg,
            "running": kb > 0,
            "ram_mb": round(kb / 1024.0, 1),
            "recent": True,
        })
        added.add(pkg)

    extra_running = []
    for pkg, kb in rss_kb_by_pkg.items():
        if pkg not in added and pkg in user_packages:
            extra_running.append({
                "package": pkg,
                "running": True,
                "ram_mb": round(kb / 1024.0, 1),
                "recent": False,
            })
    extra_running.sort(key=lambda x: x["ram_mb"], reverse=True)
    apps.extend(extra_running)

    # Keep active apps at the top (preserving recents order)
    apps.sort(key=lambda x: (0 if x["running"] else 1))
    total_ram = round(sum(a["ram_mb"] for a in apps if a["running"]), 1)
    return {"ok": True, "tv": TV_ADB_TARGET, "total_ram_mb": total_ram, "apps": apps}


def kill_tv_packages(pkg_arg):
    if pkg_arg == "__ALL__":
        data = get_tv_recents_data()
        if not data.get("ok"):
            return data
        targets = [a["package"] for a in data["apps"] if a["running"] and a["package"] not in PROTECTED_TV_PACKAGES]
        if not targets:
            return {"ok": True, "killed": []}
        cmd = " ; ".join(f"am force-stop {p}" for p in targets)
        res = run_tv_adb(cmd, timeout=10)
        if res.returncode != 0:
            return {"ok": False, "error": res.stderr.strip() or "ADB force-stop failed", "killed": []}
        return {"ok": True, "killed": targets}

    if not re.fullmatch(r"[A-Za-z0-9_.]+", pkg_arg or "") or pkg_arg in PROTECTED_TV_PACKAGES:
        return {"ok": False, "error": "Invalid or protected package", "killed": []}

    res = run_tv_adb(f"am force-stop {pkg_arg}", timeout=6)
    if res.returncode != 0:
        return {"ok": False, "error": res.stderr.strip() or "ADB force-stop failed", "killed": []}
    return {"ok": True, "killed": [pkg_arg]}


class IPTVProxyHandler(SimpleHTTPRequestHandler):
    """Clean HTTP Request Handler for IPTV streams, Cinemagia logos, and M3U playlists."""

    def log_message(self, format, *args):
        # Silence routine chunk requests to keep logs readable
        if "/chunk" not in self.path:
            super().log_message(format, *args)

    def do_HEAD(self):
        self.do_GET(head_only=True)

    def do_POST(self):
        self.do_GET(head_only=False)

    def _send_json(self, code, payload, head_only=False):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if not head_only:
            try:
                self.wfile.write(raw)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def do_GET(self, head_only=False):
        clean_path = self.path
        if clean_path.startswith("/http://") or clean_path.startswith("/https://"):
            parts = clean_path.split("/", 3)
            clean_path = "/" + parts[3] if len(parts) > 3 else "/"

        parsed = urllib.parse.urlparse(clean_path)
        path = parsed.path

        # --- TV RECENTS / FORCE-STOP BRIDGE ---
        if path == "/tv/recents":
            data = get_tv_recents_data()
            self._send_json(200 if data.get("ok") else 502, data, head_only=head_only)
            return

        if path == "/tv/kill":
            qs = urllib.parse.parse_qs(parsed.query)
            pkg_arg = qs.get("pkg", [""])[0].strip()
            data = kill_tv_packages(pkg_arg)
            self._send_json(200 if data.get("ok") else 400, data, head_only=head_only)
            return

        if path == "/tv/trim_cache":
            res = run_tv_adb("pm trim-caches 32G internal", timeout=8)
            ok = (res.returncode == 0)
            self._send_json(200 if ok else 502, {"ok": ok, "error": res.stderr.strip()}, head_only=head_only)
            return

        # --- SUBTITLE AUTO-TRANSLATION PROXY FOR TIVIMATE ---
        if path == "/sub_proxy/master.m3u8":
            qs = urllib.parse.parse_qs(parsed.query)
            stream_url = qs.get("url", [None])[0]
            if not stream_url:
                self.send_error(400, "Missing stream url")
                return

            try:
                req = urllib.request.Request(stream_url, headers=STREAM_HEADERS)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    final_master_url = resp.geturl()
                    content = resp.read().decode("utf-8", errors="ignore")

                host_hdr = self.headers.get("Host", "192.168.0.5:8888")

                lines = content.splitlines()
                out_lines = []
                injected_groups = set()

                for line in lines:
                    line_s = line.strip()
                    if not line_s:
                        continue
                    if line_s.startswith("#EXT-X-MEDIA:") and "TYPE=SUBTITLES" in line_s:
                        sub_m = re.search(r'URI="([^"]+)"', line_s)
                        gid_m = re.search(r'GROUP-ID="([^"]+)"', line_s)
                        lang_m = re.search(r'LANGUAGE="([^"]+)"', line_s)
                        src_lang = lang_m.group(1).lower() if lang_m else "auto"
                        gid = gid_m.group(1) if gid_m else "subs"

                        # Make original track URI absolute so fallback works cleanly
                        if sub_m:
                            orig_sub_uri = sub_m.group(1)
                            abs_sub = urllib.parse.urljoin(final_master_url, orig_sub_uri)
                            line_s = line_s.replace(f'URI="{orig_sub_uri}"', f'URI="{abs_sub}"')

                        # Demote original subtitle track so Romanian is auto-selected
                        demoted_line = line_s.replace('DEFAULT=YES', 'DEFAULT=NO').replace('AUTOSELECT=YES', 'AUTOSELECT=NO')
                        out_lines.append(demoted_line)

                        if sub_m and gid not in injected_groups:
                            full_sub_url = urllib.parse.urljoin(final_master_url, sub_m.group(1))
                            ro_sub_uri = f"http://{host_hdr}/sub_proxy/playlist.m3u8?url={urllib.parse.quote(full_sub_url)}&src={src_lang}"
                            ro_tag = f'#EXT-X-MEDIA:TYPE=SUBTITLES,GROUP-ID="{gid}",NAME="Română (Auto)",DEFAULT=YES,AUTOSELECT=YES,FORCED=NO,LANGUAGE="ro",URI="{ro_sub_uri}"'
                            out_lines.append(ro_tag)
                            injected_groups.add(gid)
                    elif line_s.startswith("#EXT-X-MEDIA:"):
                        uri_m = re.search(r'URI="([^"]+)"', line_s)
                        if uri_m:
                            abs_u = urllib.parse.urljoin(final_master_url, uri_m.group(1))
                            line_s = line_s.replace(f'URI="{uri_m.group(1)}"', f'URI="{abs_u}"')
                        out_lines.append(line_s)
                    elif line_s.startswith("#"):
                        out_lines.append(line_s)
                    else:
                        abs_stream = urllib.parse.urljoin(final_master_url, line_s)
                        out_lines.append(abs_stream)

                body = "\n".join(out_lines).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.apple.mpegurl")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if not head_only:
                    self.wfile.write(body)
                return
            except Exception as e:
                try:
                    self.send_error(502, f"Failed to proxy master playlist: {e}")
                except:
                    pass
                return

        elif path == "/sub_proxy/playlist.m3u8":
            qs = urllib.parse.parse_qs(parsed.query)
            sub_url = qs.get("url", [None])[0]
            src_lang = qs.get("src", ["auto"])[0]
            if not sub_url:
                self.send_error(400, "Missing sub_url")
                return

            try:
                req = urllib.request.Request(sub_url, headers=STREAM_HEADERS)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    final_sub_url = resp.geturl()
                    content = resp.read().decode("utf-8", errors="ignore")

                host_hdr = self.headers.get("Host", "192.168.0.5:8888")

                out_lines = []
                for line in content.splitlines():
                    line_s = line.strip()
                    if line_s and not line_s.startswith("#"):
                        full_vtt = urllib.parse.urljoin(final_sub_url, line_s)
                        rewritten_vtt = f"http://{host_hdr}/sub_proxy/segment.vtt?url={urllib.parse.quote(full_vtt)}&src={src_lang}"
                        out_lines.append(rewritten_vtt)
                    else:
                        out_lines.append(line)

                body = "\n".join(out_lines).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.apple.mpegurl")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if not head_only:
                    self.wfile.write(body)
                return
            except Exception as e:
                try:
                    self.send_error(502, f"Failed to proxy sub playlist: {e}")
                except:
                    pass
                return

        elif path == "/sub_proxy/segment.vtt":
            qs = urllib.parse.parse_qs(parsed.query)
            vtt_url = qs.get("url", [None])[0]
            src_lang = qs.get("src", ["auto"])[0]
            if not vtt_url:
                self.send_error(400, "Missing vtt_url")
                return

            if vtt_url in SUB_CACHE:
                translated_vtt = SUB_CACHE[vtt_url]
            else:
                try:
                    req = urllib.request.Request(vtt_url, headers=STREAM_HEADERS)
                    with urllib.request.urlopen(req, timeout=5) as resp:
                        raw_vtt = resp.read().decode("utf-8", errors="ignore")
                    translated_vtt = translate_vtt_content(raw_vtt, src=src_lang, tgt="ro")
                    if len(SUB_CACHE) >= MAX_SUB_CACHE_SIZE:
                        SUB_CACHE.pop(next(iter(SUB_CACHE)))
                    SUB_CACHE[vtt_url] = translated_vtt
                except Exception:
                    translated_vtt = "WEBVTT\n\n"

            body = translated_vtt.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/vtt; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if not head_only:
                try:
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass
            return

        # --- LIVE HLS STREAM PROXY (/live/<ch_id>.m3u8) FOR TIVIMATE ---
        # --- AUTO FALLBACK: primary direct source, else cool-tv relay ---
        if path.startswith("/auto/") and path.endswith(".m3u8"):
            fb_id = path[len("/auto/"):-len(".m3u8")]
            fb = FALLBACK_CHANNELS.get(fb_id)
            if not fb:
                self.send_error(404, "Unknown channel")
                return
            if primary_alive(fb["primary"]):
                target = fb["primary"]
            else:
                host_hdr = self.headers.get("Host", "192.168.0.5:8888")
                target = f"http://{host_hdr}/live/{fb['backup']}.m3u8"
                print(f"[FALLBACK] {fb_id}: primary down, using backup")
            self.send_response(302)
            self.send_header("Location", target)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            return

        if path.startswith("/live/") and path.endswith(".m3u8"):
            ch_id = path[len("/live/"):-len(".m3u8")]

            # Check for direct redirect (e.g. rebranded filmbox channels)
            info = COOL_CHANNELS.get(ch_id)
            if info and "redirect" in info:
                self.send_response(302)
                self.send_header("Location", info["redirect"])
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                return

            upstream_url = resolve_upstream(ch_id)
            if not upstream_url:
                self.send_error(502, f"Channel {ch_id} offline or not found")
                return

            base_upstream = upstream_url.rsplit("/", 1)[0] + "/"
            try:
                req = urllib.request.Request(upstream_url, headers=STREAM_HEADERS)
                with urllib.request.urlopen(req, timeout=5) as resp:
                    content = resp.read().decode('utf-8', errors='ignore')

                # If it's a master playlist pointing to a sub-playlist (.htm)
                media_m3u8_url = upstream_url
                for line in content.splitlines():
                    line_s = line.strip()
                    if line_s and not line_s.startswith("#"):
                        if line_s.endswith(".htm") or line_s.endswith(".m3u8"):
                            media_m3u8_url = urllib.parse.urljoin(base_upstream, line_s)
                            break

                # Fetch media playlist
                if media_m3u8_url != upstream_url:
                    base_media = media_m3u8_url.rsplit("/", 1)[0] + "/"
                    req_media = urllib.request.Request(media_m3u8_url, headers=STREAM_HEADERS)
                    with urllib.request.urlopen(req_media, timeout=5) as resp_m:
                        content = resp_m.read().decode('utf-8', errors='ignore')
                else:
                    base_media = base_upstream

                # Rewrite segment URLs
                host_hdr = self.headers.get("Host", "192.168.0.5:8888")
                rewritten_lines = []
                for line in content.splitlines():
                    line_s = line.strip()
                    if line_s and not line_s.startswith("#"):
                        full_chunk = urllib.parse.urljoin(base_media, line_s)
                        encoded_chunk = urllib.parse.quote(full_chunk)
                        rewritten_lines.append(f"http://{host_hdr}/chunk?url={encoded_chunk}")
                    else:
                        rewritten_lines.append(line)

                output_m3u8 = "\n".join(rewritten_lines).encode('utf-8')
                self.send_response(200)
                self.send_header("Content-Type", "application/vnd.apple.mpegurl")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(output_m3u8)))
                self.end_headers()
                if not head_only:
                    try:
                        self.wfile.write(output_m3u8)
                    except (BrokenPipeError, ConnectionResetError):
                        pass
                return
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception as e:
                print(f"[ERROR] Proxying playlist {ch_id}: {e}")
                try:
                    self.send_error(502, f"Failed to proxy stream for {ch_id}: {e}")
                except Exception:
                    pass
                return

        # --- CHUNK PROXY ---
        elif path == "/chunk":
            qs = urllib.parse.parse_qs(parsed.query)
            chunk_url = qs.get("url", [None])[0]
            if not chunk_url:
                self.send_error(400, "Missing chunk url")
                return

            try:
                req = urllib.request.Request(chunk_url, headers=STREAM_HEADERS)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    chunk_bytes = resp.read()

                self.send_response(200)
                self.send_header("Content-Type", "video/mp2t")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Content-Length", str(len(chunk_bytes)))
                self.end_headers()
                if not head_only:
                    self.wfile.write(chunk_bytes)
                return
            except (BrokenPipeError, ConnectionResetError):
                pass
            except Exception as e:
                try:
                    self.send_error(500, f"Error fetching chunk: {e}")
                except Exception:
                    pass
                return

        # --- CINEMAGIA LOGO CACHE ---
        elif path.startswith("/cinemagia/"):
            img_name = os.path.basename(path)
            local_path = os.path.join(os.path.dirname(__file__), "cinemagia", img_name)
            if not os.path.exists(local_path):
                upstream_img = f"https://static.cinemagia.ro/img/tv_station/{img_name}"
                try:
                    req = urllib.request.Request(upstream_img, headers=HEADERS)
                    with urllib.request.urlopen(req, timeout=5) as resp:
                        data = resp.read()
                    with open(local_path, "wb") as f_out:
                        f_out.write(data)
                except Exception:
                    pass
            super().do_GET()
            return

        # Fallback to standard static file server (/romania.m3u, /epg.xml.gz, /logos/...)
        super().do_GET()


def main():
    port = 8888
    server_address = ('0.0.0.0', port)
    httpd = ThreadingHTTPServer(server_address, IPTVProxyHandler)
    print(f"Clean IPTV Server running on port {port}...")
    httpd.serve_forever()


if __name__ == '__main__':
    main()
