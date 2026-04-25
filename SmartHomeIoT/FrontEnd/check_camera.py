"""
check_camera.py — Camera + Face Engine Diagnostic
Apne project folder mein rakho aur chalao:
    python check_camera.py

Ye check karega:
  1. OpenCV install & version
  2. Camera detect ho rahi hai ya nahi
  3. Camera se frame aa raha hai ya nahi
  4. DeepFace install hai ya nahi
  5. face_data folder & embeddings.json status
  6. cv2.imshow() thread issue check
  7. Final fix suggestion
"""

import sys
import os

# ── Colors ─────────────────────────────────────────────
class C:
    GREEN  = "\033[92m"
    RED    = "\033[91m"
    YELLOW = "\033[93m"
    CYAN   = "\033[96m"
    BOLD   = "\033[1m"
    RESET  = "\033[0m"

def ok(msg):   print(f"  {C.GREEN}✅ {msg}{C.RESET}")
def fail(msg): print(f"  {C.RED}❌ {msg}{C.RESET}")
def warn(msg): print(f"  {C.YELLOW}⚠️  {msg}{C.RESET}")
def info(msg): print(f"  {C.CYAN}ℹ️  {msg}{C.RESET}")
def head(msg): print(f"\n{C.BOLD}{C.CYAN}{'─'*55}\n  {msg}\n{'─'*55}{C.RESET}")

print(f"\n{C.BOLD}{'='*55}")
print("  Camera + Face Engine Diagnostic")
print(f"{'='*55}{C.RESET}")

# ══════════════════════════════════════════════════════
# 1. OpenCV Check
# ══════════════════════════════════════════════════════
head("1. OpenCV Check")
try:
    import cv2
    ok(f"OpenCV installed — version: {cv2.__version__}")
except ImportError:
    fail("OpenCV NOT installed!")
    fail("Fix: pip install opencv-contrib-python")
    sys.exit(1)

# ══════════════════════════════════════════════════════
# 2. Camera Detection
# ══════════════════════════════════════════════════════
head("2. Camera Detection")

camera_found = False
working_index = -1

for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret and frame is not None:
            h, w = frame.shape[:2]
            ok(f"Camera index {i} — WORKING ✓  (resolution: {w}x{h})")
            camera_found = True
            if working_index == -1:
                working_index = i
        else:
            warn(f"Camera index {i} — Opens but NO frame (driver issue)")
        cap.release()
    else:
        info(f"Camera index {i} — Not found")

if not camera_found:
    fail("NO working camera found!")
    fail("Possible reasons:")
    print(f"  {C.RED}  - Camera not connected / USB disconnected")
    print(f"  - Another app using camera (close Zoom, Teams, etc.)")
    print(f"  - Camera driver not installed")
    print(f"  - On laptop: check if camera is enabled in Device Manager{C.RESET}")
else:
    ok(f"Best camera index to use: {working_index}")

# ══════════════════════════════════════════════════════
# 3. imshow() Thread Issue Test
# ══════════════════════════════════════════════════════
head("3. cv2.imshow() Thread Issue Check")

import threading
import time

imshow_result = {"error": None, "worked": False}

def test_imshow():
    try:
        import numpy as np
        dummy = np.zeros((100, 100, 3), dtype='uint8')
        cv2.imshow("TEST - Close this window", dummy)
        cv2.waitKey(1000)  # 1 second
        cv2.destroyAllWindows()
        imshow_result["worked"] = True
    except Exception as e:
        imshow_result["error"] = str(e)

# Test from non-main thread (like Flask does)
t = threading.Thread(target=test_imshow)
t.start()
t.join(timeout=4)

if imshow_result["worked"]:
    ok("cv2.imshow() works from thread — GUI display OK")
    info("But Flask thread mein yeh kabhi kabhi fail hota hai")
    warn("Real fix: face capture ko main thread mein ya separate process mein chalao")
elif imshow_result["error"]:
    fail(f"cv2.imshow() FAILS from thread: {imshow_result['error']}")
    fail("YEH HAI ASLI PROBLEM — Flask background thread mein camera window nahi khulti!")
    info("Fix: OpenCV camera ko Flask se alag chalana hoga")
else:
    warn("imshow() test timeout — probably blocked (GUI thread issue confirmed)")
    fail("Flask thread se camera window nahi khul sakti — YEH HAI PROBLEM!")

# ══════════════════════════════════════════════════════
# 4. DeepFace Check
# ══════════════════════════════════════════════════════
head("4. DeepFace Check")
try:
    import deepface
    ok(f"DeepFace installed — version: {deepface.__version__}")

    # Check if ArcFace model downloaded hai
    home = os.path.expanduser("~")
    arcface_paths = [
        os.path.join(home, ".deepface", "weights", "arcface_weights.h5"),
        os.path.join(home, ".deepface", "weights", "ArcFace_weights.h5"),
    ]
    model_found = False
    for p in arcface_paths:
        if os.path.exists(p):
            size_mb = os.path.getsize(p) / (1024*1024)
            ok(f"ArcFace model found: {p} ({size_mb:.1f} MB)")
            model_found = True
            break

    if not model_found:
        # Check deepface weights folder
        weights_dir = os.path.join(home, ".deepface", "weights")
        if os.path.exists(weights_dir):
            files = os.listdir(weights_dir)
            if files:
                ok(f"DeepFace weights folder found with {len(files)} file(s):")
                for f in files:
                    fp = os.path.join(weights_dir, f)
                    size_mb = os.path.getsize(fp) / (1024*1024)
                    print(f"     • {f} ({size_mb:.1f} MB)")
                model_found = True
            else:
                warn("DeepFace weights folder empty — model not downloaded yet")
        else:
            warn("ArcFace model NOT downloaded yet")
            warn("Pehli baar train karoge tab ~260MB download hoga (internet chahiye)")

except ImportError:
    fail("DeepFace NOT installed!")
    fail("Fix: pip install deepface")

# ══════════════════════════════════════════════════════
# 5. face_data Folder & Embeddings Check
# ══════════════════════════════════════════════════════
head("5. face_data Folder & Embeddings Check")

base_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_data")
dataset_dir = os.path.join(base_dir, "dataset")
embeddings_path = os.path.join(base_dir, "embeddings.json")
profiles_path = os.path.join(base_dir, "profiles.json")

if os.path.exists(base_dir):
    ok(f"face_data/ folder exists: {base_dir}")
else:
    fail("face_data/ folder missing — koi registration nahi hua abhi tak")

if os.path.exists(dataset_dir):
    users = [d for d in os.listdir(dataset_dir) if os.path.isdir(os.path.join(dataset_dir, d))]
    if users:
        ok(f"Registered users found: {users}")
        for u in users:
            udir = os.path.join(dataset_dir, u)
            imgs = [f for f in os.listdir(udir) if f.endswith(('.jpg','.png','.jpeg'))]
            print(f"     • {u}: {len(imgs)} images")
            if len(imgs) < 8:
                warn(f"  {u} ke paas sirf {len(imgs)} images hain — kam se kam 8 chahiye")
    else:
        fail("dataset/ folder hai but koi user registered nahi")
else:
    fail("face_data/dataset/ folder missing")

if os.path.exists(embeddings_path):
    try:
        import json
        with open(embeddings_path) as f:
            emb = json.load(f)
        if emb:
            ok(f"embeddings.json found — {len(emb)} user(s) trained:")
            for name, data in emb.items():
                count = data.get('count', len(data.get('individual', [])))
                trained_at = data.get('trained_at', 'unknown')
                print(f"     • {name}: {count} embeddings (trained: {trained_at})")
        else:
            fail("embeddings.json hai but EMPTY — train nahi hua")
    except Exception as e:
        fail(f"embeddings.json corrupt: {e}")
else:
    fail("embeddings.json missing — train nahi hua abhi tak")

if os.path.exists(profiles_path):
    try:
        import json
        with open(profiles_path) as f:
            prof = json.load(f)
        ok(f"profiles.json found — {len(prof)} profile(s)")
    except:
        warn("profiles.json corrupt")
else:
    warn("profiles.json missing (banegi automatically)")

# ══════════════════════════════════════════════════════
# 6. app.py Bug Check
# ══════════════════════════════════════════════════════
head("6. app.py Bug Check")

app_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py")
if os.path.exists(app_path):
    with open(app_path) as f:
        content = f.read()

    # Bug: confidence_threshold=60 should be 0.40
    if "confidence_threshold=60" in content:
        fail("BUG FOUND in app.py!")
        fail("recognize_face(confidence_threshold=60) — GALAT!")
        fail("DeepFace cosine distance 0.0-1.0 range use karta hai, 60 nahi")
        print(f"  {C.YELLOW}  Fix: confidence_threshold=60 → confidence_threshold=0.40{C.RESET}")
    elif "confidence_threshold=0.40" in content or "confidence_threshold=0.4" in content:
        ok("confidence_threshold correctly set to 0.40")
    else:
        warn("confidence_threshold value check nahi hua — manually dekho app.py mein")
else:
    warn("app.py nahi mila is folder mein")

# ══════════════════════════════════════════════════════
# 7. OS & Display Check
# ══════════════════════════════════════════════════════
head("7. OS & Display Environment")

import platform
system = platform.system()
ok(f"OS: {system} {platform.release()}")

if system == "Windows":
    ok("Windows — cv2.imshow() normally works fine")
    info("Agar camera nahi khul raha toh Flask thread issue hai (main cause)")
elif system == "Linux":
    display = os.environ.get("DISPLAY", "")
    if display:
        ok(f"DISPLAY={display} — GUI possible")
    else:
        fail("DISPLAY variable not set — headless Linux mein camera window nahi khulegi!")
        fail("Fix: DISPLAY=:0 python check_camera.py  ya  use headless mode")
elif system == "Darwin":
    ok("macOS — cv2.imshow() works but may need permissions")
    info("System Preferences → Security → Camera → Allow Python")

# ══════════════════════════════════════════════════════
# FINAL SUMMARY
# ══════════════════════════════════════════════════════
print(f"\n{C.BOLD}{'='*55}")
print("  DIAGNOSIS SUMMARY")
print(f"{'='*55}{C.RESET}\n")

print(f"""  {C.BOLD}Asli problem kya hai:{C.RESET}

  Flask background thread se cv2.imshow() kaam nahi karta.
  Jab tu browser se "Scan Face" karta hai:
    Browser → Flask route → threading.Thread → capture_faces()
                                                    ↓
                                          cv2.imshow() ← FAIL (non-main thread)

  {C.YELLOW}Camera physically open hoti hai, lekin window show nahi hoti!{C.RESET}

  {C.BOLD}3 Fix Options:{C.RESET}

  {C.GREEN}Option 1 (Recommended - Easiest):{C.RESET}
    Face registration aur scanning directly terminal se karo,
    browser ke bajaaye. Ek alag script banao.

  {C.GREEN}Option 2 (Headless - No window needed):{C.RESET}
    face_engine.py mein cv2.imshow() hata do.
    Sirf images save karo, window mat dikhao.
    Register aur train terminal se karo.

  {C.GREEN}Option 3 (subprocess):{C.RESET}
    Flask se camera script ko subprocess mein chalao
    taaki woh main thread mein chale.
""")

print(f"  {C.CYAN}Yeh output copy karke Claude ko bhejo — woh fix karega!{C.RESET}\n")
print(f"{'='*55}\n")