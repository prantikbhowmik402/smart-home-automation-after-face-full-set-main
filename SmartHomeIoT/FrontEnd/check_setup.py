"""
check_setup.py — Smart Home Project — Full Diagnostic Tool
Run from your project folder:  python check_setup.py

Checks:
  1. Python version
  2. Folder structure (templates/, static/)
  3. .env file & all required keys
  4. All pip packages (core + optional)
  5. API keys live test (Groq, OpenWeather, Gemini)
  6. All engine imports (ai_brain, memory, energy, face, voice, music, gesture)
  7. JavaScript / HTML wiring bugs (TTS, switchRoom, push notifications)
  8. Security issues (exposed keys, weak passwords)
  9. State / memory / energy JSON files
 10. Flask route coverage
 11. Final score + prioritized fix list
"""

import os, sys, json, re, importlib
from pathlib import Path

# ── Colors ────────────────────────────────────────────
class C:
    GREEN  = "\033[92m"
    RED    = "\033[91m"
    YELLOW = "\033[93m"
    CYAN   = "\033[96m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RESET  = "\033[0m"

def ok(msg):    print(f"  {C.GREEN}✅ {msg}{C.RESET}")
def fail(msg):  print(f"  {C.RED}❌ {msg}{C.RESET}")
def warn(msg):  print(f"  {C.YELLOW}⚠️  {msg}{C.RESET}")
def info(msg):  print(f"  {C.CYAN}ℹ️  {msg}{C.RESET}")
def head(msg):  print(f"\n{C.BOLD}{C.CYAN}{'─'*55}\n  {msg}\n{'─'*55}{C.RESET}")

ISSUES   = []   # (severity, message, fix)
SCORE    = {"pass": 0, "warn": 0, "fail": 0}

def record(level, short, fix=""):
    ISSUES.append((level, short, fix))
    SCORE[level] += 1

BASE = Path(__file__).parent

# ══════════════════════════════════════════════════════
# 1. PYTHON VERSION
# ══════════════════════════════════════════════════════
head("1. Python Version")
ver = sys.version_info
print(f"  Python {sys.version.split()[0]}")
if ver >= (3, 9):
    ok(f"Python {ver.major}.{ver.minor} — Compatible ✓")
    record("pass", "Python version OK")
elif ver >= (3, 7):
    warn(f"Python {ver.major}.{ver.minor} — Works but 3.10+ recommended")
    record("warn", "Python version old", "Upgrade to Python 3.10+")
else:
    fail(f"Python {ver.major}.{ver.minor} — Too old! Minimum 3.7 required")
    record("fail", "Python version too old", "Install Python 3.10+")

# ══════════════════════════════════════════════════════
# 2. FOLDER STRUCTURE
# ══════════════════════════════════════════════════════
head("2. Folder Structure")

# Check .env vs _env
env_file = BASE / ".env"
env_alt  = BASE / "_env"
if env_file.exists():
    ok(".env file found")
    record("pass", ".env exists")
elif env_alt.exists():
    fail("_env found but Flask needs .env — rename it!")
    record("fail", "_env should be .env", "Run:  rename _env .env  (Windows) or  mv _env .env  (Linux/Mac)")
else:
    fail(".env file missing entirely")
    record("fail", ".env file missing", "Create .env with your API keys (see .env.example)")

# Templates folder
tmpl_dir = BASE / "templates"
if tmpl_dir.is_dir():
    ok("templates/ folder exists")
    record("pass", "templates/ folder OK")
else:
    fail("templates/ folder missing — Flask render_template() will crash!")
    record("fail", "templates/ folder missing", "mkdir templates")

for tmpl in ["index.html", "login.html"]:
    p = tmpl_dir / tmpl
    if p.exists():
        ok(f"templates/{tmpl}")
        record("pass", f"templates/{tmpl} exists")
    else:
        # Check if it's in root instead
        root_p = BASE / tmpl
        if root_p.exists():
            fail(f"templates/{tmpl} MISSING — but found in root. Flask won't find it!")
            record("fail", f"templates/{tmpl} missing",
                   f"Move it:  mkdir templates && mv {tmpl} templates/{tmpl}")
        else:
            fail(f"templates/{tmpl} does not exist anywhere!")
            record("fail", f"templates/{tmpl} missing", f"Create templates/{tmpl}")

# Static folder
static_dir = BASE / "static"
if static_dir.is_dir():
    ok("static/ folder exists")
    record("pass", "static/ folder OK")
else:
    fail("static/ folder missing — CSS/JS/icons won't load!")
    record("fail", "static/ folder missing", "mkdir static")

for static_f in ["style.css", "script.js", "manifest.json", "service-worker.js"]:
    p = static_dir / static_f
    if p.exists():
        ok(f"static/{static_f}")
        record("pass", f"static/{static_f} exists")
    else:
        root_p = BASE / static_f
        if root_p.exists():
            fail(f"static/{static_f} MISSING — found in root, Flask won't serve it!")
            record("fail", f"static/{static_f} in wrong place",
                   f"Move:  mv {static_f} static/{static_f}")
        else:
            fail(f"static/{static_f} missing entirely!")
            record("fail", f"static/{static_f} missing")

# Optional: PWA icons
for icon in ["icon-192.png", "icon-512.png"]:
    p = static_dir / icon
    if p.exists():
        ok(f"static/{icon} (PWA icon)")
    else:
        warn(f"static/{icon} missing — PWA install won't show icon (not critical)")
        record("warn", f"PWA icon {icon} missing", f"Add a PNG icon as static/{icon}")

# ══════════════════════════════════════════════════════
# 3. .env KEYS
# ══════════════════════════════════════════════════════
head("3. .env Keys & Values")

env_keys = {}
env_path = env_file if env_file.exists() else (env_alt if env_alt.exists() else None)

if env_path:
    try:
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env_keys[k.strip()] = v.strip()
    except Exception as e:
        fail(f"Could not read env file: {e}")

    # Load via dotenv
    try:
        from dotenv import load_dotenv
        load_dotenv(env_path)
    except:
        pass

required_keys = {
    "GROQ_API_KEY":         ("AI chat (Kitty)", "gsk_"),
    "OPENWEATHER_API_KEY":  ("Weather + Sun data", None),
    "SECRET_KEY":           ("Flask session security", None),
    "DOOR_PASSWORD":        ("Smart door lock", None),
}
optional_keys = {
    "GEMINI_API_KEY": "Gemini fallback AI",
}

for key, (purpose, prefix) in required_keys.items():
    val = env_keys.get(key, "")
    if not val:
        fail(f"{key} = EMPTY — {purpose} will NOT work!")
        record("fail", f"{key} missing in .env", f"Add {key}=your_value to .env")
    elif val in ("your_key_here", "your_gemini_api_key_here", "your_openweathermap_key_here"):
        fail(f"{key} = placeholder value — replace with real key!")
        record("fail", f"{key} is placeholder", f"Get real key and set {key}=... in .env")
    elif key == "SECRET_KEY" and len(val) < 16:
        warn(f"{key} = too short ({len(val)} chars) — use 32+ random chars for security")
        record("warn", "SECRET_KEY too short", "Set SECRET_KEY to a long random string: python -c \"import secrets; print(secrets.token_hex(32))\"")
    elif key == "DOOR_PASSWORD" and val in ("1234", "0000", "password", "1111", "123456"):
        warn(f"{key} = '{val}' — WEAK PASSWORD! Anyone on your network can unlock the door!")
        record("warn", "DOOR_PASSWORD is trivially weak", f"Change DOOR_PASSWORD in .env to something strong")
    elif key == "SECRET_KEY" and val == env_keys.get("OPENWEATHER_API_KEY", ""):
        warn("SECRET_KEY is same as OPENWEATHER_API_KEY — use a unique random value!")
        record("warn", "SECRET_KEY reuses another key", "Generate a unique SECRET_KEY")
    else:
        masked = val[:8] + "..." if len(val) > 8 else val
        ok(f"{key} = {masked}  ({purpose})")
        record("pass", f"{key} set")
        if prefix and not val.startswith(prefix):
            warn(f"{key} doesn't start with '{prefix}' — may be wrong format")

for key, purpose in optional_keys.items():
    val = env_keys.get(key, "")
    if val and val not in ("your_key_here", "your_gemini_api_key_here"):
        ok(f"{key} = {val[:8]}...  ({purpose} — backup AI)")
    else:
        info(f"{key} not set — Gemini fallback disabled (Groq is primary, OK)")

# Security warning if keys are in a file that could be committed
gitignore = BASE / ".gitignore"
if gitignore.exists():
    content = gitignore.read_text()
    if ".env" in content:
        ok(".gitignore protects .env")
    else:
        warn(".gitignore exists but doesn't include .env — API keys may get committed to git!")
        record("warn", ".gitignore missing .env entry", "Add '.env' to .gitignore")
else:
    warn(".gitignore missing — your API keys could be committed to git!")
    record("warn", "No .gitignore", "Create .gitignore with '.env' and '*.json' entries")

# ══════════════════════════════════════════════════════
# 4. PIP PACKAGES
# ══════════════════════════════════════════════════════
head("4. Python Packages")

core_packages = {
    "flask":         ("flask",                "Core web framework",         True),
    "flask_socketio":("flask-socketio",       "Real-time WebSocket",        True),
    "flask_cors":    ("flask-cors",           "Cross-origin requests",      True),
    "bcrypt":        ("bcrypt",               "Password hashing (login)",   True),
    "requests":      ("requests",             "HTTP calls (AI, Weather)",   True),
    "dotenv":        ("python-dotenv",        "Load .env file",             True),
}

optional_packages = {
    "cv2":       ("opencv-contrib-python", "Face recognition + Gesture",  False),
    "mediapipe": ("mediapipe",             "Hand gesture detection",       False),
    "yt_dlp":    ("yt-dlp",               "YouTube music streaming",      False),
    "vosk":      ("vosk",                 "Offline voice commands",       False),
    "pyaudio":   ("pyaudio",              "Microphone input for voice",   False),
    "pyngrok":   ("pyngrok",              "Public URL tunnel (optional)", False),
    "numpy":     ("numpy",                "Required by face engine",      False),
}

missing_core = []
missing_optional = []

print("  Core (required):")
for imp, (pip_name, purpose, required) in core_packages.items():
    try:
        importlib.import_module(imp)
        ok(f"{pip_name:25s} — {purpose}")
        record("pass", f"{pip_name} installed")
    except ImportError:
        fail(f"{pip_name:25s} — {purpose}  ← INSTALL KARO")
        missing_core.append(pip_name)
        record("fail", f"{pip_name} not installed", f"pip install {pip_name}")

print("\n  Optional (features):")
for imp, (pip_name, purpose, required) in optional_packages.items():
    try:
        importlib.import_module(imp)
        ok(f"{pip_name:25s} — {purpose}")
    except ImportError:
        warn(f"{pip_name:25s} — {purpose}  (feature disabled)")
        missing_optional.append(pip_name)

if missing_core:
    print(f"\n  {C.RED}{C.BOLD}  INSTALL CORE PACKAGES:{C.RESET}")
    print(f"  {C.YELLOW}  pip install {' '.join(missing_core)}{C.RESET}")
if missing_optional:
    print(f"\n  {C.DIM}  Optional (install if you want those features):{C.RESET}")
    print(f"  {C.DIM}  pip install {' '.join(missing_optional)}{C.RESET}")

# ══════════════════════════════════════════════════════
# 5. ENGINE IMPORTS
# ══════════════════════════════════════════════════════
head("5. Engine Module Imports")

engines = {
    "ai_brain":     ("AI chat + automation + weather",     True),
    "memory_engine":("Persistent conversation memory",     True),
    "energy_engine":("Energy usage analytics",             True),
    "face_engine":  ("Face recognition (needs opencv)",    False),
    "music_engine": ("YouTube music streaming",            False),
    "voice_engine": ("Offline voice commands (needs vosk)",False),
}

for mod, (purpose, required) in engines.items():
    try:
        spec = importlib.util.find_spec(mod)
        if spec is None:
            raise ImportError(f"{mod}.py not found")
        importlib.import_module(mod)
        ok(f"{mod:20s} — {purpose}")
        record("pass", f"{mod} imports OK")
    except ImportError as e:
        short_err = str(e).split("(")[0].strip()
        if required:
            fail(f"{mod:20s} — {purpose}")
            fail(f"  Error: {short_err}")
            record("fail", f"{mod} import failed", f"Fix import error: {short_err}")
        else:
            warn(f"{mod:20s} — {purpose}  (disabled: {short_err})")
    except Exception as e:
        warn(f"{mod:20s} — import warning: {str(e)[:60]}")

# ══════════════════════════════════════════════════════
# 6. LIVE API TESTS
# ══════════════════════════════════════════════════════
head("6. Live API Tests")

try:
    import requests as req

    # Groq API Test
    groq_key = os.getenv("GROQ_API_KEY", "")
    if groq_key and groq_key.startswith("gsk_"):
        print("  Testing Groq API (Kitty AI)...")
        try:
            r = req.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={"model": "llama-3.3-70b-versatile", "messages": [{"role":"user","content":"Say: OK"}], "max_tokens": 5},
                timeout=10
            )
            if r.status_code == 200:
                ok(f"Groq API — WORKING ✓  (model: llama-3.3-70b-versatile)")
                record("pass", "Groq API live")
            elif r.status_code == 401:
                fail("Groq API — Invalid API key!")
                record("fail", "Groq API key invalid", "Get new key from console.groq.com")
            elif r.status_code == 429:
                warn("Groq API — Rate limited (key is valid, just wait)")
                record("warn", "Groq API rate limited")
            else:
                warn(f"Groq API — Status {r.status_code}: {r.text[:100]}")
                record("warn", f"Groq API returned {r.status_code}")
        except req.exceptions.Timeout:
            warn("Groq API — Timeout (no internet or Groq is slow)")
            record("warn", "Groq API timeout")
        except Exception as e:
            warn(f"Groq API test failed: {e}")
    else:
        warn("Groq API — Skipped (GROQ_API_KEY not set or wrong format)")
        record("warn", "Groq API not tested")

    # OpenWeather Test
    weather_key = os.getenv("OPENWEATHER_API_KEY", "")
    if weather_key:
        print("  Testing OpenWeatherMap API...")
        try:
            r = req.get(
                f"https://api.openweathermap.org/data/2.5/weather?lat=30.1&lon=77.3&appid={weather_key}&units=metric",
                timeout=8
            )
            if r.status_code == 200:
                d = r.json()
                ok(f"OpenWeather — WORKING ✓  ({d['name']}: {d['main']['temp']}°C, {d['weather'][0]['description']})")
                record("pass", "OpenWeather API live")
            elif r.status_code == 401:
                fail("OpenWeather — Invalid API key!")
                record("fail", "OpenWeather key invalid", "Get key from openweathermap.org → API keys")
            elif r.status_code == 429:
                warn("OpenWeather — Rate limited (free tier: 60 calls/min)")
                record("warn", "OpenWeather rate limited")
            else:
                warn(f"OpenWeather — Status {r.status_code}")
                record("warn", f"OpenWeather returned {r.status_code}")
        except req.exceptions.Timeout:
            warn("OpenWeather — Timeout (check internet)")
            record("warn", "OpenWeather API timeout")
        except Exception as e:
            warn(f"OpenWeather test failed: {e}")
    else:
        warn("OpenWeather — Skipped (key not set)")
        record("warn", "OpenWeather not tested")

    # Gemini (optional)
    gemini_key = os.getenv("GEMINI_API_KEY", "")
    if gemini_key and gemini_key not in ("your_gemini_api_key_here", ""):
        print("  Testing Gemini API (fallback)...")
        try:
            r = req.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={gemini_key}",
                json={"contents": [{"parts": [{"text": "Say: OK"}]}]},
                timeout=10
            )
            if r.status_code == 200:
                ok("Gemini API — WORKING ✓  (fallback AI ready)")
                record("pass", "Gemini API live")
            else:
                warn(f"Gemini API — Status {r.status_code}")
        except Exception as e:
            warn(f"Gemini test failed: {e}")
    else:
        info("Gemini — Not set (Groq is primary, Gemini fallback disabled — OK)")

except ImportError:
    warn("requests not installed — skipping live API tests")

# ══════════════════════════════════════════════════════
# 7. JSON DATA FILES
# ══════════════════════════════════════════════════════
head("7. Data Files (state, memory, energy)")

data_files = {
    "state.json":        ("Device states per room",         ["living", "bedroom", "kitchen", "balcony"]),
    "kitty_memory.json": ("Persistent AI conversation memory", None),
    "energy_log.json":   ("Energy usage log",               ["events", "daily_summary"]),
    "users.json":        ("Registered user accounts",       None),
}

for fname, (purpose, required_keys_in_file) in data_files.items():
    p = BASE / fname
    if p.exists():
        try:
            with open(p) as f:
                data = json.load(f)
            size = p.stat().st_size
            if required_keys_in_file:
                missing_k = [k for k in required_keys_in_file if k not in data]
                if missing_k:
                    warn(f"{fname} — Missing keys: {missing_k}")
                    record("warn", f"{fname} missing keys: {missing_k}", f"Delete {fname} and let app recreate it")
                else:
                    ok(f"{fname} ({size} bytes) — {purpose}")
                    record("pass", f"{fname} valid")
            else:
                ok(f"{fname} ({size} bytes) — {purpose}")
                record("pass", f"{fname} valid")
        except json.JSONDecodeError as e:
            fail(f"{fname} — CORRUPTED JSON: {e}")
            record("fail", f"{fname} is corrupt JSON", f"Delete {fname} and restart app to regenerate")
        except Exception as e:
            warn(f"{fname} — Read error: {e}")
    else:
        info(f"{fname} — Not found (will be created on first run)")

# Check energy log for stale/excessive events
energy_p = BASE / "energy_log.json"
if energy_p.exists():
    try:
        with open(energy_p) as f:
            elog = json.load(f)
        n_events = len(elog.get("events", []))
        if n_events > 450:
            warn(f"energy_log.json has {n_events} events — nearing 500 limit (auto-trimmed)")
        else:
            ok(f"energy_log.json — {n_events} events stored")
    except:
        pass

# ══════════════════════════════════════════════════════
# 8. JAVASCRIPT / HTML WIRING BUGS
# ══════════════════════════════════════════════════════
head("8. Frontend Wiring Checks (HTML + JS)")

index_path  = BASE / "templates" / "index.html"
script_path = BASE / "static" / "script.js"

# Fallback: check root if templates/ doesn't exist yet
if not index_path.exists():
    index_path = BASE / "index.html"
if not script_path.exists():
    script_path = BASE / "script.js"

html_ok = index_path.exists()
js_ok   = script_path.exists()

if not html_ok:
    fail("index.html not found — cannot check frontend wiring")
    record("fail", "index.html missing for wiring check")
if not js_ok:
    fail("script.js not found — cannot check frontend wiring")
    record("fail", "script.js missing for wiring check")

if html_ok and js_ok:
    html = index_path.read_text(encoding="utf-8", errors="ignore")
    js   = script_path.read_text(encoding="utf-8", errors="ignore")

    # Bug 1: push_notification socket listener
    if 'socket.on("push_notification"' in html or "socket.on('push_notification'" in html:
        ok("push_notification socket listener present")
        record("pass", "push_notification socket connected")
    else:
        fail("push_notification socket.on() missing from index.html!")
        fail("  → Notifications are sent by server but NEVER shown to user")
        record("fail", "push_notification socket listener missing",
               'Add to index.html socket block:\n  socket.on("push_notification", function(d) { showPushNotification(d.title, d.body, d.tag); });')

    # Bug 2: appendJarvisMsg double definition + TTS patch
    html_jarvis_count = html.count("function appendJarvisMsg")
    js_jarvis_count   = js.count("function appendJarvisMsg")
    if html_jarvis_count >= 1 and js_jarvis_count >= 1:
        # Check loading order
        script_js_pos      = html.find("script.js")
        inline_jarvis_pos  = html.find("function appendJarvisMsg")
        if script_js_pos < inline_jarvis_pos:
            fail("appendJarvisMsg defined in BOTH index.html AND script.js — TTS (Kitty voice) is broken!")
            fail("  → script.js loads first, captures appendJarvisMsg=undefined, then overrides it → TypeError crash")
            record("fail", "appendJarvisMsg TTS patch broken",
                   "Remove the patch from script.js. In index.html's appendJarvisMsg, add: if(role==='kitty') KittyTTS.speak(text);")
    elif js_jarvis_count >= 1 and html_jarvis_count == 0:
        ok("appendJarvisMsg defined only in script.js (OK)")
    elif html_jarvis_count >= 1 and js_jarvis_count == 0:
        ok("appendJarvisMsg defined only in index.html (OK, but TTS needs to be called there)")

    # Bug 3: switchRoom double definition
    html_switch_count = html.count("function switchRoom")
    js_switch_count   = js.count("function switchRoom")
    orig_patch        = "_origSwitchRoom" in js
    if html_switch_count >= 1 and js_switch_count >= 1:
        if orig_patch:
            fail("switchRoom defined in BOTH files with patch pattern — infinite loop / null crash risk!")
            fail("  → script.js captures _origSwitchRoom=null (loads before inline HTML), then calls null() → crash")
            record("fail", "switchRoom double-defined with broken patch",
                   "Remove the switchRoom function and _origSwitchRoom patch from script.js. Keep only the one in index.html.")
        else:
            warn("switchRoom defined in both files — last definition wins, may cause confusion")
            record("warn", "switchRoom defined twice")
    else:
        ok("switchRoom defined in exactly one place")

    # Bug 4: functions called in HTML but defined only in script.js
    html_buttons = {
        "refreshEnergy":       "Energy dashboard refresh",
        "loadMemoryStats":     "Memory stats button",
        "clearKittyMemory":    "Clear memory button",
        "teachKitty":          "Teach Kitty button",
        "enableNotifications": "Enable notifications button",
        "sendTestNotification":"Test notification button",
        "showPushNotification":"Push notification display",
    }
    all_funcs = html + js
    for fn, purpose in html_buttons.items():
        in_html_call = fn in html
        in_js_def    = f"function {fn}" in js
        in_html_def  = f"function {fn}" in html
        defined = in_js_def or in_html_def
        if in_html_call and not defined:
            fail(f"{fn}() called in HTML but not defined anywhere — '{purpose}' button broken!")
            record("fail", f"{fn} missing definition")
        elif in_html_call and defined:
            ok(f"{fn}() — defined ✓")

    # Bug 5: Socket events — verify all server events have listeners
    server_emits = {
        "state_update":   "Device state sync",
        "log_update":     "Activity log sync",
        "face_task":      "Face recognition progress",
        "face_recognized":"Face recognition result",
        "music_update":   "Music player sync",
        "voice_status":   "Voice on/off status",
        "voice_command":  "Voice command result",
        "ai_automation":  "AI auto-control result",
        "ai_status":      "AI running status",
        "kitty_play_music":"Kitty-triggered music",
        "push_notification":"Push alerts",
        "jarvis_reply":   "Kitty chat reply",
    }
    print("\n  Socket.IO event coverage:")
    for event, purpose in server_emits.items():
        has_listener = f'socket.on("{event}"' in html or f"socket.on('{event}'" in html
        if has_listener:
            ok(f"socket.on('{event}') — {purpose}")
        else:
            # jarvis_reply is sent but duplicated by the fetch response — warn not fail
            level = "warn" if event == "jarvis_reply" else "fail"
            if level == "fail":
                fail(f"socket.on('{event}') MISSING — {purpose} won't work!")
                record("fail", f"Missing socket listener: {event}",
                       f'Add to index.html: socket.on("{event}", function(data) {{ ... }});')
            else:
                warn(f"socket.on('{event}') not found — {purpose} (handled by fetch response, OK)")

# ══════════════════════════════════════════════════════
# 9. FLASK ROUTES SANITY CHECK
# ══════════════════════════════════════════════════════
head("9. Flask Route Sanity Check")

app_path = BASE / "app.py"
if app_path.exists():
    app_code = app_path.read_text(encoding="utf-8", errors="ignore")

    critical_routes = [
        ("/",               "Main dashboard"),
        ("/loginpage",      "Login page"),
        ("/login",          "Auth login POST"),
        ("/signup",         "Auth signup POST"),
        ("/logout",         "Logout"),
        ("/get_state",      "Get all device states"),
        ("/toggle_light",   "Light toggle"),
        ("/set_fan_speed",  "Fan control"),
        ("/toggle_ac",      "AC control"),
        ("/toggle_curtain", "Curtain control"),
        ("/set_dimmer",     "Dimmer control"),
        ("/ai/chat",        "Kitty AI chat"),
        ("/ai/set_location","GPS location"),
        ("/ai/start_auto",  "AI automation start"),
        ("/ai/stop_auto",   "AI automation stop"),
        ("/ai/auto_run",    "Manual AI run"),
        ("/energy/today",   "Energy today"),
        ("/energy/weekly",  "Energy weekly"),
        ("/memory/stats",   "Memory stats"),
        ("/memory/clear_chat","Clear memory"),
        ("/voice/whisper",  "Groq Whisper STT"),
        ("/push/subscribe", "Push notification subscribe"),
        ("/face/recognize", "Face recognition"),
        ("/face/register",  "Face registration"),
        ("/music/play",     "Music play"),
        ("/set_schedule",   "Device scheduling"),
    ]

    for route, purpose in critical_routes:
        pattern = route.replace("/", "\\/").replace(".", "\\.")
        if f'"{route}"' in app_code or f"'{route}'" in app_code:
            ok(f"  {route:30s} — {purpose}")
            record("pass", f"Route {route} defined")
        else:
            fail(f"  {route:30s} — {purpose} — ROUTE MISSING!")
            record("fail", f"Route {route} missing from app.py")

    # Check for the dual history bug
    if "ai_chat_history" in app_code and "get_recent_history" in app_code:
        warn("Dual chat history detected: ai_chat_history (in-memory) + kitty_memory.json")
        warn("  → These can diverge after server restart causing duplicate or lost messages")
        record("warn", "Dual chat history pattern",
               "Remove ai_chat_history list from app.py and use only memory_engine functions")
    elif "get_recent_history" in app_code and "ai_chat_history" not in app_code:
        ok("Chat history: single source (memory_engine only) ✓")

    # Check Flask template folder config
    if 'template_folder="templates"' in app_code or "template_folder='templates'" in app_code:
        ok("Flask template_folder = 'templates' ✓")
    else:
        warn("Flask template_folder not explicitly set (using default ./templates/)")

    if 'static_folder="static"' in app_code or "static_folder='static'" in app_code:
        ok("Flask static_folder = 'static' ✓")
    else:
        warn("Flask static_folder not explicitly set")

else:
    fail("app.py not found!")
    record("fail", "app.py missing")

# ══════════════════════════════════════════════════════
# 10. SECURITY AUDIT
# ══════════════════════════════════════════════════════
head("10. Security Audit")

if env_path and env_path.exists():
    # Check if .env would be accidentally committed
    gitignore_p = BASE / ".gitignore"
    if not gitignore_p.exists():
        fail("No .gitignore — API keys in .env may be committed to git!")
        record("fail", "No .gitignore", "Create .gitignore and add .env, *.json, __pycache__/")
    else:
        gi_content = gitignore_p.read_text()
        if ".env" not in gi_content:
            fail(".gitignore doesn't include .env — API keys will be committed!")
            record("fail", ".env not in .gitignore", "Add '.env' to .gitignore")
        else:
            ok(".env protected by .gitignore")

    door_pw = env_keys.get("DOOR_PASSWORD", "")
    if door_pw in ("1234", "0000", "1111", "123456", "password", "admin", "12345"):
        fail(f"DOOR_PASSWORD='{door_pw}' is dangerously weak! Change it immediately!")
        record("fail", "Weak DOOR_PASSWORD", "Set a strong password like 'Smrt@H0m3#9271'")
    elif len(door_pw) < 6:
        warn(f"DOOR_PASSWORD is only {len(door_pw)} chars — use 8+ chars")
        record("warn", "DOOR_PASSWORD too short")
    elif door_pw:
        ok(f"DOOR_PASSWORD is set (length {len(door_pw)})")

    # Check if SECRET_KEY reuses another key
    sk = env_keys.get("SECRET_KEY", "")
    wk = env_keys.get("OPENWEATHER_API_KEY", "")
    if sk and wk and sk == wk:
        fail("SECRET_KEY is same value as OPENWEATHER_API_KEY — generate a unique one!")
        record("fail", "SECRET_KEY reuses another key",
               "python -c \"import secrets; print(secrets.token_hex(32))\"  → use output as SECRET_KEY")
    elif sk:
        ok("SECRET_KEY is unique")

    # Check users.json for plaintext passwords
    users_p = BASE / "users.json"
    if users_p.exists():
        try:
            users = json.loads(users_p.read_text())
            plaintext = []
            for email, data in users.items():
                pw = data.get("password", "")
                if pw and not pw.startswith("$2b$"):
                    plaintext.append(email)
            if plaintext:
                fail(f"PLAINTEXT PASSWORDS in users.json for: {plaintext}")
                record("fail", "Plaintext passwords in users.json", "Re-register users — passwords should be bcrypt hashed ($2b$...)")
            else:
                ok("All passwords are bcrypt hashed ✓")
        except:
            warn("Could not verify users.json password hashing")

# ══════════════════════════════════════════════════════
# 11. FEATURE CONNECTIVITY MATRIX
# ══════════════════════════════════════════════════════
head("11. Feature Connectivity Check")

features = {
    "Kitty AI Chat":        ["ai_brain.py", ".env(GROQ_API_KEY)", "templates/index.html", "static/script.js"],
    "AI Auto Control":      ["ai_brain.py", ".env(GROQ_API_KEY)", ".env(OPENWEATHER_API_KEY)"],
    "Energy Dashboard":     ["energy_engine.py", "energy_log.json"],
    "Persistent Memory":    ["memory_engine.py", "kitty_memory.json"],
    "Push Notifications":   ["SOCKET:push_notification", "templates/index.html"],
    "Face Recognition":     ["face_engine.py", "opencv-contrib-python", "face_data/"],
    "Gesture Control":      ["EITHER:face_engine.py|gesture_control.py", "opencv-contrib-python", "mediapipe"],
    "Music Player":         ["music_engine.py", "yt-dlp"],
    "Voice Whisper (STT)":  [".env(GROQ_API_KEY)", "templates/index.html"],
    "Offline Voice":        ["voice_engine.py", "vosk", "vosk-model/"],
    "Weather Display":      [".env(OPENWEATHER_API_KEY)", "BROWSER:geolocation"],
    "Schedule Control":     ["app.py", "CODECHECK:schedule_checker"],
    "Login / Auth":         ["bcrypt", "templates/login.html", "users.json"],
}

for feature, deps in features.items():
    issues_found = []
    for dep in deps:
        # ── Special check types ────────────────────────────
        if dep.startswith("SOCKET:"):
            # Check for socket.on("event") in index.html
            event = dep[7:]
            idx_path = BASE / "templates" / "index.html"
            if not idx_path.exists(): idx_path = BASE / "index.html"
            if idx_path.exists():
                content = idx_path.read_text(encoding="utf-8", errors="ignore")
                if f'socket.on("{event}"' not in content and f"socket.on('{event}'" not in content:
                    issues_found.append(f"socket.on('{event}') missing from index.html")
            else:
                issues_found.append("index.html not found")

        elif dep.startswith("EITHER:"):
            # Check if ANY of the files exist (OR logic)
            files = dep[7:].split("|")
            if not any((BASE / f).exists() for f in files):
                issues_found.append(f"None of {', '.join(files)} found")

        elif dep.startswith("BROWSER:"):
            # Browser feature — cannot check server-side, skip silently
            pass  # GPS/geolocation is always available in browser

        elif dep.startswith("CODECHECK:"):
            # Check for a specific function/pattern in app.py
            pattern = dep[10:]
            app_p = BASE / "app.py"
            if app_p.exists():
                if pattern not in app_p.read_text(encoding="utf-8", errors="ignore"):
                    issues_found.append(f"'{pattern}' not found in app.py")
            else:
                issues_found.append("app.py missing")

        # ── Standard check types ───────────────────────────
        elif dep.endswith(".py"):
            if not (BASE / dep).exists():
                issues_found.append(f"{dep} missing")
        elif dep.startswith(".env("):
            key = dep[5:-1]
            val = env_keys.get(key, "")
            if not val or "your_" in val:
                issues_found.append(f"{key} not set in .env")
        elif dep.startswith("templates/"):
            if not (BASE / dep).exists():
                issues_found.append(f"{dep} missing")
        elif dep.startswith("static/"):
            if not (BASE / dep).exists():
                issues_found.append(f"{dep} missing")
        elif dep.endswith(".json"):
            pass  # JSON files are created on first run
        elif dep.endswith("/"):
            folder = BASE / dep.rstrip("/")
            if not folder.exists():
                issues_found.append(f"{dep} folder not found (optional — needed for face recognition)")
        else:
            # Package check
            pkg_map = {"opencv-contrib-python": "cv2", "yt-dlp": "yt_dlp",
                       "python-dotenv": "dotenv", "flask-socketio": "flask_socketio",
                       "flask-cors": "flask_cors"}
            imp = pkg_map.get(dep, dep.replace("-","_").split()[0])
            try:
                importlib.import_module(imp)
            except ImportError:
                issues_found.append(f"{dep} not installed")

    if issues_found:
        warn(f"{feature}")
        for issue in issues_found:
            print(f"     └─ {C.RED}✗ {issue}{C.RESET}")
    else:
        ok(f"{feature}")

# ══════════════════════════════════════════════════════
# FINAL REPORT
# ══════════════════════════════════════════════════════
head("FINAL REPORT")

total = SCORE["pass"] + SCORE["warn"] + SCORE["fail"]
pct   = int(100 * SCORE["pass"] / total) if total > 0 else 0

print(f"\n  {C.BOLD}Health Score: {pct}%  "
      f"({C.GREEN}{SCORE['pass']} passed{C.RESET}{C.BOLD}, "
      f"{C.YELLOW}{SCORE['warn']} warnings{C.RESET}{C.BOLD}, "
      f"{C.RED}{SCORE['fail']} critical{C.RESET}{C.BOLD}){C.RESET}\n")

# Critical issues first
critical_issues = [(s,m,f) for s,m,f in ISSUES if s == "fail"]
warning_issues  = [(s,m,f) for s,m,f in ISSUES if s == "warn"]

if critical_issues:
    print(f"  {C.RED}{C.BOLD}🔴 CRITICAL FIXES (do these first):{C.RESET}")
    for i, (_, msg, fix) in enumerate(critical_issues, 1):
        print(f"  {C.RED}  {i}. {msg}{C.RESET}")
        if fix:
            print(f"     {C.DIM}Fix: {fix}{C.RESET}")
    print()

if warning_issues:
    print(f"  {C.YELLOW}{C.BOLD}🟡 WARNINGS (improve stability/security):{C.RESET}")
    for i, (_, msg, fix) in enumerate(warning_issues, 1):
        print(f"  {C.YELLOW}  {i}. {msg}{C.RESET}")
        if fix:
            print(f"     {C.DIM}Fix: {fix}{C.RESET}")
    print()

if not critical_issues and not warning_issues:
    print(f"  {C.GREEN}{C.BOLD}🎉 Everything looks great! Run:  python app.py{C.RESET}")
elif not critical_issues:
    print(f"  {C.GREEN}{C.BOLD}✅ No critical issues!  Run:  python app.py{C.RESET}")
    print(f"  {C.YELLOW}  (Fix warnings when you have time){C.RESET}")
else:
    print(f"  {C.RED}{C.BOLD}  Fix critical issues above before running app.py{C.RESET}")

print(f"\n{'='*55}\n")